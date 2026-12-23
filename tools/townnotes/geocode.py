"""TOWN NOTE（仮）の地図用に、おでかけリストのカードの場所を緯度・経度にする。
GitHub Actions で動かす（作業環境からは地図の検索サービスにつなげないため）。
結果: links/townnotes/geo.json {カード名: [lat, lon, "どの検索で取れたか"]}
"""
import json, re, time, urllib.parse, urllib.request, html, os
SRC = ['links/index.html', 'links/illumination.html', 'links/koyo.html']; OUT = 'links/townnotes/geo.json'
BOX = {'大阪': (34.2, 35.1, 135.0, 135.8), '京都': (34.7, 35.8, 134.8, 136.1), '兵庫': (34.1, 35.7, 134.2, 135.5),
       '奈良': (33.8, 34.8, 135.5, 136.3), '滋賀': (34.7, 35.7, 135.7, 136.5), '和歌山': (33.4, 34.4, 135.0, 136.1)}
UA = {'User-Agent': 'usagi-town-notes-proto/0.1 (github.com/oreusa)'}
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r: return json.load(r)
def ok(p, lat, lon):
    b = BOX.get(p, (33.4, 35.8, 134.2, 136.5)); return b[0] <= lat <= b[1] and b[2] <= lon <= b[3]
def nomi(q):
    time.sleep(1.1)
    try: r = get('https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=jp&q=' + urllib.parse.quote(q))
    except Exception as e: print('nomi err', q, e); return None
    return (float(r[0]['lat']), float(r[0]['lon'])) if r else None
def gsi(q):
    try: r = get('https://msearch.gsi.go.jp/address-search/AddressSearch?q=' + urllib.parse.quote(q))
    except Exception as e: print('gsi err', q, e); return None
    return (r[0]['geometry']['coordinates'][1], r[0]['geometry']['coordinates'][0]) if r else None
src = ''.join(open(f, encoding='utf-8').read() for f in SRC)
# 11/25 紅葉・イルミのページは新しい土台（links/shin/*.html の JSON）になり、前の形のカードが1枚しか無かった
# → 紅葉38か所などに場所が無く、近くの宿も「泊まり」のページも付かなかった。新しい土台の JSON からも同じ形のカードにして読む
for _f in ('links/shin/koyo.html', 'links/shin/illumination.html', 'links/shin/odekake.html'):
    try:
        _m = re.search(r'<script id="d" type="application/json">(.*?)</script>', open(_f, encoding='utf-8').read(), re.S)
        for _x in json.loads(_m.group(1)).get('items', []) if _m else []:
            src += ('<a class="card" data-pref="' + html.escape(_x.get('p', '')) + '" data-map="' + html.escape((_x.get('v') or '') + ' ' + (_x.get('a') or '')).strip() + '">'
                    '<div class="t">' + html.escape(_x.get('t', '')) + '</div><div class="m">' + html.escape(_x.get('a', '')) + '｜' + html.escape(_x.get('v', '')) + '</div></a>')
    except Exception as e:
        print('新しい土台のカードは読めず', _f, e)
CHOU = [(34.6863, 135.52), (35.0212, 135.7556), (34.69126, 135.18308), (34.6851, 135.8329), (35.0045, 135.8686), (34.226, 135.1675)]  # 大阪府庁・京都府庁・兵庫県庁・奈良県庁・滋賀県庁・和歌山県庁
# 12/22 月：国土地理院は知らない施設名を引くと市役所の点を返す（箱根園の「近くの宿 0.4km」が9km先の宿だった）→ 市区町村だけで引いた点と同じ答えは、役所の催しでなければ使わない。会場の名前だけ・「A・B」の最初の1つでも引く
MUNI = json.load(open('tools/townnotes/muni_center.json', encoding='utf-8'))
CENTER = list(MUNI.values())
def yakusho(r, q): return not re.search('役所|役場|庁舎', q) and any(abs(r[0] - a) < 0.0003 and abs(r[1] - b) < 0.0003 for a, b in CENTER)
def kaijo(spot, city):
    """会場の名前の言い方を、くわしい順に返す（市区町村・階・「ほか」などを外した物）"""
    c = re.sub(r'\s*(?:地下|B)?\d+(?:階|F).*$', '', spot); c = ' '.join(w for w in c.split() if w != city).strip()
    c1 = re.split(r'[・、,（(]|(?<=.)(?:敷地内|周辺|ほか|前広場|のまわり|集合)', c)[0].strip()
    c2 = re.sub(r'(?<=駅)(?:前|東口|西口|南口|北口).*$', '', c1)
    return [x for x in dict.fromkeys((c, c1, c2, c.split(' ')[0])) if len(x) >= 3]
old = json.load(open(OUT)) if os.path.exists(OUT) else {}
res = {}
for m in re.finditer(r'<a class="card[^"]*"([^>]*)>(.*?)</a>', src, re.S):
    attrs, body = m.group(1), m.group(2)
    a = dict(re.findall(r'data-(\w+)="([^"]*)"', attrs))
    t = re.search(r'class="t">(.*?)</div>', body); mm = re.search(r'class="m">(.*?)</div>', body)
    if not t: continue
    title = html.unescape(re.sub('<[^>]+>', '', t.group(1))).strip()
    if title in res: continue
    if title in old and old[title][2] not in ('pref', 'city', 'none', 'recheck') and (old[title][2] in ('manual', 'fix') or not yakusho(old[title], html.unescape(a.get('map', '')) + ' ' + title)): res[title] = old[title]; continue
    pref = a.get('pref', ''); place = html.unescape(a.get('map', ''))
    city, spot = '', ''
    if mm:
        parts = html.unescape(mm.group(1)).split('｜'); city = parts[0].strip(); spot = parts[1].strip() if len(parts) > 1 else ''
    pf = {'大阪': '大阪府', '京都': '京都府', '兵庫': '兵庫県', '奈良': '奈良県', '滋賀': '滋賀県', '和歌山': '和歌山県'}.get(pref, '')
    tries = [('place', nomi, place), ('spot', nomi, (spot + ' ' + city).strip()), ('title', nomi, title + ' ' + city),
             ('spot', nomi, (spot + ' ' + pf).strip() if spot else ''), ('spot', nomi, spot)] + [('spot', nomi, x) for x in kaijo(spot, city) + kaijo(place, city) if x != spot] + [('place', nomi, place.split(' ')[0] + ' ' + pf if place else ''),
             ('spot', gsi, spot), ('city', gsi, pf + city if city else ''), ('city', nomi, pf + city if city else '')]
    got = None
    # 11/6 夜「淡路島のおでかけが三宮から0.9km」→ 府県の中なら何でも受けていたので、神戸の事務所などが取れていた。
    # 市町村の場所を先に取り、そこから25km以上はなれた答えは別の場所とみなして次を試す
    # 12/22 「明石市」とだけ引くと淡路市の明石、「河内長野市」が堺の点を返し、よその町の会場を正しいと決めていた → 市区町村の表を先に、無ければ府県の名前を付けて引く
    cen = (MUNI.get(pf + city) or MUNI.get(city) or gsi(pf + city)) if city else None
    def near(r):
        if not cen: return True
        import math
        dy = (r[0] - cen[0]) * 111; dx = (r[1] - cen[1]) * 111 * math.cos(math.radians(r[0]))
        return (dx * dx + dy * dy) ** .5 <= 25
    done = set()
    for kind, fn, q in tries:
        if not q or (fn, q) in done: continue
        done.add((fn, q))
        r = fn(q)
        # 12/17 夜 C-3：市町村が分からない時「兵庫」で引くと兵庫県庁（神戸）が返り、丹波の催しが神戸の場所になっていた → 府県庁に落ちた答えは使わない（言葉に「庁」が無ければ）
        if r and '庁' not in q and any(abs(r[0] - a) < (0.0015 if kind == 'city' else 0.0004) and abs(r[1] - b) < (0.0015 if kind == 'city' else 0.0004) for a, b in CHOU): print('府県庁の場所なので外した', title, q, r); continue
        if r and kind != 'city' and yakusho(r, q + ' ' + place): continue
        if r and ok(pref, *r) and (kind == 'city' or near(r)): got = [round(r[0], 5), round(r[1], 5), kind]; break
        if r and ok(pref, *r): print('遠すぎて外した', title, q, r)
    res[title] = got or [None, None, 'none']
    print(title, res[title])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('done', len(res), sum(1 for v in res.values() if v[2] in ('place', 'spot', 'title')), 'exact')
# 12/23 高取町の催しが奈良市、河内長野市の出初式が堺の点になり、公開前の点検（geocheck）が次の直しごと止めた
# → 市区町村・府県の形から外れた点は、ここで捨てる（手で決めた manual・fix は残す）。場所なし＝「近くの宿」は出さない
import sys
sys.path.insert(0, 'tools/allcheck')
import geocheck
for line in geocheck.check('links'):
    m = re.search(r'の外：(.+)（[\d.]+,[\d.]+(?: は [^）]*)?', line)
    if m and res.get(m[1], [0, 0, 'manual'])[2] not in ('manual', 'fix'):
        print('形の外なので外した', line); res[m[1]] = [None, None, 'none']
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
