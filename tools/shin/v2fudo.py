"""12/17 不動産・おかいもの v2（手本スレッドの見本 kanri/kaizou/mihon-1217/shinsekkei/fudosan-v2.md）。
v2.py の最後から呼ぶ。前の形は /shin/_old/<name>.html（noindex）・?ab=old で戻る。止める＝TN_V2=0。
カードは1種類（164px・1:1・角16）。写真の無い街・市は小さい地図（map.json の陸と境＋緑の点）。数だけの灰色の箱は使わない。"""
import datetime, html, json, os, re

E = html.escape
PREF = ["大阪", "京都", "兵庫", "奈良", "滋賀", "和歌山"]
PH = {"大阪": "e41c4c1b", "京都": "9873561d", "兵庫": "d2913a56", "滋賀": "bb99bc31", "奈良": "b48bdd2e", "和歌山": "3db431ab"}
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


def render(path, L, ver, name, page, h1, sub, chips, body, bar="", extra_head="", ph=""):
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
    ix = "".join(re.findall(r'<section class="ix[^"]*".*?</section>', page, re.S))
    scripts = "".join(re.findall(r'<script id="cfg" type="application/json">.*?</script>', page, re.S))
    import v2list
    body = (f'<body class="v2l v2f" data-l="{E(name)}"><h1 class="vh">{E(h1)}</h1>{top}<main id="main">{body}'
            '<p class="none" hidden>当てはまる物がありません。言葉を短くするか、チップを「すべて」にしてください。</p></main>'
            f'{ix}{bar}{v2list.nav("find") if not bar else ""}<div class="sheetx" id="hozon" hidden></div>')
    out = ('<!doctype html>\n<html lang="ja" data-v2="1"><head>'
           + '<script>try{var q=location.search.match(/[?&]ab=(old|new)/);if(q)localStorage.setItem("tn_ab",q[1]);if(localStorage.getItem("tn_ab")==="old")location.replace("/shin/_old/' + name + '"+location.search)}catch(e){}</script>'
           + head + f'<link rel="stylesheet" href="/shin/v2l.css?v={ver("v2l.css")}">' + extra_head
           + '<script type="speculationrules">{"prerender":[{"where":{"href_matches":["/machi/*","/jikka/*","/kaitai-*","/uru*","/ikura"]},"eagerness":"moderate"}]}</script>'
           + "</head>" + body + scripts + f'<script src="/shin/v2list.js?v={ver("v2list.js")}" defer></script><script src="/shin/ip.js" type="module" defer></script></body></html>\n')
    open(path, "w", encoding="utf-8").write(out)
    return True


def ie(path, L, ver, region="関西"):
    """家と土地（/fudosan-list ← shin/ie.html）"""
    if not os.path.exists(path): return False
    page = open(path, encoding="utf-8").read()
    if 'data-v2="1"' in page: return False
    d = _data(page); T = d.get("towns") or []
    try: MAP = json.load(open(os.path.join(L, "shin", "map.json"), encoding="utf-8"))
    except Exception: MAP = {}
    if len(T) < 50 or not MAP.get("land"): return False
    T = [t for t in T if t.get("xy") or True]
    tw = json.load(open(os.path.join(L, "assets", "towns.json"), encoding="utf-8"))
    LL = {t["id"]: t for t in tw if t.get("la")}
    def href(t): return f"/machi/{t['id']}"
    def mp(t):
        g = LL.get(t["id"]); W = 26 if t["n"].endswith("区") else 60  # 見本の決まり：区は幅26・市町は60
        return (*xy(g), W) if g else (125.6, 128.9, 60)
    def q(t): return " ".join([t["n"], t.get("s", ""), t.get("k", ""), t["p"]])
    def l2(t):
        if t.get("m"): return "マンション " + man(t["m"][1])
        if t.get("h"): return "一戸建て " + man(t["h"][1])
        return f"{t['p']}で{t.get('rk')}位" if t.get("rk") else ""
    secs = ""
    # 1 府県ごと（写真）
    pc = []
    for p in PREF:
        v = [t["r8"] for t in T if t["p"] == p and t.get("r8") is not None]
        if not v: continue
        av = sum(v) / len(v)
        pc.append(card(f"?p={p}", p, "住宅地の地価・街の平均", f"{len(v)}の街・上がった{sum(a > 0 for a in v)}", pct(av), img=f"/assets/ph/m/{PH[p]}.webp", p=p, q=p))
    secs += sec("府県ごとの地価", pc, f"{len(pc)}府県")
    # 2 上がった街
    up = sorted([t for t in T if t.get("r8") is not None], key=lambda t: -t["r8"])[:12]
    secs += sec("地価が上がった街", [card(href(t), t["n"], "住宅地の地価・1年", l2(t), pct(t["r8"]), mp=mp(t), rk=i + 1, p=t["p"], q=q(t)) for i, t in enumerate(up)], f"{len(T)}の街", "#all")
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
    for p in PREF:
        tp = sorted([t for t in T if t["p"] == p], key=lambda t: -(t.get("r8") if t.get("r8") is not None else -99))
        secs += sec(f"{p}の街", [card(href(t), t["n"], "住宅地の地価・1年" if t.get("r8") is not None else "", l2(t), pct(t["r8"]) if t.get("r8") is not None else "", mp=mp(t), p=p, q=q(t)) for t in tp], f"{len(tp)}の街", key=p)
    foot = re.search(r'"foot":\s*"((?:[^"\\]|\\.)*)"', page)
    note = json.loads('"' + foot.group(1) + '"') if foot else ""
    secs += f'<p class="src">{note}</p>' if note else ""
    chips = [("all", region, len(T))] + [("p:" + p, p, sum(t["p"] == p for t in T)) for p in PREF if any(t["p"] == p for t in T)]
    return render(path, L, ver, "ie", page, f"{region}の家と土地", f"{len(T)}の街 · 2026年の地価と売れた値段", chips, defs(MAP) + secs)


def run(L, ver):
    out = {}
    for nm, fn in (("ie", ie),):
        try:
            out[nm] = fn(os.path.join(L, "shin", nm + ".html"), L, ver)
        except Exception as e:
            out[nm] = "×" + repr(e)[:120]
    return out
