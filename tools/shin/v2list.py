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


def card(x, today):
    s, e = D(x.get("s")), D(x.get("e"))
    on = s and e and s <= today <= e
    l1 = (md(s) + "から") if s and s > today else (("〜" + md(e)) if e else "")
    m = re.search(r"[-〜~]\s*(\d{1,2}:\d\d)", x.get("h") or "")
    if on and m and e: l1 = f"〜{e.month}/{e.day} · {m.group(1)}まで"
    bd = ""
    if on and x.get("k") == "light": bd = '<span class="bd"><i></i>開催中</span>'
    elif on and e and (e - today).days <= 7: bd = '<span class="bd">まもなく終了</span>'
    elif s and s > today and (s - today).days <= 7: bd = '<span class="bd">まもなく開始</span>'
    im = (f'<img src="/assets/ph/m/{E(x["im"])}" alt="" loading="lazy" decoding="async" width="164" height="164">' if x.get("im") else
          '<span class="np" aria-hidden="true"></span>')
    wk = weekend(today)
    fl = " ".join(f for f, ok in (("we", s and e and s <= wk[1] and e >= wk[0]), ("end", on and e and (e - today).days <= 7), ("free", x.get("f")), ("soon", s and s > today)) if ok)
    txt = " ".join(str(x.get(k) or "") for k in ("t", "v", "a", "hk", "ds", "p"))
    return (f'<a class="c" href="/o/{E(x["o"])}" data-f="{fl}" data-p="{E(x.get("p", ""))}" data-k="{E(x.get("k", ""))}" data-q="{E(txt[:240])}" data-s="{x.get("s", "")}" data-e="{x.get("e", "")}">'
            f'<div class="ph">{im}{bd}<button type="button" class="hr" aria-label="保存する" data-u="/o/{E(x["o"])}" data-t="{E(x["t"][:60])}"><svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg></button></div>'
            f'<h3>{E(x["t"])}</h3><p class="m k">{E(l1)}</p><p class="m">{E(x.get("v") or x.get("a") or "")}</p></a>')


def gcard(c):
    """共通のカード（c: href t img bd l1 l2 f p k s e q）"""
    im = (f'<img src="{E(c["img"])}" alt="" loading="lazy" decoding="async" width="164" height="164">' if c.get("img") else
          '<span class="np" aria-hidden="true"><svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#b5b5b5" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9.5L5.5 4h13L20 9.5"/><path d="M4 9.5a2.7 2.7 0 0 0 5.3 0 2.7 2.7 0 0 0 5.4 0 2.7 2.7 0 0 0 5.3 0"/><path d="M5.5 12v8h13v-8M10 20v-4h4v4"/></svg></span>')
    return (f'<a class="c" href="{E(c["href"])}" data-f="{E(c.get("f", ""))}" data-p="{E(c.get("p", ""))}" data-k="{E(c.get("k", ""))}" data-q="{E(c.get("q", "")[:240])}" data-s="{c.get("s", "")}" data-e="{c.get("e", "")}">'
            f'<div class="ph">{im}{c.get("bd", "")}<button type="button" class="hr" aria-label="保存する" data-u="{E(c["href"])}" data-t="{E(c["t"][:60])}" data-kk="{c.get("kk", "o")}"><svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg></button></div>'
            f'<h3>{E(c["t"])}</h3><p class="m k">{E(c.get("l1", ""))}</p><p class="m">{E(c.get("l2", ""))}</p></a>')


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
           + head + f'<link rel="stylesheet" href="/shin/v2l.css?v={ver("v2l.css")}">'
           + '<script type="speculationrules">{"prerender":[{"where":{"href_matches":["/o/*","/kaiten/*"]},"eagerness":"moderate"}]}</script>'
           + "</head>" + body + scripts + f'<script src="/shin/v2list.js?v={ver("v2list.js")}" defer></script><script src="/shin/ip.js" type="module" defer></script></body></html>\n')
    open(path, "w", encoding="utf-8").write(out)
    return True


def kaiten(path, L, ver, region="関西"):
    """開店・閉店の一覧（/kaiten）"""
    page = open(path, encoding="utf-8").read()
    if 'data-v2="1"' in page: return False
    m = re.search(r'<script id="d" type="application/json">(.*?)</script>', page, re.S)
    if not m: return False
    d = json.loads(m.group(1)); today = datetime.date.today()
    its = [x for x in d.get("items", []) if x.get("sp") and re.match(r"\d{8}", x.get("id", ""))]
    if len(its) < 20: return False
    def iso(x):
        # 12/17 slug の日付は「アドレスを固定した日」のことがある（マクドナルド 緑橋 20261216-… は 12/21 開店）→ 表示の日付「12/21（月）開店」から
        m = re.match(r"(\d{1,2})/(\d{1,2})", x.get("d") or "")
        if m:
            mo, da = int(m.group(1)), int(m.group(2)); y = today.year + (1 if mo < today.month - 6 else (-1 if mo > today.month + 6 else 0))
            try: return datetime.date(y, mo, da).isoformat()
            except ValueError: pass
        i = x["id"][:8]; return f"{i[:4]}-{i[4:6]}-{i[6:8]}"
    def city(x):
        a = re.sub(r"^.{2,3}?[都道府県](?!立)", "", x.get("a") or "")
        m = re.match(r"(.{1,5}?[市郡])(.{1,4}?[区町])?", a)
        return (m.group(1) + (m.group(2) or "") if m and m.group(1).endswith("市") else (m.group(0) if m else a[:10])) or x.get("p", "")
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
        C.append({"href": x["sp"], "t": x["t"], "img": x.get("im"), "bd": badge, "l1": x.get("d", ""), "l2": city(x),
                  "f": " ".join(f), "p": x.get("p", ""), "k": x.get("w", ""), "s": iso(x), "e": iso(x), "kk": "k",
                  "q": " ".join(str(x.get(k) or "") for k in ("t", "a", "p", "k", "hk", "bg"))})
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
    return render(path, L, ver, page, "kaiten", f"{region}の開店・閉店", "公式の発表から", len(C), chips, secs)


def odekake(path, L, ver, region="関西"):
    page = open(path, encoding="utf-8").read()
    if 'data-v2="1"' in page: return False
    m = re.search(r'<script id="d" type="application/json">(.*?)</script>', page, re.S)
    if not m: return False
    d = json.loads(m.group(1)); today = datetime.date.today()
    items = [x for x in d.get("items", []) if x.get("o") and D(x.get("e")) and D(x["e"]) >= today]
    if len(items) < 20: return False
    old = os.path.join(L, "shin", "_old", "odekake.html"); os.makedirs(os.path.dirname(old), exist_ok=True)
    open(old, "w", encoding="utf-8").write(page.replace("<head>", '<head><meta name="robots" content="noindex">', 1))
    head = page[page.find("<head>") + 6: page.find("</head>")]
    head = re.sub(r'<link rel="stylesheet" href="/shin/shin\.css[^"]*">|<link rel="preload" href="/shin/sora\.js[^"]*" as="script">|<script>try\{if\(localStorage\.getItem\("usagi_theme"\).*?</script>|<script type="speculationrules">.*?</script>|<script>try\{if\(localStorage\.getItem\("tn_ty2"\).*?</script>|<link rel="stylesheet" href="/shin/look\.css[^"]*"[^>]*>|<script src="/shin/look\.js[^"]*" defer></script>', "", head, flags=re.S)
    def key(x):
        s, e = D(x.get("s")), D(x["e"])
        return (0 if x.get("im") else 1, 0 if s and s <= today else 1, -(x.get("ok") or 0), -(x.get("vb") or 0))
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
    body = (f'<body class="v2l"><h1 class="vh">{h1}（いま行ける・これから {len(items)}件）</h1>{top}<main id="main">{secs}<p class="none" hidden>当てはまる所がありません。言葉を短くするか、チップを「すべて」にしてください。</p></main>'
            f'{ix}{nav("find")}<div class="sheetx" id="hozon" hidden></div>')
    out = ('<!doctype html>\n<html lang="ja" data-v2="1"><head>'
           + '<script>try{var q=location.search.match(/[?&]ab=(old|new)/);if(q)localStorage.setItem("tn_ab",q[1]);if(localStorage.getItem("tn_ab")==="old")location.replace("/shin/_old"+location.pathname.replace(/\\.html$/,"")+location.search)}catch(e){}</script>'
           + head + f'<link rel="stylesheet" href="/shin/v2l.css?v={ver("v2l.css")}">'
           + '<script type="speculationrules">{"prerender":[{"where":{"href_matches":"/o/*"},"eagerness":"moderate"}]}</script>'
           + "</head>" + body + scripts + f'<script src="/shin/v2list.js?v={ver("v2list.js")}" defer></script><script src="/shin/ip.js" type="module" defer></script></body></html>\n')
    open(path, "w", encoding="utf-8").write(out)
    return True
