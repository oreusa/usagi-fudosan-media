"""12/17 不動産・おかいもの v2（手本スレッドの見本 kanri/kaizou/mihon-1217/shinsekkei/fudosan-v2.md）。
v2.py の最後から呼ぶ。前の形は /shin/_old/<name>.html（noindex）・?ab=old で戻る。止める＝TN_V2=0。
カードは1種類（164px・1:1・角16）。写真の無い街・市は小さい地図（map.json の陸と境＋緑の点）。数だけの灰色の箱は使わない。"""
import datetime, html, json, os, re

E = html.escape
PREF = ["大阪", "京都", "兵庫", "奈良", "滋賀", "和歌山"]
PH = {"大阪": "e41c4c1b", "京都": "9e7c0c81", "兵庫": "d2913a56", "滋賀": "bb99bc31", "奈良": "b48bdd2e", "和歌山": "342d4a95"}  # 12/17 透明感の決まり4＝明るい昼の写真だけ（京都の夜の紅葉・和歌山の夜をやめた）
PHC = {"大阪": "中之島・Guilhem Vellut（CC BY 2.0）", "京都": "京都タワー・m-louis（CC BY-SA 4.0）", "兵庫": "神戸港・663highland（CC BY 2.5）",
       "滋賀": "彦根城・Jnn（CC BY 2.1 jp）", "奈良": "平城宮跡・663highland（CC BY-SA 4.0）", "和歌山": "白良浜・663highland（CC BY 2.5）"}  # どれも Wikimedia Commons
CHEV = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>'
HEART = '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>'


def _data(s):
    m = re.search(r'<script id="d" type="application/json">(.*?)</script>', s, re.S)
    return json.loads(m.group(1)) if m else {}


def xy(t):
    return (t["lo"] - 134) * 82.2, (36 - t["la"]) * 100


def defs(MAP):
    land = "".join(MAP["land"].values())
    return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
            f'<path id="ld" d="{land}"/><path id="mbp" d="{MAP["mb"]}"/></defs></svg>')


def tile(x, y, W=26):
    return (f'<svg class="mpv" viewBox="{x - W / 2:.2f} {y - W / 2:.2f} {W} {W}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
            f'<rect x="{x - 80:.1f}" y="{y - 80:.1f}" width="160" height="160" fill="#dfe9f0"/><use href="#ld" fill="#f3f4f1"/>'
            f'<use href="#mbp" fill="none" stroke="#d6d8d2" stroke-width="{W / 87:.2f}"/>'
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{W / 10:.2f}" fill="#17703d" fill-opacity=".14"/>'
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{W / 27:.2f}" fill="#17703d" stroke="#fff" stroke-width="{W / 65:.2f}"/></svg>')


def card(href, t, l1, l2, bd="", img="", mp=None, rk=None, p="", q="", f="", kk="ie"):
    """mp=(x, y, W) で地図のカード・img で写真のカード"""
    if img:
        ph = f'<div class="ph"><img src="{E(img)}" alt="" loading="lazy" decoding="async" width="164" height="164">'
    else:
        ph = f'<div class="ph mp">{tile(*mp)}'
    ph += (f'<span class="bd"><b>{E(bd)}</b></span>' if bd else "")
    ph += f'<button type="button" class="hr" aria-label="保存する" data-u="{E(href)}" data-t="{E(t[:60])}" data-kk="{kk}">{HEART}</button>'
    ph += (f'<span class="rk">{rk}</span>' if rk else "") + "</div>"
    return (f'<a class="c" href="{E(href)}" data-f="{E(f)}" data-p="{E(p)}" data-k="" data-q="{E((q or t)[:240])}" data-s="" data-e="">'
            f'{ph}<h3>{E(t)}</h3><p class="m k">{E(l1)}</p><p class="m">{E(l2)}</p></a>')


def sec(title, cards, more="", href="", key=""):
    if not cards: return ""
    a = (f'<a href="{E(href)}" class="more">{E(more)} {CHEV}</a>' if href else (f'<span class="more">{E(more)}</span>' if more else ""))
    return f'<section class="sec"{f" data-g={chr(34)}{E(key)}{chr(34)}" if key else ""}><div class="sh"><h2>{E(title)}</h2>{a}</div><div class="row">{"".join(cards)}</div></section>'


def man(v):
    return f"{round(v):,}万円"


def pct(v):
    return ("+" if v > 0 else ("−" if v < 0 else "")) + f"{abs(v):.1f}%"


def render(path, L, ver, name, page, h1, sub, chips, body, bar="", extra_head="", ph="", hero=""):
    old = os.path.join(L, "shin", "_old", name + ".html"); os.makedirs(os.path.dirname(old), exist_ok=True)
    open(old, "w", encoding="utf-8").write(page.replace("<head>", '<head><meta name="robots" content="noindex">', 1))
    head = page[page.find("<head>") + 6: page.find("</head>")]
    head = re.sub(r'<link rel="stylesheet" href="/shin/shin\.css[^"]*">|<link rel="preload" href="/shin/sora\.js[^"]*" as="script">|<script>try\{if\(localStorage\.getItem\("usagi_theme"\).*?</script>|<script type="speculationrules">.*?</script>|<script>try\{if\(localStorage\.getItem\("tn_ty2"\).*?</script>|<link rel="stylesheet" href="/shin/look\.css[^"]*"[^>]*>|<script src="/shin/look\.js[^"]*" defer></script>', "", head, flags=re.S)
    ch = "".join(f'<button type="button" class="chip{" on" if k == "all" else ""}" data-c="{E(k)}" aria-pressed="{"true" if k == "all" else "false"}">{E(t)}<em>{c}</em></button>' for k, t, c in chips)
    top = ('<div class="top"><button type="button" class="sp" id="q" aria-label="言葉で探す">'
           '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>'
           f'<span class="q"><b>{E(h1)}</b><small>{E(sub)}</small></span><span id="qn" hidden></span></button>'
           f'<div class="sf" hidden><input type="search" id="qi" placeholder="{E(ph or "街の名前（例：吹田市）")}" enterkeyhint="search" aria-label="言葉で探す"><button type="button" id="qx">閉じる</button></div>'
           + (f'<div class="chips" role="toolbar" aria-label="絞り込み">{ch}</div>' if ch else "") + '</div>')
    if hero: top = hero + '<span id="qn" hidden></span>'
    ix = "".join(re.findall(r'<section class="ix[^"]*".*?</section>', page, re.S))
    scripts = "".join(re.findall(r'<script id="cfg" type="application/json">.*?</script>', page, re.S))
    import v2list
    body = (f'<body class="v2l v2f tomei" data-l="{E(name)}">' + ("" if hero else f'<h1 class="vh">{E(h1)}</h1>') + f'{top}<main id="main">{body}'
            '<p class="none" hidden>当てはまる物がありません。言葉を短くするか、チップを「すべて」にしてください。</p></main>'
            f'{ix}{bar}{v2list.nav("find") if not bar else ""}<div class="sheetx" id="hozon" hidden></div>')
    out = ('<!doctype html>\n<html lang="ja" data-v2="1"><head>'
           + '<script>try{var q=location.search.match(/[?&]ab=(old|new)/);if(q)localStorage.setItem("tn_ab",q[1]);if(localStorage.getItem("tn_ab")==="old")location.replace("/shin/_old/' + name + '"+location.search)}catch(e){}</script>'
           + head + f'<link rel="stylesheet" href="/shin/v2l.css?v={ver("v2l.css")}">' + extra_head
           + '<script type="speculationrules">{"prerender":[{"where":{"href_matches":["/machi/*","/jikka/*","/kaitai-*","/uru*","/ikura"]},"eagerness":"moderate"}]}</script>'
           + "</head>" + body + scripts + f'<script src="/shin/v2list.js?v={ver("v2list.js")}" defer></script><script src="/shin/ip.js" type="module" defer></script></body></html>\n')
    open(path, "w", encoding="utf-8").write(glass_wrap(out))
    return True


KPREF = ["東京", "神奈川", "埼玉", "千葉", "茨城", "栃木", "群馬"]
KPH = {"東京": "52d422d3", "神奈川": "1b7f2fc3", "埼玉": "87c183f0", "千葉": "f59a621b", "茨城": "2eefabb3", "栃木": "764a028e", "群馬": "016d6e50"}
KPHC = {"東京": "丸の内・Basile Morin（CC BY-SA 4.0）", "神奈川": "みなとみらい・Matthide127（CC0）", "埼玉": "川越氷川神社・Ocdp（CC BY-SA 3.0）", "千葉": "千葉ポートタワー・くろふね（CC BY-SA 4.0）",
        "茨城": "偕楽園・Σ64（CC BY 4.0）", "栃木": "日光東照宮・lumoplank（CC0）", "群馬": "草津温泉・くろふね（CC BY-SA 4.0）"}


def ie(path, L, ver, region="関西"):
    """家と土地（/fudosan-list ← shin/ie.html・関東は site/fudosan-list.html。12/19 関東も v2：都県・写真・地図の投影は関東の物）"""
    if not os.path.exists(path): return False
    page = open(path, encoding="utf-8").read()
    if 'data-v2="1"' in page: return False
    d = _data(page); T = d.get("towns") or []
    try: MAP = json.load(open(os.path.join(L, "shin", "map.json"), encoding="utf-8"))
    except Exception: MAP = {}
    if len(T) < 50 or not MAP.get("land"): return False
    KN = region == "関東"
    PREF_, PH_, PHC_ = (KPREF, KPH, KPHC) if KN else (PREF, PH, PHC)
    PJ = MAP.get("pj") if KN else None
    def X(g): return ((g["lo"] - PJ[0]) * PJ[1] + PJ[2], (PJ[3] - g["la"]) * PJ[4] + PJ[5]) if PJ else xy(g)
    FK = "都県" if KN else "府県"
    T = [t for t in T if t.get("xy") or True]
    tw = json.load(open(os.path.join(L, "assets", "towns.json"), encoding="utf-8"))
    LL = {t["id"]: t for t in tw if t.get("la")}
    def href(t): return f"/machi/{t['id']}"
    def mp(t):
        g = LL.get(t["id"]); W = 26 if t["n"].endswith("区") else 60  # 見本の決まり：区は幅26・市町は60
        return (*X(g), W) if g else (125.6, 128.9, 60)
    def q(t): return " ".join([t["n"], t.get("s", ""), t.get("k", ""), t["p"]])
    def l2(t):
        if t.get("m"): return "マンション " + man(t["m"][1])
        if t.get("h"): return "一戸建て " + man(t["h"][1])
        return f"{t['p']}で{t.get('rk')}位" if t.get("rk") else ""
    secs = ""
    # 12/17 第2版：205の街の地価の動きを色で塗った地図（towns.json r8）
    pts = [(X(LL[t["id"]]), t) for t in T if t["id"] in LL and t.get("r8") is not None]
    if pts:
        xs = [p[0][0] for p in pts]; ys = [p[0][1] for p in pts]
        x0, x1, y0, y1 = min(xs) - 4, max(xs) + 4, min(ys) - 4, max(ys) + 4
        def col(v): return "#0f5a30" if v >= 5 else ("#3f9a5e" if v >= 2 else ("#a6d3b3" if v >= 0 else "#c4c4c4"))
        dots = "".join(f'<a href="/machi/{t["id"]}"><circle cx="{x:.1f}" cy="{y:.1f}" r="1.6" fill="{col(t["r8"])}" stroke="#fff" stroke-width=".35"><title>{E(t["n"])} {pct(t["r8"])}</title></circle></a>' for (x, y), t in sorted(pts, key=lambda p: p[1]["r8"]))
        top2 = sorted(pts, key=lambda p: -p[1]["r8"])[:1] + [p for p in sorted(pts, key=lambda p: -p[1]["r8"]) if p[1]["p"] != PREF_[0]][:1]
        lab = "".join(f'<span class="mlab" style="left:{(x - x0) / (x1 - x0) * 100:.1f}%;top:{(y - y0) / (y1 - y0) * 100:.1f}%"><b>{pct(t["r8"])}</b>{E(t.get("s") or t["n"])}</span>' for (x, y), t in top2)
        secs += (f'<section class="blk"><div class="cmap" style="aspect-ratio:{(x1 - x0) / (y1 - y0):.3f}"><svg viewBox="{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}" role="img" aria-label="{len(pts)}の街の地価の動き">'
                 f'<rect x="{x0 - 50:.0f}" y="{y0 - 50:.0f}" width="{x1 - x0 + 100:.0f}" height="{y1 - y0 + 100:.0f}" fill="#dfe9f0"/><use href="#ld" fill="#f3f4f1"/><use href="#mbp" fill="none" stroke="#d6d8d2" stroke-width=".25"/>{dots}</svg>'
                 f'<span class="mt">{len(pts)}の街の地価　2026年・1年</span>{lab}</div>'
                 '<p class="lg"><i style="background:#0f5a30"></i>+5%〜<i style="background:#3f9a5e"></i>+2〜5%<i style="background:#a6d3b3"></i>0〜2%<i style="background:#c4c4c4"></i>下がった</p>'
                 f'<p class="src">ⓘ 令和8年地価公示（国土交通省・各{FK}）住宅地の街ごとの変動率</p></section>')
    # 1 府県ごと（写真）
    pc = []
    for p in PREF_:
        v = [t["r8"] for t in T if t["p"] == p and t.get("r8") is not None]
        if not v: continue
        av = sum(v) / len(v)
        pc.append(card(f"?p={p}", p, "住宅地の地価・街の平均", f"{len(v)}の街・上がった{sum(a > 0 for a in v)}", pct(av), img=f"/assets/ph/m/{PH_[p]}.webp", p=p, q=p))
    secs += sec(f"{FK}ごとの地価", pc, f"{len(pc)}{FK}")
    secs += '<details class="src cr1"><summary>ⓘ 写真の出どころ</summary>' + "／".join(PHC_[p] for p in PREF_ if p in PHC_) + '・Wikimedia Commons</details>'
    # 2 上がった街
    up = sorted([t for t in T if t.get("r8") is not None], key=lambda t: -t["r8"])[:12]
    def upc(i, t):  # 12/17 第7版：2025年と2026年の棒2本＋「205の街で◯位」（ハート・札は外す）
        c = card(href(t), t["n"], "2年続けて上がった" if (t.get("r7") or 0) > 0 else "住宅地の地価・1年", f"{len(T)}の街で{i + 1}位", "", mp=mp(t), p=t["p"], q=q(t))
        if t.get("r7") is not None:
            c = re.sub(r'<svg class="mpv".*?</svg>', lambda _m: bars2(t["r7"], t["r8"]), c, count=1, flags=re.S)
        return re.sub(r'<button type="button" class="hr".*?</button>', "", c, count=1, flags=re.S).replace('<a class="c"', '<a class="c bars"', 1)
    secs += sec("地価が上がった街", [upc(i, t) for i, t in enumerate(up)], f"{len(T)}の街", "#all")
    secs += ('<a class="cta" href="/ikura"><span><b>うちの家、いくらで売れる？</b><small>街をえらんで30秒・名前も要りません</small></span>'
             '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></a>')
    # 3 中古マンションが手ごろ・4 一戸建て
    ms = sorted([t for t in T if t.get("m") and t["m"][0] >= 10], key=lambda t: t["m"][1])[:12]
    secs += sec("中古マンションが手ごろな街", [card(href(t), t["n"], "中古マンションの平均", (f"地価 {pct(t['r8'])}" if t.get("r8") is not None else f"{t['m'][0]}件の平均"), man(t["m"][1]), mp=mp(t), rk=i + 1, p=t["p"], q=q(t)) for i, t in enumerate(ms)])
    hs = sorted([t for t in T if t.get("h") and t["h"][0] >= 10], key=lambda t: t["h"][1])[:12]
    secs += sec("中古一戸建てが手ごろな街", [card(href(t), t["n"], "中古一戸建ての平均", f"土地 {round(t['h'][2])}㎡・{t['h'][0]}件", man(t["h"][1]), mp=mp(t), rk=i + 1, p=t["p"], q=q(t)) for i, t in enumerate(hs)])
    dn = sorted([t for t in T if t.get("r8") is not None and t["r8"] < 0], key=lambda t: t["r8"])[:12]
    secs += sec("地価が下がった街", [card(href(t), t["n"], "住宅地の地価・1年", l2(t), pct(t["r8"]), mp=mp(t), p=t["p"], q=q(t)) for t in dn])
    # 5 府県ごとに全部の街（地価の上がり順）
    secs += '<div id="all"></div>'
    for p in PREF_:
        tp = sorted([t for t in T if t["p"] == p], key=lambda t: -(t.get("r8") if t.get("r8") is not None else -99))
        secs += sec(f"{p}の街", [card(href(t), t["n"], "住宅地の地価・1年" if t.get("r8") is not None else "", l2(t), pct(t["r8"]) if t.get("r8") is not None else "", mp=mp(t), p=p, q=q(t)) for t in tp], f"{len(tp)}の街", key=p)
    foot = re.search(r'"foot":\s*"((?:[^"\\]|\\.)*)"', page)
    note = json.loads('"' + foot.group(1) + '"') if foot else ""
    secs += f'<p class="src">{note}</p>' if note else ""
    chips = [("all", region, len(T))] + [("p:" + p, p, sum(t["p"] == p for t in T)) for p in PREF_ if any(t["p"] == p for t in T)]
    return render(path, L, ver, "ie", page, f"{region}の家と土地", f"{len(T)}の街 · 2026年の地価" + ("の動き" if KN else "と売れた値段"), chips, defs(MAP) + secs)


IE = {}


def run(L, ver):
    out = {}
    for f in ("ie.html", "_old/ie.html"):  # 家と土地の街の数（実家・売るにも使う）。ie を v2 にする前に読む（もう v2 なら前の形の写しから）
        try:
            IE.update({t["id"]: t for t in (_data(open(os.path.join(L, "shin", f), encoding="utf-8").read()).get("towns") or [])})
        except Exception:
            pass
        if IE: break
    for nm, fn in (("ie", ie), ("kaitai-ranking", kaitai), ("jikka", jikka), ("uru", uru), ("kau", oka)):
        try:
            out[nm] = fn(os.path.join(L, "shin", nm + ".html"), L, ver)
        except Exception as e:
            out[nm] = "×" + repr(e)[:120]
    return out


def run_kanto(L, ver):
    """関東（akari site/・平たい置き場）：おかいもの・家と土地（12/19）"""
    out = {}
    for nm, fn in (("okaimono", lambda: oka(os.path.join(L, "okaimono.html"), L, ver, "関東", "okaimono")), ("fudosan-list", lambda: ie(os.path.join(L, "fudosan-list.html"), L, ver, "関東"))):
        try: out[nm] = fn()
        except Exception as e: out[nm] = "×" + repr(e)[:120]
    return out


def _lab(L):
    try:
        m = json.load(open(os.path.join(L, "shin", "map.json"), encoding="utf-8"))
    except Exception:
        return {}, {}
    lab = {}
    for n, x, y, p, *_ in m["lab"]:
        lab.setdefault((n, p), (x, y)); lab.setdefault((n, ""), (x, y))
    return m, lab


def kaitai(path, L, ver, region="関西"):
    """解体の補助金ランキング（/kaitai-ranking ← shin/kaitai-ranking.html）"""
    if not os.path.exists(path): return False
    page = open(path, encoding="utf-8").read()
    if 'data-v2="1"' in page: return False
    d = _data(page); h = d.get("html") or ""
    MAP, lab = _lab(L)
    rows = re.findall(r'<tr data-p="([^"]+)"><th>(\d+)位</th><td><a href="([^"]+)"[^>]*>([^<]+)</a><small[^>]*>([^<]*)</small>.*?</td><td><b>([^<]+)</b>(?:<small[^>]*>([^<]*)</small>)?</td></tr>', h, re.S)
    if len(rows) < 10 or not MAP: return False
    cards = []
    for pf, rk, href, n, sm, amt, note in rows:
        p = pf[:-1] if pf[-1] in "府県" else pf
        CEN = {"大阪市": ("中央区", "大阪"), "京都市": ("中京区", "京都"), "神戸市": ("中央区", "兵庫"), "堺市": ("堺区", "大阪")}
        xy0 = lab.get((n, p)) or lab.get(CEN.get(n, ("", ""))) or lab.get((n, ""))
        if not xy0: continue
        end = "受付終了" in sm
        c = card(href, n, sm.replace("・", " · "), note or "条件は市のページで", amt, mp=(xy0[0], xy0[1], 60), rk=int(rk), p=p, q=f"{n} {pf} {note}", kk="ie")
        sv = sil(L, n, p)
        if sv: c = re.sub(r'<svg class="mpv".*?</svg>', lambda _m: sv, c, count=1, flags=re.S)
        if end: c = c.replace('<span class="bd">', '<span class="bd off">', 1)
        cards.append(c)
    R = re.search(r'var R=(\{.*?\}),K=', d.get("js") or "")
    R = json.loads(R.group(1)) if R else {"wood": [3, 5, "木造"], "steel": [4, 7, "鉄骨造"], "rc": [6, 8, "鉄筋コンクリート造"]}
    go = re.search(r'id="kt-go" href="([^"]+)"', h); go = html.unescape(go.group(1)) if go else "/moushikomi?lite=1"
    calc = ('<section class="blk"><div class="sh"><h2>30秒で費用の目安</h2><a href="#kaitai" class="more">くわしく ' + CHEV + '</a></div>'
            '<div class="calc" id="kc" data-r="' + E(json.dumps(R, ensure_ascii=False)) + '"><div class="seg" role="group" aria-label="建物の種類">'
            + "".join(f'<button type="button" data-k="{k}"{" class=on" if k == "wood" else ""}>{E(v[2].replace("鉄筋コンクリート造", "鉄筋"))}</button>' for k, v in R.items())
            + '</div><div class="tb" role="group" aria-label="広さ">' + "".join(f'<button type="button" data-v="{v}"{" class=on" if v == 30 else ""}>{v}坪</button>' for v in (20, 25, 30, 35, 40, 50))
            + f'</div><div class="big" aria-live="polite"><span id="kv">{R["wood"][0] * 30}万〜{R["wood"][1] * 30}</span><small>万円</small></div><p id="kl">木造30坪・建物だけの目安。塀・庭木・荷物は別</p></div></section>'
            '<script>(function(){var k=document.getElementById("kc"),R=JSON.parse(k.dataset.r),t="wood",v=30;function d(){k.querySelector("#kv").textContent=(R[t][0]*v)+"万〜"+(R[t][1]*v);k.querySelector("#kl").textContent=R[t][2]+v+"坪・建物だけの目安。塀・庭木・荷物は別";'
            'k.querySelectorAll(".seg button").forEach(function(b){b.classList.toggle("on",b.dataset.k===t)});k.querySelectorAll(".tb button").forEach(function(b){b.classList.toggle("on",+b.dataset.v===v)})}'
            'k.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;if(b.dataset.k)t=b.dataset.k;if(b.dataset.v)v=+b.dataset.v;d()})})()</script>')
    # 読み物（費用・補助の中身・片付け・順番）は前の中身をそのまま v2 の字で
    i = h.find('<section id="kaitai"'); doc = h[i:] if i > 0 else ""
    tail = re.search(r'<section id="rank".*?</table></div>(.*?)</section>', h, re.S)
    notes = tail.group(1) if tail else ""
    if notes.strip(): notes = f'<details class="nt1"><summary>順位の決め方と、載っていない市</summary>{notes}</details>'  # 第7版の採点：文字の壁→閉じて1行
    doc = re.sub(r'<a class="dbtn[^"]*"[^>]*>.*?</a>|<button[^>]*>.*?</button>', "", notes + doc, flags=re.S)
    # 12/17 第2版：締め切りが近い補助（受付中の市の本文から、今日より後でいちばん近い締め切り）。日数は見た時に JS で数え直す
    import sys as _s; _s.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kaitai"))
    try:
        import kigen as KG; DRX = KG._D; today = KG._today()
    except Exception:
        DRX = None; today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    RA = {n: a.strip() for pf, rk, hr, n, sm, a, nt in rows}
    dl = []
    for nm, st, tx, href in re.findall(r'<div class="kt-hj"><b>([^<]+)</b>(?:<span[^>]*>[^<]*</span>)?<em class="([^"]*)">[^<]*</em><p>(.*?)</p><a href="([^"]+)"', h, re.S):
        if st or not DRX: continue
        t = re.sub(r"<[^>]+>", "", tx); fy = today.year if today.month >= 4 else today.year - 1; ds = []
        for m in DRX.finditer(t):
            after = t[m.end():m.end() + 8]; before = t[max(0, m.start() - 2):m.start()]
            if not (re.match(r"[）)]?(まで|が締め切り|が締切|締め切り|締切|必着|が期限)", after) or "〜" in before or "～" in before) or t[m.end():m.end() + 1] in "〜～": continue
            y, mo, dd = m.group(1), int(m.group(2)), m.group(3)
            if not 1 <= mo <= 12: continue
            y = int(y) if y else (fy if mo >= 4 else fy + 1)
            try: dt = (datetime.date(y + (mo == 12), mo % 12 + 1, 1) - datetime.timedelta(days=1)) if dd.startswith("末") else datetime.date(y, mo, int(dd))
            except ValueError: continue
            if dt >= today: ds.append((dt, m.start()))
        if not ds: continue
        dt, pos = min(ds)
        cap = set(re.findall(r"上限\s*([\d,]+万円)", t))  # 上限が1つだけの時だけ書く（制度が2つ・地区で違う時は書かない）
        if any((d0, n0) == (dt, nm) for d0, n0, *_ in dl): continue
        ra = RA.get(nm, "")  # ランキングの上限額が、この締め切りの本文にも書いてある時だけ使う（別の制度の額を書かない）
        capx = next(iter(cap)) if len(cap) == 1 else (ra if ra and ra.replace(",", "") in t.replace(",", "") else "")
        dl.append((dt, nm, f"上限{capx}" if capx else "上限は市のページで", href))
    dl.sort()
    dlc = "".join(f'<a class="dc" href="{E(u)}" target="_blank" rel="noopener" data-d="{d.isoformat()}"><b class="ato">あと<span>{(d - today).days}</span>日</b><span class="dn">{E(n)}　{d.month}/{d.day}まで</span><small>{E(c)}</small></a>' for d, n, c, u in dl[:12])
    dls = ('<section class="blk"><div class="sh"><h2>締め切りが近い補助</h2><span class="more">受付中だけ</span></div><div class="row">' + dlc + '</div><p class="src">ⓘ 市の公式の本文の締め切り・予算で早く終わることも</p></section>'
           '<script>(function(){var t=new Date();t.setHours(0,0,0,0);document.querySelectorAll(".dc[data-d]").forEach(function(a){var d=new Date(a.dataset.d+"T00:00:00"),n=Math.round((d-t)/864e5);if(n<0)a.remove();else a.querySelector(".ato span").textContent=n})})()</script>') if dl else ""
    body = (defs(MAP) + dls + sec("上限が高い市", cards, f"{len(cards)}市", "#kaitai") + calc
            + f'<div class="doc">{doc}</div>')
    bar = f'<div class="bar"><div><b>うちの場合はいくら？</b><u>無料・書くのは2つだけ</u></div><a class="go" href="{E(go)}" data-k="下の帯｜無料で聞く">無料で聞く</a></div>'
    pc = {}
    for pf, *_ in rows: p = pf[:-1] if pf[-1] in "府県" else pf; pc[p] = pc.get(p, 0) + 1
    chips = [("all", "すべて", len(cards))] + [("p:" + p, p, pc[p]) for p in PREF if p in pc]
    out = render(path, L, ver, "kaitai-ranking", page, "解体の補助金", f"{region}{len(cards)}市の上限と締め切り", chips, body, bar=bar)
    s = open(path, encoding="utf-8").read().replace('<body class="v2l v2f tomei"', '<body class="v2l v2f hasbar tomei"', 1)
    open(path, "w", encoding="utf-8").write(s)
    return out


def jikka(path, L, ver, region="関西"):
    """実家・空き家ノート（/jikka/ ← shin/jikka.html）"""
    if not os.path.exists(path): return False
    page = open(path, encoding="utf-8").read()
    if 'data-v2="1"' in page: return False
    d = _data(page); h = d.get("html") or ""
    MAP, lab = _lab(L)
    tw = {t["id"]: t for t in json.load(open(os.path.join(L, "assets", "towns.json"), encoding="utf-8")) if t.get("la")}
    by = {}
    for x in d.get("tw") or []:  # 12/17 一覧の全部の街（HTML は大阪だけ・ほかは JS が出していた）。値段は家と土地の表（レインズ 2025年度）
        t = tw.get(x["id"]); n = x["n"]
        if not t or not os.path.exists(os.path.join(L, "shin", "jikka", x["id"] + ".html")): continue
        W = 26 if n.endswith("区") else 60
        hh = (IE.get(x["id"]) or {}).get("h")
        by.setdefault(x["p"], []).append(card(f"/jikka/{x['id']}", n, "一戸建ての平均" if hh else "実家のこと・順番", "レインズ 2025年度" if hh else "売れた値段は少なく出せません", man(hh[1]) if hh else "", mp=(*xy(t), W), p=x["p"], q=f"{n} {t.get('k', '')} {t.get('s', '')} {x.get('k', '')}"))
    n_all = sum(len(v) for v in by.values())
    if n_all < 50 or not MAP: return False
    steps = [("1", "名義を確かめる", "相続の登記は、知った日から3年以内に", "/jikka/shindan/"), ("2", "中の物を片付ける", "片付けの費用の目安", "/kaitai-ranking#katazuke"),
             ("3", "売る・貸す・残すを決める", "街の売れた値段から", "/uru"), ("4", "古ければ解体も", "補助のある市のランキング", "/kaitai-ranking")]
    ls = ('<section class="blk"><div class="sh"><h2>実家のこと、この順番で</h2><a href="/jikka/shindan/" class="more">くわしく ' + CHEV + '</a></div><div class="ls">'
          + "".join(f'<a href="{u}"><i>{a}</i><div><b>{E(b)}</b><small{" class=jpr" if a == "3" else ""}>{E(c)}</small></div>{CHEV}</a>' for a, b, c, u in steps) + '</div></section>')
    body = defs(MAP) + answer(L, "jikka") + ls
    for i, p in enumerate([p for p in PREF if p in by]):
        body += sec(f"{p}の一戸建てが売れた値段" if i == 0 else f"{p}の街", by[p], f"{len(by[p])}の街", key=p)
    note = re.search(r'<p class="dnote">.*?</p>', h, re.S)
    body += f'<div class="doc">{note.group(0)}</div>' if note else ""
    bar = '<div class="bar"><div><b>何から始める？</b><u>3問・約30秒・名前は不要</u></div><a class="go" href="/jikka/shindan/" data-k="下の帯｜診断する">診断する</a></div>'
    chips = [("p:" + p, p, len(by[p])) for p in PREF if p in by]
    chips = [("all", region, n_all)] + chips
    out = render(path, L, ver, "jikka", page, "実家・空き家ノート", f"{region}{n_all}の街 · 売れた値段・空き家・次の順番", [], body, bar=bar)  # 第7版の採点：チップは街の1段だけ
    s = open(path, encoding="utf-8").read().replace('<body class="v2l v2f tomei"', '<body class="v2l v2f hasbar tomei"', 1)
    open(path, "w", encoding="utf-8").write(s)
    return out


def uru(path, L, ver, region="関西"):
    """家を売る前に（/uru ← shin/uru.html）：写真の上＋白いシート＋3つの順番＋街の売れた値段＋読み物＋下の帯"""
    if not os.path.exists(path): return False
    page = open(path, encoding="utf-8").read()
    if 'data-v2="1"' in page: return False
    d = _data(page); h = d.get("html") or ""
    MAP, lab = _lab(L)
    tw = {t["id"]: t for t in json.load(open(os.path.join(L, "assets", "towns.json"), encoding="utf-8")) if t.get("la")}
    T = [t for t in IE.values() if t.get("m") and t["m"][0] >= 20 and t["id"] in tw]
    if len(T) < 10 or not MAP or not h: return False
    T.sort(key=lambda t: -t["m"][0])
    go = re.search(r'href="(/moushikomi[^"]+)"', h); go = html.unescape(go.group(1)) if go else "/moushikomi?lite=1"
    cards = [card(f"/machi/{t['id']}", t["n"], "中古マンションの平均", (f"{t['m'][0]}件・地価 {pct(t['r8'])}" if t.get("r8") is not None else f"{t['m'][0]}件の平均"), man(t["m"][1]),
                  mp=(*xy(tw[t["id"]]), 26 if t["n"].endswith("区") else 60), p=t["p"], q=f"{t['n']} {t.get('k', '')}") for t in T[:24]]
    doc = re.sub(r'<input [^>]*>|<div id="tqo"></div>', "", h)
    body = defs(MAP) + answer(L, "uru") + '<div id="towns"></div>' + sec("あなたの街の売れた値段", cards, f"{len(IE)}の街", "/fudosan-list") + f'<div class="doc">{doc}</div>'
    bar = f'<div class="bar"><div><b>うちの家、いくら？</b><u>無料・お名前は任意</u></div><a class="go" href="{E(go)}" data-k="下の帯｜無料で聞く">無料で聞く</a></div>'
    out = render(path, L, ver, "uru", page, "うちの家、いくらで売れる？", "2025年に売れた値段から", [], body, bar=bar)
    s = open(path, encoding="utf-8").read().replace('<body class="v2l v2f tomei"', '<body class="v2l v2f hasbar tomei"', 1)
    open(path, "w", encoding="utf-8").write(s)
    return out


def _nk(t):
    t = re.sub(r"【[^】]*】|\[[^\]]*\]|（[^）]*）|\([^)]*\)|送料無料|ポイント\S*|あす楽|\d+個|\d+本|\d+缶|\d+袋|まとめ買い|セット|ケース", "", t or "")
    return re.sub(r"[\s・/／\-]+", "", t)[:40]


def same_item(a, b):
    import difflib
    a, b = _nk(a), _nk(b)
    return bool(a and b) and difflib.SequenceMatcher(None, a, b).ratio() >= 0.6


def cmp_shop(c, o):
    """12/18 手本スレッドの確かめ：同じ値段でも「楽天が安い」、比べる店が無くても「楽天が安い」と出ていた。
    ほかの店の同じ単価の品と比べて、本当に安い時だけ「が安い」"""
    w = o.get("w") or ""
    # 12/18 手本スレッド：粉ミルクで「つよいこ」と「はぐくみ」を比べて「楽天が安い」と出ていた → 同じ品（名前が似ている物）とだけ比べる
    oth = [x for x in (c.get("o") or [])[1:] if (x.get("w") or "") != w and x.get("u") is not None and same_item(o.get("n", ""), x.get("n", ""))]
    if not w: return ""
    if not oth or o.get("u") is None:
        # 12/18 手本スレッド：乾電池・麦茶が「楽天の値段」だけ → もう片方の店のいちばん安い単価も（同じ品と言えない時は「別の品」と書く）
        oo = [x for x in (c.get("o") or []) if (x.get("w") or "") not in ("", w) and x.get("u") is not None]
        if oo and o.get("u") is not None:
            m = min(oo, key=lambda x: x["u"]); uu = f'{m["u"]:.1f}円' if m["u"] < 10 else f'{round(m["u"]):,}円'
            return f"{w}の値段（{m.get('w')}のいちばん安い物は{uu}）"
        # 12/18 手本 recheck5：食洗機用洗剤は楽天だけで、もう片方を書いていなかった → 取れていない事をそのまま書く（「無い」とは言わない）
        if w in ("楽天", "Yahoo!"): return f"{w}の値段（{'Yahoo!' if w == '楽天' else '楽天'}は比べる品がまだ取れていない）"
        return f"{w}の値段"
    m = min(oth, key=lambda x: x["u"])
    if m["u"] <= o["u"]: return f"{w}と{m.get('w')}が同じ値段"
    return f"{w}が安い（{m.get('w')}より）"


def oka(path, L, ver, region="関西", name="kau"):
    """日用品の値段くらべ（/okaimono ← 関西 shin/kau.html・関東 okaimono.html）"""
    if not os.path.exists(path): return False
    page = open(path, encoding="utf-8").read()
    if 'data-v2="1"' in page: return False
    d = _data(page); cats = d.get("cats") or []
    if len(cats) < 10: return False
    gk = {}
    for g, ks in d.get("groups") or []:
        for k in ks: gk.setdefault(k, g)
    def drop(o):
        h = [v for v in (o.get("h") or []) if v]
        return round((1 - o["p"] / max(h)) * 100) if h and max(h) > o["p"] else 0
    def pcard(c, o, grid=False):
        dp = drop(o); g = gk.get(c["k"], "その他")
        u = (f'{o["u"]:.1f}円' if o["u"] < 10 else f'{round(o["u"]):,}円') if o.get("u") is not None else f'{o["p"]:,}円'
        bd = f'<span class="bd">値下がり −{dp}%</span>' if dp >= 10 else ""
        ext = o.get("w") or ""
        return (f'<a class="c" href="{E(o["url"])}" target="_blank" rel="nofollow sponsored noopener" data-f="{"down" if dp >= 10 else ""}" data-p="{E(g)}" data-k="" data-q="{E((c["nm"] + " " + o.get("n", "") + " " + g)[:240])}" data-s="" data-e="">'
                f'<div class="ph pd"><img src="{E(o.get("img", ""))}" alt="" loading="lazy" decoding="async" width="164" height="164" referrerpolicy="no-referrer">{bd}'
                f'<button type="button" class="hr" aria-label="保存する" data-u="{E("/okaimono#" + c["k"])}" data-t="{E(c["nm"])}" data-kk="kau">{HEART}</button></div>'
                f'<h3 class="h1l">{E(c["nm"])}</h3><p class="pr">{u}<small>{E(c.get("unit", ""))}あたり</small></p>'
                f'<p class="m" title="{E(o.get("a", ""))}で{o["p"]:,}円 · {E(cmp_shop(c, o))}">{E(short_shop(c, o))}</p></a>')  # 12/18 19:35 手本 okaimono v7：補足は切れない短い1語
    best = [(c, c["o"][0]) for c in cats if c.get("o")]
    down = sorted([x for x in best if drop(x[1]) >= 10], key=lambda x: -drop(x[1]))
    # 12/18 19:35 手本 okaimono v7（伏せ3体とも勝ち）：頭に英字＋明朝の1文、「いま値下がり中」の段をやめていちばん下がった1品を幅いっぱい3:2のタイル
    body = ('<div class="kh"><p class="ey">DAILY PRICES</p><h1>日用品の、<wbr>いちばん安い所。</h1>'
            f'<p>{len(best)}品を、送料込み・1あたりの値段で毎日くらべています。</p></div>')
    if down:
        c0, o0 = down[0]; dp0 = drop(o0)
        u0 = (f'{o0["u"]:.1f}円' if o0["u"] < 10 else f'{round(o0["u"]):,}円') if o0.get("u") is not None else f'{o0["p"]:,}円'
        body += (f'<a class="kf{" k1" if len(down) == 1 else ""}" href="{E(o0["url"])}" target="_blank" rel="nofollow sponsored noopener"><p class="ey">いちばん下がった物 · 30日</p>'
                 f'<div class="ph pd"><img src="{E(o0.get("img", ""))}" alt="" loading="lazy" decoding="async" width="390" height="260" referrerpolicy="no-referrer"><span class="bd">値下がり −{dp0}%</span></div>'
                 f'<div class="l"><h3>{E(c0["nm"])}</h3><p class="pr">{u0}<small>{E(c0.get("unit", ""))}あたり</small></p></div>'
                 f'<p class="m">{E(o0.get("a", ""))}で{o0["p"]:,}円 · {E(short_shop(c0, o0))}</p></a>')
    order = [g for g, _ in d.get("groups") or []]
    for g in order + ["その他"]:
        cs = [pcard(c, o) for c, o in best if gk.get(c["k"], "その他") == g]
        body += sec(g, cs, f"{len(cs)}品", key=g)
    foot = re.search(r'"foot":\s*"((?:[^"\\]|\\.)*)"', page)
    note = json.loads('"' + foot.group(1) + '"') if foot else "このページのお店へのリンクは広告（PR）です。"
    body += f'<p class="src">{note}</p>'
    at = d.get("at", "")[:16]
    chips = [("all", "すべて", len(best))] + ([("down", "値下がり", len(down))] if down else []) + [("p:" + g, g, sum(gk.get(c["k"], "その他") == g for c, _ in best)) for g in order if any(gk.get(c["k"]) == g for c, _ in best)]
    sub = f"{len(best)}品" + (f" · {int(at[5:7])}/{int(at[8:10])} 調べ" if len(at) >= 16 else "")  # 手本：頭の字が切れない長さに
    ok = render(path, L, ver, name, page, "日用品の値段くらべ", sub, chips, body + '<p class="pr0">広告（PR）を含みます</p>', ph="例：トイレットペーパー 洗剤",
                extra_head='<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@600&display=swap">')
    if ok:
        t = open(path, encoding="utf-8").read().replace('<body class="v2l v2f tomei"', '<body class="v2l v2f tomei ok7"', 1)
        open(path, "w", encoding="utf-8").write(t)
    return ok


def short_shop(c, o):
    """12/18 19:35 手本：カードの補足が「…」で切れる → 「最安：楽天」のような短い1語（cmp_shop が本当に安いと言える時だけ「最安」）"""
    t = cmp_shop(c, o); w = o.get("w") or ""
    if not w: return ""
    if "が安い" in t: return f"最安：{w}"
    if "同じ値段" in t: return t
    return f"{w}の値段"


def _kinki(L):
    """近畿レインズ 2025 の近畿圏全体の平均（一戸建て・マンション・土地）"""
    import csv
    R = os.path.join(L, "..", "tools", "fudosan_list", "reins")
    out = {}
    for k, f, col in (("h", "kodate", "価格万円"), ("m", "mansion", "価格万円"), ("t", "tochi", "価格万円")):
        try:
            for r in csv.DictReader(open(os.path.join(R, f + "_2025.csv"), encoding="utf-8")):
                if r["府県"] == "近畿圏全体" and r.get(col): out[k] = float(r[col]); break
        except Exception:
            pass
    return out


def _tw2(L):
    """街ごとの答えの数（売る・実家）：家と土地の表＋統計（空き家・65歳以上）"""
    R = os.path.join(L, "..", "tools", "fudosan_list")
    try:
        tk = json.load(open(os.path.join(R, "toukei.json"), encoding="utf-8")); jis = json.load(open(os.path.join(R, "jis.json"), encoding="utf-8"))
    except Exception:
        tk, jis = {}, {}
    out = []
    for t in IE.values():
        x = {"i": t["id"], "n": t["n"], "p": t["p"]}
        for k in ("h", "m", "t"):
            if t.get(k): x[k] = t[k]
        if t.get("r8") is not None: x["r8"] = t["r8"]; x["rk"] = t.get("rk"); x["of"] = t.get("of")
        s = tk.get(jis.get(t["p"] + "|" + t["n"]) or "", {})
        if s.get("a23") and s.get("a18"): x["a"] = [s["a18"], s["a23"], s.get("j23")]
        if s.get("o25"): x["o"] = s["o25"]
        out.append(x)
    return out


ANS_JS = r"""<script>(function(){var W=document.getElementById("ans");if(!W)return;var D=JSON.parse(document.getElementById("tw2").textContent),K=JSON.parse(W.dataset.k),mode=W.dataset.m,ty="h",cur=W.dataset.i;
var f=function(v){return Math.round(v).toLocaleString("ja-JP")},sg=function(v){return(v>0?"+":v<0?"−":"")+Math.abs(v).toFixed(1)},$=function(s){return W.querySelector(s)};
var NM={h:"一戸建て",m:"マンション",t:"土地"};
function st(b,u,s,g){return'<div><b'+(g?' class="g"':'')+'>'+b+'<small>'+u+'</small></b><span>'+s+'</span></div>'}
function map(x){var w=x.w*2.4,h=w*.75;return'<svg viewBox="'+(x.x-w/2).toFixed(2)+' '+(x.y-h/2).toFixed(2)+' '+w.toFixed(2)+' '+h.toFixed(2)+'" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect x="'+(x.x-200)+'" y="'+(x.y-200)+'" width="400" height="400" fill="#e3edf3"/><use href="#ld" fill="#f6f7f4"/><use href="#mbp" fill="none" stroke="#d9dcd5" stroke-width="'+(w/180).toFixed(3)+'"/><circle cx="'+x.x+'" cy="'+x.y+'" r="'+(w/14).toFixed(2)+'" fill="#17703d" fill-opacity=".12"/><circle cx="'+x.x+'" cy="'+x.y+'" r="'+(w/60).toFixed(2)+'" fill="#17703d" stroke="#fff" stroke-width="'+(w/160).toFixed(3)+'"/></svg>'}
function draw(){var x=D.filter(function(d){return d.i===cur})[0];if(!x)return;var lb="",big="—",em="",s3="",vs="",a;
 if(mode==="uru"){a=x[ty];lb=x.n+"の"+NM[ty]+"・売れた平均";
  if(!a||a[0]<5){em="2025年に売れた数が少なく、平均を出していません"}
  else{var pr=ty==="t"?a[2]:a[1];big=f(pr);em="2025年に"+f(a[0])+"件";
   s3=ty==="h"?st(f(a[2]),"㎡","土地")+st(Math.round(a[4]),"年","建ってから"):ty==="m"?st(f(a[2]),"㎡","広さ")+st(Math.round(a[3]),"年","建ってから"):st(f(a[3]),"㎡","広さ")+st(a[1].toFixed(1),"万円","1㎡あたり");
   var mx=Math.max(pr,K[ty]);vs='<p class="u"><b>'+f(pr)+'万円</b><span class="bw"><i style="width:'+(pr/mx*100).toFixed(0)+'%"></i></span><span class="nm">'+x.n+'</span></p><p><b>'+f(K[ty])+'万円</b><span class="bw"><i style="width:'+(K[ty]/mx*100).toFixed(0)+'%"></i></span><span class="nm">近畿の平均</span></p>'}
  s3+=x.r8!=null?st(sg(x.r8),"%","地価・1年",x.r8>0):""}
 else{a=x.h&&x.h[0]>=5?x.h:null;lb=x.n+"の実家、売るといくら？";if(a){big=f(a[1]);em="一戸建て・2025年に"+f(a[0])+"件売れた平均"}else{em="一戸建ての売れた数が少なく、平均を出していません"}
  if(x.a){var d=x.a[1]-x.a[0];s3+=st(f(Math.abs(d)),d<0?"戸減":"戸増","空き家の数（5年前より）");if(x.a[2])s3+=st((x.a[1]/x.a[2]*100).toFixed(1),"%","家のうち空き家")}
  if(x.o)s3+=st(x.o.toFixed(1),"%","人のうち65歳以上");
  var jp=document.querySelector(".jpr");if(jp)jp.textContent=a?x.n+"なら平均"+f(a[1])+"万円":"街の売れた値段から"}
 $(".hx").innerHTML=x.ph?'<img src="/assets/ph/m/'+x.ph+'.webp" alt="" width="390" height="292"><span class="cr">写真 '+(x.pc||"")+'</span>':map(x);
 $(".ans2 span").textContent=lb;$(".ans2 b").innerHTML=big+(big!=="—"?"<small>万円</small>":"");$(".ans2 em").textContent=em;
 $(".st3b").innerHTML=s3;var v=$(".vs");if(v){v.innerHTML=vs;v.hidden=!vs}
 var sm=document.querySelector(".top .sp small");if(sm)sm.textContent=x.n+(mode==="uru"?" · 2025年に売れた値段から":" · 売れた値段・空き家・次の順番");
 if(!$('.tc button[data-i="'+cur+'"]')){var b=document.createElement("button");b.type="button";b.dataset.i=cur;b.textContent=x.n;$(".tc").insertBefore(b,$(".tc button"))}
 W.querySelectorAll(".tc button").forEach(function(b){var o=b.dataset.i===cur;b.classList.toggle("on",o);b.setAttribute("aria-pressed",o)});
 W.querySelectorAll(".tyc button").forEach(function(b){var o=b.dataset.t===ty;b.classList.toggle("on",o);b.setAttribute("aria-pressed",o)});$("select").value=cur;
 var go=document.querySelector(".bar .go");if(go&&go.dataset.base)go.href=go.dataset.base+"&town="+encodeURIComponent(x.n)}
function pick(i){cur=i;try{localStorage.setItem("tn_town",cur)}catch(_){};draw()}
W.addEventListener("click",function(e){var b=e.target.closest(".tyc button");if(b){ty=b.dataset.t;draw()}var c=e.target.closest(".tc button");if(c)pick(c.dataset.i)});
$("select").addEventListener("change",function(e){pick(e.target.value)});
try{var s=localStorage.getItem("tn_town");if(s&&D.some(function(d){return d.i===s}))cur=s}catch(_){}draw()})()</script>"""

try:  # 街の写真（明るい昼・使ってよい物・12/17 photo-probe の205枚から月が目で選んだ34枚）：id → (写真の番号, 出どころの短い字)。区役所・駅のホーム・昔の写真・暗い物は外した
    TPH = {k: (v["im"], v["cr"]) for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "town_photos.json"), encoding="utf-8")).items()}
except Exception:
    TPH = {}


def answer(L, mode):
    """売る・実家の答え（透明感の形 uru4・jikka4）：街のチップ→（売る：種類）→街の写真か地図＋浮かせた白いカード＋数3つ＋近畿の平均とくらべる線＋ⓘ1行。
    HTML は最初の街で書いておき、JS が選んだ街（tn_town）に書き換える"""
    tw = _tw2(L); K = _kinki(L)
    if len(tw) < 50 or not K: return ""
    try:
        T = {t["id"]: t for t in json.load(open(os.path.join(L, "assets", "towns.json"), encoding="utf-8")) if t.get("la")}
    except Exception:
        T = {}
    for x in tw:
        t = T.get(x["i"])
        if t:
            x["x"], x["y"] = [round(v, 2) for v in xy(t)]; x["w"] = 26 if x["n"].endswith("区") else 60
        ph = TPH.get(x["i"])
        if ph: x["ph"], x["pc"] = ph
    tw = [x for x in tw if "x" in x]
    tw.sort(key=lambda x: (PREF.index(x["p"]) if x["p"] in PREF else 9, x["i"]))
    top = sorted(tw, key=lambda x: -(x.get("h") or [0])[0])[:8]
    wp = sorted([x for x in tw if x.get("ph") and (x.get("h") or [0])[0] >= 50], key=lambda x: -(x.get("h") or [0])[0])
    if wp and wp[0] not in top: top = [wp[0]] + top[:7]
    first = wp[0] if wp else top[0]  # はじめて来た人には写真のある街（覚えた街があればそちら）
    opts = "".join(f'<optgroup label="{p}">' + "".join(f'<option value="{x["i"]}"{" selected" if x is first else ""}>{E(x["n"])}</option>' for x in tw if x["p"] == p) + "</optgroup>" for p in PREF)
    tc = ('<div class="tc" role="toolbar" aria-label="街をえらぶ">' + "".join(f'<button type="button" data-i="{x["i"]}" aria-pressed="{"true" if x is first else "false"}"{" class=on" if x is first else ""}>{E(x["n"])}</button>' for x in top)
          + f'<label class="tsel"><span>ほかの街</span><select aria-label="ほかの街をえらぶ">{opts}</select></label></div>')
    tyc = ('<div class="tyc" role="group" aria-label="何を売りますか">' + "".join(f'<button type="button" data-t="{k}" aria-pressed="{"true" if k == "h" else "false"}"{" class=on" if k == "h" else ""}>{n}</button>' for k, n in (("h", "一戸建て"), ("m", "マンション"), ("t", "土地"))) + '</div>') if mode == "uru" else ""
    src = ("ⓘ 近畿レインズ 2025年度の成約・地価公示 2026年" if mode == "uru" else "ⓘ 近畿レインズ 2025年度・住宅土地統計・国勢調査")
    data = json.dumps(tw, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (f'<div id="ans" data-m="{mode}" data-i="{first["i"]}" data-k="{E(json.dumps(K))}">{tc}{tyc}'
            f'<div class="hx"></div><div class="ans2"><span>{E(first["n"])}</span><b>—</b><em></em></div><div class="st3b"></div>'
            + ('<div class="vs" hidden></div>' if mode == "uru" else "") + f'<p class="src">{src}</p></div>'
            f'<script id="tw2" type="application/json">{data}</script>' + ANS_JS)


_MUNI = None


def _muni(L):
    global _MUNI
    if _MUNI is None:
        try:
            _MUNI = json.load(open(os.path.join(L, "townnotes", "kansai.json"), encoding="utf-8"))["muni"]["features"]
        except Exception:
            _MUNI = []
    return _MUNI


def _polys(g):
    ps = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    return [[((c[0] - 134) * 82.2, (36 - c[1]) * 100) for c in poly[0]] for poly in ps]


def _chaikin(r, n=3):
    for _ in range(n):
        q = []
        for i in range(len(r)):
            (x1, y1), (x2, y2) = r[i], r[(i + 1) % len(r)]
            q += [(.75 * x1 + .25 * x2, .75 * y1 + .25 * y2), (.25 * x1 + .75 * x2, .25 * y1 + .75 * y2)]
        r = q
    return r


def _pd(pl, sm=False):
    if sm: pl = [_chaikin(r) for r in pl]
    return "".join("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in r) + "Z" for r in pl)


def sil(L, name, p=""):
    """12/17 第7版（gen7.py）：その市の形を緑で塗った絵（1枚ずつ形がちがう・角を丸める）。政令市は区を合わせた形。見つからなければ ""（地図の点に戻す）"""
    F_ = _muni(L)
    fs = [f for f in F_ if f["properties"]["n"] == name and (not p or f["properties"]["p"] == p)] or [f for f in F_ if f["properties"].get("c") == name]
    if not fs: return ""
    t = [r for f in fs for r in _polys(f["geometry"])]
    xs = [x for r in t for x, _ in r]; ys = [y for r in t for _, y in r]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; W = max(max(xs) - min(xs), max(ys) - min(ys)) * 1.7
    x0, y0 = cx - W / 2, cy - W / 2
    nb = []
    for f in F_:
        for r in _polys(f["geometry"]):
            if any(x0 - W < x < x0 + 2 * W and y0 - W < y < y0 + 2 * W for x, y in r[::max(1, len(r) // 20)]): nb.append(r); break
    sw = W / 160
    return (f'<svg class="mpv" viewBox="{x0:.2f} {y0:.2f} {W:.2f} {W:.2f}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
            f'<rect x="{x0 - W:.2f}" y="{y0 - W:.2f}" width="{3 * W:.2f}" height="{3 * W:.2f}" fill="#e8eef0"/>'
            f'<path d="{_pd(nb)}" fill="#f6f7f4" stroke="#e1e4dc" stroke-width="{sw:.3f}" stroke-linejoin="round"/>'
            f'<path d="{_pd(t, True)}" fill="#17703d" stroke="#fff" stroke-width="{sw * 2.2:.3f}" stroke-linejoin="round"/></svg>')


def bars2(a, b):
    """12/17 第7版（gen7b.py）：2025年と2026年の地価の棒2本"""
    mx = max(15.0, abs(a), abs(b)); H = 150
    def bar(x, v, c, lab, w):
        hh = max(H * abs(v) / mx, 2)
        return (f'<rect x="{x}" y="{190 - hh:.1f}" width="56" height="{hh:.1f}" rx="10" fill="{c}"/>'
                f'<text x="{x + 28}" y="{180 - hh:.1f}" text-anchor="middle" font-size="17" font-weight="{w}" fill="#111">{"+" if v > 0 else ("−" if v < 0 else "")}{abs(v):g}%</text>'
                f'<text x="{x + 28}" y="214" text-anchor="middle" font-size="14" fill="#7a7a7a">{lab}</text>')
    return ('<svg class="mpv" viewBox="0 0 240 240" aria-hidden="true"><rect width="240" height="240" fill="#f2f6f3"/>'
            + bar(52, a, "#bcd8c6", "2025年", 500) + bar(132, b, "#17703d", "2026年", 600) + "</svg>")


def nf_split(s):
    """12/18 17:00 手本 README-v7-zentai ①：写真の無いカード（地図の仮の絵・店アイコンの箱）を写真の並びに入れない。
    横並び（.row）の中の写真の無いカードは、その並びの下の「文字の行」（.tl7・題・日付・場所・細い線）へ移す。
    格子（.xg）の中は class nf を付け、CSS で写真の後ろ・1行に（絞り込みの JS はそのまま効く）"""
    out, pos = [], 0
    for m in re.finditer(r'<div class="(row|xg)(?: [^"]*)?"(?: id="[^"]*")?>', s):
        if m.start() < pos: continue
        j = m.end(); ph, nf = [], []
        while re.match(r'<a class="c[" ]', s[j:j + 14]):
            k = s.find("</a>", j) + 4
            c = s[j:k]
            if "<img" in c: ph.append(c)
            else: nf.append(re.sub(r'^<a class="c(?=[" ])', '<a class="c nf', c))
            j = k
        if not s.startswith("</div>", j) or not nf:
            continue
        out.append(s[pos:m.end()])
        if m.group(1) == "xg" or not ph:
            out.append("".join(ph + nf) + "</div>")
        else:
            if 'data-l="kaiten"' in s[:6000]:  # 12/19 手本 glass ④：開店の文字の行は日付の札＋開店/閉店の札・5行まで＋もっと見る
                nf = [_kt_row(c) for c in nf]
                more = (f'<button type="button" class="tl7m" onclick="this.previousElementSibling.classList.add(\'op\');this.remove()">もっと見る（あと{len(nf) - 5}件）</button>' if len(nf) > 5 else "")
                out.append("".join(ph) + f'</div><div class="tl7 kt{" lm" if more else ""}">' + "".join(nf) + "</div>" + more)
            else:
                out.append("".join(ph) + '</div><div class="tl7">' + "".join(nf) + "</div>")
        pos = j + 6
    out.append(s[pos:])
    return glass_wrap("".join(out))


_KTR = re.compile(r'<p class="m k">(\d+)/(\d+)（(.)）(開店|閉店|期間限定)</p>')
def _kt_row(c):
    """開店の文字の行：「12/18（金）開店」→ 左に日付の札（18／金）・題の前に種類の札"""
    m = _KTR.search(c)
    if not m: return c
    mo, d, w, k = m.groups()
    cls = {"開店": "op", "閉店": "cl", "期間限定": "pu"}[k]
    c = c.replace(m.group(0), "", 1)
    c = re.sub(r'<h3>', f'<span class="kd7" aria-label="{mo}月{d}日"><i>{mo}月</i><b>{d}</b>{w}</span><span class="kk7 {cls}">{k}</span><h3>', c, 1)
    return c


_GW = re.compile(r'(<a class="c(?: [^"]*)?"[^>]*>)(<div class="ph([^"]*)">)((?:(?!<div|</div>).)*)</div>((?:(?!<a[ >]|</a>).)*)</a>', re.S)
def glass_wrap(s):
    """12/19 5:15 手本 glass（開店・おかいもの・家と土地ほか一覧）：横並びのカードの字を写真の上のガラスの板（div.cpx）にまとめる。表紙（v2h）は触らない"""
    if 'class="v2l' not in s or re.search(r'<body[^>]*class="[^"]*v2h', s): return s
    def f(m):
        a, ph, pc, inner, rest = m.groups()
        if not rest.strip() or re.search(r'class="c[^"]*\b(nf|bars)\b', a): return m.group(0)
        if " pd" in f" {pc}": a = a.replace('class="c', 'class="c pd', 1) if ' pd' not in a else a
        return f'{a}{ph}{inner}<div class="cpx">{rest}</div></div></a>'
    s = _GW.sub(f, s)
    if re.search(r'<body[^>]*data-l="(kau|okaimono)"', s):
        s = _kau_glass(s)
    return s


_K1 = re.compile(r'(<a class="kf k1"[^>]*>(?:<p class="ey">[^<]*</p>)?<div class="ph[^"]*">)(<img [^>]*>)(<span class="bd">[^<]*</span>)?</div>(<div class="l">.*?</div>)<p class="m">[^<]*</p></a>', re.S)
def _kau_glass(s):
    """12/19 手本 glass ⑤：おかいもの。いちばん下がった1品は写真いっぱい・値段と −21% は写真の上のガラスの板（量と合計は行き先の店のページで見られるので外す）。
    段の中のカードの「楽天の値段」は、同じ店ばかりの時は段の見出しの横に1回だけ"""
    s = _K1.sub(lambda m: f'{m.group(1)}{m.group(2)}<div class="cpx k1p">{m.group(3) or ""}{m.group(4)}</div></div></a>', s, 1)
    def sec(m):
        b = m.group(0)
        ws = re.findall(r'<p class="m"( title="[^"]*")?>(楽天|Yahoo!)の値段</p>', b)
        if len(ws) < 2: return b
        cn = {}
        for _, x in ws: cn[x] = cn.get(x, 0) + 1
        w = max(cn, key=cn.get)  # いちばん多い店を見出しの横に1回・ほかの店のカードは札を残す
        b = re.sub(r'<p class="m"( title="[^"]*")?>' + re.escape(w) + r'の値段</p>', lambda x: f'<p class="m vh"{x.group(1) or ""}>{w}の値段</p>', b)
        return re.sub(r'(<span class="more">)', f'<span class="sw7">{w}の値段</span>\\1', b, 1)
    return re.sub(r'<section class="sec" data-g="[^"]*">.*?</section>', sec, s, flags=re.S)
