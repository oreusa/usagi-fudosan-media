"""11/20 owner「検索ヒットなるように頑張りたい」→ 新しいページ（shin）は中身を全部 JS で描くので、HTML だけを読む検索の機械には
題の1行しか見えず、1件ページ（/o/）・街のページ（/machi/）・開店閉店のページへのリンクも無かった。
各ページの下に「一覧」（たたんだ details）を HTML のまま書く。見えている中身と同じ物だけ（隠しの文字ではない）。
関西 tools/shin/ix.py と関東 akari scripts/shin/ix.py は同じ物（片方を直したら両方）。"""
import os, html, re, glob

_AO = {}


def _kr(v, n):
    """12/12 変さがし：字数で切る時は 区切り（。、・）で止め、かっこの片割れを残さない（「600円（入園料」）。"""
    v = str(v or "")
    if len(v) > n:
        v = v[:n]
        m = re.search(r"[。、・／][^。、・／]*$", v)
        if m and m.start() >= n * 0.4: v = v[:m.start()]
    if v.count("（") + v.count("(") > v.count("）") + v.count(")"):
        v = v[:max(v.rfind("（"), v.rfind("("))]
    return v.rstrip("・、（( ／")

def _all_o(root, sub="o"):
    """公開フォルダの /o/ などの1件ページ（noindex でない物）→ {id: (名前, 府県)}"""
    if (root, sub) in _AO: return _AO[(root, sub)]
    out = {}
    for f in glob.glob(os.path.join(root, sub, "*.html")):
        try: h = open(f, encoding="utf-8").read(30000)
        except Exception: continue
        if 'content="noindex' in h: continue
        m = re.search(r"<title>([^<]*)</title>", h)
        if not m: continue
        t = html.unescape(m.group(1)).split("｜")
        fu = re.search(r"（([^（）]{2,4}?[都道府県])", m.group(1))
        out[os.path.basename(f)[:-5]] = (t[0].strip(), fu.group(1) if fu else "")
    _AO[(root, sub)] = out
    return out

E = lambda s: html.escape(str(s or ""), quote=True)
W = "月火水木金土日"


def _md(d):
    try:
        y, m, dd = d[:10].split("-"); return f"{int(m)}/{int(dd)}"
    except Exception:
        return ""


def _li(href, t, sub):
    a = f'<a href="{E(href)}">{E(t)}</a>' if href else f"<b>{E(t)}</b>"
    return f"<li>{a}{('<span>' + E(sub) + '</span>') if sub else ''}</li>"


def _ix_body(name, data, root):
    """root＝公開フォルダ（links か site）。リンク先のファイルがある時だけリンクにする"""
    if not isinstance(data, dict): return ""
    has = lambda p: os.path.exists(os.path.join(root, p.strip("/") + ".html")) or os.path.exists(os.path.join(root, "shin", p.strip("/") + ".html"))  # 11/30 新しい土台だけにある1件ページ（/christmas/<id> など）
    rows, label = [], ""
    items = data.get("items") if isinstance(data.get("items"), list) else None
    if items and isinstance(items[0], dict):
        if name.startswith("kaiten"): label = "開店・閉店の一覧"
        elif name.startswith("ranking"): label = "ランキングの一覧"
        elif name.startswith("hatsumode"): label = "初詣の一覧"
        elif name.startswith("illumination"): label = "イルミネーションの一覧"
        elif name.startswith("koyo"): label = "紅葉の一覧"
        elif name.startswith("tomari"): label = "泊まりで行くおでかけの一覧"
        elif name.startswith("ima"): label = "いまから行けるおでかけの一覧"
        elif name.startswith("hatsuuri"): label = "初売り・福袋の一覧"
        elif name.startswith("nenmatsu"): label = "年末年始のごみ・役所の一覧"
        elif name.startswith("christmas"): label = "クリスマスの催しの一覧"
        elif name.startswith("toshikoshi"): label = "除夜の鐘・年越しの一覧"
        else: label = "このページのおでかけ一覧"
        pg = data.get("page") if isinstance(data.get("page"), dict) else {}
        if pg.get("p"): items = [x for x in items if x.get("p") == pg["p"]]  # 府県・都県のページはその府県だけ（JS の絞り込みと同じ）
        if name.startswith("ima"):  # 12/18 手本スレッド：/ima の下の一覧に、きょう休み（月曜休館など）の所が残っていた（上のカードは外れる）→ 同じ休館の決まり（kyukan.shut）で外す
            try:
                import sys as _s, datetime as _dt
                _s.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                import kyukan as _ky
                _td = (_dt.datetime.utcnow() + _dt.timedelta(hours=9)).date()
                items = [x for x in items if not _ky.shut(x.get("dy") or "", x.get("cl") or "", _td)]
            except Exception as _e:
                print("ix ima 休館の絞り", _e)
        for x in items[:1500]:  # 12/11 初売りが455館になり、400より後の55ページが HTML のどこからもたどれなかった
            t = x.get("t")
            if not t: continue
            href = ""
            if x.get("o") and has("/o/" + x["o"]): href = "/o/" + x["o"]
            elif name.startswith("kaiten") and x.get("id") and has("/kaiten/" + x["id"]): href = "/kaiten/" + x["id"]
            # 11/30 初詣・年末年始・クリスマス・年越し・初売り・変わる日の1件ページ（/<種類>/<id>）も HTML でリンク（JS だけで、迷子だった）
            elif x.get("sp") and has(x["sp"]): href = x["sp"]
            elif x.get("id") and has("/" + name.split("-")[0] + "/" + str(x["id"])): href = "/" + name.split("-")[0] + "/" + str(x["id"])
            when = x.get("d") or ((f"{_md(x['s'])}〜" if x.get("s") else "") + (_md(x["e"]) if x.get("e") else ""))
            if when and when.endswith("〜"): when = when + "（公式で確認）"
            place = x.get("v") or x.get("a") or ""
            sub = "・".join(v for v in (x.get("p", ""), _kr(place, 40), when) if v)
            # 11/29 泊まりは近くの宿と1文も HTML に（JS が無い時・検索に見える字。関東と同じ量に）
            if name.startswith("tomari"): sub = "・".join(v for v in (sub, x.get("hk", ""), _kr(x.get("ds"), 80)) if v)
            else:
                # 11/30 検索の表示が 1/6 に落ちた（11/19〜23 に一覧を JS で描く形にした後・HTML の字が 3,707→311）→ 画面のカードと同じ事実（時間・無料・見ごろ・1文）を HTML にも
                sub = "・".join(v for v in (sub, ("時間 " + x["h"]) if x.get("h") else "", "入場無料" if x.get("f") == 1 else "",
                                            ("見ごろ " + str(x["pk"])) if x.get("pk") else "", _kr(x.get("ds"), 90)) if v)
            rows.append(_li(href, t, sub))
    elif isinstance(data.get("cats"), list) and data["cats"] and isinstance(data["cats"][0], dict):
        # 12/5 日用品の値段くらべ・ふるさと納税は HTML の字が題だけ（37字・49字）で検索に「薄い」と見られていた
        # → 画面のカードと同じ事実（種類・くらべた数・安い順の上位3つの名前と値段）を HTML にも。お金のリンクは足さない（画面の1か所のまま）
        fur = data.get("kind") == "furu" or "title" in data["cats"][0]
        label = "ふるさと納税の返礼品くらべの一覧" if fur else "日用品の値段くらべの一覧（送料込みの安い順）"
        for c in data["cats"]:
            nm = c.get("title") if fur else c.get("nm")
            if not nm: continue
            top = (c.get("top") if fur else c.get("o")) or []
            bits = []
            for x in top[:3]:
                n = re.sub(r"\s+", " ", str(x.get("name") if fur else x.get("n") or "")).strip()[:46]
                pr = x.get("price") if fur else x.get("p")
                per = x.get("per") if fur else x.get("u")
                if not n or not pr: continue
                bits.append(f"{n} {int(pr):,}円" + (f"（{c.get('unit')}あたり{per:g}{'%' if fur else '円'}）" if per and not fur else (f"（寄付1万円あたり{per:g}{c.get('unit', '')}）" if per and fur else "")))
            sub = "・".join(v for v in ((f"{c['seen']}件をくらべた" if c.get("seen") else ""), " ／ ".join(bits)) if v)
            rows.append(_li("", nm, sub))
    elif data.get("kind") == "honto" and isinstance(data.get("rows"), list):
        # 11/22 本当に安い？：品名と、記録の事実の1文
        label = "記録している日用品の一覧"
        for x in data["rows"]:
            if x.get("n"): rows.append(_li("", x["n"], x.get("why", "")))
    elif isinstance(data.get("towns"), list):
        label = "街の一覧（家と土地の相場）"
        for x in data["towns"]:
            if not x.get("id") or not x.get("n"): continue
            href = "/machi/" + x["id"] if has("/machi/" + x["id"]) else ""
            rows.append(_li(href, x["n"], x.get("p", "")))
    elif isinstance(data.get("ft"), list):
        # 表紙：サイトの中身（足の案内と同じ分け方）と、いま載っているおでかけ
        label = "このサイトの中身"
        for grp in data["ft"]:
            if not (isinstance(grp, list) and len(grp) == 2): continue
            for t, u in grp[1]:
                rows.append(_li(u, t, grp[0]))
        for x in ((data.get("od") or {}).get("ph") or [])[:20]:
            if x.get("o") and has("/o/" + x["o"]): rows.append(_li("/o/" + x["o"], x.get("t", ""), "・".join(v for v in (x.get("p", ""), (_md(x["e"]) + "まで") if x.get("e") else "") if v)))
    # 11/30 府県のおでかけのページには、その府県の1件ページ（検索に出す物）を全部リンクする。
    # 日程が発表前のイルミなどは一覧の JS に出ず、どこからもリンクされない1件ページが21枚あった（検索に載らない元）
    if name.startswith("odekake") and items is not None:
        pg0 = data.get("page") if isinstance(data.get("page"), dict) else {}
        pf = pg0.get("p") or ""
        done = set(re.findall(r'href="/o/([0-9a-f]{8})"', "".join(rows)))
        for oid, (t, fu) in sorted(_all_o(root).items(), key=lambda kv: kv[1][0]):
            if oid in done or (pf and not fu.startswith(pf)): continue
            rows.append(_li("/o/" + oid, t, fu))
    # 12/6 開店の一覧から「今週オープンのお店」へ（JS の上のボタンだけで、HTML からたどれなかった）
    if name.split(".")[0] == "kaiten" and has("/kaiten-week"): rows.insert(0, _li("/kaiten-week", "今週オープンのお店", "日付順のまとめ"))
    # 11/30 開店の一覧には、一覧から外れた（日が過ぎた）けれど検索に出している1店ページも
    if name.split(".")[0] == "kaiten":
        done = set(re.findall(r'href="/kaiten/([0-9]{8}-[0-9a-f]{6})"', "".join(rows)))
        for kid, (t, fu) in sorted(_all_o(root, "kaiten").items(), reverse=True):
            if kid not in done: rows.append(_li("/kaiten/" + kid, t, fu))
    # 11/30 府県ごとのイルミ・紅葉のページは MENU（JS）からしかたどれなかった → 同じ種類の府県のページを HTML でも
    for kind, lab in (("illumination", "イルミネーション"), ("koyo", "紅葉")):
        if name.startswith(kind):
            for sl, ja in (("osaka", "大阪"), ("kyoto", "京都"), ("hyogo", "兵庫"), ("nara", "奈良"), ("shiga", "滋賀"), ("wakayama", "和歌山"),
                           ("tokyo", "東京"), ("kanagawa", "神奈川"), ("saitama", "埼玉"), ("chiba", "千葉"), ("ibaraki", "茨城"), ("tochigi", "栃木"), ("gunma", "群馬"), ("muryo", "無料")):
                pth = f"/{kind}-{sl}"
                if pth != "/" + name and has(pth): rows.append(_li(pth, f"{ja}の{lab}", "府県ごとの一覧" if sl != "muryo" else "無料で見られる所"))
    # 11/30 業者さま・士業の先生方へのページは、どの一覧からもたどれなかった → 家と土地の入口（ie）から HTML で
    if name == "ie":
        for pth in [p for p in sorted("/" + f[:-5] for f in os.listdir(root) if re.match(r"uru-[a-z0-9-]+\.html$", f))] + ["/gyosha", "/gyosha-jikka", "/gyosha-kyoyu", "/gyosha-saikenchiku", "/gyosha-shakuchi", "/gyosha-urenokori"]:  # 12/12 売るガイドも
            if has(pth):
                try: tt = html.unescape(re.search(r"<title>([^<｜]*)", open(os.path.join(root, ("shin" + pth) if os.path.exists(os.path.join(root, "shin" + pth + ".html")) else pth.strip("/")) + ".html", encoding="utf-8").read()).group(1)).strip()
                except Exception: tt = "業者さま・士業の先生方へ"
                rows.append(_li(pth, tt, "大阪・兵庫で家を売る" if pth.startswith("/uru-") else "業者さま・士業の先生方へ"))
    # 12/6 関連（page.also）も HTML でリンク（JS だけで、/cake が迷子だった）
    _pg = data.get("page") if isinstance(data.get("page"), dict) else {}
    _done = set(re.findall(r'href="([^"]+)"', "".join(rows)))
    for _a in (_pg.get("also") or []):
        if isinstance(_a, (list, tuple)) and len(_a) >= 2 and str(_a[1]).startswith("/") and _a[1] not in _done and has(_a[1]):
            rows.append(_li(_a[1], _a[0], "関連のページ")); _done.add(_a[1])
    if not rows: return ""
    # 11/30 ページの題・見出しの1文（画面の一番上と同じ）も一覧の頭に HTML で
    pg = data.get("page") if isinstance(data.get("page"), dict) else {}
    head = ""
    if pg.get("h1"):
        tp = pg.get("top") if isinstance(pg.get("top"), dict) else {}
        tr = "・".join(f"{a}：{b}" for a, b in (tp.get("r") or []) if a and b)
        head = (f'<p><b>{E(pg["h1"])}</b>{("（" + E(pg.get("sub")) + "）") if pg.get("sub") else ""}'
                + (f'。{E(tp.get("h"))}' if tp.get("h") else "") + (f'（{E(tr)}）' if tr else "") + (f'。{E(tp.get("n"))}' if tp.get("n") else "") + "</p>")
    # 表紙は同じリンクが画面に描かれる（足の案内）ので、HTML の写しは見せない（JS が無い時の案内だけ）
    cls = "ix ixh" if isinstance(data.get("ft"), list) and not items else "ix"
    # 12/14 夜 UIUX：年末年始の一覧に初売り・初詣・おでかけの行が混ざり『99件』と市区町の数がずれていた → 市区町（/nenmatsu/ の1件ページ）だけ数え、ほかは『ほか関連N件』
    cnt = f"{len(rows)}件"
    if name.startswith("nenmatsu"):
        _m = sum(1 for r in rows if 'href="/nenmatsu/' in r)
        if _m and _m < len(rows): cnt = f"{_m}市区町村・ほか関連{len(rows) - _m}件"
    return (f'<section class="{cls}" aria-label="{E(label)}"><details><summary>{E(label)}（{cnt}）</summary>'
            f'{head if items else ""}<ul>{"".join(rows)}</ul></details></section>')



def week(items, kt, tw, cats, td, area):
    """12/6 Search Console：両方のトップが「Google に登録されていない」。トップの HTML の字は 500字ほど（リンクの一覧だけ）で、
    中身は全部 JS の絵とボタン → 今週の中身（週末のおでかけ・もうすぐ開く店・地価・日用品の値段）を、画面と同じ事実で HTML にも。
    items＝おでかけ（s・e・t・p・v・o・h・f・ds）、kt＝開店（w・t・d・p・a・sp・hk）、tw＝地価の上がった街（n・r・id）、cats＝日用品（nm・unit・seen・o[n,p]）"""
    import datetime as _d
    try: t0 = _d.date.fromisoformat(td)
    except Exception: t0 = _d.date.today()
    sat = t0 + _d.timedelta(days=(5 - t0.weekday()) % 7)
    if t0.weekday() == 6: sat = t0 - _d.timedelta(days=1)
    sun = sat + _d.timedelta(days=1)
    S, U = sat.isoformat(), sun.isoformat()
    md = lambda d: f"{d.month}/{d.day}"
    g = []
    ev = [x for x in (items or []) if x.get("t") and x.get("s") and x.get("e") and x["s"] <= U and x["e"] >= S]
    ev.sort(key=lambda x: (-(x.get("vb") or 0), x["e"]))
    rows, seen = [], set()
    for x in ev:
        if x["t"] in seen: continue
        seen.add(x["t"])
        when = (("〜" + _md(x["e"])) if x["s"] <= S else (_md(x["s"]) + "〜" + _md(x["e"])))
        sub = "・".join(v for v in (x.get("p", ""), _kr(x.get("v") or x.get("a"), 30), when, ("時間 " + x["h"]) if x.get("h") else "", "入場無料" if x.get("f") == 1 else "", _kr(x.get("ds"), 70)) if v)
        rows.append([x["t"], ("/o/" + x["o"]) if x.get("o") else "", sub])
        if len(rows) >= 24: break
    if rows: g.append([f"今週末（{md(sat)}・{md(sun)}）に行ける{area}のおでかけ", f"{len(ev)}件のうち、人気の順に{len(rows)}件。日と時間は公式の発表から。", rows])
    rows = []
    for x in sorted((kt or []), key=lambda x: str(x.get("id") or x.get("sp") or "")):
        if x.get("w") != "soon" or not x.get("t"): continue
        rows.append([x["t"], x.get("sp") or "", "・".join(v for v in (x.get("d", ""), x.get("p", ""), _kr(x.get("a"), 30), _kr(x.get("hk"), 70)) if v)])
        if len(rows) >= 20: break
    if rows: g.append([f"もうすぐ開く{area}のお店", f"これから開店・期間限定で開くお店 {sum(1 for x in (kt or []) if x.get('w') == 'soon')}件から、日が近い順に。", rows])
    rows = [[f"{i + 1}位 {t['n']}", ("/machi/" + t["id"]) if t.get("id") else "", f"住宅地の地価 1年で {t['r']:+g}%"] for i, t in enumerate((tw or [])[:5]) if t.get("n") and t.get("r") is not None]
    if rows: g.append([f"{area}で地価が上がった街", "令和8年地価公示（2026年1月1日時点）の住宅地の平均の変動率。", rows])
    rows = []
    for c in (cats or []):
        o = (c.get("o") or [None])[0]
        if not c.get("nm") or not o or not o.get("p"): continue
        n = re.sub(r"\s+", " ", str(o.get("n") or "")).strip()[:40]
        rows.append([c["nm"], "/okaimono", f"いちばん安かった物 {int(o['p']):,}円（送料込み）" + (f"・{c['unit']}あたり{o['u']:g}円" if o.get("u") and c.get("unit") else "") + (f"・{n}" if n else "") + (f"・{c['seen']}件をくらべた" if c.get("seen") else "")])
        if len(rows) >= 12: break
    if rows: g.append(["日用品のいちばん安い値段（送料込み）", "楽天・Yahoo!・Amazon を毎日くらべた結果から。", rows])
    return {"h": f"今週の{area}のまとめ（{md(t0)} 更新）", "g": g} if g else None


def _wk_html(wk, root):
    if not isinstance(wk, dict) or not wk.get("g"): return ""
    has = lambda p: bool(p) and (p == "/okaimono" or os.path.exists(os.path.join(root, p.strip("/") + ".html")) or os.path.exists(os.path.join(root, "shin", p.strip("/") + ".html")))
    out = []
    for lab, lead, rows in wk["g"]:
        out.append(f"<h3>{E(lab)}</h3><p>{E(lead)}</p><ul>" + "".join(_li(h if has(h) else "", html.unescape(str(t)), html.unescape(str(sub))) for t, h, sub in rows) + "</ul>")
    return f'<section class="ix wk" aria-label="{E(wk["h"])}"><details><summary>{E(wk["h"])}</summary>{"".join(out)}</details></section>'


def ix_html(name, data, root):
    wk = _wk_html(data.get("wk"), root) if isinstance(data, dict) else ""
    return wk + _ix_body(name, data, root)

def pre_html(data):
    """読み物のページ（data に html がある物）は、#app の中に同じ文を HTML のまま置く（JS が描くと入れ替わる）"""
    if not isinstance(data, dict) or not isinstance(data.get("html"), str) or not data["html"].strip(): return ""
    return f'<article class="pre"><h1>{E(data.get("h1", ""))}</h1>{data["html"]}</article>'


def answers(items, td, ok=None, n=5):
    """12/17 owner「HPリニューアル」見本：表紙の1画面目に「今日・今週末」の答え（日・時間・場所・料金）をカードで。
    items＝おでかけ（s・e・t・p・v・h・f・o・vb）、ok(x, 日)＝その日に開いているか（tobi・開催日の表。False だけ外す）"""
    import datetime as _d
    try: t0 = _d.date.fromisoformat(td)
    except Exception: t0 = _d.date.today()
    sat = t0 + _d.timedelta(days=(5 - t0.weekday()) % 7)
    if t0.weekday() == 6: sat = t0 - _d.timedelta(days=1)
    sun = sat + _d.timedelta(days=1)
    S, U = sat.isoformat(), sun.isoformat()
    ok = ok or (lambda x, d: None)
    def row(x, days=""):
        r = {k: x[k] for k in ("t", "o", "p", "s", "e", "im") if x.get(k)}
        hm = __import__("re").search(r"\d{1,2}:\d\d\s*[-〜~～]\s*\d{1,2}:\d\d|\d{1,2}:\d\d", str(x.get("h") or ""))
        if hm: r["h"] = hm.group(0).replace(" ", "")  # 時間だけ（「月曜休館」などは出さない）
        v = x.get("v") or x.get("a")
        if v: r["v"] = _kr(v, 18)
        if x.get("f") == 1: r["f"] = 1
        if days: r["dd"] = days
        return r
    def rank(L):
        # 人気（vb）→ 写真がある（大きな催し）→ 時間が分かる。子ども教室など小さな催しが上に来ないように
        return sorted(L, key=lambda x: (-(x.get("vb") or 0) // 6, 0 if x.get("im") else 1, 0 if x.get("k") in ("light", "fes", "xmas", "art", "spot", "play", "shop") else 1, 0 if __import__("re").search(r"\d:\d\d", str(x.get("h") or "")) else 1, x["e"]))
    td_, seen, pp = [], set(), {}
    for x in rank([x for x in (items or []) if x.get("t") and x.get("s", "9") <= td <= x.get("e", "") and ok(x, td) is not False]):
        if x["t"] in seen or pp.get(x.get("p"), 0) >= 1: continue  # 府県・都県がかたよらないように1つずつ
        seen.add(x["t"]); pp[x.get("p")] = pp.get(x.get("p"), 0) + 1; td_.append(row(x))
        if len(td_) >= n: break
    we, seen, pp = [], set(), {}
    for x in rank([x for x in (items or []) if x.get("t") and x.get("s", "9") <= U and x.get("e", "") >= S]):
        if x["t"] in seen: continue
        ds = [w for w, d in (("土", S), ("日", U)) if x["s"] <= d <= x["e"] and ok(x, d) is not False]
        if not ds or pp.get(x.get("p"), 0) >= 1: continue
        seen.add(x["t"]); pp[x.get("p")] = pp.get(x.get("p"), 0) + 1; we.append(row(x, "・".join(ds)))
        if len(we) >= n: break
    n_td = sum(1 for x in (items or []) if x.get("s", "9") <= td <= x.get("e", "") and ok(x, td) is not False)
    n_we = sum(1 for x in (items or []) if x.get("s", "9") <= U and x.get("e", "") >= S)
    return {"td": td_, "we": we, "sat": f"{sat.month}/{sat.day}", "nt": n_td, "nw": n_we, "d": td}
