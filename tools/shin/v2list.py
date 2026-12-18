"""12/17 新しい設計 v2 の「一覧」（kanri/kaizou/mihon-1217/shinsekkei/list.html）。まずおでかけ（/odekake）。
今の一覧（odekake.js が描く形）に重ねず、ページのデータ（<script id="d">）から新しい形を HTML のまま作る（最初の描画で出来上がり・JS が無くても読める）。
絞り込み（チップ）・言葉で探す・♡ は /shin/v2list.js。前の形は /shin/_old/odekake.html（?ab=old）。
tools/shin/v2.py の最後から呼ぶ。"""
import os, re, json, html, datetime

WD = "月火水木金土日"
GEN = [("light", "光・イルミ"), ("xmas", "クリスマス"), ("art", "アート・展示"), ("fes", "祭り・催し"), ("play", "遊ぶ"), ("quest", "謎解き・体験"),
       ("food", "食べる"), ("koyo", "紅葉"), ("flower", "花"), ("animal", "動物"), ("spot", "名所・おでかけ")]
PREF = ["大阪", "京都", "兵庫", "奈良", "滋賀", "和歌山"]
NAV_I = {
    "home": '<path d="M3 11l9-7 9 7M5 10v10h14V10"/>', "find": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
    "save": '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
    "mine": '<path d="M12 21s-7-6-7-11a7 7 0 0 1 14 0c0 5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>', "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>'}
E = html.escape


def nav(on):
    it = [("home", "ホーム", "/"), ("find", "さがす", "#q"), ("save", "保存", "#hozon"), ("mine", "わたしの街", "/#mine"), ("menu", "メニュー", "#menu")]
    return '<nav class="nav" aria-label="下のメニュー">' + "".join(
        f'<a href="{h}" class="{"on" if k == on else ""}" data-n="{k}"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{NAV_I[k]}</svg>{t}</a>'
        for k, t, h in it) + "</nav>"


def md(d):
    return f"{d.month}/{d.day}（{WD[d.weekday()]}）"


def D(s):
    try: return datetime.date.fromisoformat(s)
    except Exception: return None


def weekend(today):
    sat = today + datetime.timedelta(days=(5 - today.weekday()) % 7)
    if today.weekday() == 6: sat = today - datetime.timedelta(days=1)
    return sat, sat + datetime.timedelta(days=1)


# 12/18 写真の無いカード＝分野の色の面＋分野の絵（手本スレッドの決まり・灰色の空の四角は使わない）
NPI = {"light": '<path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"/><circle cx="12" cy="12" r="3"/>',
       "xmas": '<path d="M12 3l5 7h-3l4 6H6l4-6H7z"/><path d="M12 16v4"/>',
       "art": '<rect x="4" y="5" width="16" height="14" rx="1.5"/><path d="M4 16l5-5 4 4 2-2 5 5"/><circle cx="15.5" cy="9" r="1.3"/>',
       "fes": '<path d="M7 3v18M17 3v18"/><rect x="5" y="6" width="14" height="5" rx="2.5"/><rect x="5" y="13" width="14" height="5" rx="2.5"/>',
       "play": '<circle cx="12" cy="12" r="8"/><path d="M10 9l5 3-5 3z"/>',
       "quest": '<circle cx="11" cy="11" r="6"/><path d="M15.5 15.5L20 20"/>',
       "food": '<path d="M5 12h14a7 7 0 0 1-14 0z"/><path d="M9 8c0-1.5 1-1.5 1-3M13 8c0-1.5 1-1.5 1-3"/>',
       "koyo": '<path d="M12 21v-6M12 3l2 4 4-1-1 4 3 2-4 1 1 3-5-2-5 2 1-3-4-1 3-2-1-4 4 1z"/>',
       "flower": '<circle cx="12" cy="9" r="2"/><path d="M12 5a2 2 0 1 1 2 2 2 2 0 1 1-2 2 2 2 0 1 1-2-2 2 2 0 1 1 2-2zM12 11v10M12 17c-2-2-4-2-5-1M12 15c2-2 4-2 5-1"/>',
       "animal": '<circle cx="7" cy="9" r="1.7"/><circle cx="12" cy="7" r="1.7"/><circle cx="17" cy="9" r="1.7"/><path d="M8 17c0-3 2-5 4-5s4 2 4 5c0 2-2 2-4 1.5C10 19 8 19 8 17z"/>',
       "spot": '<path d="M12 21s-6-5.5-6-10a6 6 0 0 1 12 0c0 4.5-6 10-6 10z"/><circle cx="12" cy="11" r="2.2"/>'}


def npanel(k):
    k = k if k in NPI else "spot"
    return (f'<span class="np g-{k}" aria-hidden="true"><svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">{NPI[k]}</svg></span>')


def odays(x, today):
    """12/18 P0（kaizou 170）：開く日だけの催し（飛び飛びの日・曜日だけ・kaisaibi.json）は、開いていない日に「開催中」と出さない。
    返す値：None＝毎日開く物／"?"＝開く日は公式で／(きょう開くか, 次に開く日)"""
    try:
        import v2kisetsu as K, v2
    except Exception:
        return None
    s, e = D(x.get("s")), D(x.get("e"))
    y = {"t": x.get("t", ""), "rows": [["時間", x.get("h") or ""]], "s": x.get("s", ""), "e": x.get("e", ""), "hk": x.get("hk") or ""}
    try:
        ks = v2._ks()
        if K.unsure(y) and not ks.get(re.sub(r"\s+", "", y["t"])): return "?"
        pr = K.period(y, today) or ((s, e or s, None) if s else None)
        if not pr: return None
        if (ks.get(re.sub(r"\s+", "", y["t"])) or {}).get("ima") is False: return "R"  # 予約制（kaisaibi.json の ima:false）
        if pr[2] is None and K.dow_only(y) is None and not ks.get(re.sub(r"\s+", "", y["t"])): return None
        nx = next((today + datetime.timedelta(days=i) for i in range(1, 120) if K.is_open(y, today + datetime.timedelta(days=i), ks, pr)), None)
        return (K.is_open(y, today, ks, pr), nx)
    except Exception:
        return None


def obadge(x, today, on, e):
    """開催中の札（開く日だけの催しは、きょう休みなら「きょうは休み」）"""
    if not on: return ""
    od = odays(x, today)
    if od == "?": return '<span class="bd">開く日は公式で</span>'
    if od == "R": return '<span class="bd">予約制</span>'
    if od and not od[0]: return '<span class="bd">きょうは休み</span>'
    if e and (e - today).days == 0: return '<span class="bd">きょうまで</span>'
    if e and (e - today).days <= 3: return f'<span class="bd">あと{(e - today).days}日</span>'  # 12/18 手本「まもなく終了」は日数で（3日以内だけ）
    return '<span class="bd"><i></i>開催中</span>'


# 12/18 手本スレッドの頼み：ロゴだけ・白ばかりの開店写真（白が64%以上か、横長のロゴ）は写真にせず分野の面に。
# 一覧は kanri/kakunin/logo_probe.py が写真を測って作る（logo_img.json）
try: LOGO = set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_img.json"), encoding="utf-8")))
except Exception: LOGO = set()


# 12/18 手本スレッド：関東 /kaiten の画像39枚が壊れていた。①自分の写真の名前だけ（"09fcae32.webp"）→ /09fcae32.webp で404 ②nishimatsuya.local など
# 読めないアドレス ③よそのサイトの画像を直に（アトレ・エトモ＝点検中や403で出ない・公式の OGP はカードに使わない決まり）。
# → 自分の写真は /assets/ph/m/、よそは発表の配信（PR TIMES・@Press）だけ。それ以外は写真なしの絵。読み込みに失敗した時も絵（gcard の onerror）。
OKHOST = ("https://prcdn.freetls.fastly.net/", "https://www.atpress.ne.jp/")


def kim(x):
    v = x.get("im") or ""
    if not v or v in LOGO: return ""
    if v.startswith("/"): return v
    if "://" not in v: return "/assets/ph/m/" + v
    return v if v.startswith(OKHOST) else ""


def hm(t):
    """12/18 手本：「25:00まで」→「翌1:00まで」"""
    m = re.match(r"(\d{1,2}):(\d\d)", t or "")
    if not m: return t
    h, mi = int(m.group(1)), m.group(2)
    if h >= 24: return f"深夜{h - 24}時" + ("" if mi == "00" else mi + "分")  # 12/18 手本「翌1:00まで」→「深夜1時まで」
    return t


def basho(x):
    """12/18 手本：カードの場所の行に説明文（「梅田からなんばまで約4kmの光の道。17時ごろ〜」）が入っていた → 短い場所の名前だけ"""
    for v in (x.get("v"), x.get("a"), x.get("hk")):
        v = (v or "").strip()
        if v and len(v) <= 22 and not re.search(r"[。！？]|ごろ|から|まで|約\d", v):
            if len(v) > 11:  # 12/18 15:25 手本：一覧のカードで「アサヒグループ大山崎…」と切れる → 長い会場名は市区町村（大山崎町）
                a = re.sub(r"^(東京都|北海道|京都府|大阪府|[^\s]{2,3}県)", "", (x.get("a") or "").strip())
                a = re.sub(r"^[^\s市区]{1,4}郡", "", a)
                m = re.match(r"(.{1,5}?[市区町村])(.{1,4}?区)?", a)
                if m: return m.group(1) + (m.group(2) or "") if len(m.group(1) + (m.group(2) or "")) <= 8 else m.group(1)
            return v
    return x.get("p", "")


try: _YB = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "photo_yoru.json"), encoding="utf-8"))
except Exception: _YB = {}


def yoru_ok(im):
    """12/18 15:25 手本：一覧の「光・イルミ」の段に昼の紅葉・駅のロータリー・ビルの写真が出る／夜の写真が暗すぎる → 光の催しの写真は夜（上1/3の明るさ75未満）で暗すぎない（15以上・一覧では少し明るく見せる）物だけ"""
    b = _YB.get(im)
    return b is not None and 15 <= b < 75


def card(x, today):
    s, e = D(x.get("s")), D(x.get("e"))
    on = s and e and s <= today <= e
    l1 = (md(s) + "から") if s and s > today else (("〜" + md(e)) if e else "")
    m = re.search(r"[-〜~]\s*(\d{1,2}:\d\d)", x.get("h") or "")
    if on and m and e: l1 = f"〜{e.month}/{e.day} · {hm(m.group(1))}まで"
    try:  # 12/18 手本 recheck5：曜日だけ開く催し（ほしだ＝土日祝）はカードにも「土日祝だけ」
        import v2
        _dw = (v2._ks().get(re.sub(r"\s+", "", x.get("t", ""))) or {}).get("dow")
        if _dw and not (v2._ks().get(re.sub(r"\s+", "", x.get("t", ""))) or {}).get("days"): l1 = (l1 + " · " if l1 else "") + f"{_dw}だけ"
    except Exception: pass
    bd = ""
    bd = obadge(x, today, on, e)  # 12/17 開催中の札は全部の開催中にそろえる／12/18 開く日だけの催しは休みの日に「きょうは休み」
    if bd: pass
    elif s and s > today and (s - today).days <= 7: bd = '<span class="bd">まもなく開始</span>'
    _im = x.get("im") if (x.get("k") != "light" or yoru_ok(x.get("im"))) else ""
    im = npanel(x.get("k", "")) + (f'<img class="ov" src="/assets/ph/m/{E(_im)}" alt="" loading="lazy" decoding="async" width="164" height="164" onerror="this.remove()">' if _im else "")
    wk = weekend(today)
    fl = " ".join(f for f, ok in (("we", s and e and s <= wk[1] and e >= wk[0]), ("end", on and e and (e - today).days <= 7), ("free", x.get("f")), ("soon", s and s > today)) if ok)
    txt = " ".join(str(x.get(k) or "") for k in ("t", "v", "a", "hk", "ds", "p"))
    return (f'<a class="c" href="/o/{E(x["o"])}" data-f="{fl}" data-p="{E(x.get("p", ""))}" data-k="{E(x.get("k", ""))}" data-q="{E(txt[:240])}" data-s="{x.get("s", "")}" data-e="{x.get("e", "")}">'
            f'<div class="ph">{im}{bd}<button type="button" class="hr" aria-label="保存する" data-u="/o/{E(x["o"])}" data-t="{E(x["t"][:60])}"><svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg></button></div>'
            f'<p class="m k">{E(l1)}</p><h3>{wb(x["t"])}</h3><p class="m">{E(basho(x))}</p></a>')


def ldate(x, today):
    """12/17 表示の「8/20（金）開店」の年は、アドレス（id）の日付にいちばん近い年（固定した slug でも数か月しかずれない）。前は今の月から±6か月で決めていて、来年8月の開店を今年の8月＝今週に入れていた"""
    m = re.match(r"(\d{1,2})/(\d{1,2})", x.get("d") or "")
    i = (x.get("id") or "")[:8]
    try: base = datetime.date(int(i[:4]), int(i[4:6]), int(i[6:8]))
    except ValueError: base = today
    if not m: return base if re.match(r"\d{8}", i) else None
    mo, da = int(m.group(1)), int(m.group(2)); c = []
    for y in (base.year - 1, base.year, base.year + 1):
        try: c.append(datetime.date(y, mo, da))
        except ValueError: pass
    return min(c, key=lambda v: abs((v - base).days)) if c else None


def gcard(c):
    """共通のカード（c: href t img bd l1 l2 f p k s e q）"""
    im = ('<span class="np g-shop" aria-hidden="true"><svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9.5L5.5 4h13L20 9.5"/><path d="M4 9.5a2.7 2.7 0 0 0 5.3 0 2.7 2.7 0 0 0 5.4 0 2.7 2.7 0 0 0 5.3 0"/><path d="M5.5 12v8h13v-8M10 20v-4h4v4"/></svg></span>')
    if c.get("img"):  # 絵の上に写真を重ね、読めない時は写真を消して絵を見せる（12/18）
        im += f'<img class="ov" src="{E(c["img"])}" alt="" loading="lazy" decoding="async" width="164" height="164" onerror="this.remove()">'
    return (f'<a class="c" href="{E(c["href"])}" data-f="{E(c.get("f", ""))}" data-p="{E(c.get("p", ""))}" data-k="{E(c.get("k", ""))}" data-gn="{E(c.get("gn", ""))}" data-q="{E(c.get("q", "")[:240])}" data-s="{c.get("s", "")}" data-e="{c.get("e", "")}">'
            f'<div class="ph">{im}{c.get("bd", "")}<button type="button" class="hr" aria-label="保存する" data-u="{E(c["href"])}" data-t="{E(c["t"][:60])}" data-kk="{c.get("kk", "o")}"><svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg></button></div>'
            f'<p class="m k">{E(c.get("l1", ""))}</p><h3>{wb(c["t"])}</h3><p class="m">{E(c.get("l2", ""))}</p></a>')  # 12/18 伏せ採点：日付を題の上に（題が1行の時に行がずれない）


def render(path, L, ver, page, name, h1, sub, n, chips, secs, pre=""):
    old = os.path.join(L, "shin", "_old", name + ".html"); os.makedirs(os.path.dirname(old), exist_ok=True)
    open(old, "w", encoding="utf-8").write(page.replace("<head>", '<head><meta name="robots" content="noindex">', 1))
    head = page[page.find("<head>") + 6: page.find("</head>")]
    head = re.sub(r'<link rel="stylesheet" href="/shin/shin\.css[^"]*">|<link rel="preload" href="/shin/sora\.js[^"]*" as="script">|<script>try\{if\(localStorage\.getItem\("usagi_theme"\).*?</script>|<script type="speculationrules">.*?</script>|<script>try\{if\(localStorage\.getItem\("tn_ty2"\).*?</script>|<link rel="stylesheet" href="/shin/look\.css[^"]*"[^>]*>|<script src="/shin/look\.js[^"]*" defer></script>', "", head, flags=re.S)
    ch = "".join(f'<button type="button" class="chip{" on" if k == "all" else ""}" data-c="{E(k)}" aria-pressed="{"true" if k == "all" else "false"}">{E(t)}<em>{c}</em></button>' for k, t, c in chips if c or k == "all")
    sec = ""
    for key, title, cards in secs:
        if not cards: continue
        sec += (f'<section class="sec" data-g="{E(key)}"><div class="sh"><h2>{E(title)}</h2><a href="?g={E(key)}" class="more" data-g="{E(key)}"><span class="n">{len(cards)}</span>件 '
                '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></a></div>'
                f'<div class="row">{"".join(gcard(c) for c in cards)}</div></section>')
    top = ('<div class="top"><button type="button" class="sp" id="q" aria-label="言葉で探す">'
           '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>'
           f'<span class="q"><b>{E(h1)}</b><small><span id="qn">{n}</span>件 · {E(sub)}</small></span></button>'
           '<div class="sf" hidden><input type="search" id="qi" placeholder="例：今週 カフェ 梅田" enterkeyhint="search" aria-label="言葉で探す"><button type="button" id="qx">閉じる</button></div>'
           f'<div class="chips" role="toolbar" aria-label="絞り込み">{ch}</div></div>')
    ix = "".join(re.findall(r'<section class="ix[^"]*".*?</section>', page, re.S))
    scripts = "".join(re.findall(r'<script id="(?:cfg|d)" type="application/json">.*?</script>', page, re.S))
    body = (f'<body class="v2l" data-l="{E(name)}"><h1 class="vh">{E(h1)}（{n}件）</h1>{top}<main id="main">{pre}{sec}<p class="none" hidden>当てはまる物がありません。言葉を短くするか、チップを「すべて」にしてください。</p></main>'
            f'{ix}{nav("find")}<div class="sheetx" id="hozon" hidden></div>')
    out = ('<!doctype html>\n<html lang="ja" data-v2="1"><head>'
           + '<script>try{var q=location.search.match(/[?&]ab=(old|new)/);if(q)localStorage.setItem("tn_ab",q[1]);if(localStorage.getItem("tn_ab")==="old")location.replace("/shin/_old"+location.pathname.replace(/\\.html$/,"")+location.search)}catch(e){}</script>'
           + head + f'<link rel="stylesheet" href="/shin/v2l.css?v={ver("v2l.css")}">' + '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@600&display=swap">'
           + '<script type="speculationrules">{"prerender":[{"where":{"href_matches":["/o/*","/kaiten/*"]},"eagerness":"moderate"}]}</script>'
           + "</head>" + body + scripts + f'<script src="/shin/v2list.js?v={ver("v2list.js")}" defer></script><script src="/shin/ip.js" type="module" defer></script></body></html>\n')
    open(path, "w", encoding="utf-8").write(__import__("v2fudo").nf_split(out))
    return True


def _genres():
    """12/18 手本スレッド「開店にジャンルのチップが無い」：開店の組み立て（関西 tools/kaiten/build.py・関東 scripts/kaiten.py）の GEN・STRONG を ast で読み、同じ決まりで分ける"""
    import ast
    here = os.path.dirname(os.path.abspath(__file__))
    for f in (os.path.join(here, "..", "kaiten", "build.py"), os.path.join(here, "kaiten.py")):
        if not os.path.exists(f): continue
        tr = ast.parse(open(f, encoding="utf-8").read()); got = {}
        for nd in tr.body:
            if isinstance(nd, ast.Assign) and len(nd.targets) == 1 and getattr(nd.targets[0], "id", "") in ("GEN", "STRONG"):
                try: got[nd.targets[0].id] = ast.literal_eval(nd.value)
                except Exception: pass
        if "GEN" in got: return got.get("STRONG", []), got["GEN"]
    return [], []


_GS, _GG = None, None


def kgenre(x):
    global _GS, _GG
    if _GG is None: _GS, _GG = _genres()
    n = x.get("t") or ""; t = n + " " + str(x.get("hk") or "") + " " + str(x.get("ds") or "")
    for nm, _, w in _GS:
        if re.search(w, n): return nm
    if re.search(r"メンズ|レディース|アパレル|セレクトショップ|ファッション|ウェア|シューズ|ジュエリー", t) and not re.search(r"レストラン|料理|カフェ|ベーカリー", t): return "服・雑貨"
    for src in (n, t):
        for nm, _, w in _GG:
            if re.search(w, src): return nm
    return ""


def kaiten(path, L, ver, region="関西"):
    """開店・閉店の一覧（/kaiten）"""
    page = open(path, encoding="utf-8").read()
    if 'data-v2="1"' in page: return False
    m = re.search(r'<script id="d" type="application/json">(.*?)</script>', page, re.S)
    if not m: return False
    d = json.loads(m.group(1)); today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    # 12/18 まとめた1枚（「chocoZAP（4店）」）は1店ずつのカードに戻す（各店の名前・ページへ行けるように）
    its = [y for x in d.get("items", []) for y in (x.get("g") or [x])]
    its = [x for x in its if x.get("sp") and re.match(r"\d{8}", x.get("id", ""))]
    if len(its) < 20: return False
    def iso(x):
        # 12/17 slug の日付は「アドレスを固定した日」のことがある（マクドナルド 緑橋 20261216-… は 12/21 開店）→ 表示の日付「12/21（月）開店」から
        v = ldate(x, today)
        if v: return v.isoformat()
        i = x["id"][:8]; return f"{i[:4]}-{i[4:6]}-{i[6:8]}"
    def city(x):
        # 12/18 手本スレッド：「県横浜市」「筑区池辺町4035-」「玄坂2丁目」（都筑区の「都」・道玄坂の「道」を府県と読んでいた）・文が入る → 府県は名前で外し、市区町村が読めない時は府県
        a = re.sub(r"^[〒\s]*\d{3}-?\d{4}\s*", "", (x.get("a") or "").strip())
        a = re.sub(r"^(北海道|東京都|京都府|大阪府|.{2,3}県)", "", a)
        m = re.match(r"(.{1,5}?市)(.{1,4}?区)?|.{1,4}?区|.{1,5}?郡.{1,4}?[町村]|.{1,4}?[町村]", a)
        return (m.group(0) if m else "") or x.get("p", "")
    wk_end = today + datetime.timedelta(days=6 - today.weekday())
    C = []
    for x in its:
        dd = D(iso(x)); bg = x.get("bg") or ""
        f = []
        if x.get("w") == "soon": f.append("soon")
        if x.get("w") == "soon" and dd and dd <= wk_end: f.append("wk")
        if x.get("w") == "done": f.append("done")
        if x.get("w") == "close": f.append("close")
        if "初" in bg or "1号" in bg or "上陸" in bg: f.append("first")
        badge = f'<span class="bd">{E(bg)}</span>' if bg and bg != "開店" else ""
        C.append({"href": x["sp"], "t": x["t"], "img": kim(x), "bd": badge, "l1": x.get("d", ""), "l2": city(x),
                  "f": " ".join(f), "p": x.get("p", ""), "k": x.get("w", ""), "s": iso(x), "e": iso(x), "kk": "k",
                  "q": " ".join(str(x.get(k) or "") for k in ("t", "a", "p", "k", "hk", "bg")), "gn": kgenre(x)})
    soon = sorted([c for c in C if "soon" in c["f"]], key=lambda c: (not c.get("img"), c["s"]))
    wk = [c for c in soon if "wk" in c["f"]]; later = [c for c in soon if "wk" not in c["f"]]
    done = sorted(sorted([c for c in C if "done" in c["f"]], key=lambda c: c["s"], reverse=True), key=lambda c: not c.get("img"))
    close = sorted([c for c in C if "close" in c["f"]], key=lambda c: c["s"])
    for c in wk + later: c["k"] = "wk" if c in wk else "later"
    secs = [("wk", "今週オープン", wk), ("later", "これから開く", later), ("done", "この30日に開いた", done), ("close", "閉店のお知らせ", close)]
    for k, _, cs in secs:
        for c in cs: c["k"] = k
    prefs = [p for p in PREF if any(c["p"] == p for c in C)] if region == "関西" else sorted({c["p"] for c in C}, key=lambda p: -sum(1 for c in C if c["p"] == p))
    chips = [("all", "すべて", len(C)), ("soon", "これから", len(soon)), ("first", "初出店など", sum(1 for c in C if "first" in c["f"])), ("done", "開いた", len(done)), ("close", "閉店", len(close))] + \
            [("p:" + p, p, sum(1 for c in C if c["p"] == p)) for p in prefs]
    gns = sorted({c["gn"] for c in C if c.get("gn")}, key=lambda g: -sum(1 for c in C if c.get("gn") == g))
    chips += [("g:" + g, g, sum(1 for c in C if c.get("gn") == g)) for g in gns]
    return render(path, L, ver, page, "kaiten", f"{region}の開店・閉店", "公式の発表から", len(C), chips, secs)


def dupe(L, o):
    """12/18 同じ催しの2枚目（1件ページの canonical が別の /o/ を指す＝SAME）は一覧に出さない（夜の UI/UX 調べ：上野スカイブリッジが2枚・宿の距離が違う）"""
    f = os.path.join(L, "o", o + ".html")
    try: h = open(f, encoding="utf-8").read(6000)
    except OSError: return False
    m = re.search(r'<link rel="canonical" href="[^"]*/o/([0-9a-f]+)"', h)
    return bool(m and m.group(1) != o)


def odekake(path, L, ver, region="関西"):
    page = open(path, encoding="utf-8").read()
    if 'data-v2="1"' in page: return False
    m = re.search(r'<script id="d" type="application/json">(.*?)</script>', page, re.S)
    if not m: return False
    d = json.loads(m.group(1)); today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    items = [x for x in d.get("items", []) if x.get("o") and D(x.get("e")) and D(x["e"]) >= today and not dupe(L, x["o"])]
    if len(items) < 20: return False
    old = os.path.join(L, "shin", "_old", "odekake.html"); os.makedirs(os.path.dirname(old), exist_ok=True)
    open(old, "w", encoding="utf-8").write(page.replace("<head>", '<head><meta name="robots" content="noindex">', 1))
    head = page[page.find("<head>") + 6: page.find("</head>")]
    head = re.sub(r'<link rel="stylesheet" href="/shin/shin\.css[^"]*">|<link rel="preload" href="/shin/sora\.js[^"]*" as="script">|<script>try\{if\(localStorage\.getItem\("usagi_theme"\).*?</script>|<script type="speculationrules">.*?</script>|<script>try\{if\(localStorage\.getItem\("tn_ty2"\).*?</script>|<link rel="stylesheet" href="/shin/look\.css[^"]*"[^>]*>|<script src="/shin/look\.js[^"]*" defer></script>', "", head, flags=re.S)
    def key(x):
        s, e = D(x.get("s")), D(x["e"])
        return (0 if x.get("im") and (x.get("k") != "light" or yoru_ok(x["im"])) else 1, 0 if s and s <= today else 1, -(_YB.get(x.get("im") or "", 0) if x.get("k") == "light" else 0), -(x.get("ok") or 0), -(x.get("vb") or 0))  # 12/18 16:30 手本⑤：光の段の頭が暗い夜景 → 夜の写真の中で明るい物を先に
    wk = weekend(today)
    cnt = {"all": len(items),
           "we": sum(1 for x in items if D(x["s"]) and D(x["s"]) <= wk[1] and D(x["e"]) >= wk[0]),
           "end": sum(1 for x in items if D(x["s"]) and D(x["s"]) <= today and (D(x["e"]) - today).days <= 7),
           "free": sum(1 for x in items if x.get("f")),
           "soon": sum(1 for x in items if D(x["s"]) and D(x["s"]) > today)}
    chips = [("all", "すべて"), ("we", "今週末"), ("end", "まもなく終了"), ("free", "無料"), ("soon", "これから")]
    ch = "".join(f'<button type="button" class="chip{" on" if k == "all" else ""}" data-c="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}<em>{cnt[k]}</em></button>' for k, t in chips if cnt[k] or k == "all")
    _pf = PREF if region == "関西" else sorted({x.get("p") for x in items if x.get("p")}, key=lambda p: -sum(1 for x in items if x.get("p") == p))
    ch += "".join(f'<button type="button" class="chip" data-c="p:{p}" aria-pressed="false">{p}<em>{sum(1 for x in items if x.get("p") == p)}</em></button>' for p in _pf if any(x.get("p") == p for x in items))
    secs = ""
    lab = dict(GEN)
    order = sorted({x["k"] for x in items}, key=lambda k: -sum(1 for x in items if x["k"] == k))
    for k in order:
        g = sorted([x for x in items if x["k"] == k], key=key)
        secs += (f'<section class="sec" data-g="{E(k)}"><div class="sh"><h2>{E(lab.get(k, "そのほか"))}</h2><a href="?g={E(k)}" class="more" data-g="{E(k)}"><span class="n">{len(g)}</span>件 '
                 '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></a></div>'
                 f'<div class="row">{"".join(card(x, today) for x in g)}</div></section>')
    h1 = region + "のおでかけ"
    top = ('<div class="top"><button type="button" class="sp" id="q" aria-label="言葉で探す">'
           '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>'
           f'<span class="q"><b>{h1}</b><small><span id="qn">{len(items)}</span>件 · いつでも · {"府県" if region == "関西" else "都県"}すべて</small></span></button>'
           f'<div class="sf" hidden><input type="search" id="qi" placeholder="例：今週末 無料 イルミ 京都" enterkeyhint="search" aria-label="言葉で探す"><button type="button" id="qx">閉じる</button></div>'
           f'<div class="chips" role="toolbar" aria-label="絞り込み">{ch}</div></div>')
    ix = "".join(re.findall(r'<section class="ix[^"]*".*?</section>', page, re.S))
    scripts = "".join(re.findall(r'<script id="(?:cfg|d)" type="application/json">.*?</script>', page, re.S))
    body = (f'<body class="v2l" data-l="odekake"><h1 class="vh">{h1}（いま行ける・これから {len(items)}件）</h1>{top}<main id="main">{secs}<p class="none" hidden>当てはまる所がありません。言葉を短くするか、チップを「すべて」にしてください。</p></main>'
            f'{ix}{nav("find")}<div class="sheetx" id="hozon" hidden></div>')
    out = ('<!doctype html>\n<html lang="ja" data-v2="1"><head>'
           + '<script>try{var q=location.search.match(/[?&]ab=(old|new)/);if(q)localStorage.setItem("tn_ab",q[1]);if(localStorage.getItem("tn_ab")==="old")location.replace("/shin/_old"+location.pathname.replace(/\\.html$/,"")+location.search)}catch(e){}</script>'
           + head + f'<link rel="stylesheet" href="/shin/v2l.css?v={ver("v2l.css")}">' + '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@600&display=swap">'
           + '<script type="speculationrules">{"prerender":[{"where":{"href_matches":"/o/*"},"eagerness":"moderate"}]}</script>'
           + "</head>" + body + scripts + f'<script src="/shin/v2list.js?v={ver("v2list.js")}" defer></script><script src="/shin/ip.js" type="module" defer></script></body></html>\n')
    open(path, "w", encoding="utf-8").write(__import__("v2fudo").nf_split(out))
    return True


TAB_I = {"today": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M5 19l1.5-1.5M17.5 6.5L19 5"/>',
         "we": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
         "new": '<path d="M4 9l1.5-5h13L20 9M4 9h16v11H4zM9 20v-6h6v6"/>', "down": '<path d="M3 7l6 6 4-4 8 8M15 17h6v-6"/>',
         "ie": '<path d="M3 11l9-7 9 7M5 10v10h14V10"/>',
         "light": '<path d="M12 3l1.8 4.6L18.5 9l-4.7 1.4L12 15l-1.8-4.6L5.5 9l4.7-1.4z"/><path d="M18 15l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8z"/>',
         "free": '<path d="M4 8h16v4a2 2 0 0 0 0 4v4H4v-4a2 2 0 0 0 0-4z"/><path d="M10 8v12" stroke-dasharray="2 2"/>'}


def _data(p):
    try:
        s = open(p, encoding="utf-8").read()
        return json.loads(re.search(r'<script id="d" type="application/json">(.*?)</script>', s, re.S).group(1))
    except Exception:
        return {}


_G8 = {}


def cover(path, L, ver, region, opath, kpath):
    """12/17 表紙（top.html）：検索の丸＋アイコンのタブ1段（今日・今週末 は中で切り替え／新しい店・値下がり・家と土地 は一覧へ）＋横流しの段"""
    page = open(path, encoding="utf-8").read()
    if 'data-v2="1"' in page: return False
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date(); wk = weekend(today)
    od = [x for x in _data(opath).get("items", []) if x.get("o") and D(x.get("e")) and D(x["e"]) >= today]
    kd = _data(kpath).get("items", [])
    global _G8
    _G8 = {}
    for _x in od: _G8[_x.get("k") or "spot"] = _G8.get(_x.get("k") or "spot", 0) + 1  # 12/18 21:15 owner「ちゃんとジャンル分け」→ ジャンルごとの件数（/odekake の段の件数と同じ数え方）。menu.json "g" とホーム v9 の入口が読む
    if len(od) < 20: return False
    # 12/18 手本の3体テスト「季節と写真が合わない」：光・クリスマスは夜の写真だけ（写真の上1/3の明るさ75未満＝夜）・
    # 12〜2月は紅葉の写真を出さない・目で外す写真は photo_ok.json の "kisetsu_ng"。合わない物は写真なしの形。
    try:
        _pj = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "photo_ok.json"), encoding="utf-8"))
        _HERO = set(_pj.get("hero_odekake", [])) if isinstance(_pj, dict) else set()
        _NG = set(_pj.get("kisetsu_ng", [])) if isinstance(_pj, dict) else set()
    except Exception: _HERO, _NG = set(), set()
    try: _bt = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "photo_yoru.json"), encoding="utf-8"))  # 写真の上1/3の明るさ（PIL の無い回のため）
    except Exception: _bt = {}
    def top_b(im):
        if im not in _bt:
            try:
                from PIL import Image, ImageStat
                I = Image.open(os.path.join(L, "assets", "ph", "m", im)).convert("L"); w, h = I.size
                _bt[im] = ImageStat.Stat(I.crop((0, 0, w, max(1, h // 3)))).mean[0]
            except Exception: _bt[im] = None
        return _bt[im]
    def phok(x):
        im = x.get("im")
        if not im or im in _NG: return False
        if x.get("k") in ("light", "xmas"): b = top_b(im); return b is not None and b < 75
        if today.month in (12, 1, 2) and x.get("k") == "koyo": return False
        return True
    def oc(x, live=False):
        s, e = D(x.get("s")), D(x["e"]); on = s and s <= today <= e
        m = re.search(r"[-〜~]\s*(\d{1,2}:\d\d)", x.get("h") or "")
        # 12/18 手本：日付の形は1つ「12/20（日）まで」・時間は場所の行へ
        l1 = (md(s) + "から") if s and s > today else (md(e) + "まで")
        tm = (hm(m.group(1)) + "まで") if on and m else ""
        bd = obadge(x, today, on, e)
        if live and "開催中" in bd: bd = ""  # 「いま、行ける」の段では段の名前と同じ意味なので外す
        return {"href": "/o/" + x["o"], "t": x["t"], "img": ("/assets/ph/m/" + x["im"]) if phok(x) else "", "bd": bd, "l1": l1,
                "l2": " · ".join(v for v in (tm, basho(x)) if v),
                "s": x.get("s", ""), "e": x.get("e", ""), "p": x.get("p", ""), "k": x.get("k", ""), "q": x["t"]}
    key = lambda x: (0 if phok(x) else 1, -(x.get("ok") or 0), -(x.get("vb") or 0))
    now = sorted([x for x in od if D(x["s"]) <= today], key=key)
    light = sorted([x for x in od if D(x["s"]) <= today and x.get("k") in ("light", "xmas")], key=key)
    wkend = sorted([x for x in od if D(x["s"]) <= wk[1] and D(x["e"]) >= wk[0]], key=key)
    free = sorted([x for x in wkend if x.get("f")], key=key)
    soon = sorted([x for x in od if D(x["s"]) > today and (D(x["s"]) - today).days <= 21], key=lambda x: (0 if phok(x) else 1, x["s"]))
    # 新しい店（開店一覧のデータ）
    def kiso(x):
        return ldate(x, today)
    kn = [x for x in kd if x.get("sp") and x.get("w") == "soon" and kiso(x) and 0 <= (kiso(x) - today).days <= 6 - today.weekday()]  # 今週（日曜まで）＝開店一覧の「今週オープン」と同じ数
    def kc(x):
        a = re.sub(r"^.{2,3}?[都道府県](?!立)", "", x.get("a") or ""); mm = re.match(r"(.{1,5}?[市郡])(.{1,4}?[区町])?", a)
        return {"href": x["sp"], "t": x["t"], "img": kim(x), "l2": (mm.group(0) if mm else x.get("p", ""))}
    # 12/18 手本「新しい店にホテル・スキー場・ジムが開店で出る」→ 物を売る・食べる店を先に、からだ（ジム等）、宿・施設・遊びは「開業」で後ろ
    KAIGYO = ("泊まる", "施設", "遊び・体験")
    def krank(x): return 2 if x.get("k") in KAIGYO else 1 if x.get("k") == "美容・からだ" else 0
    WD = "月火水木金土日"
    def rows(items):  # 行の一覧（日付の札の代わりに小さな絵を置く時は ic）
        return '<div class="kl">' + "".join(items) + "</div>"
    CHEV = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>'
    def head(title, href, more):
        return f'<div class="sh"><h2>{E(title)}</h2>' + (f'<a href="{href}">{more} {CHEV}</a>' if href else "") + "</div>"
    def ksec(kn):
        if not kn: return ""
        r = []; pd = None
        for x in sorted(kn, key=lambda x: (krank(x), kiso(x)))[:6]:
            c = kc(x); d = kiso(x); same = d == pd; pd = d
            th = f'<img src="{E(c["img"])}" alt="" loading="lazy" decoding="async" width="56" height="56" onerror="this.remove()">' if c["img"] else ""
            bg = "開業" if x.get("k") in KAIGYO else (x.get("bg") if x.get("bg") and x.get("bg") != "開店" else "")
            r.append(f'<a class="kr" href="{E(c["href"])}"><span class="kd">{"" if same else f"<small>{d.month}月</small><b>{d.day}</b><small>{WD[d.weekday()]}</small>"}</span>'
                     f'<span class="kt"><b>{E(c["t"])}</b><small>{E(c["l2"])}{" · " + E(bg) if bg else ""}</small></span>{th}</a>')
        return f'<section class="sec ks" data-tab="today">{head("今週オープンの店", "/kaiten", f"{len(kn)}件")}{rows(r)}</section>'
    try: _rd = open(os.path.join(L, "_redirects"), encoding="utf-8").read()
    except Exception: _rd = ""
    def has(name):
        if re.search(r"(?m)^/" + re.escape(name) + r"/?\s", _rd): return True
        return any(os.path.exists(os.path.join(L, *pp)) for pp in ((name + ".html",), (name, "index.html"), ("shin", name + ".html")))
    def lsec(title, items, cls=""):  # 12/18 手本 P1：年末年始・くらし・家の行
        r = [f'<a class="kr lr" href="/{h}"><span class="li" aria-hidden="true"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#17703d" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ic}</svg></span>'
             f'<span class="kt"><b>{E(t)}</b><small>{E(sub)}</small></span>{CHEV}</a>' for h, t, sub, ic in items if has(h.strip("/"))]
        return f'<section class="sec ks{cls}" data-tab="today">{head(title, "", "")}{rows(r)}</section>' if r else ""
    md_ = today.month * 100 + today.day
    nen = ""
    if md_ >= 1201 or md_ <= 110:
        nen = lsec("年末年始", [("nenmatsu", "年末のごみ・役所", "最後の収集日と年始の開始", '<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"/>'),
                               ("hatsuuri", "初売り・福袋", "元日に開く時間", '<path d="M5 8h14l-1 12H6z"/><path d="M9 8a3 3 0 0 1 6 0"/>'),
                               ("toshikoshi", "除夜の鐘・年越し", "12/31の時間", '<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 21h4"/>'),
                               ("hatsumode", "初詣", "三が日の時間と交通規制", '<path d="M3 6h18M5 10h14M7 6v14M17 6v14"/>')], " nen")
    kurashi = lsec("くらし・家", [("okaimono", "日用品の値段", "安い店をくらべる", '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>'),
                                 ("ikura", "家・実家の値段", "売るといくら", '<path d="M4 11l8-7 8 7v9H4z"/><path d="M10 20v-5h4v5"/>'),
                                 ("kaitai", "解体の補助金", "市ごとの費用と締め切り", '<path d="M4 20h16M6 20V9h6v11M12 13h6v7M9 9V5h9"/>')])
    # 12/18 手本 P0「同じ催しがホームに何度も出る」→ ホームでは1件1回（上の段に出た物・同じ写真は下の段から外す）
    used, uim = set(), set()
    def pick(L_, n=12):
        out = []; vs = set()
        for x in L_:
            if x["o"] in used or (x.get("im") and phok(x) and x["im"] in uim): continue
            v = basho(x)
            if v and v in vs: continue  # 同じ段に同じ場所を2枚並べない（ひらかたパークの観覧車が2枚）
            vs.add(v); out.append(x)
            if len(out) >= n: break
        for x in out:
            used.add(x["o"])
            if phok(x): uim.add(x["im"])
        return out
    def sec(title, href, n, xs, tab, live=False):
        if not xs: return ""
        return (f'<section class="sec" data-tab="{tab}"{" hidden" if tab != "today" else ""}>{head(title, href, f"{n}件")}'
                f'<div class="row">{"".join(gcard(oc(x, live)) for x in xs)}</div></section>')
    _hx = next((x for x in now if x.get("im") in _HERO and phok(x)), None)
    # 12/18 11:20 手本「夜の写真が暗く重く透明感4」→ 昼（日本時間6〜16時）は、きょう開いている昼の催しの明るい写真を大きい1件に（夕方からは光）。どちらを見せるかは開いた時の時刻で（v2list.home6 の dt）
    _DAYNG = {"4b4fc435.webp", "50afa050.webp", "137d1032.webp", "c1f5245d.webp", "6a480a83.webp"}  # c1f5245d 白くかすんだ海・6a480a83 菜の花（12月に春）
    _dayok = lambda x: phok(x) and x.get("k") not in ("light", "xmas", "koyo") and x.get("im") not in _DAYNG and (top_b(x["im"]) or 0) >= 110
    _soft = _pj.get("hero_soft", []) if isinstance(_pj, dict) else []  # 12/18 17:40 手本：大きい1件は光が柔らかく色の少ない写真（月が目で選んだ順）
    _bng = set(_pj.get("big_ng", [])) if isinstance(_pj, dict) else set()  # 12/18 19:05 手本②：大きい1件は中身の写る写真だけ（建物の正面は big_ng で外す）
    _hxd = next((x for im in _soft for x in now if x.get("im") == im and _dayok(x)), None) or next((x for x in now if x.get("im") in _HERO and x.get("im") not in _bng and _dayok(x)), None) or next((x for x in now if _dayok(x) and x.get("im") not in _bng and x.get("im") in set(_pj.get("hero_day", []) if isinstance(_pj, dict) else [])), None)
    hero = (f'<section class="sec big1" data-tab="today"><div class="row">{gcard(oc(_hx))}</div></section>' if _hx else "")
    if _hx: used.add(_hx["o"]); uim.add(_hx["im"])
    wl = f"今週末 {wk[0].month}/{wk[0].day}・{wk[1].day}"
    lt = [x for x in light if phok(x)] or light  # 光の段は夜の写真の物だけ（無い時だけ全部）
    # 12/18 9:00 手本スレッドがホームの完成形を丸ごと作る→ 段の並び・年末年始・くらし・家（nen・kurashi）は届くまで出さない。今は P0（重なり・季節外れの写真）だけ
    endart = sorted([x for x in od if D(x["s"]) <= today and x.get("k") == "art"], key=lambda x: (0 if phok(x) else 1, x["e"]))
    secs = (hero + sec("いま、行ける", "/odekake", len(now), pick(now), "today", live=True) + ksec(kn)
            + sec("光・イルミ", "/odekake?g=light", len(light), pick(lt), "today")
            + sec("まもなく終わる展示", "/odekake?g=art&c=end", len(endart), pick(endart), "today"))
    used.clear(); uim.clear()
    secs += (sec("今週末に行ける", "/odekake?c=we", len(wkend), pick(wkend), "we")
             + sec("今週末、無料で", "/odekake?c=free", len(free), pick(free), "we")
             + sec("もうすぐ始まる", "/odekake?c=soon", len(soon), pick(soon), "we"))
    tabs = [("today", "今日", "#"), ("we", "今週末", "#"), ("new", "新しい店", "/kaiten"), ("light", "イルミ", "/odekake?g=light"), ("free", "無料で", "/odekake?c=free")]  # 12/18 伏せ採点3体「日用品・家と土地はおでかけの表紙と合わない」→ おでかけの入口に（日用品・家と土地は下のメニュー）
    tb = '<div class="tabs" role="tablist">' + "".join(
        f'<a class="tab{" on" if k == "today" else ""}" href="{h}" data-tab="{k}"{" role=\"tab\" aria-selected=\"" + ("true" if k == "today" else "false") + "\"" if h == "#" else ""}>'
        f'<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{TAB_I[k]}</svg>{t}</a>' for k, t, h in tabs) + "</div>"
    # ===== 12/18 9:30 ホーム完成形 v6（手本スレッド kanri/kaizou/mihon-1217/home/README-v6.md・伏せ採点 47.3 で1位）=====
    # 1画面目は写真カードだけ（ロゴ・検索・絵のタブ5・大きい1件）→ 今週末 → 年末年始（市の切替＋答え3行＋7日のこよみ）→ もうすぐ終わる → これから開く店 → くらしとお金 → 無料の光
    _CP = set(_pj.get("card_pref", [])) if isinstance(_pj, dict) else set(); _CL = set(_pj.get("card_low", [])) if isinstance(_pj, dict) else set()
    _crank = lambda x: 0 if x.get("im") in _CP else (2 if x.get("im") in _CL else 1)  # 12/18 13:15 手本：カードは目で選んだ明るく物がはっきりした写真を先・混んだ商店街やビル街は後ろ（photo_ok card_pref / card_low）
    H6 = home6(region, today, wk, L, now, light, wkend, free, kd, kiso, kc, krank, KAIGYO, phok, oc, _hx, E, CHEV, hxd=_hxd, dayok=_dayok, crank=_crank) if os.environ.get("TN_HOME6", "1") != "0" else None
    try:  # 12/18 下のメニュー（v2list.js menu()）の数＝表紙を作った時の本当の数
        _u = set(H6[2]["uim"]) if H6 else set(); _ph = {}; _NOFR = {"4b4fc435.webp", "50afa050.webp", "137d1032.webp", "c1f5245d.webp", "6a480a83.webp"}  # 12/18 10:30 手本：ホームと同じ写真をメニューで使わない・白いビル(50afa050)・ヤシのアウトレット(137d1032)は外す  # 12/18 手本「今週末・無料は冬の昼の明るい写真」＝光・紅葉は外す。目で見て外す写真はここへ
        # 12/18 手本のメニュー採点：夜の写真は3枚のうち1枚（イルミ）だけ・おでかけと今週末無料は明るい昼の写真（上1/3の明るさ110以上）
        _PFALL = {p for v in ((_pj.get("menu_pref", {}) if isinstance(_pj, dict) else {}).values()) for p in v}
        _day = lambda x: phok(x) and x.get("k") not in ("light", "xmas", "koyo") and x.get("im") not in _NOFR and ((top_b(x["im"]) or 0) >= 110 or x.get("im") in _PFALL)
        for _k, _L in (("li", [x for x in light if phok(x) and x.get("im") in _HERO] + [x for x in light if phok(x)]), ("od", [x for x in now if _day(x)]), ("fr", [x for x in (H6[2]["wefree"] if H6 else free) if _day(x)])):
            _pf = (_pj.get("menu_pref", {}) if isinstance(_pj, dict) else {}).get(_k, [])  # 12/18 11:55 手本：季節が合い明るく何が写るか分かる写真を目で選んだ物（photo_ok "menu_pref"）を先に
            _x = next((x for p in _pf for x in _L if x.get("im") == p and p not in _u), None)
            if not _x and _k == "li":  # 12/18 14:45 手本：イルミの写真は明るく被写体の大きい物＝目で選んだ写真（いま開いている光の物）が一覧の項目に無くても使う
                _p = next((p for p in _pf if p not in _u and os.path.exists(os.path.join(L, "assets", "ph", "m", p))), None)
                if _p: _u.add(_p); _ph[_k] = "/assets/ph/m/" + _p; continue
            _x = _x or next((x for x in _L if x.get("im") and x["im"] not in _u), None)
            if _x: _u.add(_x["im"]); _ph[_k] = "/assets/ph/m/" + _x["im"]
        json.dump({"day": today.isoformat(), "light": len(light), "kaiten_week": len(kn), "kaiten_2w": (H6[2]["n_up"] if H6 else None), "we": (H6[2]["n_we"] if H6 else len(wkend)), "we_free": (len(H6[2]["wefree"]) if H6 else len(free)), "now": len(now) + (1 if _hx else 0), "ph": _ph, "towns": _ntowns(L), "okaimono": _noka(L), "g": _G8}, open(os.path.join(L, "shin", "menu.json"), "w", encoding="utf-8"), ensure_ascii=False)
    except Exception: pass
    old = os.path.join(L, "shin", "_old", "cover.html"); os.makedirs(os.path.dirname(old), exist_ok=True)
    open(old, "w", encoding="utf-8").write(page.replace("<head>", '<head><meta name="robots" content="noindex">', 1))
    head = page[page.find("<head>") + 6: page.find("</head>")]
    head = re.sub(r'<link rel="stylesheet" href="/shin/shin\.css[^"]*">|<link rel="preload" href="/shin/sora\.js[^"]*" as="script">|<script>try\{if\(localStorage\.getItem\("usagi_theme"\).*?</script>|<script type="speculationrules">.*?</script>|<script>try\{if\(localStorage\.getItem\("tn_ty2"\).*?</script>|<link rel="stylesheet" href="/shin/look\.css[^"]*"[^>]*>|<script src="/shin/look\.js[^"]*" defer></script>|<link rel="preload"[^>]*as="image"[^>]*>', "", head, flags=re.S)
    top = ('<div class="top"><a class="sp" href="/odekake#q" aria-label="言葉で探す">'
           '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>'
           f'<span class="q"><b>{region}で、どこへ行く？</b><small>「今週末 無料 京都」でも探せる</small></span></a>{tb}</div>'.replace("京都", "京都" if region == "関西" else "横浜"))
    ix = "".join(re.findall(r'<section class="ix[^"]*".*?</section>', page, re.S))
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)
    h1t = re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else f"TOWN NOTE {region}"
    if H6: top, secs = H6[0], H6[1]
    body = (f'<body class="v2l v2c{" v2h" if H6 else ""}" data-l="cover"><h1 class="vh">{E(h1t)}</h1>{top}<main id="main">{secs}</main>{ix}{nav("home")}<div class="sheetx" id="hozon" hidden></div>')
    scripts = "".join(re.findall(r'<script type="application/ld\+json">.*?</script>', page[page.find("</head>"):], re.S))
    out = ('<!doctype html>\n<html lang="ja" data-v2="1"><head>'
           + '<script>try{var q=location.search.match(/[?&]ab=(old|new)/);if(q)localStorage.setItem("tn_ab",q[1]);if(localStorage.getItem("tn_ab")==="old")location.replace("/shin/_old/cover"+location.search)}catch(e){}</script>'
           + head + f'<link rel="stylesheet" href="/shin/v2l.css?v={ver("v2l.css")}">'
           + ('<script>(function(){var q=location.search,d=document.documentElement;if(/[?&]ab=v6/.test(q))return;d.classList.add("v7");if(!/[?&]ab=v7/.test(q)){d.classList.add("v9");if(!/[?&]ab=v9/.test(q))d.classList.add("h10")}})()</script>'  # 12/18 16:30 手本 ホーム v7（明朝の見出し・線と影なし・字だけのタブ）。?ab=v6 で前の形
              '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
              '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@600&display=swap">' if H6 else "")
           + '<script type="speculationrules">{"prerender":[{"where":{"href_matches":["/o/*","/kaiten/*","/odekake","/kaiten"]},"eagerness":"moderate"}]}</script>'
           + "</head>" + body + scripts + f'<script src="/shin/v2list.js?v={ver("v2list.js")}" defer></script><script src="/shin/ip.js" type="module" defer></script></body></html>\n')
    open(path, "w", encoding="utf-8").write(__import__("v2fudo").nf_split(out))
    return True


# ===== ホーム v6 =====
H6_I = {
    "today": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "we": '<rect x="3.5" y="5" width="17" height="15" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "nen": '<path d="M12 3v3M6 9h12l-1.5 11h-9z"/><path d="M9 9V7h6v2"/>',
    "mise": '<path d="M4 9l1.5-5h13L20 9M4 9v11h16V9M4 9h16M10 20v-6h4v6"/>',
    "kurashi": '<path d="M4 11l8-7 8 7v9H4z"/><path d="M10 20v-5h4v5"/>',
}
HEART = '<button type="button" class="hr" aria-label="保存する" data-u="{u}" data-t="{t}" data-kk="o"><svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg></button>'


def gomi_rows(L, region):
    """年末年始の市の表（gomi.tsv）→ 市ごとの答え。日付が文の中に「12/31→1/4」「12/30まで・1/4から」の形ではっきり書かれた時だけこよみに点を置く"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (os.path.join(here, "..", "nenmatsu", "gomi.tsv"), os.path.join(here, "..", "data", "nenmatsu", "gomi.tsv")):
        if os.path.exists(c): break
    else: return []
    out = []
    for ln in open(c, encoding="utf-8"):
        if ln.startswith("#") or not ln.strip(): continue
        f = ln.rstrip("\n").split("\t")
        if len(f) < 7 or f[0] != region: continue
        city, g, yk = f[2], f[3], f[6]
        pr = [(int(a), int(b)) for a, b in re.findall(r"12/(2[4-9]|3[01])\s*(?:→|・|、)\s*1/([4-9]|1[0-2])(?!\d)", g)]
        if not pr:
            m = re.search(r"12/(2[4-9]|3[01])まで[・、，]?\s*1/([4-9]|1[0-2])から", g)
            if m: pr = [(int(m.group(1)), int(m.group(2)))]
        last = sorted({a for a, b in pr}); st = sorted({b for a, b in pr})
        if pr:
            wd = lambda m, d: "月火水木金土日"[datetime.date(2026 if m == 12 else 2027, m, d).weekday()]
            ga = ((f"12/{last[0]}（{wd(12, last[0])}）が最後" if len(last) == 1 else f"地区で12/{last[0]}〜{last[-1]}が最後")
                  + (f"・1/{st[0]}から" if len(st) == 1 else f"・1/{st[0]}〜{st[-1]}から"))
            if "地区" in g and len(last) == 1: ga = "地区で違う・" + ga
        else:
            t = re.split(r"[。（(]", g)[0].strip()
            ga = (t[:30] + "…") if len(t) > 30 else (t or "市の公式で確かめて")
        m = re.match(r"\s*12/(2\d|3[01])\s*[〜~]\s*1/(\d)", yk)
        y = [int(m.group(1)), int(m.group(2))] if m else None
        ya = f"12/{y[0]}〜1/{y[1]}休み・1/{y[1] + 1}から" if y else "休みの日は市の公式で"
        # 12/18 19:05 手本①：点の表をやめ、大きな数字の答え3つ（明朝22px）＋灰色の小さいラベル
        if pr:
            gb = f"12/{last[0]}（{wd(12, last[0])}）" if len(last) == 1 else f"12/{last[0]}〜{last[-1]}"
            gs = "ごみ 最後の日" + ("・地区で違う" if ("地区" in g or len(last) > 1) else "")
        else: gb, gs = "", "ごみ"
        if y:
            d4 = datetime.date(2027, 1, y[1] + 1)
            yb, ys = f"1/{d4.day}（{'月火水木金土日'[d4.weekday()]}）から", f"役所 12/{y[0]}〜1/{y[1]} 休み"
        else: yb, ys = "", "役所"
        out.append({"c": city, "g": last, "s": st, "ga": ga, "y": y, "ya": ya, "gb": gb, "gs": gs, "yb": yb, "ys": ys})
    return out


def _noka(L):
    """メニュー v7c：日用品の値段の右の答え「84品」（値段がある品の数・前の形の data から）"""
    for pp in (("shin", "_old", "kau.html"), ("shin", "_old", "okaimono.html"), ("shin", "kau.html"), ("okaimono.html",)):
        f = os.path.join(L, *pp)
        if os.path.exists(f):
            try:
                n = sum(1 for c in (_data(f).get("cats") or []) if c.get("o"))
                if n: return n
            except Exception: pass
    return None


def _ntowns(L):
    """メニュー v7c：家と土地の値段の右の答え「205の街」（地価の値がある街の数）"""
    try: return sum(1 for t in json.load(open(os.path.join(L, "assets", "towns.json"), encoding="utf-8")) if t.get("r8") or t.get("la")) or None
    except Exception: return None


def tcase(t):
    """12/18 19:05 手本⑦：英字の店名が大文字のまま（BRAND OFF OMOTESANDO LUXE VINTAGE）で重い → 表示だけ頭を大文字（4字以上の大文字の語）。元のデータは変えない"""
    ACR = {"NHK", "JR", "LED", "BBQ", "DIY", "USJ", "IKEA", "UNIQLO", "GU", "ATM", "DJ", "VR", "AR", "TV", "LDK", "NEW", "BIG", "CAFE"} - {"NEW", "BIG", "CAFE"}
    return re.sub(r"(?<![A-Za-z])[A-Z][A-Z'’&]{2,}(?![a-z])", lambda m: m.group(0) if m.group(0) in ACR else m.group(0)[0] + m.group(0)[1:].lower(), t or "")


def wb(t):
    """12/18 手本：題が「スタンプラ／リー」と語の途中で割れる → 字の種類が変わる所（ひらがな→カタカナ・漢字 など）と空白の後にだけ <wbr>（CSS は keep-all）"""
    def k(c):
        o = ord(c)
        return "h" if 0x3040 <= o <= 0x309f else "k" if (0x30a0 <= o <= 0x30ff or c == "ー") else "c" if 0x4e00 <= o <= 0x9fff else "s" if c in " 　・" else "a"
    out, prev = [], ""
    for c in t:
        kc_ = k(c)
        if out and kc_ != prev and prev != "s" and kc_ != "s" and (prev == "h" or kc_ == "a" or prev == "a") and not c.isdigit(): out.append("<wbr>")  # 12/18 17:40 手本③：「横浜赤／レンガ倉庫」→ 漢字とカタカナの間では折らない（ひらがなの後・英字の前後・空白だけ＝文節に近い）  # 12/18 手本：「御堂筋イルミネーション/2026」と年だけ次の行 → 数字の前では折らない
        out.append(html.escape(c))
        if kc_ == "s": out.append("<wbr>")
        prev = kc_
    seg = "".join(out).split("<wbr>")
    if len(seg) > 1 and len(html.unescape(seg[-1]).strip()) <= 2: seg[-2:] = [seg[-2] + seg[-1]]  # 12/18 14:00 手本：最後の1〜2字（「ターナー展」の「展」）だけが次の行に落ちる → 前の語とつなげて1語で下げる
    return "<wbr>".join(seg)


def ctitle(t):
    """12/18 14:45 手本：小さいカードで「ALL OF EVANGELION（」と括弧の前で折れ、副題が2行目に回る → 最後の括弧の副題はカードでは外す（前が6字以上の時だけ・1件ページと大きい1件は全部の題）"""
    m = re.match(r"^(.{6,}?)\s*[（(][^（）()]{1,30}[）)]\s*$", t)
    t = m.group(1) if m else t
    if re.fullmatch(r"[A-Z0-9 &'.,:!\-]{4,}", t) and re.search(r"[A-Z]{3}", t):  # 12/18 v7 手本：英字の大文字だけの題は出さない（ALL OF EVANGELION → All of Evangelion）
        t = " ".join(w.lower() if i and w.lower() in ("of", "the", "and", "in", "at", "to", "a", "on", "for") else w.capitalize() for i, w in enumerate(t.split(" ")))
    return t


def enc(t, c=""):
    """12/18 14:00 手本：英字の大文字だけの題（ALL OF EVANGELION）は見出しより重く見える → 字の半分以上が英字なら class en（字を1段軽く）"""
    ch = [x for x in t if not x.isspace()]
    e = bool(ch) and sum(1 for x in ch if x.isascii() and x.isalpha()) * 2 >= len(ch)
    c = (c + " en").strip() if e else c
    return f' class="{c}"' if c else ""


NOTSHOP = re.compile(r"モデルハウス|モデル店|モデル棟|住宅展示場|展示場|分譲|マンションギャラリー")


def home6(region, today, wk, L, now, light, wkend, free, kd, kiso, kc, krank, KAIGYO, phok, oc, hx, E, CHEV, hxd=None, dayok=None, crank=None):
    WDJ = "月火水木金土日"
    used, uim = set(), set()
    try: _pj6 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "photo_ok.json"), encoding="utf-8"))
    except Exception: _pj6 = {}
    if not isinstance(_pj6, dict): _pj6 = {}
    BIGNG = set(_pj6.get("big_ng", []))  # 12/18 19:05 手本②：大きい枠（大きい1件・写真カード）は中身（作品・人・光）が写る写真だけ。真昼の建物の正面は目で外す
    def take(xs, n, need_ph=False):
        out, vs = [], set()
        for x in xs:
            if x["o"] in used or (phok(x) and x["im"] in uim): continue
            if need_ph and not phok(x): continue
            v = basho(x)
            if v and v in vs: continue
            vs.add(v); out.append(x)
            if len(out) >= n: break
        for x in out:
            used.add(x["o"])
            if phok(x): uim.add(x["im"])
        return out
    def dl(x):  # 日付の形「〜2/14」・近い物は「12/25（金）まで」
        e = D(x["e"]); s = D(x.get("s"))
        if s and s > today: return md(s) + "から"
        return (md(e) + "まで") if (e - today).days <= 14 else f"{e.month}/{e.day}まで"  # 12/18 20:50 伏せ採点④：「〜1/11」と「12/20（日）まで」が混ざる → 全部「〜まで」
    def _left9(x):  # 12/19 b52 ④：大きい1件は終わりが7日以内なら「あとN日」（急ぐ理由）
        e = D(x.get("e")); s0 = D(x.get("s"))
        if not e or (s0 and s0 > today): return ""
        n = (e - today).days
        return " · 今日まで" if n == 0 else (f" · あと{n}日" if 0 < n <= 7 else "")
    def tm(x):
        m = re.search(r"[-〜~]\s*(\d{1,2}:\d\d)", x.get("h") or "")
        return (hm(m.group(1)) + "まで") if m else ""
    def badge(x):
        s, e = D(x.get("s")), D(x["e"])
        if not (s and s <= today <= e): return ""
        od = odays(x, today)
        if od == "?" or od == "R" or (od and not od[0]): return obadge(x, today, True, e)
        if x.get("f") and x.get("k") in ("light", "xmas"): return '<span class="bd"><i></i>今夜 無料</span>'
        return '<span class="bd"><i></i>開催中</span>'
    FORCE = set()  # 目で選んだ写真（light_pref）は phok の夜の基準の外でも出す
    def ph(x, w, h):
        if not (phok(x) or x.get("im") in FORCE): return '<span class="np" aria-hidden="true"></span>'
        return f'<img src="/assets/ph/m/{E(x["im"])}" alt="" width="{w}" height="{h}" loading="lazy" decoding="async" onerror="this.remove()">'
    def short(x, full=False):  # 12/18 11:20 手本：今週末カードの場所は切れない短い名前（長い会場名は市区「神戸市北区」）
        v = (x.get("v") or "").strip()
        if v and len(v) <= (14 if full else 6) and not re.search(r"[。！？]", v): return v  # 12/18 19:20 大きい1件は会場名を切らない（「恵比寿ガーデ」→「恵比寿ガーデンプレイス」）  # 12/18 12:35 手本：「東京都庭園…」と切れる → 6字まで、長い会場は市区（港区・心斎橋）
        a = re.split(r"(?:東京都|北海道|京都府|大阪府|[^\s]{2,3}県)", (x.get("a") or "").strip())[-1].strip()  # 12/18 18:20 「会場名 神奈川県横浜市中区」の形も都府県の後ろから読む
        a = re.sub(r"ほか$", "", a)
        tk = [t for t in a.split() if re.search(r"[市区町村]", t)]
        if tk: a = tk[-1]  # 「川崎市 藤子・F・不二雄ミュージアム 川崎市多摩区」→ 最後の「川崎市多摩区」
        m = re.match(r"(.+?[市区町村])(.+?区)?", a)
        if m: a = (m.group(2) if m.group(2) and len(m.group(1) + m.group(2)) > 7 else m.group(1) + (m.group(2) or ""))  # 12/18 18:20 手本④：「中区」でなく「横浜市中区」と市から（7字まで）
        return a if a and len(a) <= (10 if full else 7) else (re.sub(r"[・の\s]+$", "", v[:6]) if v else basho(x))
    def card(x, cls="cc", w=170, h=213, wkd=False):
        u = "/o/" + x["o"]; l2 = " · ".join(v for v in ((md(D(x["e"])).split("（")[0] + "まで" if wkd else tm(x)), (short(x) if wkd else basho(x))) if v)  # 12/18 10:50 手本：今週末のカードにも終わりの日（場所の行の頭に1行で）
        bd = "" if wkd else badge(x)  # 手本④：今週末の段に「今夜」の札を出さない
        return (f'<a class="{cls}" href="{u}" data-s="{x.get("s", "")}" data-e="{x.get("e", "")}"><div class="pw">{ph(x, w, h)}{bd}{HEART.format(u=u, t=E(x["t"][:60]))}</div>'
                + f'<b{" class=\"e1\"" if enc(ctitle(x["t"])) else ""}>{wb(tcase(ctitle(x["t"])))}</b><p class="p">{E(l2 if wkd else " · ".join(v for v in (dl(x), basho(x)) if v))}</p></a>')  # 12/18 18:20 手本⑤：どのカードも「題→日付・場所」  # 手本①：今週末の段は全部が土日に開く物なので日付の行を省き、場所の行まで1画面目に
    EN7 = {"今週末": "THIS WEEKEND", "もうすぐ終わる": "LAST CHANCE", "新しい店": "NEW OPENINGS", "くらしとお金": "DAILY LIFE", "無料で行ける光・イルミ": "FREE LIGHTS"}
    def sh(title, href="", more="", extra=""):
        en = next((v for k, v in EN7.items() if title.startswith(k)), "")
        return (f'<div class="sh">' + (f'<small class="en7">{en}</small>' if en else "") + f'<h2>{title}</h2>{extra}' + (f'<a href="{href}">{more} {CHEV}</a>' if href else "") + "</div>")
    # 1〜3 頭・検索・絵のタブ
    oth = "https://kanto.townnote.app/" if region == "関西" else "https://kansai.townnote.app/"
    ex = "京都" if region == "関西" else "横浜"
    tabs = [("today", "今日", "#top"), ("we", "今週末", "#we"), ("nen", "年末年始", "#nen"), ("mise", "新しい店", "#mise"), ("kurashi", "くらし", "#kurashi")]
    md_ = today.month * 100 + today.day
    tabs[2] = ("nen", "無料で", "#free")  # 12/18 19:31 owner「年末年始とかいらないしゴミとか、そんな要素欲しくない」→ 年末年始のタブ・段は出さない
    top = ('<div class="top" id="top"><div class="hd"><a class="lg" href="/">TOWN <i>NOTE</i></a>'
           f'<span class="ar">{region}</span>'
           '<button type="button" class="so7" aria-label="言葉で探す" onclick="document.getElementById(\'top\').classList.toggle(\'so\')"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#1c1c1c" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg></button></div>'
           '<a class="sp q2" href="/odekake#q" aria-label="言葉で探す"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>'
           f'<span class="q"><b>{region}で、どこへ行く？</b><small>「今週末 無料 {ex}」「クリスマス」でも</small></span></a>'
           '<nav class="it" aria-label="ホームの段">' + "".join(
               f'<a href="{h}"{" class=on" if k == "today" else ""}><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{H6_I[k]}</svg><span>{t}</span></a>'
               for k, t, h in tabs) + "</nav></div>")
    # 4 大きい1件
    hero = ""
    def hb(x, cls):
        used.add(x["o"]); uim.add(x["im"])
        u = "/o/" + x["o"]; l1 = " · ".join(v for v in (dl(x), short(x, True)) if v)  # 12/18 11:46 手本：場所は日付と同じ1行で題の上（「〜2/14 · 東京タワー」）・題は2行まで
        return (f'<a class="hb6{cls}" href="{u}"><div class="pw"><img src="/assets/ph/m/{E(x["im"])}" alt="" width="390" height="195" fetchpriority="high" decoding="async">{badge(x)}{HEART.format(u=u, t=E(x["t"][:60]))}</div>'
                f'<b{enc(x["t"], "ht")}>{wb(tcase(x["t"]))}</b><p class="d">{E(l1)}</p></a>')  # 手本⑤ 題→日付・場所
    if hxd:  # 12/18 16:30 手本の伏せ採点：16時からの夜景の大きい1件は「暗く重い」透明感3（43.7）→ 大きい1件は一日中、明るい昼の写真。光の催しは下の段に「今夜」の札で
        hero = hb(hxd, "")
    elif hx and hxd and hxd["o"] != hx["o"]:  # 昼（日本時間6〜16時）は明るい昼の1件・それ以外は光の1件（開いた時の時刻で、描く前に切り替える）
        hero = ('<script>(function(){var h=(new Date().getUTCHours()+9)%24;if(h>=6&&h<16)document.documentElement.classList.add("dt")})()</script>'
                + hb(hxd, " h6d") + hb(hx, " h6n"))
    elif hx or hxd:
        hero = hb(hx or hxd, "")
    _MN = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"]
    if hero: hero = f'<p class="dt7">{_MN[today.month - 1]} {today.day} · {["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"][today.weekday()]}</p>' + hero  # 12/18 v7 英字ラベル（v7 の時だけ見せる）
    # 5 今週末
    def opn(x, d):  # 12/18 10:30 手本④：今週末の段は 土・日 に本当に開く物だけ（金曜の夜だけの物・休みの日の物を外す）
        s, e = D(x.get("s")), D(x["e"])
        if not (s and s <= d <= e): return False
        od = odays(x, d)
        return not (isinstance(od, tuple) and not od[0])
    NEAR = ("東京", "神奈川") if region == "関東" else ("大阪", "京都", "兵庫")
    wkend = [x for x in wkend if opn(x, wk[0]) or opn(x, wk[1])]
    wkend = sorted(wkend, key=lambda x: (0 if any(n in (x.get("p") or "") for n in NEAR) else 1, crank(x) if crank else 1, 0 if (dayok and dayok(x)) else 1))  # 手本③ 近い都府県を先・11:20 その中で明るい昼の写真を先、夜の写真は後ろ  # 手本③：わたしの街が無い時は近い都府県を先に（並びは元のまま）
    we = take(wkend, 10, need_ph=True)
    s_we = (f'<section class="sec" id="we">{sh(f"今週末 {wk[0].month}/{wk[0].day}・{wk[1].day}", "/odekake?c=we", f"週末に開く{len(wkend)}件")}<div class="row cr2">{"".join(card(x, wkd=True) for x in we)}</div></section>') if we else ""
    # 6 年末年始
    s_nen = ""
    if os.environ.get("TN_NENMATSU") == "1" and (md_ >= 1201 or md_ <= 110):  # 12/18 19:31 owner の決定で止めた（年末年始・ごみ・役所の段）
        G = gomi_rows(L, region)
        try: NS = json.load(open(os.path.join(L, "shin", "nenshi.json"), encoding="utf-8"))
        except Exception: NS = {}
        Y = today.year + 1 if today.month == 12 else today.year
        left = (datetime.date(Y, 1, 1) - today).days
        f1 = re.sub(r"(地下街|駅ビル.*|[BＢ]\d[FＦ].*|店)$", "", (NS.get("f1") or "").split()[-1]) if NS.get("f1") else ""
        hs = (f'元日{NS["n1"]}店・早いのは{f1} {NS["t1"]}' if NS.get("n1") and f1 else "元日に開く店と時間")
        base = "大阪市" if region == "関西" else "横浜市"
        if G and not any(r["c"] == base for r in G): base = G[0]["c"]
        days = [datetime.date(Y - 1, 12, 29) + datetime.timedelta(days=i) for i in range(7)]
        dh = "".join(f'<div class="dh{" g" if (d.month == 1 and d.day == 1) or d.weekday() == 6 else " sa" if d.weekday() == 5 else ""}"><b>{(str(d.month) + "/" + str(d.day)) if i == 0 or (d.month == 1 and d.day == 1) else d.day}</b><small>{WDJ[d.weekday()]}</small></div>' for i, d in enumerate(days))
        opts = "".join(f'<option value="{E(r["c"])}"{" selected" if r["c"] == base else ""}>{E(r["c"])}</option>' for r in G)
        s_nen = (f'<section class="sec" id="nen"><div class="sh"><small class="en7">YEAR END · NEW YEAR</small><h2>年末年始' + (f'<small>元日まであと{left}日</small>' if 0 < left <= 40 else "") + '</h2>'
                 + (f'<label class="city"><span id="nc">{E(base)}</span> ▾<select id="ncs" aria-label="市をえらぶ">{opts}</select></label>' if G else "") + '</div>'
                 + '<div class="an3">'
                 + f'<a href="/nenmatsu"><small id="ngs">ごみ 最後の日</small><b id="ngb">…</b></a>'
                 + (f'<a href="/hatsuuri"><small>初売り 元日{NS["n1"]}店</small><b>1/1 {E(NS["t1"])}〜</b></a>' if NS.get("n1") and NS.get("t1") else f'<a href="/hatsuuri"><small>初売り</small><b class="tx">{E(hs)}</b></a>')
                 + f'<a href="/nenmatsu"><small id="nys">役所</small><b id="nyb">…</b></a></div>'
                 + '<details class="nd"><summary>くわしく</summary>'
                 + '<div class="ans">'
                 + f'<a href="/nenmatsu"><b>ごみ</b><span id="nga">…</span><i>›</i></a>'
                 + f'<a href="/hatsuuri"><b>初売り</b><span>{E(hs)}</span><i>›</i></a>'
                 + f'<a href="/nenmatsu"><b>役所</b><span id="nya">…</span><i>›</i></a></div>'
                 + f'<div class="tl" id="ntl" data-t1="{E(NS.get("t1", ""))}"><div class="ln"></div>{dh}</div>'
                 + f'<p class="src"><span id="nex"></span>市を変えると、その市の日に変わります・ごみ{len(G)}市区・市と店の公式で{today.month}/{today.day}確認</p></details>'
                 + '<script type="application/json" id="ngj">' + json.dumps(G, ensure_ascii=False).replace("</", "<\\/") + '</script></section>')
    # 7 もうすぐ終わる（7日以内に終わる・開催中）
    endl = sorted([x for x in now if (D(x["e"]) - today).days <= 7], key=lambda x: (x["e"], 0 if phok(x) else 1))
    BIGOK = set(_pj6.get("big_ok", []))  # ある時は、写真カードはこの表（目で選んだ中身の写る写真）だけ
    e1 = take([x for x in endl if phok(x) and x["im"] not in BIGNG and x["im"] not in set(_pj6.get("light_ng", [])) and (not BIGOK or x["im"] in BIGOK)], 1, need_ph=True)  # 12/18 18:20 手本②：2〜3画面目に写真が無い→1件目は幅いっぱいの写真カード（3:2）
    er = take(endl, 3)
    def endtag(x):
        e = D(x["e"]); t = tm(x)
        if e == today:
            m = re.match(r"(\d{1,2}):(\d\d)", t)
            return (f"きょう{int(m.group(1))}時{'' if m.group(2) == '00' else m.group(2) + '分'}まで" if m else "きょうまで")
        if (e - today).days == 1: return "あすまで"
        return f"{WDJ[e.weekday()]}曜まで" if (e - today).days <= 6 else md(e) + "まで"
    def eth(x):
        e = D(x["e"])
        return (f'<span class="dtg"><b>{e.day}</b><small>{"きょう" if e == today else WDJ[e.weekday()]}</small></span>')
    def ew(x):
        u = "/o/" + x["o"]
        return (f'<a class="ew" href="{u}" data-e="{x["e"]}"><div class="pw"><img src="/assets/ph/m/{E(x["im"])}" alt="" width="390" height="260" loading="lazy" decoding="async" onerror="this.remove()">{HEART.format(u=u, t=E(x["t"][:60]))}</div>'
                f'<b>{wb(tcase(ctitle(x["t"])))}</b><p class="p">{E(" · ".join(v for v in (endtag(x), basho(x)) if v))}</p></a>')
    s_end = (f'<section class="sec">{sh("もうすぐ終わる", "/odekake?c=end", f"{len(endl)}件")}' + "".join(ew(x) for x in e1) + '<div class="ls">'
             + "".join(f'<a class="lr" href="/o/{x["o"]}" data-e="{x["e"]}">{eth(x)}<span class="t"><b>{E(x["t"])}</b><small>{E(basho(x))}</small></span><span class="pl">{E(endtag(x))}</span></a>' for x in er)
             + "</div></section>") if (er or e1) else ""
    # 8 これから開く店（まだ開いていない店・物を売る店を先に）
    up = [x for x in kd if x.get("sp") and x.get("w") == "soon" and kiso(x) and 1 <= (kiso(x) - today).days <= 14 and x.get("bg") != "閉店"]
    up = [x for x in up if not NOTSHOP.search((x.get("t") or "") + " " + (x.get("k") or ""))]  # 手本⑤：モデルハウス・展示場は店でない
    up = sorted(up, key=lambda x: (krank(x), kiso(x)))  # 物を売る・食べる店が先・宿やスキー場は後ろ
    def kl(x):
        d = kiso(x); c = kc(x); g = x.get("k") or ""
        tag = "あす" if (d - today).days == 1 else WDJ[d.weekday()]
        sub = " · ".join(v for v in ((x.get("bg") if x.get("bg") not in ("開店", None, "") else ""), ("開業" if g in KAIGYO else ""), g if g not in ("その他", "") else "", c["l2"]) if v)
        return f'<a class="lr" href="{E(c["href"])}"><span class="dtg"><b>{d.day}</b><small>{tag}</small></span><span class="t"><b>{E(tcase(x["t"]))}</b><small>{E(sub)}</small></span></a>'
    m1 = next((x for x in up if kc(x)["img"] and (x.get("im") or "") not in BIGNG and not any(b and b in kc(x)["img"] for b in BIGNG)), None)  # 12/18 20:50 よその写真（PR TIMES）も名前の一部で外す（字の大きいチラシ）  # 12/18 19:05 手本③：新しい店の1件目も写真カード（3:2）
    def mw(x):
        d = kiso(x); c = kc(x)
        tag = ("あす" if (d - today).days == 1 else f"{d.month}/{d.day}（{WDJ[d.weekday()]}）") + "開店"
        return (f'<a class="ew" href="{E(c["href"])}"><div class="pw"><img src="{E(c["img"])}" alt="" width="390" height="260" loading="lazy" decoding="async" onerror="this.closest(\'.ew\').remove()"></div>'
                f'<b>{wb(tcase(x["t"]))}</b><p class="p">{E(" · ".join(v for v in (tag, c["l2"]) if v))}</p></a>')
    rest = [x for x in up if x is not m1]
    def mc9(x):  # 12/19 4:40 owner「文字ばかり」：新しい店は写真カードの横1列だけ（写真＋店名1行＋開く日）
        d = kiso(x); c = kc(x)
        return (f'<a class="c9" href="{E(c["href"])}"><div class="im"><img src="{E(c["img"])}" alt="" width="196" height="136" loading="lazy" decoding="async" onerror="this.closest(\'.c9\').remove()"></div>'
                f'<div class="t"><b>{E(tcase(x["t"]))}</b><small>{d.month}/{d.day}開店</small></div></a>')
    mp = [x for x in up if kc(x)["img"] and (x.get("im") or "") not in BIGNG and not any(b and b in kc(x)["img"] for b in BIGNG)][:5]
    s_mise = (f'<section class="bd9" id="mise"><div class="sh9"><div><h2>新しい店</h2></div><a href="/kaiten">すべて ›</a></div><div class="sc9">{"".join(mc9(x) for x in mp)}</div></section>') if len(mp) >= 2 else ""
    # 9 くらしとお金（ある頁だけ）
    try: rd = open(os.path.join(L, "_redirects"), encoding="utf-8").read()
    except Exception: rd = ""
    def has(n): return bool(re.search(r"(?m)^/" + re.escape(n) + r"/?\s", rd)) or any(os.path.exists(os.path.join(L, *pp)) for pp in ((n + ".html",), (n, "index.html"), ("shin", n + ".html")))
    KR = [("fudosan-list", "家と土地", "街ごとの土地の値段", '<path d="M3 21h18M5 21V10l7-5 7 5v11"/><path d="M9 21v-6h6v6"/>'),  # 12/19 b49 ③：ホームの入口から「くらし」へ
          ("ikura", "実家、いま売るといくら？", "街と広さで、去年の売れた値段から", '<path d="M4 11l8-7 8 7v9H4z"/><path d="M10 20v-5h4v5"/>'),
          ("kaitai", "解体の補助", "締め切りが近い市から", '<path d="M4 20h16M6 20V9h6v11M12 13h6v7M9 9V5h9"/>'),
          ("okaimono", "日用品の値段", "同じ品の値段をくらべる", '<path d="M6 4l6 8 6-8M6 12h12M6 16h12M12 12v8"/>')]
    kr = "".join(f'<a class="nr" href="/{h}"><span class="ic"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#17703d" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ic}</svg></span><span class="t"><b>{t}</b></span>{CHEV}</a>' for h, t, sub, ic in KR if has(h))  # 12/19 4:40：説明の小さい字は消す
    s_kr = (f'<section class="sec" id="kurashi">{sh("くらしとお金")}<div class="nn">{kr}</div></section>') if kr else ""
    # 10 無料で行ける光・イルミ（夜の写真だけ・2×2）
    fl = [x for x in light if x.get("f")]
    # 12/18 18:20 手本③：暗い夜の写真（アウトレット等）が透明感を下げる→ photo_ok "light_pref"（月が目で選んだ空の青い・明るい光の写真）を先、"light_ng" は使わない、残りは明るい順
    LP = list(_pj6.get("light_pref", [])) if isinstance(_pj6, dict) else []
    LN = set(_pj6.get("light_ng", [])) if isinstance(_pj6, dict) else set()
    fr = []; FORCE.update(LP)
    for x in sorted(fl, key=lambda x: (LP.index(x["im"]) if x.get("im") in LP else 99, -float(_YB.get(x.get("im") or "", 0) or 0))):
        im = x.get("im")
        if not im or im in LN or im in uim or x["o"] in used or not (im in LP or phok(x)): continue
        fr.append(x); used.add(x["o"]); uim.add(im)
        if len(fr) >= 6: break
    s_fr = (f'<section class="sec" id="free">{sh("無料で行ける光・イルミ", "/odekake?g=light&c=free", f"{len(fl)}件")}<div class="row cr2">{"".join(card(x) for x in fr)}</div></section>') if len(fr) >= 2 else ""  # 12/18 19:05 手本⑤：2×2 をやめ横に流れる1列
    js = ("<script>(function(){var j=document.getElementById('ngj');if(!j)return;var G=JSON.parse(j.textContent),s=document.getElementById('ncs'),tl=document.getElementById('ntl'),t1=tl.dataset.t1;"
          "function el(c,h){var d=document.createElement('div');d.className=c;if(h)d.innerHTML=h;return d}"
          "function draw(c){var r=G.filter(function(x){return x.c===c})[0]||G[0];if(!r)return;document.getElementById('nc').textContent=r.c;document.getElementById('nga').textContent=r.ga;document.getElementById('nya').textContent=r.ya;"
          "var q=function(i,t,x){var e=document.getElementById(i);if(e){e.textContent=t;if(x!==undefined)e.className=x?'':'tx'}};q('ngb',r.gb||r.ga,r.gb);q('ngs',r.gs);q('nyb',r.yb||r.ya,r.yb);q('nys',r.ys);"
          "var ex=document.getElementById('nex');ex.textContent=s.dataset.u?'':r.c+'の例・';"
          "[].slice.call(tl.querySelectorAll('.ln2,.c')).forEach(function(n){n.remove()});"
          "var D=[29,30,31,1,2,3,4];function row(n,f){if(!f)return;tl.appendChild(el('ln ln2',n));D.forEach(function(d,i){tl.appendChild(el('c',f(d,i)||''))})}"
          "if(r.g.length)row('ごみ',function(d,i){var mx=r.g[r.g.length-1];if(i<3&&r.g.indexOf(d)>=0)return d===mx?'<em class=dot></em><span class=lb>最後</span>':'<em class=\"dot s\"></em>';if(i===6&&r.s.length)return r.s[0]===4?'<em class=\"dot o\"></em><span class=lb>再開</span>':'<span class=\"lb l\">1/'+r.s[0]+'〜</span>'});"
          "if(t1)row('初売り',function(d,i){if(i===3)return'<em class=dot></em><span class=lb>'+t1+'〜</span>'});"
          "if(r.y)row('役所',function(d,i){var on=(i<3&&d>=r.y[0])||(i>=3&&d<=r.y[1]);if(on)return'<i class=off></i>'+(i===0||(d===r.y[0]&&i<3)?'<span class=\"lb l\">休み</span>':'');if(i>=3&&d===r.y[1]+1)return'<em class=\"dot o\"></em><span class=lb>開く</span>'})}"
          "var c0=null;try{var mm=JSON.parse(localStorage.getItem('tn_mine')||'null');if(mm&&mm[0])G.forEach(function(x){if(String(mm[0]).indexOf(x.c)>=0)c0=x.c});c0=localStorage.getItem('tn_ncity')||c0}catch(e){}"
          "if(c0&&G.some(function(x){return x.c===c0})){s.value=c0;s.dataset.u=1}draw(s.value);s.onchange=function(){s.dataset.u=1;try{localStorage.setItem('tn_ncity',s.value)}catch(e){}draw(s.value)}})()</script>")
    secs = hero + s_we + s_nen + s_end + s_mise + s_kr + s_fr + js
    # ===== 12/18 21:20 ホーム v9（owner「俺の好きな透明感のあるオシャレに・ちゃんとジャンル分けないと意味わかんない」→ 手本 home8/README-v9.md・伏せ b44 で3回1位）=====
    # 明るい昼の写真に白いカード → 検索 → 「ジャンルから探す」入口 2列×4 → ジャンルごとの段（白に近い淡い地・白い札・白い浮いたカード）→ 新しい店 → くらし。紺・黒い膜・明朝なし。?ab=v7 で前の形
    if os.environ.get("TN_HOME9", "1") != "0":
        G8 = dict(_G8)
        GC = {"art": ("#4c6ef5", "#f7f8fd", "アート・展示", "ART"), "light": ("#c08a12", "#fcfaf5", "光・イルミ", "LIGHTS"), "xmas": ("#c0392b", "#fcf6f5", "クリスマス", "XMAS"),
              "spot": ("#2f8f7a", "#f5faf8", "名所・おでかけ", "SPOTS"), "play": ("#2f9e6b", "#f6faf7", "遊ぶ・動物", "PLAY"), "quest": ("#d9603b", "#fcf8f6", "体験・祭り", "EVENTS")}
        GK = {"art": ("art",), "light": ("light",), "xmas": ("xmas",), "spot": ("spot", "flower", "koyo"), "play": ("play", "animal"), "quest": ("quest", "fes")}
        GH = {g: v[2] for g, v in GC.items()}  # 12/18 22時 手本 b45/b46 ③：段の名前は入口の名前と同じ
        gn = lambda g: sum(G8.get(k, 0) for k in GK[g])
        def gof(x):
            k = x.get("k") or "spot"
            return next((g for g, ks in GK.items() if k in ks), "spot")
        u9, o9 = set(), set()  # v9 は v7 の段とは別に数える（v7 の段は template の中で見えない）
        def ok9(x):
            im = x.get("im")
            return im and (phok(x) or im in FORCE) and im not in BIGNG and im not in LN and im not in u9
        hx9 = hxd or next((x for x in now if dayok and dayok(x) and x.get("im") not in BIGNG), None) or hx
        def t9(t):  # 12/18 22時 手本⑤：カードの題は2行で切れずに終わる長さに（「…」で切らない）・区切りの所で短くする
            t = ctitle(t)
            if len(t) <= 24: return t
            for sep in ("～", "〜", "「", "（", "(", "－", "|", "｜", "【"):  # 空白・中点では切らない（「IBARAKI is Blossoming 続 薬屋の巡遊録」が「続」で切れた）
                i = t.rfind(sep, 8, 25)
                if i > 0: return t[:i].rstrip("・～〜－-|｜　 ")
            return t
        def tw(x):  # カードの題が2行になるか（196px−24・14px ≒ 全角12字）
            vj = (x.get("v") or "").strip()
            t = vj if (re.fullmatch(r"[\x00-\x7f’‘–—]+", x.get("t") or "") and vj and re.search(r"[ぁ-んァ-ン一-龥]", vj) and len(vj) <= 16) else t9(x["t"])
            return sum(0.55 if ord(ch) < 128 else 1 for ch in t) > 12
        def c9(x):
            u = "/o/" + x["o"]
            vj = (x.get("v") or "").strip()
            if re.fullmatch(r"[\x00-\x7f’‘–—]+", x.get("t") or "") and vj and re.search(r"[ぁ-んァ-ン一-龥]", vj) and len(vj) <= 16:  # 12/18 23:20 ④：英字だけの題は和文（会場名）を先に・英字は下の行
                return (f'<a class="c9" href="{u}"><div class="im">{ph(x, 196, 136)}{HEART.format(u=u, t=E(x["t"][:60]))}</div>'
                        f'<div class="t"><b>{E(vj)}</b><small>{E(dl(x))}</small></div></a>')  # 12/19 4:40 owner「文字ばかり」：写真＋題1行＋日付だけ  # 12/19 b50 ⑤：場所と日付
            return (f'<a class="c9" href="{u}"><div class="im">{ph(x, 196, 136)}{HEART.format(u=u, t=E(x["t"][:60]))}</div>'
                    f'<div class="t"><b>{E(tcase(t9(x["t"])))}</b><small>{E(dl(x))}</small></div></a>')
        top9 = f'<div class="hd9"><a class="lg" href="/">TOWN <b>NOTE</b></a><span class="ar">{region}</span></div>'  # 12/19 owner「関西と関東はつなげない」：相手のサイトへのリンクは出さない
        h9 = ""
        if hx9:
            u9.add(hx9.get("im")); used.add(hx9["o"]); o9.add(hx9["o"])
            c, _, nm, _ = GC[gof(hx9)]
            _l2 = sum(0.55 if ord(ch) < 128 else 1 for ch in hx9["t"]) > 17  # 12/19 b49：題が2行の時は写真を少し低くして、1画面目に入口が全部入るように
            h9 = (f'<a class="hr9{" l2" if _l2 else ""}" href="/o/{hx9["o"]}"><img src="/assets/ph/m/{E(hx9["im"])}" alt="" width="350" height="230" fetchpriority="high" decoding="async">'
                  f'<div class="hc">{(f'<span class="pl" style="--c:{c}">{_left9(hx9)[3:]}</span>' if _left9(hx9) else "")}<b>{wb(tcase(hx9["t"]))}</b><small>{E(" · ".join(v for v in (short(hx9, True), dl(hx9)) if v))}</small></div></a>')
        q9 = '<a class="q9" href="/odekake#q"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#8e8e93" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>行きたい所・お店・街の名前</a>'
        # ジャンルごとの物（いま開いている物・光は light）
        pool = {g: [] for g in GK}
        for x in list(now) + [y for y in light if y not in now]:
            pool[gof(x)].append(x)
        # 入口の写真（段のカードと同じでもよいが、入口どうし・大きい1件とは重ねない）
        ent_used = {hx9.get("im")} if hx9 else set()
        GP = (_pj6.get("genre_pref") or {}) if isinstance(_pj6, dict) else {}
        GPN = set((_pj6.get("genre_ng") or [])) if isinstance(_pj6, dict) else set()
        def bsort(xs, g=None, night=False):  # 12/19 0:20 伏せ b49 ②：入口・カードは目で選んだ写真（photo_ok "genre_pref"）→ 明るさ110以上 → 残り
            pr = list(GP.get(g, [])) if g else []
            def k(x):
                im = x.get("im") or ""
                b = float(_YB.get(im, 120) or 0)
                return (pr.index(im) if im in pr else 99, 0 if (night or b >= 110) else 1, 1 if im in GPN else 0)
            return sorted([x for x in xs if (x.get("im") or "") not in GPN] + [x for x in xs if (x.get("im") or "") in GPN], key=k)
        def eimg(xs):
            for x in xs:
                im = x.get("im")
                if im and im not in BIGNG and im not in LN and im not in GPN and im not in ent_used and (phok(x) or im in FORCE or os.path.exists(os.path.join(L, "assets", "ph", "m", im))):
                    ent_used.add(im); return "/assets/ph/m/" + im
            return ""
        def eimg_peek(xs):
            return any(x.get("im") and x["im"] not in BIGNG and x["im"] not in LN and x["im"] not in ent_used and (phok(x) or x["im"] in FORCE or os.path.exists(os.path.join(L, "assets", "ph", "m", x["im"]))) for x in xs)
        GIMG = (_pj6.get("genre_img") or {}) if isinstance(_pj6, dict) else {}
        def gimg(g):  # 12/19 b51 ③：おでかけの段に合う写真が無い時、月が目で選んだそのジャンルの写真（会場の写真）を直に使う
            im = GIMG.get(g)
            if im and im not in ent_used and os.path.exists(os.path.join(L, "assets", "ph", "m", im)):
                ent_used.add(im); return "/assets/ph/m/" + im
            return ""
        def anyimg(xs):  # 最後の手：genre_ng 以外で、ファイルのある写真なら何でも
            for x in xs:
                im = x.get("im")
                if im and im not in GPN and im not in ent_used and im not in BIGNG and os.path.exists(os.path.join(L, "assets", "ph", "m", im)):
                    ent_used.add(im); return "/assets/ph/m/" + im
            return ""
        def ent(href, img, col, en, nm, n):
            if not img: return ""  # 12/19 b51 ①：写真の無い入口（灰色の空箱）は出さない
            return (f'<a class="e9" href="{href}" style="--c:{col}"><i>' + (f'<img src="{E(img)}" alt="" width="96" height="96" loading="lazy" decoding="async" onerror="this.remove()">' if img else "") + "</i>"
                    f'<span>{nm}</span></a>')  # 12/19 4:40 owner「文字ばかり」：件数を消し、写真96px・名前1行  # 12/18 23:20 伏せ b47/b48 ②：英字ラベル・色の点をやめ、件数を名前の下に
        try: _kc = [c for c in (_data(os.path.join(L, "shin", "_old", "kau.html")).get("cats") or []) if c.get("o")]
        except Exception: _kc = []
        try: _tp = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "town_photos.json"), encoding="utf-8"))
        except Exception: _tp = {}
        lp = [x for x in light if x.get("im") in LP] + pool["light"]
        try: _vp = json.load(open(os.path.join(L, "..", "data", "venue_photos.json"), encoding="utf-8"))
        except Exception: _vp = {}
        def vimg(xs):  # 写真の無い催し（関東のアート）は会場の写真（venue_photos・出どころ付き）を入口の小さい絵にだけ使う
            for x in xs:
                v = _vp.get((x.get("v") or "").strip()) if isinstance(_vp, dict) else None
                im = v.get("img") if isinstance(v, dict) else None
                if im and im not in ent_used and os.path.exists(os.path.join(L, "assets", "ph", "m", im)):
                    ent_used.add(im); return "/assets/ph/m/" + im
            return ""
        frd = [x for x in free if x.get("k") not in ("light", "xmas", "koyo") and float(_YB.get(x.get("im") or "", 120) or 0) >= 105]  # 今週末・無料の入口は昼の明るい写真
        es = [ent("/odekake?g=art", gimg("art") or eimg(bsort(pool["art"], "art")) or vimg(pool["art"]) or anyimg(pool["art"]), GC["art"][0], "ART", "アート・展示", gn("art")),
              ent("/odekake?g=light", eimg(bsort(lp, "light", True)), GC["light"][0], "LIGHTS", "光・イルミ", gn("light")),
              ent("/christmas", gimg("xmas") or eimg(bsort(pool["xmas"], "xmas", True)), GC["xmas"][0], "XMAS", "クリスマス", gn("xmas") if gn("xmas") >= 10 else "12/25まで"),  # 12/19 b50 ②：10件未満は件数の代わりに期間  # 12/19 b49 ③：入口はおでかけの6つ＋新しい店＋今週末・無料（家と土地は下の「くらし」）
              ent("/odekake?g=spot,flower,koyo", eimg(bsort(pool["spot"], "spot")) or eimg(bsort([x for x in now if x.get("k") not in ("light", "xmas")], "spot")), GC["spot"][0], "SPOTS", "名所・自然", gn("spot")),
              ent("/odekake?g=play,animal", eimg(bsort(pool["play"], "play")), GC["play"][0], "PLAY", "遊ぶ・動物", gn("play")),
              ent("/odekake?g=quest,fes", eimg(bsort(pool["quest"], "quest")), GC["quest"][0], "EVENTS", "体験・祭り", gn("quest")),
              ent("/odekake?c=free", gimg("free") or eimg(bsort(frd, "free")) or eimg(bsort(free, "free")) or anyimg(free) or anyimg([x for x in now if x.get("k") not in ("light", "xmas")]), "#3a8fb7", "FREE", "今週末・無料", len(free)),
              ent("/kaiten", (kc(m1)["img"] if m1 else next((kc(x)["img"] for x in up if kc(x)["img"]), "")), "#b4532a", "SHOPS", "新しい店", len(up) or "")]
        g9 = '<h2 class="lb9">ジャンルから探す</h2><div class="gr9">' + "".join(es) + "</div>"
        # ジャンルごとの段（大きい1件のジャンルは後ろ・件数の多い順）
        hg = gof(hx9) if hx9 else ""
        order = [g for g in ("light", "we", "art") if g == "we" or g in GK]  # 12/19 4:40 owner「文字ばかり」：ホームの段は3つだけ（光・今週末・アート）。ほかは入口から
        bands = ""
        for g in order:
            xs = [x for x in wkend if x.get("im") and gof(x) not in ("art", "light")] if g == "we" else pool[g]
            if g == "light": xs = sorted(xs, key=lambda x: (LP.index(x["im"]) if x.get("im") in LP else 99, -float(_YB.get(x.get("im") or "", 0) or 0)))
            if g not in ("light", "xmas") and dayok: xs = sorted(xs, key=lambda x: 0 if dayok(x) else 1)
            xs = bsort(xs, g, g in ("light", "xmas")) if g != "we" else xs  # 12/19 b49 ②：目で選んだ写真・明るい写真を先（並びは安定ソートで前の順を保つ）
            cs = []
            for x in xs:
                if ok9(x) and x["o"] not in o9:
                    cs.append(x); u9.add(x["im"]); o9.add(x["o"])
                if len(cs) >= 6: break
            if len(cs) < 2: continue
            if g == "we": c, b, href, hh, nn = "#2f8f7a", "#fff", "/odekake?c=we", "今週末に行ける所", len(wkend)
            else:
                c, b, nm, _ = GC[g]; hh, nn = GH[g], gn(g)
                href = "/christmas" if g == "xmas" else "/odekake?g=" + ",".join(GK[g])
            bands += (f'<section class="bd9" style="--c:{c};--b:{b}"><div class="sh9"><div><h2>{hh}</h2></div><a href="{href}">すべて ›</a></div>'
                      f'<div class="sc9{" two" if any(tw(x) for x in cs) else ""}">{"".join(c9(x) for x in cs)}</div></section>')  # 12/19 b49 ⑥：題の2行の高さは2行の題がある段だけ
        v9 = top9 + h9 + q9 + g9 + bands + s_mise + s_kr + '<a class="ab9" href="/about">サイトについて ›</a>'  # 12/19 4:40：下の開け閉め3つは CSS で隠し、1行だけ
        # 12/19 4:50 手本 home10（owner「文字ばかり・見にくい・早く完成して」）：検索の丸い枠＋丸い写真のジャンルタブ（その場で絞る）＋写真カード1列だけ。?ab=v9 で前の形
        try:
            T10 = [("all", "すべて", None), ("art", "アート", "art"), ("light", "光", "light"), ("spot", "名所", "spot"), ("play", "遊ぶ", "play"), ("quest", "体験", "quest")]
            f10, seen10, im10 = {}, set(hx9 and [hx9["o"]] or []), set(hx9 and [hx9.get("im")] or [])
            for _k, _n, g in T10[1:]:
                if g not in GK: continue
                xs = bsort(pool[g], g, g in ("light", "xmas"))
                cs = []
                for x in xs:
                    im = x.get("im")
                    if im and (phok(x) or im in FORCE) and im not in BIGNG and im not in LN and im not in GPN and x["o"] not in seen10 and im not in im10:
                        cs.append(x); seen10.add(x["o"]); im10.add(im)
                    if len(cs) >= 8: break
                f10[g] = cs
            # 12/19 5:00 owner「季節は？」：季節の輪と1列の最初の3件は季節の物（12/25 まではクリスマス・昼の明るい写真を先）
            sea = None
            if today.month == 12 and today.day <= 25 and ("xmas" in GK or "light" in GK):
                sx = [x for x in pool.get("xmas", []) + pool.get("light", []) if x.get("im") and (phok(x) or x.get("im") in FORCE) and x.get("im") not in BIGNG and x.get("im") not in LN and x.get("im") not in GPN]
                sx = sorted(sx, key=lambda x: 0 if (dayok and dayok(x)) else 1)
                sl, so = [], set()
                for x in sx:
                    if x["o"] in so: continue
                    sl.append(x); so.add(x["o"])
                    if len(sl) >= 8: break
                if len(sl) >= 2: sea = ("sea", "クリスマス", sl)
            feed = []
            if sea:
                for x in sea[2]:
                    if x["o"] in seen10 and not (hx9 and x["o"] == hx9["o"]): continue
                    feed.append((gof(x), x)); seen10.add(x["o"]); im10.add(x.get("im"))
                    if len(feed) >= 3: break
            if hx9 and all(x["o"] != hx9["o"] for _g, x in feed): feed.append((gof(hx9), hx9))
            for i in range(8):
                for _k, _n, g in T10[1:]:
                    if g in f10 and i < len(f10[g]): feed.append((g, f10[g][i]))
            def bd10(x):
                e = D(x.get("e")); s0 = D(x.get("s"))
                if e and not (s0 and s0 > today):
                    n = (e - today).days
                    if n == 0: return "今日まで"
                    if 0 < n <= 7: return f"あと{n}日"
                return "無料" if x.get("f") else ""
            def cd10(g, x):
                u = "/o/" + x["o"]; b = bd10(x)
                return (f'<a class="cd10" href="{u}" data-g="{g}"><div class="im"><img src="/assets/ph/m/{E(x["im"])}" alt="" width="350" height="438" loading="lazy" decoding="async" onerror="this.closest(\'.cd10\').remove()">'
                        + (f'<span class="bg">{b}</span>' if b else "") + HEART.format(u=u, t=E(x["t"][:60]))
                        + f'<div class="cp"><b>{E(tcase(x["t"]))}</b><small>{E(dl(x))}</small></div></div></a>')  # 12/19 5:00 手本 home11：題と日付は写真の下端のガラスの板に
            def chip(k, n, g):
                if g is None: im = hx9.get("im") if hx9 else ""
                else: im = (GIMG.get(g) if GIMG.get(g) and os.path.exists(os.path.join(L, "assets", "ph", "m", GIMG[g])) else "") or (f10.get(g) or [{}])[0].get("im") or ""
                if g is not None and not f10.get(g): return ""
                return f'<button type="button" class="ch10{" on" if k == "all" else ""}" data-k="{k}"><i>' + (f'<img src="/assets/ph/m/{E(im)}" alt="" width="44" height="44" decoding="async">' if im else "") + f'</i>{n}</button>'
            shim = next((kc(x)["img"] for x in up if kc(x)["img"]), "") if up else ""
            chips = "".join(chip(*t) for t in T10) + (f'<a class="ch10" href="/kaiten"><i><img src="{E(shim)}" alt="" width="44" height="44" decoding="async"></i>新しい店</a>' if shim else "")
            # 12/19 5:00 owner「ストーリーにしたりみたいなのも消したんだ」：ジャンルの輪＝ストーリー（押すと全画面・5秒で次へ）
            def sj(x):
                return {"t": tcase(x["t"])[:60], "d": dl(x), "v": short(x, True), "im": "/assets/ph/m/" + x["im"], "u": "/o/" + x["o"]}
            soon = [x for x in now if x.get("im") and (phok(x) or x.get("im") in FORCE) and D(x.get("e")) and 0 <= (D(x["e"]) - today).days <= 7]
            al, ao = [], set()
            for x in soon + [x for x in wkend if x.get("im") and (phok(x) or x.get("im") in FORCE)]:
                if x["o"] in ao or x.get("im") in BIGNG or x.get("im") in GPN: continue
                al.append(x); ao.add(x["o"])
                if len(al) >= 8: break
            SD = {}
            rings = []
            if sea: SD["sea"] = [sj(x) for x in sea[2]]; rings.append(("sea", sea[1], sea[2][0]["im"], True))
            if al: SD["all"] = [sj(x) for x in al]; rings.append(("all", "すべて", al[0]["im"], False))
            for _k, _n, g in T10[1:]:
                if f10.get(g):
                    SD[g] = [sj(x) for x in f10[g]]
                    gi = GIMG.get(g) if GIMG.get(g) and os.path.exists(os.path.join(L, "assets", "ph", "m", GIMG[g])) else f10[g][0]["im"]
                    rings.append((g, _n, gi, False))
            ring = "".join(f'<button type="button" class="rn10{" se" if se else ""}" data-s="{k}"><i><img src="/assets/ph/m/{E(im)}" alt="" width="60" height="60" decoding="async"></i><span>{n}</span></button>' for k, n, im, se in rings)
            sjs = json.dumps(SD, ensure_ascii=False).replace("</", "<\\/")
            STJS = ('<script>(function(){var D=JSON.parse(document.getElementById("sd10").textContent),o,L,i,tm,y0;'
                    'function el(t,c){var e=document.createElement(t);if(c)e.className=c;return e}'
                    'function close(){clearTimeout(tm);if(o){o.remove();o=null;document.documentElement.style.overflow=""}}'
                    'function show(n,dir){if(n<0)n=0;if(n>=L.length)return close();i=n;var x=L[i],w=o.querySelector(".sw");var im=el("img");im.src=x.im;im.alt="";'
                    'var f=o.querySelector(".fr");f.innerHTML="";f.appendChild(im);if(dir){f.style.transition="none";f.style.transform="translateX("+(dir*30)+"%)";f.offsetWidth;f.style.transition="transform .25s ease";f.style.transform="none"}'
                    'o.querySelector(".cpn b").textContent=x.t;o.querySelector(".cpn small").textContent=[x.d,x.v].filter(Boolean).join(" · ");o.querySelector(".cpn").href=x.u;'
                    'o.querySelectorAll(".pg i").forEach(function(b,k){b.className=k<i?"dn":(k==i?"go":"")});'
                    'if(L[i+1]){var p=new Image();p.src=L[i+1].im}clearTimeout(tm);tm=setTimeout(function(){show(i+1,1)},5000)}'
                    'function open(k){L=D[k];if(!L||!L.length)return;o=el("div","sv10");o.innerHTML=\'<div class="pg">\'+L.map(function(){return"<i></i>"}).join("")+\'</div><button type="button" class="xc" aria-label="閉じる">×</button><div class="fr"></div><div class="sw"><span class="lt"></span><span class="rt"></span></div><a class="cpn"><b></b><small></small></a>\';'
                    'document.body.appendChild(o);document.documentElement.style.overflow="hidden";'
                    'o.querySelector(".xc").onclick=close;o.querySelector(".lt").onclick=function(){show(i-1,-1)};o.querySelector(".rt").onclick=function(){show(i+1,1)};'
                    'o.addEventListener("touchstart",function(e){y0=e.touches[0].clientY},{passive:true});o.addEventListener("touchend",function(e){if(y0!=null&&e.changedTouches[0].clientY-y0>80)close();y0=null});'
                    'show(0,0)}'
                    'document.querySelectorAll("#h10 .rn10").forEach(function(b){b.addEventListener("click",function(){open(b.dataset.s)})})})()</script>')
            more = "".join(f'<a class="mo10" data-g="{g}" href="/odekake?g={",".join(GK[g])}">{dict((t[2], t[1]) for t in T10 if t[2])[g]}をもっと見る ›</a>' for g in f10 if f10[g])
            h10 = (f'<div id="h10"><div class="tp10"><a class="lg10" href="/">TOWN <b>NOTE</b></a><span class="ar10">{region}</span>'
                   f'</div><div class="sk10"><a class="sp10" href="/odekake#q"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#222" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg><span>どこへ行く？<small>{region} · いつでも</small></span></a>'
                   f'<div class="st10">{ring}</div><div class="ct10">{chips}</div></div><script type="application/json" id="sd10">{sjs}</script>{STJS}<div class="fd10">{"".join(cd10(g, x) for g, x in feed)}{more}<a class="mo10 all" href="/odekake">おでかけをすべて見る ›</a></div>'
                   '<script>(function(){var r=document.getElementById("h10");r.querySelectorAll("button.ch10").forEach(function(b){b.addEventListener("click",function(){var k=b.dataset.k;r.querySelectorAll("button.ch10").forEach(function(x){x.classList.toggle("on",x===b)});'
                   'r.querySelectorAll(".cd10").forEach(function(c){c.style.display=(k=="all"||c.dataset.g==k)?"":"none"});r.querySelectorAll(".mo10").forEach(function(m){m.style.display=(k=="all"?m.classList.contains("all"):m.dataset.g==k)?"":"none"});window.scrollTo({top:0})})})})()</script></div>')
        except Exception as _e10:
            print("home10 失敗", _e10); h10 = ""
        v9 = h10 + '<div id="v9b">' + v9 + '</div>'
        sw = ('<script>(function(){var d=document.documentElement;if(d.classList.contains("v9"))return;var h=document.getElementById("h9"),t=document.getElementById("v7t");'
              'if(h&&t){var f=t.content.cloneNode(true);h.parentNode.replaceChild(f,h)}})()</script>')
        secs = f'<div id="h9">{v9}</div><template id="v7t">{top}{secs}</template>{sw}'
        top = ""
    return top, secs, {"uim": set(uim), "n_up": len(up), "n_we": len(wkend), "wefree": [x for x in wkend if x.get("f")]}
