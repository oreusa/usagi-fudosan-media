"""新しいHP：一覧の形のページ（links/shin/list.js）。11/19 owner「全部！」。
初詣・泊まり・いまから行ける・開店閉店・まちランキング を、おでかけと同じ土台で作る。build.py の odekake() の最後から呼ばれる。"""
import copy, datetime, hashlib, html, json, os, re, runpy, tempfile

try:
    from yari import sell_cfg  # 関西 tools/shin/yari.py
except ImportError:
    from shin_yari import sell_cfg  # 関東 scripts/shin_yari.py

# 12/17 夜 C-3：「12/12・13・19・20・24の5日だけ」の催しを、間の日にも「きょう開いている」と出していた → 飛び飛びの日を読んで、その日だけにする
_TS = None

HATSU_HI = "三が日" if __import__("datetime").datetime.now(__import__("datetime").timezone(__import__("datetime").timedelta(hours=9))).strftime("%Y%m%d%H") >= "2027010106" else "大晦日・三が日"


def jiki_sugi(x, today):
    """12/25 「2026年12月上旬」の店が、時期が過ぎても「予定」のままだった → 時期の終わりを過ぎたか"""
    m = re.search(r"(?:(\d{4})年)?(\d{1,2})月(上旬|中旬|下旬)?", x.get("fuzzy") or "")
    if not m: return False
    y, mo = int(m.group(1) or x["d"][:4]), int(m.group(2))
    return today > f"{y}-{mo:02d}-{ {'上旬': 10, '中旬': 20}.get(m.group(3), 31):02d}"


def _kw(x):
    """list.js と同じ：「これから」でも開く日（id の頭8けた）が日本時間のきょうより前なら「開いた」。日が未発表の店はそのまま"""
    import datetime as _d
    w = x.get("w")
    if w != "soon" or "日は未発表" in (x.get("d") or ""):
        return w
    s8 = str(x.get("dd") or x.get("id") or "")[:8]  # 12/22 開店日が変わった店はアドレスの日付（id）が古いまま → 本当の日は dd
    if not s8.isdigit():
        return w
    today = (_d.datetime.utcnow() + _d.timedelta(hours=9)).strftime("%Y%m%d")
    return "done" if s8 < today else w

def _tsuika():
    global _TS
    if _TS is None:
        _TS = {}
        for f in ('tools/yoru_tsuika.json', 'scripts/yoru_tsuika.json'):
            try:
                d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', f), encoding='utf-8'))
                for v in (d if isinstance(d, list) else [v for vs in d.values() if isinstance(vs, list) for v in vs]):
                    if isinstance(v, dict) and v.get('name'): _TS[re.sub(r'\s+', '', v['name'])] = v
            except Exception: pass
    return _TS
_DAYS = re.compile(r'((?:\d{1,2}/)?\d{1,2}(?:日)?(?:\s*[・、,]\s*(?:\d{1,2}/)?\d{1,2}(?:日)?){1,12})\s*(?:の\s*\d+\s*日)?\s*(?:だけ|のみ|限定)')
# 12/17 夜 C-23：土日祝だけ・月の決まった日だけ・休みの日がある催しを「きょう開いている」に出していた → 開催日の表（夜の【夜 開催日】・公式で確かめた物）で決める
_KD = None
HOLI = {'2026-11-03', '2026-11-23', '2027-01-01', '2027-01-11', '2027-02-11', '2027-02-23', '2027-03-21', '2027-03-22', '2027-04-29', '2027-05-03', '2027-05-04', '2027-05-05', '2027-07-19', '2027-08-11', '2027-09-20', '2027-09-23', '2027-10-11', '2027-11-03', '2027-11-23'}
def _kaisaibi():
    global _KD
    if _KD is None:
        try: _KD = {re.sub(r'\s+', '', k): v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kaisaibi.json'), encoding='utf-8')).items()}
        except Exception: _KD = {}
    return _KD
def kaisai(x, TD):
    """開催日の表にあれば TD に開いているか（True/False）。無ければ None"""
    r = _kaisaibi().get(re.sub(r'\s+', '', x.get('t', '')))
    if not r: return None
    if TD in set(r.get('yasumi') or []): return False
    for a, b in (r.get('yasumi_kikan') or []):
        if a <= TD <= b: return False
    if r.get('days'): return TD in set(r['days'])
    mo = (r.get('months') or {}).get(str(int(TD[5:7])))
    if mo is not None: return int(TD[8:]) in mo
    if r.get('dow'):
        w = datetime.date.fromisoformat(TD).weekday()
        if (r.get('from') or '') <= TD <= (r.get('to') or '9999'):
            return ('土' in r['dow'] and w == 5) or ('日' in r['dow'] and w == 6) or ('祝' in r['dow'] and TD in HOLI) or any(c in r['dow'] for c in '月火水木金'[w:w+1])
        return False
    return None

def shimari(t, _R={}):
    """いまから行ける用：開く時刻が分からなくても「〜17:00（最終入場 16:30）」と公式の欄にあれば最終入場の時刻を返す。
    曜日や日で変わると書いてある物（最終が2回以上・金曜・土曜など）は毎日同じと言えないので返さない"""
    if not _R:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.', 'odekake_more.json')
        for k, v in json.load(open(p, encoding='utf-8'))['rows'].items():
            if isinstance(v, dict): _R[re.sub(r'[\s\u200b\u2060]+', '', k)] = str(v.get('time') or '')
    s = _R.get(re.sub(r'[\s\u200b\u2060]+', '', t), '')
    m = re.match(r'(?:\d{1,2}:\d\d)?〜\d{1,2}:\d\d（最終入場 ?(\d{1,2}:\d\d)）(.*)', s)
    if not m or re.search(r'最終|[金土]曜?(?:は|日|\d)|夜間|延長|\d{1,2}:\d\d|カレンダー', m.group(2)): return None
    return m.group(1)

def tobi(x, TD):
    """飛び飛びの開催日が書いてあれば、TD（YYYY-MM-DD）がその日か。書いていなければ None"""
    k = kaisai(x, TD)
    if k is not None: return k
    # 夜の FAQ で「毎日開催？」「〜以降に出る日は？」の答えが日の並び＋だけ／のみ の時だけ（ショー・入場料・時間の FAQ は催し全体の日ではない）
    m = None
    for q, a in (_tsuika().get(re.sub(r'\s+', '', x.get('t', '')), {}).get('faq') or []):
        if re.search(r'毎日|開催|出る日|やっている|会える日|やる日', q) and not re.search(r'ショー|入場料|料金|階段|何時|点灯|時間', q):
            m = re.match(r'\s*(?:\d{4}年)?\s*(?:土日の|週末の)?\s*' + _DAYS.pattern, a)
            if m: break
    if not m: return None
    y, mo = int(TD[:4]), None; ds = set()
    for tok in re.split(r'[・、,]', m.group(1)):
        tok = tok.strip().rstrip('日')
        if '/' in tok: mo, d = map(int, tok.split('/'))
        elif mo: d = int(tok)
        else: return None
        if not (1 <= mo <= 12 and 1 <= d <= 31): return None
        yy = y + (1 if mo < int(TD[5:7]) - 6 else 0) - (1 if mo > int(TD[5:7]) + 6 else 0)
        ds.add(f'{yy:04d}-{mo:02d}-{d:02d}')
    return TD in ds if len(ds) >= 2 else None

PREFS = ['大阪', '京都', '兵庫', '奈良', '滋賀', '和歌山']
EMO = re.compile('[\U0001F000-\U0001FAFF☀-➿️⛩]+')
ODE_NAV = lambda cur: [dict(n, **({'cur': 1} if n['href'] == cur else {})) for n in [
    {'t': '開催中', 'ic': 'now', 'href': '/odekake'}, {'t': '今週末', 'ic': 'we', 'href': '/odekake?w=we'},
    {'t': 'いまから', 'ic': 'map', 'href': '/ima'}, {'t': '泊まり', 'ic': 'inn', 'href': '/tomari'}]]
KI = lambda rows: rows  # 季節が終わった行き先を外す（build.py が thema.menu を入れる）
THEMA = []  # 季節の行事ごとのまとめ（build.py が入れる）
ALSO = [['関西のおでかけ・イベント', '/odekake'], ['関西のイルミネーション', '/illumination'], ['関西の紅葉', '/koyo'],
        ['いまから行けるおでかけ', '/ima'], ['泊まりで行くおでかけ', '/tomari'], ['関西の初詣', '/hatsumode'], ['年末年始のごみ・役所', '/nenmatsu'], ['初売り・福袋2027', '/hatsuuri']]



# 11/27 owner「改善点ない？オシャレで素晴らしいUI/UX？」：同じ名前の店が同じ日に3店以上開く時（例：ピラティス5店）、一覧を埋めないよう1枚にまとめる。
def _kt_group(kt):
    import os as _o, collections as _c
    out, used = [], set()
    for i, a in enumerate(kt):
        if i in used: continue
        same = [j for j in range(i, len(kt)) if j not in used and kt[j]['w'] == a['w'] and kt[j]['d'] == a['d']
                and len(_o.path.commonprefix([a['t'], kt[j]['t']])) >= 8]
        if len(same) < 3:
            out.append(a); continue
        g = [kt[j] for j in same]; used.update(same)
        pre = _o.path.commonprefix([x['t'] for x in g]).rstrip(' ・　')
        rest = [x['t'][len(pre):].strip(' ・　') or x['p'] for x in g]
        m = dict(a); m['t'] = f"{pre}（{len(g)}店）"
        m['p'] = _c.Counter(x['p'] for x in g).most_common(1)[0][0]
        m['k'] = _c.Counter(x['k'] for x in g).most_common(1)[0][0]
        m['hk'] = f"同じ日に{len(g)}店：" + "・".join(f"{r}（{x['p']}）" for r, x in zip(rest, g))
        m['a'] = "・".join(sorted({x['p'] for x in g}, key=[x['p'] for x in g].index))
        m['rows'] = [(['場所', '・'.join(f"{r}（{x['p']}）" for r, x in zip(rest, g))] if r0[0] == '場所' else r0) for r0 in a.get('rows', [])]
        m.pop('im', None); m.pop('cr', None); m.pop('cu', None)
        out.append(m)
    return out

def build(write, URL, L, R, cfg, items, il, ky, fin, icons, norm, MAP=None):
    TD = datetime.date.today().isoformat()

    def ode(name, url, title, desc, page, its, cur):
        c = copy.deepcopy(cfg); c['desc'] = desc; c['nav'] = ODE_NAV(cur)
        c['menu']['items'] = [[t, u] + ([1] if u == cur else []) for t, u, *_ in c['menu']['items']]
        page.setdefault('also', [a for a in ALSO if a[1] != cur]); page['also'] = KI(page['also'])
        URL[name] = url
        write(name, title, c, {'items': its, 'icons': icons, 'page': page}, js='list')

    # ---------- 12/25 季節の行事ごとのまとめ（tools/shin/thema.py） ----------
    for nm_, url_, ti_, de_, pg_, its_ in THEMA:
        ode(nm_, url_, ti_, de_, pg_, its_, url_)
        for sm in ('sitemap.xml', 'sitemap-all.xml'):
            _p = os.path.join(L, sm)
            if os.path.exists(_p):
                _x = open(_p, encoding='utf-8').read()
                if f'{url_}<' not in _x: open(_p, 'w', encoding='utf-8').write(_x.replace('</urlset>', f'<url><loc>https://kansai.townnote.app{url_}</loc><lastmod>{TD}</lastmod></url>\n</urlset>', 1))
        print('まとめ', nm_, len(its_))

    # ---------- 初詣 ----------
    HC = runpy.run_path(os.path.join(R, 'tools/shin/hatsu_chips.py'))['chips']
    _mcl = runpy.run_path(os.path.join(R, 'tools/shin/nenmatsu.py'))['mclean']   # 12/11 夜：中のメモ（混雑時刻不明 など）を出さない
    rows = [[_mcl(c) for c in l.rstrip('\n').split('\t')] for l in open(os.path.join(R, 'tools/hatsumode/data.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    _hok = set(json.load(open(os.path.join(R, 'tools/shin/photo_ok.json'), encoding='utf-8')).get('kaijo', []))
    HV = {k: v for k, v in json.load(open(os.path.join(R, 'tools/new/venue_photos.json'), encoding='utf-8')).items() if isinstance(v, dict) and v.get('img') in _hok}
    hm = []
    for p, n, city, tm, tr, yr, url in rows:
        it = {'t': n, 'p': p, 'a': city, 'k': 'hatsu', 'u': url, 'ub': '公式の案内を見る', 'id': hashlib.sha1(n.encode()).hexdigest()[:6],
              'bg': '2027年の案内' if yr == '2027年' else ('昨年の案内' if yr == '昨年' else '例年の案内'), 'bgc': '' if yr == '2027年' else 'off',
              'rows': [['時間', tm]] + ([['車・混雑', tr]] if tr not in ('', '—') else []) + [['案内', ('2027年の案内' if yr == '2027年' else f'{yr}の案内（2027年の案内が出たら書き換えます）')]],
              'd': '大晦日〜三が日', 'mq': f'{n} {city}'}
        # 12/10 owner「分かりやすく・触りやすく」：公式の文から短い札と「条件でしぼる」を作る（hatsu_chips.py・関東と同じ）
        _cx = HC(tm, tr); _ks = [k for k, kk in (('yo', 'yo'), ('car', 'pk'), ('den', 'np'), ('den', 'kk'), ('den', 'dn')) if kk in [c[0] for c in _cx]]
        _ks = list(dict.fromkeys(_ks)); it['k'] = _ks[0] if _ks else 'hatsu'; it['ks'] = _ks; IMP = {'yo': 'yo', 'car': 'pk', 'den': 'dn'}; it['bgs'] = [[v, c] for c, v in _cx if c != IMP.get(it['k'])][:1]
        fin(it, n); it.pop('o', None)
        if not it.get('im'):  # 1/2 目で見た会場の写真が手元にあるのに、印の絵のままだった（橿原神宮・多賀大社など4か所）
            _vn = next((k for k in HV if n.startswith(k)), None)
            if _vn: it.update({'im': HV[_vn]['img'], 'cr': HV[_vn].get('cr', ''), 'cu': HV[_vn].get('page', '')})
        hm.append(it)
    # 11/27 月：神社ごとの1件ページ（/hatsumode/<id>）
    _nm0 = runpy.run_path(os.path.join(R, 'tools/shin/nenmatsu.py'))
    try: _dt0 = _nm0['details']('hatsumode', hm, '関西', 'TOWN NOTE', _nm0['machi_map'](os.path.join(L, 'machi')))
    except Exception as _e: print('初詣の1件ページは作らない', repr(_e)); _dt0 = []
    if _dt0:
        os.makedirs(os.path.join(L, 'shin', 'hatsumode'), exist_ok=True)
        for _pth, _u, _ti, _de, _d in _dt0:
            _c = copy.deepcopy(cfg); _c['desc'] = _de; _c['nav'] = [{'t': '一覧へ', 'ic': 'now', 'href': '/hatsumode'}]
            _c['foot'] = '各神社・お寺の公式の案内をもとにしています。出かける前に公式の案内をご確認ください。'
            URL[_pth] = _u; write(_pth, _ti, _c, _d, js='doc')
        for sm in ('sitemap.xml', 'sitemap-all.xml'):
            _p = os.path.join(L, sm)
            if os.path.exists(_p):
                _x = open(_p, encoding='utf-8').read()
                _add = ''.join(f'<url><loc>https://kansai.townnote.app{_u}</loc><lastmod>{TD}</lastmod></url>\n' for _pth, _u, *_r in _dt0 if f'{_u}<' not in _x)
                if _add: open(_p, 'w', encoding='utf-8').write(_x.replace('</urlset>', _add + '</urlset>', 1))
        print('hatsumode 1件ページ', len(_dt0))
    n27 = sum(1 for r in rows if r[5] == '2027年')
    ode('hatsumode', '/hatsumode', f'関西の初詣2027{"（終わりました）" if TD >= "2027-01-20" else ""}｜{HATSU_HI}の時間と交通規制（{len(hm)}か所）｜TOWN NOTE',
        f'関西6府県の初詣{len(hm)}か所の、大晦日と三が日の参拝時間・交通規制・駐車場を、各神社の公式ページからまとめました。',
        {'h1': '関西の初詣', 'sub': f'2027年・{HATSU_HI}・{len(hm)}か所', 'dl': f'2027年の案内が出た所 <b>{n27}</b>か所',
         'K': {'yo': ['夜通し参れる', '#4B4FC4'], 'car': ['車で行ける', '#1D7A46'], 'den': ['電車・バスで', '#1B5E8C'], 'hatsu': ['初詣', '#A23B3B', 1]}, 'cnt': 'か所', 'unit': '初詣',
         'note': ('2027年の三が日は終わりました。下の一覧は、その時の時間と交通規制の記録です。' if TD >= '2027-01-20' else '時間と交通規制は、各神社の公式ページの案内です。2027年の案内がまだの所は、昨年・例年の案内を載せ、出たら書き換えます。出かける前に公式で確かめてください。' + runpy.run_path(os.path.join(R, 'tools/shin/hatsu_chips.py'))['shuya'](os.path.join(R, 'tools/hatsumode/shuya.tsv')))}, hm, '/hatsumode')

    # ---------- 11/27 年末年始の2枚：/hatsuuri（おかいもの）・/nenmatsu（おでかけ）。中身は tools/shin/nenmatsu.py（関東と同じ） ----------
    _nm = runpy.run_path(os.path.join(R, 'tools/shin/nenmatsu.py'))
    # 12/5 owner「10も」：クリスマスプレゼントを年齢で（/present・中身は燈の data/present.json）
    try:
        for nm_, url_, ti_, de_, pg_, its_ in _nm['present'](os.environ.get('AKARI_DATA') and os.path.join(os.environ['AKARI_DATA'], 'present.json'), '関西', 'TOWN NOTE'):
            c = copy.deepcopy(cfg); c['desc'] = de_
            c['nav'] = [{'t': 'おかいもの', 'ic': 'yen', 'href': '/okaimono'}, {'t': 'プレゼント', 'ic': 'gift', 'href': '/present', 'cur': 1}, {'t': '初売り', 'ic': 'now', 'href': '/hatsuuri'}]
            c['menu'] = {'k': 'Shopping', 'items': [[pg_['h1'], '/present', 1]]}
            pg_['also'] = KI([['クリスマスケーキ予約の締切', '/cake'], ['クリスマスの催し', '/christmas'], ['初売り・福袋2027', '/hatsuuri'], ['バレンタインの催し', '/valentine'], ['日用品の値段くらべ', '/okaimono'], ['お得な物', '/otoku']])
            URL[nm_] = url_
            write(nm_, ti_, c, {'items': its_, 'icons': icons, 'page': pg_}, js='list')
            # 12/6 ryouhou ×「present が関西に無い」：サイトマップに足す（関東と同じ）
            for sm in ('sitemap.xml', 'sitemap-all.xml'):
                _p = os.path.join(L, sm)
                if os.path.exists(_p):
                    _x = open(_p, encoding='utf-8').read()
                    if f'{url_}<' not in _x: open(_p, 'w', encoding='utf-8').write(_x.replace('</urlset>', f'<url><loc>https://kansai.townnote.app{url_}</loc><lastmod>{TD}</lastmod></url>\n</urlset>', 1))
    except Exception as _e:
        print('present: 作らない', repr(_e))
    # 11/27 12月の2枚 /christmas・/toshikoshi も同じ作り（夜の行が5件そろうまでは作らない）
    for nm_, url_, ti_, de_, pg_, its_ in _nm['pages']('関西', 'TOWN NOTE', os.path.join(R, 'tools/nenmatsu/hatsuuri.tsv'), os.path.join(R, 'tools/nenmatsu/gomi.tsv')) + \
            _nm['pages2']('関西', 'TOWN NOTE', os.path.join(R, 'tools/nenmatsu/christmas.tsv'), os.path.join(R, 'tools/nenmatsu/toshikoshi.tsv')):
        for it in its_: fin(it, it['t']); it.pop('o', None)
        # 11/27 月：1件ずつのページ（/hatsuuri/<id> など）。一覧の行に「くわしいページ」（sp）が付く
        try:
            _dt = _nm['details'](nm_, its_, '関西', 'TOWN NOTE', _nm['machi_map'](os.path.join(L, 'machi')))
        except Exception as _e:
            print('年末年始の1件ページは作らない', repr(_e)); _dt = []
        if nm_ == 'hatsuuri':
            c = copy.deepcopy(cfg); c['desc'] = de_
            c['nav'] = [{'t': 'おかいもの', 'ic': 'yen', 'href': '/okaimono'}, {'t': '初売り', 'ic': 'now', 'href': '/hatsuuri', 'cur': 1}, {'t': '年末年始', 'ic': 'we', 'href': '/nenmatsu'}]
            c['menu'] = {'k': 'Shopping', 'items': [['初売り・福袋', '/hatsuuri', 1]]}
            pg_.setdefault('also', [['年末年始のごみ・役所', '/nenmatsu'], ['関西の初詣', '/hatsumode'], ['日用品の値段くらべ', '/okaimono'], ['お得な物', '/otoku']]); pg_['also'] = KI(pg_['also'])
            URL[nm_] = url_
            write(nm_, ti_, c, {'items': its_, 'icons': icons, 'page': pg_}, js='list')
        else:
            pg_.setdefault('also', {'christmas': [['クリスマスケーキ予約の締切', '/cake'], ['関西のイルミネーション', '/illumination'], ['除夜の鐘・年越し', '/toshikoshi'], ['関西のおでかけ・イベント', '/odekake']],
                                    'toshikoshi': [['関西の初詣', '/hatsumode'], ['年末年始のごみ・役所', '/nenmatsu'], ['クリスマスの催し', '/christmas']],
                                    'kawaru': [['関西の初詣', '/hatsumode'], ['年末年始のごみ・役所', '/nenmatsu'], ['関西のおでかけ・イベント', '/odekake']],
                                    'cake': [['クリスマスの催し', '/christmas'], ['クリスマスプレゼント', '/present'], ['関西のイルミネーション', '/illumination']]}.get(nm_,
                                   [['初売り・福袋2027', '/hatsuuri'], ['関西の初詣', '/hatsumode'], ['関西のおでかけ・イベント', '/odekake']]))
            ode(nm_, url_, ti_, de_, pg_, its_, url_)
        if _dt:
            os.makedirs(os.path.join(L, 'shin', nm_), exist_ok=True)
            for _pth, _u, _ti, _de, _d in _dt:
                _c = copy.deepcopy(cfg); _c['desc'] = _de
                _c['nav'] = [{'t': '一覧へ', 'ic': 'now', 'href': '/' + nm_}]
                _c['menu'] = {'k': 'Shopping' if nm_ == 'hatsuuri' else 'Odekake', 'items': [[x[0], x[1]] for x in cfg['menu']['items']] if nm_ != 'hatsuuri' else [['初売り・福袋', '/hatsuuri', 1]]}
                _c['foot'] = '各市区・各店・各主催の公式の案内をもとにしています。出かける前・出す前に公式の案内をご確認ください。'
                URL[_pth] = _u
                write(_pth, _ti, _c, _d, js='doc')
            print(nm_, '1件ページ', len(_dt))
            # 12/15 店名を直すと番号（名前から作る）が変わり、古い番号のページが残って公開の ng で止まった（関東4枚・関西2枚）→ 表に無い番号の古いページを消す（半分以上が残る時だけ）
            _keep = {os.path.basename(_x[0]).replace('.html', '') for _x in _dt}
            _dir = os.path.join(L, 'shin', nm_)
            _old = [f for f in os.listdir(_dir) if f.endswith('.html') and f[:-5] not in _keep]
            if len(_keep) >= len(_old) * 2:
                for f in _old: os.remove(os.path.join(_dir, f))
                if _old: print(nm_, '古い1件ページを消した', len(_old))
        # サイトマップに無ければ足す（kaiten と同じ）。1件ページも
        for sm in ('sitemap.xml', 'sitemap-all.xml'):
            _p = os.path.join(L, sm)
            if os.path.exists(_p) and _dt:
                _x = open(_p, encoding='utf-8').read()
                _add = ''.join(f'<url><loc>https://kansai.townnote.app{_u}</loc><lastmod>{TD}</lastmod></url>\n' for _pth, _u, *_r in _dt if f'{_u}<' not in _x)
                if _add: open(_p, 'w', encoding='utf-8').write(_x.replace('</urlset>', _add + '</urlset>', 1))
        for sm in ('sitemap.xml', 'sitemap-all.xml'):
            _p = os.path.join(L, sm)
            if os.path.exists(_p):
                _x = open(_p, encoding='utf-8').read()
                if f'/{nm_}<' not in _x:
                    open(_p, 'w', encoding='utf-8').write(_x.replace('</urlset>', f'<url><loc>https://kansai.townnote.app/{nm_}</loc><lastmod>{TD}</lastmod></url>\n</urlset>', 1))

    # ---------- 泊まり（遠いおでかけ＋近くの評価の高い宿3軒） ----------
    yado = json.load(open(os.path.join(L, 'kansai-yado.json'), encoding='utf-8'))
    Y = {re.sub(r'\s+', '', k): v for k, v in yado.items() if v}
    tm, seen = [], set()
    for src in (items, il, ky):
        for x in src:
            k = re.sub(r'\s+', '', x['t'])
            if k not in Y or k in seen or x['e'] < TD: continue
            seen.add(k)
            hs = []
            for h in sorted(Y[k][:3], key=lambda h: h.get('km', 99)):
                nm = re.sub(r'\s*(<[^<>]*>|\^)\s*$', '', h.get('n', '')).strip()
                meta = '・'.join(v for v in [(f"★{h['r']:.2f}".rstrip('0').rstrip('.') + (f"（口コミ{h['rc']:,}件）" if h.get('rc') else '')) if h.get('r') else '',
                                             'すぐそば' if h.get('km', 9) < 0.1 else f"ここから{h['km']}km"] if v)
                hs.append([nm, h['u'], meta, f"{int(h['min']):,}円〜" if h.get('min') else ''])
            it = dict(x); it['links'] = hs; it['lh'] = '近くの宿（評価の高い順から3軒・近い順）'
            it['lnote'] = '宿は楽天トラベルの評価3.5以上・口コミ10件以上。値段は1泊の最安の目安で、日や人数で変わります。宿のリンクは広告（PR）です。'
            it['hk'] = f'近くの宿 {len(hs)}軒・' + (hs[0][3] if hs and hs[0][3] else '')
            it['hk'] = it['hk'].rstrip('・')
            tm.append(it)  # 11/25 1件ページへのリンク（o）も残す（関東と同じ。前は外していて、泊まりから1件ページへ行けなかった）
    nin = sum(len(x['links']) for x in tm)
    ode('tomari', '/tomari', '泊まりで行く関西のおでかけ｜近くの評価の高い宿つき｜TOWN NOTE',
        f'関西の少し遠いおでかけ{len(tm)}か所と、近くの評価の高い宿をまとめました。宿は楽天トラベルの評価と口コミの数から選んでいます。',
        {'h1': '泊まりで行くおでかけ', 'sub': f'少し遠いおでかけ {len(tm)}か所と、近くの宿 {nin}軒', 'K': cfg_kinds(items, icons), 'cnt': 'か所', 'unit': '宿つき',
         'note': '梅田・なんば・京都駅・三宮から20km以上はなれた、泊まりで行きたいおでかけです。押すと近くの宿が3軒出ます。'}, tm, '/tomari')

    # ---------- いまから行ける（いる場所から近い順・きょう開いている所） ----------
    im, seen = [], set()
    for src in (items, il, ky):
        for x in src:
            if not x.get('xy') or x['s'] > TD or x['e'] < TD: continue
            if tobi(x, TD) is False: continue
            if (_kaisaibi().get(re.sub(r'\s+', '', x.get('t', ''))) or {}).get('ima') is False: continue  # 完全予約制など「いまから」行けない
            k = norm(x['t'])
            # 12/16 夜の UI/UX：ENLIGHTENMENT JAPAN が名前違いで2件（公式URL・会期が同じ）→ 公式URL＋会期でも同じ催しとみなす
            k2 = (x.get('u') or '', x['s'], x['e'])
            if k in seen or (k2[0] and k2 in seen): continue
            seen.add(k); seen.add(k2)
            it = dict(x); it['ll'] = [round(36 - x['xy'][1] / 100, 4), round(x['xy'][0] / 82.2 + 134, 4)]
            _tm = (datetime.date.fromisoformat(TD) + datetime.timedelta(days=1)).isoformat()
            if tobi(x, _tm) is False: it['no'] = [_tm]  # 12/22 21時からは「あした開いている所」になる → あした休みの所を list.js が外す
            c = shimari(x['t'])
            if c and not it.get('h'): it['c'] = c
            im.append(it)
    ode('ima', '/ima', 'いまから行ける関西のおでかけ｜近い順・きょう開いている所｜TOWN NOTE',
        'いる場所といまの時刻から、きょう開いている関西のおでかけを近い順に並べます。30分・1時間・1時間半で行ける所がすぐ分かります。',
        {'h1': 'いまから行けるおでかけ', 'sub': 'きょう開いている所を、近い順に', 'near': 1, 'K': cfg_kinds(items, icons), 'cnt': 'か所', 'seg': False,
         'none': 'この時間で行ける所は見つかりませんでした。「1時間半」「すべて」でもう少し遠くまで探せます。',
         'note': 'かかる時間は直線距離から出した目安です（電車と歩きを合わせたおおよその時間）。本当の行き方は「行き方」から Google マップで。開いている時間は出かける前に公式で確かめてください。'}, im, '/ima')

    # ---------- 開店・閉店（tools/kaiten/build.py の決まりをそのまま使う：ジャンル・初出店・場所の写真） ----------
    tmp = tempfile.mkdtemp()
    os.environ['KAITEN_OUT'] = os.path.join(tmp, 'k.html'); os.environ['KAITEN_SP_DIR'] = tempfile.mkdtemp()
    import sys as _s
    av = _s.argv; _s.argv = [av[0]]
    try:
        K = runpy.run_path(os.path.join(R, 'tools/kaiten/build.py'))
    finally:
        _s.argv = av; os.environ.pop('KAITEN_OUT'); os.environ.pop('KAITEN_SP_DIR')
    sp = {K['slug'](x) for x in K['SP']}
    GC = {'カフェ': '#8A5A3B', 'パン・スイーツ': '#C2557A', 'ごはん': '#C0532B', 'スーパー・コンビニ': '#2E8B6E', 'ドラッグ・薬': '#2F7D9A', '服・雑貨': '#5B4B8A',
          '美容・からだ': '#B7862A', '遊び・体験': '#3B5BA5', '車・家電': '#4F6681', '施設': '#6F8C68', 'その他': '#6E6E73'}
    _op = os.path.join(R, 'tools/kaiten/ogp.json')
    OGP = json.load(open(_op, encoding='utf-8')) if os.path.exists(_op) else {}
    # 12/6 PC で見たら「店舗検索」の文字だけの絵（サイト共通の絵）が開店の写真に出ていた → サイト全体で使い回しの絵（ogp.png・shop.jpg・logo など）や、2店以上で同じ絵は使わない
    import collections as _co; _ogc = _co.Counter(v.get('img') for v in OGP.values() if isinstance(v, dict) and v.get('img'))
    OGP = {k: v for k, v in OGP.items() if isinstance(v, dict) and v.get('img') and _ogc[v['img']] < 2 and not re.search(r'/(common|shared|share|icon|logo)[^/]*/|/(shop|logo|default|noimage|no_image|ogp_comimg)[^/]*\.(png|jpe?g|webp|gif)(\?|$)', v['img'], re.I)}
    def _intro(d, n):
        import unicodedata as _u
        # 12/28 「【暮らしのエッセンス】をコンセプトに」のように後ろが助詞なら、かっこの中の言葉を残す
        d = re.sub(r'【[^】]{0,40}】|\[[^\]]{0,40}\]', '', re.sub(r'【([^】]*)】(?=[にのをがはでへ][^ぁ-ん])|【([^】]*)】(?=をコンセプト)', lambda m: m.group(1) or m.group(2), _u.normalize('NFKC', d or ''))).strip()
        d = re.sub(r'^.{0,80}?のプレスリリース[（(][^）)]{0,40}[）)]\s*', '', d)  # PR TIMES の「〇〇のプレスリリース（日時）」
        d = re.sub(r'^[^。]{0,160}?(株式会社|有限会社|合同会社|グループ|ホールディングス)[^。]{0,160}?は、', '', d)
        if len(d) < 20 or re.search(r'(?i)not found|404|ページが見つかりません|お探しのページ|ページは存在しません|エラーが発生|javascript|cookie|アクセスが集中|ログインしてください|ブラウザ', d): return ''  # 12/5 読み取り失敗の文は出さない
        # 12/25 発表元が求人のページの時、「アルバイト募集システムを停止」が店の紹介に出る（関東と同じ決まり）
        d = ''.join(z for z in re.split(r'(?<=[。！!])', d) if not re.search(r'求人|スタッフ(大)?募集|アルバイト|採用情報|一緒に働|システムメンテナンス|ご不便を?おかけ|ご迷惑を?おかけ|ご応募', z))
        if len(d) < 20: return ''
        out = ''
        for z in re.split(r'(?<=[。！!])', d):
            if len(out) + len(z) > 110: break
            out += z
        return (out or d[:100].rstrip('、 ') + '…').strip()
    kt = []
    for x in sorted(K['live'], key=lambda x: x['d']):
        b = K['bucket'](x); g, _ = K['genre'](x); h = K['hatsu'](x); v = K['vphoto'](x); d = datetime.date.fromisoformat(x['d'])
        lab = {'open': '開店', 'pop': '期間限定', 'close': '閉店'}[x['k']]
        it = {'t': x['n'], 'p': x['p'], 'a': x.get('pl') or '', 'k': g, 'w': b, 'u': x['u'], 'ub': '公式の発表を見る', 'id': K['slug'](x),
              'd': f"{d.month}/{d.day}（{'月火水木金土日'[d.weekday()]}）{lab}", 'hk': K['ptc'](x),
              'bg': (h or lab) if b != 'close' else '閉店', 'bgc': 'off' if b == 'close' else ('pop' if not h else ''),
              'rows': [r for r in [['日', f"{d.month}月{d.day}日（{'月火水木金土日'[d.weekday()]}）{lab}" + (f"〜{x['end']}" if x.get('end') else '')], ['場所', x.get('pl') or x['p']], ['時間', x.get('tm') or '']] if r[1]],
              'mq': (x.get('pl') or '') + ' ' + x['n'], 'big': ('あと' + str((d - datetime.date.today()).days) + '日で' + lab if d.isoformat() > TD else ('きょう' + lab if d.isoformat() == TD else ''))}
        if it['id'] in sp: it['sp'] = '/kaiten/' + it['id']
        if it['id'][:8] != d.strftime('%Y%m%d'): it['dd'] = d.strftime('%Y%m%d')  # 12/22 開店日が変わった店はアドレスの日付（id）が古いまま → 本当の日は dd
        # 11/23 夜の見回り：日がまだ発表されていない店（fuzzy＝「2027年3月」）が日付の欄で 3/1 になっていた → 「3月予定（日は未発表）」と書く。期間限定の終わりも「〜12/13」の形に
        if x.get("fuzzy"):
            fz = x["fuzzy"]; _sg = jiki_sugi(x, TD); it["d"] = re.sub(r"^\d{4}年", "", fz) + ("の予定だった店（開いた日は未発表）・" if _sg else "予定（日は未発表）・") + lab; it["big"] = ""
            it["rows"] = [r for r in [["日", fz + ("の予定でした（開いた日は発表されていません）" if _sg else "予定（日はまだ発表されていません）")], ["場所", x.get("pl") or x["p"]], ["時間", x.get("tm") or ""]] if r[1]]
        elif x.get("end"):
            _e = datetime.date.fromisoformat(x["end"]); it["rows"][0][1] = it["rows"][0][1].replace("〜" + x["end"], f"〜{_e.month}月{_e.day}日")
        if v: it.update({'im': v['img'], 'cr': v['cr'], 'cu': v.get('page', '')})
        # 12/4 owner「写真少なすぎ・紹介する気ある？一つ一つ」：公式の発表の絵と紹介文（tools/kaiten/ogp.py が集める）。場所の写真より店そのものの絵を先に
        og = OGP.get(x['u']) or {}
        if og.get('img'):
            it.update({'im': og['img'], 'cr': '画像：' + og.get('site', '発表元') + '（公式の発表より）', 'cu': x['u']}); it.pop('th', None)
        intro = _intro(og.get('desc', ''), x['n'])
        if it.get('dd') and re.search(r'\d月\d+日', intro) and f'{d.month}月{d.day}日' not in intro: intro = ''  # 12/22 変わる前の日付の発表文（みつぼしや 12月23日オープン）は出さない
        if intro and len(it.get('hk') or '') < 40 and not (K['shosai'](x['n'], x.get('d', ''), x) or {}).get('what'): it['hk'] = intro
        kt.append(it)
    # 12/4 同じ日・同じ店名（公式と PR TIMES の両方から入った物）は1つに。画面（list.js）だけで消していたので、上の件数・タブ・下の一覧の数が合わなかった
    def _nm(t):
        import unicodedata as _u
        return re.sub(r'店$', '', re.sub(r'[\s・]', '', _u.normalize('NFKC', str(t or '')))).lower()
    _seen, _out = {}, []
    for _x in kt:
        _k = (str(_x.get('dd') or _x.get('id', ''))[:8], _x['w'], _nm(_x['t']))
        _o = _seen.get(_k)
        if not _o: _seen[_k] = _x; _out.append(_x); continue
        if not _o.get('im') and _x.get('im'): _o.update({k: _x[k] for k in ('im', 'cr', 'cu', 'th') if k in _x})
        if len(_x.get('hk') or '') > len(_o.get('hk') or '') and not str(_x.get('hk')).startswith('同じ日に'): _o['hk'] = _x['hk']
    kt = _out
    kt = _kt_group(kt)
    kt.reverse()
    cn = {k: sum(1 for x in kt if _kw(x) == k) for k in ('soon', 'done', 'close')}  # 12/20 手本：ホームの板「これから55」とページ「これから54」＝過ぎた店をページと同じに数え直す
    gk = {g: [g, GC.get(g, '#6E6E73')] for g in GC if any(x['k'] == g for x in kt)}
    c = copy.deepcopy(cfg)
    c['nav'] = [{'t': 'これから', 'ic': 'now', 'a': 'w=soon'}, {'t': '開いた', 'ic': 'we', 'a': 'w=done'}, {'t': '閉まる', 'ic': 'down', 'a': 'w=close'}, {'t': '保存', 'ic': 'star', 'a': 'fav'}]
    c['menu'] = {'k': 'New Shops', 'items': [['関西の開店・閉店', '/kaiten', 1]]}
    c['foot'] = '各社の公式の発表（プレスリリース・お店のお知らせ）から集めています。写真はお店の入る建物・場所の写真で、撮影者を各ページに書いています（ウィキメディア・コモンズ ほか）。'
    c['desc'] = f'関西6府県の新しいお店・閉まるお店を、各社の公式の発表から毎日集めています。これから{cn["soon"]}件・開いた{cn["done"]}件・閉まる{cn["close"]}件。'
    URL['kaiten'] = '/kaiten'
    write('kaiten', f'関西の開店・閉店ニュース｜新しいお店・閉まるお店を公式の発表で｜TOWN NOTE', c,
          {'items': kt, 'icons': icons, 'page': {'h1': '関西の開店・閉店', 'sub': '新しいお店・閉まるお店を、公式の発表で', 'view': 'list', 'K': gk, 'fav': 1, 'id': 'kaiten',
                                                 'dl': f'毎日更新・<b>{len(kt)}</b>件', 'tabs': [['soon', f'これから {cn["soon"]}', 'w', 'soon'], ['done', f'開いた {cn["done"]}', 'w', 'done'], ['close', f'閉まる {cn["close"]}', 'w', 'close']],
                                                 'also': [['あの工事、何ができる？', '/kaiten/kouji']]}}, js='list')

    # 12/5 今週オープンのお店（きょうから7日・週ごとの1ページ）：「今週 オープン 大阪」で探す人へ。3店より少ない週は作らない
    try:
        _t0 = datetime.date.today(); _t1 = _t0 + datetime.timedelta(days=6)
        kw = [x for x in kt if x['w'] == 'soon' and re.match(r'\d{8}', str(x.get('id', ''))) and _t0.strftime('%Y%m%d') <= str(x.get('dd') or x['id'])[:8] <= _t1.strftime('%Y%m%d')]
        kw.sort(key=lambda x: str(x.get('dd') or x['id'])[:8])
        if len(kw) >= 3:
            _r = f"{_t0.month}/{_t0.day}〜{_t1.month}/{_t1.day}"
            c = copy.deepcopy(cfg)
            c['nav'] = [{'t': '開店閉店', 'ic': 'now', 'href': '/kaiten'}, {'t': '今週', 'ic': 'we', 'href': '/kaiten-week', 'cur': 1}]
            c['menu'] = {'k': 'New Shops', 'items': [['関西の開店・閉店', '/kaiten'], ['今週オープンのお店', '/kaiten-week', 1]]}
            c['desc'] = f'関西6府県で今週（{_r}）オープンするお店{len(kw)}店を、日付順に。各社の公式の発表から毎日集めています。'
            URL['kaiten-week'] = '/kaiten-week'
            write('kaiten-week', f'今週オープンのお店（{_r}）｜関西の新しいお店{len(kw)}店｜TOWN NOTE', c,
                  {'items': kw, 'icons': icons, 'page': {'h1': '今週オープンのお店', 'sub': f'関西・{_r}・{len(kw)}店', 'view': 'list', 'K': gk, 'fav': 1, 'id': 'kaiten-week',
                                                         'dl': '毎日更新', 'also': [['関西の開店・閉店（すべて）', '/kaiten']]}}, js='list')
            # 12/6 /kaiten-week が作られているのにサイトマップにもトップにも無く、どこからも HTML でたどれなかった
            for sm in ('sitemap.xml', 'sitemap-all.xml'):
                _p = os.path.join(L, sm)
                if os.path.exists(_p):
                    _x = open(_p, encoding='utf-8').read()
                    if '/kaiten-week<' not in _x: open(_p, 'w', encoding='utf-8').write(_x.replace('</urlset>', f'<url><loc>https://kansai.townnote.app/kaiten-week</loc><lastmod>{TD}</lastmod></url>\n</urlset>', 1))
    except Exception as _e:
        print('kaiten-week: 作らない', repr(_e))

    # ---------- まちランキング ----------
    rk = json.load(open(os.path.join(R, 'tools/ranking/data.json'), encoding='utf-8'))['items']
    towns = json.load(open(os.path.join(L, 'assets', 'towns.json'), encoding='utf-8'))
    towns = towns.get('towns', towns) if isinstance(towns, dict) else towns
    NAME = sorted(((t['n'], t['id']) for t in towns), key=lambda x: -len(x[0]))
    KIND = [('eki', '駅', '#3B5BA5', r'駅'), ('ie', '家と土地', '#C0532B', r'住宅地|商業地|地価|売れた|基準地'), ('hito', '人口', '#2E8B6E', r'人口|割合'), ('hoka', 'そのほか', '#6E6E73', r'.')]
    import sys; sys.path.insert(0, os.path.join(R, 'tools/ranking'))
    from eki_ie import chikaku, toshi
    rl = []
    for it0 in sorted(rk, key=lambda x: (x['day'], int((re.search(r'No\.(\d+)', x['text']) or [0, 0])[1])), reverse=True):
        first = it0['text'].split('\n')[0]
        title = EMO.sub('', first).strip().strip('【】').replace('｜', '　')
        no = (re.search(r'No\.(\d+)', first) or [None, ''])[1]
        title = re.sub(r'^関西まちランキング\s*No\.\d+\s*', '', title).strip() or title
        k = KIND[1] if re.search(r'住宅地|商業地', first) else next(k for k in KIND if re.search(k[3], first + ('駅' if '🚃' in first else '') + it0['text'][:200]))   # 12/31 題が土地の値段の2本が「駅」に入っていた
        body = '\n'.join(EMO.sub('', l).rstrip().replace('✦ ', '■ ').replace('⊹ ', '・').replace('✧ ', '※ ').replace('◎ ', '') for l in it0['text'].split('\n')[1:]).strip()
        body = re.sub(r'\n{3,}', '\n\n', body)
        t, seen2 = it0['text'], []
        for n, i in NAME:
            if n in t and i not in [s[1] for s in seen2]: seen2.append((n, i)); t = t.replace(n, '')
        title, body = toshi(title, it0['day']), toshi(body, it0['day'])
        d = datetime.date.fromisoformat(it0['day'])
        p = next((p for p in PREFS if p in first), '関西')
        ek = chikaku(it0['text'], p, towns) if k[0] == 'eki' else []
        rl.append({'t': title, 'p': p, 'k': k[0], 'd': (f'No.{no}・' if no else '') + f'{d.month}/{d.day}', 'body': body, 'u': (re.search(r'https?://[^\s　）」]+', it0.get('src') or '') or [''])[0], 'ub': '出どころの公式ページ', 'nomap': 1,   # 12/31 資料の名前まじりの6本で、押しても開かなかった
                   'id': it0['day'] + '-' + hashlib.sha1(first.encode()).hexdigest()[:4],
                   'links': ek or [[n, '/machi/' + i, 'この街の家と土地の値段', ''] for n, i in seen2[:6]], 'lh': '駅の近くの土地の値段' if ek else '出てくる街のくわしいページ', 'lnote': '', **({'eki': 1} if ek else {})})
    c = copy.deepcopy(cfg)
    c['nav'] = [{'t': '街をさがす', 'ic': 'find', 'href': '/fudosan-list'}, {'t': 'ランキング', 'ic': 'rank', 'a': 'top', 'cur': 1}, {'t': '売りたい', 'ic': 'sell', 'href': '/uru'}, {'t': 'いくら？', 'ic': 'yen', 'href': '/ikura'}]
    c['menu'] = {'k': 'Home & Land', 'items': [['家と土地の相場', '/fudosan-list'], ['まちランキング', '/ranking', 1], ['家を売る前に', '/uru'], ['いくらで売れる？', '/ikura'], ['実家・空き家', '/jikka/'], ['地価ランキング', '/chika-kansai']]}
    c['foot'] = '数字はどれも国・府県・鉄道会社などの公式の発表です。街の平均で、1軒ずつの値段ではありません。'
    c['desc'] = f'関西の街を、駅の乗る人の数・地価・人口など公式の数字で順位にしました（{len(rl)}本）。'
    c['sell'] = sell_cfg(0)
    URL['ranking'] = '/ranking'
    write('ranking', f'関西まちランキング｜駅・地価・人口の順位を公式の数字で（{len(rl)}本）｜TOWN NOTE', c,
          {'items': rl, 'page': {'h1': '関西まちランキング', 'sub': f'駅・地価・人口の順位を、公式の数字で・{len(rl)}本', 'view': 'list', 'cnt': '本',
                                 'K': {k[0]: [k[1], k[2]] for k in KIND if any(x['k'] == k[0] for x in rl)},
                                 'note': '数字は国土交通省・各府県・鉄道会社などの公式の発表です。押すと順位の全部と、出どころの公式ページが出ます。'}}, js='list')

    global COVER
    def COVER():
        # ---------- 表紙（/）：ie・kau を作った後に build.py の最後から呼ぶ ----------
        def dj(name):
            t = open(os.path.join(L, 'shin', name + '.html'), encoding='utf-8').read()
            return json.loads(html.unescape(re.search(r'id="d" type="application/json">(.*?)</script>', t, re.S).group(1)).replace('<\\/', '</'))
        now = [x for x in items if x['s'] <= TD <= x['e'] and tobi(x, TD) is not False]
        pc = {p: sum(1 for x in now if x['p'] == p) for p in PREFS}
        ph = [x for x in sorted(now, key=lambda x: ((1 if (x.get('k') == 'light' and not x.get('nt')) or (x.get('k') == 'koyo' and not x.get('wm')) else 0), -(x.get('vb') or 0) // 6, x['e'])) if x.get('im') and not (x.get('k') == 'koyo' and not '09-01' <= TD[5:] <= '12-15')]  # 12/26 冬の「いま見頃」に紅葉を出さない　# 11/21 表紙の顔：中身に合う・きれいな写真を先に
        top, used = [], set()
        while len(top) < 8 and ph:
            for p in PREFS:
                c_ = next((x for x in ph if x['p'] == p and x['t'] not in used), None)
                if c_ and len(top) < 8: top.append({k: c_[k] for k in ('t', 'p', 'e', 'im', 'th', 'o') if k in c_}); used.add(c_['t'])
            if all(x['t'] in used for x in ph): break
        ie = dj('ie'); kau = dj('kau')
        go = [{'t': '関西のおでかけ・イベント', 's': '開催中・今週末・まもなく終わる', 'n': str(len(now)), 'nu': '開催中', 'u': '/odekake', 'ic': 'now'},
              {'t': '家と土地の相場', 's': f"{len(ie['towns'])}の街の売れた値段と地価", 'n': str(len(ie['towns'])), 'nu': '街', 'u': '/fudosan-list', 'ic': 'find'},
              {'t': '日用品の値段くらべ', 's': '楽天・Yahoo!・Amazon を1つの画面で', 'n': str(len(kau['cats'])), 'nu': '種類', 'u': '/okaimono', 'ic': 'yen'},
              {'t': '開店・閉店', 's': '新しいお店・閉まるお店', 'n': str(cn['soon']), 'nu': 'これから開く', 'u': '/kaiten', 'ic': 'buy'}]
        more = [['関西のイルミネーション', '/illumination'], ['関西の紅葉', '/koyo'], ['いまから行けるおでかけ', '/ima'], ['泊まりで行くおでかけ', '/tomari'],
                ['関西の初詣', '/hatsumode'], ['関西まちランキング', '/ranking'], ['実家・空き家', '/jikka/'], ['ふるさと納税', '/furusato']]
        c = copy.deepcopy(cfg)
        c['nav'] = [{'t': 'おでかけ', 'ic': 'now', 'href': '/odekake'}, {'t': '家と土地', 'ic': 'find', 'href': '/fudosan-list'}, {'t': 'おかいもの', 'ic': 'yen', 'href': '/okaimono'}, {'t': '地図', 'ic': 'map', 'a': 'map'}]
        c['menu'] = {'k': 'Town Note', 'items': [['トップ', '/', 1], ['おでかけ', '/odekake'], ['家と土地', '/fudosan-list'], ['おかいもの', '/okaimono'], ['開店・閉店', '/kaiten']], 'rel': []}
        c['foot'] = 'おでかけの券・宿と、おかいものリストのリンクには広告（PR）があります。'
        c['desc'] = '関西の不動産屋が、街を調べて見つけたことをまとめています。開催中のおでかけ・イベント、205の街の家と土地の値段、日用品の値段くらべ、開店・閉店を、公式の発表と数字で。'
        URL['cover'] = '/'
        URL['cover1'] = URL['cover2'] = '/'  # 12/6 AdSense 審査：表紙の写し（/shin/cover1・cover2）が自分を正のページにしていた→表紙へ
        write('cover1', 'TOWN NOTE（タウンノート）｜関西のおでかけと、家と土地の値段（前の表紙）', c,
              {'pc': pc, 'top': top, 'go': go, 'more': more, 'map': MAP,
               'sns': [['Instagram', 'https://www.instagram.com/fudousan_ai_si/'], ['Threads', 'https://www.threads.com/@fudousan_ai_si'], ['X', 'https://x.com/fudosan_ai_si']]}, js='cover')
        # 11/19 23:16 owner「表紙ほぼおでかけじゃん」「地図も変」「全然お洒落でもAppleっぽくもない」→ apple.com の表紙の形：
        # 分野ごとに同じ大きさの面（見出し・1行・ボタン2つ・大きい絵）を縦に並べる。地図は表紙に置かない（おでかけのページにある）。
        def pick_ph(f, n):
            r, u = [], set()
            RK = {'koyo': 0, 'flower': 1, 'spot': 2, 'animal': 3, 'play': 4}
            for x in sorted(now, key=lambda x: (RK.get(x.get('k'), 9), (1 if (x.get('k') == 'light' and not x.get('nt')) or (x.get('k') == 'koyo' and not x.get('wm')) else 0), -(x.get('vb') or 0) // 6, x['e'])):  # 11/21 きれいな写真を先に（6点ごとの段・同じ段は終わりが近い順）
                if x.get('im') and f(x) and x['im'] not in u: r.append({k: x[k] for k in ('t', 'p', 'e', 'im', 'th', 'o') if k in x}); u.add(x['im'])
                if len(r) >= n: break
            return r
        tw = sorted([t_ for t_ in ie['towns'] if t_.get('r8') is not None], key=lambda t_: -t_['r8'])[:3]
        KS = {c_['k']: c_ for c_ in kau['cats']}
        ks = [{'k': k, 'nm': KS[k]['nm'], 'unit': KS[k]['unit'], 'u': KS[k]['o'][0]['u'], 'ic': kau['ic'].get(k, ''), 'img': KS[k]['o'][0].get('img', '')} for k in ('rice', 'water', 'tissue') if k in KS and KS[k].get('o')]  # 12/4 表紙の扉に品物の写真
        if len(ks) < 3: ks = [{'k': c_['k'], 'nm': c_['nm'], 'unit': c_['unit'], 'u': c_['o'][0]['u'], 'ic': kau['ic'].get(c_['k'], ''), 'img': c_['o'][0].get('img', '')} for c_ in kau['cats'][:3] if c_.get('o')]
        ka = next(({k: x[k] for k in ('t', 'a', 'd', 'im', 'big', 'sp', 'p') if k in x} for x in reversed(kt) if x['w'] == 'soon' and x.get('im')), None)
        c2 = copy.deepcopy(c)
        c2['nav'] = [{'t': 'おでかけ', 'ic': 'now', 'href': '/odekake'}, {'t': '家と土地', 'ic': 'find', 'href': '/fudosan-list'}, {'t': 'おかいもの', 'ic': 'yen', 'href': '/okaimono'}, {'t': '開店閉店', 'ic': 'buy', 'href': '/kaiten'}]
        c2['menu'] = {'k': 'Town Note', 'items': [['トップ', '/', 1], ['おでかけ', '/odekake'], ['家と土地', '/fudosan-list'], ['おかいもの', '/okaimono'], ['開店・閉店', '/kaiten']], 'rel': []}
        # 12/2 表紙の「◯件 開催中」がおでかけのページ（イルミ・紅葉も入った一覧）の「いま開催中」と違った（70と132）→おでかけのページと同じ数え方に
        try: n_od = sum(1 for x in dj('odekake')['items'] if x['s'] <= TD <= x['e'])
        except Exception: n_od = len(now)
        D2 = {'od': {'n': n_od, 'ph': pick_ph(lambda x: True, 5)},
               'ie': {'n': len(ie['towns']), 'tw': [{'n': t_['n'], 'r': t_['r8'], 'id': t_['id']} for t_ in tw]},
               'kau': {'n': len(kau['cats']), 'ks': ks},
               'kai': {'n': cn['soon'], 'x': ka, 'l': (lambda L, S=set(): [y for y in L if not (y['im'] in S or S.add(y['im']))][:6])([{k: x[k] for k in ('t', 'd', 'im', 'sp', 'p', 'big') if k in x} for x in reversed(kt) if x['w'] == 'soon' and x.get('im') and x.get('sp') and (not ka or x.get('sp') != ka.get('sp'))])},  # 12/4 競合くらべ：表紙に「もうすぐ開くお店」の写真6つ
               'ko': None if not '09-01' <= TD[5:] <= '12-15' else (pick_ph(lambda x: x.get('k') == 'koyo' and x.get('im') not in {q['im'] for q in pick_ph(lambda x: True, 5)}, 1) or pick_ph(lambda x: x.get('k') == 'koyo', 1) or [None])[0],
               'ft': [['おでかけ', [['関西のおでかけ', '/odekake'], ['イルミネーション', '/illumination'], ['紅葉', '/koyo'], ['いまから行ける', '/ima'], ['泊まりで行く', '/tomari'], ['初詣', '/hatsumode']]],
                      ['家と土地', [['家と土地の相場', '/fudosan-list'], ['地価ランキング', '/chika-kansai'], ['まちランキング', '/ranking'], ['家を売る前に', '/uru'], ['いくらで売れる？', '/ikura'], ['家を買いたい', '/sagasu'], ['実家・空き家ノート', '/jikka/'], ['3問でわかる実家の診断', '/jikka/shindan/'], ['解体・片付けの費用', '/kaitai'], ['解体の補助金', '/kaitai-ranking'], ['空き家が多い街', '/akiya-ranking']]],
                      ['おかいもの', [['日用品の値段くらべ', '/okaimono'], ['値下がりした物', '/nesage'], ['ふるさと納税', '/furusato'], ['開店・閉店ニュース', '/kaiten'], ['今週オープンのお店', '/kaiten-week']]],
                      ['このサイト', [['相談・申し込み', '/moushikomi'], ['リクエスト・感想', '/koe'], ['プライバシーポリシー', '/privacy'], ['運営者情報', '/about'], ['お問い合わせ', '/contact']]]],
               'sns': [['Instagram', 'https://www.instagram.com/fudousan_ai_si/'], ['Threads', 'https://www.threads.com/@fudousan_ai_si'], ['X', 'https://x.com/fudosan_ai_si']]}
        # 12/6 トップが Google に未登録（HTML の字 507字）→ 今週の中身を HTML にも（ix.week）
        try:
            from ix import week as _week
            D2['wk'] = _week(items, kt, [{'n': t_['n'], 'r': t_['r8'], 'id': t_['id']} for t_ in sorted([t_ for t_ in ie['towns'] if t_.get('r8') is not None], key=lambda t_: -t_['r8'])[:5]], kau['cats'], TD, '関西')
        except Exception as _e: print('wk', _e)
        # 12/17 owner「HPリニューアル」見本：1画面目に今日・今週末の答え（日・時間・場所）
        try:
            from ix import answers as _ans
            D2['ans'] = _ans(items + [x for x in il + ky if x.get('t')], TD, tobi)
            D2['ans']['nw'] = _ans(dj('odekake')['items'], TD, tobi)['nw']  # 12/24 押した先（/odekake?w=we）の一覧そのものを数える（items だけだとイルミ・紅葉が抜け、足すと重なる）
        except Exception as _e: print('ans', _e)
        # 12/6 owner「常に見てもらえるHP」→ わたしの街（トップで街を選ぶと、その街の新しい店・閉まる店・おでかけ）
        try:
            import mine as _mine
            print('mine', _mine.build(dj('odekake')['items'], kt, ie['towns'], TD, os.path.join(L, 'shin', 'mine.json')))
            try: _gm = dj('nenmatsu')['items']
            except Exception: _gm = []
            print('q', _mine.build_q(dj('odekake')['items'], kt, ie['towns'], _gm, TD, os.path.join(L, 'shin', 'q.json')))
        except Exception as _e: print('mine', _e)
        # 11/19 23:15 owner「朝9時には反映」→ この形を表紙（/）に。前の表紙は /shin/cover1 に残す
        c2['desc'] = f'関西（大阪・京都・兵庫・奈良・滋賀・和歌山）の開催中のおでかけ・イベント{n_od}件、もうすぐ開く新しいお店、街の地価と家の値段、日用品のいちばん安い値段を、公式の発表と数字で毎日更新。'  # 11/25 関東と同じく入口にも説明文
        write('cover', 'TOWN NOTE（タウンノート）｜関西の今週末のおでかけ・新しいお店・家と土地の値段', copy.deepcopy(c2), D2, js='cover2')
        write('cover2', 'TOWN NOTE（タウンノート）｜関西のおでかけと、家と土地の値段', c2, D2, js='cover2')


def cfg_kinds(items, icons):
    G = {'art': ['アート・展示', '#3B5BA5'], 'light': ['光・イルミ', '#B7862A'], 'koyo': ['紅葉', '#C0532B'], 'flower': ['花', '#C2557A'], 'fes': ['まつり', '#B23A2E'],
         'quest': ['謎とき', '#5B4B8A'], 'play': ['あそぶ', '#2E8B6E'], 'spot': ['スポット', '#2F7D9A'], 'food': ['グルメ', '#C9702A'], 'animal': ['いきもの', '#6F7F33'],
         'xmas': ['クリスマス', '#2F7A4F'], 'hallo': ['ハロウィン', '#B45F1F'], 'shop': ['マーケット', '#8A6A3F']}
    return G
