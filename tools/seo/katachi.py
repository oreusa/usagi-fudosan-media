"""12/8 owner「進展なさすぎ」→ 1件ページの形をそろえる（12/9 の一新の計画の1つ目）。
季節の1件ページ（初詣・年越し・クリスマス・初売り・年末年始・変わる日）の一番上の表を、
どのページも同じ順「いつ・時間・料金・予約・最寄り駅・駐車場・終わる日」にそろえ、
はじめの説明文・カレンダーに入れる・よくある質問・次の一歩（わたしの街）を足す。
分からない欄は「公式で確認」（うすい字）。数字や時間はページにある物と夜の【夜 アクセス】等（tsuika.py が入れた節）からだけ取る。作らない。
ページは <article> と <script id="d">（doc.js が開いた時にこちらで描き直す）の2か所に同じ中身があるので両方を直す。
何度回しても同じ（元の表は section の data-o に持つ）。tsuika.py のあと、usuku（薄いページ）の前に回す。
使い方: python3 katachi.py <links か site>
関西 usagi tools/seo/katachi.py ＝ 関東 akari scripts/katachi.py（写し。片方を直したら cp）"""
import html, json, os, re, sys, urllib.parse as up

R = sys.argv[1]
E = lambda s: html.escape(str(s or ""), quote=True)
NA = "公式で確認"
SEGS = ("hatsumode", "toshikoshi", "christmas", "hatsuuri", "nenmatsu", "kawaru")
PLACE = ("hatsumode", "toshikoshi", "christmas", "hatsuuri")
# 12/17 夜の提案 #17：公式が営業時刻だけ（初売りの企画・福袋の記載なし）の店は「初売り」と呼ばず「年始の営業」
EIGYO = re.compile(r"企画[^。]*(記載なし|確認できず|なし)|記載なし|確認できず")
NEN = False  # 12/22 夜の指摘：年始の営業時間だけが分かっている店（初売りも福袋も公式に無い）を「初売り・福袋です」「初売り：店名」の暦で出していた → 「年始の営業」と呼ぶ
def hatsu_sugi(x, hi):
    """初詣の1か所のページで、もう過ぎた事だけの欄か（1/2 からは「いつ 大晦日の夜から」・日ごとの表と同じ「時間」を出さない）"""
    k, v = x
    if kyou() < "2027-01-02": return False
    if k == "いつ": return bool(re.match(r"大晦日|元日|12/31|1/1(?!\d)", v)) and not re.search(r"[〜～]\s*1/\d|まで", v)
    days = [int(a or b) for a, b in re.findall(r"1/(?:\d+〜)?(\d+)|(?<![\d/])(\d{1,2})日", v)]
    saki = [int(m) for a, _ in hi for m in re.findall(r"^1/(\d+)", a)]
    return k == "時間" and bool(saki and days) and max(d for d in days if d < 30) <= max(saki) if [d for d in days if d < 30] else False


def kasanaru(x, hi):
    """初売りの1館のページで、日ごとの表（hi）にもう書いてある欄か。表に無い日・売り場の話がある欄は残す"""
    k, v = x
    if k not in ("いつ", "初日の時間", "元日・1/2", "初売り", "年始の営業"): return False
    hyou = " ".join(a + b for a, b in hi)
    hi_days = [int(m) for m in re.findall(r"1/(\d+)", hyou)]
    days = [int(m) for m in re.findall(r"1/(\d+)", v)] + [int(m) for m in re.findall(r"[〜・](\d{1,2})(?![\d:時/])", v)]
    if not hi_days or (days and max(days) > max(hi_days)): return False
    return all(w in hyou for w in re.findall(r"食品|専門店|レストラン|フードコート|物販|飲食|地下|\d階|\d+F|[一-龥ァ-ヶー]{2,}館|福袋|整理券|抽選|セール", v))


def nen(rv): return "年始の営業" in rv or (not re.search(r"\d", rv.get("初売り", "")) and not known(rv.get("福袋", "")))
# 1/1 飲食・遊びのチェーンは「初売り・福袋」ではなく、お正月の営業時間（元日の時間が先）で見せる。スシローが「初売りは1/2・福袋はランチ無し」になっていた
GOHAN = re.compile(r"^(スシロー|くら寿司|かっぱ寿司|ガスト・|ココス|ロイヤルホスト|丸亀製麺|デニーズ|和食さと|ラウンドワン)[^（]*（(関西|関東)の店）$")
def gohan(h1, rv):
    """→ (そろえた欄, 頭の文, よくある質問)"""
    g, a, f, c = (next((rv[k] for k in ks if known(rv.get(k))), "") for ks in (("元日・1/2",), ("初売り", "年始の営業"), ("福袋",), ("閉店時刻", "12/31の閉店")))
    if "記載なし" in f: f = ""
    rows = [("元日・1/2", g), ("そのあと", a)] + ([("お正月の注意", f)] if f else []) + ([("大晦日", c)] if c else [])
    ld = f"{h1}の、2027年のお正月の営業時間です。" + "".join(x + "。" for x in (re.split(r"。(?![^（]*）)", g)[0], a if re.match(r"1/|お正月", a) else f"1/2からは{a}" if a else "", f) if x)
    qa = [(q, v) for q, v in ((f"{h1}は元日（1/1）に開いてる？", g), ("1/2からの時間は？", a), ("大晦日（12/31）は何時まで？", c), ("お正月は料金やランチが変わる？", f)) if v]
    return rows, ld, qa
LBL = {"hatsumode": "初詣", "toshikoshi": "年越し・除夜の鐘", "christmas": "クリスマスの催し", "hatsuuri": "初売り・福袋", "nenmatsu": "年末年始のごみと役所", "kawaru": "変わる予定"}
SITE = "TOWN NOTE" if os.path.basename(os.path.abspath(R)) == "links" else "LIFE NOTE"
HOST = "https://kansai.townnote.app" if SITE == "TOWN NOTE" else "https://kanto.townnote.app"
try:
    _m = json.load(open(os.path.join(R, "shin", "mine.json"), encoding="utf-8"))["tw"]
    MINE = sorted(((t[0], t[1]) for t in _m), key=lambda x: -len(x[0]))
except Exception:
    MINE = []

SEC = re.compile(r'<section class="dsec osp"( data-kt="1" data-o="[^"]*")?>(.*?)</section>', re.S)
BIG = re.compile(r'<div class="big">((?:<div class="w[^"]*"[^>]*><span>.*?</span><b>.*?</b></div>)*)</div>', re.S)
ROW = re.compile(r'<div class="w[^"]*"[^>]*><span>(.*?)</span><b>(.*?)</b></div>', re.S)
KT = re.compile(r'<p class="dtx olead kt">.*?</p>|<a class="dbtn2 kt"[^>]*>.*?</a>|<section class="dsec" data-kt="(faq|nx)">.*?</section>(<script type="application/ld\+json" data-kt="1">.*?</script>)?', re.S)
un = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def cl(v):
    """「不明」「当年条件」の区切りは外す（分からない事は書かない）"""
    if not v or "不明" not in v: return v
    return "、".join(c for c in re.split(r"[、]", v) if not re.search(r"不明", c)).strip("、 ") or NA


def known(v): return bool(v) and NA not in v[:6] and v not in ("不明", "-", "—")


YOYAKU = r"予約|整理券|申込|申し込み|抽選(?!会|券)"  # 12/24 変さがし：買った人が当日に引く「大抽選会」を「予約はいる？」の答えにしていた


def clause(v, pat):
    """v の中で pat を含む区切り（、。・/）を1つ返す"""
    for c in re.split(r"[、。；;]|(?<!\d)/|/(?!\d)", v or ""):  # 12/15 変さがし：「正月（1/1〜1/7）」が「正月（1」で切れていた＝日付の / では切らない
        if re.search(pat, c):
            c = c.strip()
            i, z = c.rfind("（"), c.rfind("）")
            return c[:i].rstrip() if i > z and i > 0 and re.search(pat, c[:i]) else c  # 12/24 変さがし：「大抽選会（…抽選券1枚」＝（）の中の「。」で切れて、閉じるかっこが無い → （の前まで
    return ""


def md(v):
    m = re.findall(r"(?:(20\d\d)/)?(\d{1,2})/(\d{1,2})", v or "")
    return [(int(y) if y else None, int(a), int(b)) for y, a, b in m if 1 <= int(a) <= 12 and 1 <= int(b) <= 31]


def toshi_owari(j):
    """12/22 夜：USJ は 1/1 21:00、丹後王国は 0:30 閉門なのに、どれも「元日の朝まで」と書いていた → 終わりの時刻が1つに読める時はその時刻を書く"""
    m = re.fullmatch(r"[^〜～]*[〜～]\s*(1/1|元日|翌)?\s*(\d{1,2})[:：](\d\d)[^〜～]*", j or "")
    if not m or re.search(r"以降|ごろ|頃|順次|なくなり|終夜", j): return "元日（1/1）の朝まで"
    h = int(m[2]); hh = h - 24 if h >= 24 else h
    if not m[1] and h < 24 and hh > 6: return "元日（1/1）の朝まで"
    return f"元日（1/1）の{hh}:{m[3]}まで"

def owari_hi(v):
    """クリスマスの「期間」の終わりの日（12/22 夜：「〜2027/2/14、12/31休園」が 12/31 まで・「〜2027/2/28の開催日、12/5〜31は毎日」が 12/5 までと出ていた）。
    休みの句を外し、いちばん遅い日。shin/nenmatsu.py の _md と同じ読み方"""
    t = re.sub(r"20\d\d[/年]\s*", "", v or "")
    t = re.sub(r"（[^）]*(?:休|だけ|点灯)[^）]*）", "", t)
    t = "、".join(c for i, c in enumerate(re.split(r"[、。]", t)) if i == 0 or not re.search(r"休|のみ|だけ", c))
    t = re.sub(r"(\d{1,2})/(\d{1,2})\s*〜\s*(\d{1,2})(?![/\d:：時])", r"\1/\2〜\1/\3", t)
    while re.search(r"(\d{1,2})/(\d{1,2})・(\d{1,2})(?![/\d:：時])", t): t = re.sub(r"(\d{1,2})/(\d{1,2})・(\d{1,2})(?![/\d:：時])", r"\1/\2、\1/\3", t, count=1)
    d = [(a if a >= 6 else a + 12, a, b) for _, a, b in md(t)]
    if len(d) < 2: return ""
    x = max(d); return f"{x[1]}/{x[2]}"


def access(frag):
    """tsuika.py が入れた節から 最寄り駅・駅から・駐車場・年末年始 を取る"""
    out = {}
    for t in re.findall(r'<section class="dsec" data-tsuika="1">(.*?)</section>', frag, re.S):
        for k, v in ROW.findall(t): out.setdefault(un(k), un(v))
    return out, ('data-tsuika="1"' in frag and bool(re.search(r"<h2[^>]*>よくある質問</h2>", frag)))


def nenshi(t):
    """元日・1/2 の欄（公式の年始の営業）から、年始の最初の営業日を言う。はっきり言えない形は空のまま。
    例：1/1〜3休業、1/4 9:00営業再開 → 1/4から（1/1〜3は休み）／1/1休業 → 1/2以降（元日は休み）／1/1は…9:00〜21:00 → 元日（1/1）から営業"""
    t = re.sub(r"2027[/年]\s*", "", t.replace("～", "〜").replace("~", "〜").replace("–", "〜").replace("〜〜", "〜"))
    t = re.sub(r"1月(\d)日", r"1/\1", re.sub(r"元日|元旦|1月1日", "1/1 ", t))
    t = re.sub(r"\s*([〜・、])\s*", r"\1", t)
    t = re.sub(r"1/1・1/2(?!\d)", "1/1・2", t)
    ji = r"(?:\d{1,2}[:：]\d\d|\d{1,2}(?:時|〜\d{1,2}時)|通常営業|営業(?!時間))"
    m = re.search(r"(?<![\d/])1/1(?!\d)(?:[〜・、](?:1/)?(?:2・(?:1/)?)?([2-9])(?!\d|/))?[^、。\d]{0,14}?(?:休|無休)|12/\d\d[〜・](?:1/)?1/([1-9])(?!\d)[^、。\d]{0,10}休", t)
    if m and "無休" not in m.group(0) and "定休" not in m.group(0):
        if re.search(r"(専門店街?|テナント|一部|レストラン街?|飲食|駐車場)[^、。]{0,6}$", t[:m.start()]) or re.search(r"専門店|テナント|一部|個店|レストラン|飲食|駐車", m.group(0)): return ""
        k = int(m.group(1) or m.group(2) or 1); e = m.end()
        while k < 6:  # 「1/1 休業、1/2 休業、1/3 休業、1/4 通常営業」のように1日ずつ書いた形
            m2 = re.match(rf"業?[、。]\s*1/{k + 1}\s*(?:店舗|全館)?休", t[e:])
            if not m2: break
            k += 1; e += m2.end()
        yasumi = "元日は休み" if k == 1 else "1/1・2は休み" if k == 2 else f"1/1〜{k}は休み"
        if re.search(rf"(?<![\d/])1/{k + 1}(?!\d)(?:[〜・](?:1/)?\d+)?(?:(?!休|1/\d)[^、。]){{0,16}}?(?:{ji}|から)", t[e:]): return f"1/{k + 1}から（{yasumi}）"
        if re.search(rf"(?<![\d/])1/{k + 1}(?!\d)[^、。]{{0,6}}休", t[e:]): return ""
        return f"1/{k + 1}以降（{yasumi}）"
    if re.search(rf"(?<![\d/])1/1(?!\d)(?:[〜・、](?:1/)?[2-9](?!\d|/))*(?:(?!休|除|1/\d|12/)[^、。]){{0,24}}?{ji}", t): return "元日（1/1）から営業"
    m = re.match(rf"\s*1/([2-5])(?!\d)(?:[〜・](?:1/)?\d+)?(?:(?!休)[^、。]){{0,10}}?{ji}", t)
    return f"1/{m.group(1)}から" if m else ""


def std(seg, rv, ac):
    """そろえた7つの欄 [(名前, 値)] と、表に残す元の欄"""
    g = lambda *ks: next((rv[k] for k in ks if known(rv.get(k))), "")
    used = set()
    def take(*ks):
        used.update(ks)
        return next((rv[k] for k in ks if known(rv.get(k))), "")
    itsu = jikan = ryo = yoyaku = owari = ""
    ryo_l = "料金"
    allv = "、".join(rv.values())
    if seg == "christmas":
        itsu = take("期間"); jikan = take("時間"); ryo = take("入場料")
        owari = owari_hi(itsu)
    elif seg == "hatsumode":
        jikan = take("時間")
        # 12/26 車の規制の「12/31 23時〜」で「大晦日の夜から」と言っていた（住吉大社）→ 時間の欄だけで決める。大晦日は夕方に閉まり元日0時に開く所（和歌浦天満宮）は 0:00 から
        _o = "、".join(re.findall(r"(?:12/31|大晦日)[^。]*?(?=元日|1/1|。|$)", jikan or ""))
        _yoru = re.search(r"(?:12/31|大晦日)[^。、]*〜\s*(?:翌日?|1/1|元日)", jikan or "") or (re.search(r"夜通し|終夜|除夜|2[0-4]\s*[:：時]|24時間|いつでも", _o) if _o else re.search(r"夜通し|終夜|24時間|いつでも", re.split(r"(?:元日|1/1)[はの\s]*(?:午前)?0(?:時|:00|〜)", jikan or "")[0]))
        itsu = "大晦日（12/31）の夜から" if _yoru or (_o and not re.search(r"(?:元日|1/1)[はの\s]*(?:午前)?0(?:時|:00|〜)", jikan)) else "元日（1/1）の0:00から" if re.search(r"(?:元日|1/1)[はの\s]*(?:午前)?0(?:時|:00|〜)", jikan or "") else "元日（1/1）から"
        owari = "決まりなし（混むのは三が日）"
        p = clause(allv, r"駐車|駐車場|車")
        p = cl(p)
        if known(p) and not known(ac.get("駐車場")): ac = dict(ac, 駐車場=p); used.add("車・混雑")
    elif seg == "toshikoshi":
        jikan = take("12/31の時間"); itsu = "大晦日（12/31）の夜"
        _h = [int(x) for x in re.findall(r"(?<![\d:])(\d{1,2}):\d\d", jikan or "")]
        if _h and max(_h) <= 18 and not re.search(r"翌|1/1|元日", jikan): itsu = "大晦日（12/31）の昼"
        nr = rv.get("人数・料金", "")
        ryo = clause(nr, r"円|無料|自由|志納") ; yoyaku = clause(nr, r"予約|整理券|申込|申し込み|先着|抽選")
        if ryo or yoyaku: used.add("人数・料金")
        _k = re.search(r"(2[0-3]):(\d\d)(?:出航|開始|から|〜)?[・、（\s]{0,2}約(\d{2,3})分", jikan or "")  # 12/22 夜：23:30出航・約60分が「12/31」
        _f = int(_k[1]) * 60 + int(_k[2]) + int(_k[3]) - 1440 if _k else -1
        owari = f"元日（1/1）の{_f // 60}:{_f % 60:02d}ごろ" if _f >= 0 else toshi_owari(jikan) if re.search(r"1/1|(?<!\d)0:\d\d|翌\s*\d|元日|元旦", jikan) else ("12/31" if jikan else "")
    elif seg == "hatsuuri":
        ryo_l = "福袋"
        h = take("初売り", "年始の営業"); ryo = take("福袋"); used.add("閉店時刻")
        if h and "休" in h and not re.search(r"\d{1,2}:\d\d|から|営業(?!時間)|セール|SALE|発売|販売|受取|受付", h): rv["ほかの店"] = h; h = ""  # 12/22 「業務スーパーは1/1〜3休業」が「いつ」に出ていた（ハーバーセンター）
        h = re.sub(r"^(?:(?:年始の営業|初売り)は|新年営業)\s*(?=1/\d)", "", h or "")  # 12/26 「初売りは年始の営業は1/2…です」
        if re.fullmatch(r"年始営業のみ", ryo or ""): ryo = ""
        yh = nenshi(h) if re.match(r"\s*(?:2027/)?1/1[^、。]{0,8}休", h) else ""  # !! 12/26 「1/1・2休業、1/3 10:00〜」を「1/1・1/2から・時間は休業」と、休みの日を営業の日に出していた（オークワ12店）
        x = None if yh else re.match(r"\s*(\d{1,2}/\d{1,2})((?:・(?:\d{1,2}/)?\d{1,2})*)[\s、はがも：:]*(.*)", h)  # 12/9「12/31は全館…」→時間「全館…」
        itsu, jikan = (x.group(1) + "から", x.group(3)) if x else (yh, h) if yh else (h, "")
        jikan = re.sub(r"^から\s*(?:通常(?:営業)?\s*(?=\d))?", "", jikan).lstrip("。、・ ")  # 「時間はから通常10:30」「1/4から（から通常営業）」
        # 12/18 手本スレッドの確かめ：「1/3・4限定福袋受付」が日付 1/3・時間「・4限定福袋受付」になっていた → 日の並び（・4）は日付の側に、
        # 残りに時刻（H:MM）が無ければ時間の欄には出さない（「何時から」が分からないのに時間に見える）
        if x and x.group(2):
            ds = [x.group(1)] + [d if "/" in d else x.group(1).split("/")[0] + "/" + d for d in x.group(2).strip("・").split("・")]
            itsu = "・".join(ds)
        if x and not re.search(r"\d{1,2}:\d\d", jikan or ""):
            if jikan:
                _j = re.sub(r"^（([^（）]*)）$", r"\1", re.split(r"[。]", jikan)[0])  # 12/30 「1/4から（1/5からの店もある）」がカッコ二重になり「1/4から（）」と出ていた
                itsu = f"{itsu}（{_j if len(_j) <= 24 else _j[:24].rsplit('、', 1)[0]}）"  # 12/30 言葉の途中で切らない（「MEGAドン・キホー」）
            jikan = ""
        # 12/11 「閉店時刻」は大晦日（12/31）の閉店。初売りの時間に「・閉店 18:00」と足していて「9:30〜19:00・閉店 18:00」と食い違って見えた → 別の欄に
        if known(rv.get("閉店時刻")): rv["12/31の閉店"] = rv["閉店時刻"]
        # 12/11 初売りの欄が「未確認」の店が8割（年始の営業時間だけ分かっている）→「いつ・時間：まだ確かめられていない」と出て空に見えた。
        # 初売り＝新年の最初の営業日なので、公式の年始の営業（元日・1/2 の欄）から言える時だけ言う。言えない形は今のまま
        g12 = re.sub(r"^新年営業\s*(?=1/\d)", "", rv.get("元日・1/2", ""))
        if not re.search(r"(?<!\d)1/\d|元日|元旦|12/\d", h) and known(g12) and re.search(r"\d", g12):
            if re.match(r"\s*(?:1/1〜3|1/1〜1/3|三が日)[^、。]{0,6}(?:休|休業|休館)", g12) and re.search(r"1/4", g12): itsu = "1/4から（1/1〜3は休み）"
            elif re.match(r"\s*(?:2027/)?1/1・2[^、。]{0,6}(?:休|休業|休館)", g12) and re.search(r"1/3", g12): itsu = "1/3から（1/1・2は休み）"
            elif re.match(r"\s*(?:(?:2027/)?1/1|12/\d\d)〜(?:1/)?3[^、。（]{0,4}(?:休|休業|休館)", g12): itsu = "1/4から（1/1〜3は休み）" if re.search(r"1/4", g12) else "1/4以降（1/1〜3は休み）"
            elif re.match(r"\s*1/1(?:・2|〜3)?[\sは]*(?:物販|専門店|全館)?[\s]*\d{1,2}:\d\d", g12): itsu = "元日（1/1）から営業"
            elif re.match(r"\s*(?:元日|元旦|1/1)(?!〜)[^、。]{0,8}(?:休|休業|休館)", g12) and re.search(r"1/2[^、。]{0,12}(?:\d{1,2}:\d\d|通常|から|営業)", g12): itsu = "1/2から（元日は休み）"
            elif re.match(r"\s*(?:元日|元旦|1/1)(?:〜(?:1/)?[23])?[\s：:は]*(?:\d{1,2}:\d\d|通常営業|営業)", g12) and not re.match(r"[^、。]*休", g12): itsu = "元日（1/1）から営業"
            else: itsu = nenshi(g12) or itsu  # 12/22 上の形に当てはまらず「いつ・時間は公式で確かめて」と出ていた約400ページ
            if itsu != h:
                jikan = g12; used.add("元日・1/2")
                if known(h) and "案内" not in rv: rv["案内"] = h
        jikan = re.sub(r"(〜\d{1,2}:\d\d)\s*(?:から|で)?(?:通常)?(?:営業)?再開", r"\1", jikan or "")
        jikan = re.sub(r"(\d:\d\d)\s*(?:年始)?(?:営業)?再開", r"\1から", jikan or "")
        jikan = re.sub(r"〜通常(?:の)?閉店(?:時刻|時間)?", "〜いつもの閉店時間", jikan)
        yoyaku = clause(ryo, YOYAKU)
    if not yoyaku:
        y = clause(allv, YOYAKU)
        yoyaku = y or ("予約なし（自由に参拝）" if re.search(r"自由参拝|予約不要|予約なし", allv) else "")
    m_ = re.search(r"\d.*（([^（）]{0,8}予約なし)）", yoyaku or "")
    if m_: yoyaku = m_[1]  # 12/27 寒川神社：「予約は2〜4日 6:30〜17:00（予約なし）」＝受け付けの時間が予約の欄に入っていた
    if seg == "hatsuuri" and yoyaku and ryo and yoyaku in ryo: yoyaku = ""  # 12/18 手本 recheck6：柏高島屋の予約の欄が福袋の欄と同じ文 → 福袋の欄だけに
    if not ryo and seg in ("hatsumode", "toshikoshi") and re.search(r"無料|自由参拝", allv):
        ryo = clause(allv, r"無料|自由参拝")
        if ryo and ryo in jikan: ryo = ""  # 時間の欄と同じ文なら料金には書かない
        if re.search(r"駐車場|バス", ryo): ryo = ""  # 12/27 香取神宮：無料の駐車場やバスの話が「料金」に出ていた
    eki = ac.get("最寄り駅", "")
    if eki and known(ac.get("駅から")): eki = f"{eki}（{ac['駅から']}）"
    if seg == "hatsuuri" and "休み）" in itsu:  # 12/26 「時間は1/1〜3は万代の店舗休業、1/4 9:00から営業」→ 休みは「いつ」で言っている。時間の欄は時刻から
        jk = jikan or ""
        while True:
            m_ = re.match(r"[^、。（]{0,36}?休(?:業|み|館)?(?:（[^）]*）)?[、。]\s*", jk)
            if not m_ or not re.search(r"\d[:：]\d\d|\d時", jk[m_.end():]): break
            jk = jk[m_.end():]
        jikan = re.sub(r"^1/\d+\s*(?:は|から|の)?\s*(?:営業再開\s*)?朝?(?=\d{1,2}(?:[:：]\d\d|時))", "", jk)
    if seg == "hatsuuri": jikan = re.sub(r"^12/31\s*[^、。]*閉店[、。]\s*(?=1/1)", "", jikan or "")
    rows = [("いつ", itsu), ("時間", jikan), (ryo_l, ryo), ("予約", yoyaku), ("最寄り駅", eki), ("駐車場", ac.get("駐車場", "")), ("終わる日", owari)]
    rest = [(k, v) for k, v in rv.items() if k not in used and not (k == "案内" and re.fullmatch(r"20\d\d年の案内", v))]
    return rows, rest


# 12/27 夜の指摘：近江神宮は 23時に開門するのに、最寄りの京阪大津線は大晦日の終夜運転が無い（最終は23時台）と書いていなかった。
# 夜中にお参りできる所だけ、終夜運転をしないと鉄道会社が発表した路線を書く（元の発表は 関西 tools/hatsumode/shuya.tsv・関東 data/shuya.tsv）
OTSU = r"(?:近江神宮前|坂本比叡山口|三井寺|石山寺|びわ湖浜大津|唐橋前|滋賀里|大津|山科)"
KANSAI = r"\s*(?:大阪|兵庫|京都|奈良|滋賀|和歌山)"  # 頭から見る（「東京都」の中に「京都」がある）
SHUYA_NASHI = [(r"京阪.{0,5}" + OTSU, "京阪の大津線"),
               (r"阪急(?!バス|百貨店)", "阪急電車"), (r"阪神(?!バス|百貨店|高速)", "阪神電車"), (r"南海(?!バス)", "南海電車"), (r"阪堺", "阪堺電車"),
               (r"東京メトロ|メトロ|銀座線", "東京メトロ"), (r"都営|日暮里・舎人", "都営地下鉄"), (r"小田急", "小田急線"), (r"西武(?!バス)", "西武線"), (r"東武(?!バス)", "東武線")]
YUME = r"ユニバーサルシティ|桜島"  # 終夜ではないが、大晦日は3時ごろまで臨時の電車がある
SHUYA_ARI = [(r"近鉄(?!バス|百貨店)", "近鉄電車"), (r"京阪(?!バス)(?!.{0,5}" + OTSU + ")", "京阪電車"), (r"京王線|高尾山口", "京王線（新宿〜高尾山口）"), (r"京成成田", "京成線（京成上野〜京成成田）"),
             (r"JR[^／]{0,8}(?:原宿|浜松町|渋谷|上野|有楽町|池袋|品川|新橋|秋葉原)", "JRの山手線"), (r"JR[^／]{0,8}(?:両国|飯田橋|市ケ谷|水道橋)", "JRの中央・総武線の各駅停車")]


def kaeri(seg, itsu, eki, pf=""):
    if __import__("datetime").datetime.now(__import__("datetime").timezone(__import__("datetime").timedelta(hours=9))).strftime("%Y%m%d%H") >= "2027010106": return ""  # 元日の朝6時で終わった話
    if seg not in ("hatsumode", "toshikoshi") or not re.search(r"大晦日（12/31）の夜|0:00から", itsu or ""): return ""
    x = [n for r, n in SHUYA_NASHI if re.search(r, eki or "")]
    # JR と「地下鉄」は、地域で会社が違うので都府県を見て決める
    if re.match(KANSAI, pf or "") and "JR" in (eki or "") and not re.search(YUME, eki): x.append("JR")
    if re.match(r"\s*(?:大阪|京都|東京)", pf or "") and "地下鉄" in (eki or "") and not {"東京メトロ", "都営地下鉄"} & set(x): x.append("地下鉄")
    y = [n for r, n in SHUYA_ARI if re.search(r, eki or "")]
    s = f"{'・'.join(y)}は、大晦日の夜から元日の朝まで終夜運転があります。" if y else ""
    if x: s += f"{'・'.join(x)}は、終夜運転がありません。" + ("" if y else "夜中に行く時は、帰りの電車を先に確かめてください。")
    if re.search(YUME, eki or ""): s = "JRゆめ咲線と大阪環状線は、3時ごろまで約10分おきに動きます。そのあとは始発までありません。" + s
    return s.rstrip("。")


def gyou(k, v):
    """時間・車の長い欄は、文ごと（大晦日・元日・2日…）に行を分ける。1つの段落に続けると何日が何時までか読めなかった（12/25 北野天満宮）"""
    if k not in ("時間", "駐車場", "車・混雑", "福袋", "元日・1/2", "人数・料金", "料金"): return E(v)
    x = [t for t in re.split(r"(?<=。)(?![^（]*）)", v) if t.strip()]
    return "<br>".join(E(t.rstrip("。")) for t in x) if len(x) > 1 else E(v)


def lead(seg, h1, pf, rows, an="", GH_=None):
    """表の言い写しにしない：短く切った値だけを、読める順に。同じ中身は2回言わない"""
    d = dict(rows)
    def sh(v):
        if not known(v): return ""
        v = re.sub(r"（ほかは公式で確認）", "", v)
        while re.search(r"（[^（）]*（[^（）]*）[^（）]*）", v): v = re.sub(r"（([^（）]*)（[^（）]*）([^（）]*)）", r"（\1\2）", v)  # 12/26 かっこの中のかっこで「石山駅）。」と残った
        v = re.sub(r"^[はがもを：:・、\s]+", "", v).strip()  # 「時間はは」防止（値が「は全館…」で始まる時）
        if len(v) <= 32: return v
        c = re.split(r"[、。]", re.sub(r"（[^）]*）", "", v))[0]  # 12/11 かっこの中の「、」で切れて「（地下1階・1〜8階。」になっていた → かっこは外してから切る
        c = re.sub(r"（[^）]*$", "", c).strip()
        return c if len(c) <= 32 else ""
    if re.search(r"(の店|全店)）$", h1): pf = ""  # 12/29 チェーン全体の行（ヤオコー 関東の店）に「（埼玉県）」が付いていた
    s = f"{h1}は、{pf}の{LBL[seg]}です。" if pf else f"{h1}の{LBL[seg]}です。"
    if seg == "hatsuuri" and NEN: s = f"{h1}{f'（{pf}）' if pf else ''}の、2027年の年始の営業の案内です。"
    i_, j_ = sh(d.get("いつ")), sh(d.get("時間"))
    if seg in ("toshikoshi", "hatsumode") and kyou() >= SUE[seg]:
        w_ = "年越しの催し" if seg == "toshikoshi" else "初詣の時期"
        hi = f"（{i_}）" if seg == "toshikoshi" and i_ and "例年" not in i_ and len(i_) <= 24 else ""
        return f"{h1}{f'（{pf}）' if pf else ''}の、{'2026年から2027年への' if seg == 'toshikoshi' else '2027年の'}{w_}は終わりました{hi}。下は今回の案内の記録です。次の時間は、年の終わりごろに公式の案内で出ます。"
    if seg == "hatsuuri" and kyou() >= HATSU_SUE:
        hi = f"（{i_.replace('から営業', 'から')}）" if re.match(r"1/\d", i_) and "休" not in i_ else ""
        return f"{h1}{f'（{pf}）' if pf else ''}の2027年の{'お正月の営業の案内' if GH_ else '年始の営業の案内' if NEN else '初売り'}は終わりました{hi}。次の年始の予定は、年の終わりごろに公式の案内で出ます。"
    if seg == "hatsuuri":
        if j_ and not re.search(r"\d[:：]\d\d|\d時", j_): j_ = ""  # 「時間は〜1/4「超！初売り」」
        if re.match(r"1/\d|元日", i_):  # 12/26 「〇〇店は、大阪府の初売り・福袋です。日にちは…」→ 探している人への答えを1文で
            m_ = re.fullmatch(r"([^（]+)（([^）]*休み)）", i_)
            hi = "元日（1/1）から" if i_.endswith("から営業") else m_[1] if m_ else i_
            s = f"{h1}{f'（{pf}）' if pf else ''}の、2027年の{'年始の営業' if NEN else '初売り'}は{hi}です。" + (f"{m_[2]}です。" if m_ else ""); i_ = ""
    if seg in ("hatsumode", "toshikoshi") and i_:  # 12/26 「真如堂の除夜の鐘は、京都府の年越し・除夜の鐘です。日にちは…」→ 答えを1文目に
        s = f"{h1}{f'（{pf}）' if pf else ''}{'の、2027年の初詣' if seg == 'hatsumode' else ''}は、{i_}です。"; i_ = ""
        if seg == "toshikoshi" and j_ and j_ != sh("12/31"): j_ = re.sub(r"^(?:2026/)?12/31[\sは]*(?=\D*\d)(?![〜の])", "", j_)
    if i_: s += f"{i_}します。" if i_.endswith("から営業") else f"日にちは{i_}。"
    _hi = "、".join(f"{k}は{v}" for k, v in rows if re.match(r"1/\d（", k))
    if j_ and "休" in j_ and not re.search(r"\d[:：時]\d*", j_): j_ = ""  # 12/22 「時間は2027/1/1 休業。」と出ていた（休みは「いつ」で言っている）
    if j_: s += f"時間は{j_}。"
    if _hi and seg == "hatsumode":
        s = f"{h1}{f'（{pf}）' if pf else ''}の2027年の初詣は、" + ("24時間いつでもお参りできます。" if "いつでも" in _hi else f"{_hi}です。")
    elif _hi: s = f"{h1}{f'（{pf}）' if pf else ''}の、{_hi}です。" + re.sub(r"^.*?の、(?=2027年の)", "", s)
    seen = s
    for k in ("料金", "福袋", "予約", "最寄り駅", "駐車場"):
        v = sh(d.get(k))
        if k == "駐車場": v = re.sub(r"(?<=閉鎖)で$", "", v)
        if k == "駐車場" and v and not re.search(r"台|あり|なし|無料|有料|閉鎖|使え|停め|円|公共|電車", v): v = ""  # !! 12/26 春日大社の交通規制の時間を「駐車場は大晦日22時〜元日17時」と読ませていた
        if "（終わりました）" in (d.get(k) or "") and "終わりました" not in v:  # 12/26 かっこを外すので「福袋は締切 12/20」とまだ間に合うように読めた
            m_ = re.match(r"締切 (1[0-2]/\d+)", d[k]); v = f"福袋の予約は{m_[1]}で終わりました" if m_ and k == "福袋" else ""
        if v and v not in seen:
            s += "予約はいりません。" if k == "予約" and v.startswith("予約なし") else f"{v}。" if v.startswith(k) or re.match(r"[^\d、。（]{1,8}は", v) or k == "予約" and re.match(r"(?:先着|整理券)", v) or k == "駐車場" and "駐車場" in v else f"{k}は{v}。"; seen += v
    if seg == "christmas" and known(d.get("終わる日")): s += f"{d['終わる日']}までです。"
    if seg == "hatsumode" and re.match(r"昨年|例年", an): s += f"時間は{an[:2]}の案内です（2027年の案内が出たら書き換えます）。"
    return re.sub(r"。+", "。", s)


def kyou():
    import datetime as dt
    return (dt.datetime.utcnow() + dt.timedelta(hours=9)).date().isoformat()


HATSU_SUE = "2027-01-08"  # 1/1 初売りは1/7でどの店も終わり。この日から1件ページ約1,280枚が「いつ？」でなく「終わりました」に自分で変わる（nenmatsu.py の HATSU_SUE と同じ日）

SUE = {"toshikoshi": "2027-01-01", "hatsumode": "2027-01-20"}  # この日から1文目で「終わりました」（nenmatsu.py の SUE と同じ日）


def cal(seg, h1, pf, rows, url, path):
    d = dict(rows)
    if seg == "christmas":
        if not known(d.get("終わる日")): return ""
        m, dd = map(int, d["終わる日"].split("/")); y = 2027 if m <= 5 else 2026
        a = f"{y}{m:02d}{dd:02d}"; lbl = f"{m}/{dd}までをカレンダーに入れる"; t = f"{h1}（きょうまで）"
    elif seg == "hatsumode": a, lbl, t = "20270101", "元日の初詣をカレンダーに入れる", f"初詣：{h1}"
    elif seg == "toshikoshi": a, lbl, t = "20261231", "大晦日をカレンダーに入れる", h1
    elif seg == "hatsuuri":
        x = md(d.get("いつ"))
        if not x: return ""
        # 12/17 夜 C-23：滋賀竜王の「12/5（予約の始まり）」が 2027/12/5 の暦になっていた → 初売りは1〜2月の日だけ。年が書いてあればその年
        x = [v for v in x if v[1] in (1, 2)]
        if not x: return ""
        y, m, dd = x[0]; a = f"{y or 2027}{m:02d}{dd:02d}"; _w = "年始の営業" if NEN or EIGYO.search(d.get("福袋", "")) else "初売り"; lbl = f"{m}/{dd}の{_w}をカレンダーに入れる"; t = f"{_w}：{h1}"
    else: return ""
    import datetime as dt
    if a < kyou().replace("-", ""): return ""  # 1/1 過ぎた日の「カレンダーに入れる」は出さない
    b = (dt.date(int(a[:4]), int(a[4:6]), int(a[6:])) + dt.timedelta(days=1)).strftime("%Y%m%d")
    det = (f"公式ページ：{url}\n" if url else "") + (f"{SITE}：{HOST}{path}" if HOST else SITE)
    q = up.urlencode({"action": "TEMPLATE", "text": t, "dates": f"{a}/{b}", "ctz": "Asia/Tokyo", "location": f"{h1} {pf}".strip(), "details": det}, quote_via=up.quote)
    return f'<a class="dbtn2 kt" href="https://calendar.google.com/calendar/render?{E(q)}" target="_blank" rel="noopener" data-k="1件｜カレンダー">{E(lbl)}</a>'


def faq(seg, h1, rows):
    d = dict(rows); qa = [(f"{h1}は{k}に{'何時までお参りできる' if seg == 'hatsumode' else '開いてる'}？", "休みです。" if v == "休み" else v + "。" if v.startswith("いつでも") else f"{'お参りできる時間は、' if seg == 'hatsumode' else '開いています。'}{v}。") for k, v in rows if re.match(r"1/\d（", k)]
    if known(d.get("時間")): qa.append((f"{h1}は何時から？", d["時間"]))
    if known(d.get("いつ")) and seg in ("christmas", "hatsuuri"): qa.append(((f"{h1}の年始の営業はいつから？" if NEN or EIGYO.search(d.get("福袋", "")) else f"{h1}の初売りはいつから？") if seg == "hatsuuri" else "いつ開かれる？", d["いつ"]))
    if known(d.get("料金")): qa.append(("料金はいくら？", d["料金"]))
    if known(d.get("福袋")) and not (seg == "hatsuuri" and kyou() >= HATSU_SUE): qa.append(("福袋はある？", d["福袋"]))
    if known(d.get("予約")): qa.append(("予約はいる？", d["予約"]))
    if known(d.get("最寄り駅")): qa.append(("最寄り駅は？", d["最寄り駅"]))
    if known(d.get("駐車場")): qa.append(("駐車場はある？", d["駐車場"]))
    if known(d.get("終わる日")) and seg == "christmas": qa.append(("いつまで？", d["終わる日"] + "まで"))
    return qa[:6] if len(qa) >= 2 else []


def town(txt):
    for t, p in MINE:
        if t in txt: return t, p
    return None


def fix(frag, seg, h1, pf, path):
    frag = KT.sub("", frag)
    m = SEC.search(frag)
    if not m: return frag, None
    inner = m.group(2)
    if m.group(1):
        rv = dict(json.loads(html.unescape(re.search(r'data-o="([^"]*)"', m.group(1)).group(1))))
    else:
        b = BIG.search(inner)
        if not b: return frag, None
        rv = {un(k): un(v) for k, v in ROW.findall(b.group(1))}
    rv = {k: cl(v) for k, v in rv.items()}
    global NEN; NEN = seg == "hatsuuri" and nen(rv)
    ac, has_faq = access(frag)
    if seg in PLACE:  # 駅・駐車場は上の表に出すので、下のアクセスの節は外す（同じ事を2回出さない）
        frag = re.sub(r'<h2[^>]*>アクセス</h2><div class="big">.*?</div>(?=<h2|<p class="dnote">)', "", frag, flags=re.S)
        m = SEC.search(frag); inner = m.group(2)
    ac = {k: cl(v) for k, v in ac.items()}
    u = re.search(r'href="(https?://[^"]+)"[^>]*data-k="1件｜公式', inner)
    url = html.unescape(u.group(1)) if u else ""
    GH = gohan(h1, rv) if seg == "hatsuuri" and GOHAN.match(h1) else None
    if GH: rows, rest = GH[0], []
    elif seg in PLACE:
        rows, rest = std(seg, rv, ac)
        _k = kaeri(seg, dict(rows).get("いつ"), dict(rows).get("最寄り駅"), pf)
        if _k: rest = [("帰りの電車", _k)] + rest
    else:
        rows, rest = list(rv.items()), []
    HI = [(k, v) for k, v in rv.items() if re.fullmatch(r"1/\d（[土日月火]）", k)] if seg in ("hatsuuri", "hatsumode") else []  # 1/1 これからの日の時間（nenmatsu.py の kore_kara）を一番上に。元日の時間は「元日」と分かる名前に
    if HI: rest, rows = [x for x in rest if x not in HI], HI + [("初日の時間" if k == "時間" and seg == "hatsuuri" else k, v) for k, v in rows]
    rest = [(k, v) for k, v in rest if known(v)]
    if seg in PLACE:
        # 12/8 owner「改善点ない？」→ 短い欄は2列（.w を付けないと shin.css が2列にする）・長い欄は1列・分からない欄は1行にまとめる
        allr = [x for x in rows if x not in HI] + rest
        if seg == "hatsumode": allr = [x for x in allr if not hatsu_sugi(x, HI)]
        if HI and seg == "hatsuuri": allr = [x for x in allr if not kasanaru(x, HI)]  # 1/2 上の日ごとの表と同じ事（「いつ 1/4から」「1/1〜3休業、1/4 10:00営業再開」）が2回並んでいた
        sh = [(k, v) for k, v in allr if known(v) and len(v) <= 16 and not GH]
        lo = [(k, v) for k, v in allr if known(v) and (len(v) > 16 or GH)]
        na = [k for k, v in rows if not known(v)]
        if len(sh) % 2: lo = [sh.pop()] + lo  # 2列がそろうように
        big = '<!--kt-->' + ('<div class="big">' + "".join(f'<div class="w"><span>{E(k)}</span><b>{E(v)}</b></div>' for k, v in HI) + "</div>" if HI else "")
        if sh: big += '<div class="big">' + "".join(f'<div><span>{E(k)}</span><b style="font-size:17px">{E(v)}</b></div>' for k, v in sh) + "</div>"
        if lo: big += '<div class="big">' + "".join(f'<div class="w"><span>{E(k)}</span><b>{gyou(k, v)}</b></div>' for k, v in lo) + "</div>"
        if na: big += f'<p class="dnote dnbx">公式の案内で確かめてほしい所：{"・".join(E(k) for k in na)}</p>'
        big += "<!--/kt-->"
    else:
        big = '<!--kt--><div class="big">' + "".join(f'<div class="w"><span>{E(k)}</span><b>{E(v) if known(v) else NA}</b></div>' for k, v in rows) + "</div><!--/kt-->"
    ld = GH[1] if GH and kyou() < HATSU_SUE else lead(seg, h1, pf, rows, rv.get("案内", ""), GH) if seg in PLACE else ""
    ca = cal(seg, h1, pf, rows, url, path) if seg in PLACE and not GH else ""
    inner = re.sub(r'<!--kt-->.*?<!--/kt-->', '<div class="big"></div>', inner, count=1, flags=re.S)
    inner2 = BIG.sub(lambda _: big, inner, count=1)
    if ca:
        inner2 = re.sub(r'(<a class="dbtn2" [^>]*data-k="1件｜地図")', ca.replace("\\", "\\\\") + r"\1", inner2, count=1) if 'data-k="1件｜地図"' in inner2 else inner2.replace("</div><p class=\"dnote\">", ca + "</div><p class=\"dnote\">", 1)
    head = f'<p class="dtx olead kt">{E(ld)}</p>' if ld else ""
    o = E(json.dumps(list(rv.items()), ensure_ascii=False))
    sec = f'<section class="dsec osp" data-kt="1" data-o="{o}">{head}{inner2}</section>'
    frag = frag[:m.start()] + sec + frag[m.end():]
    q = [] if (has_faq or seg not in PLACE) else GH[2] if GH else faq(seg, h1, rows)
    add, ldj = "", None
    if q:
        add += '<section class="dsec" data-kt="faq"><h2>よくある質問</h2>' + "".join(f"<details><summary>{E(a)}</summary><p>{E(b)}</p></details>" for a, b in q) + "</section>"
        ldj = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in q]}
    tw = town(h1 + " " + up.unquote(html.unescape(re.search(r'query=([^"&]*)', inner).group(1))) if re.search(r'query=([^"&]*)', inner) else h1) if MINE else None
    if tw and "data-n=" not in frag:
        t, p = E(tw[0]), E(tw[1])
        add += (f'<section class="dsec" data-kt="nx"><h2>次の一歩</h2><div class="drel"><a href="/?f=nx1" data-n="{t}" data-p="{p}" data-k="1件｜わたしの街" '
                f'onclick="try{{localStorage.setItem(\'tn_mine\',JSON.stringify([this.dataset.n,this.dataset.p]))}}catch(x){{}}">{t}を「わたしの街」にする<small>トップに{t}の新しいお店・閉まるお店・おでかけが毎日出ます。</small></a></div></section>')
    if add:
        i = frag.find('<section class="dsec"><h2>あわせて見る</h2>')
        frag = frag[:i] + add + frag[i:] if i >= 0 else frag + add
    return frag, ldj


n = 0
for seg in SEGS:
    for base in (os.path.join(R, seg), os.path.join(R, "shin", seg)):
        if not os.path.isdir(base): continue
        for f in sorted(os.listdir(base)):
            if not f.endswith(".html") or f == "index.html": continue
            p = os.path.join(base, f); s0 = open(p, encoding="utf-8").read(); s = s0
            am = re.search(r'<article class="pre"><h1>(.*?)</h1>(.*?)</article>', s, re.S)
            dm = re.search(r'(<script id="d" type="application/json">)(.*?)(</script>)', s, re.S)
            if not am: continue
            h1 = un(am.group(1))
            D = json.loads(dm.group(2)) if dm else None
            pf = ((D or {}).get("sub") or "").split("・")[0]
            path = f"/{seg}/{f[:-5]}"
            art = re.sub(r'<script type="application/ld\+json" data-kt="1">.*?</script>', "", am.group(2), flags=re.S)
            ts = "".join(re.findall(r'<section class="dsec" data-tsuika="1">.*?</section>', art, re.S))  # アクセスを外す前の形で D に写す
            art, ldj = fix(art, seg, h1, pf, path)
            if ldj: art += f'<script type="application/ld+json" data-kt="1">{json.dumps(ldj, ensure_ascii=False)}</script>'
            s = s[:am.start(2)] + art + s[am.end(2):]
            if D is not None:
                # tsuika.py は article にだけ入れていた → D にも写す（doc.js が D で描き直すので、写さないと人には見えない）
                h = re.sub(r'<section class="dsec" data-tsuika="1">.*?</section>', "", D.get("html", ""), flags=re.S)
                if ts:
                    i = h.find("</section>")
                    h = h[:i + 10] + ts + h[i + 10:]
                h, _ = fix(h, seg, h1, pf, path)
                D["html"] = h
                dj = json.dumps(D, ensure_ascii=False).replace("</", "<\\/")
                dm = re.search(r'(<script id="d" type="application/json">)(.*?)(</script>)', s, re.S)
                s = s[:dm.start(2)] + dj + s[dm.end(2):]
            if s != s0:
                open(p, "w", encoding="utf-8").write(s); n += 1
print(f"1件ページの形をそろえた {n}ページ")
# 12/11 切れた公式リンク（404）の差し替え（同じフォルダに linkfix.py がある時だけ＝関西。関東は data/link-fix.json を page.py が使う）
try:
    _lf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "linkfix.py")
    if os.path.exists(_lf):
        import importlib.util as _iu
        _sp = _iu.spec_from_file_location("linkfix", _lf); _m = _iu.module_from_spec(_sp); _sp.loader.exec_module(_m); _m.main(R)
except Exception as _e:
    print("linkfix できなかった", _e)
