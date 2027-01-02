"""新しいHP（11/19 owner「良かった所は持って行って、それ以外は月の頭脳で新しくHP・UI/UXを作り上げて」）。
今の作り（links/index.html に何枚も上から貼る形）とは別に、1から作る新しい土台。URL は /shin/〜。
共通の土台＝links/shin/shin.css・shin.js（空・頭・下のバー・MENU・板）。ページの中身＝links/shin/<page>.js。
python3 tools/shin/build.py"""
# 12/28 作る機械（GitHub）の時計は世界時。日本の0〜9時に作ると「きょう」が前の日になり、朝8:30のホームが前の日・前の週末のままだった → 日本の時計にそろえる
import os as _tzo, time as _tzt
_tzo.environ["TZ"] = "Asia/Tokyo"; _tzt.tzset()
# 12/11 月：ページの分野の表（kbn.json）を sora.js・shin.js・skin.js の頭の1行へ（5か所の写しをやめた）
import subprocess as _kbn_sp, sys as _kbn_sys, os as _kbn_os
_kbn_sp.run([_kbn_sys.executable, _kbn_os.path.join(_kbn_os.path.dirname(_kbn_os.path.abspath(__file__)), "kbn.py")], check=False)
import importlib.util as _ogu, os as _ogo
_ogs = _ogu.spec_from_file_location("og_sec", _ogo.path.join(_ogo.path.dirname(_ogo.path.abspath(__file__)), "og_sec.py")); _ogm = _ogu.module_from_spec(_ogs); _ogs.loader.exec_module(_ogm); _ogsec = _ogm.sec  # 12/2 SNSの絵を分野ごとの夜空に
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import kyukan as KYU
import datetime, json, os, re, html, hashlib, csv, sys
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
L = os.path.join(R, 'links')
TPL = open(os.path.join(R, 'tools/shin/page.tpl.html'), encoding='utf-8').read()
sys.path.insert(0, os.path.join(R, 'tools/shin'))
from ix import ix_html as IX, pre_html as PRE
ver = lambda f: hashlib.sha1(open(os.path.join(L, 'shin', f), 'rb').read()).hexdigest()[:8]
# 12/17 速さ：表紙の LCP 11.2秒。sora.js は shin.js が動いてから読み始めていた（直列）→ 頭で先に読み始める（preload）。版は shin.js の中の ?v= と同じ
_sora_v = lambda: (re.search(r'sora\.js\?v=(\w+)', open(os.path.join(L, 'shin', 'shin.js'), encoding='utf-8').read()) or re.search('(.*)', '')).group(1)
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
# 11/19 owner「入れ替える」：新しいページは今の URL（/odekake・/fudosan-list・/okaimono）で出す（functions/ が /shin/* を読む）
URL = {'odekake': '/odekake', 'ie': '/fudosan-list', 'kau': '/okaimono'}
REL = [['おでかけ', '/odekake'], ['家と土地', '/fudosan-list'], ['おかいもの', '/okaimono'], ['開店・閉店', '/kaiten'], ['トップへ', '/']]
SEC = {'Odekake': '/odekake', 'Home & Land': '/fudosan-list', 'Shopping': '/okaimono', 'New Shops': '/kaiten'}
SITE = 'https://kansai.townnote.app'
# 11/20 今週末のおすすめに出してよい写真（月が目で選んだ・行きたくなる写真だけ）
PHOK = set(json.load(open(os.path.join(R, 'tools/shin/photo_ok.json'), encoding='utf-8'))['ok'])
PHHR = set(json.load(open(os.path.join(R, 'tools/shin/photo_ok.json'), encoding='utf-8')).get('hero', []))
# 11/20 owner「出来上がったあとに本気で確認して改善」：イルミのページに昼の建物、紅葉のページに夏の緑の写真が先に出ていた。
# 写真ごとに 明るさ・赤や橙の多さ・緑の多さ を量って（tools/shin/photo_m.json に残す）、ページに合う写真を先に出す
_PMF = os.path.join(R, 'tools/shin/photo_m.json')
try: _PM = json.load(open(_PMF, encoding='utf-8'))
except Exception: _PM = {}
# 11/20 暗い昼の写真（木陰の寺など）を「夜の写真」と取り違えていた → 暗い所の割合・上の方（空）の暗さ・青空の割合も量る
def _illumi_hoka(items, il, td):
    """おでかけの一覧のうち題がイルミの物で、イルミの表（il）に無い物。同じ公式ページ、または年と飾りの言葉を取った名前が重なる物は同じと見る"""
    import unicodedata as _ud
    key = lambda t: re.sub(r"20\d\d|クリスマス|イルミネーション|ウィンター|ウインター|illuminations?|winter|[\W_]", "", _ud.normalize("NFKC", t).lower())
    has = [(x["p"], key(x["t"]), x.get("u", "").rstrip("/")) for x in il]; out = []
    for x in items:
        if not re.search(r"イルミ|illumi", x["t"], re.I) or not x.get("s") or (x.get("e") or "") < td or x["t"].startswith("ROPPONGI HILLS CHRISTMAS 66"): continue  # 六本木は表に2行ある（66プラザ・毛利庭園）
        k, u = key(x["t"]), x.get("u", "").rstrip("/")
        if any(p == x["p"] and (u and u == b or k and k == a or min(len(k), len(a)) >= 3 and (k in a or a in k)) for p, a, b in has): continue
        has.append((x["p"], k, u)); out.append(dict(x, k="light"))
    return out


def NIGHT(px):
    lum = [0.299*r + 0.587*g + 0.114*b for r, g, b in px]; top = lum[:64*12]
    return [round(sum(v < 35 for v in lum)/len(lum), 2), round(sum(v < 40 for v in top)/len(top), 2),
            round(sum(1 for r, g, b in px[:64*12] if b > r + 15 and b > 110)/len(top), 2)]
def IS_NIGHT(m):
    return (m[4] >= .5 or (m[5] >= .35 and m[6] < .2)) if len(m) > 6 else m[0] < 75
def PHM(f):
    if f in _PM and len(_PM[f]) > 6: return _PM[f]
    try:
        import colorsys
        from PIL import Image
        im = Image.open(os.path.join(L, 'assets/ph', f)).convert('RGB').resize((64, 48)); px = list(im.getdata())
        lum = sum(0.299*r + 0.587*g + 0.114*b for r, g, b in px) / len(px); w = gr = 0
        for r, g, b in px:
            h, sa, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
            if sa > .35 and v > .25 and (h < .11 or h > .95): w += 1
            if sa > .25 and v > .2 and .17 < h < .45: gr += 1
        _PM[f] = [round(lum), round(w/len(px), 2), round(gr/len(px), 2), Image.open(os.path.join(L, 'assets/ph', f)).size[0]]
        _PM[f] += NIGHT(px)
        json.dump(_PM, open(_PMF, 'w', encoding='utf-8'))
        return _PM[f]
    except Exception:
        # 12/2 写真が無い時、古い短い値（4つ未満）を返して [3] で落ち、shin の全ページが作られていなかった → 足りない値は返さない
        _v = _PM.get(f)
        return _v if _v and len(_v) > 6 else None
# 11/21 owner「HPもっと綺麗に見せたい」：表（今週の顔・ストーリーの丸）には一番きれいな写真を出す。
# 写真ごとの見た目の点（色の鮮やかさ・くっきり・明るさ・くもり空）を tools/photo/best.py の visual_im で量り tools/shin/photo_b.json に残す
_PBF = os.path.join(R, 'tools/shin/photo_b.json')
try: _PB = json.load(open(_PBF, encoding='utf-8'))
except Exception: _PB = {}
def PHB(f):
    if f in _PB: return _PB[f]
    try:
        import sys; sys.path.insert(0, os.path.join(R, 'tools/photo'))
        from best import visual_im
        from PIL import Image
        _PB[f] = visual_im(Image.open(os.path.join(L, 'assets/ph', f)))[0]
        json.dump(_PB, open(_PBF, 'w', encoding='utf-8'))
    except Exception:
        _PB[f] = 0
    return _PB[f]
def FIT(it, kind):
    """ok：2＝このページに合う写真、1＝目で選んだ写真、-1＝合わない（後ろへ）"""
    it = dict(it); m = PHM(it['im']) if it.get('im') else None
    if not m: return it
    lum, warm, green = m[:3]
    if kind == 'illumination':
        it['ok'] = 2 if IS_NIGHT(m) else -1
    elif kind == 'koyo':
        it['ok'] = 2 if warm >= .2 else (-1 if green >= .3 and warm < .1 else (1 if it.get('ok') else 0))
    if not it.get('ok'): it.pop('ok', None)
    return it
# 11/20 人気順：この30日に押された数（カード）＋♡の数×3。毎朝 link-stats が数え直す
try: _LT = json.load(open(os.path.join(R, 'stats/link-30.json'), encoding='utf-8'))['total']
except Exception: _LT = {}
def POP(t):
    n = 0
    for k, v in _LT.items():
        tail = k.split('｜')[-1]
        if k.startswith('♡：'): tail = k[2:]
        if len(tail) >= 4 and t[:len(tail)] == tail and (k.startswith('クリック') or k.startswith('♡：')):
            n += v * (3 if k.startswith('♡：') else 1)
    return n

# 11/20 owner「統一されてない・整理されてない」：MENU の項目と並び順は分野ごとにここ1か所だけ（skin.js の FUD・ODE・OKA・KAI も同じ順）
MENUS = {
    'Odekake': [['関西おでかけ', '/odekake'], ['イルミネーション', '/illumination'], ['紅葉', '/koyo'], ['いまから行ける', '/ima'], ['泊まり', '/tomari'], ['初詣', '/hatsumode'], ['クリスマス', '/christmas'], ['ケーキ予約の締切', '/cake'], ['除夜の鐘・年越し', '/toshikoshi'], ['節分・豆まき', '/setsubun'], ['十日えびす', '/ebisu'], ['どんど焼き', '/tondo'], ['出初式', '/dezome'], ['梅まつり', '/ume'], ['いちご狩り', '/ichigo'], ['ひなまつり', '/hina'], ['展覧会', '/tenrankai'], ['スケート・雪あそび', '/yuki'], ['バレンタイン', '/valentine'], ['冬の特別公開', '/tokubetsu']],
    'Home & Land': [['家と土地の相場', '/fudosan-list'], ['地価ランキング', '/chika-kansai'], ['まちランキング', '/ranking'], ['家を売る前に', '/uru'], ['いくらで売れる？', '/ikura'], ['実家・空き家', '/jikka/'], ['解体の費用と補助金', '/kaitai'], ['年末年始のごみ・役所', '/nenmatsu']],
    'Shopping': [['日用品の値段くらべ', '/okaimono'], ['本当に安い？', '/nesage'], ['お得な物', '/otoku'], ['ふるさと納税', '/furusato'], ['プレゼント', '/present'], ['初売り・福袋', '/hatsuuri']],
    'New Shops': [['関西の開店・閉店', '/kaiten'], ['あの工事、何ができる？', '/kaiten/kouji']],
}
# 12/25 季節の行事のページは、その季節の間だけ MENU に出す（決まりは tools/shin/thema.py の KISETSU）。ページの下の HTML の一覧には全部残す
import thema as TM
MENUS_ALL = dict(MENUS)

# 1/2 古い土台のページ（/tanka・/kaimawari・/machi など）の MENU だけ、終わったクリスマス・除夜の鐘が残り、項目も足りなかった → skin.js の MNU の行もここから作る（季節の出し入れは skin.js の中で日付を見る）
def skin_menu():
    p = os.path.join(R, "links", "shin", "skin.js")
    with open(p, encoding="utf-8") as f: s = f.read()
    j = json.dumps({"m": MENUS_ALL, "k": TM.KISETSU}, ensure_ascii=False, separators=(",", ":"))
    n = re.sub(r"(?m)^var MNU=.*$", lambda m: f"var MNU={j};", s, count=1)
    if n != s:
        with open(p, "w", encoding="utf-8") as f: f.write(n)
skin_menu()
for _m in ('Odekake', 'Shopping'): MENUS[_m] = TM.menu(MENUS[_m], __import__('time').strftime('%Y-%m-%d', __import__('time').gmtime(__import__('time').time() + 9 * 3600)))

def _nv_k3(data):
    """12/19 owner「月に任せる」→ 第3案の 8：表紙の section.ix.nv を「INDEX／ページ一覧」の分野ごとのガラスの札4つ（写真44px＋分野名＋›・下に丸いボタン）。
    /nenmatsu・/toshikoshi は出さない（12/18 owner「年末年始とかゴミとかいらない」）。ほかのリンクは全部残す"""
    NO = {'/nenmatsu', '/toshikoshi'}
    d = data if isinstance(data, dict) else {}
    def _im(x):
        x = str(x or '')
        return x if (x.startswith('/') or x.startswith('http')) else ('/assets/ph/m/' + x if x else '')
    od = ((d.get('od') or {}).get('ph') or [{}])
    kau = [q.get('img') for q in ((d.get('kau') or {}).get('ks') or []) if q.get('img')]
    kai = (d.get('kai') or {})
    kq = [q for q in ([kai.get('x')] + list(kai.get('l') or [])) if isinstance(q, dict) and q.get('im')]
    import ix as _ixm
    ph = {'Odekake': (_ixm.K3_OK or [''])[0] or _im(od[0].get('im') if od else ''), 'Home & Land': '/assets/ph/m/d2913a56.webp',
          'Shopping': kau[0] if kau else '', 'New Shops': _im(kq[0]['im']) if kq else ''}
    nm = {'Odekake': 'おでかけ', 'Home & Land': '家と土地', 'Shopping': 'おかいもの', 'New Shops': '開店・閉店'}
    out = []
    for k, items in MENUS.items():
        top = items[0][1]
        rest = [x for x in items[1:] if x[1] not in NO]
        i = f'<img src="{html.escape(ph[k])}" alt="" loading="lazy" decoding="async" onerror="this.style.visibility=\'hidden\'">' if ph.get(k) else '<i></i>'
        out.append(f'<div class="k3g k3gp"><a class="k3gh" href="{top}">{i}<b>{nm[k]}</b><span class="k3ch">›</span></a>'
                   + (('<div class="k3chips">' + ''.join(f'<a href="{u}">{html.escape(t)}</a>' for t, u in rest) + '</div>') if rest else '') + '</div>')
    return ('<section class="ix nv k3nv" aria-label="ページの一覧"><div class="k3h"><span class="k3eb">INDEX</span><h2>ページ一覧</h2></div>'
            '<div class="k3grid">' + ''.join(out) + '</div></section>')

_KISNG = None
def kisetsu_dake(items, path):
    """一覧の写真を中身に合わせる。① 12〜2月は kisetsu_ng（紅葉・花・夏の緑・中身と関係ない駐車場など）の写真を外す
    ② イルミネーションなど光の催しは、目で見て夜の光が写っている写真（yoru_ok）だけにする（1/2 昼の駅やビルの写真が並んでいた）。外した物は印の絵になる（ホームは ix.py が前から外している）"""
    global _KISNG
    if _KISNG is None:
        ok = json.load(open(path, encoding="utf-8")); _KISNG = (set(ok.get("kisetsu_ng", [])), set(ok.get("yoru_ok", [])), set(ok.get("hikari_dake", [])))
    fuyu = datetime.date.today().month in (12, 1, 2)
    for it in items:
        if not isinstance(it, dict) or not it.get("im"): continue
        hikari = it.get("k") in ("light", "xmas") or re.search(r"イルミ|ライトアップ|ルミナリエ|光の", it.get("t") or "")
        if (fuyu and it["im"] in _KISNG[0]) or (hikari and it["im"] not in _KISNG[1]) or (not hikari and it["im"] in _KISNG[2]):
            for k in ("im", "cr", "cu", "th", "vb", "nt", "wm", "ok", "hr", "lo"): it.pop(k, None)

_KAIJO = None
def kaijo_shashin(items, ok_path, ven_path):
    """催しの写真が無い時は、会場の写真を出す（photo_ok.json の kaijo＝目で選んだ物だけ）。光の催しには出さない（夜の写真ではないので）。
    1/2 新しい催しに写真を付ける所が無く、関西は628件中588件が印の絵だけになっていた"""
    global _KAIJO
    sq = lambda s: re.sub(r"\s", "", str(s or ""))
    if _KAIJO is None:
        with open(ok_path, encoding="utf-8") as f: ok = set(json.load(f).get("kaijo", []))
        with open(ven_path, encoding="utf-8") as f: ven = json.load(f)
        _KAIJO = sorted(((sq(k), v) for k, v in ven.items() if isinstance(v, dict) and v.get("img") in ok and len(sq(k)) >= 3), key=lambda x: -len(x[0]))
    for it in items:
        if not isinstance(it, dict) or it.get("im") or not (it.get("e") and "v" in it) or it.get("k") in ("light", "xmas"): continue
        if re.search(r"イルミ|ライトアップ|ルミナリエ|光の|花火", it.get("t") or ""): continue
        place = sq(it["t"]) + "|" + sq(it["v"])
        v = next((v for k, v in _KAIJO if k in place), None)
        if v: it.update({"im": v["img"], "cr": v.get("cr", ""), "cu": v.get("page", ""), "vb": PHB(v["img"])})


def write(name, title, cfg, data, js=None):
    js = js or name
    if isinstance(data, dict) and isinstance(data.get('items'), list) and not name.startswith('koyo'):
        kisetsu_dake(data['items'], os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photo_ok.json'))
        kaijo_shashin(data['items'], os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photo_ok.json'), os.path.join(R, 'tools/new/venue_photos.json'))
        if name == 'tomari': data['items'].sort(key=lambda x: not x.get('im'))  # 1/2 1画面目が印の絵ばかりだった → 写真のある所を先に（中の順は前のまま）
    m = cfg['menu']
    if name == 'nenmatsu' or name.startswith('nenmatsu/'):  # 12/1 owner「年末年始のゴミは（おでかけに）変だろ」→ 住んでいる街のことなので家と土地の MENU に
        m['k'] = 'Home & Land'; m['items'] = [['年末年始のごみ・役所', '/nenmatsu', 1]]
    if m.get('k') in MENUS:
        cur = next((x[1] for x in m['items'] if len(x) > 2 and x[2]), None)
        m['items'] = [[t, u] + ([1] if u == cur else []) for t, u in MENUS[m['k']]]
    # 11/20 表紙の MENU は分野の入口そのものなので、下の重なるボタンは出さない
    # MENU の下のボタンは「ほかの分野＋トップへ」をどのページでも同じ順で（自分の分野は出さない）
    cfg['menu']['rel'] = [] if name.startswith('cover') else [r for r in REL if r[1] != SEC.get(m.get('k'), URL.get(name))]
    desc = cfg.pop('desc', '')
    head = (f'<meta name="description" content="{html.escape(desc)}">' if desc else '') + \
        f'<link rel="canonical" href="{SITE}{URL.get(name, "/shin/" + name)}"><meta property="og:title" content="{html.escape(title.split("｜")[0])}"><meta name="twitter:card" content="summary_large_image"><meta property="og:image" content="{SITE}/assets/og/{_ogsec(URL.get(name, "/shin/" + name))}.jpg"><meta property="og:url" content="{SITE}{URL.get(name, "/shin/" + name)}">'
    if name == 'cover':  # 12/11 表紙に「このサイトは何か」を機械に伝える印が無かった（Google は表紙を「読んだが登録しない」）。サイト名と運営・公式SNS だけ（事実のみ）
        head += '<script type="application/ld+json">' + json.dumps([
            {"@context": "https://schema.org", "@type": "WebSite", "name": "TOWN NOTE", "alternateName": ["タウンノート", "TOWN NOTE 関西"], "url": SITE + "/", "inLanguage": "ja",
             "description": desc},
            {"@context": "https://schema.org", "@type": "Organization", "name": "TOWN NOTE 編集部", "url": SITE + "/", "logo": SITE + "/assets/icon-192.png",
             "sameAs": [x[1] for x in ((data.get("sns") if isinstance(data, dict) else None) or cfg.get("sns") or [])]}], ensure_ascii=False) + '</script>'
    page = (TPL.replace('__TITLE__', html.escape(title)).replace('__HEAD__', head).replace('__CFG__', J(cfg)).replace('__DATA__', J(data))
            .replace('__CV__', ver('shin.css')).replace('__JV__', ver('shin.js')).replace('__SV__', _sora_v()).replace('__PAGE__', js).replace('__PV__', ver(js + '.js')))
    # 11/20 検索の機械にも中身とリンクが見えるように、ページの下の「一覧」を HTML のまま（tools/shin/ix.py）
    # 12/11 MENU は JS が描く＝HTML に a が無く、/christmas・/toshikoshi・/present とその1件41枚が「表紙からたどれない迷子」だった（gsc/tsunagari.py）。
    # 全部の一覧への a を HTML のまま置く（一覧と同じ たたんだ形）。
    _nv = '<section class="ix nv" aria-label="ページの一覧"><details><summary>TOWN NOTE のページ一覧</summary><ul>' + ''.join(
        f'<li><a href="{u}">{html.escape(t)}</a></li>' for t, u in [['トップ', '/']] + [x[:2] for k in MENUS_ALL for x in MENUS_ALL[k]]) + '</ul></details></section>'
    _ix = IX(name, data, L)
    if name == 'cover': _nv = _nv_k3(data)
    page = page.replace('<div id="app"></div>', '<div id="app">' + PRE(data) + '</div>' + _ix + _nv, 1)
    open(os.path.join(L, 'shin', name + '.html'), 'w', encoding='utf-8').write(page)
    print(name, len(page) // 1024, 'KB')

# ---------- 地図の形（府県・まわりの県） ----------
def proj(c): return ((c[0] - 134) * 82.2, (36 - c[1]) * 100)
def path(geom):
    polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
    out = []
    for poly in polys:
        for ring in poly:
            s, last = [], None
            for c in ring:
                x, y = proj(c); p = (round(x, 1), round(y, 1))
                if p != last: s.append(p); last = p
            if len(s) >= 4: out.append('M' + 'L'.join(f'{x:g} {y:g}' for x, y in s) + 'Z')
    return ''.join(out)
kj = json.load(open(os.path.join(L, 'townnotes/kansai.json'), encoding='utf-8'))
MAP = {'pref': {f['properties']['p']: path(f['geometry']) for f in kj['pref']['features']},
       'nb': [path(f['geometry']) for f in kj['nb']['features']]}

# ---------- おでかけ ----------
def odekake():
    src = open(os.path.join(L, 'index.html'), encoding='utf-8').read()
    mh = json.load(open(os.path.join(L, 'assets/mihon.json'), encoding='utf-8'))
    phh = json.load(open(os.path.join(L, 'assets/phh.json'), encoding='utf-8'))
    geo = json.load(open(os.path.join(L, 'townnotes/geo.json'), encoding='utf-8'))
    opages = {f[:-5] for f in os.listdir(os.path.join(L, 'o')) if f.endswith('.html')}
    norm = lambda s: re.sub(r'[\s　・／/「」『』]', '', s or '')
    byn = {norm(v['n']): v for v in mh.values()}
    byu = {}
    for v in mh.values(): byu.setdefault(v['u'], v)
    gn = {norm(k): v for k, v in geo.items()}
    cm = open(os.path.join(L, 'assets/cardmark.js'), encoding='utf-8').read()
    icons = dict(re.findall(r"^(\w+):'(<[^']+)',?$", cm[cm.find('var I={'):cm.find('};', cm.find('var I={'))], re.M))
    rules = re.findall(r"\[/(.+?)/(i?),'(\w+)'\]", cm[cm.find('var R=['):cm.find('var PCM')])
    def kind(t, m):
        for txt in (t, m):
            for pat, fl, k in rules:
                if re.search(pat.replace('\\/', '/'), txt, re.I if fl else 0): return k
        return 'spot'
    T = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
    try: _MORET = {re.sub(r'\s', '', k): v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'odekake_more.json'), encoding='utf-8'))['rows'].items()}
    except Exception: _MORET = {}
    def _ven(ven, vn):
        """カードの場所の名前。vn は写真を探すための言い換え（橿原文化会館→大和八木駅）なので、会場の名前と別の物なら会場の方を出す"""
        if not vn or not ven: return ven or vn
        sq = lambda x: re.sub(r'\s', '', x)
        if sq(vn) in sq(ven) or sq(ven) in sq(vn) or re.search(r'[。円]', ven) or len(ven) > 26: return vn
        return ven
    try: _KAIS = {re.sub(r'\s+', '', k): v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kaisaibi.json'), encoding='utf-8')).items()}
    except Exception: _KAIS = {}
    KYO = __import__('time').strftime('%Y-%m-%d', __import__('time').gmtime(__import__('time').time() + 9 * 3600))
    items, seen = [], set()
    for attrs, body in re.findall(r'<a class="card"([^>]*)>(.*?)</a>', src, re.S):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', attrs))
        t = T((re.search(r'class="t">(.*?)</div>', body, re.S) or [None, ''])[1])
        m = T((re.search(r'class="m">(.*?)</div>', body, re.S) or [None, ''])[1])
        u = html.unescape(a.get('href', ''))
        key = (t, a.get('data-s'))
        if not t or key in seen or not a.get('data-e'): continue
        if a['data-e'] < str(KYO): continue   # 12/26 12/25 で終わった催しが HTML の一覧に残っていた（画面では隠れるが、検索の機械には「開催中」に見える）
        if KYU.mosu_sumi(t, KYO): continue   # 12/23 申し込みが終わった催しは一覧に並べない（1件ページは残す）
        seen.add(key)
        v = byn.get(norm(t)) or byu.get(u) or {}
        area, _, ven = m.partition('｜')
        it = {'t': t, 'u': u, 'p': a.get('data-pref', ''), 's': a.get('data-s', ''), 'e': a.get('data-e', ''),
              'a': area.strip(), 'v': _ven(ven.strip(), (v.get('vn') or '').strip()), 'k': KYU.bunrui(kind(t, m), t, int(KYO[5:7]))}
        if a.get('data-tag') == '無料': it['f'] = 1
        # 11/24 休館日：曜日（data-days）・休む日（data-cl）・日付の文の「（11/16・11/24は休館）」→ shin.js の SHIN.shut で「きょうは休館」
        if a.get('data-days'): it['dy'] = a['data-days']
        _dl = T((re.search(r'class="d">(.*?)</div>', body, re.S) or [None, ''])[1])
        _y0 = int((it['s'] or it['e'])[:4]); _m0 = int((it['s'] or it['e'])[5:7])
        _cl = [c for c in (a.get('data-cl') or '').split(',') if c and c[0] in '+-'] + KYU.cl_from_text(_dl, lambda mo: _y0 + (1 if mo < _m0 else 0))
        _cl += [c for c in KYU.hyou_cl(_KAIS.get(re.sub(r'\s+', '', t)), KYO, it['s'], it['e']) if '+' + c[1:] not in _cl and c not in _cl]
        if _cl: it['cl'] = ','.join(_cl)
        for k in ('hk', 'ds', 'h', 'cr', 'cu', 'im'):
            if v.get(k): it[k] = v[k]
        if v.get('im') and v['im'] in phh: it['th'] = phh[v['im']]
        if v.get('im') in PHOK: it['ok'] = 1
        if v.get('im'): it['vb'] = PHB(v['im'])
        if v.get('im') and PHM(v['im']) and IS_NIGHT(PHM(v['im'])): it['nt'] = 1
        if v.get('im') and (PHM(v['im']) or [0, 0])[1] >= .2: it['wm'] = 1
        if v.get('im') in PHHR: it['hr'] = 1
        if v.get('im') and (PHM(v['im']) or [0, 0, 0, 9999])[3] < 900: it['lo'] = 1
        if POP(t): it['pp'] = POP(t)
        if v.get('id') in opages: it['o'] = v['id']
        g = gn.get(norm(t)) or gn.get(norm(v.get('n', '')))
        if g and g[0] is not None:
            x, y = proj((g[1], g[0])); it['xy'] = [round(x, 2), round(y, 2)]
        # 12/22 夜：カードの時間が古い短い形「10:00-20:00」のまま（ルーシー・リー展は土日祝18時まで・ドーンセンターは日曜17時まで）→ 曜日で違う物は確かめた時間の文を使う
        _t = (_MORET.get(re.sub(r'\s', '', t)) or {}).get('time') or ''
        if len(set(re.findall(r'\d{1,2}:\d{2}\s*[-〜~～]\s*\d{1,2}:\d{2}', _t))) > 1 and re.search(r'平日|土日|日祝|休日|[月火水木金土日][〜～][月火水木金土日]|[月火水木金土]曜', _t): it['h'] = _t
        items.append(it)
    print('odekake items', len(items), 'photos', sum('im' in i for i in items), 'map', sum('xy' in i for i in items))
    cfg = {'nav': [{'t': '開催中', 'ic': 'now', 'a': 'now'}, {'t': '今週末', 'ic': 'we', 'a': 'we'}, {'t': '地図', 'ic': 'map', 'a': 'map'}, {'t': '泊まり', 'ic': 'inn', 'href': '/tomari'}],
           'menu': {'k': 'Odekake', 'items': [['関西おでかけ', '/odekake', 1], ['イルミネーション', '/illumination'], ['紅葉', '/koyo'], ['いまから行ける', '/ima'], ['泊まり', '/tomari'], ['初詣', '/hatsumode']]},
           'foot': '情報は各公式サイトで確かめてから出かけてください。写真の撮影者は各ページに書いています（ウィキメディア・コモンズ ほか）。<br>券・宿のリンクの一部は広告です。'}
    cfg['desc'] = _odesc = '大阪・京都・兵庫・奈良・滋賀・和歌山のおでかけ・イベントを、開催中・今週末・まもなく終了に分けて、公式ページつきでまとめています。写真と地図で探せて、毎朝更新しています。'
    write('odekake', '関西おでかけリスト｜開催中・今週末のイベント（大阪・京都・兵庫・奈良・滋賀・和歌山）｜TOWN NOTE', cfg, {'items': items, 'icons': icons, 'map': MAP})

    # ---------- 府県・イルミ・紅葉：同じ形のページ（11/19 owner「全部！」） ----------
    def fin(it, name):
        v = byn.get(norm(name)) or byu.get(it['u']) or {}
        for k in ('hk', 'ds', 'cr', 'cu', 'im'):
            if v.get(k) and k not in it: it[k] = v[k]
        if v.get('h') and 'h' not in it: it['h'] = v['h']
        if it.get('im') and it['im'] in phh: it['th'] = phh[it['im']]
        if it.get('im') in PHOK: it['ok'] = 1
        if it.get('im'): it['vb'] = PHB(it['im'])
        if it.get('im') and PHM(it['im']) and IS_NIGHT(PHM(it['im'])): it['nt'] = 1
        if it.get('im') and (PHM(it['im']) or [0, 0])[1] >= .2: it['wm'] = 1
        if it.get('im') in PHHR: it['hr'] = 1
        if it.get('im') and (PHM(it['im']) or [0, 0, 0, 9999])[3] < 900: it['lo'] = 1
        if POP(name): it['pp'] = POP(name)
        if v.get('id') in opages: it['o'] = v['id']
        g = gn.get(norm(name)) or gn.get(norm(v.get('n', '')))
        if not g:
            # 11/20 名所（永観堂（禅林寺）・東福寺 など）は名前が地図の場所の名前と少し違って地図に出ていなかった
            #  →（）の中を外した名前・同じ府県で その名前から始まる場所（例：永観堂 秋の寺宝展 夜間拝観）を使う。2つ以上の場所に当たる時は使わない
            base_ = norm(re.sub(r'[（(].*?[）)]', '', name))
            if len(base_) >= 2:
                hit = {tuple(vv[:2]) for kk, vv in gn.items() if kk.startswith(base_) and vv and vv[0] is not None}
                if len(hit) == 1: g = list(next(iter(hit)))
        if g and g[0] is not None:
            x, y = proj((g[1], g[0])); it['xy'] = [round(x, 2), round(y, 2)]
        if it.get('f') and KYU.betsu((_MORET.get(re.sub(r'\s', '', name)) or {}).get('price')): del it['f']; it['yen'] = '参加無料・入館料別'
        return it
    PFULL = {'大阪': '大阪府', '京都': '京都府', '兵庫': '兵庫県', '奈良': '奈良県', '滋賀': '滋賀県', '和歌山': '和歌山県'}
    SLUG = {'大阪': 'osaka', '京都': 'kyoto', '兵庫': 'hyogo', '奈良': 'nara', '滋賀': 'shiga', '和歌山': 'wakayama'}
    import copy, datetime, sys as _s
    def page(name, url, title, desc, page, its, cur):
        if name.startswith(('illumination', 'koyo')): its = [FIT(x, 'koyo' if name.startswith('koyo') else 'illumination') for x in its]
        c = copy.deepcopy(cfg); c['desc'] = desc
        c['menu']['items'] = [[t, u] + ([1] if u == cur else []) for t, u, *_ in c['menu']['items']]
        URL[name] = url
        write(name, title, c, {'items': its, 'icons': icons, 'map': MAP, 'page': page}, 'odekake')
    for p_ in SLUG:
        n = sum(1 for i in items if i['p'] == p_)
        page('odekake-' + SLUG[p_], '/odekake-' + SLUG[p_], f'{p_}のおでかけ・イベント（{PFULL[p_]}）｜開催中・今週末｜TOWN NOTE',
             f'{PFULL[p_]}のおでかけ・イベントを、開催中・今週末・まもなく終了に分けて、公式ページつきでまとめています。写真と地図で探せて、毎朝更新しています。',
             {'h1': f'{p_}のおでかけ・イベント', 'sub': f'{PFULL[p_]}・{n}件', 'p': p_}, items, '/odekake')
    _s.path.insert(0, os.path.join(R, 'tools/illumi'))
    from data import ITEMS as IL, KOYO as KY, MEISHO as MS
    TD = datetime.date.today().isoformat()
    # 11/27 一覧の冒頭の1ブロック（tools/shin/ptop.json・公式で確かめた物だけ・e の日を過ぎたら消える）
    try: PTOP = json.load(open(os.path.join(R, 'tools/shin/ptop.json'), encoding='utf-8'))
    except Exception: PTOP = {}
    try: YAS = json.load(open(os.path.join(R, 'tools/illumi/yasumi.json'), encoding='utf-8'))
    except Exception: YAS = {}
    il = []
    for row in IL:
        p_, n, m, s_, e_, free, url = row[:7]
        if not s_: continue
        e_ = e_ or '2027-03-31'
        if e_ < TD: continue
        city, _, ven = m.partition('｜')
        _nd = [d for d in YAS.get(n, []) if d >= TD]
        il.append(fin({'t': n, 'u': url, 'p': p_, 's': s_, 'e': e_, 'a': city, 'v': ven, 'k': 'light', **({'f': 1} if free else {}), **({'nd': _nd} if _nd else {})}, n))
    # 12/23 おでかけの方にだけ入っているイルミも一覧に載せる（関東 scripts/shin_kanto.py と同じ）
    il += _illumi_hoka(items, il, TD)
    ky = []
    for row in KY:
        p_, n, m, s_, e_, od, hrs, fee, url = row[:9]
        if not s_: continue
        e_ = e_ or s_
        if e_ < TD: continue
        city, _, ven = m.partition('｜')
        it = {'t': n, 'u': url, 'p': p_, 's': s_, 'e': e_, 'a': city, 'v': ven, 'k': 'koyo', 'h': hrs}
        if fee: it['fe'] = fee
        if fee and fee.startswith('無料'): it['f'] = 1
        ky.append(fin(it, n))
    # 12/2 owner「おでかけ少なくね」：関西のおでかけ一覧はイルミ・紅葉を入れていなかった（関東は入れている）→ 関東と同じに、開催中・これからのイルミ・紅葉も一覧と府県の一覧に入れる（items そのものは変えない）
    _sn = {norm(i['t']) for i in items}; items2 = list(items)
    for x in il + ky:
        if norm(x['t']) in _sn or not x.get('e'): continue
        _sn.add(norm(x['t'])); items2.append(x)
    print('odekake items（イルミ・紅葉こみ）', len(items2))
    cfg['desc'] = _odesc  # 1回目の write で desc が抜かれるので入れ直す（12/2 ryouhou ×）
    write('odekake', '関西おでかけリスト｜開催中・今週末のイベント（大阪・京都・兵庫・奈良・滋賀・和歌山）｜TOWN NOTE', cfg, {'items': items2, 'icons': icons, 'map': MAP})
    for p_ in SLUG:
        n = sum(1 for i in items2 if i['p'] == p_)
        page('odekake-' + SLUG[p_], '/odekake-' + SLUG[p_], f'{p_}のおでかけ・イベント（{PFULL[p_]}）｜開催中・今週末｜TOWN NOTE',
             f'{PFULL[p_]}のおでかけ・イベントを、開催中・今週末・まもなく終了に分けて、公式ページつきでまとめています。写真と地図で探せて、毎朝更新しています。',
             {'h1': f'{p_}のおでかけ・イベント', 'sub': f'{PFULL[p_]}・{n}件', 'p': p_}, items2, '/odekake')
    def prange(t):
        mm = re.findall(r'(\d+)月(上旬|初旬|中旬|下旬|末)', t)
        if not mm: return None
        today = datetime.date.today()
        def d(mo, k, end):
            mo = int(mo); y = today.year + (1 if mo < 6 <= today.month else -1 if mo >= 6 > today.month else 0)  # 1/1 年が変わると、終わった秋の見頃が次の秋（2027-11）の予定に化けた → 1〜5月は、秋は去年の事
            a, b = {'上旬': (1, 10), '初旬': (1, 10), '中旬': (11, 20), '下旬': (21, 0), '末': (21, 0)}[k]
            if end and b == 0: return datetime.date(y + mo // 12, mo % 12 + 1, 1) - datetime.timedelta(days=1)
            return datetime.date(y, mo, b if end else a)
        return d(*mm[0], False), d(*mm[-1], True)
    for p_, n, city, peak, fee, url, note in MS:
        r = prange(peak)
        if not r or r[1].isoformat() < TD: continue
        it = {'t': n, 'u': url, 'p': p_, 's': r[0].isoformat(), 'e': r[1].isoformat(), 'a': city, 'v': '', 'k': 'koyo', 'pk': peak}
        if fee: it['fe'] = fee
        if fee.startswith('無料') or not fee: it['f'] = 1 if fee.startswith('無料') else it.get('f', 0)
        if note: it['hk'] = note
        if not it.get('f'): it.pop('f', None)
        ky.append(fin(it, n))
    print('illumination', len(il), 'photos', sum('im' in i for i in il), '/ koyo', len(ky), 'photos', sum('im' in i for i in ky))
    # 11/27 owner「稼げ」：人が来ている府県の一覧（京都イルミ・奈良紅葉など）に、お金のリンクを1本だけ（本文の下・楽天トラベルの府県の宿）
    def YADO_PR(p_, w):
        import urllib.parse as _u
        u = 'https://hb.afl.rakuten.co.jp/hgc/58b50f43.00cd84ff.58b50f44.4872e82d/?pc=' + _u.quote(f'https://travel.rakuten.co.jp/yado/{SLUG[p_]}/', safe='')
        return {'h': f'{p_}で泊まって{w}を見る', 't': f'楽天トラベルで{PFULL[p_]}の宿を見る', 'u': u, 'n': '楽天トラベルの府県の宿の一覧です（広告・PR）。'}
    page('illumination', '/illumination', '関西イルミネーション2026-2027｜開催中・無料・今週末（大阪・京都・兵庫・奈良・滋賀・和歌山）｜TOWN NOTE',
         f'関西のイルミネーション{len(il)}か所を、開催中・これから・無料に分けて、公式ページつきでまとめています。地図と写真で探せて、毎朝更新しています。',
         {'h1': '関西のイルミネーション', 'sub': f'2026-2027・{len(il)}か所', 'st': 'pref'}, il, '/illumination')
    page('illumination-muryo', '/illumination-muryo', '関西の無料イルミネーション2026-2027｜TOWN NOTE',
         '関西の無料で見られるイルミネーションを、開催中・これからに分けてまとめています。',
         {'h1': '関西の無料イルミネーション', 'sub': f'2026-2027・{sum(1 for i in il if i.get("f"))}か所', 'st': 'pref', 'free': 1}, il, '/illumination')
    page('koyo', '/koyo', '関西の紅葉2026｜見頃とライトアップ（大阪・京都・兵庫・奈良・滋賀・和歌山）｜TOWN NOTE',
         f'関西の紅葉の名所と夜のライトアップ{len(ky)}か所を、見頃の時期・料金・時間つきでまとめています。地図と写真で探せて、毎朝更新しています。',
         {'h1': '関西の紅葉', 'sub': f'見頃とライトアップ・{len(ky)}か所', 'st': 'pref'}, ky, '/koyo')
    for p_ in SLUG:
        ni = sum(1 for i in il if i['p'] == p_); nk = sum(1 for i in ky if i['p'] == p_)
        _tp = PTOP.get('illumination-' + SLUG[p_]) if TD <= PTOP.get('illumination-' + SLUG[p_], {}).get('e', '') else None
        page('illumination-' + SLUG[p_], '/illumination-' + SLUG[p_], f'{p_}のイルミネーション2026-2027（{PFULL[p_]}）｜TOWN NOTE',
             (_tp['d'] if _tp else '') + f'{PFULL[p_]}のイルミネーション{ni}か所を、開催中・これから・無料に分けてまとめています。', {'h1': f'{p_}のイルミネーション', 'sub': f'2026-2027・{ni}か所', 'p': p_, 'st': 'pref', 'pr': YADO_PR(p_, 'イルミネーション'), **({'top': {k: _tp[k] for k in ('h', 'r', 'n', 'u')}} if _tp else {})}, il, '/illumination')
        page('koyo-' + SLUG[p_], '/koyo-' + SLUG[p_], f'{p_}の紅葉2026｜見頃とライトアップ（{PFULL[p_]}）｜TOWN NOTE',
             f'{PFULL[p_]}の紅葉の名所とライトアップ{nk}か所を、見頃の時期つきでまとめています。', {'h1': f'{p_}の紅葉', 'sub': f'見頃とライトアップ・{nk}か所', 'p': p_, 'st': 'pref', 'pr': YADO_PR(p_, '紅葉')}, ky, '/koyo')
    # ---------- 初詣・泊まり・いまから・開店閉店・ランキング（links/shin/list.js） ----------
    import importlib.util as _iu
    _sp = _iu.spec_from_file_location('lists', os.path.join(R, 'tools/shin/lists.py')); _m = _iu.module_from_spec(_sp); _sp.loader.exec_module(_m)
    global LISTS; LISTS = _m
    # 12/25 季節の行事ごとのまとめ（節分・十日えびす・梅・いちご・ひなまつり）
    LISTS.KI = lambda rows: TM.menu(rows, KYO)
    LISTS.THEMA = TM.pages('関西', 'TOWN NOTE', items, _MORET, KYO)
    _m.build(write, URL, L, R, cfg, items, il, ky, fin, icons, norm, MAP)
    print('終わった行事のまとめ', TM.owatta(os.path.join(L, 'shin'), KYO, {x[0] for x in LISTS.THEMA}))

odekake()
if os.path.exists(os.path.join(L, 'shin/ie.js')):
    import importlib.util
    sp = importlib.util.spec_from_file_location('ie', os.path.join(R, 'tools/shin/ie.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    m.build(write, MAP, L, R)
if os.path.exists(os.path.join(L, 'shin/kau.js')):
    sp = importlib.util.spec_from_file_location('kau', os.path.join(R, 'tools/shin/kau.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    try:  # 11/20 おかいものの値段が取れなくても、ほかのページと bake（頭とバー・新しい見た目）は必ず最後まで作る
        m.build(write, L, R)
    except Exception as e:
        print('kau: 作り直さず前の物のまま', e)
# 11/19 23時 owner「その他も本気でやり直せ」：売る前に・いくら？ など読む・入れるページ（tools/shin/docs.py・links/shin/doc.js）
if os.path.exists(os.path.join(L, 'shin/doc.js')):
    sp = importlib.util.spec_from_file_location('docs', os.path.join(R, 'tools/shin/docs.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    m.build(write, L, R, URL)
    # 11/23 owner「全部やり変えて」：地価ランキング（tools/shin/chika.py・links/shin/rk.js。関東と同じ）
    try:
        sp2 = importlib.util.spec_from_file_location('chika', os.path.join(R, 'tools/shin/chika.py')); m2 = importlib.util.module_from_spec(sp2); sp2.loader.exec_module(m2)
        m2.build(write, L, R, URL, m.cfg)
    except Exception as e:
        print('chika: 作り直さず前の物のまま', repr(e))
    # 11/23 前のページを新しい土台で作り直す（tools/shin/yari.py。関東と同じ）
    sp3 = importlib.util.spec_from_file_location('yari', os.path.join(R, 'tools/shin/yari.py')); Y = importlib.util.module_from_spec(sp3); sp3.loader.exec_module(Y)
    for _nm, _fn in [('sagasu', lambda: Y.sagasu(os.path.join(L, 'sagasu.html'), [['家と土地の相場', '/fudosan-list', '街ごとの売れた値段'], ['地価ランキング', '/chika-kansai', '住宅地の1年の動き'], ['まちランキング', '/ranking', '駅・人口の順位も'], ['実家・空き家', '/jikka/', '売る・片付ける前に']]))]:
        try:
            _d = _fn()
            if not _d: continue
            URL[_nm] = '/' + _nm
            write(_nm, {'sagasu': 'その予算で、どの街に住める？｜関西205の街を実際に売れた値段で｜TOWN NOTE'}[_nm], dict(m.cfg('/' + _nm, {'sagasu': '関西205の市区町村を、中古マンション・一戸建て・土地の実際に売れた値段（近畿レインズ）で予算から選べます。'}[_nm])), _d, js={'sagasu': 'sg'}[_nm])
        except Exception as e:
            print(_nm + ': 作り直さず前の物のまま', repr(e))
    # 実家・空き家ノート（入口と街ごと）
    try:
        _jd = os.path.join(L, 'jikka'); os.makedirs(os.path.join(L, 'shin', 'jikka'), exist_ok=True)
        _ti, _de = Y.meta(os.path.join(_jd, 'index.html'))
        _d = Y.jikka_index(os.path.join(_jd, 'index.html'), '吹田市')
        if _d:
            URL['jikka'] = '/jikka/'; write('jikka', _ti, dict(m.cfg('/jikka/', _de)), _d, js='doc')
        _n = 0
        for _f in sorted(os.listdir(_jd)):
            if not re.match(r'^[a-z]+-\d+\.html$', _f): continue
            _ti, _de = Y.meta(os.path.join(_jd, _f))
            _d = Y.jikka_town(os.path.join(_jd, _f), 'TOWN NOTE')
            if not _d: continue
            URL['jikka/' + _f[:-5]] = '/jikka/' + _f[:-5]
            write('jikka/' + _f[:-5], _ti, dict(m.cfg('/jikka/', _de), sell=Y.sell_cfg(0, Y.town_of(_d), _f[:-5])), _d, js='doc'); _n += 1
        print('jikka: 新しい形', _n, '枚')
        _sp = os.path.join(_jd, 'shindan', 'index.html'); _ti, _de = Y.meta(_sp); _d = Y.shindan(_sp)
        if _d: URL['jikka/shindan'] = '/jikka/shindan/'; write('jikka/shindan', _ti, dict(m.cfg('/jikka/', _de)), _d, js='doc')
    except Exception as e:
        print('jikka: 作り直さず前の物のまま', repr(e))
    # 解体（入口・補助金ランキング・市ごと）
    try:
        _n = 0
        for _f in sorted(os.listdir(L)):
            if not re.match(r'^kaitai(-[a-z]+)?\.html$', _f): continue
            _ti, _de = Y.meta(os.path.join(L, _f)); _d = Y.kaitai(os.path.join(L, _f))
            if not _d: continue
            URL[_f[:-5]] = '/' + _f[:-5]
            write(_f[:-5], _ti, dict(m.cfg('/kaitai', _de)), _d, js='doc'); _n += 1
        print('kaitai: 新しい形', _n, '枚')
        _ti, _de = Y.meta(os.path.join(L, 'akiya-ranking.html'))
        _d = Y.akiya(os.path.join(L, 'akiya-ranking.html'), '関西', '寝屋川市', [['実家・空き家ノート', '/jikka/', '街ごとの数字と順番'], ['解体の補助金', '/kaitai-ranking', '市ごとの上限'], ['地価ランキング', '/chika-kansai', '住宅地の1年の動き'], ['まちランキング', '/ranking', '駅・人口の順位も']])
        if _d: URL['akiya-ranking'] = '/akiya-ranking'; write('akiya-ranking', _ti, dict(m.cfg('/jikka/', _de)), _d, js='rk')
    except Exception as e:
        print('kaitai: 作り直さず前の物のまま', repr(e))
    # 申し込み・リクエストと感想（入力と送る仕組みは前のまま）
    try:
        for _nm in ('moushikomi', 'koe'):
            _ti, _de = Y.meta(os.path.join(L, _nm + '.html')); _d = Y.form(os.path.join(L, _nm + '.html'))
            if _d: URL[_nm] = '/' + _nm; write(_nm, _ti, dict(m.cfg('/' + _nm, _de)), _d, js='doc')
        for _f in sorted(os.listdir(L)):  # 業者さま・士業の先生方へ（関西だけの窓口）
            if not re.match(r'^(gyosha(-[a-z]+)?|uru-[a-z0-9-]+)\.html$', _f): continue  # 12/12 売るガイド uru-*（tools/uru_guide）も同じ形で
            _ti, _de = Y.meta(os.path.join(L, _f)); _d = Y.form(os.path.join(L, _f))
            if _d: URL[_f[:-5]] = '/' + _f[:-5]; write(_f[:-5], _ti, dict(m.cfg('/uru' if _f.startswith('uru-') else '/gyosha', _de)), _d, js='doc')
        URL['otoku'] = '/otoku'
        write('otoku', 'お得まとめ｜セール・値下がり・ふるさと納税・宿の入口｜TOWN NOTE', Y.kau_cfg('/otoku', 'セール・値下がりした物・ふるさと納税・宿。お得の入口をひとつにまとめました。', '商品・宿へのリンクは広告（PR）です。'), Y.otoku(), js='doc')
    except Exception as e:
        print('kaitai: 作り直さず前の物のまま', repr(e))
# 11/19 ふるさと納税・値下がり（燈のデータ）を新しい土台で
try:
    _sf = __import__('importlib.util').util.spec_from_file_location('furu', os.path.join(R, 'tools/shin/furu.py')); _mf = __import__('importlib.util').util.module_from_spec(_sf); _sf.loader.exec_module(_mf); _mf.build(write, URL)
except Exception as e:
    print('furu: 読み込めなかった', repr(e))
LISTS.COVER()

# ---------- 今までのページにかぶせる見た目（links/shin/skin.css）：shin.css の 頭・下のバー・MENU・夜空 を .sk の中だけに効く形にして＋skin.tail.css ----------
def skin():
    src = re.sub(r'/\*.*?\*/', '', open(os.path.join(L, 'shin', 'shin.css'), encoding='utf-8').read(), flags=re.S)
    KEYS = ('.top', '.brand', '.tg', '.nav', '#nav', '.mn', '.mu', '#tb', '.tw', '.shoot', '#stars', '#sky', '#logo', '.vtt', 'view-transition')
    BAD = ('.tw h2', '.tw .acts', '.vn .mn', '#sky .a', '#sky .gr', '#sky .fade', '#sky .au')
    def blocks(t):
        out, i, n = [], 0, len(t)
        while i < n:
            j = t.find('{', i)
            if j < 0: break
            sel = t[i:j].strip(); d, k = 1, j + 1
            while d and k < n:
                d += {'{': 1, '}': -1}.get(t[k], 0); k += 1
            out.append((sel, t[j + 1:k - 1])); i = k
        return out
    def scope(sel):
        r = []
        for x in sel.split(','):
            x = x.strip()
            if x.startswith('::view-transition') or x.startswith('html.vtt') or x.startswith('html.tbon'):
                r.append(x); continue
            m = re.match(r'(html(?:\.nt|\.iro|:not\(\.nt\))*(?:\[[^\]]*\])?)\s+(.*)', x)
            r.append((m.group(1) + ' .skc ' + m.group(2)) if m else '.skc ' + x)
        return ','.join(r)
    def take(sel):
        return any(k in sel for k in KEYS) and not any(b in sel for b in BAD)
    css, used, kf = [], set(), {}
    for sel, body in blocks(src):
        if sel.startswith('@property'):
            css.append('%s{%s}' % (sel, body)); continue  # 11/20 MENU の回る光が前の形のページで止まっていた（--ra の登録が無いと角度が一気に飛ぶ）
        if sel.startswith('@keyframes'):
            kf[sel.split()[1]] = '%s{%s}' % (sel, body); continue
        if sel.startswith('@media') or sel.startswith('@supports'):
            inner = [(a, b) for a, b in blocks(body) if take(a)]
            if inner: css.append(sel + '{' + ''.join(scope(a) + '{' + b + '}' for a, b in inner) + '}')
            for a, b in inner: used.update(re.findall(r'animation(?:-name)?:\s*([\w-]+)', b))
            continue
        if sel in (':root', 'html.nt', 'html'):
            v = ';'.join(d.strip() for d in body.split(';') if d.strip().startswith('--'))
            if v: css.append(('html.nt .skc' if sel == 'html.nt' else '.skc') + '{' + v + '}')
            continue
        if take(sel):
            css.append(scope(sel) + '{' + body + '}'); used.update(re.findall(r'animation(?:-name)?:\s*([\w-]+)', body))
    css += [kf[k] for k in sorted(used) if k in kf]
    tail = open(os.path.join(R, 'tools/shin/skin.tail.css'), encoding='utf-8').read()
    open(os.path.join(L, 'shin', 'skin.css'), 'w', encoding='utf-8').write('/* 作り：tools/shin/build.py skin()。直す時は shin.css か tools/shin/skin.tail.css を直す */\n' + '\n'.join(css) + '\n' + tail)
    print('skin.css', len(css), 'rules')
skin()
# 11/20 19:07 owner「月が決めていいよ・使いやすさ→デザイン」→ 街のページ（/machi/<id>）を新しい形に。links/machi は前のまま残し、
# links/shin/machi/<id>.html を作る（functions/_middleware.js が /machi/<id> で出す）。作り：tools/shin/machi2.py・machi2.css
try:
    import shutil as _sh
    _sh.copy(os.path.join(R, 'tools/shin/machi2.css'), os.path.join(L, 'shin', 'machi2.css'))
    _s2 = _iu2 = None
    import importlib.util as _iu2
    _s2 = _iu2.spec_from_file_location('machi2', os.path.join(R, 'tools/shin/machi2.py')); _m2 = _iu2.module_from_spec(_s2); _s2.loader.exec_module(_m2)
    _m2.batch(os.path.join(L, 'machi'), os.path.join(L, 'shin', 'machi'))
except Exception as _e:
    print('machi2: 作れなかった', _e)
# 11/19 functions が上限で止まっても新しい形が出るように（bake.py）
import importlib.util as _iu
_s = _iu.spec_from_file_location('bake', os.path.join(R, 'tools/shin/bake.py')); _b = _iu.module_from_spec(_s); _s.loader.exec_module(_b); _b.main(L)
# 11/19 owner「その他も本気でやり直せ」：おでかけ1件のページ（/o/*）の一番上に、その催しの写真（撮影者つき）を入れる。
def _ophoto():
    import html as _h
    t = open(os.path.join(L, 'shin', 'odekake.html'), encoding='utf-8').read()
    d = json.loads(_h.unescape(re.search(r'id="d" type="application/json">(.*?)</script>', t, re.S).group(1)).replace('<\\/', '</'))
    # 12/24 会場ごとに選んだ写真は、昼や別の年の物が多い（なんば光旅＝2007年の昼）→ 催しの写真と読まれないよう「会場の写真」と書く
    vp = {v['img'] for v in json.load(open(os.path.join(L, '..', 'tools', 'new', 'venue_photos.json'), encoding='utf-8')).values() if isinstance(v, dict) and v.get('img')}
    n = 0
    for x in d['items']:
        if not (x.get('o') and x.get('im')): continue
        p = os.path.join(L, 'o', x['o'] + '.html')
        if not os.path.exists(p): continue
        h = open(p, encoding='utf-8').read()
        if 'class="kph"' in h or '<div class="big">' not in h: continue
        src = x['im'] if '/' in x['im'] else '/assets/ph/' + x['im']
        cr = ((' 会場の写真：' if x['im'] in vp else ' 写真：') + (f'<a href="{_h.escape(x["cu"])}" target="_blank" rel="noopener">{_h.escape(x["cr"])}</a>' if x.get('cu') else _h.escape(x['cr']))) if x.get('cr') else ''
        fig = f'<figure class="kph"><img src="{src}" alt="" fetchpriority="high" decoding="async"><figcaption>{cr}</figcaption></figure>'
        h = h.replace('<div class="big">', fig + '<div class="big">', 1)
        open(p, 'w', encoding='utf-8').write(h); n += 1
    print('o ページに写真', n, '枚')
try:
    _ophoto()
except Exception as e:
    print('o 写真：入れられなかった', repr(e))
# 開店・閉店の1店のページ（/kaiten/*）にも、その場所の写真（撮影者つき）を題の下に入れる。
def _kphoto():
    import html as _h
    t = open(os.path.join(L, 'shin', 'kaiten.html'), encoding='utf-8').read()
    d = json.loads(_h.unescape(re.search(r'id="d" type="application/json">(.*?)</script>', t, re.S).group(1)).replace('<\\/', '</'))
    n = 0
    for x in d['items']:
        if not (x.get('sp') and x.get('im')): continue
        p = os.path.join(L, x['sp'].strip('/') + '.html')
        if not os.path.exists(p): continue
        h = open(p, encoding='utf-8').read()
        if 'class="sp-ph"' in h or '<div class="sp-when"' not in h: continue
        src = x['im'] if '/' in x['im'] else '/assets/ph/' + x['im']
        cr = (' 写真：' + (f'<a href="{_h.escape(x["cu"])}" target="_blank" rel="noopener">{_h.escape(x["cr"])}</a>' if x.get('cu') else _h.escape(x['cr']))) if x.get('cr') else ''
        h = h.replace('<div class="sp-when"', f'<figure class="sp-ph"><img src="{src}" alt="" fetchpriority="high" decoding="async"><figcaption>{cr}</figcaption></figure><div class="sp-when"', 1)
        open(p, 'w', encoding='utf-8').write(h); n += 1
    print('開店閉店の1店に写真', n, '枚')
try:
    _kphoto()
except Exception as e:
    print('開店閉店 写真：入れられなかった', repr(e))
# 11/23 owner「全部やり変えて」：おでかけ1件のページ（/o/*）も新しい土台で（tools/shin/yari.py spot・関東と同じ）。写真を入れた後に作る。
# 前のページ（links/o/*.html）はそのまま残す（_middleware.js が新しい形を先に出し、無ければ前のページ）。
try:
    import shutil as _sh2
    _sp3 = importlib.util.spec_from_file_location('yari', os.path.join(R, 'tools/shin/yari.py')); _Y = importlib.util.module_from_spec(_sp3); _sp3.loader.exec_module(_Y)
    _od = os.path.join(L, 'shin', 'o'); _sh2.rmtree(_od, ignore_errors=True); os.makedirs(_od)
    _n = 0
    for _f in sorted(os.listdir(os.path.join(L, 'o'))):
        if not re.match(r'^[0-9a-f]+\.html$', _f): continue
        _p = os.path.join(L, 'o', _f); _d = _Y.spot(_p, [['関西すべて', '/odekake']] + [[_l, '/odekake-' + _k] for _l, _k in [['大阪', 'osaka'], ['京都', 'kyoto'], ['兵庫', 'hyogo'], ['奈良', 'nara'], ['滋賀', 'shiga'], ['和歌山', 'wakayama']]])
        if not _d: continue
        _ti, _de = _Y.meta(_p)
        _c = {'nav': [{'t': '開催中', 'ic': 'now', 'href': '/odekake'}, {'t': 'イルミ', 'ic': 'we', 'href': '/illumination'}, {'t': '紅葉', 'ic': 'map', 'href': '/koyo'}, {'t': '泊まり', 'ic': 'inn', 'href': '/tomari'}],
              'menu': {'k': 'Odekake', 'items': [['関西おでかけ', '/odekake', 1]]}, 'foot': '日程や料金は変わることがあります。出かける前に公式ページで確かめてください。<br>券・宿のリンクの一部は広告です。', 'desc': _de}
        # 12/4 夜の回：同じ催しの2枚目（odekake_spot.py の SAME）は元のページの canonical（正のページ）を引き継ぐ。前は新しい形で自分自身に戻っていた
        _cm = re.search(r'<link rel="canonical" href="https://kansai\.townnote\.app(/o/[0-9a-f]+)"', open(_p, encoding='utf-8').read())
        URL['o/' + _f[:-5]] = _cm.group(1) if _cm else '/o/' + _f[:-5]
        write('o/' + _f[:-5], _ti, _c, _d, js='doc')
        _Y.keep_head(_p, os.path.join(_od, _f)); _n += 1
    print('o: 新しい形', _n, '枚')
except Exception as e:
    print('o: 作り直さず前の物のまま', repr(e))
# 11/23 開店・閉店の1店のページ（/kaiten/<日付>-<id>）も新しい土台で（yari.shop・関東と同じ）。写真を入れた後に作る。
try:
    _kd = os.path.join(L, 'shin', 'kaiten'); _sh2.rmtree(_kd, ignore_errors=True); os.makedirs(_kd)
    _n = 0
    for _f in sorted(os.listdir(os.path.join(L, 'kaiten'))):
        if not re.match(r'^(?:\d{8}-[0-9a-f]+|kan-[a-z-]+|kouji(?:-[a-z0-9-]+)?)\.html$', _f): continue
        _p = os.path.join(L, 'kaiten', _f)
        if 'data-moved="1"' in open(_p, encoding='utf-8').read(): continue  # まとめた店の前のアドレス（案内だけ・tools/kaiten/build.py moved_pages）
        _d = _Y.shop(_p, [['関西おでかけリスト', '/odekake'], ['今から行ける所', '/ima'], ['関西のイルミネーション', '/illumination']])
        if not _d: continue
        _ti, _de = _Y.meta(_p)
        _c = {'nav': [{'t': '開店閉店', 'ic': 'now', 'href': '/kaiten'}], 'menu': {'k': 'New Shops', 'items': [['関西の開店・閉店', '/kaiten', 1]]},
              'foot': '日付・場所は各社の公式の発表をもとにしています。出かける前に公式の発表をご確認ください。', 'desc': _de}
        if _f.startswith('kouji'): _c['foot'] = '日付・広さ・時間は、役所が公開している届け出の書類をもとにした予定です。変わることがあります。'
        URL['kaiten/' + _f[:-5]] = '/kaiten/' + _f[:-5]
        write('kaiten/' + _f[:-5], _ti, _c, _d, js='doc')
        _Y.keep_head(_p, os.path.join(_kd, _f)); _n += 1
    print('kaiten 1店: 新しい形', _n, '枚')
except Exception as e:
    print('kaiten 1店: 作り直さず前の物のまま', repr(e))
# 11/23 買いまわり（/kaimawari）：中身（楽天で確かめた1,000円ぽっきり）は燈が作る。前は燈のページをそのまま映していた（頭だけ TOWN）→ 新しい土台で関西のページとして作る。
try:
    import urllib.request as _ur
    _kt = open(os.environ['KMW_SRC'], encoding='utf-8').read() if os.environ.get('KMW_SRC') else None  # 手元で試す時だけ
    for _u in () if _kt else ('https://kanto.townnote.app/kyu/kaimawari.html', 'https://kanto.townnote.app/kaimawari'):
        try:
            _t = _ur.urlopen(_ur.Request(_u, headers={'User-Agent': 'Mozilla/5.0 (townnote build)'}), timeout=30).read().decode('utf-8')
            if 'id="kn"' in _t and '/shin/shin.css' not in _t: _kt = _t; break
        except Exception as _e:
            print('kaimawari: 読めなかった', _u, repr(_e))
    _d = _Y.kaimawari(_kt)
    if _d:
        _de = '楽天の買いまわり用に、1,000〜1,199円・送料込み・レビュー1,000件以上・評価4.0以上の物だけを、ジャンルごとに集めました。ポイントの計算つき。'
        URL['kaimawari'] = '/kaimawari'
        write('kaimawari', '買いまわり 1,000円ぽっきり（送料込み）まとめ｜TOWN NOTE', _Y.kau_cfg('/kaimawari', _de, '商品へのリンクは楽天アフィリエイトの広告（PR）です。'), _d, js='doc')
        _Y.keep_head(None, os.path.join(L, 'shin', 'kaimawari.html'), only_ld=True, text=_kt)
        print('kaimawari: 新しい形')
except Exception as e:
    print('kaimawari: 作り直さず前の物のまま', repr(e))

# 12/4 基本スレッドの点検：関西の /okaimono・/nesage・/furusato・/otoku・/kaimawari が本番のサイトマップに無かった（関東は入っている）
#   → 作るたびに、無ければ sitemap.xml・sitemap-all.xml に足す（このあと link-stats の sitemap_dates.py が sitemap-main.xml も作る）
try:
    _TD = __import__('datetime').date.today().isoformat()
    for _sm in ('sitemap.xml', 'sitemap-all.xml'):
        _p = os.path.join(L, _sm)
        if not os.path.exists(_p):
            continue
        _x = open(_p, encoding='utf-8').read()
        _add = ''.join(f'<url><loc>https://kansai.townnote.app/{_u}</loc><lastmod>{_TD}</lastmod></url>\n'
                       for _u in ('okaimono', 'nesage', 'furusato', 'otoku', 'kaimawari')
                       if os.path.exists(os.path.join(L, 'shin', ('kau' if _u == 'okaimono' else _u) + '.html')) and f'townnote.app/{_u}<' not in _x)
        if _add:
            open(_p, 'w', encoding='utf-8').write(_x.replace('</urlset>', _add + '</urlset>', 1))
            print('サイトマップに足した', _sm, _add.count('<url>'))
except Exception as e:
    print('サイトマップに足せなかった', repr(e))
