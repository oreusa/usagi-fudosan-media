"""12/5 owner「対策できることは全てやれ」→ サイトマップの全URLを Googlebot の名乗りで開き、200 以外・noindex・canonical 違い・中身が薄いページを数える。
使い方: python3 tools/seo/sm_status.py https://kansai.townnote.app https://kanto.townnote.app
結果は標準出力（Actions のログ）と sm_status.tsv。"""
import sys, re, urllib.request, concurrent.futures as cf, collections
UA = "Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
def get(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=30)
        return r.status, r.geturl(), r.read().decode("utf-8", "ignore"), r.headers.get("x-robots-tag", "")
    except urllib.error.HTTPError as e:
        return e.code, u, "", ""
    except Exception as e:
        return 0, u, str(e), ""
out = open("sm_status.tsv", "w")
for host in sys.argv[1:]:
    urls = set()
    for sm in ("/sitemap.xml", "/sitemap-all.xml", "/sitemap-main.xml"):
        st, _, body, _ = get(host + sm)
        urls |= set(re.findall(r"<loc>([^<]+)</loc>", body))
    urls = sorted(urls)
    cnt = collections.Counter(); bad = []
    def chk(u):
        st, fin, body, xr = get(u)
        why = []
        if st != 200: why.append(f"status {st}")
        if fin.rstrip("/") != u.rstrip("/"): why.append(f"redirect→{fin}")
        if re.search(r'<meta[^>]+name="robots"[^>]+noindex', body) or "noindex" in xr.lower(): why.append("noindex")
        m = re.search(r'<link rel="canonical" href="([^"]+)"', body)
        if st == 200 and (not m or m.group(1).rstrip("/") != u.rstrip("/")): why.append(f"canonical {m.group(1) if m else 'なし'}")
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", "", body, flags=re.S)))
        if st == 200 and len(t) < 600: why.append(f"薄い {len(t)}字")
        return u, st, why, len(t)
    with cf.ThreadPoolExecutor(12) as ex:
        for u, st, why, n in ex.map(chk, urls):
            seg = u.split("/", 3)[3].split("/")[0] if u.count("/") > 2 else ""
            cnt[(seg, "ok" if not why else "x")] += 1
            out.write(f"{host}\t{u}\t{st}\t{n}\t{'／'.join(why)}\n")
            if why: bad.append((u, why))
    print(f"=== {host} 全{len(urls)}本・問題あり {len(bad)}本")
    segs = sorted({s for s, _ in cnt})
    for s in segs: print(f"  /{s}: ok {cnt[(s,'ok')]}・× {cnt[(s,'x')]}")
    k = collections.Counter(w.split(" ")[0] for _, ws in bad for w in ws)
    print("  理由:", dict(k))
    for u, ws in bad[:60]: print("  ×", u, "／".join(ws))
