"""11/20 owner「検索ヒットなるように頑張りたい」→ 新しいページ（shin）は中身を全部 JS で描くので、HTML だけを読む検索の機械には
題の1行しか見えず、1件ページ（/o/）・街のページ（/machi/）・開店閉店のページへのリンクも無かった。
各ページの下に「一覧」（たたんだ details）を HTML のまま書く。見えている中身と同じ物だけ（隠しの文字ではない）。
関西 tools/shin/ix.py と関東 akari scripts/shin/ix.py は同じ物（片方を直したら両方）。"""
import os, html, re, glob, json

_AO = {}


def _basho(v, n):
    """場所の文を30字ほどに。「参加無料、通常入館料別（…）」は「参加無料」で切れて、入館料が要らないように読めていた → 切る前に短い形へ"""
    m = re.sub(r"(参加無料)[、。・]?\s*(?:（?)(?:ほかに|通常|別に)?(入館料|入園料|観覧料)(?:は|が)?(?:別|要る)", r"\1（\2は別）", v or "")
    return _kr(m, n + 14 if m != v else n)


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
        elif re.sub(r"\.html$", "", name) in ("setsubun", "ebisu", "ume", "ichigo", "hina", "tondo", "dezome", "tenrankai", "yuki", "valentine", "tokubetsu"): label = f"{(data.get('page') or {}).get('h1', '')}の一覧"
        elif name.startswith("present"): label = "プレゼントの一覧"
        elif name.startswith("kawaru"): label = "変わる予定の一覧"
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
        # 12/28 夜：無料イルミの折りたたみの一覧に、有料の所（長居のチームラボなど）が混ざっていた → 画面のカードと同じく無料だけ
        if isinstance(data.get("page"), dict) and data["page"].get("free"): items = [x for x in items if x.get("f") == 1]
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
            if not x.get("d") and x.get("s") and x.get("s") == x.get("e"): when = _md(x["s"])  # 12/27 1日だけの催しが「2/3〜2/3」と出ていた
            if x.get("bg") in ("昨年の案内", "例年の案内"): when += f"（時間は{x['bg']}）"  # 12/27 夜：春日大社の昨年の時間が、一覧の文では今年の時間に見えた
            if when and when.endswith("〜"): when = when + "（公式で確認）"
            place = x.get("v") or x.get("a") or ""
            sub = "・".join(v for v in (x.get("p", ""), _basho(place, 40), when) if v)
            # 11/29 泊まりは近くの宿と1文も HTML に（JS が無い時・検索に見える字。関東と同じ量に）
            if name.startswith("tomari"): sub = "・".join(v for v in (sub, x.get("hk", ""), _kr(x.get("ds"), 80)) if v)
            else:
                # 11/30 検索の表示が 1/6 に落ちた（11/19〜23 に一覧を JS で描く形にした後・HTML の字が 3,707→311）→ 画面のカードと同じ事実（時間・無料・見ごろ・1文）を HTML にも
                sub = "・".join(v for v in (sub, ("時間 " + x["h"]) if x.get("h") else "", "入場無料" if x.get("f") == 1 else "",
                                            ("見ごろ " + str(x["pk"])) if x.get("pk") else "", _kr(x.get("ds"), 90)) if v)
                # 12/26 Bing・Yahoo から来る人の多くは「除夜の鐘・初詣・初売り」で着くのに、題で約束した時間・料金・初売りの日が HTML の一覧に無かった（JS のカードにだけあった）→ 同じ事実を HTML にも
                if re.match(r"(toshikoshi|hatsumode|hatsuuri|nenmatsu)\b", name):
                    rw = {r[0]: r[1] for r in (x.get("rows") or []) if isinstance(r, (list, tuple)) and len(r) == 2}
                    sub = "・".join(v for v in (sub, _kr(re.sub(r"\s+", " ", x.get("hk") or rw.get("時間") or ""), 70), _kr(rw.get("人数・料金"), 60)) if v)
                # 12/26 季節のまとめ（十日えびす・節分 など）も、時間が場所の欄に書かれていない催しは「時間」の行から足す
                elif re.match(r"(ebisu|setsubun|ume|ichigo|hina|tondo|dezome|tenrankai|yuki|valentine|tokubetsu)\b", name) and not x.get("h") and not re.search(r"\d(:\d\d|時)", place):
                    ji = next((r[1] for r in (x.get("rows") or []) if isinstance(r, (list, tuple)) and len(r) == 2 and r[0] == "時間"), "")
                    if ji: sub += "・時間 " + _kr(re.sub(r"\s+", " ", ji), 60)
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
                n = re.sub(r"\s+", " ", str(x.get("name") if fur else x.get("n") or "")).strip()
                if fur:   # 12/27 46字で切ると「500ml×42本」が「500ml×4」に見えた → 名前は量の手前まで、量は調べた値で
                    am = str(x.get("amt") or "") + ("袋" if re.search(r"kg×\d+$", str(x.get("amt") or "")) else "")
                    n = re.split(r"\s*(?:精米|無洗米|合計|ラベルレス|シングル|ダブル|[／|(（]|\d+(?:\.\d+)?\s*(?:kg|ml|mL|L|m|ロール)(?![a-zA-Z相]))", n)[0].strip() or n[:24]
                    n = " ".join(v for v in (str(x.get("shop") or ""), n[:40], am) if v)
                else: n = n[:46]
                pr = x.get("price") if fur else x.get("p")
                per = x.get("per") if fur else x.get("u")
                if not n or not pr: continue
                bits.append(f"{n} {int(pr):,}円" + (f"（{c.get('unit')}あたり{per:g}{'%' if fur else '円'}）" if per and not fur else (f"の寄付（1万円あたり{per:g}{c.get('unit', '')}）" if per and fur else "")))
            sub = "・".join(v for v in ((f"{c['seen']}件をくらべた" if c.get("seen") else ""), " ／ ".join(bits)) if v)
            rows.append(_li("", nm, sub))
    elif data.get("kind") == "honto" and isinstance(data.get("rows"), list):
        # 11/22 本当に安い？：品名と、記録の事実の1文
        label = "記録している日用品の一覧"
        for x in data["rows"]:
            if x.get("n"): rows.append(_li("", x["n"], x.get("why", "")))
    elif isinstance(data.get("towns"), list):
        label = "街・駅のまわりの相場と、売る前に読むページ"  # 12/23 街だけでなく駅と案内も並ぶので名前を合わせた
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
    if name.split(".")[0] == "kaiten" and has("/kaiten/kouji"): rows.insert(0, _li("/kaiten/kouji", "あの工事、何ができる？", "役所の公開書類から"))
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
    if not label: label = "ほかのページ"  # 1/2 催しが0件になった紅葉のページで「（7件）」とだけ出ていた
    cnt = f"{len(rows)}件"
    if name.startswith("nenmatsu"):
        _m = sum(1 for r in rows if 'href="/nenmatsu/' in r)
        if _m and _m < len(rows): cnt = f"{_m}市区町村・ほか関連{len(rows) - _m}件"
    else:  # 12/27 「節分の一覧（31件）」のうち10件はほかのページへのリンクだった（題は21件）→ 分けて数える
        _k = sum(1 for r in rows if re.search(r"(関連のページ|府県ごとの一覧|無料で見られる所)</", r))
        if 0 < _k < len(rows): cnt = f"{len(rows) - _k}件・ほかのページ{_k}枚"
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
        when = _md(x["s"]) if x["s"] == x["e"] else (("〜" + _md(x["e"])) if x["s"] <= S else (_md(x["s"]) + "〜" + _md(x["e"])))
        sub = "・".join(v for v in (x.get("p", ""), _basho(x.get("v") or x.get("a"), 30), when, ("時間 " + x["h"]) if x.get("h") else "", "入場無料" if x.get("f") == 1 else "", _kr(x.get("ds"), 70)) if v)
        rows.append([x["t"], ("/o/" + x["o"]) if x.get("o") else "", sub, x.get("im") or ""])  # 4つ目＝写真（12/19 第3案の今週末の写真カード）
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


K3_OK = []


def _wb(t):
    """12/19 第3案：題は字の種類（漢字・ひらがな・カタカナ・英数）の変わり目だけで折る（\u200b を入れ、CSS は keep-all）"""
    def k(c):
        if re.match(r"[\u4e00-\u9fff々]", c): return 1
        if re.match(r"[\u3040-\u309f]", c): return 2
        if re.match(r"[\u30a0-\u30ffー]", c): return 3
        if re.match(r"[A-Za-z0-9]", c): return 4
        return 0
    o, p = "", -1
    for c in str(t or ""):
        q = k(c)
        if p > 0 and q > 0 and q != p and not re.match(r"[ーッっャュョゃゅょァィゥェォ]", c): o += "\u200b"
        o += c; p = q
    return o


def _warm(root, src):
    """[赤橙の画素の割合（紅葉・夕焼け）, 緑の画素の割合（夏の緑・花畑）]。PIL が無い組み立て（kaiten-collect）は前に測った値（links/shin/photo_warm.json）を使う"""
    pj = os.path.join(root, "shin", "photo_warm.json")
    global _WARM
    if "_WARM" not in globals():
        try: _WARM = json.load(open(pj, encoding="utf-8"))
        except Exception: _WARM = {}
    if isinstance(_WARM.get(src), list): return _WARM[src]
    try:
        from PIL import Image
        im = Image.open(os.path.join(root, src.lstrip("/"))).convert("RGB").resize((40, 40))
        px = list(im.getdata())
        n = sum(1 for r, g, b in px if r > 110 and r > g * 1.3 and r > b * 1.6)
        import colorsys
        def _gr(r, g, b):
            h, sa, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            return 65 <= h * 360 <= 170 and sa > .25 and v > .25
        gn = sum(1 for r, g, b in px if _gr(r, g, b))  # 夏の緑・花畑の葉（冬の大きい枠に出さない。手本の見本の Festa LuCe 0.21 は通し、新緑のモネ展 0.24・チューリップ 0.50 は外す）
        _WARM[src] = [round(n / 1600, 3), round(gn / 1600, 3)]
        try: json.dump(_WARM, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
        except Exception: pass
        return _WARM[src]
    except Exception:
        return None


def _o_photo(root, href):
    """/o/ の1件ページの最初の写真（組み立て時に入れる・見る人の端末で取りに行かない）"""
    if not href.startswith("/o/"): return "", ""
    try: s = open(os.path.join(root, href.strip("/") + ".html"), encoding="utf-8").read()
    except Exception: return "", ""
    m = re.search(r'<img src="/assets/ph/([^"/]+)"', s)
    if not m: return "", ""
    big = "/assets/ph/" + m.group(1)
    sm = "/assets/ph/m/" + m.group(1)
    return big, (sm if os.path.exists(os.path.join(root, sm.lstrip("/"))) else big)


def _kouji(has):
    """12/25 ホーム：あの工事、何ができる？（関西 tools/kaiten/kouji.json・関東 data/kouji.json。予定の日が近い順に4か所）"""
    h = os.path.dirname(os.path.abspath(__file__))
    p = next((q for q in (os.path.join(h, "..", "kaiten", "kouji.json"), os.path.join(h, "..", "..", "data", "kouji.json")) if os.path.exists(q)), "")
    if not p or not has("/kaiten/kouji"): return ""
    import datetime
    td = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date().isoformat()
    xs = sorted((x for x in json.load(open(p, encoding="utf-8"))["items"] if x["d"] >= td and not x.get("kou") and has("/kaiten/kouji-" + x["id"])), key=lambda x: x["d"])[:4]
    if not xs: return ""
    E = html.escape
    return ('<div class="k3s"><div class="k3rh"><b>あの工事、何ができる？</b><a href="/kaiten/kouji">すべて</a></div><div class="k3g k3cal">'
            + "".join(f'<a href="/kaiten/kouji-{x["id"]}"><span class="k3d"><b>{int(x["d"][5:7])}月</b><small>{x["d"][:4]}年</small></span>'
                      f'<span class="k3tx"><em>{E(re.sub("^(大阪|横浜|さいたま)市(?=.)", "", x["city"]) + x["machi"])}</em><s>{E(x["mise"])}ができる予定</s></span></a>' for x in xs)
            + '</div><p class="k3note">役所が公開している届け出の書類から。月は、いちばん早く開く場合です</p></div>')


def _wk_html(wk, root):
    """12/19 owner「月に任せる」→ 第3案（手本 kanri/kaizou/mihon-1217/kaizen-1219/README-k3.md の 7）：
    今週末＝大きい写真1枚＋横の写真カード（字はすりガラスの板）・開店＝日めくり5行・地価＝棒5行・日用品＝値段5行。
    今までの文字の一覧は消さず「文字で全部みる」に畳む（Google 向けのリンクを減らさない）"""
    if not isinstance(wk, dict) or not wk.get("g"): return ""
    has = lambda p: bool(p) and (p == "/okaimono" or os.path.exists(os.path.join(root, p.strip("/") + ".html")) or os.path.exists(os.path.join(root, "shin", p.strip("/") + ".html")))
    out = []
    for lab, lead, rows in wk["g"]:
        out.append(f"<h3>{E(lab)}</h3><p>{E(lead)}</p><ul>" + "".join(_li(h if has(h) else "", html.unescape(str(t)), html.unescape(str(sub))) for t, h, sub, *_ in rows) + "</ul>")
    m = re.match(r"今週の(.+?)のまとめ（(.+?) 更新）", wk.get("h", ""))
    area, upd = (m.group(1), m.group(2)) if m else ("", "")
    try:
        import datetime as _d
        mon = (_d.datetime.utcnow() + _d.timedelta(hours=9)).month
    except Exception: mon = 12
    _ng = set()
    for _d0 in (os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))):
        try: _ng = set((json.load(open(os.path.join(_d0, "photo_ok.json"), encoding="utf-8")) or {}).get("kisetsu_ng", [])); break
        except Exception: pass
    U = lambda t: E(html.unescape(str(t)))
    sec = []
    for lab, lead, rows in wk["g"]:
        if lab.startswith("今週末"):
            ev = []
            for t, h, sub, *im in rows[:12]:
                if not has(h): continue
                im = (im or [""])[0]
                big, sm = (("/assets/ph/" + im, ("/assets/ph/m/" + im) if os.path.exists(os.path.join(root, "assets/ph/m", im)) else "/assets/ph/" + im)
                           if im and "/" not in im and os.path.exists(os.path.join(root, "assets/ph", im)) else _o_photo(root, h))
                if not big: continue
                sub = html.unescape(str(sub)); seg = sub.split("・")
                d = re.search(r"〜(\d+/\d+)", sub)
                ev.append({"t": html.unescape(str(t)), "h": h, "big": big, "sm": sm, "m": seg[0] + (f" · {d.group(1)} まで" if d else ""),
                           "w": _warm(root, big), "ng": os.path.basename(big).split(".")[0] in _ng})
            if not ev: continue
            win = mon in (12, 1, 2)
            okh = [x for x in ev if not x["ng"] and (not win or (x["w"] is not None and x["w"][0] < 0.18 and x["w"][1] < 0.22))]
            # 12/19 手本：横の列も冬の判定を通った写真を先に、当たる写真（紅葉・新緑）は列の最後へ
            ev = okh + [x for x in ev if x not in okh]
            _u = set(); ev = [x for x in ev if not (x["big"] in _u or _u.add(x["big"]))]  # 同じ写真は1回
            global K3_OK
            K3_OK = [x["sm"] for x in okh[1:]]  # ページ一覧の「おでかけ」の札（大きい1枚の次の冬の写真）
            card = lambda x, c, im: (f'<a class="{c}" href="{E(x["h"])}"><img src="{E(im)}" alt="" loading="lazy" decoding="async">'
                                     f'<span class="k3pl"><em>{U(_wb(x["t"]))}</em><s>{U(x["m"])}</s></span></a>')
            sec.append(f'<div class="k3s"><div class="k3rh"><b>今週末に行ける</b><a href="/odekake?w=we">すべて</a></div>'
                       + card(ev[0], "k3hero", ev[0]["big"]) + '<div class="k3sc">' + "".join(card(x, "k3pc", x["sm"]) for x in ev[1:]) + '</div></div>')
        elif lab.startswith("もうすぐ開く"):
            ks = []
            for t, h, sub, *_ in rows:
                sub = html.unescape(str(sub)); seg = sub.split("・")
                d = re.match(r"(\d+)/(\d+)（(.)）", sub)
                if not d: continue
                a = re.sub(r"^(東京都|北海道|大阪府|京都府|.{2,3}県)", "", seg[2] if len(seg) > 2 else "")
                # 12/23 「ららぽーと和泉 3階（和泉市」とかっこの途中で切れて出ていた → かっこの中が市から始まれば、そこから読む
                a = re.sub(r"^[^（(]*[（(](?:東京都|北海道|大阪府|京都府|.{2,3}県)?(?=[^（）()]{1,6}[市区町村])", "", a)
                c = re.match(r"^(.+?市.+?区|.+?[市区町村])", a)
                ks.append((int(d.group(1)) * 100 + int(d.group(2)) + (10000 if int(d.group(1)) < 6 and mon > 6 else 0), d, t, h, c.group(1) if c else (seg[1] if len(seg) > 1 else "")))
            ks.sort(key=lambda x: x[0])
            # 1/2 同じ日の同じ名前の店（LAVA が3つ）だけで5行埋まっていた → 1日2つまで・同じ名前は1つ。足りない時だけ残りで埋める
            nd, br, k2 = {}, set(), []
            for x in ks:
                b_ = re.split(r"[\s　]", re.sub(r"<[^>]+>", "", x[2]).strip())[0]
                if b_ in br or nd.get(x[0], 0) >= 2: continue
                br.add(b_); nd[x[0]] = nd.get(x[0], 0) + 1; k2.append(x)
            ks = k2 if len(k2) >= 5 else ks
            if not ks: continue
            sec.append('<div class="k3s"><div class="k3rh"><b>開店カレンダー</b><a href="/kaiten">すべて</a></div><div class="k3g k3cal">'
                       + "".join(f'<a href="{E(h) if has(h) or h.startswith("/kaiten") else "/kaiten"}"><span class="k3d"><b>{d.group(2)}</b><small>{d.group(1)}月（{E(d.group(3))}）</small></span>'
                                 f'<span class="k3tx"><em>{U(_wb(t))}</em><s>{E(c)}</s></span></a>' for _, d, t, h, c in ks[:5]) + '</div></div>')
            sec.append(_kouji(has))
        elif "地価" in lab:
            bs = []
            for t, h, sub, *_ in rows[:5]:
                v = re.search(r"([+-]?[\d.]+)%", html.unescape(str(sub)))
                if v: bs.append((re.sub(r"^\d+位 ", "", html.unescape(str(t))), h, float(v.group(1))))
            if not bs: continue
            mx = max(abs(x[2]) for x in bs) or 1
            sec.append(f'<div class="k3s"><div class="k3rh"><b>地価が上がった街</b><a href="{"/chika-kansai" if has("/chika-kansai") else "/fudosan-list"}">すべて</a></div><div class="k3g k3bars">'
                       + "".join(f'<a href="{E(h) if has(h) else "/fudosan-list"}"><span class="k3nm">{E(n)}</span><span class="k3bar"><i style="width:{max(4, round(abs(v) / mx * 100))}%"></i></span><b>{v:+g}%</b></a>' for n, h, v in bs)
                       + '</div><p class="k3note">住宅地の平均・1年の変わり方（令和8年地価公示）</p></div>')
        elif lab.startswith("日用品"):
            ps = []
            for t, h, sub, *_ in rows[:5]:
                sub = html.unescape(str(sub))
                y = re.search(r"([\d,]+)円", sub); u = re.search(r"[^・]*あたり[^・]*", sub)
                if y: ps.append((html.unescape(str(t)), y.group(1), u.group(0) if u else ""))
            if not ps: continue
            sec.append('<div class="k3s"><div class="k3rh"><b>日用品のいちばん安い値段</b><a href="/okaimono">すべて</a></div><div class="k3g k3pr">'
                       + "".join(_k3pr(t, y, u) for t, y, u in ps)
                       + '</div><p class="k3note">楽天・Yahoo!・Amazon を毎日くらべて・送料込み</p></div>')
    head = f'<div class="k3h"><span class="k3eb">THIS WEEK</span><h2>今週の{E(area)}</h2><small>{E(upd)} 更新</small></div>' if area else ""
    return (f'<section class="ix wk k3wk" aria-label="{E(wk["h"])}">{head}{"".join(sec)}'
            f'<details class="k3txt"><summary>文字で全部みる</summary>{"".join(out)}</details></section>')


def ix_html(name, data, root):
    wk = _wk_html(data.get("wk"), root) if isinstance(data, dict) else ""
    # 12/19 第3案の 5：表紙の section.ix.ixh（下の INDEX と中身が同じ・見えない）は出さない
    return wk + ("" if name.startswith("cover") else _ix_body(name, data, root))

def pre_html(data):
    """読み物のページ（data に html がある物）は、#app の中に同じ文を HTML のまま置く（JS が描くと入れ替わる）"""
    if not isinstance(data, dict) or not isinstance(data.get("html"), str) or not data["html"].strip(): return ""
    return f'<article class="pre"><h1>{E(data.get("h1", ""))}</h1>{data["html"]}</article>'


def _yen(x):
    """odekake.js の yen() と同じ読み方：無料／入場料などがはっきり読める時だけ「1,200円」"""
    import re as _re
    if x.get("f") == 1: return "無料"
    t = "。".join(str(x.get(k)) for k in ("fe", "v", "a") if x.get(k))
    m = _re.search(r"(?:^|[。、\s・（(]|一般|大人|入場料|入館料|観覧料|参加費|料金|中学生以上|高校生以上)[:：\s]*([1-9]\d{0,2}(?:,\d{3})+|[1-9]\d{2,4})円", t)
    if m and not _re.search(r"割引|ポイント|送料|駐車", t[max(0, m.start() - 6):m.end()]): return m.group(1) + "円"
    if _re.search(r"(入場|入館|観覧|参加|見学|拝観)無料|^無料", t): return "無料"
    return ""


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
    ok0 = ok or (lambda x, d: None)
    try:
        import sys as _s
        _s.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        import kyukan as _kk
    except Exception as _e:
        print("ix answers 休館", _e); _kk = None
    # 12/24 一覧（odekake.js）は曜日の休館（dy・cl）も見る → 表紙の答えと件数も同じ見方に
    ok = lambda x, d: False if _kk and _kk.shut(x.get("dy") or "", x.get("cl") or "", d) else ok0(x, d)
    def row(x, days=""):
        r = {k: x[k] for k in ("t", "o", "p", "s", "e", "im") if x.get(k)}
        hm = __import__("re").search(r"\d{1,2}:\d\d\s*[-〜~～]\s*\d{1,2}:\d\d|\d{1,2}:\d\d", str(x.get("h") or ""))
        if hm: r["h"] = hm.group(0).replace(" ", "")  # 時間だけ（「月曜休館」などは出さない）
        v = x.get("v") or x.get("a")
        if v: r["v"] = _kr(re.sub(r"(?<=\S)[\s　]+(?:東京都|大阪府|京都府|[一-龥]{2,3}県)\S.*$", "", v), 18)  # 1/2 会場のあとの住所が「…広場 神奈」で切れていた
        if x.get("f") == 1: r["f"] = 1
        y = _yen(x)
        if y: r["yen"] = y  # 12/20 手本O①：料金の札（読めない時は出さない）
        if days: r["dd"] = days
        return r
    # 1/2 表紙の大きい写真が地味な建物だった → photo_ok.json の omote（目で選んだ有名できれいな所）を、その順で先に
    om, hd = {}, set()
    for _d0 in (os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))):
        try:
            _ok0 = json.load(open(os.path.join(_d0, "photo_ok.json"), encoding="utf-8"))
            om = {v: i for i, v in enumerate(_ok0.get("omote", []))}; hd = set(_ok0.get("hikari_dake", [])); break
        except Exception: pass
    def rank(L):
        # 人気（vb）→ 写真がある（大きな催し）→ 時間が分かる。子ども教室など小さな催しが上に来ないように
        return sorted(L, key=lambda x: (om.get(x.get("im"), 99), -(x.get("vb") or 0) // 6, 0 if x.get("im") else 1, 0 if x.get("k") in ("light", "fes", "xmas", "art", "spot", "play", "shop") else 1, 0 if __import__("re").search(r"\d:\d\d", str(x.get("h") or "")) else 1, x["e"]))
    # 1/2 光の飾りの写真は、光の催しだけに（こびとの展示やいちご狩りにイルミの写真が出ていた）
    items = [dict(x, im="") if x.get("im") in hd and x.get("k") not in ("light", "xmas") else x for x in (items or [])]
    def hi(day):
        """その日に行ける所：カード n 枚と、全部の数"""
        L = [x for x in (items or []) if x.get("s", "9") <= day <= x.get("e", "") and ok(x, day) is not False]
        out, seen, pp = [], set(), {}
        for x in rank([x for x in L if x.get("t")]):
            if x["t"] in seen or pp.get(x.get("p"), 0) >= 1: continue  # 府県・都県がかたよらないように1つずつ
            seen.add(x["t"]); pp[x.get("p")] = pp.get(x.get("p"), 0) + 1; out.append(row(x))
            if len(out) >= n: break
        return out, len(L)
    td_, n_td = hi(td)
    # 12/26 作り直しは朝8時ごろ＝0時から朝まで、表紙の「今日」がきのうで終わった催しのままだった → あしたの分も入れておき、日付が変わったら sora.js が入れ替える
    tm = (t0 + _d.timedelta(days=1)).isoformat()
    tm_, n_tm = hi(tm)
    we, seen, pp = [], set(), {}
    for x in rank([x for x in (items or []) if x.get("t") and x.get("s", "9") <= U and x.get("e", "") >= S]):
        if x["t"] in seen: continue
        ds = [w for w, d in (("土", S), ("日", U)) if x["s"] <= d <= x["e"] and ok(x, d) is not False]
        if not ds or pp.get(x.get("p"), 0) >= 1: continue
        seen.add(x["t"]); pp[x.get("p")] = pp.get(x.get("p"), 0) + 1; we.append(row(x, "・".join(ds)))
        if len(we) >= n: break
    n_we = sum(1 for x in (items or []) if any(x.get("s", "9") <= d <= x.get("e", "") and ok(x, d) is not False for d in (S, U)))  # 12/24 一覧（odekake.js の inW）と同じ：土日とも休みの催しは数えない
    return {"td": td_, "we": we, "sat": f"{sat.month}/{sat.day}", "nt": n_td, "nw": n_we, "d": td, "tm": {"d": tm, "l": tm_, "n": n_tm}}


def _k3pr(t, y, u):
    """12/20 16:33 owner「改善点ないか？」→手本：大きな数字が箱の値段（水 1,080円）で、おかいもののページは1Lあたり（60円）＝そろえる。大きな数字は「1Lあたり」の値段（ページと同じ丸め：10円未満は小数1けた・それ以上は整数）、箱の値段は小さく"""
    m = re.match(r"\s*(\d+(?:[.,]\d+)?\s*\S*?)あたり\s*([\d,]+(?:\.\d+)?)円", u or "")
    if not m:
        return f'<a href="/okaimono"><span class="k3tx"><em>{E(t)}</em><s>{E(u)}</s></span><b>{y}<small>円</small></b></a>'
    v = float(m.group(2).replace(",", ""))
    vs = f"{v:.1f}".rstrip("0").rstrip(".") if v < 10 else f"{round(v):,}"
    return f'<a href="/okaimono"><span class="k3tx"><em>{E(t)}</em><s>{E(m.group(1))}あたり・1つ{y}円</s></span><b>{vs}<small>円</small></b></a>'
