"""12/17 22時 新しい設計 v2（手本スレッドの kanri/kaizou/mihon-1217/shinsekkei・伏せ採点で Airbnb +4〜5）の「1件」ページ。
今の形（shin.css＋sora.js の皮＋look.css）の上に重ねず、1件のページを新しい決まりで最初から組み直す。
- 対象：おでかけ1件 /o/*・開店1店 /kaiten/*・季節の1件（初詣・初売り・クリスマス・年越し・かわる）
- 作り直す前の形は links/shin/_old/<同じ道>.html に残す（noindex）。?ab=old でその端末は前の形・?ab=new で新しい形。
- head（title・説明・canonical・構造化データ・noindex など）はそのまま使う。中身（日付・場所・公式のリンク）も前の形の HTML から取るだけで、字を足したり変えたりしない。
- 毎回の組み立ての最後（tools/seo/usuku_kisetsu.py の後）に動く。もう v2 のページは飛ばす。
python3 tools/shin/v2.py links
"""
import os, re, sys, json, html, hashlib, datetime

MARK = 'data-v2="1"'
DIRS = {"o": "o", "kaiten": "kaiten", "hatsumode": "hatsumode", "hatsuuri": "hatsuuri", "christmas": "christmas", "toshikoshi": "toshikoshi", "kawaru": "kawaru"}
WD = "月火水木金土日"
KIND = {"o": "どんな催し？", "kaiten": "どんな店？", "hatsumode": "どんな所？", "hatsuuri": "どんな初売り？", "christmas": "どんな催し？", "toshikoshi": "どんな催し？", "kawaru": "どう変わる？"}
BACK = {"o": "/odekake", "kaiten": "/kaiten", "hatsumode": "/hatsumode", "hatsuuri": "/hatsuuri", "christmas": "/christmas", "toshikoshi": "/toshikoshi", "kawaru": "/kawaru"}

SV = lambda d: f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
I_BACK = SV('<path d="M15 5l-7 7 7 7"/>')
I_SHARE = SV('<path d="M12 3v12M7 8l5-5 5 5M5 14v6h14v-6"/>')
I_HEART = SV('<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>')


def tx(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()


def md(d):
    return f"{d.month}/{d.day}（{WD[d.weekday()]}）"


def ver(L, f):
    try: return hashlib.md5(open(os.path.join(L, "shin", f), "rb").read()).hexdigest()[:8]
    except Exception: return "1"


def rows_of(osp):
    out = []
    for m in re.finditer(r'<div(?: class="w")?><span>(.*?)</span><b[^>]*>(.*?)</b></div>', osp, re.S):
        k, v = tx(m.group(1)), m.group(2).strip()
        if k and tx(v): out.append((k, v))
    return out


def dates_of(page, osp):
    """(始まり, 終わり) を構造化データ（Event）か開店の data-d から"""
    s = e = None
    m = re.search(r'data-d="(\d{4}-\d\d-\d\d)"', osp)
    if m: s = e = m.group(1)
    if not s:
        for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
            try: g = json.loads(j)
            except Exception: continue
            for x in (g.get("@graph") if isinstance(g, dict) and g.get("@graph") else (g if isinstance(g, list) else [g])):
                if isinstance(x, dict) and x.get("@type") == "Event" and x.get("startDate"):
                    s = x["startDate"][:10]; e = (x.get("endDate") or x["startDate"])[:10]; break
            if s: break
    try:
        return datetime.date.fromisoformat(s), datetime.date.fromisoformat(e)
    except Exception:
        return None, None


def ampm(t):
    """12/17 手本スレッド：「PM2:00〜PM11:00」が数の箱で「2:00〜PM11:」と崩れていた → 24時間の形に"""
    def f(m):
        h = int(m.group(2)) % 12 + (12 if m.group(1) in ("PM", "午後") else 0)
        return f"{h}:{m.group(3)}"
    t = re.sub(r"(AM|PM|午前|午後)\s*(\d{1,2})[:：](\d\d)", f, t)
    def g(m):
        h = int(m.group(1)) % 12 + (12 if m.group(3) == "PM" else 0)
        return f"{h}:{m.group(2)}"
    return re.sub(r"(\d{1,2})[:：](\d\d)\s*(AM|PM)", g, t)


def pick(rows, keys):
    for k, v in rows:
        if any(re.search(x, k) for x in keys): return k, v
    return None, None


def boxes(kind, rows, s, e, today, osp):
    B = []
    # 1つ目：いつ（あと何日）
    if s:
        if kind == "kaiten":
            n = (s - today).days
            m = re.search(r'data-k="(\w+)"', osp); k = (m.group(1) if m else "open")
            verb = {"close": "閉店", "pop": "はじまる"}.get(k, "オープン")
            fz = re.search(r'class="sp-when[^"]*"[^>]*><b>([^<]+)<small>', osp)
            if fz and not re.fullmatch(r"\s*\d{1,2}/\d{1,2}\s*", fz.group(1)):
                # 12/18 手本スレッドの確かめ（TOKIO KYOTO）：日が未発表（1月中旬など）の店に、アドレスの日付から「あと14日 1/1オープン」と出ていた → 発表の言葉だけ・あと何日は出さない
                B.append((re.sub(r"^\d{4}年", "", fz.group(1).strip()), verb + "（日は未発表）", ""))
            else:
                B.append((("あと" + str(n) + "日") if n > 0 else ("きょう" if n == 0 else md(s)), md(s) + " " + verb, "cd"))
        else:
            if today < s: B.append(("あと" + str((s - today).days) + "日", md(s) + ("から" if e and e != s else ""), "cd"))
            elif e and today <= e: B.append((("あと" + str((e - today).days) + "日") if e > today else "きょう まで", md(e) + "まで", "cd"))
            else: B.append((md(s), "終わりました" if e and e < today else "", "cd"))
    else:
        k, v = pick(rows, [r"^いつ", r"日程", r"期間", r"日にち"])
        if v:
            t = tx(v); t1 = re.split(r"[（(、。]", t)[0].strip()[:12]  # 12/17 「1/3から（1/1・2は」と途中で切れていた → かっこの前まで
            if t1: B.append((t1, (re.search(r"[（(](.{1,12}?)[）)]", t).group(1) if re.search(r"[（(](.{1,12}?)[）)]", t) else k), ""))
    # 2つ目：料金
    k, v = pick(rows, [r"料金", r"入場", r"拝観", r"値段", r"価格"])
    if v and not re.search(r"公式で確認|確認中", tx(v)):
        t = tx(v)
        # 12/18 東京メガイルミ「未就学6歳未満無料」が「無料」の札になっていた → 子ども・条件つきの無料は札にしない（円があれば円）
        def _bad(x):
            if x.group(0) != "無料": return False
            return bool(re.search(r"歳|未満|以下|小学|未就学|幼児|乳児|障が?い|同伴|中学|高校|学生|シニア|会員|初回|先着|一部|のみ|対象", t[max(0, x.start() - 14):x.start()])
                        or re.search(r"\d円|有料|入園料|入場料|入館料", t))  # 12/18 イルミナイト「マッピング観覧無料、自然文化園入園料 高校生以上260円」→ 円があれば円
        m = next((x for x in re.finditer(r"無料|[\d,]+円", t) if not _bad(x)), None)
        if m:
            lab = re.search(r"(一般|大人|中学生以上|高校生以上|おとな)", t)
            B.append((m.group(0), (lab.group(1) if lab else k)[:10], ""))
    # 3つ目：時間
    k, v = pick(rows, [r"時間", r"点灯", r"開館", r"営業"])
    if v:
        t = ampm(tx(v)); m = re.search(r"\d{1,2}:\d\d\s*[〜~～-]\s*\d{1,2}:\d\d", t) or re.search(r"\d{1,2}:\d\d[^、。・（(]{0,6}", t)
        if m:
            rest = re.split(r"[（(、。]", tx(t.replace(m.group(0), "", 1)).strip("（）()・、。 "))[0].strip("・ ")
            if re.match(r"\d{1,2}/\d{1,2}|\d{4}/", rest or ""): rest = ""  # 12/18「10/31～2027」と日付の切れはしが札の下に出ていた
            # 12/18 手本 recheck5：足立 光の祭典「元渕江公園は12/25まで」を10字で切り「元渕江公園は12/2」と読めた → 数字の途中では切らない。時間が2つ以上ある時は「会場・日で違う」
            if rest and len(rest) > 10 and re.search(r"\d", rest[8:12]): rest = "会場・日で違う" if len(re.findall(r"\d{1,2}:\d\d\s*[〜~～-]", t)) >= 2 else ""
            tt = re.sub(r"\s+", "", m.group(0)).replace("~", "〜").replace("～", "〜")
            # 12/18 手本：「〜22:30」（始まりの時刻が無い）を「22:30」と札にし、下に「〜」だけ出ていた → 「22:30まで」
            if "〜" not in tt and re.search(r"[〜~～]\s*$", t[:m.start()]):
                tt = re.match(r"\d{1,2}:\d\d", tt).group(0) + "まで"
                rest = re.split(r"[（(、。]", tx(re.sub(r"[〜~～]\s*" + re.escape(m.group(0)), "", t, 1)).strip("（）()・、。 〜"))[0].strip("・ ")
            if rest and re.fullmatch(r"[〜~～\s・]*", rest): rest = ""
            B.append((tt, (rest[:10] if rest else k), ""))
    return B[:3]


_KS = None
def _ks():
    """開催日の表（関西 tools/kaisaibi.json・関東 data/kaisaibi.json）"""
    global _KS
    if _KS is None:
        _KS = {}
        h = os.path.dirname(os.path.abspath(__file__))
        for kp in (("..", "kaisaibi.json"), ("..", "..", "tools", "kaisaibi.json"), ("..", "data", "kaisaibi.json"), ("..", "..", "data", "kaisaibi.json")):
            f = os.path.join(h, *kp)
            if os.path.exists(f):
                try: _KS = {re.sub(r"\s+", "", k): v for k, v in json.load(open(f, encoding="utf-8")).items()}
                except Exception: pass
                break
    return _KS


def open_days(h1, s, e, today, rows):
    """12/18 手本スレッドの確かめ：飛び飛びの日・曜日だけ・休館日のある催しが、開いていない日にも「いま開催中・あと◯日」と出ていた。
    v2kisetsu と同じ決まり（期間の行・kaisaibi.json・曜日だけ）で、きょうから120日の開く日を返す。毎日開く物は None"""
    try: import v2kisetsu as K
    except Exception: return None, False
    x = {"t": re.sub(r"<[^>]+>", "", h1), "rows": [[k, tx(v)] for k, v in rows], "s": s.isoformat() if s else "", "e": e.isoformat() if e else "", "hk": ""}
    ks = _ks()
    if K.unsure(x) and not ks.get(re.sub(r"\s+", "", x["t"])): return None, True  # 12/18 開催日の表にあれば表の日で
    pr = K.period(x, today) or ((s, e or s, None) if s else None)
    if not pr: return None, False
    every = True; od = []
    k = ks.get(re.sub(r"\s+", "", x["t"]))
    if pr[2] is not None or K.dow_only(x) is not None or k: every = False
    if every: return None, False
    for i in range(120):
        d = today + datetime.timedelta(days=i)
        if d > pr[1]: break
        if K.is_open(x, d, ks, pr): od.append(d)
    return od, False


def status(kind, s, e, today, rows, h1=""):
    if not s: return ""
    if kind == "kaiten":
        return "オープンしました" if s <= today else ""
    od, uns = open_days(h1, s, e, today, rows) if kind != "kaiten" else (None, False)
    if uns and s <= today <= (e or s): return "開く日は公式で確かめて"
    if od is not None:
        if not od: return ""
        if od[0] == today: return "きょう開いています · 開く日だけの催し"
        d = od[0]; return f"きょうは休み · 次は {d.month}/{d.day}（{'月火水木金土日'[d.weekday()]}）"
    if s <= today <= (e or s):
        k, v = pick(rows, [r"休み", r"休館", r"定休"])
        return "いま開催中" + (" · " + tx(v)[:24] if v else "")
    return ""


_CRS = {}
def _cr(L, im):
    """写真の出どころ（関東 data/venue_photos.json・関西 tools/new/photos.json）。出どころが分からない写真は出さない"""
    if not _CRS:
        for f in (os.path.join(L, "..", "data", "venue_photos.json"), os.path.join(L, "..", "tools", "new", "photos.json")):
            try:
                for v in json.load(open(f, encoding="utf-8")).values():
                    if isinstance(v, dict) and v.get("img") and v.get("cr") and v.get("page"): _CRS.setdefault(v["img"], (v["cr"], v["page"]))
            except Exception: pass
        _CRS.setdefault("", None)
    return _CRS.get(im)


_VPI = set()
def _kaijo(L, fig):
    """会場ごとに選んだ写真（venue_photos）は、昼や別の年に撮った物が多い。催しの写真と読まれないよう「会場の写真」と書く"""
    if not _VPI:
        _VPI.add("")
        for f in (("data",), ("tools", "new")):
            try: _VPI.update(v["img"] for v in json.load(open(os.path.join(L, "..", *f, "venue_photos.json"), encoding="utf-8")).values() if isinstance(v, dict) and v.get("img"))
            except Exception: pass
    m = re.search(r'<img src="/assets/ph/(?:m/)?([^"]+)"', fig)
    return re.sub(r"(<figcaption>\s*)写真：", r"\1会場の写真：", fig, count=1) if m and m.group(1) in _VPI else fig


_OIMS = {}
def _oim(L):
    """/o/ の id → (写真, 題, 日付の短い字)。おでかけ一覧のデータ（shin/_old/odekake.html）から"""
    if L in _OIMS: return _OIMS[L]
    r = {}
    try:
        t = open(os.path.join(L, "shin", "_old", "odekake.html"), encoding="utf-8").read()
        m = re.search(r'<script id="d" type="application/json">(.*?)</script>', t, re.S)
        for x in (json.loads(m.group(1)).get("items") or []) if m else []:
            if x.get("o") and x.get("im"): r[x["o"]] = x["im"]
    except Exception: pass
    _OIMS[L] = r
    return r


def relcards(rest, L, hero=""):
    """12/18 17:00 手本 README-v7-zentai ⑤：1件の下の「ほかのおでかけ」「同じ時期に開かれる」の文字の羅列 → 写真カードの横並び4件＋すべて見る（写真の無い物は出さない）"""
    OI = _oim(L)
    def one(m):
        body = m.group(1)
        A = re.findall(r'<a href="/o/([0-9a-f]{6,10})"[^>]*>(.*?)<small>(.*?)</small></a>', body, re.S)
        P, seen = [], {hero}
        for o, t, d in A:  # 同じ写真（会場の写真・頭の写真）は2回使わない
            if o in OI and OI[o] not in seen: P.append((o, t, d)); seen.add(OI[o])
        if len(P) < 2: return m.group(0)
        cards = "".join(f'<a class="rc" href="/o/{o}" data-k="1件｜ほかのおでかけ（写真）"><img src="/assets/ph/m/{OI[o]}" alt="" width="180" height="135" loading="lazy" decoding="async" onerror="this.parentNode.remove()"><b>{t.strip()}</b><small>{d}</small></a>' for o, t, d in P[:4])
        return f'<div class="drow">{cards}</div><a class="dall" href="/odekake" data-k="1件｜すべて見る">すべて見る</a>'
    return re.sub(r'<div class="drel">((?:(?!</div>).)*?/o/(?:(?!</div>).)*?)</div>', one, rest, flags=re.S)


def convert(path, L, rel, kind):
    page = open(path, encoding="utf-8").read()
    if MARK in page or "<article class=\"pre\">" not in page: return False
    # 前の形を残す（?ab=old）
    old = os.path.join(L, "shin", "_old", rel)
    os.makedirs(os.path.dirname(old), exist_ok=True)
    open(old, "w", encoding="utf-8").write(page.replace("<head>", '<head><meta name="robots" content="noindex">', 1))

    head = page[page.find("<head>") + 6: page.find("</head>")]
    head = re.sub(r'<link rel="stylesheet" href="/shin/shin\.css[^"]*">|<link rel="preload" href="/shin/sora\.js[^"]*" as="script">|<script>try\{if\(localStorage\.getItem\("usagi_theme"\).*?</script>|<script type="speculationrules">.*?</script>|<script>try\{if\(localStorage\.getItem\("tn_ty2"\).*?</script>|<link rel="stylesheet" href="/shin/look\.css[^"]*"[^>]*>|<script src="/shin/look\.js[^"]*" defer></script>', "", head, flags=re.S)
    art = re.search(r'<article class="pre">(.*?)</article>', page, re.S)
    if not art: return False
    a = art.group(1)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", a, re.S)
    h1 = h1.group(1).strip() if h1 else ""
    m = re.search(r'<section class="dsec osp"[^>]*>(.*?)</section>', a, re.S)
    osp = m.group(1) if m else ""
    rest = a[m.end():] if m else a
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    rows = rows_of(osp)
    s, e = dates_of(page, osp)
    # 写真
    ph = re.search(r'<figure class="(?:kph|sp-ph)">\s*<img src="([^"]+)"[^>]*>(?:<figcaption>(.*?)</figcaption>)?</figure>', osp, re.S)
    _wh = re.search(r"-(\d{3,5})x(\d{3,5})\.(?:jpe?g|png|webp)", ph.group(1)) if ph else None
    if _wh and int(_wh.group(2)) > int(_wh.group(1)) * 1.15: ph = None  # 12/18 15:25 手本：縦長の発表画像（チラシ・字入りの広告 MICHAEL KORS）は頭に使わない＝クレジットの帯が字に重なる
    if not ph:  # 12/18 15:25 手本：関東の /o/ に写真の箱が無く文字だけ（SHIBUYA SKY）→ og:image がうちの写真なら、出どころ（venue_photos・photos.json）付きで頭に出す
        og = re.search(r'<meta property="og:image" content="https://[^"/]+/assets/ph/([0-9a-f]{8}\.webp)"', page)
        cr = _cr(L, og.group(1)) if og else None
        if cr:
            ph = re.search(r'.+', f'<figure class="kph"><img src="/assets/ph/{og.group(1)}" alt="" fetchpriority="high" decoding="async"><figcaption> 写真：<a href="{html.escape(cr[1])}" target="_blank" rel="noopener">{html.escape(cr[0])}</a></figcaption></figure>', re.S)
    lead = re.search(r'<p class="dtx olead[^"]*">(.*?)</p>', osp, re.S)
    off = re.search(r'<a class="dbtn" href="([^"]+)"', osp)
    mp = re.search(r'<a class="dbtn2"[^>]*href="(https://www\.google\.com/maps/[^"]+)"', osp) or re.search(r'href="(https://www\.google\.com/maps/search/[^"]+)"', osp)
    cals = re.findall(r'<a class="dbtn2[^"]*" href="(https://calendar\.google\.com/[^"]+)"[^>]*>(.*?)</a>', osp, re.S)
    cal = bool(cals)  # 12/18 会場ごとに最終日が違う催し（足立 光の祭典）はカレンダーが2つ＝全部出す
    note = "".join(re.findall(r'<p class="dnote(?! dnbx)[^"]*">.*?</p>', osp, re.S))
    kfix = "".join(re.findall(r'<p class="dnote dnbx">.*?</p>', osp, re.S))
    _, plv = pick(rows, [r"^場所", r"会場", r"住所"])
    pl = re.sub(r"^((?:東京|大阪|京都)[都府]|北海道|.{2,3}?県)の(?=\S)", r"\1・", tx(plv))  # 12/18 15:25 手本：小見出し「東京都のSHIBUYA SKY」→「東京都・SHIBUYA SKY」
    # 12/18 手本スレッド：「東京・中野区中野4-9-26 アトレ中野4F（JR中野駅の新改札直結）」が「東京・中野区中」に切れていた → 「・」で分けた区切りごとに、番地の無い駅からの道の区切りだけ外す
    pl2 = "・".join(x for x in pl.split("・") if not (re.search(r"(駅|線)", x) and re.search(r"(徒歩|約|分|直結)", x) and not re.search(r"\d+(-|丁目|番)", x))).strip("・ ")
    sub = re.split(r"[。（(]", pl2)[0][:40] if pl2 else ""
    pname = re.sub(r"^(大阪|京都|兵庫|奈良|滋賀|和歌山)・", "", sub)
    pname = re.sub(r"^.{2,3}?[都道府県](?!立)", "", pname)
    pname = re.sub(r"^[^\s・\d]{1,6}?[市町村](?!立)(?:[^\s・\d]{1,4}?区)?の?", "", pname) or pname
    pname = re.sub(r"^[の・](?=\S)", "", pname)  # 12/18 15:25 手本：「東京都のSHIBUYA SKY」→「のSHIBUYA SKY」と頭が欠けた
    mm = re.match(r"^[^\s]{0,12}\d[\d\-－‐丁目番地号]*\s*(\D.+)$", pname)
    if mm: pname = mm.group(1)
    pname = re.split(r"\s*(?:地下)?\d+階|\s*B?\d+F\b", pname)[0].strip()
    pname = re.split(r"[、]| (?=\d)", pname)[0][:22]
    B = boxes(kind, rows, s, e, today, osp)
    st = status(kind, s, e, today, rows, h1)
    _od = open_days(h1, s, e, today, rows)[0] if kind != "kaiten" and s else None
    used = {"いまは"}
    # 12/17 手本スレッド：「入場 公式で確認」のように中身の無い行は表に出さない（確かめてほしい所は下の一文 dnbx に出る）
    # 12/18 手本：上の札・小見出しと同じ時間・場所が下の表にもう一度出ていた → 同じ中身の行は1回だけ。場所の「東京都の〇〇」は小見出しと同じ「東京都・〇〇」に
    _bt = [a1 for a1, b1, c in B if re.match(r"\d{1,2}:\d\d", a1)]
    def _same(k, v):
        t = re.sub(r"\s+", "", tx(v)).replace("~", "〜").replace("～", "〜")
        if re.match(r"^(場所|会場)", k) and sub and re.sub(r"^((?:東京|大阪|京都)[都府]|北海道|.{2,3}?県)の(?=\S)", r"\1・", t) == re.sub(r"\s+", "", sub): return True
        if re.match(r"^時間", k) and _bt:
            b1 = next(b for a1, b, c in B if a1 == _bt[0])
            _t0 = _bt[0].replace("まで", "") if _bt[0].endswith("まで") else _bt[0]
            _p0 = "〜" + _t0 if _bt[0].endswith("まで") else _t0
            return t in (_p0, _p0 + "（" + re.sub(r"\s+", "", b1) + "）")
        return False
    _plfix = lambda k, v: re.sub(r"^((?:東京|大阪|京都)[都府]|北海道|.{2,3}?県)の(?=\S)", r"\1・", v) if re.match(r"^(場所|会場)", k) else v
    dl = "".join(f'<div><dt>{html.escape(k)}</dt><dd>{_plfix(k, v)}</dd></div>' for k, v in rows if k not in used and not re.fullmatch(r"(公式で確認|確認中|未定|ー|-)", tx(v)) and not _same(k, v))

    # 下の段（近くの宿・近くの店など）はそのまま中身を使い、見た目だけ v2.css で
    rest = re.sub(r'<div class="tmap(?! smap)[^"]*">.*?</div>', "", rest, flags=re.S)
    rest = re.sub(r' style="[^"]*"', "", rest)
    _hi = re.search(r'<img src="/assets/ph/(?:m/)?([^"]+)"', ph.group(0)) if ph else None
    rest = relcards(rest, L, _hi.group(1) if _hi else "")
    _seen_h2 = set()
    def _dd(m):  # 12/18 17:40 手本⑥：「この街の数字」が2回出ていた → 同じ見出しの段は1回だけ
        h = re.sub(r"<[^>]+>", "", m.group(1)).strip()
        if h in _seen_h2: return ""
        _seen_h2.add(h); return m.group(0)
    rest = re.sub(r'<section class="dsec"><h2>(.*?)</h2>.*?</section>', _dd, rest, flags=re.S)

    sd = f' data-s="{s.isoformat()}" data-e="{(e or s).isoformat()}" data-k="{kind}"' if s else ""
    hero = (f'<div class="hero">{re.sub(r"プレスリリース・ニュースリリース配信シェアNo\.1｜PR ?T[A-Z]*", "PR TIMES", _kaijo(L, ph.group(0))).replace("<figure class=\"sp-ph\">", "<figure class=\"kph\">")}' if ph else '<div class="hero np">')  # 12/18 写真の出どころの名前が「プレスリリース・ニュースリリース配信シェアNo.1｜PR T」と切れていた
    hero += (f'<a class="hb hl" href="{BACK.get(kind, "/")}" aria-label="一覧へ戻る" data-k="v2｜戻る">{I_BACK}</a>'
             f'<button type="button" class="hb hs" aria-label="送る" data-k="v2｜送る">{I_SHARE}</button>'
             f'<button type="button" class="hb hh" aria-label="保存する" aria-pressed="false" data-k="v2｜保存">{I_HEART}</button></div>')
    stb = "".join(f'<div{" class=\"" + c + "\"" if c else ""}><b>{html.escape(a1)}</b><span>{html.escape(b1)}</span></div>' for a1, b1, c in B)
    body = (f'<body class="v2d">{hero}<main class="sheet"{sd}><h1>{h1}</h1>'
            + (f'<p class="sub">{html.escape(sub)}</p>' if sub else "")
            + (f'<div class="st">{stb}</div>' if B else "")
            + (f'<p class="now"{(" data-od=" + chr(34) + ",".join(d.isoformat() for d in _od) + chr(34)) if _od else ""}><i></i>{html.escape(st)}</p>' if st else "")
            + ('<script>(function(){var p=document.querySelector(".now[data-od]");if(!p)return;var L=p.dataset.od.split(","),t=new Date(),z=function(n){return(n<10?"0":"")+n},T=t.getFullYear()+"-"+z(t.getMonth()+1)+"-"+z(t.getDate());'
               'var n=L.filter(function(d){return d>=T})[0];if(!n){p.hidden=true;return}var d=new Date(n+"T00:00:00");'
               'p.lastChild.textContent=n===T?"きょう開いています · 開く日だけの催し":"きょうは休み · 次は "+(d.getMonth()+1)+"/"+d.getDate()+"（"+"日月火水木金土"[d.getDay()]+"）"})()</script>' if _od else "")
            + ("".join(f'<a class="cal" href="{_cu}" target="_blank" rel="noopener" data-k="v2｜カレンダー">{tx(_ct)}</a>' for _cu, _ct in cals))
            + (f'<hr><dl class="dl">{dl}</dl>' if dl else "")
            + kfix
            + (f'<hr><h2 class="s">{KIND.get(kind, "どんな所？")}</h2><p class="t">{lead.group(1)}</p>' if lead else "")
            + (f'<div class="nt">{note}</div>' if note else "")
            + f'<div class="rest">{rest}</div></main>')
    tail = page[page.find("</article>") + len("</article>"):]
    tail = tail[tail.find("</div>") + 6:] if tail.lstrip().startswith("</div>") or "</div>" in tail[:40] else tail
    ix = "".join(re.findall(r'<section class="ix[^"]*".*?</section>', page[page.find("</article>"):], re.S))
    scripts = "".join(re.findall(r'<script id="(?:cfg|d)" type="application/json">.*?</script>', page, re.S))
    bar = (f'<div class="bar"><div class="bl">' + ("" if sub else f'<b>{html.escape(pname or h1[:20])}</b>')  # 12/18 16:30 手本④：場所が小見出しと下の帯で2回 → 小見出しがある時は帯に名前を出さない
           + (f'<a href="{mp.group(1)}" target="_blank" rel="noopener" data-k="v2｜地図">地図で行き方を見る</a>' if mp else "")
           + "</div>" + (f'<a class="go" href="{off.group(1)}" target="_blank" rel="noopener" data-k="v2｜公式">公式で見る</a>' if off else "") + "</div>")
    out = ('<!doctype html>\n<html lang="ja" data-v2="1"><head>'
           + '<script>try{var q=location.search.match(/[?&]ab=(old|new)/);if(q)localStorage.setItem("tn_ab",q[1]);if(localStorage.getItem("tn_ab")==="old")location.replace("/shin/_old"+location.pathname.replace(/\\.html$/,"")+location.search)}catch(e){}</script>'
           + head + f'<link rel="stylesheet" href="/shin/v2.css?v={ver(L, "v2.css")}">' + '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@600&display=swap">'
           + '<script type="speculationrules">{"prerender":[{"where":{"and":[{"href_matches":"/*"},{"not":{"href_matches":"/shin/*"}}]},"eagerness":"moderate"}]}</script>'
           + '</head>' + body + ix + bar + scripts
           + f'<script src="/shin/v2.js?v={ver(L, "v2.js")}" defer></script><script src="/shin/bx.js?v=2" defer></script><script src="/shin/ip.js" type="module" defer></script></body></html>\n')
    open(path, "w", encoding="utf-8").write(out)
    return True


if __name__ == "__main__":
    L = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "links"
    # 12/19 10:13 owner「昔の（季節の空の）形が良かった・全ページ」→ v2 は既定で止める。出す時だけ TN_V2=1
    if os.environ.get("TN_V2", "0") != "1":
        print("v2：止めている（既定・出す時は TN_V2=1）"); sys.exit(0)
    n = {}
    flat = "--flat" in sys.argv  # 関東（akari site/）は 1件が site/o・site/kaiten にある
    for d, kind in DIRS.items():
        dd = os.path.join(L, d) if flat else os.path.join(L, "shin", d)
        if not os.path.isdir(dd): continue
        for f in sorted(os.listdir(dd)):
            if not f.endswith(".html"): continue
            try:
                if convert(os.path.join(dd, f), L, d + "/" + f, kind): n[d] = n.get(d, 0) + 1
            except Exception as ex:
                print("v2 できなかった", d, f, repr(ex))
    print("v2 1件ページ：", n)
    # 一覧（おでかけ・開店）：tools/shin/v2list.py（関東は site/odekake.html・site/kaiten.html）
    if flat:
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import v2list
            print("v2 一覧 おでかけ（関東）：", v2list.odekake(os.path.join(L, "odekake.html"), L, lambda f: ver(L, f), "関東"))
            print("v2 一覧 開店（関東）：", v2list.kaiten(os.path.join(L, "kaiten.html"), L, lambda f: ver(L, f), "関東"))
            print("v2 表紙（関東）：", v2list.cover(os.path.join(L, "index.html"), L, lambda f: ver(L, f), "関東", os.path.join(L, "odekake.html"), os.path.join(L, "kaiten.html")))
            import v2fudo
            print("v2 おかいもの（関東）：", v2fudo.run_kanto(L, lambda f: ver(L, f)))
            import v2kisetsu
            print("v2 季節（関東）：", v2kisetsu.run_kanto(L, lambda f: ver(L, f)))
        except Exception as ex:
            print("v2 一覧 できなかった", repr(ex))
    if not flat:
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import v2list
            print("v2 一覧 おでかけ：", v2list.odekake(os.path.join(L, "shin", "odekake.html"), L, lambda f: ver(L, f)))
            print("v2 一覧 開店：", v2list.kaiten(os.path.join(L, "shin", "kaiten.html"), L, lambda f: ver(L, f)))
            print("v2 表紙：", v2list.cover(os.path.join(L, "shin", "cover.html"), L, lambda f: ver(L, f), "関西", os.path.join(L, "shin", "odekake.html"), os.path.join(L, "shin", "kaiten.html")))
        except Exception as ex:
            print("v2 一覧 できなかった", repr(ex))
        try:  # 12/17 不動産・おかいもの v2（tools/shin/v2fudo.py）
            import v2fudo
            print("v2 不動産：", v2fudo.run(L, lambda f: ver(L, f)))
        except Exception as ex:
            print("v2 不動産 できなかった", repr(ex))
        try:  # 12/17 季節 v2（tools/shin/v2kisetsu.py・まずクリスマス）
            import v2kisetsu
            print("v2 季節：", v2kisetsu.run(L, lambda f: ver(L, f)))
        except Exception as ex:
            print("v2 季節 できなかった", repr(ex))
