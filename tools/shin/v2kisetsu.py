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
    """(s, e)。s/e が無い時は「期間」の行（M/D〜YYYY/M/D）から。特定日・ほかの書き方は None"""
    s, e = _D(x.get("s")), _D(x.get("e"))
    if s and e and s <= e: return s, e
    rw = dict((r[0], r[1]) for r in x.get("rows") or [] if len(r) > 1)
    t = rw.get("期間", "")
    if "特定日" in t: return None
    m = re.match(r"\s*(?:(\d{4})/)?(\d{1,2})/(\d{1,2})〜(?:(\d{4})/)?(\d{1,2})/(\d{1,2})", t)
    if not m: return None
    y1 = int(m.group(1) or (today.year if int(m.group(2)) >= 7 or today.month < 7 else today.year + 1))
    s = datetime.date(y1, int(m.group(2)), int(m.group(3)))
    y2 = int(m.group(4) or (y1 if int(m.group(5)) >= int(m.group(2)) else y1 + 1))
    e = datetime.date(y2, int(m.group(5)), int(m.group(6)))
    return (s, e) if s <= e else None


WDS = "月火水木金土日"


def dow_only(x):
    """「金土日祝・…」「土日のみ」のように曜日だけ開く物（「1・2月は土日祝のみ」のように月の付いた物は数えない＝その月だけの決まり）"""
    rw = dict((r[0], r[1]) for r in x.get("rows") or [] if len(r) > 1)
    for t in (rw.get("時間", ""), rw.get("期間", ""), x.get("hk") or ""):
        m = re.match(r"\s*([月火水木金土日]{1,6})(祝)?(?:日)?(?:のみ|だけ|[・、（(／/ ])", t)
        if m and not re.match(r"\s*平日", t): return {WDS.index(c) for c in m.group(1)}
        m = re.search(r"(?<![0-9０-９]月は)(?<!月は)([月火水木金土日]{1,6})祝?(?:のみ|だけ)", t)
        if m and not re.search(r"\d+(?:・\d+)*月は[^、。]*" + m.group(0), t): return {WDS.index(c) for c in m.group(1)}
    return None


def is_open(x, day, ks, pr):
    if not pr or not (pr[0] <= day <= pr[1]): return False
    k = ks.get(re.sub(r"\s+", "", x["t"]))
    dw = dow_only(x)
    if dw is not None and day.weekday() not in dw: return False  # 祝日は12/17〜25に無い（年末の別の季節で使う時は祝日の表を足す）
    if not k: return True
    iso = day.isoformat()
    if k.get("ima") is False: return False
    if "days" in k: return iso in k["days"]
    if k.get("from") and iso < k["from"] or k.get("to") and iso > k["to"]: return False
    if "dow" in k and "土日" in k["dow"]: return day.weekday() >= 5
    if "months" in k:
        return day.day in (k["months"].get(str(day.month)) or [])
    if iso in (k.get("yasumi") or []): return False
    return True


def paid(x):
    rw = dict((r[0], r[1]) for r in x.get("rows") or [] if len(r) > 1)
    return bool(re.search(r"\d[\d,]*円|有料|別料金|入園料|入館料", rw.get("入場料", "") + " " + (x.get("hk") or "")))


def where(x, TW, OD):
    """地図の点：おでかけの同じ題の xy → 文の中の市区町村名（市・区・町の名前そのもの→語幹）→ 無し"""
    if x["t"] in OD: return OD[x["t"]], 60
    txt = " ".join(str(x.get(k) or "") for k in ("v", "mq", "t", "a"))
    best = None
    for t in TW:
        if t["p"] != x.get("p"): continue
        for nm, sc in ((t["n"], 3), (t["s"], 2 if not t["s"].endswith("区") else 0), (re.sub(r"[市町村]$", "", t["s"]), 1 if len(t["s"]) >= 3 and not t["s"].endswith("区") else 0)):
            if sc and nm and nm in txt and (not best or (sc, len(nm)) > best[0]):
                best = ((sc, len(nm)), F.xy(t), 26 if t["n"].endswith("区") else 60)
    return (best[1], best[2]) if best else None


def xmas(path, L, ver, region="関西"):
    if not os.path.exists(path): return False
    page = open(path, encoding="utf-8").read()
    if 'data-v2="1"' in page: return False
    d = F._data(page); items = d.get("items") or []
    today = datetime.date.today()
    xd = datetime.date(today.year, 12, 25)
    if not items or today > xd: return False
    MAP, _ = F._lab(L)
    if not MAP: return False
    ks = {}
    for kp in (("..", "tools", "kaisaibi.json"), ("..", "data", "kaisaibi.json")):  # 関西 tools/・関東 data/
        try: ks = {re.sub(r"\s+", "", a): b for a, b in json.load(open(os.path.join(L, *kp), encoding="utf-8")).items()}; break
        except Exception: pass
    TW = [t for t in json.load(open(os.path.join(L, "assets", "towns.json"), encoding="utf-8")) if t.get("la")]
    OD = {}
    try:
        OD = {o["t"]: tuple(o["xy"]) for o in (F._data(open(os.path.join(L, "shin", "_old", "odekake.html"), encoding="utf-8").read()).get("items") or []) if o.get("xy")}
    except Exception: pass
    days = [today + datetime.timedelta(n) for n in range((xd - today).days + 1)]
    rows, undated = [], []
    for x in items:
        pr = period(x, today)
        od = [dd for dd in days if is_open(x, dd, ks, pr)]
        (rows if od else undated).append((x, pr, od))
    if len(rows) < 8: return False
    def cardx(x, pr, od):
        s, e = pr if pr else (None, None)
        pt = dict((r[0], r[1]) for r in x.get("rows") or [] if len(r) > 1).get("期間", "")
        l1 = re.sub(r"20\d\d/", "", pt) if pt and len(pt) <= 26 else (f"{s.month}/{s.day}〜{e.month}/{e.day}" if s and e and s != e else (f"{s.month}/{s.day}（{WD[s.weekday()]}）だけ" if s else dict((r[0], r[1]) for r in x.get("rows") or [] if len(r) > 1).get("期間", "")))
        fr = x.get("f") and not paid(x)
        bd = "無料" if fr else ""
        mp = where(x, TW, OD) if not x.get("im") else None
        pc = None
        if not x.get("im") and not mp:
            pt = [F.xy(t) for t in TW if t["p"] == x.get("p")] or [F.xy(t) for t in TW]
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
    pfs = [p for p in F.PREF if any(r[0].get("p") == p for r in rows)]
    chips = '<button type="button" class="xk on" data-x="all" aria-pressed="true">すべて</button>' + "".join(
        f'<button type="button" class="xk" data-x="p:{p}" aria-pressed="false">{p}</button>' for p in pfs) + '<button type="button" class="xk" data-x="free" aria-pressed="false">無料だけ</button>'
    left = (xd - today).days
    HB = ["b52ba8a6", "379ffe6f"]  # 明るい昼の写真だけ（透明感の決まり4）：中之島公会堂・馬見の花
    im = next((r[0] for h in HB for r in rows if (r[0].get("im") or "").startswith(h)), None)
    cr = ""
    if im:
        for o in (F._data(open(os.path.join(L, "shin", "_old", "odekake.html"), encoding="utf-8").read()).get("items") or []) if os.path.exists(os.path.join(L, "shin", "_old", "odekake.html")) else []:
            if o.get("im") == im["im"] and o.get("cr"): cr = o["cr"]; break
    n = len(rows) + len(undated)
    hero = ((f'<div class="hero xh"><img src="/assets/ph/m/{E(im["im"])}" alt="" width="390" height="300" fetchpriority="high">' if im else '<div class="hero xh">')
            + '<a class="hb" href="/odekake" aria-label="おでかけへ戻る"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></a>'
            + '</div>'
            f'<div class="sheet"><p class="eyebrow">{region}のクリスマス</p><h1>マーケットと催し {n}件</h1><p class="sub">期間と開く日は、公式の案内で確かめた物だけ</p>'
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
             + (f'上の写真：{E(im["t"][:30])}（{E(cr[:80])}）' if im and cr else "") + '</p>')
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
    open(path, "w", encoding="utf-8").write(s)
    return out


def run(L, ver):
    out = {}
    for nm, fn in (("christmas", xmas),):
        try:
            out[nm] = fn(os.path.join(L, "shin", nm + ".html"), L, ver)
        except Exception as e:
            out[nm] = "×" + repr(e)[:120]
    return out
