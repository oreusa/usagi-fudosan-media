"""12/5 owner「もっと原因めちゃくちゃあるんじゃないの」→ 検索が 11/22 から落ちた原因を、種類ごとに全部の目で洗い出す点検（Actions で本番を開く）。
A 同じページが別の住所（pages.dev・workers.dev・github.io・townnote.app・関西⇄関東・/shin/・.html・末尾/・?付き）でも読めて、検索から外す印が無いか
B robots.txt  C Googlebot と人の名乗りで中身が違わないか・速さ・X-Robots-Tag・題の重なり・HTMLの字・h1・内部リンク・構造化データ
D サイトマップの数と lastmod
使い方: python3 tools/seo/genin.py （出力はログ）"""
import re, sys, time, json, random, collections, urllib.request, urllib.error
GB = "Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
HU = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
class NoRed(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
op = urllib.request.build_opener(NoRed)
def get(u, ua=GB, follow=True):
    t = time.time()
    try:
        r = (urllib.request.urlopen if follow else op.open)(urllib.request.Request(u, headers={"User-Agent": ua}), timeout=30)
        return dict(st=r.status, url=r.geturl(), body=r.read().decode("utf-8", "ignore"), xr=r.headers.get("x-robots-tag", ""), loc="", ms=int((time.time() - t) * 1000))
    except urllib.error.HTTPError as e:
        return dict(st=e.code, url=u, body="", xr=e.headers.get("x-robots-tag", "") if e.headers else "", loc=e.headers.get("location", "") if e.headers else "", ms=int((time.time() - t) * 1000))
    except Exception as e:
        return dict(st=0, url=u, body=str(e)[:80], xr="", loc="", ms=int((time.time() - t) * 1000))
def canon(b):
    m = re.search(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"', b) or re.search(r'<link[^>]+href="([^"]+)"[^>]+rel="canonical"', b)
    return m.group(1) if m else ""
def noidx(r): return bool(re.search(r'<meta[^>]+name="robots"[^>]+noindex', r["body"])) or "noindex" in r["xr"].lower()
def txt(b): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", "", b, flags=re.S))).strip()
KS, KT = "https://kansai.townnote.app", "https://kanto.townnote.app"
def sm(host):
    urls, lm = [], []
    for s in ("/sitemap.xml", "/sitemap-all.xml", "/sitemap-main.xml"):
        b = get(host + s)["body"]
        urls += re.findall(r"<loc>([^<]+)</loc>", b); lm += re.findall(r"<lastmod>([^<]+)</lastmod>", b)
    return sorted(set(urls)), lm
P = print
P("■B robots.txt")
for h in (KS, KT, "https://townnote.app"):
    r = get(h + "/robots.txt"); P(f"  {h} {r['st']}：", " / ".join(l for l in r["body"].splitlines() if l.strip())[:300])
P("\n■D サイトマップ")
SM = {}
for h in (KS, KT):
    u, lm = sm(h); SM[h] = u
    c = collections.Counter(re.sub(r"https://[^/]+/([^/]*).*", r"\1", x) for x in u)
    P(f"  {h} {len(u)}本・lastmod {len(lm)}本（最新 {max(lm) if lm else 'なし'}・最古 {min(lm) if lm else 'なし'}）・種類 {dict(c.most_common(12))}")
def pick(h, pre, n):
    xs = [x for x in SM[h] if x.startswith(h + pre)]; random.seed(5); return random.sample(xs, min(n, len(xs)))
P("\n■A 別の住所で同じページが読めるか（○＝問題なし：飛ぶ・404・noindex・canonical が本物へ）")
ALT = ["https://townnote.pages.dev", "https://usagi-odekake.usagi-fudosan.workers.dev", "https://lifenote-kanto.pages.dev", "https://usagi-life-notes.pages.dev",
       "https://lifenote.pages.dev", "https://oreusa.github.io/usagi-fudosan-media/links", "https://townnote.app", "http://kansai.townnote.app", "http://kanto.townnote.app", "https://www.townnote.app"]
samples = {KS: ["/", "/kaiten", "/okaimono"] + [x[len(KS):] for x in pick(KS, "/kaiten/", 2) + pick(KS, "/o/", 2) + pick(KS, "/machi/", 1)],
           KT: ["/", "/kaiten", "/okaimono"] + [x[len(KT):] for x in pick(KT, "/kaiten/", 2) + pick(KT, "/o/", 2)]}
dup = collections.Counter()
for real, paths in samples.items():
    other = KT if real == KS else KS
    for p in paths:
        cands = [a + p for a in ALT] + [other + p, real + "/shin" + p.rstrip("/"), real + p.rstrip("/") + ".html", real + (p.rstrip("/") + "/" if not p.endswith("/") else p.rstrip("/") or "/"), real + p + ("&" if "?" in p else "?") + "utm_source=x", real + p.upper() if p != "/" else real + "/index.html"]
        for c in cands:
            r = get(c, follow=False)
            if r["st"] in (301, 302, 307, 308) or r["st"] >= 400 or r["st"] == 0: continue
            cn = canon(r["body"])
            ok = noidx(r) or (cn and cn.rstrip("/") == (real + p).rstrip("/"))
            if c.rstrip("/") == (real + p).rstrip("/"): continue
            if not ok:
                k = re.sub(r"(https?://[^/]+(/usagi-fudosan-media/links)?).*", r"\1", c); dup[k] += 1
                P(f"  × {c} → {r['st']} canonical={cn or 'なし'} 字{len(txt(r['body']))}")
P("  別の住所の重なり（× の数）:", dict(dup) or "なし")
P("\n■C ページの中身（Googlebot と人で違わないか・速さ・印）")
for h in (KS, KT):
    us = pick(h, "/kaiten/", 15) + pick(h, "/o/", 15) + pick(h, "/machi/", 5) + pick(h, "/jikka/", 5) + [h + "/", h + "/kaiten", h + "/odekake"]
    tit = collections.Counter(); diff = []; slow = []; xr = []; noh1 = 0; nold = 0; lk = []; tl = []
    for u in us:
        g = get(u); m = get(u, HU)
        if g["st"] != m["st"] or abs(len(g["body"]) - len(m["body"])) > max(2000, len(m["body"]) * 0.2): diff.append(f"{u} GB {g['st']}/{len(g['body'])} 人 {m['st']}/{len(m['body'])}")
        if g["ms"] > 2500: slow.append(f"{u} {g['ms']}ms")
        if g["xr"]: xr.append(f"{u} {g['xr']}")
        t = re.search(r"<title>([^<]*)</title>", g["body"]); tit[t.group(1) if t else "（題なし）"] += 1
        if not re.search(r"<h1[\s>]", re.sub(r"<script.*?</script>", "", g["body"], flags=re.S)): noh1 += 1
        if "application/ld+json" not in g["body"]: nold += 1
        lk.append(len(set(re.findall(r'href="(/[^"#?]*)"', re.sub(r"<script.*?</script>", "", g["body"], flags=re.S)))))
        tl.append(len(txt(g["body"])))
    P(f"  {h}：{len(us)}本見た・HTMLの字 中央{sorted(tl)[len(tl)//2]}・h1 なし {noh1}本・構造化データなし {nold}本・内部リンク 中央{sorted(lk)[len(lk)//2]}")
    for x in diff: P("   × 名乗りで違う", x)
    for x in slow: P("   × 遅い", x)
    for x in xr: P("   × X-Robots-Tag", x)
    for t, n in tit.items():
        if n > 1: P(f"   × 同じ題が{n}本：{t[:60]}")
P("\n■E 同じ題・同じ説明のページ（サイトマップ全部の題）")
for h in (KS, KT):
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(12) as ex:
        rs = list(ex.map(lambda u: (u, get(u)["body"][:6000]), SM[h]))
    tt = collections.Counter(); dd = collections.Counter()
    for u, b in rs:
        t = re.search(r"<title>([^<]*)</title>", b); tt[(t.group(1) if t else "").strip()] += 1
        d = re.search(r'<meta name="description" content="([^"]*)"', b); dd[(d.group(1) if d else "（説明なし）")[:60]] += 1
    P(f"  {h}：題の重なり {sum(n for n in tt.values() if n > 1)}本／{len(rs)}・説明の重なり {sum(n for n in dd.values() if n > 1)}本・説明なし {dd.get('（説明なし）', 0)}本")
    for t, n in tt.most_common(5):
        if n > 1: P(f"   題×{n}：{t[:70]}")
    for t, n in dd.most_common(5):
        if n > 1: P(f"   説明×{n}：{t[:70]}")
