"""開店・閉店ニュースを、公式の発表から機械で毎日集める（11/17 夜〜。オーナー「手抜き」「UI/UXは素晴らしいものに」を受けて）。
それまでは月が1件ずつ手で足していた（関西28件）。外のまとめは月に約1,000件（kaiten-1117/sources.md の推測）なので、桁が足りなかった。

元（どれも会社・施設の公式の発表。外のまとめサイトの文は使わない）：
  1. PR TIMES の新着（https://prtimes.jp/sitemap-news.xml、約15時間ぶん）。題で「オープン・開店・閉店・出店」などを選び、
     発表のページを開いて、位置情報（店舗・民間施設）か本文の「住所・所在地」で府県を決める。本文の「営業時間」「アクセス」も拾う。
  2. ローソンの新店（関東・近畿の表。開店日・住所が表で出ている）。
  3. ダイソーの NEW SHOP（題に府県が入っている。住所は出ていないので、府県と店名だけ）。
画像は使わない（PR TIMES の画像は報道の目的だけ。報道規約3条1項・6条）。文は題と本文の事実（住所・時間・駅）だけを短く。

使い方: python3 tools/kaiten/collect.py kansai|kanto [YYYY-MM-DD]
  kansai → tools/kaiten/kansai.json（usagi）、kanto → data/kaiten.json（akari に同じ物を置く）に足す。
  見た発表は seen.json（14日）に残して、2回開かない。1回に開く発表は60件まで（相手のサイトに負担をかけない。1.2秒あける）。
"""
import datetime, html, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request

REGION = sys.argv[1] if len(sys.argv) > 1 else "kansai"
TODAY = datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).date()
HERE = os.path.dirname(os.path.abspath(__file__))
PREFS = {"kansai": ["大阪府", "京都府", "兵庫県", "奈良県", "滋賀県", "和歌山県"],
         "kanto": ["東京都", "神奈川県", "埼玉県", "千葉県", "茨城県", "栃木県", "群馬県"]}[REGION]
SHORT = {p: re.sub(r"[都府県]$", "", p) if p != "東京都" else "東京" for p in PREFS}
# usagi と akari で置き場所がちがう
DATA = os.environ.get("KAITEN_DATA") or os.path.join(HERE, "kansai.json")
SEEN = os.environ.get("KAITEN_SEEN") or os.path.join(HERE, f"seen-{REGION}.json")
UA = {"User-Agent": "Mozilla/5.0 (compatible; TownNoteBot/1.0; +https://kansai.townnote.app/)"}
MAXOPEN = 60

# 題で選ぶ・外す言葉
WANT = re.compile(r"オープン|ＯＰＥＮ|OPEN|開店|閉店|出店|新店|移転|開業|グランドオープン|リニューアル")
NOT = re.compile(r"ブースを出|出展|展示会|講演会|トークイベント|相談会|オンライン|ＥＣ|EC|Amazon|楽天市場|TikTok|アプリ|サイト|チャンネル|ウェビナー|セミナー|説明会|募集|求人|採用|大会|"
                 r"出店者|催事|販売開始|発売|予約開始|配信|放送|連載|ラボ|オープンイノベーション|オープンハウス|オープンキャンパス|"
                 r"オープンソース|オープンデータ|オープンAPI|記念|周年|特許|株式|決算|資金調達|提携|受賞|ランキング|調査|アンケート|動向|分析|開店後|オープン後|お披露目会|グランドメニュー")  # 12/24 もう開いている店の新作・献立の話（Cookie Monday・MARFA CAFE）
SHOPLOC = re.compile(r"店舗・民間施設")
# 11/23 夜の見回り：秋葉原UDXの「もりもり寿し」が、本文の会社の住所（大阪市北区）で関西に入った。
# 題か駅の名前に、ほかの地方の地名だけがある時は載せない。
AWAY = {"kansai": r"東京|秋葉原|渋谷|新宿|池袋|銀座|有楽町|丸の内|表参道|原宿|六本木|品川|上野|浅草|吉祥寺|立川|町田|横浜|川崎|みなとみらい|浦和|千葉|船橋|名古屋|博多|札幌|仙台|広島|金沢|福岡",
        "kanto": r"大阪|梅田|難波|なんば|心斎橋|天王寺|(?<!東)京都|河原町|神戸|三宮|姫路|奈良県|滋賀|大津|和歌山|名古屋|博多|札幌|仙台|広島|福岡"}[REGION]
# 12/15 夜：関東に「gashacoco アソビバ！徳島田宮」「明屋書店 大洲」（本社＝台東区の住所を拾った）、ヒカリエの本社住所で岡山・伊達の店が入っていた
# → ほかの地方の府県名（題・駅）も AWAY に足す（その地方の府県は足さない）
_OTHER = ["北海道", "青森", "岩手", "宮城", "秋田", "山形", "福島", "新潟", "富山", "石川", "福井", "山梨", "長野", "岐阜", "静岡", "愛知", "三重",
          "鳥取", "島根", "岡山", "広島", "山口", "徳島", "香川", "愛媛", "高知", "福岡", "佐賀", "長崎", "熊本", "大分", "宮崎", "鹿児島", "沖縄",
          "松山", "高松", "倉敷", "伊達", "大洲", "旭川", "函館", "新潟", "浜松", "静岡", "岐阜", "四日市", "那覇",
          "白馬", "軽井沢", "ニセコ", "富良野", "蓼科", "越後湯沢"]  # 12/16 夜：「白馬・エコーランドに1号店」が本社（目黒）の住所で関東に入った
_OTHER += {"kansai": ["茨城", "栃木", "群馬", "埼玉", "神奈川", "横浜", "川崎", "船橋", "大宮", "浦和", "八王子", "町田"], "kanto": ["滋賀", "奈良", "兵庫", "和歌山", "川西", "西宮", "尼崎", "芦屋", "宝塚", "伊丹", "豊中", "吹田", "枚方", "姫路", "梅田", "心斎橋"]}[REGION]  # 12/16 夜 P0：「ラソラ川西」が本社（石岡）の住所で関東に入った
_NG = {"kansai": {"福島", "長野", "山口"}, "kanto": {"石川", "宮崎", "島根", "佐賀", "富山", "山口"}}[REGION]  # その地方にも同じ地名（大阪の福島区・河内長野、横浜の石川町・宮崎台、足立の島根、江東の佐賀）
_RX = {"岡山": "(?<!大)岡山", "浜松": "浜松(?!町)", "大分": "大分(?!け|割)"}  # 大岡山（大田区）・浜松町（港区）を外す
AWAY = AWAY + "|" + "|".join(_RX.get(w, w) for w in sorted(set(_OTHER) - _NG, key=len, reverse=True))
# 12/22 夜：「山口井筒屋店」「コンフォートホテル富山南口」が会社の本社（東京）の住所で東京に出ていた → _NG の地名も「県・市・駅・井筒屋」などが付けばほかの地方
AWAY += {"kansai": "|(?:福島|長野|山口)(?:県|市)|山口(?:駅|店|井筒屋)|長野(?:駅|店)|郡山", "kanto": "|(?:石川|宮崎|島根|佐賀|富山|山口)(?:県|市|駅|店|[東西南北]口)|山口井筒屋"}[REGION]
HOME = {"kansai": r"大阪|梅田|難波|なんば|心斎橋|天王寺|(?<!東)京都|神戸|三宮|姫路|奈良|滋賀|大津|草津|和歌山|関西|近畿",
        "kanto": r"東京|秋葉原|渋谷|新宿|池袋|銀座|横浜|川崎|大宮|浦和|千葉|船橋|柏|埼玉|神奈川|茨城|栃木|群馬|関東|首都圏"}[REGION]


def get(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25)
    b = r.read()
    cs = (re.search(rb'charset=["\']?([\w-]+)', b[:4000]) or [None, b"utf-8"])[1].decode().lower()
    return b.decode("cp932" if cs in ("shift_jis", "sjis", "x-sjis") else cs, "replace")


def text(h):
    h = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>", "", h, flags=re.S)
    h = re.sub(r"<br\s*/?>|</p>|</h\d>|</li>|</div>|</tr>|</dd>|</dt>", "\n", h)
    h = re.sub(r"</t[dh]>", " | ", h)
    h = html.unescape(re.sub(r"<[^>]+>", "", h))
    h = re.sub("[\u200b\u200c\u200d\u2060\ufeff]", "", h)  # 12/29 見えない文字（住所の途中に入り、地図で市が合わなくなった）
    h = re.sub(r"[ \t　\xa0]+", " ", h)
    return re.sub(r"\n\s*\n+", "\n", h)


def z2h(s):
    return s.translate(str.maketrans("０１２３４５６７８９：（）～", "0123456789:()〜"))


def find_date(s, pub):
    """題・本文の「11月20日」「2026年12月4日」を、発表の日に近い未来/過去の日付にする。"""
    s = z2h(s)
    out = []
    for m in re.finditer(r"(?:(20\d\d)\s*年\s*)?(\d{1,2})\s*月\s*(\d{1,2})\s*日", s):
        y = int(m.group(1)) if m.group(1) else pub.year
        try:
            d = datetime.date(y, int(m.group(2)), int(m.group(3)))
        except ValueError:
            continue
        if not m.group(1) and d < pub - datetime.timedelta(days=60):
            d = d.replace(year=y + 1)
        out.append(d)
    # 11/23 夜の見回り：「12/4（金）オープン」が読めず、本文の別の日（2/13）を開店日にしていた → 曜日のついた「月/日（曜）」も読む
    for m in re.finditer(r"(?<![\d/])(\d{1,2})/(\d{1,2})\s*[（(][月火水木金土日]", s):
        try:
            d = datetime.date(pub.year, int(m.group(1)), int(m.group(2)))
        except ValueError:
            continue
        if d < pub - datetime.timedelta(days=60):
            d = d.replace(year=pub.year + 1)
        out.append(d)
    for m in re.finditer(r"(20\d\d)[./](\d{1,2})[./](\d{1,2})", s):
        try:
            out.append(datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))))
        except ValueError:
            pass
    return out


# 12/23 かぎかっこの直後がこの形なら、それはお店ではなく料理・設備・製品・しくみの名前
NOTNAME = re.compile(r"^[」』”]?(?:など|や「|や『|＆|&|も|が|を|へ|で|の)?(?:新登場|が?登場[！!]|を?公開|を?導入|本格展開|を?提供|が?見つかる|へ全面|に参画|を?搭載|は捨てずに)")
ABROAD = re.compile(r"(?:中国|アジア|タイ|台湾|韓国|香港|マレーシア|ベトナム|シンガポール|米国|アメリカ|ハワイ)(?:・アジア)?(?:国内)?(?:に|で|へ)?(?:初出店|1号店|初のフードコート|初進出)")


def name_of(title):
    """12/22 夜：「焼肉ホルモン 龍の巣」の店が「シン新宿三丁目店」、「もつ焼きばん」の店が「大宮店」、「ネクステージ桜井店」が「総合店」と出ていた
    → 地名だけの店名は前の【】「」のお店の名前とつなぐ。「総合店」のような種類の言葉は名前にしない"""
    # 1/1 「サブウェイ、駅直結の商業施設「戸塚モディ」に出店！…『戸塚MODI店』」が「戸塚モディ 戸塚MODI店」になり、同じ店が2回出ていた → 出店する会社＋支店名
    m = re.match(r"\s*([^「」『』、。！!？?\s]{2,16})、[^！!。]*[「『]([^「」『』]{2,24})[」』](?:に|へ)(?:新規)?(?:出店|オープン|進出)[^「『]*(?:[「『]([^「」『』]{2,24}店)[」』])?", title)
    if m and not re.search(r"県|都|府|市$|区$|社$", m[1]): return m[1] + " " + (m[3] or m[2] + ("" if m[2].endswith("店") else "店"))
    n = _name_of(title)
    if re.fullmatch(r"(?:総合|路面|旗艦|新|直営|常設)(?:店|店舗)", n):
        c = [x for x in re.findall(r"[「『]([^「」『』]{3,40}店)[」』]", title) if x != n]
        return c[0] if c else ""
    if re.fullmatch(r"(?:シン|新)?[一-龥]{1,6}(?:駅前|[東西南北]口|[一二三四五六七八九十\d]丁目)?店", n):
        i = title.find(n)
        c = [x.strip() for x in re.findall(r"[【「『]([^【】「」『』]{2,16})[】」』]", title[:max(i, 0)])
             if not x.strip().endswith("店") and not re.search(r"月|日|年|！|オープン|OPEN|開店|出店|限定|お知らせ|新店|速報|初", x)]
        if c: return c[-1] + " " + n
        pre = re.split(r"[！!？?。、\s】\]）)」』“”]", title[:max(i, 0)].rstrip("「『"))[-1]
        if 2 <= len(pre) <= 16 and not re.search(r"[のがをにではも]$|県|都内|市に|号", pre): return pre + " " + n
    return n


def _name_of(title):
    t = title.replace("『", "「").replace("』", "」")
    # 「A」「B」が…オープン → A・B（主語のかぎかっこ）
    # 「を」は「…をオープン」の時だけ（11/17「こだわりの「だし」を承継」を店の名前にしていた）
    m = re.search(r"((?:「[^」]{1,40}」[、・と\s]*)+)(?:が|を(?=[^、。]{0,8}(?:オープン|OPEN|開店|開業|出店))|は|、が|の\d)", t)
    if m:
        ns = [x for x in re.findall(r"「([^」]{1,40})」", m.group(1)) if not re.search(r"楽しさ|体感|^初$|^新$", x)]
        if ns:
            return "・".join(ns)[:50]
    # オープン等の直前のかぎかっこ
    m = list(re.finditer(r"「([^」]{2,40})」", t[:max((t.find(w) for w in ("オープン", "OPEN", "開店", "閉店", "出店", "開業") if w in t), default=len(t))]))
    if m:
        n = m[-1].group(1)
        # 「大日店」だけの時は、前のかぎかっこ（お店の名前）とつなぐ
        if len(n) <= 7 and n.endswith("店") and len(m) > 1:
            n = m[-2].group(1) + " " + n
        elif len(n) <= 7 and n.endswith("店"):
            # 11/17「ラーメン魁力屋「東久留米店」」→ かぎかっこの前のお店の名前とつなぐ
            pre = re.split(r"[！!？?。、】\]）)]", t[:m[-1].start()])[-1].strip()
            if 2 <= len(pre) <= 24:
                n = pre + " " + n
        return n
    # 12/15 夜の見回り：「ゴーゴーカレー永福町店、12月15日オープン！永福町の「福」にちなんだ…「ゴーゴーみくじ」」で
    # 「福」…「ゴーゴーみくじ」をまたいで名前にしていた → 題の頭の「〇〇店、」を先に・かぎかっこの中に別のかぎかっこを入れない
    m = re.match(r"\s*([^「」『』、。！!？?\s]{2,30}?店)[、,\s]", title)
    if m:
        return m.group(1)
    # 12/17 夜の UI/UX：「109シネマズ二子玉川、12月1日（火）リニューアルオープン！…映画『アット・ザ・ベンチ』」の映画名を店名にしていた
    # → 題の頭が「名前、○月○日…オープン」ならその名前。後ろのかぎかっこは映画・メニュー・催しの名前なら使わない
    m = re.match(r"\s*([^「」『』、。！!？?]{2,30}?)[、,]\s*\d{1,2}月\d{1,2}日[^、。！!]{0,14}(?:オープン|OPEN|開店|開業)", title)
    if m:
        return m.group(1).strip()
    for a, b in (("「", "」"), ("『", "』"), ("“", "”")):
        for m in re.finditer(re.escape(a) + r"([^「」『』“”]{2,40}?)" + re.escape(b), title):
            n = m.group(1).strip()
            if re.search(r"(映画|作品|アニメ|ドラマ|メニュー|新商品|イベント|キャンペーン|フェア|展)\s*$", title[:m.start()]):
                continue
            if not re.search(r"^(初|新|話題|待望|ついに)$", n):
                return n
    return ""


def pref_of(s):
    s = s.replace("東京都", "東京 都")  # 12/23 「東京都府中市」の中の「京都府」を拾い、府中市役所のタリーズが京都の店になっていた
    for p in PREFS:
        if p in s.replace("東京 都", "東京都") and (p != "京都府" or p in s):
            return p
    return ""


def owari(body, d):
    """12/23 期間限定の店の終わりの日を本文の「12月2日（水）〜12月8日（火）」「12月1日から12月13日まで」から拾う。始まりがその店の日と同じ物だけ。2つの会場で終わりがちがう時は入れない（人が見る）"""
    y = r"(?:(20\d\d)[年/.]\s*)?"
    w = r"\s*日?\s*(?:[（(][^）)]{1,6}[）)])?\s*"
    got = set()
    for m in re.finditer(y + r"(\d{1,2})[月/.]\s*(\d{1,2})" + w + r"(?:\d{1,2}[:：]\d\d\s*)?(?:[~～〜\-－–―ー]|から)\s*" + y + r"(?:(\d{1,2})[月/.]\s*)?(\d{1,2})\s*日?", z2h(body)):
        if (int(m.group(2)), int(m.group(3))) != (d.month, d.day):
            continue
        mo = int(m.group(5) or m.group(2))
        try:
            e = datetime.date(int(m.group(4) or (d.year + (mo < d.month))), mo, int(m.group(6)))
        except ValueError:
            continue
        if d < e <= d + datetime.timedelta(days=400):
            got.add(e)
    return got.pop() if len(got) == 1 else None


def kind_of(title):
    if re.search(r"閉店|閉館|休館|営業終了|クローズ", title):  # 12/15 「全館休館」が開店と出ていた（Bunkamura）
        return "close"
    if re.search(r"期間限定|POP\s*-?\s*UP|ポップアップ|ＰＯＰ", title, re.I):
        return "pop"
    return "open"


def prtimes(seen, have):
    xml = get("https://prtimes.jp/sitemap-news.xml")
    adds, opened = [], 0
    for m in re.finditer(r"<loc>(.*?)</loc>.*?<news:publication_date>(.*?)</news:publication_date>.*?<news:title>(.*?)</news:title>", xml, re.S):
        u, pd, t = m.group(1).strip(), m.group(2)[:10], html.unescape(m.group(3)).strip()
        if u in seen or u in have or not WANT.search(t) or NOT.search(t):
            continue
        if opened >= MAXOPEN:
            break
        seen[u] = TODAY.isoformat()
        opened += 1
        try:
            h = get(u)
        except Exception as e:
            print("ERR", u, str(e)[:80])
            continue
        time.sleep(1.2)
        x = from_release(u, t, datetime.date.fromisoformat(pd), h)
        if x:
            adds.append(x)
    return adds


def jikan_zenbu(body, tm):
    """12/28 営業時間が何行にも分かれた発表で1行目だけを拾い、「ランチだけ」「平日だけ」の時間が出ていた（わらやき屋・かっぱ寿司など15店）
    → 続きの行（ディナー・土日祝・午後の部…）もつなぐ。長すぎる時は、欠けた時間を出すより空にする。"""
    if not re.search(r"\d{1,2}\s*[:：時]", tm): return tm
    han = r"\d{1,2}\s*[:：時]\s*\d{0,2}\s*分?\s*[~〜～\-–－―]\s*翌?\s*\d{1,2}\s*[:：時]"
    atama = r"^[\[［【・■\s]*(?:平\s*日|全日|[月火水木金土日祝](?:[曜～〜~・、,\-/／:：\s\d]|祝|日)|ランチ|ディナー|モーニング|朝|昼|夜|第[一二三1-3]部|午[前後]|カフェ|バー|\d{1,2}\s*[:：]\s*\d{2}\s*[~〜～\-–－])"
    for m in re.finditer(r"営業時間", body):
        g = [s.strip() for s in body[m.end():m.end() + 260].split("\n")]
        g[0] = re.sub(r"^[^\n\d]{0,4}?[:：]\s*", "", g[0]).lstrip(" 】」)）")
        if not any(re.search(han, s) and tm[:12] in s for s in g[:3]): continue
        out = []
        for i, s in enumerate(g[:9]):
            if not s or re.match(r"[（(]予定", s): continue
            if out and "営業時間" in s: break
            if re.search(han, s) and (not out or re.match(atama, s)):
                out.append(re.sub(r"\s+", " ", re.sub(r"\s*(?:[（(][^（()）]*(?:L\.?\s?O|ラスト|最終)[^（()）]*[)）]|※.*$)", "", s)).strip(" ・"))
            elif out and not re.match(r"[※（(]", s): break
        if len(out) < 2: return tm
        z = "／".join(dict.fromkeys(out))  # 同じ時間が2回書かれた発表がある
        return z if len(z) <= 110 else ""
    return tm


def from_release(u, t, pub, h):
    i, j = h.find('id="press-release-body"'), h.find("このプレスリリースには")
    body = text(h[i:j] if i > 0 and j > i else h)
    loc = text(h[h.find("位置情報"):h.find("位置情報") + 3000]) if "位置情報" in h else ""
    loc = re.sub(r"\s+", "", loc.split("ダウンロード")[0].split("関連リンク")[0])
    shops = [m.group(1) for m in re.finditer(r"((?:" + "|".join(PREFS) + r")[^（(]{0,12})[（(]店舗・民間施設", loc)]
    # 会社概要・問い合わせより前だけ（本社の住所を拾わない）
    body = re.sub(r"[ \t]*\n[ \t]*\|[ \t]*\n[ \t]*", "：", body)  # 表（項目 | 中身）を「項目：中身」に
    body = re.split(r"【?会社概要】?|■会社概要|＜会社概要＞|会社情報\n|本件に関する(?:お)?問い?合わせ|報道関係者", body)[0]
    addr = ""
    for m in re.finditer(r"(?:住所|所在地|場所|店舗所在地)\s*[:：]?\s*(?:〒?\s*\d{3}-?\d{4}\s*)?([^\n]{6,60})", body):
        a = re.split(r"[:：][^\s:：\d]{2,8}[:：]", z2h(m.group(1)))[0].strip(" ・:：")
        if re.search(r"代表|運営|は、|が運営|本社", a) or not re.search(r"\d|丁目|番地", a):
            continue
        a = re.split(r"[)）](?!.*[（(])", a)[0] if a.count(")") + a.count("）") > a.count("(") + a.count("（") else a
        if a.count("(") + a.count("（") > a.count(")") + a.count("）"):   # 12/16 変さがし：「店名(住所…」が60字で切れて かっこが閉じない → 住所だけ（切れた最後の語は外す）
            _i = max(a.rfind("("), a.rfind("（")); _in = a[_i + 1:]
            a = (_in.rsplit(" ", 1)[0] if " " in _in.strip() else _in) if re.match(r"\S{2,3}[都道府県]", _in) else a[:_i].strip(" ・")
        _o = re.match(ALLP, a)
        if _o and _o.group(0) not in PREFS and not addr and not re.search(HOME, t):
            return None  # 12/22 店の所在地がほかの地方（富山県…）なのに読み飛ばして、後ろの本社（東京）を拾っていた
        if pref_of(a) or (shops and re.match(r"\S+?[市区町村]", a)):
            addr = a
            break
    oa = re.match(ALLP, addr)
    if oa and oa.group(0) not in PREFS:
        return None  # 11/17 住所がほかの地方（広島のお店が「位置情報」の別の店で大阪に入った）
    # 12/22 夜：マレーシア・富山・霧島の店が会社の本社（東京）の住所で出ていた → 拾った住所が会社の「本社所在地」と同じで、題か書き出しがほかの地方・海外なら載せない
    _hq = re.search(r"本社所在地</dt><dd[^>]*>([^<]+)", h)
    _nz = lambda v: re.sub(r"\D+", "-", re.sub(r"[\s〒＞>]|\d{3}-\d{4}", "", z2h(v).translate(str.maketrans("一二三四五六七八九", "123456789")))).strip("-")[:6]
    if addr and _hq and _nz(addr) and _nz(addr) == _nz(_hq.group(1)) and re.search(AWAY + r"|マレーシア|台湾|韓国|タイ(?:王国|・バンコク)|シンガポール|ベトナム|香港|上海|海外", t + " " + body[:400]) and not re.search(HOME, t):
        return None
    addr = re.sub(r"^[＞>：:\s]+", "", addr or "")  # 12/23 「＜住所＞ 千葉県…」の「＞」が場所の頭に残っていた
    p = pref_of(addr) or (pref_of(shops[0]) if shops else "")
    _st = re.search(r"([^\s「」『』、。:：・]{1,14}?)駅", z2h(body))
    if re.search(AWAY, t + " " + (_st.group(1) if _st else "")) and not re.search(HOME, t):
        return None  # 題・駅がほかの地方（本文の住所は本社のことが多い）
    if not p:
        return None  # この地方のお店ではない／お店の場所が書いていない
    city = shops[0][len(p):] if shops and pref_of(shops[0]) == p else ""
    pl = addr[len(p):] if addr.startswith(p) else (addr or city)
    pl = re.split(r"\s{2,}|※", pl)[0].strip()[:48]
    st = ""
    # 12/28 「①駅から徒歩3分」「4つの駅から徒歩3分」（後ろは天王寺の店の説明）を駅名にしていた → 駅の名前でない物は飛ばして次を見る
    m = next((q for q in re.finditer(r"[「『]?([^\s「」『』、。:：]{1,14}?駅)[」』]?[^\n。]{0,24}?徒歩\s*(?:約)?\s*(\d{1,2})\s*分", z2h(body))
              if not re.search(r"^(?:\d+|JR|ＪＲ)?駅$|つの駅|[①-⑳]|^(?:各|両|同|本|最寄り?|複数|近隣|主要)駅$", q.group(1))), None)
    if m:
        # 12/17 「最寄り駅は渋沢駅」の「は渋沢駅」を駅名にしていた → 頭の助詞を外す
        st = f"{re.sub(r'^(?:最寄り?駅?)?[はのがもでにへと]+', '', m.group(1))}から徒歩{m.group(2)}分"
    tm = ""
    # 12/23 「営業時間内は時間を気にせず…」のような文を拾っていた → 時刻のある所を先に選び、無ければ「〇〇に準ずる」だけ
    m = re.search(r"営業時間[^\n\d]{0,12}?(?:[:：]|は)?\s*((?:\d{1,2}\s*[:：時]|24時間|平日|月)[^\n]{0,49})", z2h(body)) or re.search(r"営業時間\s*(?:[:：]|は)?\s*([^\n]{2,30}準ずる)", z2h(body))  # 11/25「営業時間はは昼12時」になっていた
    if m:
        tm = re.split(r"※|（L\.?O|\(L\.?O|[:：][^\s:：\d]{2,8}[:：]|(?<=まで)として|(?<=\d時)として|、", m.group(1))[0].strip(" ・:：")[:40]
    tm = jikan_zenbu(z2h(body), tm)
    k = kind_of(t)
    ds = [d for d in find_date(t, pub) if pub - datetime.timedelta(days=45) <= d <= pub + datetime.timedelta(days=400)]
    if not ds:
        near = re.search(r"[^\n]{0,60}(?:オープン|開店|閉店|開業|OPEN)[^\n]{0,20}", body)
        ds = [d for d in find_date(near.group(0) if near else "", pub) if pub - datetime.timedelta(days=45) <= d <= pub + datetime.timedelta(days=400)]
    if not ds:
        return None  # 日付の無い発表は載せない（いつか分からない物は「速報」にならない）
    n = name_of(t)
    if not n or NOTNAME.search(t[t.find(n) + len(n):][:22]) or ABROAD.search(t):
        return None  # 12/23 料理・設備・製品の名前が店名になっていた（「ポークグリル」「レインボー」など）
    if re.search(r"モデルルーム|開店後|オープン後初|お披露目会|住宅展示場", t):
        return None  # 12/24 もう開いている店の新商品の催し（Cookie Monday）・マンションのモデルルームが、新しい店として入っていた
    if re.search(r"(?:大市|朝市|歳末市|フェア|セール|キャンペーン|バーゲン|まつり|祭り|物産展)$", n):
        return None  # 12/23 店の売り出し「歳末大市」（黒門中川）が、新しい店として入っていた（催しは おでかけ で出す）
    # 12/23 ブランド「TeaDrop.」が「東急フードショーエッジ」にオープン → 館の名前だけが店名になっていた
    m = re.search(r"「([^「」]{2,30})」[^「」]{0,14}「" + re.escape(n) + r"」内?[にへ]", t)
    if m: n = m.group(1) + " " + n + ("" if n.endswith("店") else "店")
    if "店" not in n:  # 12/23 「クラブピラティス」「セルフカフェ」だけでは、どこの店か分からない → 題に「名前…〇〇店」があれば、その店の名前まで入れる
        m = re.search(re.escape(n) + r"[」』]?(?:が|は)?[\s　]?([一-龥ァ-ヶー]{2,12}店)(?=[がはをに、。！!\s」』]|\d|$)", t)
        if m and not re.search(r"^(?:新|旗艦|路面|常設|直営|専門|号|初出|新規出)店$|百貨店|専門店", m.group(1)): n = n + " " + m.group(1)
    # 12/28 「【群馬県前橋市初】に大型複合店…」「【中野坂上駅徒歩3分】の好立地！」はかっこごと消すと助詞から始まる文になる → 後ろが助詞ならかっこの中の言葉を残す
    pt = re.sub(r"【([^】]*)】(?=[にのをがはでへ](?:[^ぁ-ん]|好))", r"\1", t)
    pt = re.sub(r"【[^】]*】|\[[^\]]{1,12}\]|［[^］]{1,12}］|\s+", " ", pt).strip()
    if len(pt) > 110:  # 12/11 前は79字で切って「…」＝途中で切れた文がページに出ていた → 句の切れ目で切り「…」を付けない
        pt = re.sub(r"[、｜| ！!。][^、｜| ！!。]*$", "", pt[:110]) or pt[:110]
    # 11/20 「【所在地】〒…」の書き方で「】」が先頭に残っていた（食の3重丸）→ 先頭・末尾のかっこと記号を落とす
    pl = pl.lstrip(" 】」）]：:・、").rstrip(" ：:・、"); tm = tm.lstrip(" 】」）]：:・、").rstrip(" ：:・、。")
    # 12/11 夜：題が「埼玉県八潮市に…」なのに、本文から会社の本社の住所（東京・調布）を拾って違う街に出していた → 題の府県と住所の府県が違う時は題を信じ、住所は題の市だけにする
    _tp = [f for f in SHORT if f in t]
    if len(_tp) == 1 and _tp[0] != p:
        _mc = re.search(re.escape(_tp[0]) + r"([^\s、。「」『』（）()]{1,6}?[市区町村])", t)
        p = _tp[0]; pl = _mc.group(1) if _mc else ""; st = ""
    tm = re.sub(r"^[>＞→\s]+", "", tm)
    tm = re.sub(r"[\s　・、■※]*(?:定休日|休業日|休館日|所在地|住所|アクセス|電話番号|TEL)\s*[:：]?\s*$", "", tm)  # 12/23 次の項目の見出しだけが後ろに残っていた
    tm = re.sub(r"^(?:[\[［](?!平|土)|定休日\s*[:：]\s*(?=\d)|\(予定\)\s*[:：]?\s*)", "", tm)  # 12/22 「[17:00〜翌5:00」「定休日:10:00〜18:00」
    x = {"d": ds[0].isoformat(), "k": k, "p": SHORT[p], "n": n, "pt": pt, "pl": re.sub(r"[・\s]*【\s*|\s*】", " ", pl + ("・" + st if st and st not in pl else "")).strip()[:70],
         "tm": tm, "u": u, "added": TODAY.isoformat(), "src": "prtimes", "auto": 1}
    if k == "pop" and len(ds) > 1 and ds[1] > ds[0]:
        x["end"] = ds[1].isoformat()
    if k == "pop":  # 12/23 終わりの日が拾えていない店が50あった → 本文の期間を読む（ds の2つ目より確か）
        e = owari(body, ds[0])
        if e:
            x["end"] = e.isoformat()
    if re.search(r"リニューアル", t):
        x["sub"] = "リニューアル"
    # 12/11 お店ではない「オープン」（検定・サイト・オンラインの店）が開店として載り、速報の列にも入った → 載せない
    if re.search(r"検定|オンライン(?:ストア|ショップ)|ECサイト|(?:公式|特設|Web|WEB|ウェブ)サイト(?:を|が)?(?:オープン|公開|開設)|無料公開|ベータ版|β版", x["n"] + " " + x["pt"]): print("お店ではない", x["n"]); return None
    return x


def lawson(have):
    u = {"kansai": "https://www.lawson.co.jp/newstore/kinki.html", "kanto": "https://www.lawson.co.jp/newstore/kantou.html"}[REGION]
    t = re.sub(r"\s+", " ", text(get(u)))
    adds = []
    for m in re.finditer(r"(" + "|".join(PREFS) + r") \| (20\d\d)年(\d\d)月(\d\d)日 \| ([^|]{1,40}?) \| ([^|]{4,80}?) \|", t):
        p, d, nm, ad = m.group(1), datetime.date(int(m.group(2)), int(m.group(3)), int(m.group(4))), m.group(5).strip(), z2h(m.group(6).strip())
        n = "ローソン " + nm + ("店" if not nm.endswith("店") else "")
        if (u, n) in have:
            continue
        adds.append({"d": d.isoformat(), "k": "open", "p": SHORT[p], "n": n, "pt": "ローソンの新しいお店（ローソンの新店情報より）。",
                     "pl": (ad[len(p):] if ad.startswith(p) else ad)[:60], "tm": "", "u": u, "added": TODAY.isoformat(), "src": "lawson", "auto": 1, "g": "コンビニ"})
    return adds


def daiso(have):
    u = "https://www.daiso-sangyo.co.jp/infolist/shop"
    h = get(u)
    adds = []
    for m in re.finditer(r'href="(https://www\.daiso-sangyo\.co\.jp/[\w/]+)" class="articleList-link">(.*?)</a>', h, re.S):
        tt = re.sub(r"\s+", " ", text(m.group(2))).strip()
        mm = re.search(r"(20\d\d)\.(\d\d)\.(\d\d).*?((?:DAISO|Standard Products|THREEPPY)[^（(]+?)\s*[（(](\S+?[都府県])[）)]\s*(オープン|改装)", tt)
        if not mm or mm.group(5) not in PREFS:
            continue
        n = mm.group(4).strip()
        if (m.group(1), n) in have:
            continue
        adds.append({"d": f"{mm.group(1)}-{mm.group(2)}-{mm.group(3)}", "k": "open", "p": SHORT[mm.group(5)], "n": n,
                     "pt": ("改装して新しくなりました" if mm.group(6) == "改装" else "新しく開いたお店") + "（大創産業の NEW SHOP のお知らせより）。",
                     "pl": "", "tm": "", "u": m.group(1), "added": TODAY.isoformat(), "src": "daiso", "auto": 1, "g": "100円ショップ",
                     **({"sub": "リニューアル"} if mm.group(6) == "改装" else {})})
    return adds

# 11/17 夜 オーナー「改善点ないか？」→ 数を増やす。チェーンの新店のお知らせ（全国）を読み、お店のページの「住所・所在地」で関西/関東だけ残す。
# (名前, 一覧のURL, 1件の正規表現（url, 発表日, 題）, 名前の頭, ジャンル)
ALLP = r"北海道|東京都|京都府|大阪府|(?:青森|岩手|宮城|秋田|山形|福島|茨城|栃木|群馬|埼玉|千葉|神奈川|新潟|富山|石川|福井|山梨|長野|岐阜|静岡|愛知|三重|滋賀|兵庫|奈良|和歌山|鳥取|島根|岡山|広島|山口|徳島|香川|愛媛|高知|福岡|佐賀|長崎|熊本|大分|宮崎|鹿児島|沖縄)県"
CHAINS = [
    ("cando", "https://www.cando-web.co.jp/news/", r'<li data-year="\d+" data-date="(\d{8})"[^>]*data-category="store_(?:new|renewal)store[^"]*"><a href="([^"]+)">.*?<span class="ttl-inn">(.*?)</span>', "キャンドゥ ", "100円ショップ", "dut"),
    ("tsuruha", "https://www.tsuruha.co.jp/news/open/", r'href="(https://shop\.tsuruha-g\.com/[^"]+)"><div[^>]*><span[^>]*>新店</span><time[^>]*>(\d{4}\.\d\d\.\d\d)</time></div><p[^>]*>(.*?)</p>', "", "ドラッグ・薬", "udt"),
    ("sundrug", "https://www.sundrug.co.jp/news/category/estate", r'<li><a href="([^"]+)"[^>]*>\s*<div class="entry_wrap">\s*<time class="date"[^>]*>(\d{4}\.\d\d\.\d\d)</time>.*?<p class="title">([^<]*?オープン[^<]*)</p>', "", "ドラッグ・薬", "udt"),
    ("sushiro", "https://www.akindo-sushiro.co.jp/news/?category=3", r'<a class="commonNews" href="([^"]+)"\s*>\s*<div class="commonNews__head">\s*<span class="commonNewsDate">(\d{4}\.\d\d\.\d\d)</span>.*?<div class="commonNews__text">([^<]*?(?:オープン|閉店)[^<]*)</div>', "スシロー ", "ごはん", "udt"),
    ("mandai", "https://www.mandai-net.co.jp/news/", r'<a href="(/news/[^"]+)">\s*<div class="c-news__list__item__head">\s*<time datetime="(\d{4}-\d\d-\d\d)[^"]*"[^>]*>[^<]*</time>\s*<div[^>]*is-store">[^<]*</div>.*?__title__text">([^<]*?オープン[^<]*)</span>', "万代 ", "スーパー", "udt"),
    ("kurasushi", "https://www.kurasushi.co.jp/news/", r'<span class="topics-list-date">(\d{4}\.\d\d\.\d\d)</span><span class="topics-list-category">店舗情報</span></div>\s*<div class="topics-list-body">\s*<a href="([^"]+)"[^>]*>\s*([^<]*?オープン[^<]*?)\s*</a>', "くら寿司 ", "ごはん", "dut"),
    ("saizeriya", "https://www.saizeriya.co.jp/shop-news/", r'<span class="news-cat">STORE</span><span class="news-date">(\d{4}/\d\d/\d\d)</span></div><div class="titleArea"><h4>([^<]*?OPEN[^<]*)</h4><a href="([^"]+)"', "", "ごはん", "dtu"),
]


def addr_of(h):
    """お店のページの「住所・所在地」の後ろの住所（本社の住所をつかまないよう、言葉のある所だけ）。"""
    t = z2h(re.sub(r"[ \t]+", " ", text(h)))
    for m in re.finditer(r"(?:(?:住所|所在地|アドレス|ADDRESS|Address)[\s|:：]*(?:〒?\s*\d{3}-?\d{4}\s*)?|〒\s*\d{3}-\d{4}\s*)(" + ALLP + r")\s*([^\n|※]{2,50})", t):
        rest = m.group(2).strip()
        if re.search(r"\d|丁目|番地", rest) and not re.search(r"代表|本社|運営|株式会社", rest):
            return m.group(1), re.sub(r"\s*(TEL|電話|ＴＥＬ).*$", "", rest)[:60]
    return "", ""


def open_day(t, pub):
    t = z2h(t)
    m = re.search(r"(\d{1,2})[./](\d{1,2})\s*[(（]?[月火水木金土日]?", t)
    if m and 1 <= int(m.group(1)) <= 12 and 1 <= int(m.group(2)) <= 31:
        d = datetime.date(pub.year, int(m.group(1)), int(m.group(2)))
        if d < pub - datetime.timedelta(days=60):
            d = d.replace(year=pub.year + 1)
        return d
    ds = find_date(t, pub)
    return ds[0] if ds else None


def chains(have):
    adds = []
    for key, lu, rx, head, g, order in CHAINS:
        try:
            h = get(lu)
        except Exception as e:
            print("ERR", key, str(e)[:100]); continue
        n_open = 0
        for m in re.finditer(rx, h, re.S):
            v = dict(zip(order, m.groups()))
            u = urllib.parse.urljoin(lu, html.unescape(v["u"]))
            pub = datetime.date.fromisoformat(re.sub(r"[./]", "-", v["d"]) if "-" in v["d"] or "." in v["d"] or "/" in v["d"] else f'{v["d"][:4]}-{v["d"][4:6]}-{v["d"][6:]}')
            title = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", v["t"]))).strip()
            if (TODAY - pub).days > 45 or NOT.search(title) or re.search(r"営業時間|電話|臨時|休業", title):
                continue
            pt = re.search(r"[（(](" + ALLP + r")", title)
            if pt and pt.group(1) not in PREFS:
                continue
            # 12/16 「鹿児島県霧島市に〜」「岩手県奥州市に〜」の発表が会社の住所（東京・西宮）で入っていた → 題の「〇〇県〇〇市に」が地域の外なら入れない
            pt2 = re.search(r"(" + ALLP + r")[一-龥ぁ-ん]{1,6}?[市町村区](?:に|で|へ)", title)
            if pt2 and pt2.group(1) not in PREFS:
                continue
            if n_open >= 15:
                break
            try:
                dh = get(u); n_open += 1; time.sleep(1.0)
            except Exception as e:
                print("ERR", key, u, str(e)[:80]); continue
            p, ad = addr_of(dh)
            if not p and pt:
                p = pt.group(1)
            if p not in PREFS:
                continue
            d = open_day(title, pub) or (find_date(text(dh)[:3000], pub) or [pub])[0]
            nm = re.sub(r"[（(].*?[)）]|オープン.*$|OPEN.*$|が\d.*$|\d{1,2}[./]\d{1,2}\s*[(（][月火水木金土日][)）]|【.*?】|！|!", "", title).strip(" 　・")
            if head and not nm.startswith(head.strip()):
                nm = head + nm
            if not nm.endswith("店") and "店" in nm:
                nm = nm[:nm.rfind("店") + 1]
            if (u, nm) in have or not nm:
                continue
            k = kind_of(title)
            adds.append({"d": d.isoformat(), "k": k, "p": SHORT[p], "n": nm,
                         "pt": ("リニューアルして新しくなります" if re.search(r"リニューアル|改装", title) else "新しいお店") + f"（{key_name(key)}のお知らせより）。",
                         "pl": ad, "tm": "", "u": u, "added": TODAY.isoformat(), "src": key, "auto": 1, "g": g,
                         **({"sub": "リニューアル"} if re.search(r"リニューアル|改装", title) else {})})
    return adds


# 11/17 夜 商業施設：ららぽーとの「オープン・リニューアル」（三井ショッピングパーク公式。施設ごとに1ページ、住所もそのページの〒の後ろ）
LALA = ["tokyo-bay", "kashiwa", "toyosu", "tachikawa", "yokohama", "ebina", "hiratsuka", "shinmisato", "fujimi",
        "koshien", "izumi", "expocity", "sakai", "kadoma",
        "/lazona-kawasaki", "/divercity-tokyo"]  # 12/30 頭が / の物は、ららぽーと以外の三井の館（同じ作りのお知らせ。ラゾーナのどんぐり共和国・中川政七商店などの閉店が0件だった）
LALA_RE = re.compile(r'<a href="(/[^"]+/openrenewal/\d+\.html)">.*?md-col4_04__box__text--small">[^|<]*\|\s*<span class="label">\s*(.*?)\s*</span>'
                     r'.*?md-col4_04__box__title">([^<]*)</p>.*?<span class="label ?">([^<]*)</span>', re.S)


def md_date(t):
    m = re.search(r"(\d{1,2})\s*[/月]\s*(\d{1,2})", z2h(t))  # 12/30 「1月11日(月・祝)」の形を読めず、豊洲・新三郷の閉店が全部落ちていた
    if not m:
        return None
    try:
        d = datetime.date(TODAY.year, int(m.group(1)), int(m.group(2)))
    except ValueError:
        return None
    if d > TODAY + datetime.timedelta(days=240): return d.replace(year=d.year - 1)  # 1/1 年明けに「12/28閉店」を 2027/12/28 と読まない
    return d.replace(year=d.year + 1) if d < TODAY - datetime.timedelta(days=120) else d


def yakata(t):
    """館の名前の芯。同じ日に閉まる同じ名前の店が別の館にもある（1/11 の OUTSIDE THE BOX は平塚と豊洲）ので、二重かどうかは館も見る（12/30）"""
    m = re.search(r"(ららぽーと|ラゾーナ|ダイバーシティ)\s*([^\s（）()0-9]*)", unicodedata.normalize("NFKC", t))
    return (m.group(1) + (re.sub(r"店$", "", m.group(2)) if m.group(1) == "ららぽーと" else "")).lower() if m else ""


def lalaport(have):
    out = []
    for slug in LALA:
        try:
            h = get("https://mitsui-shopping-park.com/" + (slug.strip("/") if slug[0] == "/" else "lalaport/" + slug) + "/openrenewal/")
        except Exception as e:
            print("ERR lalaport", slug, str(e)[:80]); continue
        time.sleep(1)
        fac = html.unescape((re.search(r"<title>[^|<]*\|\s*([^<]+)</title>", h) or [None, ""])[1]).strip()
        ad = re.search(r"〒\s*\d{3}-\d{4}\s*(?:<[^>]+>\s*)*(" + ALLP + r")\s*([^<\n]{2,40})", h)
        if not fac or not ad or ad.group(1) not in PREFS:
            continue
        p, street = ad.group(1), ad.group(2).strip()
        for path, shop, ttl, lab in LALA_RE.findall(h):
            # 12/30 「【2027/1/11(月)営業終了】」の「27/1」を日付と読んで落としていた（ららぽーと和泉のコロンビア・INGNI など）→ 年を先に外す
            ttl = re.sub(r"20\d\d\s*[/／年]\s*(?=\d)", "", ttl)
            ttl, shop, lab = html.unescape(ttl).strip(), html.unescape(re.sub(r"\s+", " ", shop)).strip(), lab.strip()
            if (re.search(r"休業のお知らせ|一時クローズ|一時休店", ttl) and "オープン" not in ttl) or "ATM" in ttl:  # 12/30 数日だけの休みと、館の中のATMは閉店に入れない
                continue
            d = md_date(ttl)
            if not d and lab == "クローズ" and re.search(r"営業終了", ttl):  # 12/30 題に日付が無い閉店（がってん寿司 富士見）は、お知らせの文の「〇月〇日をもちまして」から取る
                try:
                    mm = re.search(r"((?:20\d\d\s*年\s*)?\d{1,2}\s*[/月]\s*\d{1,2}[^。、]{0,12})を(?:もちまして|もって|最後)", z2h(re.sub(r"<[^>]+>", "", get("https://mitsui-shopping-park.com" + path))))
                    d = md_date(mm.group(1)) if mm else None
                except Exception as e:
                    print("ERR lalaport", path, str(e)[:80])
            if not d:
                continue
            # 1/2「リニューアルに伴う閉店のお知らせ」を開店と読んでいた（ラゾーナ川崎 あそびパークPLUS）
            closing = lab == "クローズ" or (re.search(r"営業終了|閉店", ttl) and not re.search(r"リニューアルオープン|移転", ttl))
            iten = bool(re.search(r"営業(を)?終了", ttl) and "移転" in ttl and not re.search(r"移転.{0,15}\d{1,2}\s*[/月]\s*\d{1,2}", z2h(ttl)))  # 12/15 燈：「1/11で今の区画を終了・春に移転」が開店と出ていた
            closing = closing or iten
            k = "close" if closing else ("pop" if "期間限定" in lab + ttl or re.search(r"POP.?UP", z2h(ttl), re.I) else "open")
            if re.search(r"営業終了.*リニューアルオープン|リニューアルオープン", ttl):
                d2 = [md_date(x) for x in re.findall(r"\d{1,2}\s*[/月]\s*\d{1,2}", z2h(ttl))]
                d = [x for x in d2 if x][-1] if any(d2) else d
            if (k == "close" and d < TODAY) or (k != "close" and (TODAY - d).days > 30) or (d - TODAY).days > 200:
                continue
            # 名前は題の「」の中を先に（11/17 堺：題は「1PIU1UGUALE3 RELAX」なのに、ラベルは別のお店だった）。日付の【】は使わない
            br = [b for b in re.findall(r"[「【]([^」】]{2,30})[」】]", ttl) if not re.match(r"^\s*\d{1,2}\s*[/／月(（]|^\s*\d\s*F|^[東西南北]館", z2h(b)) and "フロア" not in b and not re.fullmatch(r"\s*(期間限定.{0,4}|NEW|新店|予告|お知らせ|POP ?UP.{0,6})\s*", b, re.I)]  # 12/29 「【期間限定】…「Fat Witch New York」」の店名が「期間限定」になっていた
            n = unicodedata.normalize("NFKC", (br[0] if br else shop)).strip()
            if not n:
                continue
            u = "https://mitsui-shopping-park.com" + path
            if (u, n) in have or any(h[0] == u for h in have) or ("D", d.isoformat(), n.split()[0].lower(), yakata(fac)) in have:  # 12/29 お知らせ1ページ＝1店。名前を直した後に、同じページから元の名前でもう1件入っていた（toroa・Fat Witch）
                continue  # 12/15 同じ日・名前の頭が同じ店が既にある（L.L.Bean ↔ L.L.Bean ららぽーと湘南平塚店）＝毎時の2重消しと足し直しの往復を止める
            if k == "close" and not iten:  # 12/30 題は「営業終了」だけで、中身は「区画移転に伴い」の店がある（OLYMPIA ラゾーナ）
                try:
                    bd = re.sub(r"<[^>]+>", "", get(u)); iten = "区画移転" in bd.split("ショップインフォメーション")[0]
                except Exception as e:
                    print("ERR lalaport", path, str(e)[:80])
            fl = (re.search(r"((?:[東西南北]館|フード\S{0,6})?\s*\d\s*F|[0-9０-９]\s*[FＦ]\S{0,10})", z2h(ttl)) or [None, ""])[1].replace(" ", "")
            at = fac + (("の" + fl) if fl else "")
            pt = {"close": (f"{at}の今の区画はこの日で終わり、館内で移転します。" if iten else f"{at}のお店。この日で営業を終えます。"), "pop": f"{at}に、期間限定で出るお店。",
                  "open": f"{at}で、リニューアルオープン。" if "リニューアル" in ttl else f"{at}に、新しく出るお店。"}[k]
            x = {"d": d.isoformat(), "k": k, "p": SHORT[p], "n": n, "pt": pt,
                 "pl": (street + "（" + fac + "）")[:70], "tm": "", "u": u, "added": TODAY.isoformat(), "src": "lalaport", "auto": 1}
            if k == "open" and "リニューアル" in ttl:
                x["sub"] = "リニューアル"
            if not re.search(r"ららぽーと|アウトレットパーク|ラゾーナ|ダイバーシティ", n):  # 12/23 「ゴンチャ」「coen」だけでは、どこの店の話か分からない → 施設の名前まで店名に入れる
                x["n0"] = n; x["n"] = n + " " + fac.replace("アーバンドック ", "").replace("お台場 ", "")
            out.append(x); have.add((u, n))
    return out


def key_name(k):
    return {"cando": "キャンドゥ", "tsuruha": "ツルハ", "sundrug": "サンドラッグ", "sushiro": "スシロー", "mandai": "万代", "kurasushi": "くら寿司", "saizeriya": "サイゼリヤ"}.get(k, k)


def recheck(items, limit=15):
    """12/17 夜の提案（721）：開店日が同じ発表の中で変わっても（みつぼしや 12/23→12/28）、URL が同じだと直らなかった。
    これから3週間に開く PR TIMES の店を1回15件まで開き直し、題の日付が1つだけで違えば日付を直す（アドレスは slug で前のまま）。"""
    import hashlib
    n = 0; moved = []
    for x in items:
        if n >= limit: break
        if x.get("src") != "prtimes" or x.get("k") != "open" or x.get("fix"): continue
        try:
            d0 = datetime.date.fromisoformat(x["d"])
        except Exception:
            continue
        if not (TODAY <= d0 <= TODAY + datetime.timedelta(days=21)): continue
        if x.get("rechk") == TODAY.isoformat(): continue
        n += 1; x["rechk"] = TODAY.isoformat()
        try:
            h = get(x["u"]); time.sleep(1.2)
        except Exception:
            continue
        t = html.unescape((re.search(r"<title>(.*?)</title>", h, re.S) or [None, ""])[1])
        ds = sorted(set(find_date(t, TODAY)))
        if len(ds) != 1 or ds[0] == d0 or ds[0] < TODAY: continue
        if not x.get("slug"):
            x["slug"] = x["d"].replace("-", "") + "-" + hashlib.sha1((x["n"] + "|" + x["u"]).encode()).hexdigest()[:6]
        x["moved"] = x["d"]; x["d"] = ds[0].isoformat(); moved.append(x["n"])
    return moved


def main():
    data = json.load(open(DATA, encoding="utf-8"))
    items = data["items"]
    have = {(x["u"], x.get("n0") or x["n"]) for x in items} | {x["u"] for x in items if x.get("src") == "prtimes"}
    have |= {("D", x["d"], unicodedata.normalize("NFKC", x["n"]).split()[0].lower(), yakata(x["n"] + " " + (x.get("pl") or ""))) for x in items if x.get("n") and x.get("d")}
    seen = {}
    if os.path.exists(SEEN):
        seen = {k: v for k, v in json.load(open(SEEN, encoding="utf-8")).items() if (TODAY - datetime.date.fromisoformat(v)).days <= 14}
    got = {}
    for nm, fn in (("prtimes", lambda: prtimes(seen, have)), ("lawson", lambda: lawson(have)), ("daiso", lambda: daiso(have)), ("chains", lambda: chains(have)), ("lalaport", lambda: lalaport(have))):
        try:
            a = fn()
        except Exception as e:
            print("ERR", nm, str(e)[:120])
            a = []
        # 同じ店（店名と日付）が別の元から2回入らないように
        # 12/10 空白ちがい（「羽釜ご飯穂のか」と「羽釜ご飯 穂のか」）でも同じ店＝毎時の回が消し、ここが足し直すのをくり返していた
        nk = lambda x: (re.sub(r"\s", "", x["n"]), x["d"])
        keys = {nk(x) for x in items}
        a = [x for x in a if nk(x) not in keys]
        items += a
        got[nm] = len(a)
    try:
        got["moved"] = recheck(items)
    except Exception as e:
        print("ERR recheck", str(e)[:120])
    data["items"] = items
    json.dump(data, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(seen, open(SEEN, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(json.dumps({"region": REGION, "added": got, "total": len(items)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
