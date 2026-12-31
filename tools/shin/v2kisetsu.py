"""12/17 季節の v2（手本スレッドの見本 kanri/kaizou/mihon-1217/shinsekkei/kisetsu-v2.md）。まずクリスマス（/christmas）。
写真の上＋白いシート＋「あと N日」＋日にちの帯（その日に開いている数）→ 押した日に行ける所のカード。
開いている日＝期間（s〜e・無い時は「期間」の行）と開催日の表 kaisaibi.json（days／dow 土日祝／months／yasumi）。
「無料」の札は、入場料の行に有料・円の例外が無い時だけ。数えられない物（特定日・期間が分からない）は帯に入れず、下の「日にちは公式で」に。
前の形は /shin/_old/christmas.html（?ab=old）。v2.py の最後から run()。"""
import datetime, html, json, os, re

import v2fudo as F

E = html.escape
WD = "月火水木金土日"
PICON = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6-7-11a7 7 0 0 1 14 0c0 5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>'


def _D(s):
    try: return datetime.date.fromisoformat(s)
    except Exception: return None


def period(x, today):
    """(s, e, 日の組 or None)。公式で確かめた「期間」の行を先に読む（s/e は丸めでずれることがある：テレ玉 12/19・20 が s=e=12/19）。
    「12/19・20」の飛び日は日の組。特定日・読めない書き方は s/e、それも無ければ None"""
    rw = dict((r[0], r[1]) for r in x.get("rows") or [] if len(r) > 1)
    t = rw.get("期間", "") or next((rw[k] for k in ("日程", "いつ", "日にち", "開催日") if rw.get(k)), "")
    def yr(mo):
        return today.year + (1 if mo < 7 <= today.month else -1 if mo >= 7 > today.month else 0)
    if "特定日" in t: return None
    m = re.match(r"\s*(?:(\d{4})/)?(\d{1,2})/(\d{1,2})((?:・(?:\d{1,2}/)?\d{1,2})+)(?![/\d〜~])", t)
    if m:  # 12/18「12/12・12/13・12/19」のように月を付けた並びも日の組に
        mo = int(m.group(2)); ds = []
        for v in [m.group(3)] + m.group(4).strip("・").split("・"):
            if "/" in v: mo, v = (int(a) for a in v.split("/"))
            ds.append(datetime.date(int(m.group(1) or yr(mo)), mo, int(v)))
        return min(ds), max(ds), set(ds)
    m = re.match(r"\s*(?:(\d{4})/)?(\d{1,2})/(\d{1,2})〜(?:(\d{4})/)?(?:(\d{1,2})/)?(\d{1,2})(?![/\d])", t)
    if m:
        y1 = int(m.group(1) or yr(int(m.group(2))))
        a = datetime.date(y1, int(m.group(2)), int(m.group(3)))
        m2 = int(m.group(5) or m.group(2))
        y2 = int(m.group(4) or (y1 if m2 >= int(m.group(2)) else y1 + 1))
        b = datetime.date(y2, m2, int(m.group(6)))
        if a <= b: return a, b, None
    m = re.match(r"\s*(?:(\d{4})/)?(\d{1,2})/(\d{1,2})(?![/\d〜~・])", t)
    if m and not re.search(r"[〜~・、]", t[m.end():m.end() + 2]):
        mo = int(m.group(2)); a = datetime.date(int(m.group(1) or yr(mo)), mo, int(m.group(3)))
        return a, a, None
    s_, e_ = _D(x.get("s")), _D(x.get("e"))
    if s_ and e_ and s_ <= e_: return s_, e_, None
    return None


WDS = "月火水木金土日"


def dow_only(x):
    """「金土日祝・…」「土日のみ」のように曜日だけ開く物（「1・2月は土日祝のみ」のように月の付いた物は数えない＝その月だけの決まり）"""
    rw = dict((r[0], r[1]) for r in x.get("rows") or [] if len(r) > 1)
    for t in (rw.get("時間", ""), rw.get("期間", ""), x.get("hk") or ""):
        m = re.match(r"\s*([月火水木金土日]{1,6})(祝)?(?:日)?(?:のみ|だけ|[・、（(／/ ])", t)
        if m and not re.match(r"\s*平日", t): return {WDS.index(c) for c in m.group(1)}
        for cl in re.split(r"[、。,／]", t):  # 「4/5以降土日祝のみ」「1・2月は土日祝のみ」のように日付の付いた決まりは、その時期だけなので数えない
            m = re.search(r"([月火水木金土日]{1,6})祝?(?:のみ|だけ)", cl)
            if m and not re.search(r"\d", cl): return {WDS.index(c) for c in m.group(1)}
    return None


UNSURE = re.compile(r"公式休園日|公式の休園|扱いは公式|閉園日別|休園日別|企画ごとに日程|日程が異なる|開催日(?!.*毎日)")


def unsure(x):
    """開く日が公式を見ないと分からない物（休園日が別・企画ごとに日がちがう）→ 帯で数えず「日にちは公式で」へ"""
    rw = dict((r[0], r[1]) for r in x.get("rows") or [] if len(r) > 1)
    return bool(UNSURE.search(rw.get("期間", "") + "／" + rw.get("時間", "") + "／" + (x.get("hk") or "")))


SHUKU = {"2027-01-01", "2027-01-11", "2027-02-11", "2027-02-23", "2027-03-21", "2027-03-22", "2027-04-29", "2027-05-03", "2027-05-04", "2027-05-05", "2027-07-19", "2027-08-11", "2027-09-20", "2027-09-23", "2027-10-11", "2027-11-03", "2027-11-23"}


def is_open(x, day, ks, pr):
    if not pr or not (pr[0] <= day <= pr[1]): return False
    if pr[2] is not None and day not in pr[2]: return False
    k = ks.get(re.sub(r"\s+", "", x["t"]))
    dw = dow_only(x)
    if dw is not None and day.weekday() not in dw: return False  # 祝日は12/17〜25に無い（年末の別の季節で使う時は祝日の表を足す）
    if not k: return True
    iso = day.isoformat()
    if k.get("ima") is False: return False
    if "days" in k: return iso in k["days"]
    if k.get("from") and iso < k["from"] or k.get("to") and iso > k["to"]: return False
    if iso in (k.get("yasumi") or []) or any(a <= iso <= b for a, b in (k.get("yasumi_kikan") or [])): return False
    if "dow" in k: return "月火水木金土日"[day.weekday()] in k["dow"] or ("祝" in k["dow"] and iso in SHUKU)  # 12/22 祝日（1/1・1/11）と「木金土日祝」が休みと出ていた
    if "months" in k:
        if str(day.month) not in k["months"] and (k.get("yasumi") or k.get("yasumi_kikan")): return True  # 12/22 休みの日だけが決まっている月（HIKARIUM の12月）が全部休みになっていた
        return day.day in (k["months"].get(str(day.month)) or [])
    if iso in (k.get("yasumi") or []): return False
    if any(a <= iso <= b for a, b in (k.get("yasumi_kikan") or [])): return False  # 12/18 東京メガイルミ 12/24〜1/1 の休業が「開く日」になっていた
    return True


def paid(x):
    rw = dict((r[0], r[1]) for r in x.get("rows") or [] if len(r) > 1)
    return bool(re.search(r"\d[\d,]*円|有料|別料金|入園料|入館料", rw.get("入場料", "") + " " + (x.get("hk") or "")))


PJ = None


def pxy(t):
    """地図の座標：map.json に pj（関東）があればその式、無ければ関西の式"""
    if PJ: return ((t["lo"] - PJ[0]) * PJ[1] + PJ[2], (PJ[3] - t["la"]) * PJ[4] + PJ[5])
    return F.xy(t)


def where(x, TW, OD):
    """地図の点：おでかけの同じ題の xy → 文の中の市区町村名（市・区・町の名前そのもの→語幹）→ 無し"""
    if x["t"] in OD: return OD[x["t"]], 60
    txt = " ".join(str(x.get(k) or "") for k in ("v", "mq", "t", "a"))
    best = None
    for t in TW:
        if t["p"] != x.get("p"): continue
        for nm, sc in ((t["n"], 3), (t["s"], 2 if not t["s"].endswith("区") else 0), (re.sub(r"[市町村]$", "", t["s"]), 1 if len(t["s"]) >= 3 and not t["s"].endswith("区") else 0)):
            if sc and nm and nm in txt and (not best or (sc, len(nm)) > best[0]):
                best = ((sc, len(nm)), pxy(t), 26 if t["n"].endswith("区") else 60)
    return (best[1], best[2]) if best else None


def xmas(path, L, ver, region="関西"):
    if not os.path.exists(path): return False
    page = open(path, encoding="utf-8").read()
    if 'data-v2="1"' in page: return False
    d = F._data(page); items = d.get("items") or []
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    xd = datetime.date(today.year, 12, 25)
    if not items or today > xd or today.month < 7: return False
    MAP, _ = F._lab(L)
    if not MAP: return False
    global PJ
    PJ = MAP.get("pj")
    ks = {}
    for kp in (("..", "tools", "kaisaibi.json"), ("..", "data", "kaisaibi.json")):  # 関西 tools/・関東 data/
        try: ks = {re.sub(r"\s+", "", a): b for a, b in json.load(open(os.path.join(L, *kp), encoding="utf-8")).items()}; break
        except Exception: pass
    TW = [t for t in json.load(open(os.path.join(L, "assets", "towns.json"), encoding="utf-8")) if t.get("la")]
    OD = {}
    try:
        OD = {} if PJ else {o["t"]: tuple(o["xy"]) for o in (F._data(open(os.path.join(L, "shin", "_old", "odekake.html"), encoding="utf-8").read()).get("items") or []) if o.get("xy")}
    except Exception: pass
    try:  # 写真の無い催しは、おでかけの同じ題の写真（使ってよい物・出どころ付き）を借りる
        OI = {o["t"]: o for o in (F._data(open(os.path.join(L, "shin", "_old", "odekake.html"), encoding="utf-8").read()).get("items") or []) if o.get("im") and o.get("cr")}
    except Exception:
        OI = {}
    items = [dict(x, im=OI[x["t"]]["im"], crb=OI[x["t"]]["cr"]) if not x.get("im") and x["t"] in OI else x for x in items]
    # 12/18 手本：2枚目から地図の箱ばかり → 光・イルミ以外（マーケット・コンサート等）は、会場の写真（目で選んだ・出どころ付き venue_photos）を借りる。光の催しに昼の建物は使わない（夜の写真だけの決まり）
    VP = {}
    for vp in (("..", "tools", "new", "venue_photos.json"), ("..", "data", "venue_photos.json")):
        try: VP = json.load(open(os.path.join(L, *vp), encoding="utf-8")); break
        except Exception: pass
    VK = sorted((k for k in VP if len(k) >= 4 and VP[k].get("img") and VP[k].get("cr") and os.path.exists(os.path.join(L, "assets", "ph", "m", VP[k]["img"])) and VP[k]["img"] not in ("7fd0e104.webp",)), key=len, reverse=True)
    def _vp(x):
        if x.get("im") or re.search(r"イルミ|光|ライト|ルミナ|ナリエ|点灯|ルーチェ|ファンタジー|Fantasy|ILLUMI", x["t"]): return x
        w = " ".join(str(x.get(k) or "") for k in ("v", "a", "t"))
        k = next((k for k in VK if k in w), None)
        return dict(x, im=VP[k]["img"], crb=VP[k]["cr"] + "・会場の写真") if k else x
    items = [_vp(x) for x in items]
    NOIMG = {"162eb27e.webp"}  # 文字の入った画像（スマホの日付・看板の字）はカードに使わない
    items = [dict(x, im="") if x.get("im") in NOIMG else x for x in items]
    days = [today + datetime.timedelta(n) for n in range((xd - today).days + 1)]
    rows, undated = [], []
    for x in items:
        pr = period(x, today)
        od = [] if unsure(x) else [dd for dd in days if is_open(x, dd, ks, pr)]
        (rows if od else undated).append((x, pr, od))
    if len(rows) < 8: return False
    def cardx(x, pr, od):
        s, e = pr[:2] if pr else (None, None)
        pt = dict((r[0], r[1]) for r in x.get("rows") or [] if len(r) > 1).get("期間", "")
        l1 = re.sub(r"20\d\d/", "", pt) if pt and len(pt) <= 26 else (f"{s.month}/{s.day}〜{e.month}/{e.day}" if s and e and s != e else (f"{s.month}/{s.day}（{WD[s.weekday()]}）だけ" if s else dict((r[0], r[1]) for r in x.get("rows") or [] if len(r) > 1).get("期間", "")))
        fr = x.get("f") and not paid(x)
        bd = "無料" if fr else ""
        mp = where(x, TW, OD) if not x.get("im") else None
        pc = None
        if not x.get("im") and not mp:
            pt = [pxy(t) for t in TW if t["p"] == x.get("p")] or [pxy(t) for t in TW]
            pc = ((sum(a for a, b in pt) / len(pt), sum(b for a, b in pt) / len(pt)), 120)
        h = x.get("sp") or "/christmas"
        c = F.card(h, x["t"], l1, x.get("v") or x.get("a") or "", bd=bd, img=("/assets/ph/m/" + x["im"]) if x.get("im") else "",
                   mp=(*mp[0], mp[1]) if mp else ((*pc[0], pc[1]) if pc else None), p=x.get("p", ""), q=" ".join(str(x.get(k) or "") for k in ("t", "v", "a", "hk")), f="free" if fr else "", kk="o")
        if not x.get("im") and not mp:  # 場所が市まで分からない：府県の地図（点なし）
            c = c.replace('<div class="ph mp">', '<div class="ph mp pf">', 1)
        return c.replace('<a class="c"', f'<a class="c" data-days="{" ".join(dd.isoformat() for dd in od)}" data-fr="{"1" if fr else ""}"', 1)
    rows.sort(key=lambda r: (0 if r[0].get("im") else 1, r[1][1] if r[1] else xd, r[0]["t"]))
    cnt = {dd: sum(1 for r in rows if dd in r[2]) for dd in days}
    strip = "".join(f'<button type="button" data-d="{dd.isoformat()}" aria-pressed="{"true" if i == 0 else "false"}" class="{"on" if i == 0 else ""}{" we" if dd.weekday() >= 5 else ""}{" xd" if dd == xd else ""}">'
                    f'<span>{"きょう" if i == 0 else WD[dd.weekday()]}</span><b>{dd.day}</b><em>{cnt[dd]}件</em></button>' for i, dd in enumerate(days))
    pfs = [p for p in F.PREF if any(r[0].get("p") == p for r in rows)] if region == "関西" else sorted({r[0].get("p") for r in rows if r[0].get("p")}, key=lambda p: -sum(1 for r in rows if r[0].get("p") == p))
    chips = '<button type="button" class="xk on" data-x="all" aria-pressed="true">すべて</button>' + "".join(
        f'<button type="button" class="xk" data-x="p:{p}" aria-pressed="false">{p}</button>' for p in pfs) + '<button type="button" class="xk" data-x="free" aria-pressed="false">無料だけ</button>'
    left = (xd - today).days
    # 頭の写真：明るい昼で、下のカードに出ない写真（手本スレッドの採点：同じ写真が2回出る）。関西＝神戸港
    HERO = {"関西": ("d2913a56.webp", "神戸港", "663highland（CC BY 2.5・Wikimedia Commons）")}
    im, cr = None, ""
    if region in HERO:
        h_ = HERO[region]; im = {"im": h_[0], "t": h_[1]}; cr = h_[2]
    n = len(rows) + len(undated)
    hero = ((f'<div class="hero xh"><img src="/assets/ph/m/{E(im["im"])}" alt="" width="390" height="300" fetchpriority="high">'
             + '<a class="hb" href="/odekake" aria-label="おでかけへ戻る"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></a>'
             + '</div>') if im else "") + (
            f'<div class="sheet{"" if im else " np"}"><p class="eyebrow">{region}のクリスマス</p><h1>マーケットと催し {n}件</h1><p class="sub">期間と開く日は、公式の案内で確かめた物だけ</p>'
            f'<p class="cd" id="cd" data-x="{xd.isoformat()}"><b>{"きょう" if left == 0 else f"あと{left}日"}</b><span>{"クリスマス当日" if left == 0 else "クリスマスまで"}</span></p></div>')
    body = (F.defs(MAP) + '<div class="blk xs">'
            f'<p class="xl0">日にちを押すと、その日に開いている所だけ</p><div class="ds" role="toolbar" aria-label="日にち">{strip}</div>'
            f'<div class="xc" role="toolbar" aria-label="絞り込み">{chips}</div></div>'
            f'<div class="blk"><div class="sh"><h2 id="xh">きょう {days[0].month}/{days[0].day}（{WD[days[0].weekday()]}）に行ける</h2><span class="more"><span id="xn">{cnt[days[0]]}</span>件</span></div>'
            f'<div class="xg" id="xl">{"".join(cardx(*r) for r in rows)}</div><p class="none2" id="x0" hidden>この日に開いている所はありません。ほかの日を押してください。</p></div>')
    ev = [r for r in rows if xd - datetime.timedelta(1) in r[2] and xd in r[2]]
    if ev and xd - datetime.timedelta(1) >= today:
        body += F.sec(f"12/24・25も開いている", [cardx(*r).replace(' data-days="', ' data-x2="', 1) for r in ev], f"{len(ev)}件")
    if undated:
        body += F.sec("日にちは公式で確かめて", [cardx(x, pr, []) for x, pr, od in undated], f"{len(undated)}件")
    body += ('<p class="src">期間・時間・料金は各公式の案内から（12月の開く日は開催日の表で確かめた物）。'
             '「無料」は入場が無料で、有料の例外が書かれていない物だけ。お出かけ前に公式を確かめてください。'
             + (f'上の写真：{E(im["t"][:30])}（{E(cr[:80])}）' if im and cr else "")
             + "".join(f'／写真：{E(x["t"][:24])}（{E(x["crb"][:80])}）' for x in items if x.get("crb")) + '</p>')
    js = ('<script>(function(){var D=document,B=[].slice.call(D.querySelectorAll(".ds button")),C=[].slice.call(D.querySelectorAll("#xl .c")),X=[].slice.call(D.querySelectorAll(".xc .xk")),'
          'h=D.getElementById("xh"),nn=D.getElementById("xn"),z=D.getElementById("x0"),W="日月火水木金土",day=B[0]&&B[0].dataset.d,f="all";'
          'var T=new Date();T.setHours(0,0,0,0);var t0=T.getFullYear()+"-"+("0"+(T.getMonth()+1)).slice(-2)+"-"+("0"+T.getDate()).slice(-2);'
          'B.forEach(function(b){if(b.dataset.d<t0)b.remove()});B=B.filter(function(b){return b.dataset.d>=t0});if(B[0]){day=B[0].dataset.d;B[0].querySelector("span").textContent="きょう"}'
          'var cd=D.getElementById("cd");if(cd){var L=Math.round((new Date(cd.dataset.x+"T00:00")-T)/864e5);if(L>=0)cd.querySelector("b").textContent=L?"あと"+L+"日":"きょう"}'
          'function go(){var n=0;C.forEach(function(c){var ok=(" "+c.dataset.days+" ").indexOf(" "+day+" ")>=0&&(f==="all"||(f==="free"?c.dataset.fr:"p:"+c.dataset.p===f));c.hidden=!ok;if(ok)n++});'
          'nn.textContent=n;z.hidden=n>0;var d=new Date(day+"T00:00");h.textContent=(day===t0?"きょう ":"")+(d.getMonth()+1)+"/"+d.getDate()+"（"+W[d.getDay()]+"）に行ける";'
          'B.forEach(function(b){var o=b.dataset.d===day;b.classList.toggle("on",o);b.setAttribute("aria-pressed",o)});X.forEach(function(b){var o=b.dataset.x===f;b.classList.toggle("on",o);b.setAttribute("aria-pressed",o)})}'
          'B.forEach(function(b){b.onclick=function(){day=b.dataset.d;go()}});X.forEach(function(b){b.onclick=function(){f=(f===b.dataset.x)?"all":b.dataset.x;go()}});'
          'var q=/[?&]d=(\\d{4}-\\d\\d-\\d\\d)/.exec(location.search);if(q&&B.some(function(b){return b.dataset.d===q[1]}))day=q[1];go()})();</script>')
    out = F.render(path, L, ver, "christmas", page, f"{region}のクリスマス", "", [], body + js, hero=hero)
    s = open(path, encoding="utf-8").read().replace('<body class="v2l v2f tomei"', '<body class="v2l v2f tomei nohead xmas"', 1)
    open(path, "w", encoding="utf-8").write(__import__("v2fudo").nf_split(s))
    return out


# ---- 初売り（/hatsuuri）第7版（hatsu7・gen7c.py）----
_DSPEC = re.compile(r"^(?:(元日)|(\d{1,2})/(\d{1,2})((?:・(?:\d{1,2}/)?\d{1,2})*)(?:〜(?:(\d{1,2})/)?(\d{1,2}))?)")
_TM = re.compile(r"(\d{1,2}):(\d\d)")


def _clauses(t):
    t = t.replace("（", "(").replace("）", ")")
    t = re.sub(r"\([^)]*\)", "", t)  # かっこの中（L.O. など）は読まない
    return [c.strip() for c in re.split(r"[、。；;]|・(?=\d{1,2}/\d)|／", t) if c.strip()]


def _dates(m, Y):
    """日付の書き方 → 1/1〜1/3 のうち当たる日（1・2・3）"""
    if m.group(1): return {1}
    mo, d0 = int(m.group(2)), int(m.group(3))
    out = set()
    if mo == 1: out.add(d0)
    for v in re.findall(r"・(?:(\d{1,2})/)?(\d{1,2})", m.group(4) or ""):
        if int(v[0] or mo) == 1: out.add(int(v[1]))
    if m.group(6):
        mo2, d2 = int(m.group(5) or mo), int(m.group(6))
        a = datetime.date(Y - 1 if mo == 12 else Y, mo, d0); b = datetime.date(Y - 1 if mo2 == 12 else Y, mo2, d2)
        for k in (1, 2, 3):
            if a <= datetime.date(Y, 1, k) <= b: out.add(k)
    return {k for k in out if k in (1, 2, 3)}


def nenshi(x, Y):
    """{1: "9:00" or "休", 2: …, 3: …}。日付と時刻が同じ文の中に書かれている時だけ（分からない日は入れない）"""
    rw = dict((r[0], r[1]) for r in x.get("rows") or [] if len(r) > 1)
    out = {}
    for key in ("元日・1/2", "年始の営業", "初売り"):
        for c in _clauses(rw.get(key, "")):
            m = _DSPEC.match(c)
            if not m: continue
            ds = _dates(m, Y); rest = c[m.end():]
            if not ds: continue
            if re.search(r"休|定休|閉", rest[:12]): st = "休"
            else:
                t = _TM.search(rest[:16])
                if not t or "以降" in rest[:t.start()] or "から通常" in rest: continue
                st = f"{int(t.group(1))}:{t.group(2)}"
            for k in ds: out.setdefault(k, st)
    return out


def fuku_deadline(x, today):
    """福袋の申し込みの締め切り（「12/20 20時まで」「12/25 10:00まで」のように日付のすぐ後が まで の物だけ）"""
    rw = dict((r[0], r[1]) for r in x.get("rows") or [] if len(r) > 1)
    best = None
    for m in re.finditer(r"(?:(20\d\d)/)?(\d{1,2})/(\d{1,2})(?:\([月火水木金土日]\))?\s*(?:(\d{1,2})(?::(\d\d)|時))?\s*まで", rw.get("福袋", "")):
        if "一部" in re.split(r"[、。]", rw.get("福袋", "")[:m.start()])[-1]: continue
        mo, dd = int(m.group(2)), int(m.group(3))
        y = int(m.group(1) or (today.year + (1 if mo < today.month - 1 else -1 if mo - today.month > 6 else 0)))
        try: dt = datetime.date(y, mo, dd)
        except ValueError: continue
        if dt < today: continue
        tm = (f"{int(m.group(4))}:{m.group(5) or '00'}") if m.group(4) else ""
        if not best or dt < best[0]: best = (dt, tm)
    return best


BAG = '<path d="M6 8h12l-1 12H7z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>'
BLD = '<path d="M4 20V9l8-5 8 5v11"/><path d="M9 20v-6h6v6"/>'


def hatsu(path, L, ver, region="関西"):
    if not os.path.exists(path): return False
    page = open(path, encoding="utf-8").read()
    if 'data-v2="1"' in page: return False
    d = F._data(page); items = d.get("items") or []
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    Y = today.year + 1 if today.month >= 7 else today.year
    nd = datetime.date(Y, 1, 1)
    if len(items) < 50 or today > datetime.date(Y, 1, 3): return False
    WD = "月火水木金土日"
    rows = []
    for x in items:
        p = x.get("p", "")
        if region == "関西" and p not in F.PREF: continue
        if region != "関西" and (not p or len(p) > 4 or p == "全国"): continue
        rows.append((x, nenshi(x, Y)))
    try:
        TWN = sorted({(t["s"], t["p"]) for t in json.load(open(os.path.join(L, "assets", "towns.json"), encoding="utf-8")) if len(t.get("s", "")) >= 3 and not t["s"].endswith("区")}, key=lambda r: -len(r[0]))
    except Exception:
        TWN = []
    def city(x):  # 市町の名前は街の表にある名前だけ（文から切り出すと「内店（庄内西町」のように崩れる）。無ければ府県
        txt = " ".join(str(x.get(k) or "") for k in ("mq", "v", "a"))
        for n, p in TWN:
            if p == x.get("p") and n in txt: return n
        return x.get("p", "")
    def tline(k):
        L_ = [(x, o[k]) for x, o in rows if o.get(k) and o[k] != "休"]
        L_.sort(key=lambda r: (tuple(int(v) for v in r[1].split(":")), r[0]["t"]))
        return L_
    seg, tabs = "", ""
    for k in (1, 2, 3):
        dk = datetime.date(Y, 1, k)
        lab = f"1/{k}（{WD[dk.weekday()]}）" + ("元日" if k == 1 else "")
        L_ = tline(k); n_closed = sum(1 for x, o in rows if o.get(k) == "休")
        seg += f'<button type="button" data-k="{k}"{" class=on" if k == 1 else ""} aria-pressed="{"true" if k == 1 else "false"}">{lab}</button>'
        rr = "".join(f'<a href="{E(x.get("sp") or "#")}" data-p="{E(x.get("p", ""))}"{" hidden" if i >= 12 else ""}><time>{t}</time>'
                     f'<div><b>{E(x["t"])}</b><small>{E(city(x))}</small></div></a>' for i, (x, t) in enumerate(L_))  # 12/18 手本 recheck5：1/3 は118店あり80で切ると日本橋・柏高島屋が出なかった → 全部
        tabs += (f'<div class="tbl" data-k="{k}"{"" if k == 1 else " hidden"}>{rr}'
                 + (f'<button type="button" class="mo" data-l="もっと見る（{len(L_) - 12}件）">もっと見る（{len(L_) - 12}件）</button>' if len(L_) > 12 else "")
                 + f'<p class="src">この日に開く時刻が公式に書かれた {len(L_)}店・休みは {n_closed}店</p></div>')
    first = tline(1)
    try:  # 12/18 ホーム v6 の年末年始「元日はN店・早いのは〇〇 7:30」（v2list.home6 が読む）
        json.dump({"n1": len(first), "f1": first[0][0]["t"] if first else "", "t1": first[0][1] if first else "", "day": today.isoformat()},
                  open(os.path.join(L, "shin", "nenshi.json"), "w", encoding="utf-8"), ensure_ascii=False)
    except Exception: pass
    fk = [(x, fuku_deadline(x, today)) for x, o in rows]
    fk = sorted([(x, f) for x, f in fk if f], key=lambda r: (r[1][0], r[0]["t"]))[:12]
    if len(fk) < 3: fk = []  # 少ない時は段を出さない（一部の品だけの締め切りを全体の締め切りに見せない）
    dl = "".join(f'<div class="dc"><span class="ato">あと<span>{(f[0] - today).days}</span>日</span><span class="dn">{E(x["t"])}</span>'
                 f'<small>{f[0].month}/{f[0].day}{(" " + f[1]) if f[1] else ""}まで・福袋の申し込み</small></div>' for x, f in fk)
    left = (nd - today).days
    kh = region == "関西"  # 頭の写真（明るい昼のモール）は関西だけ。関東は写真なしの白いカード
    hero = (('<div class="hero xh"><img src="/assets/ph/m/8051bba2.webp" alt="" width="390" height="292" fetchpriority="high">'
            '<a class="hb" href="/odekake" aria-label="おでかけへ戻る"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></a></div>') if kh else "") + (
            f'<div class="sheet{"" if kh else " np"}"><p class="eyebrow">{region}の初売り・福袋</p><h1>{len(rows)}店の元日と三が日</h1>'
            f'<p class="cd" id="cd" data-x="{nd.isoformat()}"><b>{"きょう" if left == 0 else f"あと{left}日"}</b><span>元日まで</span></p>'
            + (f'<p class="cd2">いちばん早い店は 1/1 {first[0][1]}</p>' if first else "") + '</div>')
    body = '<div class="blk xs">'
    if dl:
        body += f'<div class="sh"><h2>福袋、申し込みの締め切り</h2><span class="more">{len(fk)}件</span></div><div class="row">{dl}</div>'
    pfs = [p for p in F.PREF if any(x.get("p") == p for x, o in rows)] if region == "関西" else sorted({x.get("p") for x, o in rows}, key=lambda p: -sum(1 for x, o in rows if x.get("p") == p))
    body += ('<div class="sh" style="margin-top:18px"><h2>開く時刻、早い順</h2></div>'
             f'<div class="xc hs" role="group" aria-label="日にち">{seg}</div>'
             '<div class="xc hp" role="toolbar" aria-label="府県"><button type="button" class="xk on" data-x="all" aria-pressed="true">すべて</button>'
             + "".join(f'<button type="button" class="xk" data-x="{p}" aria-pressed="false">{p}</button>' for p in pfs) + '</div>'
             f'<div class="tbx">{tabs}</div></div>'
             '<p class="src">時刻と締め切りは各店の公式の案内から。「公式で確認」の店は入れていません。お出かけ前に公式を確かめてください。'
             + ('上の写真：イオンモール橿原（Nankou Oronain・CC BY-SA 3.0・Wikimedia Commons）' if kh else '') + '</p>')
    js = ('<script>(function(){var D=document,S=[].slice.call(D.querySelectorAll(".hs button")),P=[].slice.call(D.querySelectorAll(".hp .xk")),T=[].slice.call(D.querySelectorAll(".tbl")),k="1",p="all",open={};'
          'var cd=D.getElementById("cd");if(cd){var t=new Date();t.setHours(0,0,0,0);var L=Math.round((new Date(cd.dataset.x+"T00:00")-t)/864e5);if(L>=0)cd.querySelector("b").textContent=L?"あと"+L+"日":"きょう"}'
          '[].slice.call(D.querySelectorAll(".dc .ato span")).forEach(function(){});'
          'function go(){T.forEach(function(t){var on=t.dataset.k===k;t.hidden=!on;if(!on)return;var n=0;[].slice.call(t.querySelectorAll("a")).forEach(function(a){var ok=p==="all"||a.dataset.p===p;if(ok)n++;a.hidden=!ok||(!open[k]&&n>12)});var m=t.querySelector(".mo");if(m){m.style.display=n<=12?"none":"";m.textContent=open[k]?"閉じる":"もっと見る（"+(n-12)+"件）"}});'
          'S.forEach(function(b){var o=b.dataset.k===k;b.classList.toggle("on",o);b.setAttribute("aria-pressed",o)});P.forEach(function(b){var o=b.dataset.x===p;b.classList.toggle("on",o);b.setAttribute("aria-pressed",o)})}'
          'S.forEach(function(b){b.onclick=function(){k=b.dataset.k;go()}});P.forEach(function(b){b.onclick=function(){p=b.dataset.x;go()}});'
          'T.forEach(function(t){var m=t.querySelector(".mo");if(m)m.onclick=function(){open[k]=open[k]?0:1;go();if(!open[k])t.scrollIntoView({block:"start"})}});go()})();</script>')
    out = F.render(path, L, ver, "hatsuuri", page, f"{region}の初売り・福袋", "", [], body + js, hero=hero)
    s = open(path, encoding="utf-8").read().replace('<body class="v2l v2f tomei"', '<body class="v2l v2f tomei nohead xmas hatsu"', 1)
    open(path, "w", encoding="utf-8").write(__import__("v2fudo").nf_split(s))
    return out


def run_kanto(L, ver):
    """関東（akari site/・平たい置き場）：クリスマス"""
    try:
        return {"christmas": xmas(os.path.join(L, "christmas.html"), L, ver, "関東"), "hatsuuri": hatsu(os.path.join(L, "hatsuuri.html"), L, ver, "関東")}
    except Exception as e:
        return {"christmas": "×" + repr(e)[:120]}


def run(L, ver):
    out = {}
    for nm, fn in (("christmas", xmas), ("hatsuuri", hatsu)):
        try:
            out[nm] = fn(os.path.join(L, "shin", nm + ".html"), L, ver)
        except Exception as e:
            out[nm] = "×" + repr(e)[:120]
    return out
