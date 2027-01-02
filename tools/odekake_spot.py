"""おでかけ1件ごとのページ（/o/xxxxxxxx）を links/index.html のカードから作る。
11/4 オーナー「色んな記事ある中で検索なんでも引っかかって欲しい」→ 「〇〇 イルミ 2026 日程」のように
1つの名前で調べた人にも届くよう、1件1ページにする。中身はリストに書いてある事実だけ（日程・場所・無料・公式リンク・前売り券・近くの宿）。
毎朝 link-stats.yml で odekake_pref.py のあとに作り直す（終わった物のページは消す）。
python3 tools/odekake_spot.py [YYYY-MM-DD]"""
import re, json, html, sys, datetime, hashlib, os, glob, urllib.parse
SAME = {"816ae278": "64782bfb", "78a73a65": "64823dc1", "1d7ce4e1": "0fce13b1", "c1bfe04f": "f0cb2f7e", "2823c65e": "8edd667a"}  # 重複 → 正（談山神社・ENLIGHTENMENT・東寺・北野天満宮もみじ苑・12/21 ハーベストの丘 Wonder Night Hill＝夜が同じ会期・公式と確かめた）
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spot_map
import sakuhin
import kyukan as KY
JOUSETSU = {"長居植物園チームラボボタニカルガーデン大阪"}  # 公式が「常設」と書いている所（名前の空白は外す）
TODAY = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
BASE = "https://kansai.townnote.app"
FU = {"大阪": "大阪府", "京都": "京都府", "兵庫": "兵庫県", "奈良": "奈良県", "滋賀": "滋賀県", "和歌山": "和歌山県"}
SLUG = {"大阪": "osaka", "京都": "kyoto", "兵庫": "hyogo", "奈良": "nara", "滋賀": "shiga", "和歌山": "wakayama"}
PC = {"大阪": "#B97A62", "京都": "#8E7CA8", "兵庫": "#5E8CA8", "奈良": "#7E9A6A", "滋賀": "#5A9A9A", "和歌山": "#C29A4E"}
W = "月火水木金土日"
s = open("links/index.html", encoding="utf-8").read()
# 府県の色はおでかけリストと同じ物を使う（あれば）
for p in FU:
    m = re.search(r'\[data-pref="' + p + r'"\][^{]*\{[^}]*--pc:\s*(#[0-9A-Fa-f]{6})', s)
    if m: PC[p] = m.group(1)
# 11/21 1件ページは街なかの宿も入れた版（燈の kansai-yado-all.json）。無い日は遠い所だけの版
_yf = "links/kansai-yado-all.json" if os.path.exists("links/kansai-yado-all.json") else "links/kansai-yado.json"
yado = json.load(open(_yf, encoding="utf-8")) if os.path.exists(_yf) else {}
yado = {re.sub(r"\s+", "", k): v for k, v in yado.items()}
try: KAISAI = {re.sub(r"\s+", "", k): v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kaisaibi.json"), encoding="utf-8")).items() if isinstance(v, dict)}
except Exception: KAISAI = {}
FUYOU = re.compile(r"(?:予約|事前申込|申し?込み?)(?:み)?(?:・申し?込み?)?は?(?:不要|要りません|いりません)")  # 12/26 料金の案内が無い催しで「入場 公式で確認」とだけ出ていた（投稿から着く和歌山城）→ 分かっている「申し込みは不要」を出す
MORE = {re.sub(r"\s+", "", k): v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "odekake_more.json"), encoding="utf-8"))["rows"].items()}
_MMEMO = re.compile(r"未確認|要確認|未照合|不明|確認中|発表なし|未発表|情報なし|案内なし|記載なし|明記なし")   # 12/12 穴さがし（関東で見つけた同じ穴）：夜のメモは文ごと落とす
# 1/1 検索で来る人は「名前＋屋台・福男・交通規制・整理券」で探すのに、題は「時間・料金・日程・場所」だけだった → よくある質問に答えがある言葉だけ、題に足す（2つまで）
def _dai_kotoba():
    try: rows = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yoru_tsuika.json"), encoding="utf-8"))["rows"]
    except Exception: return {}
    o = {}
    for r in rows:
        qs = " ".join(q[0] for q in (r.get("faq") or []) if isinstance(q, (list, tuple)) and q)
        w = [k for k in ("屋台", "福男選び", "交通規制", "整理券") if k in qs]
        if w: o[re.sub(r"\s+", "", r["name"])] = w[:2]
    return o


DAI_KOTOBA = _dai_kotoba()


def _mmc(v):
    if not isinstance(v, str) or not _MMEMO.search(v): return v
    return "".join(x for x in re.split(r"(?<=。)", v) if x.strip() and not _MMEMO.search(x)).strip()
MORE = {k: {a: _mmc(b) for a, b in v.items() if _mmc(b)} if isinstance(v, dict) else v for k, v in MORE.items()}
yjs = open("links/assets/yado.js", encoding="utf-8").read()
m = re.search(r"var T=(\{.*?\]\]\});", yjs, re.S)
TK = json.loads(m.group(1)) if m else {}
# 街のページ（地価）: 市区町村の名前 → /machi/xxx。場所の地図もそこから借りる（市区町村に色とピンがついた府県の地図）
MACHI, MAPS, MNUM = {}, {}, {}
for f in glob.glob("links/machi/*.html"):
    h = open(f, encoding="utf-8").read()
    t = re.search(r"<title>(.*?)の地価", h)
    if t:
        MACHI[t.group(1)] = "/machi/" + os.path.basename(f)[:-5]
        # 12/4 「この街の数字」：街のページの説明文にある数字（令和8年地価公示・人口）だけをそのまま使う
        _de = html.unescape((re.search(r'<meta name="description" content="([^"]*)"', h) or [None, ""])[1])
        _a = re.search(r"住宅地の地価は、(令和\d+年地価公示（[^）]*）)で前の年から([+\-−±]?[\d.]+%)", _de)
        _b = re.search(r"人口([\d,]+人)（5年で([+\-−±]?[\d.]+%)）", _de)
        MNUM[t.group(1)] = ((f"{t.group(1)}の住宅地の地価は、{_a.group(1)}で前の年から{_a.group(2)}。" if _a else "")
                            + (f"人口は{_b.group(1)}（5年で{_b.group(2)}）。" if _b else ""))
        mp = re.search(r'<div class="mp nofilt">(<svg.*?</svg>)', h, re.S)
        if mp: MAPS[t.group(1)] = mp.group(1)


# 12/5 夜の行のメモには書き手向けの決まり（「〜と書かない」「断定しない」等）が混ざる→その文はお客さんに出さない
_MEMO_NG = re.compile(r"(と|とは)書かない|断定しない|追記候補|個別URL|既報|と区別|記事への|要確認|固定ではない|公式には.{0,3}まで")
def iu(k, v):
    """12/24 時間・料金を文にする。「時間は6:30から入場できますです」「料金はお参りは無料です」のような二重の言い方を作らない（関西・関東で同じ）"""
    v = v.strip().rstrip("。")
    v = re.sub(r"(公式)(?:ページ|サイト)?(?:で確認|案内参照|の公式告知参照)$", r"公式ページで確かめてください", v)
    v = re.sub(r"^公式(?:ページ|サイト)?で確認(（[^）]*）)$", r"公式ページで確かめてください\1", v)
    v = re.sub(r"(変わ|違|異な|ちが)(る|う)(（[^）]*）)?$", lambda m: m[1] + ("ります" if m[2] == "る" else "います") + (m[3] or ""), v)   # 12/27「時期により変わるです」
    m_ = re.search(r"る(（[^）]*）)?$", v)   # 12/27 「別に入園料が要るです」「料金だけで見られるです」→ ます の形に
    if m_:
        a, z = v[:m_.start()], m_[1] or ""
        v = (a[:-1] + "します" if a.endswith("す") else a + "ます" if re.search(r"[えけせてねべめれきみじでげい]$", a) else a + "ります") + z
    v = re.sub(r"(?<=[^\s、。（）])(も|は|が)?(あり|なし)$", lambda m: (m[1] or ("が" if m[2] == "あり" else "は")) + ("あります" if m[2] == "あり" else "ありません"), v)   # 1/2 「期間中は休みなしです」「夜の催しもありです」
    owari = "" if re.search(r"(?:ます|です|ません|ください)(?:（[^）]*）)?$", v) else "です"
    if k and re.match(r"公式ページ", v): return f"{k}は、{v}{owari}。"
    atama = "" if not k or re.match(r"[^、。（(0-9]{1,14}は", v) else f"{k}は"
    return f"{atama}{v}{owari}。"
def midashi(k, v):
    """12/26 検索に出る説明の「時間は時間は寺社によってちがう」の二重を作らない（iu と同じ見分け）"""
    return v if re.match(r"[^、。（(0-9]{1,14}は", v) else f"{k}は{v}"
def jikan_ok(v):
    """12/26 「時間は公開公園です」「時間は駐車場が無料です」「時間は月曜休みです」＝時間でない物は時間の欄に出さない（関西・関東で同じ）"""
    return bool(re.search(r"\d|終日|日没|日の入|夕|朝|昼|夜|開館|開園|開いて|常時|営業|拝観|いつでも|ちがう|違う|異な|ごと|毎|案内|各店|公式", v or ""))


def _memo_clean(s):
    return "".join(t for t in re.split(r"(?<=。)", s or "") if t and not _MEMO_NG.search(t))

# 12/5 owner「対策できることは全てやれ」：検索に載らない（薄い）→ 公式ページの紹介文を短く引用して「どんな催し？」に（出典つき）。
# 集めるのは tools/kaiten/ogp.py（KAITEN_OGP=tools/odekake_ogp.json）。ここは前の回に集めた物を使い、次の回の URL の表を書く。
import unicodedata as _ud
try: _OGP = json.load(open("tools/odekake_ogp.json", encoding="utf-8"))
except Exception: _OGP = {}
def _sn(t):  # 12/5 出典の名前：【公式】・[公式サイト]・「 - 」の後ろ・年を外す
    _kire = len(t or "") == 30 and not re.search(r"\s[-–]\s|｜|\|", t or "")
    t = re.sub(r"【[^】]*】|\[[^\]]*\]|[≪［]公式[≫］]|（公式[^）]*）|公式(ウェブサイト|サイト|ホームページ|HP)", "", t or "")
    t = re.split(r"\s+[-–]|｜|\|", t)[0]
    t = re.sub(r"20\d\d", "", t).strip(" 　-–:：")
    if not re.fullmatch(r"[\w.\-]+\.[a-z]{2,}", t, re.A) and _kire:
        # 12/26 変さがし：「WORLD OF ERIC CARLE’S VE」と言葉の途中で切れていた（元の表が30字で切れている）→ 区切りまで戻す。区切りが無ければ「…」
        k = re.sub(r"[\s　・、/／:：～〜~]+[^\s　・、/／:：～〜~]*$", "", t); k = re.sub(r"(?:\s+(?:of|in|the|by|and|for|at|×))+$", "", k, flags=re.I)
        t = k if len(k) >= 6 else t + "…"
    t = re.sub(r"[（(「『［][^）)」』］]*$", "", t).rstrip(" 　+・、-–│")   # 12/25 変さがし：「Gunma Flower Park +（ぐんまフ」＝切った所でかっこが片割れ
    return t or "公式ページ"

def _hi_chigau(t, st, en):
    """12/23 公式ページの紹介に、別の会場・去年の日が書いてあった（水戸の展覧会に「3/26(水)より松屋銀座」・てんしばに「2025年11月28日〜」）
    → 紹介の中に日付があるのに、この催しの期間に1つも入らない時は、紹介を出さない。"""
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", st or ""): return False
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", en or ""): en = st
    hi = []
    for y, m, d in re.findall(r"(?:(20\d\d)\s*[年/.]\s*)?(?<![\d/])(\d{1,2})\s*[月/]\s*(\d{1,2})(?=\s*(?:日|[(（]|[〜～~\-]))", t):
        if y and int(y) < 2024: continue
        if not (1 <= int(m) <= 12 and 1 <= int(d) <= 31): continue
        for yy in ([y] if y else [st[:4], en[:4]]):
            hi.append(f"{yy}-{int(m):02d}-{int(d):02d}")
    return bool(hi) and not any(st <= h <= en for h in hi)


def _og_intro(d, nm):
    d = re.sub(r"【[^】]{0,40}】|\[[^\]]{0,200}\]", "", _ud.normalize("NFKC", re.sub(r"<[^>]+>", "", html.unescape(d or "")))).strip()
    # 12/5 見直し：サイト全体の決まり文句（「〜の情報サイト」「掲載しています」）・別の年の回・※の注意書きは使わない
    _J = re.compile(r"ページです|ページになり|こちら|[!！]{2}|[■□★●◆◎▼※|]|・・・|ids=|ご愛顧|いただき|PDF|当社|当館|好評|昨年|[^,]{2,},[^,0-9]{2,},[^,0-9]{2,},|サイト|ウェブ|WEB|Web|掲載|お知らせ|情報をお届け|情報を紹介|発信|クリック|☟|当園は|問合せ|問い合わせ|記者|\d{2,4}-\d{2,4}-\d{4}|ご覧ください|ご確認ください|ご注意ください|変更する場合|ご案内|ご紹介|ホームページ|満載|最新情報|お申し込み|一覧で|^\s*●|特集|ガイド|スポット情報|ご利用ください|チェック")
    d = "".join(z for z in re.split(r"(?<=[。！!])", d) if z.strip() and not z.lstrip().startswith("※") and not _J.search(z))
    _yr = datetime.date.today().year
    _ok = (_yr, _yr + 1) + ((_yr - 1,) if datetime.date.today().month <= 3 and not re.search(rf"{_yr - 1}\s*[年/.]\s*0?[1-9](?!\d)", d) else ())  # 1/1 年明けに「2026年12月〜」の冬の催しの説明が全部消えていた
    if any(int(y) not in _ok for y in re.findall(r"(20\d\d)(?!\d)", d)): return ""
    d = re.sub("[\u2600-\u27BF\uFE0F\U0001F300-\U0001FAFF]+ *", "", d)  # 12/23 絵文字のまま引いていた（「⛄️❄️ 冬まつり」）
    d = re.sub(r"^.{0,80}?のプレスリリース[（(][^）)]{0,40}[）)]\s*", "", d)
    d = re.sub(r"^.{0,40}?のプレスリリース[:：]\s*", "", d)
    if len(re.findall(r"[A-Za-z]", d)) > len(d) * .3: return ""
    if len(d) < 30 or re.search(r"公式(サイト|ホームページ|ウェブサイト)です。?$|へようこそ|Official|オフィシャルサイト|ページが見つかりません|404|cookie|Cookie|JavaScript", d) and len(d) < 80: return ""
    out = ""
    for z in re.split(r"(?<=[。！!])", d):
        if not re.search(r"[。！!]$", z.strip()): break  # 12/14 夜の UI/UX 調べ（ムーミン谷「は、20」で切れた）：途中で切れた文は引かない
        if len(out) + len(z) > 120: break
        out += z
    out = out.strip()
    if len(out) < 30: return ""  # 文の途中を「…」で切った引用は出さない（出典リンクだけにする）
    return out.replace("「", "『").replace("」", "』")

def tint(h, a):  # 府県の色を白に寄せる（a=白の割合）
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02X%02X%02X" % tuple(round(x + (255 - x) * a) for x in (r, g, b))


def nice_map(svg, pc, label):
    """街のページの地図を、TOWN NOTE の絵地図ふうに（11/4 オーナー「地図もうちょいオシャレに」）。
    まわりの市区町村は府県の色をうすく、会場の市区だけ濃く浮かせる。小さい地名は消して、会場の名前だけ札にする。ピンはしずく形。"""
    c = re.search(r'<circle cx="([\d.]+)" cy="([\d.]+)"', svg)
    cx, cy = (float(c.group(1)), float(c.group(2))) if c else (150, 150)
    svg = re.sub(r"<g style=.*?</g>", "", svg, flags=re.S)
    svg = re.sub(r"<circle[^>]*/>", "", svg)
    svg = svg.replace('fill="#F1F2F4" stroke="#fff" stroke-width="0.8"', f'fill="{tint(pc, .82)}" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"')
    svg = re.sub(r'fill="#[0-9A-Fa-f]{6}" stroke="#fff" stroke-width="1.2"', f'fill="{pc}" stroke="#fff" stroke-width="2" stroke-linejoin="round" filter="url(#sh)"', svg)
    defs = '<defs><filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#2B2622" flood-opacity=".22"/></filter></defs>'
    svg = re.sub(r"(<svg[^>]*>)", r"\1" + defs, svg, count=1)
    w = 14 * len(label) + 26; lx = min(max(cx - w / 2, -2), 300 - w); ly = cy - 72
    if ly < -2: ly = cy + 16
    pin = (f'<g transform="translate({cx},{cy})"><ellipse cx="0" cy="1" rx="6" ry="2.2" fill="#2B2622" opacity=".2"/>'
           f'<path d="M0 0C-3-7-11-12-11-21a11 11 0 0 1 22 0C11-12 3-7 0 0Z" fill="#2B2622" stroke="#fff" stroke-width="2"/>'
           f'<circle cx="0" cy="-21" r="4.2" fill="#fff"/></g>')
    tag = (f'<g><rect x="{lx}" y="{ly}" width="{w}" height="28" rx="14" fill="#fff" filter="url(#sh)"/>'
           f'<text x="{lx + w / 2}" y="{ly + 15}" text-anchor="middle" dominant-baseline="central" '
           f'style="font-family:\'Shippori Mincho\',serif;font-weight:700;font-size:14px;letter-spacing:.12em" fill="#2B2622">{html.escape(label)}</text></g>')
    return svg.replace("</svg>", pin + tag + "</svg>")


def town(c):  # 「兵庫県姫路市」「橋本市ほか」→「姫路市」「橋本市」
    return re.sub(r"ほか$", "", re.sub(r"^(大阪府|京都府|兵庫県|奈良県|滋賀県|和歌山県)(?!立)", "", c)).strip()


def txt(x): return html.unescape(re.sub("<[^>]+>", "", x)).strip()
def dai_hi(sp, ds, today, yure):
    """1/1 夜：検索で来る人は「名前＋いつ」で探すのに、題は「日程」の2文字だけだった → 日付が決まっている催しは、題に日付を出す（関西・関東で同じ）。
    あいまいな日・とびとびの日・終わった催しは「日程」のまま"""
    s, n = sp.get("st") or "", sp.get("en") or ""
    if yure or not re.fullmatch(r"\d{4}-\d\d-\d\d", s) or re.search(r"予定|ごろ|頃|例年|未定|発表前", sp.get("dline") or ""): return "日程"
    md = lambda d: f"{int(d[5:7])}/{int(d[8:10])}"
    w = lambda d: "月火水木金土日"[datetime.date.fromisoformat(d).weekday()]
    nokori = [d for d in ds if d >= today]
    if len(ds) > 1 and not nokori: return "日程"
    if len(ds) > 1 and len(nokori) == 1: return f"{md(nokori[0])}（{w(nokori[0])}）"
    if len(ds) > 1 and len(nokori) <= 3: return "・".join(md(d) for d in nokori)
    if len(ds) > 3 and (datetime.date.fromisoformat(ds[-1]) - datetime.date.fromisoformat(ds[0])).days + 1 != len(ds): return "日程"
    if not n or n == s: return f"{md(s)}（{w(s)}）" if s >= today else "日程"
    if n < today: return "日程"
    if (datetime.date.fromisoformat(n) - datetime.date.fromisoformat(s)).days <= 31: return f"{md(s)}〜{md(n)}"
    return f"{md(n)}まで" if s <= today else f"{md(s)}から"


def jd(d):
    d = datetime.date.fromisoformat(d); return f"{d.month}月{d.day}日（{W[d.weekday()]}）"
def e(x): return html.escape(x, quote=True)


spots, seen = [], set()
# 11/18 オーナー「改善点はないか常にみてるか？」→ イルミ・紅葉のページのカードにも1件ページを作る（押すとすぐ公式へ飛ぶのをなくす）
# 12/26 府県ごとの紅葉ページは件数が0になると作り直されず、古い札が残る（室生寺・勝尾寺が終わりにならなかった）→ 全部入りの2枚だけ読む
SRC = s + "".join(open(f, encoding="utf-8").read() for f in ["links/illumination.html", "links/koyo.html"] if os.path.exists(f))
for m in re.finditer(r'<a class="card[^"]*"([^>]*)>(.*?)</a>', SRC, re.S):
    a = {k: html.unescape(v) for k, v in re.findall(r'(data-[\w-]+|href)="([^"]*)"', m.group(1))}
    b = m.group(2)
    t = re.search(r'class="t">(.*?)</div>', b, re.S)
    if not t: continue
    name = txt(t.group(1)); key = re.sub(r"\s+", "", name)
    st, en = a.get("data-s", ""), a.get("data-e", "")
    if re.fullmatch(r"\d{4}-\d\d-\d\d", en) and en < TODAY: continue
    if key in seen or a.get("data-pref") not in FU: continue
    seen.add(key)
    mm = re.search(r'class="m">(.*?)</div>', b, re.S); dd = re.search(r'class="d">(.*?)</div>', b, re.S)
    parts = txt(mm.group(1)).split("｜") if mm else [""]
    spots.append(dict(name=name, key=key, pref=a["data-pref"], st=st, en=en, url=a.get("href", ""), free="無料" in a.get("data-tag", ""), part="一部有料" in b,
                      city=(lambda c, r: r if len(r) > 1 else c)(parts[0].strip(), re.sub(r"^(大阪府|京都府|兵庫県|奈良県|滋賀県|和歌山県)(?!立)", "", parts[0].strip())), place=re.split(r"[。、]", parts[-1].strip())[0] if len(parts) > 1 else "", dline=txt(dd.group(1)) if dd else "",
                      map=a.get("data-map", ""), dy=a.get("data-days", ""), cl=a.get("data-cl", ""), id=hashlib.md5(key.encode()).hexdigest()[:8],
                      kv={txt(k): txt(v) for k, v in re.findall(r'class="kv"><span>(.*?)</span>(.*?)</div>', b, re.S)}))

d0 = datetime.date.fromisoformat(TODAY); upd = f"{d0.year}年{d0.month}月{d0.day}日"
CSS = open(glob.glob("links/machi/*.html")[0], encoding="utf-8").read()
# 11/20 機械の点検：11/19 の描き直し（#1028）で街ページの <style> が <style data-kyu-old …> になり、ここで止まっていた（毎朝の作り直しが全部止まる）。印つきの style も読む
CSS = (re.search(r"<style(?:\s[^>]*)?>(.*?)</style>", CSS, re.S) or [None, ""])[1]
CSS += """.act{display:grid;gap:8px;margin:22px 0 0}.act a{display:block;text-align:center;text-decoration:none;padding:13px;font-size:14px;font-weight:700;border-radius:12px}
.act .o{background:#3A2F28;color:#fff}.act .g{border:1px solid #D5D8DD;color:#2B2622;background:#fff}
.lead{font-size:14px;line-height:2;color:#3A3330;margin:22px 0 0}
.yl{list-style:none;margin:0;padding:0}.yl li{border-bottom:1px solid #ECECEC}.yl a{display:flex;justify-content:space-between;gap:10px;padding:12px 2px;text-decoration:none;color:#2B2622;font-size:13.5px;font-weight:700}
.yl a span{font-size:11.5px;color:#8C7B6E;font-weight:500;white-space:nowrap}.pr{font-size:11px;color:#8C7B6E;margin:6px 0 0}.wrap{padding-bottom:120px}
.tmap{margin:14px 0 0;border-radius:18px;overflow:hidden;box-shadow:0 1px 2px rgba(43,38,34,.05),0 6px 18px rgba(43,38,34,.06);background:#fff}
.tmap svg{display:block;width:100%;height:auto}.tmap p{margin:0;padding:10px 14px 12px;text-align:center;font-size:11.5px;letter-spacing:.06em;color:#8C7B6E}
.nx1{margin:26px 0 0}""" + spot_map.night_css()

# 12/7 次の一歩（owner が貼った「買うまでの道」）：1件ページの最後に、その街を「わたしの街」にするボタンを1つ。トップの「わたしの街」と同じ tn_mine に入れる
try: _MINE = {t[0]: t[1] for t in json.load(open("links/shin/mine.json", encoding="utf-8"))["tw"]}
except Exception: _MINE = {}
def nx1(city):
    tw = town(city) if city else ""
    if tw not in _MINE: return ""
    t, pf = e(tw), e(_MINE[tw])
    return (f'<section class="nx1"><h2>次の一歩</h2><a class="fc" href="/?f=nx1" data-n="{t}" data-p="{pf}" onclick="try{{localStorage.setItem(\'tn_mine\',JSON.stringify([this.dataset.n,this.dataset.p]));navigator.sendBeacon(\'/c\',JSON.stringify({{k:\'次の一歩：わたしの街\'}}))}}catch(x){{}}">'
            f'<small>わたしの街</small><b>{t}を「わたしの街」にする</b><span>トップに{t}の新しいお店・閉まるお店・おでかけが毎日出ます。</span></a></section>')
os.makedirs("links/o", exist_ok=True)
# 12/5 同じ紹介文（県の観光サイトのまとめページ等）が何枚にも出ると同じ文の量産になる→2か所以上で同じ文は使わない
from collections import Counter as _Cn
_OGN = _Cn(((_OGP.get(_s["url"]) or {}).get("desc") or "")[:60] for _s in spots)
json.dump([{"u": sp["url"]} for sp in spots if (sp.get("url") or "").startswith("http")], open("tools/odekake_urls.json", "w", encoding="utf-8"), ensure_ascii=False)
# 11/25 夜：終わった催しの1件ページを消すと、保存や検索から来た人が何の説明もなく一覧へ飛ばされていた
# → 終わった物は「終わりました」の札を付けて90日残す（検索には出さない noindex）。開催中の物はこのあと作り直す
_live = {sp["id"] for sp in spots}
_byid = {sp["id"]: sp for sp in spots}


def _fresh(t):
    """11/27 夜の見回り：残した「終わりました」のページの「ほかのおでかけ」が、作った日の日程のままだった（コナンの延長が11/29のまま）
    → 毎回、今の日程に書き直す。もう一覧に無い催しのリンクは外す"""
    if 'data-ended=' in t: t = re.sub(r'<a [^>]*href="https://calendar\.google\.com/[^"]*"[^>]*>[^<]*</a>', '', t)  # 12/26 終わった催しに「12/25までをカレンダーに入れる」が残っていた
    t = re.sub(r"駐車場はなしです", "駐車場はありません", re.sub(r"駐車場は(?:駐車場)?ありです", "駐車場があります", t))  # 12/26 作り直さない終わったページに前の言い方が残っていた
    def f(m):
        o = _byid.get(m.group(1))
        if not o: return ""
        if not o["st"]: return m.group(0)
        span = jd(o["st"]) + ("〜" + jd(o["en"]) if o["en"] and o["en"] != o["st"] else "")
        x = re.sub(r' data-s="[^"]*" data-e="[^"]*"', f' data-s="{o["st"]}" data-e="{o["en"] or o["st"]}"', m.group(0), count=1)
        return re.sub(r"<span>[^<]*</span></a>$", f"<span>{e(span)}</span></a>", x)
    return re.sub(r'<a class="fc" href="/o/([0-9a-f]+)"[^>]*>(?:(?!</a>).)*</a>', f, t, flags=re.S)
# 12/15 見回り：名前が変わって作り直された催し（びわ湖大津館 イルミネーション → 2026「光が織りなす世界旅行」）の古いページが
# 「終わりました」と出ていた → 同じ名前の頭（空白なし6字）で今の日程のページがあれば、そちらへ案内する
def _norm(x): return re.sub(r"[\s　・「」『』()（）]", "", x or "")
def _succ(t):
    h = re.search(r"<h1>([^<]+)", t)
    if not h: return None
    k = _norm(h.group(1))[:6]
    if len(k) < 4: return None
    c = [sp for sp in spots if _norm(sp["name"]).startswith(k) and (sp.get("en") or sp.get("st") or "") >= TODAY]
    return c[0] if c else None
# 12/22 夜の見回り：一覧から外した催し（延期・申込み終了）のページが作り直されず、「あと14日ではじまります」のまま残っていた（ノルンみなかみ）
# → 終わりの日がまだ先でも、一覧に無い物は「いまの一覧から外れています」と出し、日数の数え下げと検索用の Event を消す。理由が分かる物は tools/hazure.json に {"id": "文"}。一覧に戻れば作り直されて消える
try: _HZW = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools/hazure.json"), encoding="utf-8"))
except Exception: _HZW = {}


def _hazure(t, i, en):
    w = _HZW.get(i) or "日程の変更や申込みの終わりなどで外れることがあります。行く前に、公式ページで日程を確かめてください。"
    bn = f'<p class="lead" data-hazure="{TODAY}" data-hz-end="{en}"><b>{"このページは前の案内です。" if w[0] == "→" else "このおでかけは、いまの一覧から外れています。"}</b>{w.lstrip("→")}</p>'
    if 'data-hazure="' in t:
        t = re.sub(r'<p class="lead" data-hazure="([^"]*)"[^>]*>.*?</p>', lambda m: bn.replace(f'data-hazure="{TODAY}"', f'data-hazure="{m.group(1)}"'), t, count=1, flags=re.S)
        return _fresh(t)
    if '<div class="big">' not in t: return t
    t = t.replace('<div class="big">', bn + '<div class="big">', 1)
    t = re.sub(r'(<span>)いまは(</span><b[^>]*>)[^<]*(</b>)', r'\1いま\2公式ページで確認\3', t, count=1)
    t = t.replace("まで開かれます。", "までの予定と案内されていました。").replace("に開かれます。", "の予定と案内されていました。")
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', '', t, flags=re.S)
    if 'name="robots"' not in t: t = t.replace('</title>', '</title><meta name="robots" content="noindex,follow">', 1)
    return _fresh(t)
def _hz_new(f):
    t = open(f, encoding="utf-8", errors="ignore").read(); m = re.search(r'"endDate": "([0-9-]{10})"', t)
    return bool(m and m.group(1) >= TODAY and 'data-ended="' not in t and 'data-hazure="' not in t)
# 一度に60枚を超えたら、催しの表の読み込みが欠けた回とみて付けない（全部のページに札が付くのを防ぐ）
_HZ_OK = sum(_hz_new(f) for f in glob.glob("links/o/*.html") if os.path.basename(f)[:-5] not in _live) <= 60
if not _HZ_OK: print("!! 一覧から外れたページが60枚超 → 札を付けない（催しの表が欠けていないか見る）")
for f in glob.glob("links/o/*.html"):
    _id = os.path.basename(f)[:-5]
    if _id in _live: os.remove(f); continue
    try: _t = _t0 = open(f, encoding="utf-8").read()
    except Exception: os.remove(f); continue
    _m = re.search(r'data-ended="(\d{4}-\d\d-\d\d)"', _t)
    if _m:
        if (d0 - datetime.date.fromisoformat(_m.group(1))).days > 90: os.remove(f); continue
        _sc = _succ(_t)
        if _sc: _t = re.sub(r'<p class="lead" data-ended="[^"]*">.*?</p>', f'<p class="lead" data-ended="{_m.group(1)}"><b>このページは前の案内です。</b>今の日程は <a href="/o/{_sc["id"]}">{e(_sc["name"])}</a> へ。</p>', _t, count=1, flags=re.S)
        _t = re.sub(r'(<span>日程</span><b>)[^<]*発表前[^<]*(</b>)', r'\1前の案内（今の日程は上のリンク）\2', _t) if _sc else _t
        if _sc: _t = re.sub(r'の\d{4}年の日程は発表前（[^）]*）。(時間は[^。"]*。)?', f'は前の案内です。今の日程は「{e(_sc["name"])}」のページへ。', _t)
        if "の日程は発表前" in _t and not _sc:
            _w = _HZW.get(_id) or "この回の開催の案内は、公式に出ていません。"
            _t = re.sub(r'<p class="lead" data-ended="[^"]*">.*?</p>', f'<p class="lead" data-ended="{_m.group(1)}"><b>このページは前の案内です。</b>{_w.lstrip("→")}</p>', _t, count=1, flags=re.S)
            _t = re.sub(r"20\d\d年の日程は発表前（昨年 ([^<]*?)）(?=[<。&\"])", r"前の回は \1", _t)
        _t2 = _fresh(_t)
        if _t2 != _t0: open(f, "w", encoding="utf-8").write(_t2)
        continue
    # 12/3 夜の見回り：橿原神宮 初詣（12/31〜1/7）が一覧から外れた日に「終わりました」になっていた → 日程の終わりがまだ先なら札を付けない
    _ed = re.search(r'"endDate": "(\d{4}-\d\d-\d\d)"', _t) or re.search(r'data-hz-end="(\d{4}-\d\d-\d\d)"', _t)
    if _ed and _ed.group(1) >= TODAY:
        if not _HZ_OK: continue
        _t2 = _hazure(_t, _id, _ed.group(1))
        if _t2 != _t: open(f, "w", encoding="utf-8").write(_t2)
        continue
    _t = re.sub(r'<p class="lead" data-hazure="[^"]*"[^>]*>.*?</p>', "", _t, count=1, flags=re.S)
    _span = re.search(r'<span>日程</span><b>(.*?)</b>', _t)
    _sc = _succ(_t)
    _back = re.search(r'<a [^>]*href="(/odekake-[a-z]+)"[^>]*>([^<]*おでかけリスト)へ?</a>', _t)
    _bn = (f'<p class="lead" data-ended="{TODAY}"><b>このおでかけは終わりました。</b>' + (f'（日程は {_span.group(1)}）' if _span else '') +
           (f'いま行けるおでかけは <a href="{_back.group(1)}">{_back.group(2)}</a> から。' if _back else 'いま行けるおでかけは <a href="/odekake">関西おでかけリスト</a> から。') + '</p>')
    if _sc: _bn = f'<p class="lead" data-ended="{TODAY}"><b>このページは前の案内です。</b>今の日程は <a href="/o/{_sc["id"]}">{e(_sc["name"])}</a> へ。</p>'
    elif _span and "の日程は発表前" in _span.group(1):  # 1/1 日程が出ないまま時期が過ぎた催しに「終わりました（日程は 2026年の日程は発表前…）」と出ていた
        _w = _HZW.get(_id) or "この回の開催の案内は、公式に出ていません。"
        _bn = f'<p class="lead" data-ended="{TODAY}"><b>このページは前の案内です。</b>{_w.lstrip("→")}</p>'
        _t = re.sub(r"20\d\d年の日程は発表前（昨年 ([^<]*?)）(?=[<。&\"])", r"前の回は \1", _t)
    _t = _t.replace('<div class="big">', _bn + '<div class="big">', 1)
    _t = re.sub(r'(<span>いまは</span><b[^>]*>)[^<]*(</b>)', r'\1終わりました\2', _t, count=1)
    _t = re.sub(r'<a class="g" href="[^"]*" target="_blank" rel="(?:nofollow )?noopener sponsored">[^<]*</a>', '', _t)  # 終わった催しの券の広告は外す
    _t = _t.replace("まで開かれます。", "まで開かれました。").replace("に開かれます。", "に開かれました。")
    _t = re.sub(r'<script type="application/ld\+json">.*?</script>', '', _t, flags=re.S)  # 終わった催しの Event は検索に渡さない
    if 'name="robots"' not in _t: _t = _t.replace('</title>', '</title><meta name="robots" content="noindex,follow">', 1)
    open(f, "w", encoding="utf-8").write(_fresh(_t))
# 11/23 夜の見回り：永源寺の場所が「小学生以下は無料」（カードの2つ目が料金の注記）→ 料金・年齢の言葉は場所に使わない（地図の読み上げ・近くのカードも）
def time_only(t, st, en):
    """12/23 「時間」の欄の頭に、日程の欄と同じ期間（「12/5～2027/1/29 17:00～21:00」）が二重に出ていた約90枚 → 期間が日程と同じ時だけ外す。違う期間（会期の一部だけの時刻）は残す"""
    D = r"(?:20\d\d[/年])?(\d{1,2})[/月](\d{1,2})日?(?:[（(][^）)]*[）)])?"
    m = re.match(rf"(?:{D}\s*[〜～]\s*)?{D}(まで)?[、,\s]+(?=\S)", t or "")
    if not m or not (m.group(1) or m.group(5)): return t
    md = lambda d: (int(d[5:7]), int(d[8:10])) if re.fullmatch(r"\d{4}-\d\d-\d\d", d or "") else None
    if md(en) != (int(m.group(3)), int(m.group(4))) or (m.group(1) and md(st) != (int(m.group(1)), int(m.group(2)))): return t
    return t[m.end():]
for _o in spots:
    if re.search(r"無料|有料|\d+円|以下|以上|\d+歳|料金|入場", _o.get("place") or ""): _o["place"] = ""
for sp in spots:
    p = sp["pref"]; fu = FU[p]; pc = PC[p]; nm = sp["name"]; yr = (sp["st"] or TODAY)[:4]
    when, stat = "", ""
    if re.fullmatch(r"\d{4}-\d\d-\d\d", sp["st"]):
        when = jd(sp["st"]) + ("〜" + jd(sp["en"]) if re.fullmatch(r"\d{4}-\d\d-\d\d", sp["en"]) and sp["en"] != sp["st"] else "")
        if sp["st"] > TODAY: stat = f"あと{(datetime.date.fromisoformat(sp['st']) - d0).days}日ではじまります"
        elif re.fullmatch(r"\d{4}-\d\d-\d\d", sp["en"]):
            left = (datetime.date.fromisoformat(sp["en"]) - d0).days
            stat = "きょうまで" if left == 0 else f"開催中・あと{left}日"
            # 11/24 夜の見回り：祝日の翌日（振替）で休館の館が「開催中」だった → tools/kyukan.py の決まりで「きょうは休館」
            _y0, _m0 = int(sp["st"][:4]), int(sp["st"][5:7])
            _why = KY.shut(sp.get("dy"), sp.get("cl"), d0, KY.cl_from_text(sp.get("dline", ""), lambda mo: _y0 + (1 if mo < _m0 else 0)))
            if _why: stat = {"休館日": "きょうは休館日", "休みの日": "きょうはお休み"}.get(_why, "きょうは" + _why) + (f"・あと{left}日" if left else "・きょうまで")
            # 11/24 夜：開く日だけの催しは、休みの日に「次は◯月◯日」を出す（希望が丘キッチンカーが毎日やっているように読めた）
            _dl = sorted(d for d in (sp.get("dy") or "").split(",") if re.fullmatch(r"\d{4}-\d\d-\d\d", d) and d >= TODAY)
            if _why == "休みの日" and _dl and _dl[0] > TODAY: stat = "きょうはお休み・次は " + ("あした " if (datetime.date.fromisoformat(_dl[0]) - d0).days == 1 else "") + jd(_dl[0])
            _t = KY.tsugi(KAISAI.get(re.sub(r"\s+", "", nm)), d0, sp["en"])   # 12/22 開催日の表（kaisaibi.json）で、きょう休みなら次に開く日を出す
            if _t: stat = "きょうはお休み・次は " + ("あした " if (_t - d0).days == 1 else "") + jd(_t.isoformat())
        else: stat = "開催中"
    kv = sp.get("kv", {})
    if not when and kv.get("見頃"): when = "見頃は" + kv["見頃"]
    when = when or sp["dline"] or "公式ページで"
    # 11/9 夜「開催日が違う」→ リストの日付の文にある「◯◯のみ」「月曜休館」などを1件ページにも出す（はじめと終わりだけだと毎日やっているように読める）
    dl = re.sub(r"　.*", "", sp["dline"])
    if re.search(r"のみ|だけ", dl) and not re.search(r"（[^）]*(のみ|だけ)[^）]*）", dl):
        when = dl
    else:
        for x in re.findall(r"（[^）]*(?:休|のみ|だけ|ごろ|見ごろ)[^）]*）", dl):
            if x not in when:
                when += x
    # 11/20 見直し：カードの2つ目が場所ではなく説明文（「江戸の町並みで」「16時半からの列車で」）の時は、場所に使わない
    if re.search(r"(で|から|まで|の道)$|\d+時|\d+/\d+", sp["place"] or ""): sp["place"] = ""
    # 12/22 場所の欄に「会場。無料」「会場。大人350円、…」と料金が付いた催しが74件あり、「入場 公式で確認」と「会場。無料で、1月9日に開かれます」が出ていた → 会場と料金に分ける
    pl_price = pl_memo = ""
    for _k in ("place", "city"):   # 会場だけの札は city の方に全部入っている
        if "。" not in (sp[_k] or "") or not re.search(r"無料|\d円", sp[_k].split("。", 1)[1]): continue
        sp[_k], _t = sp[_k].split("。", 1)
        _s = [x for x in _t.split("。") if x]
        while len(_s) > 1 and not re.search(r"無料|\d円", _s[0]): _s[:2] = [_s[0] + "・" + _s[1]]
        pl_price = re.sub(r"^(?:入館|入場|参加|観覧|参加費)無料$", "無料", re.sub(r"^(?:入館料|受講料|参加費)(?!のみ|込)[ :：]?(?=.*\d円)", "", _s[0])).strip()
        pl_memo = "。".join(_s[1:])
    where = (sp["place"] if sp["city"] and sp["place"].startswith(sp["city"]) else sp["city"] + ("の" + sp["place"] if sp["place"] else "")) or fu  # 12/24「西宮市の西宮市津門飯田町の特設テント」のように市の名を2回書かない
    _ds = [d for d in (sp.get("dy") or "").split(",") if re.fullmatch(r"\d{4}-\d\d-\d\d", d)]
    if not _ds: _ds = sorted(next((v.get("days") or [] for k, v in KAISAI.items() if k == sp["key"]), []))   # 12/22 焼き芋の4日を「1/16から2/7まで」と書いていた
    if len(_ds) > 1 and _ds[0] == sp["st"] and _ds[-1] == sp["en"] and len(_ds) <= 8: when = "・".join(jd(d) for d in _ds)
    # 12/23 カードの終わりが「5月中旬」の催しに、仮の日付で「5/15まで・あと143日」と書いていた → 分からない終わりは分からないと書く（関東と同じ）
    _mt = re.search(r"〜\s*(\d+月(?:上旬|中旬|下旬|末))", sp["dline"] or "") if sp["st"] else None
    if _mt: when, stat = jd(sp["st"]) + "〜" + _mt.group(1), re.sub(r"・あと\d+日$", "", stat)
    lead = f"{nm}は、{'' if where.startswith(fu) else fu}{where}で" + (f"、{'・'.join(jd(d) for d in _ds)}の{len(_ds)}日だけ開かれます。" if 1 < len(_ds) <= 8 and _ds[0] == sp["st"] and _ds[-1] == sp["en"] else f"、{jd(sp['st'])}から{_mt.group(1)}まで開かれます。" if _mt else f"、{jd(sp['st'])}から{jd(sp['en'])}まで開かれます。" if sp["st"] and sp["en"] and sp["en"] != sp["st"] else (f"、{jd(sp['st'])}に開かれます。" if sp["st"] else "楽しめます。"))
    # 1/1 まだ開いていない施設（琵琶湖文化館・スーパーブルー京都など）に「楽しめます」と書いていた
    if not sp["st"] and re.search(r"(?:開館|開園|オープン|開業)\s*予定", sp["dline"] or ""):
        lead = f"{nm}は、{(where if where.startswith(fu) else fu + where).split('の')[0]}にできます。{re.sub(r'\s+', '', sp['dline'])}で、まだ開いていません。"
    # 12/26 終わりの日が決まっていない灯り（通天閣・明石海峡大橋など）に「11月2日に開かれます」と1日だけの催しのように書いていた
    if sp["st"] and "開催中" in stat and sp["st"] < TODAY and sp["en"] in ("", None, sp["st"]) and len(_ds) < 2 and not _mt:
        lead = lead.replace(f"、{jd(sp['st'])}に開かれます。", f"、{jd(sp['st'])}から続いています。"); when = f"{jd(sp['st'])}から"
    # 12/28 夜 8:58：常設のチームラボ（長居）に「2/28まで・あと62日」と書き、期間限定に見えた → 常設と、時間が発表されている終わりの日を分ける
    _jo = re.sub(r"\s+", "", nm) in JOUSETSU and "開催中" in stat
    if _jo:
        when, stat = f"常設（時間は{jd(sp['en'])}の分まで発表）", re.sub(r"・あと\d+日$", "", stat)
        lead = f"{nm}は、{'' if where.startswith(fu) else fu}{where}にある常設の施設です。"
    if sp["free"]: lead += "入場は無料です（一部有料の所があります）。" if sp.get("part") else "入場は無料です。"
    mo = dict(MORE.get(sp["key"], {}))
    if pl_price and not sp["free"] and not mo.get("price"): mo["price"] = pl_price
    if pl_memo and pl_memo[:12] not in (mo.get("note") or ""): mo["note"] = pl_memo + "。" + (mo.get("note") or "")
    # 紅葉・イルミのカードの「料金・時間・駐車場・メモ」も1件ページに出す（11/18 カードからは外して1件ページへ回した）
    for lb, kk in (("時間", "time"), ("料金", "price"), ("駐車場", "park")):
        if kv.get(lb) and not mo.get(kk) and "公式" not in kv[lb]: mo[kk] = kv[lb]
    if kv.get("メモ") and not mo.get("note"): mo["note"] = kv["メモ"].rstrip("。") + "。"
    if kv.get("休み") and not mo.get("note"): mo["note"] = ("開くのは" if "のみ" in kv["休み"].split("・")[0] else "休みは") + kv["休み"].rstrip("。") + "。"  # 11/20「休みは金土日祝のみ」と逆の意味に読めていた
    if sp["free"] and mo.get("price") and not re.search(r"\d[\d,]*円", mo["price"]): mo.pop("price")  # 11/20「入場：無料」と「料金：入場は無料」が2行続いていた（関東と同じ）
    if mo.get("time"): mo = {**mo, "time": time_only(KY.sugi(mo["time"]), sp["st"], sp["en"])}
    if mo.get("time") and not jikan_ok(mo["time"]): mo = {k: v for k, v in mo.items() if k != "time"}
    has = [x for x, k in (("時間", "time"), ("料金", "price"), ("駐車場", "park")) if mo.get(k)]
    has = has[:1] + DAI_KOTOBA.get(re.sub(r"\s+", "", nm), []) + has[1:]
    if mo.get("time"): lead += iu('時間', mo['time'])
    if mo.get("price"): lead += iu('料金', mo['price'])
    if mo.get("park"): lead += KY.park_bun(mo['park'])
    if mo.get("note"): mo["note"] = _memo_clean(mo["note"])
    if mo.get("note"): lead += mo["note"]
    jn = json.dumps(nm, ensure_ascii=False).replace("</", "<\\/")
    title = f"{nm if re.search(r'20[23]\d', nm) else nm + " " + yr}｜{dai_hi(sp, _ds, TODAY, bool(_mt) or _jo)}・{'・'.join(has) + '・' if has else ''}場所{'' if len(has) > 1 else ('・入場無料' if sp['free'] else '・アクセス')}（{sp['city'] if sp['city'].startswith(fu) else fu + sp['city']}）｜TOWN NOTE"
    _w = re.sub(r"^\d{4}年の日程は", "", when)  # 11/30「2026年の日程は2026年の日程は発表前」と2回続いていた（44ページ）
    desc = f"{nm}（{fu}{where}）の{yr}年の日程は{_w}。{'入場無料。' if sp['free'] else ''}{(midashi('時間', mo['time']) + '。') if mo.get('time') else ''}{(midashi('料金', mo['price']) + '。') if mo.get('price') else ''}公式ページ、地図、近くの宿をまとめました。{upd}確認。"
    # 11/30 同じ催しのページが2〜3枚あり検索で取り合っていた（談山神社 ライトアップ 2026 が479回出てクリック0）→ 正のページへ canonical
    canon = f"{BASE}/o/{SAME.get(sp['id'], sp['id'])}"
    ev = {"@type": "Event", "name": nm, "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "eventStatus": "https://schema.org/EventScheduled",
          "location": {"@type": "Place", "name": sp["place"] or sp["city"], "address": sp["city"] if sp["city"].startswith(fu) else fu + sp["city"]}, "url": sp["url"]}
    if sp["st"]: ev["startDate"] = sp["st"]
    if re.fullmatch(r"\d{4}-\d\d-\d\d", sp["en"]) and not _mt: ev["endDate"] = sp["en"]
    if sp["free"]: ev["isAccessibleForFree"] = True
    bc = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "関西おでかけリスト", "item": BASE + "/odekake"},
        {"@type": "ListItem", "position": 2, "name": f"{p}おでかけリスト", "item": f"{BASE}/odekake-{SLUG[p]}"},
        {"@type": "ListItem", "position": 3, "name": nm, "item": canon}]}
    # 12/4 よくある問い（このページに書いてある事実だけ：日程・場所・入場・時間・料金）
    _wh = where if where.startswith(fu) else fu + where
    qa = [(f"{nm}の日程は？", f"{when}です。"), (f"{nm}の場所は？", f"{_wh}です。")]
    if sp["free"]: qa.append((f"{nm}は入場無料？", "入場は無料です（一部有料の所があります）。" if sp.get("part") else "入場は無料です。"))
    if mo.get("time"): qa.append((f"{nm}の時間は？", iu('', mo['time'])))
    if mo.get("price"): qa.append((f"{nm}の料金は？", iu('', mo['price'])))
    fq = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in qa]}
    ld = json.dumps({"@context": "https://schema.org", "@graph": [ev, bc, fq]}, ensure_ascii=False).replace("</", "<\\/")
    # 12/18 手本 recheck5：曜日だけ開く催し（ほしだ＝土日祝）は日程の欄にも書く（tools/kaisaibi.json の dow）
    try:
        _kd = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kaisaibi.json"), encoding="utf-8"))
        _kd = next((v for k, v in _kd.items() if re.sub(r"\s+", "", k) == re.sub(r"\s+", "", nm)), {})
        if _kd.get("dow") and not _kd.get("days") and _kd["dow"] not in when: when = f"{when}の{_kd['dow']}だけ（平日は休み）" if _kd["dow"] == "土日祝" else f"{when}の{_kd['dow']}だけ"
    except Exception: pass
    if when.count("（") > when.count("）"): when += "）" * (when.count("（") - when.count("）"))   # 12/19 変さがし：集めた日付の文「1月7日（木）（2027/1/7 13:00～15:00（申込不要…対象）」で閉じかっこが1つ足りない → 数をそろえる
    big = f'<div class="w"><span>日程</span><b>{e(when)}</b></div>'
    # 11/9 全文点検：「いまは／公式ページで」は意味が通らない → 開催の状態が分かる時だけ出す
    if stat: big += f'<div><span>いまは</span><b style="color:{pc};font-size:15px;font-family:\'Zen Kaku Gothic New\';font-weight:700">{e(stat)}</b></div>'
    # 11/20 料金が分かる時は「入場：公式で確認」を出さない（下の「料金」の行で分かる）
    if sp["free"] or (not mo.get("price") and FUYOU.search(mo.get("note", ""))): big += f'<div><span>入場</span><b style="color:#2B2622;font-size:15px;font-family:\'Zen Kaku Gothic New\';font-weight:700">{("無料（一部有料）" if sp.get("part") else "無料") if sp["free"] else ("申し込みは不要（料金は公式で確認）" if FUYOU.search(mo.get("note", "")) else "公式で確認")}</b></div>'
    # 12/17 夜の提案（687/688/694/698）：「時間」「料金」の1つの欄に、最終入場・受付・予約・申込が混ざって読みにくかった → 区切りごとに別の欄へ（文はそのまま・並べ替えるだけ）
    def _wake(t, rx):
        seg, cur, dep = [], "", 0   # かっこの中では切らない（「（開場17:00、最終入場21:30）」）
        for ch in (t or ""):
            dep += ch in "（(" ; dep -= ch in "）)"
            if dep <= 0 and ch in "、／":
                seg.append(cur.strip()); cur = ""; dep = 0
            else:
                cur += ch
        seg = [x for x in seg + [cur.strip()] if x]
        if len(seg) < 2: return t, ""
        a_ = [x for x in seg if not re.match(rx, x)]; b_ = [x for x in seg if re.match(rx, x)]
        return ("、".join(a_), "、".join(b_)) if a_ and b_ else (t, "")
    _rows = []
    _t, _t2 = _wake(mo.get("time"), r"(最終|受付|入場は|入館は|入園は)")
    _pr, _pr2 = _wake(mo.get("price"), r"(要予約|予約|事前予約|申込|申し込み|整理券|抽選|先着)")
    for lb, v in (("時間", _t), ("最終・受付", _t2), ("料金", _pr), ("予約・申込", _pr2), ("申し込み", KY.mosu_bun(nm, d0)), ("休み", KY.yasumi_bun(KAISAI.get(re.sub(r"\s+", "", nm)), d0, sp["st"], sp["en"]) if sp["st"] and re.fullmatch(r"\d{4}-\d\d-\d\d", sp["en"] or "") and sp["en"] >= TODAY else ""), ("駐車場", mo.get("park"))):
        if v: big += f'<div class="w"><span>{lb}</span><b style="font-size:15px;font-family:\'Zen Kaku Gothic New\';font-weight:700;line-height:1.7">{e(v)}</b></div>'
    big += f'<div class="w"><span>場所</span><b>{e(where if where.startswith(fu) else fu + where)}</b></div>'
    q = sp["map"] or (sp["place"] + " " + sp["city"])
    act = f'<a class="o" href="{e(sp["url"])}" target="_blank" rel="noopener">公式ページで最新の情報を見る</a>'  # 1/2 ボタンは表のすぐ下（前は地図と文の下＝2画面下で、押された数がほぼ0だった）
    act += f'<a class="g" href="https://www.google.com/maps/search/?api=1&amp;query={e(q)}" target="_blank" rel="noopener">地図で場所を見る</a>'
    # 11/24 夜：同じ催しの中の別の回（予約制の特別拝観など）は、公式の別のボタンで分けて出す（券の広告と混ぜない）
    for x in mo.get("links", []):
        act += f'<a class="g" href="{e(x[1])}" target="_blank" rel="noopener">{e(x[0])}</a>'
    # 11/27 夜の案・owner「新しいこともどんどん」：行く日を忘れない「カレンダーに入れる」（広告ではない・自動で保存はしない）。
    # 3日までの催しは開く日を、長い催しは終わる日を「きょうまで」の予定に。日付が公式で決まっている物だけ。
    if re.fullmatch(r"\d{4}-\d\d-\d\d", sp["st"]) and re.fullmatch(r"\d{4}-\d\d-\d\d", sp["en"]) and sp["en"] >= TODAY and not _mt and not _jo:
        _s, _e = datetime.date.fromisoformat(sp["st"]), datetime.date.fromisoformat(sp["en"])
        _short = (_e - _s).days <= 2
        _a, _b = ((max(_s, d0), _e) if _short else (_e, _e))
        _ttl = nm if _short else f"{nm}（きょうまで）"
        _cu = ("https://calendar.google.com/calendar/render?action=TEMPLATE&text=" + urllib.parse.quote(_ttl)
               + f"&dates={_a:%Y%m%d}/{(_b + datetime.timedelta(days=1)):%Y%m%d}&ctz=Asia%2FTokyo"
               + "&location=" + urllib.parse.quote(q) + "&details=" + urllib.parse.quote(f"公式ページ：{sp['url']}\nTOWN NOTE：{BASE}/o/{sp['id']}"))
        act += f'<a class="g" href="{e(_cu)}" target="_blank" rel="noopener" data-k="1件｜カレンダー">{"行く日をカレンダーに入れる" if _short else f"{_e.month}/{_e.day}までをカレンダーに入れる"}</a>'
    ads = False
    _mo = MORE.get(re.sub(r"\s+", "", nm)) or {}
    _collab = "コラボ" in (_mo.get("price", "") + _mo.get("note", "")) if isinstance(_mo, dict) else False
    if _collab and _mo.get("src"):   # 12/16 夜の提案：コラボの催しで「前売り券」が施設の通常券を向いていた → コラボ券は公式へ・通常券はそうと書く
        act += f'<a class="g" href="{e(_mo["src"])}" target="_blank" rel="noopener" data-k="1件｜コラボ券 公式">コラボ券は公式で見る</a>'
    for x in TK.get(nm, []):
        _lb = "施設の通常の入場券（コラボ券ではありません）" if _collab else x[0]
        act += f'<a class="g" href="{e(x[1])}" target="_blank" rel="nofollow noopener sponsored">{e(_lb)}を見る</a>'; ads = True
    yh = ""
    if yado.get(sp["key"]):
        ads = True
        li = "".join(f'<li><a href="{e(h["u"])}" target="_blank" rel="nofollow noopener sponsored">{e(h["n"])}<span>{"すぐそば" if h["km"] < 0.1 else str(h["km"]) + "km"}{"・★" + str(h["r"]) if h.get("r") else ""}{"・" + format(int(h["min"]), ",") + "円〜" if h.get("min") else ""}</span></a></li>' for h in yado[sp["key"]][:3])
        yh = f'<h2>近くの宿</h2><p class="cap">楽天トラベルの評価3.5以上を、ここからの近さで選びました（PR）</p><ul class="yl">{li}</ul>'
    sh = sakuhin.botan(nm)  # 12/28 人気の作品の催しに、作品の漫画などを楽天でさがす広告ボタンを1つ（1/2 下の段から公式ボタンの並びへ）
    # 12/4 同じ街で同じ時期に開かれるおでかけ（一覧の日程が重なる物だけ数える）
    def _ov(o):
        if not (re.fullmatch(r"\d{4}-\d\d-\d\d", sp["st"] or "") and re.fullmatch(r"\d{4}-\d\d-\d\d", o["st"] or "")): return False
        a1, a2 = sp["st"], sp["en"] if re.fullmatch(r"\d{4}-\d\d-\d\d", sp["en"] or "") else sp["st"]
        b1, b2 = o["st"], o["en"] if re.fullmatch(r"\d{4}-\d\d-\d\d", o["en"] or "") else o["st"]
        if not (a1 <= b2 and b1 <= a2 and b2 >= TODAY): return False
        _k = lambda x: KAISAI.get(re.sub(r"\s+", "", x["name"]))
        return max(a1, b1, TODAY) > min(a2, b2) or KY.tomo(_k(sp), _k(o), max(a1, b1, TODAY), min(a2, b2))
    ovl = [o for o in spots if o is not sp and o["pref"] == p and o["city"] == sp["city"] and _ov(o)]
    oh = ""
    if ovl:
        oh = (f'<h2>{e(tw if (tw := town(sp["city"])) else p)}で同じ時期に開かれるおでかけ</h2><p class="cap">日程が重なる物が、ほかに{len(ovl)}件あります（関西おでかけリストの日程から）。</p>'
              + "".join(f'<a class="fc" href="/o/{o["id"]}" data-s="{o["st"]}" data-e="{o["en"] or o["st"]}"><small>{e(o["city"])}{"｜" + e(o["place"]) if o["place"] else ""}</small><b>{e(o["name"])}</b><span>{e(jd(o["st"]) + ("〜" + jd(o["en"]) if o["en"] and o["en"] != o["st"] else ""))}</span></a>' for o in ovl[:6]))
    _sh = {id(o) for o in ovl[:6]}
    near = [o for o in spots if o is not sp and id(o) not in _sh and o["pref"] == p and o["city"] == sp["city"]][:4]
    near += [o for o in spots if o is not sp and id(o) not in _sh and o["pref"] == p and o not in near][:6 - len(near)]
    nh = "".join(f'<a class="fc" href="/o/{o["id"]}"' + (f' data-s="{o["st"]}" data-e="{o["en"] or o["st"]}"' if o["st"] else "") + f'><small>{e(o["city"])}{"｜" + e(o["place"]) if o["place"] else ""}</small><b>{e(o["name"])}</b><span>{e(jd(o["st"]) + ("〜" + jd(o["en"]) if o["en"] and o["en"] != o["st"] else "") if o["st"] else o["dline"])}</span></a>' for o in near)
    tw = town(sp["city"])
    lbl = re.split(r"[・、（(]|\s+(?:本館|新館)?\d+階", sp["place"])[0] if sp["place"] and len(sp["place"]) >= 16 else sp["place"]  # 長い名前は最初の会場だけ
    lbl = lbl if lbl and len(lbl) < 16 else tw
    msvg = spot_map.render(p, nm, sp["city"], lbl)
    mapd = f'<div class="tmap">{msvg}<p>会場は、{e(tw)}のこのあたりです</p></div>' if msvg else ""
    mh = f'<a class="fc" href="{MACHI[sp["city"]]}"><small>街のこと</small><b>{e(sp["city"])}の地価 2026</b><span>国の地価公示の数字で、住宅地の1年の動きを見ます。</span></a>' if sp["city"] in MACHI else ""
    mnh = ""
    if mh and MNUM.get(sp["city"]):  # 12/4 この街の数字（街のページの数字をそのまま・1〜2行）
        mnh = f'<h2>この街の数字</h2><p class="cap">{e(MNUM[sp["city"]])}（国の地価公示などの公式の数字）</p>{mh}'; mh = ""
    # 12/4 行き方：公式で確かめた欄（odekake_more の note・カードのメモ）に駅・バスの道のりが書いてある時だけ
    _src = " ".join(x for x in (mo.get("note") or "", kv.get("メモ") or "") if x)
    _acc = [z for z in re.split(r"(?<=。)", _src) if re.search(r"駅|バス|シャトル|行き方", z) and len(z) < 160]
    _o = _OGP.get(sp["url"]) or {}
    _oi = _og_intro(_o.get("desc", ""), nm)
    if _hi_chigau(_o.get("desc") or "", sp["st"], sp["en"]): _oi = ""
    if _OGN.get((_o.get("desc") or "")[:60], 0) > 1: _oi = ""
    if _oi and (_oi[:18] in lead or len(set(_oi) & set(lead)) > len(set(_oi)) * .85): _oi = ""
    if re.search(r"未定|見送", mo.get("note") or ""): _oi = ""  # 12/22 西大寺 節分：紹介の定型文が「豆まきが行われます」と言い切るが、同じページに今年は未定とある → 自分の文だけ出す
    ih = (f'<h2>公式ページの紹介</h2><p class="lead">{e(_sn(_o.get("site")))}では「{e(_oi.rstrip("。"))}」と紹介されています。</p><p class="cap">出典：{e(_sn(_o.get("site")))}（<a href="{e(sp["url"])}" target="_blank" rel="noopener">元のページ</a>）</p>') if _oi else ""
    ah = (f'<h2>行き方</h2><p class="lead">{e("".join(dict.fromkeys(_acc)).replace("行き方：", ""))}</p><p class="cap">公式の案内に書いてある道のりです。電車・バスの時刻は公式でご確認ください。</p>') if _acc else ""
    page = f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:type" content="article"><meta property="og:url" content="{canon}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{BASE}/assets/ogp.png"><meta name="twitter:card" content="summary"><link rel="icon" href="/assets/ogp.png"><link rel="apple-touch-icon" href="/assets/icon-180.png"><link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#FFFFFF">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Jost:wght@300..600&family=Shippori+Mincho:wght@500;600;700&family=Zen+Kaku+Gothic+New:wght@500;700&display=swap" rel="stylesheet">
<script type="application/ld+json">{ld}</script><style>{CSS}</style>
<script src="/assets/night.js?v=30"></script><script src="/assets/menu.js?v=49" defer></script><script src="/assets/v2sub.js?v=12" defer></script></head>
<body style="--pc:{pc}"><div class="wrap"><div class="head"><img src="/assets/logo-s.png?v=2" width="60" height="60" alt="TOWN NOTE のロゴ">
<div class="en">{SLUG[p].upper()} ─ ODEKAKE</div><h1>{e(nm)}<span>{"" if re.search(r'20[23]\d', nm) else yr + " "}日程・場所</span></h1><p class="sub">{e(where if where.startswith(fu) else fu + where)}</p><div class="upd">{upd} 確認</div></div>
<div class="big">{big}</div><div class="act">{act}{sh}</div>{mapd}<p class="lead">{e(lead)}</p>{ih}{ah}{yh}{oh}
<h2>{e(p)}のほかのおでかけ</h2>{nh}{mh}{mnh}{nx1(sp["city"])}
<a class="back" href="/odekake-{SLUG[p]}">{e(p)}おでかけリストへ</a><a class="back" href="/odekake" style="margin-top:14px">関西おでかけリストへ</a>
<div class="note">日程や料金は変わることがあります。出かける前に、必ず公式ページで確かめてください。{"<br>「前売り券」「近くの宿」のリンクは広告です。" if ads else ""}{"<br>「楽天」のボタンは広告です。" if sh else ""}</div>
<div class="ft">TOWN NOTE ─ 関西おでかけリスト</div></div>
<script>(function(){{/* 11/6 1件ずつのページの見られた数（オーナーの分は数えない） */try{{if(localStorage.getItem("usagi_owner")==="1")return;}}catch(e){{}}var r=document.referrer,x=r&&r.indexOf(location.host)<0?"（外から）":"";function c(k){{try{{var b=JSON.stringify({{k:k}});if(!(navigator.sendBeacon&&navigator.sendBeacon("/c",b)))fetch("/c",{{method:"POST",body:b,keepalive:true}});}}catch(e){{}}}}c("表示：1件ページ"+x);c("表示：1件ページ｜"+{jn});}})();</script></body></html>
"""
    open(f"links/o/{sp['id']}.html", "w", encoding="utf-8").write(page)

# サイトの地図：/o/ を全部入れかえる
sm = open("links/sitemap.xml", encoding="utf-8").read()
sm = re.sub(r"<url><loc>https://kansai\.townnote\.app/o/[^<]*</loc>.*?</url>\n?", "", sm)
add = "".join(f"<url><loc>{BASE}/o/{sp['id']}</loc><lastmod>{TODAY}</lastmod></url>\n" for sp in spots if sp["id"] not in SAME)
sm = sm.replace("</urlset>", add + "</urlset>")
open("links/sitemap.xml", "w", encoding="utf-8").write(sm)
print(len(spots), "spot pages")

# 11/8 オーナー「本気でやれよ」（Google にまだ載っていない）→ 1件ページはサイトマップにしか無く、どのページからもリンクされていなかった。
# 府県ページ（/odekake-osaka など）の「府県ごとに見る」の上に、その府県の1件ページへの一覧（たたんだ形）を足して、Google がたどれるようにする。
for p, sl in SLUG.items():
    f = f"links/odekake-{sl}.html"
    if not os.path.exists(f): continue
    h = open(f, encoding="utf-8").read()
    h = re.sub(r'<!--o-list-->.*?<!--/o-list-->', "", h, flags=re.S)
    ps = sorted([o for o in spots if o["pref"] == p], key=lambda o: o["st"] or "9999")
    if not ps: continue
    li = "".join(f'<li><a href="/o/{o["id"]}">{e(o["name"])}<span>{e(jd(o["st"]) if o["st"] else o["dline"])}</span></a></li>' for o in ps)
    blk = ('<!--o-list--><style>.olist{margin:18px 0 6px;border-top:1px solid #E4E5E8;border-bottom:1px solid #E4E5E8}.olist summary{cursor:pointer;list-style:none;padding:12px 2px;font-size:13px;font-weight:700;color:#5E544D;text-align:center}'
           '.olist summary::-webkit-details-marker{display:none}.olist ul{list-style:none;margin:0;padding:0 0 10px}.olist li a{display:flex;justify-content:space-between;gap:10px;padding:8px 4px;border-top:1px solid #F1F2F4;color:#2B2622;text-decoration:none;font-size:13px;line-height:1.5}'
           '.olist li a span{flex:none;color:#8C7B6E;font-size:11.5px}</style>'
           f'<details class="olist"><summary>{e(p)}のおでかけを1件ずつ見る（日程・アクセス・{len(ps)}件）</summary><ul>{li}</ul></details><!--/o-list-->')
    h = h.replace('<div class="tip"><nav class="prefnav"', blk + '<div class="tip"><nav class="prefnav"', 1)
    open(f, "w", encoding="utf-8").write(h)
