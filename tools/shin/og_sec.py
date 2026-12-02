"""12/2 owner「投稿のURLも画面かえなくていいの？」→「夜空で全部そろえる」「任せるよお洒落に」
SNS で URL を貼った時の絵（og:image）を、HP と同じ季節の夜空＋分野の色の絵に。ページの道（パス）で分野を決める。
絵は links/assets/og/<分野>.jpg（1200×630）。関東（akari scripts/og_sec.py）も同じ決まり。
使い方: python3 tools/shin/og_sec.py links  … 全ページの og:image と twitter:card をそろえる（何度回しても同じ）"""
import os, re, sys

SECS = ('top', 'odekake', 'ie', 'kaiten', 'okaimono')


def sec(path):
    """'/odekake-kyoto' や 'shin/kaiten.html' から分野を返す"""
    p = '/' + re.sub(r'\.html$', '', path.replace('\\', '/')).strip('/')
    p = re.sub(r'^/shin(?=/)', '', p)
    if p in ('/', '/index') or p.startswith('/cover'):
        return 'top'
    if re.match(r'^/kaiten', p):
        return 'kaiten'
    if re.match(r'^/(okaimono|nesage|furusato|hatsuuri|kaimawari|otoku|honto|room)', p):
        return 'okaimono'
    if re.match(r'^/(fudosan|machi|ie|chika|jikka|gyosha|kaitai|ikura|kau|uru|sagasu|akiya|ranking|moushikomi|nenmatsu|soudan|satei|eki|kyoyu)', p):
        return 'ie'
    if re.match(r'^/(odekake|o/|o$|illumination|koyo|hatsumode|christmas|ima|tomari|toshikoshi|kawaru|fuyu|event|matsuri|spot)', p):
        return 'odekake'
    return 'top'


def fix(h, url_base, path):
    """og:image が共通の絵（ogp.png / og-v10.png）か分野の絵なら、分野の絵に替える。催しごとの絵（/o/img/ など）はそのまま"""
    img = f'{url_base}/assets/og/{sec(path)}.jpg'
    h2 = re.sub(r'<meta property="og:image" content="[^"]*/(?:assets/ogp\.png|og-v10\.png|assets/og/[a-z]+\.jpg)">',
                f'<meta property="og:image" content="{img}">', h)
    h2 = re.sub(r'<meta name="twitter:image" content="[^"]*/(?:assets/ogp\.png|og-v10\.png|assets/og/[a-z]+\.jpg)">',
                f'<meta name="twitter:image" content="{img}">', h2)
    if f'content="{img}"' in h2:
        h2 = h2.replace('<meta property="og:image:width" content="600"><meta property="og:image:height" content="600">',
                        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">')
    h2 = h2.replace('<meta name="twitter:card" content="summary">', '<meta name="twitter:card" content="summary_large_image">')
    if 'property="og:image"' in h2 and 'name="twitter:card"' not in h2:
        h2 = h2.replace('<meta property="og:image"', '<meta name="twitter:card" content="summary_large_image"><meta property="og:image"', 1)
    return h2


def run(root, url_base):
    n = 0
    for d, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith('.html'):
                continue
            fp = os.path.join(d, f)
            rel = os.path.relpath(fp, root)
            h = open(fp, encoding='utf-8').read()
            h2 = fix(h, url_base, rel)
            if h2 != h:
                open(fp, 'w', encoding='utf-8').write(h2); n += 1
    print('og_sec:', n, 'ページ')


if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else 'links', sys.argv[2] if len(sys.argv) > 2 else 'https://kansai.townnote.app')
