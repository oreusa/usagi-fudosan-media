#!/usr/bin/env python3
"""関西の投稿の「門」（11/13 オーナー「甘い。もっと本格的に作らないと」）。

予約の前に、その日の下書きを全部ここに通す。× が1つでもある枠は予約しない。
人（Claude）が「点検を忘れた」「読み落とした」で変な投稿が出ないように、
決まりの文ではなく機械で止める。燈（関東）の scripts/check.py と同じ考え方。

使い方：
  python3 tools/book/gate.py 2026-11-14          … schedule/2026-11-14.json を調べる
  python3 tools/book/gate.py 2026-11-14 --write  … 結果を state/gate/2026-11-14.json に書く（機械の予約係・投稿担当はこれを読む）
schedule/D.json は DB drafts の date==D の文書をそのまま並べた配列（会議・06:23 の回が書く）。
終わりのコード：× 0 なら 0、× があれば 1、ファイルが無ければ 2。
"""
import hashlib
import html
import glob
import json
import os
import re
import sys
import unicodedata
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools", "allcheck"))
import postlink  # noqa: E402
import kisai  # noqa: E402  12/17 オーナー「絶対記載間違いはだめ」：本文の店名・日付と行き先の1店ページを照らす

CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"), encoding="utf-8"))
NG = json.load(open(os.path.join(ROOT, "tools", "allcheck", "ngwords.json"), encoding="utf-8"))
NG_W = [(re.compile(rx), why) for rx, why in NG["words"]]
NG_ALLOW = NG.get("allow", [])

LINK_RE = re.compile(r"https?://[^\s　）)」]+")
TOWN_RE = re.compile(r"https://kansai\.townnote\.app(/[^\s?#]*)?(\?[^\s#]*)?")
MARK_RE = re.compile(r"^(th|x|ig)-([a-z0-9]+)-(\d{4})([a-z]+\d*)$")


def table_for(d):
    """その日の枠の表（config.json の tables のうち、from <= d <= to に当たる物。無ければ base）"""
    t = next((t for t in CFG["tables"] if t.get("from", "0000") <= d <= t.get("to", "9999")), CFG["base"])
    # days＝その枠を出す曜日（月0〜日6）。書いてない枠は毎日。12/8〜 家の道 n9 は火・金だけ
    wd = date.fromisoformat(d).weekday()
    return dict(t, slots={k: v for k, v in t["slots"].items() if "days" not in v or wd in v["days"]})


def x_len(text):
    """X の数え方：URL は23、全角は2、半角は1（Buffer は280まで）"""
    n = 0
    rest = LINK_RE.sub(lambda m: "\0", text)
    n += 23 * rest.count("\0")
    for ch in rest.replace("\0", ""):
        n += 2 if unicodedata.east_asian_width(ch) in "WFA" else 1
    return n


_URL_LINE = re.compile(r"^\s*https?://\S+\s*$")


def url_to_reply(text):
    """11/27 owner「URL2個目につけないの」：Threads の1本目に URL があり返信が無い時、
    URL の行とその前置きの1行（「〜は、こちら。」）を2本目へ移す。決まりの最後の1行は1本目に残る。"""
    ls = text.split("\n")
    take = set()
    for i, l in enumerate(ls):
        if _URL_LINE.match(l):
            take.add(i)
            if i > 0 and ls[i - 1].strip() and not _URL_LINE.match(ls[i - 1]):
                take.add(i - 1)
    if not take:
        return text, []
    reply = "\n".join(ls[i] for i in sorted(take)).strip()
    body = "\n".join(l for i, l in enumerate(ls) if i not in take)
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    return body, [reply]


def parts(d, svc):
    if svc == "threads":
        th = list(d.get("threads_thread") or [])
        main = d.get("threads_text") or ""
        if not th:
            main, th = url_to_reply(main)
        return [main] + th
    return [d.get("x_text") or ""] + list(d.get("x_thread") or [])


def ng_words(text):
    t = text
    for a in NG_ALLOW:
        t = t.replace(a, "")
    out = []
    for rx, why in NG_W:
        m = rx.search(t)
        if m:
            out.append(f"使わない言葉（{why}）：…{t[max(0, m.start() - 10):m.end() + 10]}…")
    return out


# 12/13 機械っぽい言葉（kanri/plugins/100x/tsukaikata.md の 2）。本文（1本目）だけ見る。返信の出典の題は見ない。
SLOP_BAD = re.compile(r"魅力満載|魅力たっぷり|話題の|必見|楽しめます|ぜひ|いかがでしょうか|いかがでしたか|大人気|行列必至|絶景")
SLOP_WARN = re.compile(r"おすすめ|オススメ")


def slop(text):
    bad, warn = [], []
    m = SLOP_BAD.search(text)
    if m:
        bad.append(f"機械っぽい言葉（何があるか・いつ・いくら に言い換える）：…{text[max(0, m.start() - 10):m.end() + 10]}…")
    m = SLOP_WARN.search(text)
    if m:
        warn.append(f"「{m.group(0)}」は中身の無い言葉になりやすい：…{text[max(0, m.start() - 10):m.end() + 10]}…")
    return bad, warn


_IKKEN = {}


def ikken(text, day):
    """1/1 月：近鉄の初売り・住吉大社・スシローの投稿が、府県の一覧（/odekake-osaka）へ送っていて、押した人が同じ話をさがし直していた。
    1行目に名前がある1件ページを返す（初売り・初詣は 1/5 まで。催しは題がそのまま入っている時だけ＝あいまいな物は出さない）"""
    if not _IKKEN:
        for k in ("hatsuuri", "hatsumode", "o"):
            _IKKEN[k] = []
            for f in glob.glob(os.path.join(ROOT, "links", "shin" if k != "o" else "", k, "*.html")):
                h = open(f, encoding="utf-8").read(200000 if k == "o" else 6000)
                t = re.search(r"<title>([^<｜]+)", h)
                if not t: continue
                n = html.unescape(t.group(1))
                n = re.sub(r"の(?:初売り|年始の営業|元日|初詣).*$", "", n) if k != "o" else re.sub(r"\s*20\d\d(?:[-–/]\d+)?\s*$", "", n)
                n = re.sub(r"[（(][^（）()]*[)）]$", "", n).strip()
                en = re.search(r'data-ended="(\d{4}-\d\d-\d\d)', h) if k == "o" else None
                if len(n) >= 4 and not (en and en.group(1) <= day): _IKKEN[k].append((n, f"/{k}/{os.path.basename(f)[:-5]}"))
    sp = lambda x: re.sub(r"[\s　・「」『』〜～\-]", "", x)
    text = text.strip().split("\n")[0]  # 1行目の主役だけ（本文に出る別の店を拾わない）
    b = sp(text)
    ks = (["hatsuuri"] if re.search(r"初売り|福袋|営業|元日|開店|時まで", text) else []) + (["hatsumode"] if re.search(r"初詣|元日|三が日|参拝|門を", text) else []) if "-12-26" <= day[4:] or day[4:] <= "-01-05" else []
    hit = [(len(sp(n)), u, n) for k in ks + ["o"] for n, u in _IKKEN[k] if (len(sp(n)) >= 6 and sp(n) in b if k == "o" else re.search(re.escape(sp(n)) + r"[はがで]", b))]
    return max(hit)[1:] if hit else None


def check_one(dr, d, tab, seen_heads):
    bad, warn = [], []
    slot = dr.get("slot") or "?"
    want = tab["slots"].get(slot)
    if dr.get("date") != d:
        bad.append(f"date が {dr.get('date')}（{d} ではない）")
    if not want:
        bad.append(f"枠 {slot} はこの日の表に無い（表：{', '.join(tab['slots'])}）")
    else:
        # 12/12 速報の枠（s1〜s6・opt）：時刻は自由（07:30〜21:30・20分あけるのは dasu.md の決まり）。無くても抜けにしない
        if want.get("time") == "*":
            if not re.match(r"^(0[7-9]|1\d|2[01]):[0-5]\d$", dr.get("time") or "") or not ("07:30" <= dr["time"] <= "21:30"):
                bad.append(f"速報の時刻が {dr.get('time')}（07:30〜21:30）")
        elif dr.get("time") != want["time"]:
            bad.append(f"時刻が {dr.get('time')}（表では {want['time']}）")
        if want.get("type") and dr.get("type") not in want["type"]:
            bad.append(f"型が {dr.get('type')}（表では {' か '.join(want['type'])}）")
    th = parts(dr, "threads")
    # 11/13 owner「X も利用しろ」：X だけの枠（th:false）は Threads を見ない。本文にリンクを入れない（link:false）
    th_on = not (want and want.get("th") is False)
    if not th_on:
        if any(t.strip() for t in th):
            bad.append("この枠は X だけなのに Threads の文がある（Threads は別の枠に）")
        th = [""]
    elif not th[0].strip():
        bad.append("Threads の1本目が空")
    if th_on and not (dr.get("threads_topic") or "").strip():
        bad.append("Threads のトピック（threads_topic）が無い")
    # 12/21 速報が「大阪市・【針中野駅から徒歩1分に」「の好立地。」で出た → 閉じていないカッコ・文の途中から始まる行は止める
    for t in th + parts(dr, "x"):
        for a, b in ("「」", "『』", "【】", "（）"):
            if t.count(a) != t.count(b):
                bad.append(f"カッコ {a}{b} の数が合わない：{t[:40]}")
        for ln in t.splitlines():
            if re.match(r"^(の|を|が|に|は|へ)[\u4e00-\u9fff]", ln):
                bad.append(f"文の途中から始まる行：{ln[:30]}")
    for i, t in enumerate(th):
        if len(t) > 500:
            bad.append(f"Threads の{i + 1}本目が {len(t)} 字（500まで）")
    xs = parts(dr, "x")
    want_x = bool(want and want.get("x"))
    if want_x and not xs[0].strip():
        bad.append("この枠は X にも出す日なのに x_text が空")
    for i, t in enumerate(xs):
        if t.strip() and x_len(t) > 280:
            bad.append(f"X の{i + 1}本目が {x_len(t)}（全角2・URL23 で280まで）")
    # 見出しとリンク先・絵（postlink.py と同じ点検）
    _, links, pl_bad = postlink.check(dr)
    bad += pl_bad
    bad += kisai.check_row(dr)
    # 1本目の最後の行（決まりの1行）
    line = tab.get("last_line_override") or CFG.get("last_line")
    # 12/9〜 素の形の試し：config.json の free_style（from・slots）の枠は決まりの最後の行を求めない（Threads 11/27〜 全部の型で約1/5・同じ型の文の続きを疑う）
    fs = CFG.get("free_style") or {}
    if d >= fs.get("from", "9999") and (dr.get("slot") in fs.get("slots", [])):
        line = None
    if want and line and th_on:
        body = th[0].rstrip()
        last = body.splitlines()[-1] if body else ""
        for old in CFG.get("old_last_lines", []):
            if old in th[0] and old != line:
                bad.append(f"古い最後の行「{old}」が残っている")
        if last != line:
            bad.append(f"1本目の最後の行が「{last[:30]}」（決まりは「{line}」）")
    # リンクの印と行き先
    mmdd = d[5:7] + d[8:10]
    for svc, ps in (("threads", th), ("x", xs)):
        pre = "th" if svc == "threads" else "x"
        for t in ps:
            for m in LINK_RE.finditer(t):
                u = m.group(0)
                if "github.io" in u or "oreusa" in u or "workers.dev" in u:
                    bad.append(f"お客さんに見せないアドレス {u[:60]}（HPは https://kansai.townnote.app/）")
            for m in TOWN_RE.finditer(t):
                q = m.group(2) or ""
                f = re.search(r"[?&]f=([^&#\s]+)", q)
                if not f:
                    bad.append(f"{svc} のHPのリンクに印（?f=）が無い：{m.group(0)[:60]}")
                    continue
                mk = MARK_RE.match(f.group(1))
                if not mk:
                    bad.append(f"印の形が違う：{f.group(1)}（媒体-型-MMDD枠）")
                    continue
                if mk.group(1) != pre:
                    bad.append(f"{svc} の文なのに印が {mk.group(1)}-（{pre}- にする）")
                if mk.group(3) != mmdd:
                    bad.append(f"印の日付が {mk.group(3)}（{mmdd} にする）")
    # 11/26 ryouhou ×（関西の速報・できるが1件ページへ1／関東6）：開店・速報の投稿は、その店の1件ページ（/kaiten/・/o/）へ連れて行く。
    # 一覧（/odekake-osaka など）では店が見つからない。1件ページが無い時は tools/kaiten/kansai.json に足して build.py を回してから。
    if dr.get("type") in ("sokuhou", "dekiru"):
        hp = [m.group(0) for t in th + xs for m in TOWN_RE.finditer(t)]
        if hp and not any(re.search(r"townnote\.app/(kaiten|o)/", u) for u in hp):
            bad.append("開店・速報の投稿なのに、HPのリンクが店の1件ページ（/kaiten/…）ではない（無ければ tools/kaiten/kansai.json に足して build.py）")
    # 12/26 知恩院の鐘の練習の投稿が、もう終わった「秋のライトアップ」のページへ連れて行っていた：投稿の日より前に終わった催しの1件ページは止める
    if d >= "2026-12-27":
        for oid in sorted({m for t in th + xs for m in re.findall(r"townnote\.app/o/([0-9a-f]{8})", t)}):
            pg = os.path.join(ROOT, "links", "o", oid + ".html")
            if not os.path.exists(pg):
                warn.append(f"1件ページ /o/{oid} がまだリポジトリに無い（公開の前なら開いて確かめる）")
                continue
            en = re.search(r'"endDate":\s*"(\d{4}-\d\d-\d\d)|data-ended="(\d{4}-\d\d-\d\d)', open(pg, encoding="utf-8").read())
            if en and ((en.group(1) and en.group(1) < d) or (en.group(2) and en.group(2) <= d)):   # data-ended は終わった次の日
                bad.append(f"リンク先 /o/{oid} は {en.group(1) or en.group(2)} の時点で終わっている催しのページ（いま開かれている催しのページか、一覧のページへ替える）")
    if d >= "2027-01-02" and dr.get("type") in ("odekake", "sokuhou"):
        hp = [m.group(0) for t in th + xs for m in TOWN_RE.finditer(t)]
        if hp and all(re.search(r"townnote\.app/(?:odekake|hatsuuri|hatsumode|illumination|toshikoshi)(?:-\w+)?/?(?:[?#]|$)", u) for u in hp):
            ik = ikken((th[0] if th[0].strip() else xs[0]), d)
            if ik:
                bad.append(f"一覧へ送っている：「{ik[1]}」の1件ページがある → https://kansai.townnote.app{ik[0]}（印 ?f=… はそのまま。前置きは「時間・行き方は」など）")
    if want and want.get("link", True) and not links:
        bad.append("HP（kansai.townnote.app）へのリンクが無い")
    if want and want.get("link") is False and LINK_RE.search(xs[0]):
        bad.append("X の1本目にリンクがある（この枠は本文にリンクを入れない。要るなら返信の2本目に）")
    if want and want.get("x") and xs[0].strip():
        tags = re.findall(r"#\S+", xs[0])
        if len(tags) > 2:
            bad.append(f"X のハッシュタグが {len(tags)} 個（2つまで：名前のタグ1つと場所1つ）")
    # 使わない言葉
    for t in th + xs:
        bad += ng_words(t)
    for t in (th[:1] + xs[:1]):
        b, w = slop(t)
        bad += b
        warn += w
    # 絵：ファイルが本当にあるか
    img = dr.get("image_url") or ""
    m = re.search(r"/media/post/([A-Za-z0-9_-]+)\.jpg", img)
    if img and not m:
        bad.append(f"絵のアドレスの形が違う：{img[:60]}")
    elif m and not os.path.exists(os.path.join(ROOT, "media", "post", m.group(1) + ".jpg")):
        bad.append(f"絵 media/post/{m.group(1)}.jpg がリポジトリに無い")
    if not img:
        warn.append("絵が無い（文字だけで出る）")
    # 11/13 owner「訳分からん投稿」：「下のリンク」「こちら。」と書いたのに、その本にも次の本にもリンクが無い
    for svc, ps in (("Threads", th), ("X", xs)):
        for i, t in enumerate(ps):
            if re.search(r"下のリンク|リンクで見られ|リンクから見られ|は、こちら。", t):
                nxt = ps[i + 1] if i + 1 < len(ps) else ""
                if not (LINK_RE.search(t) or LINK_RE.search(nxt)):
                    bad.append(f"{svc} の{i + 1}本目に「下のリンク・こちら」と書いたのにリンクが無い")
    # 同じ日に同じ見出し
    first = th[0] if th[0].strip() else xs[0]
    head = first.strip().splitlines()[0] if first.strip() else ""
    if head and head in seen_heads:
        bad.append(f"同じ見出しが {seen_heads[head]} にもある")
    seen_heads.setdefault(head, slot)
    return head, bad, warn


def digest(dr):
    keep = {k: dr.get(k) for k in ("slot", "time", "threads_text", "threads_thread", "x_text", "x_thread",
                                    "image_url", "threads_topic")}
    return hashlib.sha256(json.dumps(keep, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def run(d, write=False):
    fp = os.path.join(ROOT, "schedule", d + ".json")
    if not os.path.exists(fp):
        print(f"schedule/{d}.json がありません")
        return 2, None
    data = json.load(open(fp, encoding="utf-8"))
    rows = data if isinstance(data, list) else data.get("posts", [])
    rows = [r for r in rows if r.get("date") == d]
    tab = table_for(d)
    seen, out, n_bad = {}, {}, 0
    for dr in sorted(rows, key=lambda r: r.get("time") or ""):
        head, bad, warn = check_one(dr, d, tab, seen)
        slot = dr.get("slot") or "?"
        out[slot] = {"ok": not bad, "time": dr.get("time"), "head": head[:60], "bad": bad, "warn": warn,
                     "digest": digest(dr), "x": bool(tab["slots"].get(slot, {}).get("x")),
                     "th": tab["slots"].get(slot, {}).get("th") is not False}
        n_bad += bool(bad)
        print(f"{'○' if not bad else '×'} {slot} {dr.get('time')}｜{head[:40]}")
        for b in bad:
            print("   × " + b)
        for w in warn:
            print("   △ " + w)
    for slot, w in tab["slots"].items():
        if slot not in out and not w.get("opt"):
            n_bad += 1
            out[slot] = {"ok": False, "time": w["time"], "head": "", "bad": ["下書きが無い（抜け）"], "warn": [],
                         "digest": "", "x": bool(w.get("x")), "th": w.get("th") is not False}
            print(f"× {slot} {w['time']}｜下書きが無い（抜け）")
    print(f"× {n_bad} 枠（全部で {len(out)} 枠）")
    if write:
        os.makedirs(os.path.join(ROOT, "state", "gate"), exist_ok=True)
        json.dump({"date": d, "bad": n_bad, "slots": out}, open(os.path.join(ROOT, "state", "gate", d + ".json"), "w",
                  encoding="utf-8"), ensure_ascii=False, indent=1)
    return (1 if n_bad else 0), out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        sys.exit(2)
    date.fromisoformat(args[0])
    sys.exit(run(args[0], "--write" in sys.argv)[0])
