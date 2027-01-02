#!/usr/bin/env python3
"""関西の機械の予約係（11/13〜。燈の scripts/book.py と同じ形）。

門（gate.py）を通った枠だけを Buffer に予約する。門で × の枠は、何があっても予約しない。
  1. きょうとあすの schedule/D.json を門に通し、state/gate/D.json を書く
  2. BUFFER_API_KEY があり、config.json の machine_booking が true の時だけ：
     ○ の枠のうち、まだ予約していない・いまから lead_min 分以内・5分より先の物を予約する
     （DB の drafts で booked が付いている枠＝人の予約係が入れた枠は飛ばす）
  3. 予約した物の出たか・失敗したか（sent / error）を state/booked/D.json に書く
キーがない時は 1 だけをして終わる（人の予約係は state/gate/D.json の ○ の枠だけを予約する）。
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

if __name__ == "__main__":  # 予約の前に main の最新を取り込む（二重の起動の時、前の回の記録を見るため）
    from saishin import saishin
    saishin()
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gate  # noqa: E402

ROOT = gate.ROOT
CFG = gate.CFG
JST = timezone(timedelta(hours=9))
URL = "https://api.buffer.com"

CREATE = """mutation($input: CreatePostInput!) { createPost(input: $input) { __typename
  ... on PostActionSuccess { post { id status dueAt } } ... on MutationError { message } } }"""
POSTS = """query($o: OrganizationId!, $ch: [ChannelId!], $s: DateTime, $e: DateTime) {
  posts(first: 50, input: {organizationId: $o, filter: {channelIds: $ch, status: [scheduled, sent, error],
        dueAt: {start: $s, end: $e}}}) { edges { node { id channelService dueAt status } } } }"""


KAISU = os.path.join(ROOT, "state", "buffer_after.json")


def kaisu(headers=None):
    """12/22：Buffer の30日の残り（3000回）を毎回 state/buffer_after.json の kaisu に残す。
    残りが198まで減るまで気づかなかった（関東は scripts/lib.py で前から残している）。今の残りを返す（分からない時は None）"""
    d = load(KAISU, {})
    k = d.setdefault("kaisu", {})
    if headers is not None:
        day = datetime.now(JST).strftime("%Y-%m-%d")
        c = k.setdefault("calls", {})
        c[day] = c.get(day, 0) + 1
        k["calls"] = dict(sorted(c.items())[-35:])
        k["at"] = datetime.now(JST).isoformat(timespec="seconds")
        n = nokori_of({a: b for a, b in headers.items() if "limit" in a.lower()})
        if n is not None:
            k["left"] = n
        else:  # 12/23 残りが読めないまま（left がずっと空）→ 見出しをそのまま残し、次に読み方を直せるようにする
            k["headers"] = {a.lower(): str(b)[:200] for a, b in headers.items() if "limit" in a.lower()}
        os.makedirs(os.path.dirname(KAISU), exist_ok=True)
        json.dump(d, open(KAISU, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return k.get("left")


def nokori_of(headers):
    """答えの見出しから30日の枠の残りを読む（RateLimit の名前に 30d / 30-day / 2592000 が入る物。無ければ None）"""
    h = {a.lower(): str(b) for a, b in headers.items()}
    if re.fullmatch(r"\d+", h.get("x-ratelimit-remaining", "")) and int(re.sub(r"\D", "", h.get("x-ratelimit-limit", "")) or 0) >= 1000:
        return int(h["x-ratelimit-remaining"])   # 12/24：3000回の枠の残りはこの見出しに出る（15分の枠 150回とは別）
    for a, b in headers.items():
        for part in str(b).split(","):
            if re.search(r"30[-_ ]?d|month|w=2592000", part + a, re.I):
                m = re.search(r"(?:^|[;\s])(?:r|remaining)=(\d+)", part)
                if m:
                    return int(m.group(1))
    return None


def gql(query, variables):
    key = (os.environ.get("BUFFER_API_KEY") or "").strip()
    body = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request(URL, data=body, method="POST", headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "townnote-book"})
    last = None
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read().decode())
                try:
                    kaisu(dict(r.headers))
                except Exception as e:
                    print(f"回数の記録ができない：{e}")
            if data.get("errors"):
                raise RuntimeError("Buffer: " + "; ".join(e.get("message", "") for e in data["errors"])[:300])
            return data["data"]
        except (urllib.error.URLError, TimeoutError) as e:
            if isinstance(e, urllib.error.HTTPError) and 400 <= e.code < 500:  # 上限・鍵・中身の誤りはすぐ聞き直しても同じ（回数だけ減る）
                raise RuntimeError(f"Buffer {e.code}：{e.read().decode(errors='ignore')[:200]}")
            last = e
            time.sleep(2 ** (i + 1))
    raise RuntimeError(f"Buffer に届かない：{last}")


_E = {}


def e_deta(url):
    """12/23：絵がまだネットに出ていないうちに予約して、朝の14枠が2日続けて全部失敗した（回数だけ減った）
    → 先に絵を自分で見て、出ていなければ20秒おきに3回まで待つ。出ていない枠はこの回は飛ばす（Buffer には聞かない）"""
    if not url or _E.get(url):
        return True
    for i in range(1 if url in _E or False in _E.values() else 4):  # 1枚待ってもだめなら、残りは待たずに1回だけ見る
        if i:
            time.sleep(20)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "townnote-book"}), timeout=20) as r:
                if r.status == 200 and r.headers.get("Content-Type", "").startswith(("image/", "video/", "application/octet-stream")):
                    _E[url] = True
                    return True
        except (urllib.error.URLError, TimeoutError):
            pass
    _E[url] = False
    return False


def hp_saki(texts):
    """返信に公式のURLとうちの1件ページのURLが並ぶ時は、うちのページだけにする（12/27 基本スレッド）。
    11/27〜12/25 の関西：X は公式URLが先で 24,718回 見られて HP に来たのは139（1,000回に5.6人）。うちのページだけの Threads の開店は1,000回に27人、おでかけは42人。
    公式への道は1件ページの「公式」ボタンにある。日付（M/D時点）は残す。広告のリンク・1件ページの無い投稿・数字の出典（/machi・/ranking）は変えない。"""
    out = list(texts[:1])
    for t in texts[1:]:
        us = re.findall(r"https?://[^\s）」]+", t)
        uchi = [u for u in us if re.match(r"https://(?:kansai|kanto)\.townnote\.app/(?:kaiten|o|hatsumode|toshikoshi|illumination|hatsuuri)/[\w-]+", u)]
        soto = [u for u in us if "townnote" not in u]
        if len(uchi) == 1 and soto and not re.search(r"rakuten|a8\.net|amazon|amzn|valuecommerce|moshimo|【PR】|#PR|広告", t):
            for u in soto:
                t = t.replace(u, "")
            t = re.sub(r"のお知らせです(?=（\d)", "の発表から", t)
            t = re.sub(r"の(?:公式)?ページです(?=（\d)", "の公式ページから", t)
            t = "\n".join(ln.rstrip() for ln in t.split("\n") if ln.strip() and not re.fullmatch(r"\s*(?:公式|出典|くわしくは)?[：:]?\s*", ln))
        out.append(t)
    return out


HP_1KEN = re.compile(r"https://kansai\.townnote\.app/(?:kaiten|o|toshikoshi|illumination|hatsuuri|hatsumode)/[\w-]+")


def hp_saki_th(texts):
    """Threads：公式のURLだけの返信が、うちの1件ページの返信より先にある時は、1つの返信にまとめる（12/31 基本スレッド。関東は12/28から同じ）。
    12/30 の工事は472回見られて HP に来たのは3人（返信の1つ目が届け出の書類の直リンク）。出典の名前は残し、公式への道は1件ページの中にある。
    公式の返信に数字や説明の文がある時・ランキングや一覧へ送る投稿・広告は変えない。"""
    if len(texts) != 3 or "townnote" in texts[1] or not re.search(r"https?://", texts[1]):
        return texts
    us = re.findall(r"https?://[^\s）」]+", texts[2])
    if len(us) != 1 or not HP_1KEN.match(us[0]) or re.search(r"rakuten|a8\.net|amazon|amzn|valuecommerce|moshimo|PR】|#PR|広告", texts[1] + texts[2]):
        return texts
    na = [re.sub(r"^出典[：:]\s*", "", re.sub(r"\s*https?://\S+", "", ln)).strip(" ：:") for ln in texts[1].split("\n")]
    na = [x for x in na if x]
    if not na or len(na) > 3 or any(re.search(r"[。！？]$", x) for x in na):
        return texts
    return [texts[0], "出典：" + "、".join(na) + "\n\n" + texts[2]]


def create(svc, texts, due_utc, topic=None, image=None, alt="", draft=False, video=None):
    items = [{"text": t} for t in texts]
    asset = [{"image": {"url": image, "metadata": {"altText": alt or "HPの画面"}}}] if image else None
    if video:
        asset = [{"video": {"url": video}}]
    meta = {}
    if svc == "twitter":
        meta["twitter"] = {"thread": items} if len(items) > 1 else {}
        if image or video:
            meta["twitter"]["isAiGenerated"] = True
    else:
        meta["threads"] = {"type": "post", **({"thread": items} if len(items) > 1 else {}),
                           **({"topic": topic} if topic else {})}
    if asset and len(items) > 1:
        items[0]["assets"] = asset
    inp = {"channelId": CFG["channels"][svc], "text": texts[0], "schedulingType": "automatic",
           "mode": "customScheduled", "dueAt": due_utc, "source": "townnote-book"}
    meta = {k: v for k, v in meta.items() if v}
    if meta:
        inp["metadata"] = meta
    if asset:
        inp["assets"] = asset
    if draft:
        inp["saveToDraft"] = True
    res = gql(CREATE, {"input": inp})["createPost"]
    if res["__typename"] != "PostActionSuccess":
        raise RuntimeError(f"{res['__typename']}: {res.get('message', '')}")
    return res["post"]


def load(p, default):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return default


def book_day(d, now):
    code, slots = gate.run(d, write=True)
    if slots is None or not CFG.get("machine_booking") or not os.environ.get("BUFFER_API_KEY"):
        return
    if d < CFG.get("machine_from", "9999"):
        return
    # 二重の予約をしない：その日に Buffer にもう入っている（人の予約係が入れた）時刻と媒体は飛ばす
    s0 = datetime.fromisoformat(f"{d}T00:00:00+09:00").astimezone(timezone.utc)
    z = lambda t: t.isoformat().replace("+00:00", "Z")
    # 12/19 Buffer の30日の回数（3000）が1日約260ずつ減っていた（30分ごと×2日×毎回の問い合わせ）→ 予約する枠がある時だけ聞く
    class _Have:
        v = None
        def __contains__(self, k):
            if self.v is None:
                self.v = {(r["channelService"], r["dueAt"][:16]) for r in
                          (x["node"] for x in gql(POSTS, {"o": CFG["organizationId"], "ch": list(CFG["channels"].values()),
                                                          "s": z(s0), "e": z(s0 + timedelta(days=1))})["posts"]["edges"] or [])}
            return k in self.v
    have = _Have()
    rows = {r.get("slot"): r for r in load(os.path.join(ROOT, "schedule", d + ".json"), []) if r.get("date") == d}
    bp = os.path.join(ROOT, "state", "booked", d + ".json")
    booked = load(bp, {})
    # 12/24 回数の節約：問い合わせは予約する回ごとに1回ずつ減る。枠は12時間前から順に開くので、30分ごとに1枠ずつ予約して毎回聞いていた
    # → 節約の間は、出るまで3時間を切った枠が出た回だけ、開いている枠をまとめて予約する（速報のように近い枠はすぐ予約される）
    if setsuyaku(now):
        aki = [datetime.fromisoformat(f"{d}T{rows[s]['time']}:00+09:00") for s, g in slots.items()
               if g["ok"] and rows.get(s) and not (s in booked and "error" not in booked[s]) and not (rows[s].get("booked") or {})]
        if not any(now + timedelta(minutes=5) < t <= now + timedelta(hours=3) for t in aki):
            return
    for slot, g in slots.items():
        dr = rows.get(slot)
        if not g["ok"] or not dr or (slot in booked and "error" not in booked[slot]) or (dr.get("booked") or {}):
            continue
        due = datetime.fromisoformat(f"{d}T{dr['time']}:00+09:00")
        if not (now + timedelta(minutes=5) < due <= now + timedelta(minutes=CFG.get("lead_min", 720))):
            continue
        due_utc = due.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        # 12/22 回数の節約：同じ枠の失敗は6回まで（直らない誤りを出る時刻まで聞き続けない。文や絵を直すと digest が変わり、また試す）
        old = booked.get(slot) or {}
        tries = old.get("tries", 0) if old.get("digest") == g["digest"] else 0
        if tries >= 6:
            print(f"!! 予約を6回失敗した枠 {d} {slot}：{old.get('error', '')[:120]}")
            continue
        if not e_deta(dr.get("image_url")):
            print(f"絵がまだ出ていないので次の回に予約する {d} {slot}")
            continue
        rec = {"time": dr["time"], "digest": g["digest"], "at": now.isoformat(timespec="seconds")}
        key = due_utc[:16]
        try:
            th = gate.parts(dr, "threads")
            if not g.get("th", True):
                rec["threads"] = "X だけの枠"
            elif ("threads", key) in have:
                rec["threads"] = "もうある"
            else:
                # 11/27 オーナー「投稿ヤバくない？」：Threads が 11/20 から落ちた（X は横ばい）。11/28〜30 は半分の枠を絵なしでくらべる（関東 akari scripts/book.py と同じ式）
                _noimg = "2026-11-28" <= d <= "2026-11-30" and (datetime.fromisoformat(d).toordinal() + int(dr["time"][:2])) % 2 == 1
                rec["threads"] = create("threads", hp_saki_th([t for t in th if t.strip()]), due_utc, dr.get("threads_topic"),
                                    None if _noimg else dr.get("image_url"), dr.get("image_alt"))["id"]
                if dr.get("image_url"): rec["threads_img"] = 0 if _noimg else 1
            xs = hp_saki([t for t in gate.parts(dr, "x") if t.strip()])
            if g.get("x") and xs and ("twitter", key) in have:
                rec["twitter"] = "もうある"
            elif g.get("x") and xs:
                rec["twitter"] = create("twitter", xs, due_utc, image=dr.get("image_url"), alt=dr.get("image_alt"))["id"]
        except Exception as e:
            rec["tries"] = tries + 1
            rec["error"] = str(e)[:300]  # 次の回（30分後）にもう一度試す。「もうある」で二重にはならない
        booked[slot] = rec
        print(f"予約 {d} {slot} {dr['time']}：{rec}")
        if "Image could not be read" in rec.get("error", ""):  # 同じ理由でほかの枠も落ちる → この回はここまで（30分後に続き）
            break
    os.makedirs(os.path.dirname(bp), exist_ok=True)
    json.dump(booked, open(bp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


# ---- 11/17 オーナー「リール動画をxにも投稿、朝2つアカウントに」「Threadsはどうする？動画載せる？」「これからそうしよう、フォロワー集め」
# 毎朝インスタに出すおでかけリール（ig/reels/D.json）の同じ動画を、X はリールと同じ時刻、Threads は 10:30 に出す。
# 動画（media/reels/…mp4）ができてから・出る150分前から予約。予約の後に動画を作り直したら、出る10分より前なら古い予約を消して入れ直す。
REEL_SNS = (("twitter", None), ("threads", "10:30"))
REEL_LEAD = 150
REEL_LIST = "https://kansai.townnote.app/odekake"
DELETE = 'mutation($i:DeletePostInput!){deletePost(input:$i){__typename}}'


def x_weight(t):
    """X の数え方：URL は23、半角は1、日本語などは2。上限280"""
    import re
    n = 0
    for part in re.split(r"(https?://\S+)", t):
        if part.startswith("http"):
            n += 23
        else:
            n += sum(1 if ord(c) < 0x1100 else 2 for c in part)
    return n


def caption_texts(cap, svc, d):
    """台本（text）の無いリールは、インスタの文から作る：1行目＋「✦」の行＋タグ2つまで（X）。"""
    lines = [x.strip() for x in cap.splitlines()]
    title = next((x for x in lines if x), "")
    rows = ["・" + x.lstrip("✦ ").strip() for x in lines if x.startswith("✦")]
    if not title or not rows:
        return []
    note = "出かける前に、公式ページで確かめてください。"
    if svc == "twitter":
        tags = " ".join([w for x in lines if x.startswith("#") for w in x.split()][:2])
        while rows:
            t = "\n".join([title, ""] + rows + ["", note, "", tags]).strip()
            if x_weight(t) <= 280:
                return [t]
            rows.pop()
        return []
    return ["\n".join([title, ""] + rows + ["", note]),
            "日付と地図でさがせる、関西おでかけリスト\n" + REEL_LIST + "?f=th-reel-" + d[5:7] + d[8:10]]


def reel_texts(spec, svc, d):
    """リールの台本（公式の文で答え合わせ済み）から X・Threads の文を作る。X はリンクなし・タグ2つまで。"""
    if not spec.get("text"):
        return caption_texts(spec.get("caption") or "", svc, d)
    tx = spec.get("text") or {}
    place = (tx.get("place") or "").split("｜")
    name = place[0].strip()
    city = place[1].strip() if len(place) > 1 else ""
    head = f"{name}（{city}）" if city else name
    title = "。".join(t for t in (tx.get("title") or []) if t)
    info = [f"・{a} {b}" for a, b in (tx.get("info") or []) if a and b]
    note = "出かける前に、公式ページで確かめてください。"
    if svc == "twitter":
        tags = "#関西おでかけ #" + name.replace(" ", "").replace("　", "")
        rows = list(info)
        while True:
            t = "\n".join([head, title, ""] + rows + ["", note, "", tags])
            if x_weight(t) <= 280 or not rows:
                return [t] if x_weight(t) <= 280 else []
            rows.pop()
    body = "\n".join([head, title, ""] + ([tx["map_caption"]] if tx.get("map_caption") else []) + info
                     + ["", note, "", CFG.get("last_line", "")]).strip()
    out = [body]
    if spec.get("source"):
        out.append("出典：公式ページ\n" + spec["source"])
    out.append("日付と地図でさがせる、関西おでかけリスト\n" + REEL_LIST + "?f=th-reel-" + d[5:7] + d[8:10])
    return out


def book_reel_sns(d, now):
    sp = os.path.join(ROOT, "ig", "reels", d + ".json")
    spec = load(sp, None)
    hold = os.path.join(ROOT, "ig", "reels-hold")
    # 11/23 インスタと同じ門：STOP があっても、その日の OK-<日> があれば出す（11/20〜23 は STOP のせいで X・Threads だけ出ていなかった）
    if not spec or (os.path.exists(os.path.join(hold, "STOP")) and not os.path.exists(os.path.join(hold, "OK-" + d))):
        return
    url = spec.get("video_url") or ""
    # 動画の置き場は media/reels と media/mihon/<MMDD> の2つ（12月は mihon を見ておらず、関西だけ X・Threads に出ていなかった）
    mp4 = os.path.join(ROOT, *url[url.index("/media/") + 1:].split("/")) if "/media/" in url else ""
    if not mp4 or not os.path.exists(mp4) or os.path.exists(os.path.join(ROOT, "stats", "reel-fail", d + ".txt")):
        return  # 動画がまだ（作っている・止まっている）。インスタと同じ物しか出さない
    bp = os.path.join(ROOT, "state", "booked", d + ".json")
    booked = load(bp, {})
    changed = False
    jikan = load(os.path.join(ROOT, "state", "reel_jikan.json"), {}).get(d) or {}  # その日だけ時刻を変える {"日付": {"twitter": "15:00"}}
    for svc, hhmm in REEL_SNS:
        hm = jikan.get(svc) or hhmm or spec.get("time") or "07:30"
        due = datetime.fromisoformat(f"{d}T{hm}:00+09:00")
        mins = (due - now).total_seconds() / 60
        key = "reel_" + svc
        rec = booked.get(key) or {}
        if rec.get("id") and rec.get("url") != url and mins > 10:  # 動画を作り直した → 古い予約を消して入れ直す
            try:
                r = gql(DELETE, {"i": {"id": rec["id"]}}).get("deletePost") or {}
                if "Error" in str(r.get("__typename", "")):
                    raise RuntimeError(r.get("__typename"))
            except Exception as e:
                rec["error"] = "古い予約を消せない：" + str(e)[:200]
                booked[key], changed = rec, True
                continue
            rec = {"replaced": rec["id"]}
        if rec.get("id") or rec.get("tries", 0) >= 3 or not (5 < mins <= REEL_LEAD):
            continue
        texts = reel_texts(spec, svc, d)
        if not texts:
            rec["error"] = "文が X の280に入らない"
            booked[key], changed = rec, True
            continue
        rec["tries"] = rec.get("tries", 0) + 1
        try:
            p = create(svc, texts, due.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
                       topic=spec.get("tab") if svc == "threads" else None, video=url)
            rec.update({"id": p["id"], "url": url, "time": due.strftime("%H:%M"), "texts": texts,
                        "at": now.isoformat(timespec="seconds")})
            rec.pop("error", None)
        except Exception as e:
            rec["error"] = str(e)[:300]
        booked[key], changed = rec, True
        print(f"リール {svc} {d}：{rec}")
    if changed:
        os.makedirs(os.path.dirname(bp), exist_ok=True)
        json.dump(booked, open(bp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def setsuyaku(now):
    """回数を節約する間か（config の setsuyaku_until まで。Buffer の30日の枠が戻る日）"""
    return now.date().isoformat() <= CFG.get("setsuyaku_until", "")


def after(now):
    """きのう〜あすの予約が出たか・失敗したかを書く（失敗は見回りが朝いちばん上に出す）"""
    if not os.environ.get("BUFFER_API_KEY"):
        return
    # 回数の節約：出たかの確かめは前の確かめから11時間あける（12/19 は3時間ごと→12/22 1日2回）。残りが250を切ったら1日1回
    old = load(KAISU, {})
    left = kaisu()
    try:
        if now - datetime.fromisoformat(old["at"]) < timedelta(hours=20 if setsuyaku(now) or (left is not None and left < 250) else 11):
            return
    except (KeyError, ValueError):
        pass
    s = (now - timedelta(days=1)).replace(hour=0, minute=0).astimezone(timezone.utc)
    e = (now + timedelta(days=1)).replace(hour=23, minute=59).astimezone(timezone.utc)
    z = lambda t: t.isoformat().replace("+00:00", "Z")
    d = gql(POSTS, {"o": CFG["organizationId"], "ch": list(CFG["channels"].values()), "s": z(s), "e": z(e)})
    rows = [x["node"] for x in d["posts"]["edges"] or []]
    out = {"at": now.isoformat(timespec="seconds"), "error": [r for r in rows if r["status"] == "error"],
           "count": {k: sum(r["status"] == k for r in rows) for k in ("scheduled", "sent", "error")}}
    out["kaisu"] = load(KAISU, {}).get("kaisu", {})
    os.makedirs(os.path.join(ROOT, "state"), exist_ok=True)
    json.dump(out, open(KAISU, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"Buffer：{out['count']}")


def test(now):
    """鍵と形の確かめ：Threads と X に下書き（出ない）を1本ずつ作る。作った下書きは人が消す"""
    due = (now + timedelta(days=2)).replace(hour=4, minute=0, second=0, microsecond=0)
    due_utc = due.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    img = "https://oreusa.github.io/usagi-fudosan-media/media/post/kaitai-ranking.jpg"
    for svc in ("threads", "twitter"):
        texts = ["【予約係の試し】これは出ない下書きです", "2本目の試し https://kansai.townnote.app/?f=th-test-0000a"]
        p = create(svc, texts, due_utc, topic="大阪" if svc == "threads" else None, image=img, alt="試し", draft=True)
        print(f"試しの下書き {svc}: {p}")


if __name__ == "__main__":
    now = datetime.now(JST)
    if "--reel-text" in sys.argv:  # 文だけ見る：python3 tools/book/book.py --reel-text 2026-11-18
        d = sys.argv[-1]
        sp = load(os.path.join(ROOT, "ig", "reels", d + ".json"), {})
        for svc, _ in REEL_SNS:
            for t in reel_texts(sp, svc, d):
                print(f"--- {svc} ({x_weight(t) if svc == 'twitter' else len(t)})\n{t}")
        sys.exit(0)
    if "--test" in sys.argv:
        test(now)
        sys.exit(0)
    for d in (now.date(), now.date() + timedelta(days=1)):
        book_day(d.isoformat(), now)
        if CFG.get("machine_booking") and os.environ.get("BUFFER_API_KEY"):
            try:
                book_reel_sns(d.isoformat(), now)
            except Exception as e:
                print(f"リールの X・Threads 予約×：{e}")
    try:
        after(now)
    except Exception as e:
        print(f"出たかの確かめができない：{e}")
