"""12/5 owner「対策できることは全てやれ」。sm-status（Googlebot の目）で、季節の1件ページ（初詣・初売り・変わる・クリスマス・年末年始・年越し）の
多くが本文600字未満＝薄い と出た（関西144・関東121）。Google 11月コアアップデートで落ちた型。
本文が600字未満のページは noindex,follow・サイトマップから外す。ページは残す（人は開ける）。中身が増えれば次に回した時に自動で戻る。
使い方: python3 usuku_kisetsu.py <links か site> <ホスト>   例: links kansai.townnote.app
関西 usagi tools/seo/usuku_kisetsu.py ＝ 関東 akari scripts/usuku_kisetsu.py（写し。片方を直したら cp）"""
import os, re, sys
R, HOST = sys.argv[1], sys.argv[2]
SEGS = ("hatsumode", "hatsuuri", "kawaru", "christmas", "nenmatsu", "toshikoshi")
META = '<meta name="robots" content="noindex,follow" data-usuku="k">'
MIN = 600
def text_len(s):
    b = re.sub(r"<script.*?</script>|<style.*?</style>|<nav.*?</nav>|<footer.*?</footer>", "", s, flags=re.S | re.I)
    return len(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b)).strip())
thin, keep = set(), set()
for seg in SEGS:
    for base in (os.path.join(R, seg), os.path.join(R, "shin", seg)):
        if not os.path.isdir(base): continue
        for f in os.listdir(base):
            if not f.endswith(".html") or f == "index.html": continue
            p = os.path.join(base, f); s = open(p, encoding="utf-8").read()
            u = f"{seg}/{f[:-5]}"
            if text_len(s.replace(META, "")) < MIN:
                thin.add(u)
                if 'name="robots"' not in s: open(p, "w", encoding="utf-8").write(s.replace("</head>", META + "</head>", 1))
            else:
                keep.add(u)
                if META in s: open(p, "w", encoding="utf-8").write(s.replace(META, ""))
# 12/5 府県ごとの紅葉・イルミの一覧（/koyo-nara 等）も、載る物が1〜2件だと本文が175〜560字で薄い → 同じ扱い（親の /koyo・/illumination は外さない）
for sd, f in [(d, f) for d in (R, os.path.join(R, "shin")) if os.path.isdir(d) for f in sorted(os.listdir(d))]:  # 関西は links/shin/・関東は site/ の直下
    if not re.fullmatch(r"(koyo|illumination)-[a-z]+\.html", f) or f == "illumination-muryo.html": continue
    p = os.path.join(sd, f); s = open(p, encoding="utf-8").read(); u = f[:-5]
    if text_len(s.replace(META, "")) < MIN:
        thin.add(u)
        if 'name="robots"' not in s: open(p, "w", encoding="utf-8").write(s.replace("</head>", META + "</head>", 1))
    else:
        keep.add(u)
        if META in s: open(p, "w", encoding="utf-8").write(s.replace(META, ""))
rm = 0
for sm in ("sitemap.xml", "sitemap-all.xml", "sitemap-main.xml"):
    p = os.path.join(R, sm)
    if not os.path.exists(p): continue
    x = open(p, encoding="utf-8").read(); y = x
    for u in thin:
        y = re.sub(r"<url>\s*<loc>https://" + re.escape(HOST) + "/" + re.escape(u) + r"/?</loc>.*?</url>\s*", "", y, flags=re.S)
    if y != x: rm += x.count("<url>") - y.count("<url>"); open(p, "w", encoding="utf-8").write(y)
print(f"季節の1件ページ：薄い {len(thin)}枚 noindex・サイトマップから {rm}行外した／中身あり {len(keep)}枚")
