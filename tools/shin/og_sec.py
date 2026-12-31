"""12/2 owner「投稿のURLも画面かえなくていいの？」→「夜空で全部そろえる」「任せるよお洒落に」
SNS で URL を貼った時の絵（og:image）を、HP と同じ季節の夜空＋分野の色の絵に。ページの道（パス）で分野を決める。
絵は links/assets/og/<分野>.jpg（1200×630）。関東（akari scripts/og_sec.py）も同じ決まり。
使い方: python3 tools/shin/og_sec.py links  … 全ページの og:image と twitter:card をそろえる（何度回しても同じ）"""
import os, re, sys

SECS = ('top', 'odekake', 'ie', 'kaiten', 'okaimono', 'ranking')


def sec(path):
    """'/odekake-kyoto' や 'shin/kaiten.html' から分野を返す"""
    p = '/' + re.sub(r'\.html$', '', path.replace('\\', '/')).strip('/')
    p = re.sub(r'^/shin(?=/)', '', p)
    if p in ('/', '/index') or p.startswith('/cover'):
        return 'top'
    if re.match(r'^/kaiten', p):
        return 'kaiten'
    if re.match(r'^/ranking', p):  # 12/13 owner が Threads で「家と土地」の絵がランキングに合っていないのを見つけた
        return 'ranking'
    if re.match(r'^/(okaimono|nesage|furusato|hatsuuri|kaimawari|otoku|honto|room)', p):
        return 'okaimono'
    if re.match(r'^/(fudosan|machi|ie|chika|jikka|gyosha|kaitai|ikura|kau|uru|sagasu|akiya|ranking|moushikomi|nenmatsu|soudan|satei|eki|kyoyu)', p):
        return 'ie'
    if re.match(r'^/(odekake|o/|o$|illumination|koyo|hatsumode|christmas|ima|tomari|toshikoshi|kawaru|setsubun|ebisu|ume|ichigo|hina|tondo|dezome|tenrankai|yuki|valentine|tokubetsu|cake|fuyu|event|matsuri|spot)', p):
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
    # 12/5 Googleニュース・Discover の準備：1件ページ（開店1店など）は、ページの中の店の写真を表紙の絵に。大きい写真を見せてよい印も全ページに
    h2 = big(h2, url_base, path)
    return h2


IMG1 = re.compile(r'<img[^>]+src="((?:https://prcdn\.freetls\.fastly\.net/release_image/|/assets/ph/)[^"]+)"')


def big(h, url_base, path):
    # name="robots" は使わない（検索から外す機械が「robots が有る＝済み」と見て noindex を入れなくなる）→ Google だけに効く googlebot で
    if 'name="googlebot"' not in h and '<head>' in h:
        h = h.replace('<head>', '<head><meta name="googlebot" content="max-image-preview:large">', 1)
    p = '/' + re.sub(r'\.html$', '', path.replace('\\', '/')).strip('/')
    if not re.match(r'^/(shin/)?(kaiten/\d{8}-|o/[0-9a-f]|hatsumode/|christmas/|hatsuuri/|toshikoshi/|kawaru/)', p):
        return h
    src = h
    if re.match(r'^/(shin/)?kaiten/', p):  # 12/9 1店ページは本文の主写真（sp-ph）だけ。下の「同じ時期のお店」の写真（別の駅）を拾っていた
        mm = re.search(r'<figure class="sp-ph">.*?</figure>', h, re.S)
        src = mm.group(0) if mm else ''
    m = IMG1.search(src)
    if not m:
        return h
    im = m.group(1).replace('/assets/ph/s/', '/assets/ph/').replace('/assets/ph/m/', '/assets/ph/')
    im = re.sub(r'width=\d+&height=\d+', 'width=1200&height=900', im)
    if im.startswith('/'):
        im = url_base + im
    im = im.replace('&', '&amp;') if '&amp;' not in im else im
    h = re.sub(r'<meta property="og:image" content="[^"]*/assets/og/[a-z]+\.jpg">', f'<meta property="og:image" content="{im}">', h)
    h = re.sub(r'<meta name="twitter:image" content="[^"]*/assets/og/[a-z]+\.jpg">', f'<meta name="twitter:image" content="{im}">', h)
    h = h.replace('<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">', '')
    if '"@type": "NewsArticle"' in h and '"image":' not in h.split('"@type": "NewsArticle"', 1)[1][:3000]:
        h = h.replace('"@type": "NewsArticle", ', '"@type": "NewsArticle", "image": ["' + im.replace('&amp;', '&') + '"], ', 1)
    return h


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
