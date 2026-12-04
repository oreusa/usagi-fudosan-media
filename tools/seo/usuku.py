"""12/4 検索の表示が 11/22 から ほぼ0（Google 11月のコアアップデート：同じ型を何百枚も繰り返すページが落ちた）。
その街だけの中身が無い型ページは検索に出さない（noindex,follow）・サイトマップから外す。ページは残す（人は今まで通り開ける・リンクも辿れる）。
  実家ノート /jikka/<街>：市の補助・空き家バンクの欄（CITY）も、この街の数字の欄（NUMS：地価公示・人口）も無い＝どの街も同じ文 → 外す
  街の値段 /machi/<街>：売れた平均（レインズ）が無い＝地価の1行だけ → 外す
中身が足りて CITY や売れた平均が入れば、次に回した時に自動で戻る（毎朝 link-stats の最後）。"""
import os, re, sys
L = sys.argv[1] if len(sys.argv) > 1 else 'links'
META = '<meta name="robots" content="noindex,follow">'
def thin():
    out = []
    for f in sorted(os.listdir(os.path.join(L, 'jikka'))):
        if re.match(r'^[a-z]+-\d+\.html$', f) and not any(x in open(os.path.join(L, 'jikka', f), encoding='utf-8').read() for x in ('class="mk3">CITY', 'class="mk3">NUMS')):
            out.append('jikka/' + f[:-5])
    for f in sorted(os.listdir(os.path.join(L, 'machi'))):
        if re.match(r'^[a-z]+-\d+\.html$', f) and '売れた平均' not in open(os.path.join(L, 'machi', f), encoding='utf-8').read():
            out.append('machi/' + f[:-5])
    return out
T = thin(); ts = set(T); n = 0
for u in T:
    for p in (os.path.join(L, u + '.html'), os.path.join(L, 'shin', u + '.html')):
        if not os.path.exists(p): continue
        s = open(p, encoding='utf-8').read()
        if 'name="robots"' in s: continue
        open(p, 'w', encoding='utf-8').write(s.replace('</head>', META + '</head>', 1)); n += 1
# 中身が入った街は印を外す（この機械が付けた物だけ）
for d in ('jikka', 'machi'):
    for base in (os.path.join(L, d), os.path.join(L, 'shin', d)):
        if not os.path.isdir(base): continue
        for f in os.listdir(base):
            if f.endswith('.html') and d + '/' + f[:-5] not in ts:
                p = os.path.join(base, f); s = open(p, encoding='utf-8').read()
                if META in s: open(p, 'w', encoding='utf-8').write(s.replace(META, ''))
rm = 0
for sm in ('sitemap.xml', 'sitemap-all.xml', 'sitemap-main.xml'):
    p = os.path.join(L, sm)
    if not os.path.exists(p): continue
    x = open(p, encoding='utf-8').read(); y = x
    for u in T:
        y = re.sub(r'<url>\s*<loc>https://kansai\.townnote\.app/' + re.escape(u) + r'</loc>.*?</url>\s*', '', y, flags=re.S)
    if y != x: rm += x.count('<url>') - y.count('<url>'); open(p, 'w', encoding='utf-8').write(y)
print(f'薄い型ページ {len(T)}枚（実家 {sum(u.startswith("jikka") for u in T)}・街 {sum(u.startswith("machi") for u in T)}）に noindex {n}か所・サイトマップから {rm}行外した')
