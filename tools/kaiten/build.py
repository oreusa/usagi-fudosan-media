"""開店・閉店ニュース（/kaiten）を作る。11/17 HP の新しい要素の1つめ（設計図 https://claude.ai/artifact/JmPbw1tcB6f9cDqzZc8uop 、
見本 https://claude.ai/artifact/XJ1fWongLiDBGeJQUq1wvG 。オーナー「月がきめていいよ」）。
元は tools/kaiten/kansai.json（月の毎晩 21:20 の回が「速報の種」から tools/kaiten/add.py で足す）。
形は関西の初詣ページ（links/hatsumode.html）の頭と下のバー・MENU・night.js を借りる。夜の色は night.js が作るので、ここでは書かない。
中身は全部 HTML に書く（Google が読めるように）。「これから／開いた／閉まる」と府県の切り替えは、見る日の日付で JS が分ける。
使い方: python3 tools/kaiten/build.py 2026-11-17"""
import math
import unicodedata
import datetime, html, json, os, re, sys, urllib.parse
TODAY = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.date.today()
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
__import__("sys").path.insert(0, HERE)  # 12/23 ほかの機械（tools/shin/build.py の runpy）から呼ばれても kan.py を読めるように
BASE = "https://kansai.townnote.app/"
E = html.escape
DONE_DAYS = 30  # 「開いた」に残す日数
PREFS = ["大阪", "京都", "兵庫", "奈良", "滋賀", "和歌山"]
KL = {"open": "開店", "pop": "期間限定", "close": "閉店"}
WD = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
# 12/11 夜（owner「また穴あったのか・全て無くせ」）：夜や集める機械の中のメモ（不明・未確認・要確認…）がお客さんのページに約300か所出ていた → 読み込んだ所で必ず落とす
_MEMO = re.compile(r"未確認|要確認|未照合|不明|確認中|発表なし|ではなく|と区別|同時予定|通常案内")
def _pubd(d):
    """12/16 夜 Google調べ：記事の公開・更新日に先の開店日を入れない（Google は未来の日付を記事の日付に使わない・食い違いの元）。きょう（日本時間）より先ならきょう"""
    import datetime as _dt
    t = (_dt.datetime.utcnow() + _dt.timedelta(hours=9)).date().isoformat()
    return min(d, t)


def mclean(v):
    if isinstance(v, str) and not v.startswith("http"): v = re.sub(r"^[\s］\]）)」』】〕、。，,・:：;；]+", "", v)   # 12/17 夜 C-2：「］11:00〜20:00」「］東京都中央区」＝頭に残った閉じかっこ・句読点を外す
    if isinstance(v, str) and not v.startswith("http"): v = re.sub(r"＜[^＞]{1,20}＞|【アクセス】|〒\d{3}[-－‐]\d{4}\s*|^\d{3}[-－‐]\d{4}\s+", "", re.sub(r"^[\s＞>｜|]+", "", v)).replace("・｜", "・")   # 12/17 owner「絶対記載間違いはだめ」：頭の「＞」「｜」・〒番号・＜兵庫県 神戸市＞の見出し・【アクセス】を出さない
    if isinstance(v, str) and not v.startswith("http"): v = re.sub(r"[\U0001F000-\U0001FAFF\ufe0f\x00-\x08\x0b\x0c\x0e-\x1f]", "", v).replace("\u208b", "-")   # 12/12 絵文字（📢）は落とす・下つきの「₋」は「-」
    if isinstance(v, str) and len(v) < 140 and not v.startswith("http"):   # 12/12 変さがし：絵文字を落とす・閉じるかっこだけ余った物（「…1-7-1、総支配人:○○)のレストラン…」）は その区切りの前まで
        _d = 0
        for _i, _c in enumerate(v):
            if _c in "（(": _d += 1
            elif _c in "）)":
                _d -= 1
                if _d < 0: v = v[:_i]; v = v.rsplit("、", 1)[0] if "、" in v else v; break
    if isinstance(v, str) and len(v) < 90 and "徒歩" in v:   # 12/12 変さがし：場所に「(駅 徒歩3分)・同じ住所の切れはし」が付いた物は かっこの前まで
        v = re.sub(r"\s*[(（][^()（）]*徒歩[^()（）]*[)）]\s*・.*$", "", v)
    if isinstance(v, str) and len(v) < 140 and v.endswith(("、", "・")): v = v.rstrip("、・")   # 12/12 本番読み：文の終わりに「、」だけ残る
    _m = re.match(r"^[^(（]{2,40}[(（]((?:東京都|北海道|(?:京都|大阪)府|[^\s()（）]{2,3}県)[^()（）]{4,})$", v) if isinstance(v, str) else None
    if _m: v = _m.group(1).rsplit(" ", 1)[0] if " " in _m.group(1) else _m.group(1)   # 12/12 本番読み：「店名(神奈川県相模原市… コーナン相模原小山モー」＝場所に店名＋切れた住所 → 住所だけ
    if isinstance(v, str) and not v.startswith("http") and v.count("（") + v.count("(") > v.count("）") + v.count(")"):   # 12/12 変さがし：途中で切れたかっこ（「定休日月曜日(」）は かっこの前で止める
        v = v[:max(v.rfind("（"), v.rfind("("))].rstrip(" ・、/／")
    if not isinstance(v, str) or not (_MEMO.search(v) or "未定" in v or "・・" in v or v.endswith("・")) or re.search(r"所有者不明|行方不明", v): return v
    v = re.sub(r"[、・]?\s*(?:枝番|番地)未定", "", v)
    def _par(m):
        segs = [s for s in re.split(r"[・、]", m.group(2)) if s.strip() and not _MEMO.search(s)]
        return (m.group(1) + "・".join(segs) + m.group(3)) if segs else ""
    v = re.sub(r"([（(])([^（）()]*)([）)])", _par, v)
    out = []
    for sent in re.split(r"(?<=。)", v):
        if not _MEMO.search(sent): out.append(sent); continue
        sep = "、" if "、" in sent else "・"
        _cl = [c for c in re.split(r"、", sent.rstrip("。")) if not re.search(r"[はがも]\s*(?:不明|未確認|要確認|未照合|確認中)\s*$", c)]   # 12/12「混雑の時間帯・駐車場は不明」は 丸ごと落とす（前は「混雑の時間帯」だけ残った）
        keep = [s for c in _cl for s in re.split(r"[・／]", c) if s.strip() and not _MEMO.search(s)]
        if keep: out.append(sep.join(keep) + ("。" if sent.endswith("。") else ""))
    return re.sub(r"・{2,}", "・", "".join(out)).strip(" ・、")
def tmclean(v):
    # 12/23 営業時間の欄に「内は時間を気にせず…」「や費用」「未発表」（文の切れ端・中身なし）が出ていた → 時刻か「〇〇に準ずる」が無ければ欄ごと出さない
    if not isinstance(v, str) or re.search(r"\d|[一二三四五六七八九十]時|終日|^[^にのは].*準(?:ずる|じ)", v): return v
    return ""
def mclean_all(o):
    if isinstance(o, dict): return {k: (tmclean(mclean_all(x)) if k == "tm" else mclean_all(x) if k not in ("u", "n", "id", "img", "src") else x) for k, x in o.items()}
    if isinstance(o, list): return [mclean_all(x) for x in o]
    return mclean(o)
items = mclean_all(json.load(open(os.path.join(HERE, "kansai.json"), encoding="utf-8"))["items"])
# 12/12 夜の HP見回り：同じ公式発表から「ネクステージ 桜井店」と「総合店」の2行ができていた → 同じ日・同じ URL で、
# 自動で集めた行（prtimes）が名前の短い・ふつうの言葉だけの物なら落とす（手で確かめた行を残す）
_du = {}
for _x in items: _du.setdefault((_x.get("d"), _x.get("u")), []).append(_x)
_drop = set()
for _k, _g in _du.items():
    if _k[1] and len(_g) > 1:
        _keep = [x for x in _g if x.get("src") != "prtimes"]
        if _keep:
            for x in _g:
                if x.get("src") == "prtimes" and (re.fullmatch(r"(総合|新|旗艦|本|直営)?店舗?|総合店|ショップ|ストア", x.get("n", "").strip()) or any(x.get("n", "") in k.get("n", "") for k in _keep)): _drop.add(id(x))
_DROPPED = [x for x in items if id(x) in _drop]
items = [x for x in items if id(x) not in _drop]
# 12/12 23時 Gemini の目：URL が違っても、同じ日に手の行の店名（空白を外す）が自動の行の題に入っていれば自動の行を落とす。
# 名前が「総合店」などふつうの言葉だけの自動の行は、題の「」から店らしい名前を拾い直す。開店でない発表（リニューアルだけ）は落とす
_GENN = r"(総合|新|旗艦|本|直営)?店舗?|総合店|ショップ|ストア"
_man = {}
for _x in items:
    if _x.get("src") != "prtimes": _man.setdefault(_x.get("d"), []).append(re.sub(r"\s", "", _x.get("n", "")))
def _autobad(x):
    if x.get("src") != "prtimes": return False
    pt = re.sub(r"\s", "", x.get("pt", ""))
    if any(m and len(m) >= 4 and m in pt for m in _man.get(x.get("d"), [])): return True
    if "リニューアル" in pt and not re.search(r"オープン|開店|出店|開業|OPEN", pt): return True
    return False
_DROPPED += [x for x in items if _autobad(x)]
items = [x for x in items if not _autobad(x)]
# 12/16 関西の外の店（岩手のサロンが西宮に化けた等）を落とす：tools/kaiten/chiiki_out.json（名前と日付）
_cout = {tuple(a) for a in json.load(open(os.path.join(HERE, "chiiki_out.json"), encoding="utf-8")).get("items", [])}
items = [x for x in items if (x.get("n"), x.get("d")) not in _cout]
# 12/23 名前の書き方がちがう同じ店（FENDI とフェンディ・ブランド名とルクアの店名）が2枚出ていた：tools/kaiten/kasanari.json の外す行を落とし、前のアドレスには残した店への案内を置く
_kasa = {(a["n"], a["d"]): a["to"] for a in json.load(open(os.path.join(HERE, "kasanari.json"), encoding="utf-8"))["items"]}
_names = {x.get("n") for x in items}
for _x in items:
    if _kasa.get((_x.get("n"), _x.get("d"))) in _names: _x["_to"] = _kasa[(_x["n"], _x["d"])]
_DROPPED += [x for x in items if x.get("_to")]
items = [x for x in items if not x.get("_to")]
for _x in items:
    if _x.get("src") == "prtimes" and re.fullmatch(_GENN, _x.get("n", "").strip()):
        _c = [c for c in re.findall(r"「([^」]{3,40})」", _x.get("pt", "")) if re.search(r"店|館|ストア|STORE|SHOP", c) and not re.fullmatch(_GENN, c)]
        if _c: _x["n"] = _c[0]


def day(x):
    return datetime.date.fromisoformat(x["d"])


def bucket(x, t=TODAY):
    n = (day(x) - t).days
    if x["k"] == "close":
        return "close" if n >= 0 else None
    if n >= 0:
        return "soon"
    if x["k"] == "pop" and x.get("end"):
        return "done" if datetime.date.fromisoformat(x["end"]) >= t else None
    if x["k"] == "pop" and not x.get("itsu"):  # 12/23 終わりの日が分からない期間限定の店が、終わった後も「開いている店」に残っていた（関西17・関東8）→ 2週間で一覧から外す。長く続くと公式にある店は itsu に書く
        return "done" if n >= -14 else None
    return "done" if n >= -DONE_DAYS else None


live = [x for x in items if bucket(x)]
# 12/13 投稿スレッドの気づき：上海の店（ちいかわベーカリー 上海旗艦店）が大阪の1店ページになっていた → 海外の店は外す
_KAIGAI = re.compile(r"(上海|北京|台北|香港|ソウル|シンガポール|バンコク|ニューヨーク|ロンドン|ロサンゼルス|パリ|クアラルンプール|ホーチミン|ハノイ|ジャカルタ|マニラ|ドバイ|シドニー|ハワイ|ホノルル)[^\\s　]{0,6}(店|旗艦店|号店)|(中国|台湾|韓国|海外|マレーシア|タイ|ベトナム|インドネシア|フィリピン|シンガポール|アメリカ|米国|フランス|イギリス|英国|オーストラリア|カナダ|ドバイ|UAE|香港)・?[^、。\\s]{0,6}(にやってくる|に上陸|にオープン|で開業|に初出店|へ初出店|に出店|へ進出|に進出)|海外(初|[0-9０-９]+号)")
live = [x for x in live if not _KAIGAI.search((x.get('n') or '') + ' ' + (x.get('pt') or ''))]
# 12/19 手本「開店に峰山高原リゾート ホワイトピーク（スキー場の今季の営業開始）・モデルハウス」→ 新しい店ではないので外す
_NOTSHOP = re.compile(r"モデルハウス|モデル店|モデル棟|住宅展示場|展示場|分譲|マンションギャラリー|スキー場|スノーパーク|ゲレンデ|ホワイトピーク|今季の営業|シーズン営業")
live = [x for x in live if not _NOTSHOP.search((x.get('n') or '') + ' ' + (x.get('t') or '') + ' ' + (x.get('k') or ''))]
# 12/13 夜の Google調べ：同じ発表・同じ日・同じ番地の店が2行（「飯汁魚でお腹いっぱいの幸せ」＝ブランドの言葉と、本当の店名「みつぼしや アリオ八尾店」）
# → 1つにまとめる。店名らしい方（「店」を含む・場所が長い）を残す。1つの発表で別の場所の店が同じ日に開く時は番地が違うので残る
def _banchi(x):
    m = re.search(r"([^\s　0-9０-９]{1,8}?)(\d+)[-‐－−](\d+)", x.get("pl") or "")
    return (m.group(1)[-3:] + m.group(2) + "-" + m.group(3)) if m else None
_best = {}
for x in live:
    b = _banchi(x)
    if not b: continue
    k = (x.get("u"), x.get("d"), x.get("k"), b)
    o = _best.get(k)
    sc = lambda y: (("店" in y["n"]) * 2 + ("館" in y["n"] or "モール" in y["n"]), len(y.get("pl") or ""))
    if o is None or sc(x) > sc(o): _best[k] = x
_sent = lambda n: bool(re.search(r"[ぁ-ん]{2,}", n)) and bool(re.search(r"[でのをにがは]", n)) and not re.search(r"店|SHOP|ショップ|ストア|館|[A-Za-z]{3,}", n)  # 店名でなく文（ブランドの言葉）に見える
_drop = {id(x) for x in live if _banchi(x) and _sent(x["n"]) and _best.get((x.get("u"), x.get("d"), x.get("k"), _banchi(x))) is not x}
if _drop: print("kaiten 同じ店の2行をまとめた", len(_drop), [x["n"] for x in live if id(x) in _drop][:5])
live = [x for x in live if id(x) not in _drop]
for x in live:
    assert x["p"] in PREFS, "府県の名前がちがう: " + x["n"]
    assert x["u"].startswith("https://"), "公式の発表が無い: " + x["n"]
cnt = {k: sum(bucket(x) == k for x in live) for k in ("soon", "done", "close")}


# 11/17 夜 v2（オーナー「手抜き」「UI/UXは素晴らしいものに」）：人気の新店まとめ（食べログ新着・ウォーカー・Infatuation など）を調べて作り直し。
# 決まり：1件を「何の店か（ジャンルの目印）・どこか（駅・街）・いつか（あと何日）」で一目に。上に固定の絞り込み（見るもの・府県・ジャンル・探す）。
# 週ごとの見出し。閉店は色を抑える。♡で保存（この端末だけ）。画像は使わない（報道発表の画像は報道の目的だけ）。
GEN = [  # (名前, 目印の絵, 言葉)
    ("カフェ", "cup", r"カフェ|Matcha|抹茶|CAFE|Cafe|珈琲|コーヒー|喫茶|スタバ|スターバックス|(?<!ジモ)ティー(?!スポット)|茶房|Teahouse|茶室|茶寮|ゴンチャ|Gong cha"),
    ("パン・スイーツ", "cake", r"パン|ベーカリー|ベーグル|スイーツ|ケーキ|洋菓子|和菓子|菓子|カステラ|ドーナツ|チョコ|アイス|クレープ|プリン|まんじゅう|焼き芋|パティスリー"),
    ("ごはん", "bowl", r"ラーメン|麻辣湯|マーラータン|SPAGHETTI|スパゲッティ|スパゲティ|TEPPAN|鉄板|らーめん|麺|そば|うどん|寿司|すし|鮨|焼肉|焼鳥|焼き鳥|居酒屋|食堂|レストラン|ダイニング|Dining|DINING|バル|ビストロ|定食|丼|カレー|パスタ|ピザ|餃子|中華|イタリアン|フレンチ|和食|天ぷら|揚げ|鰻|うなぎ|ステーキ|ハンバーグ|バーガー|酒場|ビュッフェ|料理|グルメ|フード|ごはん|割烹|麻婆|天下一品|ブッフェ|サイゼリヤ|スシロー|くら寿司|王将|丸亀|マクドナルド|肉"),
    ("スーパー・コンビニ", "cart", r"ヤマダストアー|スーパー|マーケット|東武ストア|東急ストア|京急ストア|京王ストア|相鉄ローゼン|小田急OX|西友|いなげや|ヤオコー|マルエツ|サミット|ベルク|阪急オアシス|ローソン|セブン|ファミリーマート|万代|ライフ(?!スタイル)|イオン(?!モール)|オーケー|ロピア|業務スーパー|コープ|産直|市場|食品館|成城石井|コストコ"),
    ("ドラッグ・薬", "pill", r"ドラッグ|薬局|薬店|調剤|ツルハ|サンドラッグ|ウエルシア|スギ|コスモス|マツキヨ|ココカラ"),
    ("服・雑貨", "bag", r"ファッション|セカンドストリート|2nd STREET|リユース|ジモティー|古着|ブックオフ|BOOKOFF|オフハウス|ワッツ|Watts|アパレル|服|ドレス|ウェア|バッグ|帽子|時計|ブランド|ジュエリー|アクセサリー|雑貨|インテリア|家具|ニトリ|デコホーム|無印|ユニクロ|GU|しまむら|ワークマン|靴|シューズ|メガネ|眼鏡|DAISO|ダイソー|THREEPPY|Standard Products|キャンドゥ|セリア|3COINS|ショップ|ストア|STORE|SHOP|コムサ|ホームセンター|ホダカ|コーナン|カインズ|ドン・キホーテ|ドンキ|書店|本屋|ロフト|LOFT|グッズ|家具|ヒルフィガー|グラニフ|ムーンスター|MOONSTAR|NARUMIYA|ナルミヤ|ビッグウッド|マホウドコロ|クラークス|Clarks|SHIPS|Gap|GAP|LEPSIM|ル・クルーゼ|madras|PLST|ジーユー|HMV|ゴルフ|マイゴル|B-DESIGN"),
    ("美容・からだ", "spark", r"美容|サロン|THANN|BYREDO|バイレード|香水|フレグランス|ヘア|ネイル|エステ|コスメ|化粧|ジム|フィットネス|整体|マッサージ|クリニック|歯科|医院|サウナ|スパ|温浴|(?<!麻辣)湯(?!島|火功)|銭湯"),
    ("遊び・体験", "star", r"ゲーム|GiGO|ギーゴ|アミューズメント|クレーン|カラオケ|ボウリング|体験|ミュージアム|美術館|水族館|映画|シネマ|テーマパーク|キッズ|遊び|プレイ|NICOPA|ラウンジ|クッキング|教室"),
    ("泊まる", "bed", r"(?<!ペット)(?<!ペット )ホテル|旅館|(?<![新原仲])宿(?![場泊])|(?<!PET )HOTEL|(?<!Pet )Hotel|ゲストハウス|リゾート"),  # 12/14 関東の UIUX：ペットホテル併設・新宿/仲宿の店が「泊まる」
    ("車・家電", "car", r"自動車|中古車|レンタカー|バイク|タイヤ|カー用品|家電|電機|ヤマダデンキ|ビックカメラ|カメラのキタムラ|ヨドバシ|エディオン|ケーズデンキ|ジョーシン|アップガレージ|ナップス|ライダース"),
    ("施設", "bldg", r"モール|ショッピングセンター|SC|駅ビル|百貨店|商業施設|ルミネ|パルコ|PARCO|ららぽーと|アウトレット|ビル"),
]
STRONG = [("くらし", "shop", r"コインランドリー|ランドリー|WASH|介護|デイサービス|老人ホーム|グループホーム|サービス付き高齢者|保育園|こども園|学童"),  # 12/17 夜 C-2：ホテル一体型のコインランドリーが「泊まる」・介護の施設が「スーパー」
          ("美容・からだ", "spark", r"LifeFit|chocoZAP|チョコザップ|エニタイム|ANYTIME|カーブス|RIZAP|ライザップ|ジム|フィットネス"),
          ("遊び・体験", "star", r"タイトー|TAITO|ゲーセン|ラウンドワン|ROUND1|アニタッチ|スキー場|スノーパーク|ふれあい"),
          ("スーパー・コンビニ", "cart", r"リカーマウンテン|リカー|酒販|酒のやまや|カクヤス"),
          ("ドラッグ・薬", "pill", r"^(?:ウエルシア|ツルハ|スギ薬局|スギドラッグ|サンドラッグ|マツモトキヨシ|マツキヨ|ココカラファイン|コスモス薬局|クスリのアオキ|キリン堂|ドラッグ)"),  # 12/22 夜：「ウエルシア イオンタウン富雄南」が建物の名前でスーパーに
          ("服・雑貨", "bag", r"^(?:西松屋|しまむら|アカチャンホンポ|バースデイ|ニトリ|ユニクロ|無印良品)|買取|おたからや|大黒屋|なんぼや|ブランドオフ"),
    # 12/23 本番を目で見て：ケンタッキー・サブウェイ・ジム・保険など約110店が「その他」だった → 名前で決める
    ("ごはん", "bowl", r"ケンタッキー|wanna manna|太陽ノ塔パーラー|秋野テーブル|BAR LIVET|やよい軒|夏火鉢|博多大衆|ウェンディーズ|サブウェイ|^松屋|もんじゃ|しゃぶ葉|おむすび|おにぎり|鶏笑|からあげ|洋食|オムライス|コロッケ|スナック横丁|赤坂うまや|Burger|京鼎樓|サラダワークス|WithGreen|ハマグリ鍋|釜めし|一品香|UOBase|アマガサキダウンタウン|吾座|今未|だし尾粂"),
    ("パン・スイーツ", "cake", r"たい焼き|タルト|Hyde＆Away|OrySNACK|ヒトツブカンロ|堂島ロール|PAPABUBBLE|ほしいも|ノワ・ドゥ・ブール|ビアードパパ|ワッフル|グラニースミス|ヨーグルト|^HATCH$|イヴァン・シュヴァリエ"),
    ("カフェ", "cup", r"COFFEE|煎茶堂|MELON LAB"),
    ("スーパー・コンビニ", "cart", r"^ビッグ・エー|ビオラル|ヴェルジェ|マジヤス|カクヤス|KAKUYASU|まいばすけっと|ローゼン|ロビン・フッド"),
    ("ドラッグ・薬", "pill", r"^ダックス"),
    ("美容・からだ", "spark", r"FiT24|つぼみや|Choki Peta|QB PREMIUM|シミケア|Kick|キックボクシング|BOXING|b-monster|おふろの王様|メイクアップ|Suilive"),
    ("遊び・体験", "star", r"ガシャポン|ケンエレスタンド|カンドゥートンネル|gashacoco|カプセル楽局|HOLD.EM|OSAKA WHEEL|いちご狩り|PHOTO STUDIO|TOKIO KYOTO|TAG GALLERY"),
    ("泊まる", "bed", r"東急ステイ|ファーストキャビン|THE KNOT|東横INN|コートヤード|LISGO TOKYO"),
    ("車・家電", "car", r"KeePer|バイチャリ|BYD|カワサキ|Joshin|洗車|スプラッシュンゴー|Anker"),
    ("服・雑貨", "bag", r"L\.L\.Bean|アモスタイル|きもの|BRAND OFF|WETSUITS|POP MART|手芸|AYANOKOJI|anytee|CRONOS|アニメイト|NUIR VINTAGE|高く売れる|Alpen|^スミス|e\.r\.g|コメリ|TXまるしぇ|dig kamakura"),
    ("くらし", "shop", r"ニッカホーム|AONA|me:rise|BIZcomfort|ENN Space|ワンルーク|セレイエ|ソーシャルインクルー|ルネ鎌倉|SMOKERS|保険見直し|ペットセレモニー|家族葬|ZEH|リバブル|平屋展示場|Flower shop|ベル・フルール|ソプラ|老人ホーム|エクラシア"),
    ("施設", "bldg", r"^HiViE|^アトレ中野$|高島屋S\.C\.")]
ICON = {  # 線の絵（24×24、線1.6）。色は文字の色（夜は night.js が反転）
    "cup": '<path d="M5 9h11v5a5 5 0 0 1-5 5H10a5 5 0 0 1-5-5z"/><path d="M16 10h1.5a2.5 2.5 0 0 1 0 5H16"/><path d="M8 3.5c0 1 1 1.3 1 2.3M11.5 3.5c0 1 1 1.3 1 2.3"/>',
    "cake": '<path d="M4 20h16v-7H4z"/><path d="M4 15c2 1.3 4 1.3 6 0s4-1.3 6 0 3 1.3 4 .5"/><path d="M12 13V9"/><path d="M12 6.5c-.8-.8-.8-2 0-3 .8 1 .8 2.2 0 3z"/>',
    "bowl": '<path d="M3.5 11h17a8.5 8.5 0 0 1-17 0z"/><path d="M9 20h6"/><path d="M14 4l5 5M17 3l3 3"/>',
    "cart": '<path d="M3 4h2.5l2.2 10.5h10.6L20.5 7H7"/><circle cx="9.5" cy="19" r="1.4"/><circle cx="17" cy="19" r="1.4"/>',
    "pill": '<rect x="3.5" y="8.5" width="17" height="7" rx="3.5" transform="rotate(-35 12 12)"/><path d="M9.4 8.3l4.3 6.1"/>',
    "bag": '<path d="M5 8h14l-1 12H6z"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8"/>',
    "spark": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M18.5 16.5l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z"/>',
    "star": '<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8-4.3-4.1 5.9-.9z"/>',
    "bed": '<path d="M3 18V7M3 14h18v4M21 14v-2.5a3 3 0 0 0-3-3h-7v5.5"/><circle cx="7" cy="11" r="1.8"/>',
    "bldg": '<path d="M4 20V8l8-4 8 4v12z"/><path d="M9 20v-5h6v5M8 10h2M14 10h2"/>',
    "car": '<path d="M4 16.5V12l2-5h12l2 5v4.5z"/><path d="M4 12h16"/><circle cx="7.5" cy="16.5" r="1.8"/><circle cx="16.5" cy="16.5" r="1.8"/>',
    "pin": '<path d="M12 21s-6.5-6-6.5-11a6.5 6.5 0 0 1 13 0c0 5-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/>',
    "shop": '<path d="M4 9.5L5.5 4h13L20 9.5"/><path d="M4 9.5a2.7 2.7 0 0 0 5.3 0 2.7 2.7 0 0 0 5.4 0 2.7 2.7 0 0 0 5.3 0"/><path d="M5.5 12v8h13v-8M10 20v-4h4v4"/>',
}


def hi_kawari(x, s):
    """12/22 夜：開店日が変わった店（アドレスの日付と開店日が違う）で、発表文に前の日付（みつぼしや「12月23日(水)オープン」）が残っていた → その文は引かない"""
    if not x.get("slug") or x["slug"][:8] == x["d"].replace("-", ""): return False
    m = re.findall(r"(\d{1,2})[月/](\d{1,2})日?", s or "")
    return bool(m) and (str(int(x["d"][5:7])), str(int(x["d"][8:]))) not in m


def genre(x):
    if x.get("g"):
        for nm, ic, _ in GEN:
            if nm.startswith(x["g"][:2]) or x["g"] in nm:
                return nm, ic
        if x["g"] == "くらし": return "くらし", "shop"  # くらしは GEN に無いので、手で決めても「その他」に戻っていた
        if x["g"] in ("コンビニ",):
            return "スーパー・コンビニ", "cart"
        if x["g"] in ("100円ショップ",):
            return "服・雑貨", "bag"
    # 12/17 PC の目視：ジム・ゲーセン・買取・酒の店が「その他」、スキー場が「泊まる」→ 名前で強く決まる物を先に
    for nm, ic, w in STRONG:
        if re.search(w, x["n"]): return nm, ic
    # 12/17 v2 の一覧づくりで：介護付き老人ホーム「ベストライフ大阪平野」が名前の「ライフ」でスーパーになっていた → 紹介文の介護・保育を先に
    if re.search(STRONG[0][2], x.get("pt", "")): return STRONG[0][0], STRONG[0][1]
    t = x["n"] + " " + x.get("pt", "")
    # 12/22 夜：ピラティス（ウェア無料の字）・個室ゴルフ（「ブランド」の字）が「服・雑貨」に入っていた
    if re.search(r"ピラティス|Pilates|ヨガ|ボディメイク", t): return "美容・からだ", "spark"
    if re.search(r"ゴルフ|(?<![A-Za-z])GOLF", t) and not re.search(r"ゴルフ(?:ウェア|用品|ショップ|パートナー|５|5)", t): return "遊び・体験", "star"
    # 12/13 夜の Google調べ：「フレンチ系メンズ」の服の店が「ごはん」（フレンチ）になっていた → 服の言葉が先
    if re.search(r"メンズ|レディース|アパレル|セレクトショップ|ファッション|セットアップ|ウェア|シューズ|ジュエリー", t) and not re.search(r"レストラン|料理|カフェ|ベーカリー", t):
        return "服・雑貨", "bag"
    for nm, ic, w in GEN:
        if re.search(w, x["n"]):
            return nm, ic
    for nm, ic, w in GEN:
        if re.search(w, t):
            return nm, ic
    return "その他", "shop"


LBL = {"カフェ": "CAFE", "パン・スイーツ": "SWEETS", "ごはん": "FOOD", "スーパー・コンビニ": "MARKET", "ドラッグ・薬": "DRUG",
       "服・雑貨": "SHOP", "美容・からだ": "BEAUTY", "遊び・体験": "PLAY", "泊まる": "HOTEL", "車・家電": "CAR", "施設": "MALL", "くらし": "LIFE", "その他": "SHOP"}
# おでかけのカード（assets/cardmark.js）と同じ府県の色
PCM = {"大阪": "#B97A62", "京都": "#8A7495", "兵庫": "#4F6681", "奈良": "#6F8C68", "滋賀": "#5F8F98", "和歌山": "#C4925A",
       "東京": "#4F86C6", "群馬": "#9C7BB8", "栃木": "#D2697E", "千葉": "#D9775A", "埼玉": "#E09A3E", "神奈川": "#3FA3B5", "茨城": "#5FA06A"}


def svg(ic, c="gi"):
    return f'<svg class="{c}" viewBox="0 0 24 24" aria-hidden="true">{ICON[ic]}</svg>'


HATSU = re.compile(r"(関西|近畿|西日本|東日本|日本|国内|大阪|京都|兵庫|神戸|奈良|滋賀|和歌山|梅田|難波|なんば|心斎橋|[^\s「」、。・≪≫《》【】（）()！!？?｜|＜＞<>]{1,4}[府県市])初(?:出店|上陸|進出)?|初出店|初上陸|1号店|一号店")


def hatsu(x):
    m = HATSU.search(x.get("pt", "") + " " + x["n"])
    if not m:
        return ""
    t = m.group(0)
    # 12/17 PC の目視：札「して千葉県初」＝前のひらがなまで拾っていた → 地名の前のひらがなを外す
    if m.group(1):
        g = re.sub(r"^[ぁ-んァ-ンー]{1,2}(?=(関西|近畿|日本|国内|大阪|京都|兵庫|神戸|奈良|滋賀|和歌山|.{1,3}[府県市]$))|^[ぁ-んー]+", "", m.group(1))
        if not g: return "初出店"
        t = t.replace(m.group(1), g, 1)
    return t if len(t) <= 6 else (g + "初" if m.group(1) else "初出店")


import hashlib


# 11/18 オーナー「写真5件に1枚」「中途半端やめろ」→ お店の入る建物・場所の写真（コモンズから目で選んだ物・tools/new/venue_photos.json）。
# 合う物だけ付ける（チェーンのコンビニ・100円ショップ・場所の分からない店は付けない＝違う写真を出さない）。足す時は venue_match.json に1行。
VPH = json.load(open(os.path.join(ROOT, "tools/new/venue_photos.json"), encoding="utf-8"))
VMATCH = [(re.compile(a), b, c) for a, b, c in json.load(open(os.path.join(ROOT, "tools/kaiten/venue_match.json"), encoding="utf-8"))]


def vphoto(x):
    if is_chain(x):
        return None
    t = (x.get("pl") or "") + " " + x["n"]
    for rx, k, lab in VMATCH:
        if rx.search(t) and k in VPH:
            v = VPH[k]
            return {"img": v["img"], "cr": v["cr"], "page": v.get("page", ""), "lab": lab}
    return None


def is_chain(x):
    return x.get("src") in ("lawson", "daiso", "cando") or x.get("g") in ("コンビニ", "100円ショップ")


def slug(x):
    """1店ずつのページの名前（日付＋店名と元の印）。変えると検索のアドレスが変わるので変えない。"""
    # 11/27 日付が後で決まった店（万代 堅田）は、検索で育ったアドレスを残すため slug を固定して持つ
    if x.get("slug"):
        return x["slug"]
    return x["d"].replace("-", "") + "-" + hashlib.sha1((x["n"] + "|" + x["u"]).encode()).hexdigest()[:6]



# 11/27 owner「HP読みにくい・分かりにくい所ない？」：発表の文をそのまま写した「に新規出店！」「「店名」が○月○日にグランドオープン！」
# （店名と日付のくり返し）・全角の英数字を、カードと1店のページで読みやすく直す。データ（夜・発表の写し）はそのまま。
import unicodedata as _ud

def hyouji(g, n):
    """1店のページに出す種類の名前。買取の店やワッツが「服・雑貨」と出ていた（1/2）"""
    if re.search(r"買取|おたからや|大黒屋|なんぼや|バイセル|大吉", n): return "買取"
    if g == "服・雑貨" and re.search(r"ダイソー|DAISO|セリア|Seria|キャンドゥ|Can★Do|ワッツ|Watts|THREEPPY", n): return "100円ショップ"
    if g == "服・雑貨" and re.search(r"書店|ブックオフ|BOOKOFF|ブックス", n): return "本"
    return g


def sumi_bun(t, x):
    """もう開いた店の説明の文を、開いた後の言い方に（12/4 に開いた店が「できる。」のままだった・1/2）"""
    if x.get("k") == "close" or not x.get("d") or x["d"] >= TODAY.isoformat(): return t
    out = []
    for z in re.split(r"(?<=。)", t):
        if re.search(r"旬|これから|時期|プレオープン|初めて", z) and "予定" in z: out.append(z); continue
        z = re.sub(r"((?:\d{4}年)?\d{1,2}月\d{1,2}日(?:（[^）]{1,3}）)?)に(?:開く|オープンする)予定です。$", r"\1に開きました。", z)
        z = re.sub(r"(\d日(?:（[^）]{1,3}）)?(?:の[朝昼夜]\d{1,2}時)?)に(?:開く|できる)(?=[^、。]{2,24}。$)", r"\1に開いた", z)
        z = re.sub(r"(\d日(?:（[^）]{1,3}）)?)に開きます。$", r"\1に開きました。", z)
        z = re.sub(r"(に新しく|の中に|近くに|階に|[町市区]に|へ移って)できる(?=、|[^、。は]{2,24}。$)", r"\1できた", z)
        z = re.sub(r"(の中に|近くに|階に|[町市区駅]に)できる。$", r"\1できました。", z)
        z = re.sub(r"(移って)開く(?=、|[^、。は]{2,24}。$)", r"\1開いた", z)
        z = re.sub(r"(\d日(?:\d{1,2}時)?)オープン予定。$", r"\1に開きました。", z)
        out.append(z)
    return "".join(out)

def _ptc(x):
    # 1/2 一覧の札も1店のページも、自分たちの言葉の説明（shosai の what）がある店はそれを使う。会社の発表の見出し（「試食会が大盛況で閉幕！」）は無い時だけ
    hiku = globals().get("shosai")  # 前の一覧（このファイルの途中で組む分）ではまだ無い
    own = ((hiku(x["n"], x.get("d", ""), x) if hiku else None) or {}).get("what")
    if own: return own
    s = re.sub(r"[Ａ-Ｚａ-ｚ０-９＠]", lambda m: _ud.normalize("NFKC", m.group(0)), x.get("pt") or "").replace("\u3000", " ").strip()
    s = re.sub(r"^[にがをへでの][^。！!]{0,12}[！!。]\s*", "", s)
    s = re.sub(r"^に(?=[一-龥])", "", s)  # 12/28 「に大型複合店「…」が」＝前の【群馬県前橋市初】が消えて助詞から始まっていた
    out = []
    for z in re.split(r"(?<=[。！!])(?![！!]|[^「『]*[」』])\s*", s):
        if not z: continue
        if re.search(r"大盛況|閉幕|ネットワークをさらに拡大|開催決定[！!]*$", z): continue  # 1/2 お店の説明ではない宣伝の文
        if re.search(r"求人|スタッフ(大)?募集|アルバイト|採用情報|一緒に働", z): continue  # 12/13 夜の Google調べ：店紹介に求人の定型文が入っていた
        r = re.sub(r"[「『][^」』]{1,60}[」』]|\d{4}年|\d{1,2}月\d{1,2}日|\d{1,2}/\d{1,2}|[（(][月火水木金土日祝][)）]|グランド|リニューアル|オープン|開店|開業|出店|新規|いたしました|しました|します|決定|予定|[にがをはでへ・、。！!\s]", "", z)
        if len(r) <= 2 and re.search(r"オープン|開店|開業|出店", z) and not re.search(r"プレ|先行|限定|記念|初", z):  # 店名と日付と「オープン」だけの文（名前・日付はカードの上に出ている）
            continue
        out.append(z)
    s = "".join(out).strip()
    if s.endswith("…"):  # 12/11 集めた時に80字で切れた文（「…は目…」）を出さない：切れた最後の文を落とす。1文も残らなければ公式の題（ogp の desc）の全文、無ければ「、」の所まで
        full = "".join(re.findall(r"[^。！!]*[。！!]", s))
        if full.strip():
            s = full.strip()
        else:
            d = re.sub(r'^.{0,80}?のプレスリリース[（(][^）)]{0,40}[）)]\s*', '', _ud.normalize('NFKC', ((globals().get("OGP") or {}).get(x.get("u")) or {}).get("desc", "") or "")).strip()
            s = d if (d and len(d) <= 140 and s[:12] in d) else re.sub(r"[、 ][^、 ]*…$", "", s)
    # 1/2 宣伝の口ぶりを普通の文に
    s = re.sub(r"待望の|ついに|いよいよ", "", re.sub(r"グランド(?=オープン|OPEN)", "", s))
    s = re.sub(r"(?<=オープン|ＯＰＥＮ|OPEN)[！!]+|(?<=登場|誕生|上陸|復活|出店|開始|開業|再生|分[）)])[！!]+|(?<=へ|に|で|る|た|す)[！!]+(?![^「『]*[」』])", "。", s).replace("。。", "。")
    s = re.sub(r"^[～〜\s]+|[～〜\s]+$", "", s)
    return s


def ptc(x):
    return sumi_bun(_ptc(x) or "", x)


def card(x):
    q = urllib.parse.quote(re.sub(r"（.*?）", "", x["n"]) + " " + (x["pl"].split("・")[0] or x["p"]))
    end = f' data-end="{x["end"]}"' if x.get("end") else ""
    g, ic = genre(x)
    d = day(x)
    lab = KL[x["k"]] if not x.get("sub") else x["sub"]
    pl = x.get("pl") or ""
    stn = ""
    m = re.search(r"・?([^・]{1,14}駅から徒歩\d+分)", pl)
    if m:
        stn, pl = m.group(1), pl.replace(m.group(0), "")
    key = re.sub(r"\W", "", x["n"])[:24] + x["d"]
    fz = x.get("fuzzy")
    md = (re.sub(r"^\d{4}年", "", fz) if fz else f"{d.month}/{d.day}")
    wd = "" if fz else "月火水木金土日"[d.weekday()]
    ch = "1" if x.get("src") in ("lawson", "daiso") or x.get("g") in ("コンビニ", "100円ショップ") else ""
    h1 = hatsu(x)
    aid = "k" + str(abs(hash(key)) % 10**8) if False else "k-" + re.sub(r"[^0-9A-Za-z]", "", urllib.parse.quote(key))[-16:]
    place = E(x["p"]) + (("・" + E(pl.strip("・ "))) if pl.strip("・ ") else "")
    ph = vphoto(x)
    fig = (f'<figure class="kph"><img src="/assets/ph/s/{ph["img"]}" alt="" loading="lazy" decoding="async" width="480" height="270">'
           f'<i>場所：{E(ph["lab"])}</i><small>{E(re.sub(r"（.*$", "", ph["cr"]))}</small></figure>') if ph else ""
    return (f'<article class="it k-{x["k"]}{" hp" if ph else ""}" id="{aid}" data-d="{x["d"]}" data-k="{x["k"]}" data-p="{x["p"]}" data-g="{g}" data-id="{E(key)}"{end}'
            + (' data-ch="1"' if ch else "") + (' data-h="1"' if h1 else "") +
            f' data-s="{E((x["n"] + " " + x["pl"] + " " + x["p"] + " " + g).lower())}">' + fig +
            # 11/17 オーナー「おでかけ先の横にロゴつけてたけど開店閉店はなし？」→ おでかけと同じ絵のタイル（下に FOOD などの英字）＋日付の札＋あと何日
            f'<div class="dc cmb" style="--pc:{PCM.get(x["p"], "#8a8f98")}"><div class="ib"><svg viewBox="0 0 24 24">{ICON[ic]}</svg><span class="lb">{LBL.get(g, "SHOP")}</span></div>'
            f'<div class="dd{" tx" if fz else ""}"><b>{E(md)}</b>' + (f'<small class="ddw">{wd}</small>' if wd else "") + '</div><span class="cdn left"></span></div>'
            f'<div class="bd"><div class="tp"><span class="gn">{svg(ic)}{"" if g == "その他" else E(g)}</span><span class="tag {x["k"]}">{E(lab)}</span>'
            + (f'<span class="hs">{E(h1)}</span>' if h1 else "") + '</div>'
            + (f'<h3 class="nm"><a href="/kaiten/{slug(x)}" data-k="1店のページ｜{E(x["n"])}">{E(x["n"])}</a></h3>' if not is_chain(x) else
               f'<h3 class="nm"><a href="{E(x["u"])}" target="_blank" rel="noopener" data-k="公式の発表｜{E(x["n"])}">{E(x["n"])}</a></h3>') +
            (f'<p class="pt">{E(ptc(x))}</p>' if ptc(x) else "") +
            f'<p class="mt">{svg("pin", "mi")}<span>{place}{(" ・ " + E(stn)) if stn else ""}{("<i>" + E(x["tm"]) + "</i>") if x.get("tm") else ""}</span></p>'
            '<div class="ln">'
            f'<a class="src" href="{E(x["u"])}" target="_blank" rel="noopener" data-k="公式の発表｜{E(x["n"])}">公式の発表 ↗</a>'
            f'<a class="mpl" href="https://www.google.com/maps/search/?api=1&amp;query={q}" target="_blank" rel="noopener" data-k="地図｜{E(x["n"])}">地図</a>'
            f'<button type="button" class="sh" data-k="送る｜{E(x["n"])}">送る</button>'
            f'<button type="button" class="fv" aria-pressed="false" aria-label="保存" data-k="保存｜{E(x["n"])}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg></button>'
            '</div></div></article>')


GENS = [g for g, _, _ in GEN] + ["くらし", "その他"]
gcount = {}
for x in live:
    gcount[genre(x)[0]] = gcount.get(genre(x)[0], 0) + 1
# 12/12 夜（Astra）の提案：JS の前の本文でも きょう→これから→閉店→開いた店（新しい順）の順に（前は過去30日が先で、きょうの店が90行目だった）
def _ord(x):
    b = bucket(x); o = (day(x) - TODAY).days
    return ({"soon": 0, "close": 1, "done": 2}[b], -o if b == "done" else o, x["k"] != "close", x["n"])
cards_html = "".join(card(x) for x in sorted(live, key=_ord))
days_html = cards_html  # 見出し（きょう・今週…）は、見る日の日付で JS が入れる
N = len(live)
s = open(os.path.join(ROOT, "links", "hatsumode.html"), encoding="utf-8").read()
title = f"関西の開店・閉店ニュース｜新しいお店・閉まるお店を公式の発表で（{TODAY.month}月{TODAY.day}日）"
desc = (f"関西6府県で、これから開くお店{cnt['soon']}件・この{DONE_DAYS}日に開いたお店{cnt['done']}件・閉まるお店{cnt['close']}件。"
        f"各社の公式の発表だけを毎日たしかめて足しています。日付・場所・時間と、公式の発表と地図へすぐ行けます。")
ld = [{"@context": "https://schema.org", "@type": "ItemList", "name": "関西の開店・閉店ニュース",
       "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": x["n"], "url": x["u"]} for i, x in enumerate(sorted(live, key=_ord))]},
      {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
          {"@type": "ListItem", "position": 1, "name": "関西おでかけリスト", "item": BASE + "odekake"},
          {"@type": "ListItem", "position": 2, "name": "関西の開店・閉店ニュース", "item": BASE + "kaiten"}]}]
s = re.sub(r'<script type="application/ld\+json">.*?</script>', "", s, flags=re.S)
CSS = ("<style>"
       # 上に固定の絞り込み（見るもの・府県・ジャンル・探す）。高さは合わせて約150px
       ".kbar{position:sticky;top:0;z-index:20;background:#fff;margin:14px -16px 0;padding:10px 16px 8px;border-bottom:1px solid #E6E0D9}"
       ".kbar2{margin:0 -16px;padding:2px 16px 4px}"
       ".seg{display:grid;grid-template-columns:repeat(3,1fr);background:#F1EEEA;border-radius:10px;padding:3px}"
       ".seg button{font:700 13px 'Zen Kaku Gothic New',sans-serif;letter-spacing:.04em;border:0;background:transparent;color:#8C7B6E;padding:8px 0;border-radius:8px;cursor:pointer}"
       ".seg button b{font:500 12px Jost,sans-serif;margin-left:5px;font-variant-numeric:tabular-nums}"
       ".seg button[aria-pressed=true]{background:#fff;color:#2B2622;box-shadow:0 1px 2px rgba(0,0,0,.08)}"
       ".row{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;margin:8px -16px 0;padding:0 16px}.row::-webkit-scrollbar{display:none}"
       ".row button{flex:none;display:inline-flex;align-items:center;gap:4px;font:700 12.5px 'Zen Kaku Gothic New',sans-serif;letter-spacing:.04em;color:#6B6058;background:#fff;border:1px solid #E1D9CF;border-radius:99px;padding:6px 12px;cursor:pointer}"
       ".row button small{font:500 11px Jost,sans-serif;color:#A2958A}"
       ".row button[aria-pressed=true]{background:#2B2622;border-color:#2B2622;color:#fff}.row button[aria-pressed=true] small{color:#D9D2CA}"
       ".row button .gi{width:15px;height:15px}"
       ".sch{display:flex;align-items:center;gap:8px;margin-top:8px;background:#F7F5F2;border-radius:10px;padding:0 12px}"
       ".sch svg{width:16px;height:16px;flex:none;fill:none;stroke:#8C7B6E;stroke-width:1.8}"
       ".sch input{flex:1;min-width:0;border:0;background:transparent;font:500 16px 'Zen Kaku Gothic New',sans-serif;color:#2B2622;padding:9px 0;outline:none}"
       ".sch input::placeholder{color:#A2958A;font-size:14px}"
       # 見出し（きょう・あした・今週・来週・月）
       ".wk{display:flex;align-items:baseline;gap:8px;font:600 15px/1.4 'Shippori Mincho',serif;letter-spacing:.1em;color:#231E1B;margin:22px 0 2px;padding-bottom:6px;border-bottom:1px solid #2B2622}"
       ".wk small{font:400 11.5px 'Zen Kaku Gothic New',sans-serif;letter-spacing:.04em;color:#8C7B6E}"
       # 1件
       ".it{display:grid;grid-template-columns:72px 1fr;gap:0 10px;padding:12px 0 8px;border-top:1px solid #EFEAE4}.wk+.it{border-top:0}"
       # 絵のタイルと札の形は assets/cardmark.js の .cmb をそのまま使う（昼・夜とも）。ここでは置き場所だけ
       "html body .it .dc.cmb{position:static;width:72px;text-align:center;padding-top:2px}"
       "html body .it .dc .ib{width:60px;height:60px;border-radius:20px}html body .it .dc .ib svg{width:30px;height:30px}"
       "html body .it .dc .dd{margin-top:-10px}"
       "html body .it .dc .cdn:empty{display:none}"
       ".bd{min-width:0}.tp{display:flex;align-items:center;gap:6px;flex-wrap:wrap}"
       ".gn{display:inline-flex;align-items:center;gap:4px;font-size:11px;font-weight:700;color:#6B6058;letter-spacing:.04em}"
       ".gi,.mi{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;flex:none}"
       ".tag{font-size:10.5px;font-weight:700;letter-spacing:.06em;border-radius:4px;padding:1px 6px}"
       ".tag.open{color:#3E6B57;background:#E8F0EB}.tag.pop{color:#7A5A2E;background:#F3ECE0}.tag.close{color:#77706A;background:#EEEBE8}"
       ".nm{font-family:'Shippori Mincho',serif;font-weight:600;font-size:16px;line-height:1.55;letter-spacing:.03em;color:#231E1B;margin:4px 0 0;word-break:auto-phrase}"
       ".nm a{color:inherit;text-decoration:none}"
       ".pt{font-size:12.5px;line-height:1.7;color:#4A423C;margin:2px 0 0;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}"
       ".mt{display:flex;gap:4px;align-items:flex-start;margin:4px 0 0;font-size:11.5px;line-height:1.6;color:#6B6058}.mt span{min-width:0;overflow-wrap:anywhere}"
       ".mt i{display:block;font-style:normal}.mt i::before{content:'営業';font-size:10px;color:#A2958A;letter-spacing:.06em;margin-right:6px}"
       ".mt .mi{width:13px;height:13px;margin-top:3px;color:#A2958A}"
       ".ln{display:flex;align-items:center;gap:2px;margin:4px 0 -6px -8px}"
       ".ln a,.ln .sh{font:700 12px 'Zen Kaku Gothic New',sans-serif;color:#7A5230;text-decoration:none;background:none;border:0;padding:8px;line-height:1;cursor:pointer}"
       ".hs{font-size:10.5px;font-weight:700;color:#7A5230;border:1px solid #CDB59E;border-radius:4px;padding:0 5px;letter-spacing:.04em}"
       ".it.same .dc .dd,.it.same .dc .cdn{visibility:hidden}.it.same{border-top:0}"
       ".chn{display:block;width:100%;text-align:left;font:700 12.5px 'Zen Kaku Gothic New',sans-serif;color:#6B6058;background:#F7F5F2;border:0;border-radius:8px;padding:11px 14px;margin:10px 0 2px;cursor:pointer}"
       ".chn b{color:#2B2622}.chn::after{content:'＋';float:right;color:#A2958A}.chn.on::after{content:'－'}"
       ".sum{font-size:12px;color:#6B6058;margin:12px 0 0;letter-spacing:.02em}.sum b{font:500 15px Jost,sans-serif;color:#231E1B;margin:0 2px}"
       # このページだけ頭を小さく（飾りの丸と色はそのまま）
       ".head{padding:16px 16px 6px!important}.head img{width:40px!important;height:40px!important}.head .sub,.head .en{display:none}.head h1{font-size:22px}.head h1 span{font-size:12px}"
       ".fv{margin-left:auto;width:36px;height:36px;border:0;background:none;padding:6px;cursor:pointer;color:#A2958A}"
       ".fv svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.6}.fv[aria-pressed=true]{color:#B5643F}.fv[aria-pressed=true] svg{fill:currentColor}"
       # 閉まるお店は静かに（赤は使わない）
       ".k-close .nm,.k-close .pt{color:#6B6058}.k-close .dc .ib{filter:grayscale(.7);opacity:.75}"
       ".it[hidden],.wk[hidden]{display:none}"
       # 11/18 お店の入る建物・場所の写真（カードの上に横いっぱい・16:9）。夜は写真の枠ごと反転を戻す
       ".it.hp .kph{grid-column:1/-1;position:relative;margin:0 0 10px;aspect-ratio:16/9;border-radius:12px;overflow:hidden;background:#EFEAE4}"
       ".kph img{width:100%;height:100%;object-fit:cover;display:block}"
       ".kph i{position:absolute;left:8px;top:8px;font:700 10.5px 'Zen Kaku Gothic New',sans-serif;font-style:normal;color:#fff;background:rgba(30,24,20,.62);-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px);border-radius:99px;padding:4px 9px;max-width:75%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}"
       ".kph small{position:absolute;right:8px;bottom:6px;font-size:9px;color:#fff;opacity:.85;text-shadow:0 1px 2px rgba(0,0,0,.6);max-width:60%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}"
       "html.night .kph{filter:invert(1) hue-rotate(180deg)}html.night .kph img{filter:none!important}"
       ".more{display:block;width:100%;margin:14px 0 0;font:700 13px 'Zen Kaku Gothic New',sans-serif;color:#2B2622;background:#fff;border:1px solid #2B2622;border-radius:2px;padding:13px;cursor:pointer}"
       ".kempty{font-size:13px;line-height:1.9;color:#6B6058;text-align:center;padding:36px 0;display:none}.kempty button{margin-top:10px;font:700 12.5px 'Zen Kaku Gothic New',sans-serif;border:1px solid #2B2622;background:#fff;border-radius:99px;padding:8px 14px;cursor:pointer}"
       ".kfol{margin-top:18px;text-align:center}.kfol p{font-size:13px;line-height:1.9;color:#6B6058;margin:0 0 10px}"
       ".kfol a{display:inline-block;margin:0 4px 8px;font-size:13px;font-weight:700;text-decoration:none;border-radius:99px;padding:9px 16px;background:#2B2622;color:#fff}"
       ".kfol a+a{background:#fff;color:#2B2622;box-shadow:inset 0 0 0 1px #2B2622}"
       "@media(min-width:700px){.it{grid-template-columns:80px 1fr}}"
       "</style>")
s = s.replace("</head>", CSS + "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in ld) + "</head>", 1)
s = re.sub(r"<title>.*?</title>", f"<title>{E(title)}</title>", s, count=1)
for prop in ('<meta name="description" content="', '<meta property="og:description" content="'):
    s = re.sub("(" + re.escape(prop) + ')[^"]*', lambda m: m.group(1) + E(desc), s, count=1)
s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + "関西の開店・閉店ニュース", s, count=1)
s = s.replace(BASE + 'hatsumode"', BASE + 'kaiten"')
s = re.sub(r'<body data-kind="[^"]*">', '<body data-kind="開店・閉店ニュース">', s, count=1)
s = re.sub(r'<div class="en">[^<]*</div>', '<div class="en">KANSAI NEW SHOPS</div>', s, count=1)
s = re.sub(r"<h1>.*?</h1>", "<h1>関西の開店・閉店ニュース<span>新しいお店・閉まるお店を公式の発表で</span></h1>", s, count=1, flags=re.S)
s = re.sub(r'<p class="sub">.*?</p>', '<p class="sub">各社の公式の発表から、毎日集めています。</p>', s, count=1, flags=re.S)
s = re.sub(r'<div class="upd">.*?</div>', f'<div class="upd">{TODAY.month}月{TODAY.day}日 更新・{N}件</div>', s, count=1, flags=re.S)
s = re.sub(r'<div class="flt" id="flt">.*?</div>', "", s, count=1, flags=re.S)
TOP = ('<div class="kbar"><div class="seg" role="group" aria-label="見るもの"><button type="button" data-v="soon" aria-pressed="true">これから<b id="n-soon">%d</b></button>'
       '<button type="button" data-v="done" aria-pressed="false">開いた<b id="n-done">%d</b></button><button type="button" data-v="close" aria-pressed="false">閉まる<b id="n-close">%d</b></button></div>'
       % (cnt["soon"], cnt["done"], cnt["close"])
       + '<div class="row" id="kpref" role="group" aria-label="府県"><button type="button" data-p="" aria-pressed="true">関西すべて</button>'
       + "".join(f'<button type="button" data-p="{p}" aria-pressed="false">{p}<small></small></button>' for p in PREFS)
       + '<button type="button" data-p="♡" aria-pressed="false">♡ 保存<small id="n-fav"></small></button></div></div>'
       '<div class="kbar2"><div class="row" id="kgen" role="group" aria-label="ジャンル"><button type="button" data-g="" aria-pressed="true">ぜんぶ</button>'
       + "".join(f'<button type="button" data-g="{g}" aria-pressed="false">{svg(ic)}{g}</button>' for g, ic, _ in GEN + [("くらし", "shop", ""), ("その他", "shop", "")] if gcount.get(g))
       + '</div><label class="sch"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>'
       '<input id="kq" type="search" placeholder="お店・駅・街の名前で探す" enterkeyhint="search" autocomplete="off"></label></div>'
       '<p class="sum" id="ksum"></p>'
       f'<main id="klist">{days_html}<button type="button" class="more" id="kmore" hidden>もっと見る</button>'
       '<div class="kempty" id="kempty"><p>この条件のお店は、いまはありません。</p><button type="button" id="kreset">条件をすべて外す</button></div></main>')
a = s.index('<section id="'); b = s.index('<section class="faq">'); e = s.index("</section>", b) + len("</section>")
s = s[:a] + TOP + s[e:]
s = re.sub(r'<p class="note">.*?</p>', '<p class="note">日付・時間・内容は、各社の公式の発表をもとにしています。変わることがあるので、出かける前に「公式の発表」で確かめてください。閉店のセールの日数や値引きの中身は、発表に書かれた物だけを載せています。</p>'
           '<div class="kfol"><p>新しいお店の速報は、毎日 X にも出しています。</p><a href="https://x.com/fudosan_ai_si" target="_blank" rel="noopener" data-k="速報｜Xで毎日見る">X で毎日見る</a>'
           '<a href="https://www.threads.com/@fudousan_ai_si" target="_blank" rel="noopener" data-k="速報｜Threadsで見る">Threads で見る</a></div>', s, count=1, flags=re.S)
s = re.sub(r'<nav class="also".*?</nav>', '<nav class="also" aria-label="あわせて見る"><small>あわせて見る</small><a href="/odekake" data-k="あわせて：おでかけリスト">関西おでかけリスト</a><a href="/ima" data-k="あわせて：いま行ける">いま行けるおでかけ</a><a href="/ranking" data-k="あわせて：まちランキング">関西まちランキング</a></nav>', s, count=1, flags=re.S)


def _sc(m):
    a = m.group(1)
    if "ld+json" in a or "night.js" in a or "menu.js" in a or "v2sub.js" in a:
        return m.group(0)
    return ""


s = re.sub(r"<script([^>]*)>(.*?)</script>", _sc, s, flags=re.S)
JS = ('<script>(function(){var O=false;try{O=localStorage.getItem("usagi_owner")==="1";}catch(e){}'
      'function c(k){if(O)return;try{var b=JSON.stringify({k:k});if(!(navigator.sendBeacon&&navigator.sendBeacon("/c",b)))fetch("/c",{method:"POST",body:b,keepalive:true});}catch(e){}}'
      'c("表示：開店・閉店ニュース"+(document.referrer&&!/townnote\\.(pages|app)/.test(document.referrer)?"（外から）":""));'
      'document.addEventListener("click",function(e){var a=e.target.closest?e.target.closest("[data-k]"):null;if(a)c("クリック：開店・閉店ニュース｜"+a.getAttribute("data-k"));});'
      'var N=new Date();N=new Date(N.getTime()+(N.getTimezoneOffset()+540)*6e4);var T=N.getFullYear()+"-"+("0"+(N.getMonth()+1)).slice(-2)+"-"+("0"+N.getDate()).slice(-2);'
      'function dd(a){return Math.round((new Date(a+"T00:00:00")-new Date(T+"T00:00:00"))/864e5)}'
      'var DOW=(N.getDay()+6)%%7;'
      'function bk(x){var n=dd(x.dataset.d),k=x.dataset.k;if(k==="close")return n>=0?"close":"";if(n>=0)return "soon";if(k==="pop"&&x.dataset.end)return dd(x.dataset.end)>=0?"done":"";return n>=-%d?"done":""}'
      # 見出し：これから・閉まる＝きょう/あした/今週/来週/月ごと、開いた＝きょう/この1週間/それより前
      'function hd(x){var n=dd(x.dataset.d),m=+x.dataset.d.slice(5,7);if(view==="done"){return n===0?["きょう",""]:n>=-7?["この1週間",""]:["それより前",""]}'
      'if(n===0)return["きょう",""];if(n===1)return["あした",""];if(n<=6-DOW)return["今週","日曜まで"];if(n<=13-DOW)return["来週",""];return[m+"月",""]}'
      'var view="soon",pref="",gen="",q="",lim=40,FV={};try{FV=JSON.parse(localStorage.getItem("kaiten_fav")||"{}")}catch(e){}'
      'var L=document.getElementById("klist"),I=[].slice.call(L.querySelectorAll(".it")),M=document.getElementById("kmore"),EM=document.getElementById("kempty");'
      'I.forEach(function(x){var b=x.querySelector(".fv");if(FV[x.dataset.id])b.setAttribute("aria-pressed","true");b.onclick=function(){var on=b.getAttribute("aria-pressed")!=="true";b.setAttribute("aria-pressed",on);if(on)FV[x.dataset.id]=1;else delete FV[x.dataset.id];try{localStorage.setItem("kaiten_fav",JSON.stringify(FV))}catch(e){}cnt()}});'
      # 送る：スマホの共有（LINE など）。無ければ LINE の送る画面。送る先はこのページの、そのお店の所
      'I.forEach(function(x){var b=x.querySelector(".sh");b.onclick=function(){var t=x.querySelector(".nm").textContent+"（"+x.querySelector(".dd b").textContent+" "+x.querySelector(".tag").textContent+"）",u=location.origin+location.pathname+"#"+x.id;'
      'if(navigator.share){navigator.share({title:t,text:t,url:u}).catch(function(){})}else{window.open("https://line.me/R/share?text="+encodeURIComponent(t+" "+u),"_blank","noopener")}}});'
      'var hp=decodeURIComponent(location.hash).match(/^#p=(.+)$/);if(hp){setTimeout(function(){var b=document.querySelector("#kpref [data-p=\\""+hp[1]+"\\"]");if(b)b.click()},60)}else '
      'if(location.hash){var tg=document.getElementById(location.hash.slice(1));if(tg){var b0=tg.dataset;setTimeout(function(){view=bk(tg)||"soon";[].forEach.call(document.querySelectorAll(".seg button"),function(y){y.setAttribute("aria-pressed",y.dataset.v===view)});pref="";go();tg.hidden=false;tg.scrollIntoView({block:"center"});tg.style.background="#FBF6EE"},50)}}'
      'function cnt(){var n=0;for(var k in FV)n++;document.getElementById("n-fav").textContent=n?n:""}'
      'function go(){[].slice.call(L.querySelectorAll(".wk")).forEach(function(h){h.remove()});var c={soon:0,done:0,close:0},pc={},sh=[];'
      'I.forEach(function(x){delete x.dataset.vis;var b=x.dataset.b=bk(x);if(b)c[b]++;if(b===view)pc[x.dataset.p]=(pc[x.dataset.p]||0)+1;'
      'var ok=b===view&&(!pref||(pref==="♡"?FV[x.dataset.id]:x.dataset.p===pref))&&(!gen||x.dataset.g===gen)&&(!q||x.dataset.s.indexOf(q)>=0);x.hidden=true;if(ok)sh.push(x);'
      'var n=dd(x.dataset.d),l=x.querySelector(".left");l.textContent=x.dataset.k==="pop"&&n<0&&x.dataset.end?"〜"+(+x.dataset.end.slice(5,7))+"/"+(+x.dataset.end.slice(8)):n===0?"きょう":n>0?"あと"+n+"日":"オープンから"+(-n)+"日";l.className="cdn left"+(n>=0&&n<=7?" hot":"")});'
      'sh.sort(function(a,b){return view==="done"?(a.dataset.d<b.dataset.d?1:-1):(a.dataset.d<b.dataset.d?-1:a.dataset.d>b.dataset.d?1:0)});'
      # チェーン（コンビニ・100円ショップ）は見出しごとに1行にまとめる。ジャンルで選んだ時・探す時はそのまま出す
      'var fold=!gen&&!q&&pref!=="♡";[].slice.call(L.querySelectorAll(".chn")).forEach(function(b){b.remove()});'
      'var last="",pd="",cb=null,cn=0;function endg(){if(cb){cb.innerHTML="コンビニ・100円ショップの新店 <b>"+cn+"件</b>";}}'
      'sh.forEach(function(x,i){if(i>=lim)return;var h=hd(x);if(h[0]!==last){endg();cb=null;cn=0;last=h[0];pd="";var w=document.createElement("h2");w.className="wk";w.innerHTML=h[0]+(h[1]?"<small>"+h[1]+"</small>":"");L.insertBefore(w,M)}'
      'if(fold&&x.dataset.ch){if(!cb){cb=document.createElement("button");cb.type="button";cb.className="chn";cb.dataset.g=last;cb.onclick=function(){var on=!this.classList.contains("on");this.classList.toggle("on",on);var g=this.dataset.g;I.forEach(function(y){if(y.dataset.ch&&y.dataset.grp===g&&y.dataset.vis)y.hidden=!on})};L.insertBefore(cb,M)}cn++;x.dataset.grp=last;x.dataset.vis="1";x.hidden=true;L.insertBefore(x,M);return}'
      'x.hidden=false;x.classList.toggle("same",x.dataset.d===pd);pd=x.dataset.d;L.insertBefore(x,M)});endg();'
      'var wk=0,hs=0;I.forEach(function(x){if(x.dataset.b==="soon"&&dd(x.dataset.d)<=6-DOW&&(!pref||x.dataset.p===pref)){wk++;if(x.dataset.h)hs++}});'
      'document.getElementById("ksum").innerHTML=view==="soon"?"今週オープン<b>"+wk+"</b>件"+(hs?"・うち初出店など<b>"+hs+"</b>件":""):view==="done"?"この30日に開いたお店<b>"+c.done+"</b>件":"閉まるお店<b>"+c.close+"</b>件";'
      'M.hidden=sh.length<=lim;M.style.display=M.hidden?"none":"";M.textContent="もっと見る（あと"+(sh.length-lim)+"件）";EM.style.display=sh.length?"none":"block";'
      '["soon","done","close"].forEach(function(k){document.getElementById("n-"+k).textContent=c[k]});'
      '[].forEach.call(document.querySelectorAll("#kpref button"),function(b){var s=b.querySelector("small");if(s&&b.dataset.p!=="♡")s.textContent=pc[b.dataset.p]||"0"});cnt()}'
      'function grp(id,key,set){[].forEach.call(document.querySelectorAll(id+" button"),function(b){b.onclick=function(){set(b.dataset[key]);lim=40;[].forEach.call(document.querySelectorAll(id+" button"),function(x){x.setAttribute("aria-pressed",x===b)});go();c("開店・閉店｜"+(b.textContent||"").replace(/\\d+$/,""))}})}'
      'grp(".seg","v",function(v){view=v});grp("#kpref","p",function(v){pref=v;try{localStorage.setItem("kaiten_pref",v)}catch(e){}});grp("#kgen","g",function(v){gen=v});'
      'var qi=document.getElementById("kq"),qt;qi.oninput=function(){clearTimeout(qt);qt=setTimeout(function(){q=qi.value.trim().toLowerCase();lim=40;go();if(q)c("開店・閉店｜探す")},200)};'
      'M.onclick=function(){lim+=40;go()};document.getElementById("kreset").onclick=function(){q="";qi.value="";["#kpref","#kgen"].forEach(function(id){var f=document.querySelector(id+" button");f&&f.click()})};'
      # 前に選んだ府県を覚える（おでかけと同じ）
      'try{var sp=localStorage.getItem("kaiten_pref");if(sp&&sp!=="♡"){var bb=document.querySelector("#kpref button[data-p=\\""+sp+"\\"]");if(bb){pref=sp;[].forEach.call(document.querySelectorAll("#kpref button"),function(x){x.setAttribute("aria-pressed",x===bb)})}}}catch(e){}'
      'go();})();</script>') % DONE_DAYS
s = s.replace("</body>", JS + '<script src="/assets/machi.js?v=1" defer></script></body>', 1)
s = re.sub(r"/\*.*?\*/", lambda m: "" if "初詣" in m.group(0) else m.group(0), s, flags=re.S)
assert "初詣" not in s, "初詣の言葉が残っている: " + s[max(0, s.index("初詣") - 80):s.index("初詣") + 60]
assert "html.night .it" not in s, "ページ側に夜の色を書かない"
open(os.environ.get("KAITEN_OUT") or os.path.join(ROOT, "links", "kaiten.html"), "w", encoding="utf-8").write(s)
# サイトマップに無ければ足す（日付は tools/sitemap_dates.py が中身の変わった日にする）
for sm in ("sitemap.xml", "sitemap-all.xml"):
    p = os.path.join(ROOT, "links", sm)
    if os.path.exists(p):
        x = open(p, encoding="utf-8").read()
        if f"{BASE}kaiten<" not in x:
            open(p, "w", encoding="utf-8").write(x.replace("</urlset>", f"<url><loc>{BASE}kaiten</loc><lastmod>{TODAY}</lastmod></url>\n</urlset>", 1))
print("kaiten", N, cnt)


# ===== 11/17 夜 1店ずつのページ（/kaiten/日付-印）=====
# オーナー「あくまで人を呼ぶためのページ。検索からどんどん集まるように」「他社よりハイクオリティ」。
# 他社（開店閉店.com・関西ニューオープン情報・食べログ）を見て：空の欄を出さない・公式の発表へ1タップ・地図・確かめた日・同じ府県の新しいお店。
# 写真は使わない（報道発表の画像は報道の目的だけ）。コンビニ・100円ショップは中身が薄いので作らない（一覧から公式へ）。
JWD = "月火水木金土日"
SCSS = ("<style>"
        ".sp-ph{position:relative;margin:14px 0 4px}.sp-ph img{width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:14px;display:block;background:#EFEAE4}"
        ".sp-ph i{position:absolute;left:10px;top:10px;font:700 11px 'Zen Kaku Gothic New',sans-serif;font-style:normal;color:#fff;background:rgba(30,24,20,.62);border-radius:99px;padding:5px 10px}"
        ".sp-ph figcaption{font-size:10.5px;color:#A2958A;margin-top:6px;line-height:1.6}.sp-ph figcaption a{color:inherit}"
        "html.night .sp-ph i{filter:invert(1) hue-rotate(180deg)}"
        ".sp-bc{font-size:11.5px;color:#8C7B6E;margin:14px 0 0;padding-right:96px;line-height:1.7}.sp-bc a{color:#6B6058;text-decoration:none}.sp-bc a:hover{text-decoration:underline}"
        ".sp-hero{display:grid;grid-template-columns:88px 1fr;gap:0 14px;align-items:center;margin:16px 0 0}"
        "html body .sp-hero .dc.cmb{position:static;width:auto;text-align:center}"
        "html body .sp-hero .dc .ib{width:84px;height:84px;border-radius:26px}html body .sp-hero .dc .ib svg{width:40px;height:40px}"
        ".sp-hero h1{font-family:'Shippori Mincho',serif;font-weight:600;font-size:22px;line-height:1.5;letter-spacing:.03em;color:#231E1B;margin:6px 0 0;word-break:auto-phrase}"
        ".sp-when{margin:18px 0 0;border:1px solid #E6E0D9;border-radius:14px;padding:14px 16px;display:flex;align-items:center;gap:14px}"
        ".sp-when b{font:500 26px/1.1 Jost,sans-serif;color:#231E1B;letter-spacing:.01em}.sp-when b small{font:700 13px 'Zen Kaku Gothic New',sans-serif;margin-left:4px;color:#6B6058}"
        ".sp-when .cd{margin-left:auto;font-size:12.5px;font-weight:700;color:#fff;background:#7A5230;border-radius:99px;padding:6px 12px;white-space:nowrap}.sp-when .cd.done{background:#3E6B57}.sp-when .cd:empty{display:none}"
        ".sp-pt{font-size:14.5px;line-height:1.95;color:#2B2622;margin:16px 0 0}"
        ".sp-dl{display:grid;grid-template-columns:5.2em 1fr;margin:16px 0 0;border-top:1px solid #EFEAE4}"
        ".sp-dl dt,.sp-dl dd{padding:11px 0;border-bottom:1px solid #EFEAE4;font-size:13px;line-height:1.75}"
        ".sp-dl dt{color:#8C7B6E;letter-spacing:.06em;font-size:12px}.sp-dl dd{margin:0;color:#2B2622;min-width:0;overflow-wrap:anywhere}"
        ".sp-dl dd a{color:#7A5230;font-weight:700}"
        ".sp-btn{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:16px 0 0}"
        ".sp-btn a,.sp-btn button{display:flex;align-items:center;justify-content:center;gap:6px;min-height:46px;border-radius:12px;font:700 13.5px 'Zen Kaku Gothic New',sans-serif;text-decoration:none;cursor:pointer;letter-spacing:.04em}"
        ".sp-btn .p{grid-column:1/-1;background:#2B2622;color:#fff;border:0}.sp-btn .s{background:#fff;color:#2B2622;border:1px solid #2B2622}"
        ".sp-nx{margin:18px 0 0;border:1px solid #E6E0D9;border-radius:14px;padding:12px 14px 6px}.sp-nx h2{font:700 13.5px/1.5 'Zen Kaku Gothic New',sans-serif;margin:0 0 4px;color:#231E1B;letter-spacing:.04em}"
        ".sp-ls{list-style:none;margin:6px 0 0;padding:0}.sp-ls li a{display:block;padding:11px 0;border-top:1px solid #EFEAE4;color:#2B2622;text-decoration:none;font:500 14px/1.5 'Zen Kaku Gothic New',sans-serif}.sp-ls li:first-child a{border-top:0}"
        ".sp-nx ul{list-style:none;margin:0;padding:0}.sp-nx li a{display:flex;gap:10px;align-items:baseline;padding:10px 0;border-top:1px solid #EFEAE4;color:#2B2622;text-decoration:none;font-size:14px;line-height:1.5}"
        ".sp-nx li:first-child a{border-top:0}.sp-nx li b{flex:0 0 auto;font:500 13px Jost,'Zen Kaku Gothic New',sans-serif;color:#7A5230;min-width:5.6em}.sp-nx li a:after{content:'›';margin-left:auto;color:#B9AEA4}"
        ".sp-nx .al{display:block;text-align:center;padding:11px 0 8px;font-weight:700;font-size:13.5px;color:#7A5230;text-decoration:none;border-top:1px solid #EFEAE4}"
        ".sp-map{margin:16px 0 0;border-radius:14px;overflow:hidden;border:1px solid #E6E0D9;aspect-ratio:16/10;background:#F1EEEA}.sp-map iframe{width:100%;height:100%;border:0;display:block}"
        ".sp-sec{margin:28px 0 0}.sp-sec h2{font:600 15px/1.5 'Shippori Mincho',serif;letter-spacing:.1em;color:#231E1B;margin:0 0 4px;padding-bottom:6px;border-bottom:1px solid #2B2622}"
        ".sp-sec .it{grid-template-columns:72px 1fr}"
        ".sp-more{margin:18px 0 0;text-align:right;font-size:13px}.sp-more a{color:#7A5230;font-weight:700;text-decoration:none}"
        ".sp-chk{font-size:11.5px;line-height:1.8;color:#8C7B6E;margin:14px 0 0}"
        "</style>")


def wdate(d):
    return (f"{d.year}年" if d.year != TODAY.year else "") + f"{d.month}月{d.day}日（{JWD[d.weekday()]}）"


def sp_fig(x):
    ph = vphoto(x)
    if not ph:
        return ""
    cr = E(ph["cr"])
    cr = f'<a href="{E(ph["page"])}" target="_blank" rel="noopener">{cr}</a>' if ph["page"] else cr
    return (f'<figure class="sp-ph"><img src="/assets/ph/{ph["img"]}" alt="{E(ph["lab"])}" width="1200" height="675" decoding="async">'
            f'<i>場所：{E(ph["lab"])}</i><figcaption>場所（{E(ph["lab"])}）の写真：{cr}。お店の写真ではありません。</figcaption></figure>')


# 11/27 owner「できること全部やろう」：人が来ている1店のページに、ブランドの通販（楽天・Yahoo!ショッピング）を付ける。
# 品を売っているブランドの店だけ（服・雑貨・お菓子・コスメ）。飲食・コンビニ・ジム・施設・閉店には付けない。
RAKU = "https://hb.afl.rakuten.co.jp/hgc/58b50f43.00cd84ff.58b50f44.4872e82d/?pc="
YVC = "https://ck.jp.ap.valuecommerce.com/servlet/referral?sid=3786315&pid=892753208&vc_url="
SHOPWORD = re.compile(r"(店|モール|アウトレット|パーク|百貨|館|ストア|プラザ|SC|梅田|心斎橋|なんば|難波|三宮|河原町|四条|天王寺|あべの)$")
PLACE = r"大阪|京都|神戸|奈良|滋賀|和歌山|梅田|心斎橋|なんば|難波|三宮|元町|河原町|四条|錦|天王寺|あべの|ルクア|LUCUA|サウス|KYOTO|Kyoto|OSAKA|Osaka|KOBE|Kobe|BAL|東京|TOKYO|Tokyo|渋谷|新宿|銀座|池袋|リンクス|AOYAMA|青山|SHIBUYA|IKEBUKURO|横浜|表参道|原宿|丸の内|日本橋|有楽町|六本木"


def brand(x):
    g, _ = genre(x)
    if x["k"] == "close" or is_chain(x):
        return ""
    if g not in ("服・雑貨", "パン・スイーツ") and not (g == "美容・からだ" and re.search(r"コスメ|化粧|香水|フレグランス|THANN|BYREDO|バイレード", x["n"] + x.get("pt", ""))):
        return ""
    if re.search(r"書店|本屋|ホームセンター|ドン・キホーテ|ドンキ|ダイソー|DAISO|キャンドゥ|セリア|ギャラリー|GALLERY|スタジオ|フロア|^イオンモール|^大丸|^阪急|^高島屋|^近鉄|ヤマダストアー|BOOKHOME|ブックホーム|リカー|テレ東|^西武|キッザニア|BUFFET|ビュッフェ|Bistro|ビストロ|楽しむ|実家|^[0-9]|%|図書館|なだ万|キッカケ|メモリアル|有隣堂|LINKS|DONUT|ドーナツ|MOM’S TOUCH|KUA`AINA|WELLNESS|ブラリバ|＆found|DOOR TO GOLF|カンパネラ|桐松屋|POPUPショップ|クレープ", x["n"]):
        return ""
    w = re.sub(r"（.*?）|\(.*?\)|「|」", " ", x["n"]).replace("　", " ").split()
    while len(w) > 1 and (SHOPWORD.search(w[-1]) or re.fullmatch(PLACE, w[-1])):
        w.pop()
    b = " ".join(w)
    while re.search(r"(" + PLACE + r")$", b) and re.sub(r"(" + PLACE + r")$", "", b).strip():
        b = re.sub(r"(" + PLACE + r")$", "", b).strip()
    b = re.sub(r"(パーク)?ストア$|ふんわりストア$|オフィシャルショップ$", "", b).strip() or b
    if not b or SHOPWORD.search(b) and len(w) == 1 and b.endswith("店"):
        return ""
    return b


def shop_links(x):
    b = brand(x)
    if not b:
        return ""
    q = urllib.parse.quote(b)
    ra = RAKU + urllib.parse.quote(f"https://search.rakuten.co.jp/search/mall/{q}/", safe="")
    ya = YVC + urllib.parse.quote(f"https://shopping.yahoo.co.jp/search?p={q}", safe="")
    return (f'<section class="sp-sec sp-buy"><h2>{E(b)}の品を通販で見る</h2>'
            f'<p class="sp-chk">お店に行けない日も、同じブランドの品を家から見られます（広告のリンクです。紹介料をいただくことがあります）。</p>'
            '<div class="sp-btn">'
            f'<a class="s" href="{E(ra)}" target="_blank" rel="nofollow noopener sponsored" data-k="1店｜通販 楽天">楽天で見る ↗</a>'
            f'<a class="s" href="{E(ya)}" target="_blank" rel="nofollow noopener sponsored" data-k="1店｜通販 Yahoo">Yahoo!で見る ↗</a>'
            '</div></section>')

# 12/16 owner「アフィリエイトも全部やばい」：12/11 に外した通販リンクを「その店の品が本当に通販にある物だけ」で戻す（決めた語の表だけ・自動の店名検索はしない）。
# 押された数は data-k「1店｜通販 楽天／Yahoo」で 7日見る（12/23）。0 なら外す。
AFI_OK = [
    # 12/28 owner「金銭的に…頑張れ」：人が来ているのに買える物が無かった、作品の公式の店
    (r"ガンダムベース|GUNDAM BASE", "ガンダム プラモデル"), (r"ガンダムカードゲーム", "ガンダムカードゲーム"), (r"にしむらゆうじ", "にしむらゆうじ グッズ"),
    (r"SQUARE ENIX|スクウェア・エニックス", "スクウェア・エニックス グッズ"), (r"PARIS SAINT-GERMAIN|パリ・サンジェルマン", "パリ・サンジェルマン グッズ"),
    (r"どんぐり共和国|ジブリ", "スタジオジブリ グッズ"), (r"ディズニーストア|Disney", "ディズニー グッズ"), (r"レゴ|LEGO", "レゴ"), (r"POP MART|LABUBU", "LABUBU"),
    (r"ユーリ!!! on ICE", "ユーリ!!! on ICE グッズ"), (r"ジョジョ|JOJO WORLD", "ジョジョの奇妙な冒険 グッズ"), (r"ドラゴンボール", "ドラゴンボール グッズ"),
    (r"ちいかわ", "ちいかわ グッズ"), (r"スヌーピー|PEANUTS", "スヌーピー グッズ"), (r"サンリオ|キティ|シナモロール|クロミ", "サンリオ グッズ"),
    (r"ポケモン|ポケットモンスター", "ポケモン グッズ"), (r"ミッフィー", "ミッフィー グッズ"), (r"大谷翔平", "大谷翔平 グッズ"),
    (r"テニスの王子様", "テニスの王子様 グッズ"), (r"MEDICOM TOY|メディコム", "メディコム・トイ"),
    (r"GODIVA|ゴディバ", "ゴディバ"), (r"資生堂パーラー", "資生堂パーラー"), (r"新宿高野", "新宿高野"), (r"ルピシア|LUPICIA", "ルピシア"),
    (r"ル・クルーゼ|ルクルーゼ|Le Creuset", "ル・クルーゼ"), (r"KALDI|カルディ", "カルディ"), (r"成城石井", "成城石井"),
    (r"ロクシタン|L'OCCITANE", "ロクシタン"), (r"Francfranc|フランフラン", "Francfranc"),
    (r"ABC-MART|ABCマート", "ABC-MART"), (r"MOONSTAR|ムーンスター", "ムーンスター 靴"), (r"Zoff|ゾフ", "Zoff メガネ"), (r"OWNDAYS|オンデーズ", "OWNDAYS"),
    (r"プチバトー|PETIT BATEAU", "プチバトー"), (r"グリーンレーベル", "グリーンレーベル リラクシング"), (r"ロペピクニック", "ロペピクニック"),
    (r"靴下屋", "靴下屋"), (r"ハニーズ|Honeys", "ハニーズ"), (r"テチチ", "テチチ"), (r"レプシィム|LEPSIM", "レプシィム"),
    # 12/30 閉まる店にも出す（いちばん読まれるのが閉店の話）。品物を今も通販で売っているブランドだけ
    (r"リラックマ", "リラックマ グッズ"), (r"ムーミン", "ムーミン グッズ"), (r"L\.L\.Bean", "L.L.Bean"), (r"ミズノ", "ミズノ"), (r"COMME CA", "コムサイズム"),
    (r"AZUL BY MOUSSY", "AZUL BY MOUSSY"), (r"^ikka|[ 　]ikka", "ikka"), (r"ライトオン|Right-on", "ライトオン"), (r"アースミュージック|earth music", "earth music&ecology"),
    (r"^Champion", "チャンピオン 服"), (r"リーボック|Reebok", "リーボック"), (r"アーノルド ?パーマー", "アーノルドパーマー"), (r"^WEGO", "WEGO"), (r"Hacoa", "Hacoa"),
    (r"^SM2", "SM2"), (r"^coen", "coen"), (r"AMOSTYLE|アモスタイル", "アモスタイル"), (r"moimoln", "moimoln"), (r"Hush Puppies", "ハッシュパピー 靴"), (r"ベルーナ", "ベルーナ"),
    (r"ブランシェス", "ブランシェス 子供服"), (r"デコホーム", "ニトリ デコホーム"),
    # 12/31 1月に閉まる店のうち、品物が通販に多く出ているブランド
    (r"^コロンビア ?スポーツウェア", "コロンビア 服"), (r"^HOKA", "HOKA 靴"), (r"^LOGOS SHOP", "LOGOS キャンプ用品"), (r"^HARUTA", "HARUTA 靴"), (r"^SPINGLE", "スピングルムーヴ"),
    (r"^MEYER", "マイヤー 鍋"), (r"^アツギ", "アツギ"), (r"^INGNI", "INGNI"), (r"^RANDA", "RANDA"), (r"^NATURAL BEAUTY BASIC", "NATURAL BEAUTY BASIC"),
    (r"^貴和製作所", "貴和製作所"), (r"^中川政七商店", "中川政七商店"), (r"^ニールズヤード", "ニールズヤードレメディーズ"), (r"^ジーンズメイト", "ジーンズメイト"),
    (r"^ポポンデッタ", "鉄道模型 Nゲージ"), (r"^ダロワイヨ", "ダロワイヨ"), (r"^ホットマン", "ホットマン タオル"), (r"^AMPHI", "アンフィ ワコール"), (r"^AMO'S STYLE", "アモスタイル"),
    # 12/31 楽天「ブランド公式ショップ」の一覧（event.rakuten.co.jp/brand/officialshop/）に名前がある物
    (r"^ORIHICA", "ORIHICA"), (r"^Te chichi", "Te chichi"), (r"^ハニーズ", "ハニーズ"), (r"^XEXYMIX", "XEXYMIX"), (r"^レトロガール", "レトロガール"),
    (r"^フライング ?タイガー", "フライングタイガー"), (r"^ゴディバ", "ゴディバ"), (r"^SHIPS", "SHIPS"), (r"^Golden ?Bear", "Golden Bear"),
    (r"^(?:Joshin|ジョーシン)三宮", "ガンプラ"),
    # 12/31 名前では出ない店は、その店で売っている物の名前で（AFI_MONO＝「〇〇の品」ではなく「〇〇」と書く）
    (r"三省堂書店", "本"), (r"^手芸の丸十", "手芸用品"), (r"^カメラのキタムラ", "カメラ"), (r"^パーツクラブ", "アクセサリーパーツ"), (r"^ガシャポンのデパート", "ガシャポン"),
    (r"^アストロプロダクツ", "工具"), (r"^アナヒータストーンズ", "天然石"), (r"^ボディメーカー", "筋トレ用品"), (r"^HMV", "CD"), (r"^サックスバー", "バッグ"), (r"^アスビー", "スニーカー"),
    (r"^212 KITCHEN", "キッチン用品"), (r"^織部", "和食器"), (r"^メーカーズシャツ", "ワイシャツ"),
    # 12/31 楽天に公式の店があると確かめたブランド（やまや＝楽天の公式店の一覧・私の部屋＝会社のページからのリンク・いきなり!ステーキ＝楽天の店）
    (r"博多(?:もつ鍋|めんたい)やまや", "やまや 明太子"), (r"^私の部屋", "私の部屋 雑貨"), (r"^いきなり!ステーキ", "いきなりステーキ 冷凍"),
]
AFI_MONO = {"やまや 明太子", "ガンプラ", "本", "手芸用品", "カメラ", "アクセサリーパーツ", "ガシャポン", "工具", "天然石", "筋トレ用品", "CD", "バッグ", "スニーカー", "キッチン用品", "和食器", "ワイシャツ", "鉄道模型"}


def afi_brand(x):
    """館のまとめ用：その店の品を楽天でさがすリンク（表 AFI_OK にある店だけ）。(名前, アドレス)"""
    q0 = next((q for pat, q in AFI_OK if re.search(pat, x.get("n", ""))), "")
    return (re.sub(r" (グッズ|服|靴|子供服|キャンプ用品|鍋|タオル|ワコール|Nゲージ|雑貨|冷凍)$", "", q0), RAKU + urllib.parse.quote(f"https://search.rakuten.co.jp/search/mall/{urllib.parse.quote(q0)}/", safe="")) if q0 else None


def afi_links(x):
    for pat, q0 in AFI_OK:
        if re.search(pat, x.get("n", "")):
            break
    else:
        return ""
    q = urllib.parse.quote(q0)
    ra = RAKU + urllib.parse.quote(f"https://search.rakuten.co.jp/search/mall/{q}/", safe="")
    ya = YVC + urllib.parse.quote(f"https://shopping.yahoo.co.jp/search?p={q}", safe="")
    shimaru = x.get("k") == "close"
    na = E(re.sub(r" (グッズ|服|靴|子供服|キャンプ用品|鍋|タオル|ワコール|Nゲージ|雑貨|冷凍)$", "", q0))
    return (f'<section class="sp-sec sp-buy"><h2>{na}{"" if na in AFI_MONO else "の品"}{"は、店が閉まった後も通販で" if shimaru else "を通販で見る"}</h2>'
            f'<p class="sp-chk">{"近くに店が無くなっても" if shimaru else "お店に行けない日も"}、関連の品を通販で探せます（店頭と同じ品とは限りません。広告のリンクです。紹介料をいただくことがあります）。</p>'
            # 12/30 sp-btn は1つ目しか形が付かず、文字が2つくっついて見えていた → 押せる1行に
            f'<p class="sp-more"><a href="{E(ra)}" target="_blank" rel="nofollow noopener sponsored" data-k="1店｜通販 楽天{"（閉店）" if shimaru else ""}">楽天で{na}をさがす →</a></p>'
            f'<p class="sp-more"><a href="{E(ya)}" target="_blank" rel="nofollow noopener sponsored" data-k="1店｜通販 Yahoo{"（閉店）" if shimaru else ""}">Yahoo!ショッピングで{na}をさがす →</a></p>'
            '</section>')




# 11/27 月：1店のページから、その街の「家と土地の相場」（/machi/…）へ1本。検索の帳面で開店ページが一番見られている→街のページへ道を作る（Google が街のページを見つけやすく・売る相談への道）
_MACHI = None
_MDESC = {}  # 12/4 街のページの説明文（地価公示・人口の数字）。1店のページの「この街の数字」に使う
def machi_link(pl2):
    global _MACHI
    if _MACHI is None:
        _MACHI = {}
        import glob
        for f in glob.glob(os.path.join(ROOT, "links/machi", "*.html")):
            try:
                h = open(f, encoding="utf-8").read(3000)
                m = re.search(r"<title>([^<｜|]*?)の地価", h)
            except Exception:
                m = None
            if m:
                _MACHI[m.group(1)] = "/machi/" + os.path.basename(f)[:-5]
                dm = re.search(r'<meta name="description" content="([^"]*)"', h)
                _MDESC[_MACHI[m.group(1)]] = html.unescape(dm.group(1)) if dm else ""
    ks = [k for k in _MACHI if pl2 and pl2.startswith(k)]
    if not ks: return ""
    k = max(ks, key=len)
    return f'<p class="sp-more"><a href="{_MACHI[k]}" data-k="1店｜この街の相場">{E(k)}の家と土地の相場も見る →</a></p>'

# 12/4 検索の表示が 11/22 から ほぼ0（Google 11月のコアアップデート：同じ型の薄いページが落ちた）。
# 1店のページに「そのお店だけの中身」を足す。決まり：データ（kansai.json・ogp.json・venue_match.json・街のページ）にある事実だけ。
# 分からない物（時間・値段・駐車場など）は書かない・欄ごと出さない。
try:
    OGP = json.loads(re.sub(r"\\u000[0-8bcef]|\\u001[0-9a-f]", "", open(os.path.join(HERE, "ogp.json"), encoding="utf-8").read()))   # 12/12 変さがし：プレスの説明に NUL（「加\0\0速」）
except Exception:
    OGP = {}


def _youbi_ng(t, y0):
    """12/16 変さがし：発表の文の「11月28日(金)」が本当の曜日と違う（発表の誤り）＝その文は引用しない"""
    import datetime as _dt
    for m in re.finditer(r"(?:(\d{4})年)?(\d{1,2})月(\d{1,2})日\s*[（(]([月火水木金土日])[）)]", t or ""):
        try:
            if "月火水木金土日"[_dt.date(int(m.group(1) or y0), int(m.group(2)), int(m.group(3))).weekday()] != m.group(4): return True
        except ValueError: pass
    return False


def og_intro(d):
    """公式の発表の紹介文（ogp.json の desc）を短く。tools/shin/lists.py の _intro と同じ掃除
    （【】・PR TIMES の「〇〇のプレスリリース（日時）」・頭の「株式会社〇〇は、」を外し、文の切れ目で 110字まで）。"""
    d = re.sub(r'【([^】]{0,40})】(?=[にのをがはでへ](?:[^ぁ-ん]|好|コンセプト))', r'\1', _ud.normalize('NFKC', d or ''))  # 12/28 後ろが助詞なら、かっこの中の言葉を残す
    d = re.sub(r'【[^】]{0,40}】|\[[^\]]{0,40}\]', '', d).strip()
    d = re.sub(r'^.{0,80}?のプレスリリース[（(][^）)]{0,40}[）)]\s*', '', d)
    d = re.sub(r'^[^。]{0,160}?(株式会社|有限会社|合同会社|グループ|ホールディングス)[^。]{0,160}?は、', '', d)
    if len(d) < 20 or re.search(r'(?i)not found|404|ページが見つかりません|お探しのページ|ページは存在しません|エラーが発生|javascript|cookie|アクセスが集中|ログインしてください|ブラウザ', d):  # 12/5 「Not found.」等の読み取り失敗を引用しない
        return ''
    out = ''
    for z in re.split(r'(?<=[。！!])', d):
        if len(out) + len(z) > 110:
            break
        out += z
    if not out:  # 12/11 途中で切れた文（「…は目…」）を出さない：最初の1文が200字までならその文、長すぎ・住所だけの文は出さない
        z = re.split(r'(?<=[。！!])', d)[0]
        if len(z) <= 200 and re.search(r'[。！!]$', z) and '(地図)' not in z: out = z
    return re.sub(r'[!！]{2,}', '!', re.split(r'[|｜]', out)[0]).strip(' ■★')  # 1/2 「!!」「|」「■」をそのまま出さない


def venue(x):
    """お店の入る建物（venue_match.json の決まり）。写真の有る無しに関係なく、名前だけ"""
    t = (x.get("pl") or "") + " " + x["n"]
    for rx, k, lab in VMATCH:
        if rx.search(t):
            return k, lab
    return "", ""


_STN = re.compile(r"(?:「([^」]{1,12})」駅|([一-龥ァ-ヶーA-Za-z0-9・]{1,14}駅))(?:の)?\s*(?:から|より)?\s*(?:(?:徒歩|歩いて)\s*約?\s*(\d{1,2})\s*分|(直結|すぐ|直通))")


def stations(x):
    """最寄りの駅：場所の欄（「〇〇駅から徒歩N分」）と、公式の発表の文（pt・ogp の紹介文）に書いてある物だけ"""
    out = []
    src = " ".join([x.get("pl") or "", _ud.normalize("NFKC", x.get("pt") or ""), _ud.normalize("NFKC", (OGP.get(x["u"]) or {}).get("desc", ""))])
    for m in _STN.finditer(src):
        nm = (m.group(1) + "駅") if m.group(1) else m.group(2)
        nm = re.sub(r"^.*(線|ライン|・|電鉄|電鐵|メトロ|同店は)", "", nm)
        if len(nm) < 2 or nm == "駅":
            continue
        how = f"徒歩{m.group(3)}分" if m.group(3) else {"直結": "直結", "直通": "直結", "すぐ": "すぐ"}[m.group(4)]
        if not any(nm == a for a, _ in out):
            out.append((nm, how))
    return out[:3]


def _plc(x):
    PF = {"大阪": "大阪府", "京都": "京都府"}.get(x["p"], x["p"] + "県")
    pl2 = re.sub(r"・?[^・]{1,14}駅から徒歩\d+分", "", (x.get("pl") or "").strip("・ ")).strip("・ ")
    pl2 = pl2[len(PF):] if pl2.startswith(PF) else pl2
    city = (re.match(r"(.{1,5}?市[^市・\d]{1,4}?区|.{1,6}?[市区町村])", pl2) or [None, ""])[1] if pl2 else ""
    return pl2, city


def _juusho(pl2):
    """住所を（町名＋番地, 建物の名前）に分ける。12/22 番地の切れ端「-18」「番20号」を建物の名前と読み、別の住所の店を「同じ建物」と出していた"""
    t = unicodedata.normalize("NFKC", re.sub(r"[\u200b\u2060]", "", pl2 or ""))
    t = re.sub(r"(?<=\d)\s*[‐‑‒–—―−ー－]\s*(?=\d)", "-", t)
    m = re.match(r"\D*?\d+(?:丁目|番地の?|番|号|丁|地|の(?=\d)|-(?=\d)|\d)*", t)
    if not m: return "", ""
    a = re.sub(r"丁目|番地の?|番(?=\d)|丁|の(?=\d)", "-", m.group(0)); a = re.sub(r"[\s号番地]+$|-+$", "", a)
    n = re.split(r"[・、,()]", t[m.end():])[0]
    n = re.sub(r"\s*(?:(?:地下|B)?\d+(?:[・~\-]\d+)?\s*(?:階|F)|\d+号?室?).*$", "", n); n = re.sub(r"\s", "", n)
    return (a if "-" in a else ""), (n if len(re.findall(r"[ぁ-んァ-ヶ一-龥A-Za-z]", n)) >= 3 and not re.match(r"[ァ-ヶー]?店$|階|F[一-龥]", n) else "")


def _bld(pl2):  # 同じ建物かを見る言葉（番地より後ろ・階は外す）
    return _juusho(pl2)[1]


def same_time(x, pool):
    """同じ建物・同じ市区町村で、前後30日に開く（開いた）お店。kansai.json から数える"""
    d = day(x); vk, vl = venue(x); pl2, city = _plc(x); ban, b = _juusho(pl2)
    same_b, same_c = [], []
    for y in pool:
        if y is x or y["k"] == "close" or abs((day(y) - d).days) > 30 or y["n"] == x["n"] or (y["d"] == x["d"] and re.sub(r"\s", "", y["n"])[:3] == re.sub(r"\s", "", x["n"])[:3]):  # 12/5 同じ店の2件目（店名の書き方違い）は出さない
            continue
        yk, _ = venue(y); ypl, yc = _plc(y)
        yban, yb = _juusho(ypl)
        if (vk and yk == vk) or (b and yb == b and yc == city) or (ban and yban == ban):
            same_b.append(y)
        elif city and yc == city and y["p"] == x["p"]:
            same_c.append(y)
    k = lambda y: (abs((day(y) - d).days), y["n"])
    return vl or b, sorted(same_b, key=k), city, sorted(same_c, key=k)


def machi_nums(pl2):
    """街のページ（/machi/…）の説明文にある数字（令和8年地価公示・人口）だけを、そのまま1〜2行に"""
    machi_link(pl2)  # _MACHI を作る
    ks = [k for k in _MACHI if pl2 and pl2.startswith(k)]
    if not ks:
        return "", "", ""
    k = max(ks, key=len); u = _MACHI[k]
    de = _MDESC.get(u, "")
    s = []
    m = re.search(r"住宅地の地価は、(令和\d+年地価公示（[^）]*）)で前の年から([+\-−±]?[\d.]+%)", de)
    if m:
        s.append(f"{k}の住宅地の地価は、{m.group(1)}で前の年から{m.group(2)}。")
    m = re.search(r"([^。]{2,4}の\d+の市区町村で\d+位)です", de)
    if m and s:
        s[-1] = s[-1][:-1] + f"（{m.group(1)}）。"
    m = re.search(r"(20\d\d年度)に売れた平均は([^。]+?)（レインズ）", de)
    if m:
        s.append(f"{m.group(1)}に売れた値段の平均は、{m.group(2)}です（レインズ）。")
    m = re.search(r"人口([\d,]+人)（5年で([+\-−±]?[\d.]+%)）", de)
    if m:
        s.append(f"人口は{m.group(1)}（5年で{m.group(2)}）。")
    return k, u, "".join(s)


# 12/23 館や会社のサイトの説明（「…店舗をご案内します」「大阪・奈良・東京に店舗を置く…」）は、その店の紹介ではない
ANNAI = re.compile(r"平素|日頃より|誠にありがとう|ご愛顧|お客(?:さま|様)各位|-{4,}|詳細ページ|の詳細です|(?:閉店|オープン)のお知らせ[」』 ]*$|新規出店のお知らせ|閉店のご案内|情報を更新|ニュース「|オフィシャルWEBサイト|について紹介いたします|チラシ詳細|電話番号、|検索できます|おすすめ情報|^いつも|ご愛顧いただき|店舗を展開して|のご案内です|^★|の記事です|当社は|ご案内します|ご案内しています|ご紹介します|ご紹介しています|に店舗を置く|の店舗情報|店舗一覧|公式サイト(?:です|。|$)|公式ホームページ|Instagram|インスタグラム|ログインして|情報サイト|ページです|サイトです|グループ一丸|スケジュールについて|下記店舗|注目の\d+店舗|各ショップ 新規オープン|思わず誰かに贈って|^を|\.\.\.?\s*$|…\s*$")  # 12/27 インスタのログイン画面の文・会社のサイトの説明・切れた文が「公式の発表では」と出ていた


def intro_html(x, g, dl, srcname, stn):
    """どんなお店？：データの事実で1文＋公式の発表の紹介文（短く引用）＋初出店など。2〜4文"""
    d = day(x); fz = x.get("fuzzy"); past = d <= TODAY and not fz
    vk, vl = venue(x); pl2, city = _plc(x)
    where = (f"{city}の{vl}" if city and vl else vl) or city or x["p"]
    # ジャンルは名前から当てた物（違うことがある）なので、ここの文には書かない
    if x["k"] == "close":
        s1 = f"{x['n']}（{where}）は、{dl}に閉店{'しました' if past else 'します'}。"
    else:
        pop = "期間限定で" if x["k"] == "pop" else ""
        s1 = f"{x['n']}は、{dl}{'予定' if fz else ''}に{where}で{pop}オープン{'しました' if past else 'します'}。"
    out = [s1]
    og = og_intro((OGP.get(x["u"]) or {}).get("desc", ""))
    # 12/12 Gemini の目：1つの発表に別の府県の店も入っている時（「福島県に初上陸」が加古川の店に出た）、その紹介文は使わない
    _pf = set(re.findall(r"(北海道|青森|岩手|宮城|秋田|山形|福島|茨城|栃木|群馬|埼玉|千葉|東京|神奈川|新潟|富山|石川|福井|山梨|長野|岐阜|静岡|愛知|三重|滋賀|京都|大阪|兵庫|奈良|和歌山|鳥取|島根|岡山|広島|山口|徳島|香川|愛媛|高知|福岡|佐賀|長崎|熊本|大分|宮崎|鹿児島|沖縄)(?:都|道|府|県)", og))
    if _pf and x.get("p") not in _pf: og = ""
    if _youbi_ng(og, (x.get("d") or "2026")[:4]): og = ""
    og = og.replace("\\", "").strip()   # 12/16 変さがし（関東で見つけた）：「✨新着情報✨ \\2027年春…」の「\\」が本文に出る
    if re.search(r"新着情報|お知らせ一覧|ニュース一覧", og): og = ""
    if hi_kawari(x, og): og = ""
    if ANNAI.search(og): og = ""
    # 関東と同じ：店の名前も「開店・閉店」の話も無い文は、会社の宣伝の決まり文句 → 使わない
    _n = lambda v: re.sub(r"\s", "", unicodedata.normalize("NFKC", v)).lower()
    if og and _n(x["n"])[:4] not in _n(og) and not re.search(r"オープン|OPEN|開店|開業|出店|閉店|閉館|リニューアル|誕生|新店", og): og = ""
    pt = ptc(x)
    if og and og[:20] not in pt and pt[:20] not in og:
        out.append("公式の発表では「" + og.rstrip("。").replace("「", "『").replace("」", "』") + "」と紹介されています。")
    h = hatsu(x)
    if h and h not in s1 and h not in "".join(out[1:]):
        out.append(f"発表には「{h}」とあります。")
    if stn:
        out.append("最寄りは" + "・".join(f"{a}（{b}）" for a, b in stn) + "です。")
    return "".join(out), bool(og)


_SHOSAI = None


def perk_split(p):
    """12/17 オープン記念の文を「中身」と「条件」に分ける。条件＝なくなり次第・数量限定・1人1回・併用・除外・条件・限り だけの短い区切り。
    区切りは 、 と 。 だけ（かっこの中では切らない）。中身が空になる時は分けない。"""
    seg, buf, dep = [], "", 0
    for ch in p:
        if ch in "（(「": dep += 1
        if ch in "）)」": dep = max(0, dep - 1)
        if ch in "、。" and dep == 0:
            if buf.strip(): seg.append(buf.strip())
            buf = ""
        else:
            buf += ch
    if buf.strip(): seg.append(buf.strip())
    cond = re.compile(r"^(なくなり次第(終了)?|数量限定|(お)?1人1回(限り)?|併用(制限あり|不可)|一部除外.*|.{0,8}除外|.{0,12}条件(あり|は公式)?.*|.{0,6}限り)$")
    a = [x for x in seg if not (len(x) <= 25 and (cond.match(x) or all(cond.match(y) for y in x.split("・"))))]
    b = [x for x in seg if x not in a]
    if not a or not b: return p, ""
    return "、".join(a), "・".join(b)


def _onaji_mise(k, a, b, x):
    """12/29 名前の一部だけ同じ別の街の店の中身を出さない（海老名の LEPSIM に「アトレ中野4階」、茨城のかき太鼓に「あべのキューズモール4階」と出ていた）"""
    if not x: return True
    if b.get("p"): return re.sub(r"[都府県]$", "", b["p"]) == re.sub(r"[都府県]$", "", x.get("p", ""))
    if b.get("d") and b["d"] == x.get("d"): return True
    if a in k: return True  # 店名そのものが短い方（チェーンや屋号だけ）の中身は、どの街でも同じ
    import unicodedata
    hoka = re.sub(r"店$", "", re.sub(r"[（）()]", "", a.replace(k, "")))  # 長い方に余った文字（あべのキューズモール・大阪梅田）が、この店の場所に無ければ別の店
    return hoka in re.sub(r"[\s・　]", "", unicodedata.normalize("NFKC", x.get("pl", "") + x.get("p", "") + x["n"])).lower()


def _na(n):
    import unicodedata
    return re.sub(r"（.*?）|\(.*?\)", "", re.sub(r"[\s・　]", "", unicodedata.normalize("NFKC", n)).lower())


def _kan(k):
    """店の名前に付いた館の名前（ららぽーと豊洲 など）。12/30 豊洲の OUTSIDE THE BOX に、同じ日に閉まる平塚の店の階と問い合わせ先が付いていた → 館が違えば別の店"""
    m = re.search(r"(ららぽーと|イオンモール|イオン|アリオ|ルミネ|アトレ|ラゾーナ|ダイバーシティ|エスパル|パルコ).*$", k)
    return re.sub(r"店$", "", m[0]) if m else ""


def _sale_sumi(t):
    """「12/29まで…10％引き」のように、書いてある終わりの日をもう過ぎたか（年は、きょうにいちばん近い年とみる）"""
    L = re.findall(r"(\d{1,2})[/月](\d{1,2})日?(?:（.）)?まで", t)
    if not L: return False
    k = datetime.date.today(); m, d = map(int, L[-1])
    return min((datetime.date(y, m, d) for y in (k.year - 1, k.year, k.year + 1)), key=lambda z: abs((z - k).days)) < k


def shosai(n, d="", x=None):
    """12/5 【夜 開店 詳しく】の中身を店の名前で引く（無ければ空）"""
    global _SHOSAI
    import unicodedata
    if _SHOSAI is None:
        try:
            _SHOSAI = mclean_all(json.load(open(os.path.join(ROOT, "tools/kaiten/shosai.json"), encoding="utf-8"))["items"])
            # 12/17 夜の「不明」「未確認」は欄に出さない（中身の無い行は読む人に何も伝えない）
            _SHOSAI = {k: {f: v for f, v in x.items() if not (isinstance(v, str) and re.fullmatch(r"\s*(不明|未確認|未定|未発表|―|-)\s*", v))} for k, x in _SHOSAI.items() if isinstance(x, dict)}
            # 12/30 手で書いた中身の名前に大文字・かっこ・「・」が残っていると引けない事があった → 引く時と同じ形にそろえる
            _SHOSAI = {**{_na(k): v for k, v in _SHOSAI.items()}, **_SHOSAI}
            for _v in _SHOSAI.values():  # 1/2 「閉店セール 12/29まで」が終わった後も出ていた → 終わりの日を過ぎたセールは出さない
                if isinstance(_v.get("sale"), str) and _sale_sumi(_v["sale"]): _v["sale"] = ""
        except Exception:
            _SHOSAI = {}
    k = re.sub(r"[\s・　]", "", unicodedata.normalize("NFKC", n)).lower()
    k = re.sub(r"（.*?）|\(.*?\)", "", k)
    if k in _SHOSAI:
        return _SHOSAI[k]
    for a, b in _SHOSAI.items():
        if ((len(a) >= 6 and a in k) or (len(k) >= 6 and k in a)) and _onaji_mise(k, a, b, x) or (d and b.get("d") == d and a[:3] == k[:3] and __import__("difflib").SequenceMatcher(None, a, k).ratio() >= 0.85 and _kan(a) == _kan(k)):  # 12/18 同じ日の同じチェーンの別の店に中身が付いていた（関東 chocoZAP）→ 頭3字だけで決めない
            return b
    return {}




_LL = None


def machi_ll(p, pl2):
    """住所の頭の市区町村の真ん中（緯度・経度）。土地のページの表 assets/towns.json から"""
    global _LL
    if _LL is None:
        try: _LL = [(t["p"], t["n"], t["la"], t["lo"]) for t in json.load(open(os.path.join(ROOT, "links/assets/towns.json"), encoding="utf-8")) if t.get("la")]
        except Exception: _LL = []
    c = [t for t in _LL if t[0] == p and pl2 and pl2.startswith(t[1])]
    return max(c, key=lambda t: len(t[1])) if c else None


def chikai_mise(x, pool, plc, km=15):
    """これから開くお店を、市区町村の真ん中どうしの近い順に（12/27：小平市の店の下に、赤坂や芝浦の店を並べていた）"""
    a = machi_ll(x["p"], plc(x))
    if not a: return "", []
    out = []
    for y in pool:
        b = machi_ll(y["p"], plc(y)) if y is not x and y.get("k") != "close" and y["d"] >= TODAY.isoformat() and y["n"] != x["n"] else None
        if not b: continue
        r = math.hypot((a[2] - b[2]) * 111, (a[3] - b[3]) * 91)
        if r <= km: out.append((round(r / 3), y["d"], y["n"], y))
    return a[1], [t[3] for t in sorted(out, key=lambda t: t[:3])]


def quick_next(x, near):
    try:
        _bl, sb, _c, sc = same_time(x, SP)
    except Exception:
        sb, sc, _c = [], [], ""
    ok = {id(y) for y in SP}
    pick = [y for y in (sb + sc) if id(y) in ok and y["d"] >= TODAY.isoformat()][:3]
    # 12/22 夜：同じ市・区というだけで「近く」と呼び、府県の遠い店も足していた → 同じ建物か、市・区の名前で言う。市・区の店がある時は府県の店を混ぜない
    hd = "同じ建物で新しく開くお店" if pick and all(any(y is z for z in sb) for y in pick) else f'{(_c if pick else "") or x["p"]}で新しく開くお店'
    if len(pick) < 3 and "同じ建物" not in hd:
        _cn, _cm = chikai_mise(x, SP, lambda y: _plc(y)[0])
        _cm = [y for y in _cm if y not in pick][:3 - len(pick)]
        if _cm: pick += _cm; hd = f"{_cn}と近くの街で新しく開くお店"
    if pick: near = []
    for c, y in (near or []):
        if len(pick) >= 3: break
        if isinstance(c, str) and id(y) in ok and y not in pick and y["d"] >= TODAY.isoformat(): pick.append(y)
    pick = [y for y in pick if y["d"] >= TODAY.isoformat()]   # 12/17 夜 C-2：「近くで新しく開く」に、もう開いた 12/1・12/16 が混ざっていた → きょう以降だけ
    if not pick: return ""
    if any(y.get("k") == "close" for y in pick):   # 12/11 夜：閉店の店が並ぶのに見出しが「新しく開くお店」だった
        hd = hd.replace("で新しく開くお店", "のお店の開店・閉店")
    li = ""
    for y in pick:
        dy = datetime.date.fromisoformat(y["d"])
        li += (f'<li><a href="/kaiten/{slug(y)}" data-k="1店｜すぐ下 近くの新しいお店"><b>{dy.month}/{dy.day} {"閉店" if y["k"] == "close" else "開店"}</b>'
               f'<span>{E(y["n"])}</span></a></li>')
    n = sum(1 for y in SP if y["p"] == x["p"] and y.get("k") != "close" and y["d"] >= TODAY.isoformat())  # 12/15 夜：押した先（これから）と数をそろえる
    _c = _plc(x)[1]
    return (f'<section class="sp-nx" data-city="{E(_c)}"><h2>{E(hd)}</h2><ul>{li}</ul>'
            f'<a class="al" href="/kaiten?w=soon&amp;p={urllib.parse.quote(x["p"])}" data-k="1店｜すぐ下 府県の一覧">{E(x["p"])}のこれから開くお店をぜんぶ見る（{n}件） →</a>'
            + ('<a class="al" href="/hatsuuri" data-k="1店｜すぐ下 初売り">年末年始：関西の初売り・福袋2027 →</a>' if TODAY <= datetime.date(2027, 1, 7) else "")
            + '</section>')  # 12/11 machi.js（わたしの街 tn_machi）は本番の新しい土台で動いておらず、12/6 からある わたしの街（sora.js・tn_mine）と重なっていた → 外した

def store_page(x, shell, near):
    d = datetime.date.fromisoformat(x["d"])
    g, ic = genre(x)
    fz = x.get("fuzzy")
    verb = {"open": "オープン", "pop": "オープン（期間限定）", "close": "閉店"}[x["k"]] if not x.get("sub") else x["sub"] + "オープン"
    when = (fz if fz else wdate(d)) + " " + verb
    pl = (x.get("pl") or "").strip("・ ")
    m = re.search(r"([^・]{1,14}駅から徒歩\d+分)", pl)
    stn = m.group(1) if m else ""
    pl2 = re.sub(r"・?[^・]{1,14}駅から徒歩\d+分", "", pl).strip("・ ")
    PF = {"大阪": "大阪府", "京都": "京都府"}.get(x["p"], x["p"] + "県")
    pl2 = pl2[len(PF):] if pl2.startswith(PF) else pl2
    city = (re.match(r"(.{1,6}?[市区町村])", pl2) or [None, ""])[1] if pl2 else ""
    area = city if city.startswith(x["p"]) else PF + city
    q = urllib.parse.quote(re.sub(r"（.*?）|「|」", " ", x["n"]) + " " + (pl2 or x["p"]))
    # 12/17 夜【夜 HP見た】地図の行き先が違う店（OWNDAYS 下北沢＝閉店した旧店・Anker＝八重洲のミッドタウン・三軒茶屋＝駅の案内が混入）→ 番地まで分かる店は「住所（建物）＋店名」で、駅の案内・階・かっこは外す
    _ad = re.sub(r"[（(][^（）()]{0,30}[）)]", "", pl2 or "")
    _ad = re.sub(r"・?[^・]{0,20}(駅|線)[^・]{0,20}徒歩\d+分|・?[^・]{0,16}駅直結", "", _ad)
    _ad = re.sub(r"\s*(地下)?\d+階|\s*B?\d+F\b", "", _ad.split("・")[0].split("、")[0]).strip("・ 〜~")   # 「・」の後（駅・出口の案内）は地図の検索に入れない
    _mlab = "地図アプリで開く"
    if re.search(r"\d", _ad):   # 番地（2-4-7・前田17・五丁目）まで分かる → 住所で探す
        q = urllib.parse.quote(PF + _ad + " " + re.sub(r"（.*?）|「|」", " ", x["n"]).strip())
    elif re.fullmatch(r"(.{1,4}?[都道府県])?.{1,8}?[市区町村郡]", _ad or ""):   # 12/17 owner「かなり危ない」：市までしか分からない店は店名で探すと同じ名前の別の店へ行く → 市の地図だけ・ボタンにそう書く
        q = urllib.parse.quote(PF + _ad if not _ad.startswith(PF) else _ad); _mlab = "この辺りの地図（番地は未発表）"
    host = urllib.parse.urlparse(x["u"]).netloc.replace("www.", "")
    srcname = "PR TIMES（会社の発表）" if "prtimes" in host else ("ららぽーとの公式のお知らせ" if "mitsui-shopping-park" in host else host)
    lab = {"open": "開店", "pop": "期間限定", "close": "閉店"}[x["k"]]
    dl = fz or (f"{d.year}年" if d.year != TODAY.year else "") + f"{d.month}月{d.day}日"
    # 11/27 夜の検索の帳面：開店ページは「◯◯ いつ開店」で探されて出ている（12/1 開店の店が7日で379表示）→ 題をその問いの形に
    title = ((f"{x['n']}はいつ閉店？{dl}閉店｜{area}" if x["k"] == "close" else
              f"{x['n']}はいつ開店？{dl}{'オープン（期間限定）' if x['k'] == 'pop' else 'オープン'}｜{area}の場所{'・時間' if x.get('tm') else ''}"))[:70]  # 12/13 夜の Google調べ：時刻が無いのに題で「時間」をうたっていた
    # 11/30 開いた後は「いつ開店？」で探されない（「めちゃスパ ららぽーと堺」が7日で153回出てクリック0）→ 開いた店は 店名＋館名＋営業時間 の題に
    _mall = (re.search(r"（([^（）]{2,20})）", x.get("pl") or "") or [None, ""])[1]
    # 12/14 夜の UI/UX 調べ（OSAKA WHEEL）：落雷の休止からの営業再開を「いつ開店？」と新しい店のように出していた → 再開・改装は題でそう言う
    _re = "営業再開" if re.search(r"営業再開|運行再開|再開", x.get("pt") or "") else ("リニューアルオープン" if x.get("sub") == "リニューアル" else "")
    if _re and x["k"] == "open":
        title = f"{x['n']}はいつ{_re}？{dl}{_re}｜{area}の場所{'・時間' if x.get('tm') else ''}"[:70]; lab = _re
    if x["k"] != "close" and d <= TODAY:
        _mall = area if _mall and re.sub(r"\s", "", _mall).replace("アーバンドック", "") in re.sub(r"\s", "", x["n"]) else _mall  # 12/23 店名に施設の名前が入った店で「ゴンチャ ららぽーと門真（ららぽーと門真）」とくり返さない
        if " " in _mall and re.sub(r"\s", "", _mall.split(" ", 1)[1]) in re.sub(r"\s", "", x["n"]) or len(x["n"]) + len(_mall) > 62: _mall = area  # 12/31 「…プラザ（お台場 …プラザ」と、題がかっこの途中で切れていた
        title = f"{x['n']}（{_mall or area}）｜{dl}{_re or 'オープン'}・場所{'・営業時間' if x.get('tm') else ''}{'・期間限定' if x['k'] == 'pop' else ''}"
    while len(title) > 78 and "・" in title.rsplit("｜", 1)[-1]: title = title.rsplit("・", 1)[0]  # 12/31 「…オープ」と言葉の途中で切らない
    desc = (f"{x['n']}は{when}。{ptc(x) or x['pt'].rstrip('…')} 場所は{x['p']}{('・' + pl2) if pl2 else ''}。"
            f"{('営業時間は' + x['tm'].lstrip('は') + '。') if x.get('tm') else ''}公式の発表と地図へすぐ行けます。")[:150]
    rows = [("いつ", E(when)), ("場所", E(x["p"] + ("・" + pl2 if pl2 else "")))]
    if stn:
        rows.append(("駅から", E(stn)))
    if x.get("tm"):
        rows.append(("営業時間", E(x["tm"].lstrip("は"))))
    if x.get("end"):
        e = datetime.date.fromisoformat(x["end"]); rows.append(("いつまで", E(wdate(e) + ("（終わりました）" if e < TODAY else ""))))
    elif x.get("itsu"):
        rows.append(("いつまで", E(x["itsu"])))
    if g and g != "その他":   # 12/11「その他」だけの行は何も伝えない
        rows.append(("ジャンル", E(hyouji(g, x["n"]))))
    # 12/5 【夜 開店 詳しく】（kanri/yoru/kaiten_shosai.py）：オープン記念・駐車場・チラシ・営業時間を名前で付ける
    _sh = shosai(x["n"], x.get("d", ""), x)
    # 12/23 館に入るのに整理券がいる日がある所（館の公式の案内）。1店ずつ書かず、場所の階から全部の店に足す
    if x["k"] != "close" and re.search(r"(?:ルクア ?サウス|LUCUA SOUTH) ?1[0-3](?:F|階)", unicodedata.normalize("NFKC", x.get("pl") or "")):
        _sh = {**_sh, "qa": [*_sh.get("qa", []), ["入るのに整理券はいる？", "日によっていります。10〜13階のキャラクターの階は、混む日に入場の整理券を配ります。その日の朝8時から、ルクア大阪の公式ページで先着順です。店ごとの整理券がいる日もあり、一度出ると原則また入れません。行く前に、公式の「入場に関するご案内」で日ごとの表を見てください。"]]}
    if _sh.get("tm") and not x.get("tm"):
        rows.insert(-1, ("営業時間", E(_sh["tm"])))
    # 12/23 館の公式のお知らせと案内から（kanri/kakunin/lala.py）：何階・扱う品・閉店セール・閉店後の問い合わせ先。閉まる店のページが日付と住所だけだった
    for _f, _lab in (("kai", "館の中の場所"), ("atsukai", "扱う品"), ("sale", "閉店セール"), ("ato", "閉店後の問い合わせ")):
        if _sh.get(_f) and (_f not in ("sale", "ato") or x["k"] == "close"): rows.append((_lab, E(_sh[_f])))
    if _sh.get("perk"):
        _pk, _jk = perk_split(_sh["perk"])
        rows.append(("オープン記念", E(_pk)))
        if _jk:  # 12/17 欄分け：先着・なくなり次第・1人1回などの条件は別の行に（読む人が「もらえるか」をすぐ分かる）
            rows.append(("記念の条件", E(_jk)))
    if _sh.get("park") and "記載なし" not in _sh["park"]:
        rows.append(("駐車場", E(_sh["park"] + ("台" if _sh["park"][-1:].isdigit() else ""))))  # 12/22 「あり」が「あり台」と出る所だった → 数字だけの時に台を付ける
    if _sh.get("flyer"):
        rows.append(("チラシ", f'<a href="{E(_sh["flyer"])}" target="_blank" rel="noopener" data-k="1店｜チラシ">オープンのチラシを見る ↗</a>'))
    if _sh.get("job"):  # 12/5 夜が公式の求人ページを確かめた店だけ（【夜 外 見本】・【夜 開店 詳しく】9つ目）
        rows.append(("求人", f'<a href="{E(_sh["job"])}" target="_blank" rel="noopener" data-k="1店｜求人">このお店のスタッフ募集（公式） ↗</a>'))
    rows.append(("元の発表", f'<a href="{E(x["u"])}" target="_blank" rel="noopener" data-k="1店｜公式の発表">{E(srcname)} ↗</a>'))
    chk = datetime.date.fromisoformat(x.get("checked") or x.get("added") or TODAY.isoformat())
    body = (f'<nav class="sp-bc" aria-label="現在地"><a href="/kaiten">関西の開店・閉店ニュース</a> › <a href="/kaiten?p={urllib.parse.quote(x["p"])}">{E(x["p"])}</a> › {E(x["n"])}</nav>'
            f'<div class="sp-hero"><div class="dc cmb" style="--pc:{PCM.get(x["p"], "#8a8f98")}"><div class="ib"><svg viewBox="0 0 24 24">{ICON[ic]}</svg><span class="lb">{LBL.get(g, "SHOP")}</span></div></div>'
            f'<div><div class="tp"><span class="gn">{svg(ic)}{"" if g == "その他" else E(g)}</span><span class="tag {x["k"]}">{E(x.get("sub") or lab)}</span>'
            + (f'<span class="hs">{E(hatsu(x))}</span>' if hatsu(x) else "") + f'</div><h1>{E(x["n"])}</h1></div></div>'
            f'<div class="sp-when" data-d="{x["d"]}" data-k="{x["k"]}"><b>{E(fz or f"{d.month}/{d.day}")}<small>{"" if fz else "（" + JWD[d.weekday()] + "）"}{E(verb)}</small></b><span class="cd" id="cd"></span></div>'
            + sp_fig(x) +
            (f'<p class="sp-pt">{E(ptc(x))}</p>' if ptc(x) else "") +
            '<dl class="sp-dl">' + "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in rows) + "</dl>"
            '<div class="sp-btn">'
            f'<a class="p" href="{E(x["u"])}" target="_blank" rel="noopener" data-k="1店｜公式の発表ボタン">公式の発表を見る ↗</a>'
            f'<a class="s" href="https://www.google.com/maps/search/?api=1&amp;query={q}" target="_blank" rel="noopener" data-k="1店｜地図アプリ">{_mlab}</a>'
            '<button type="button" class="s" id="sh" data-k="1店｜送る">LINEなどで送る</button></div>'
            f'<div class="sp-map"><iframe loading="lazy" title="{E(x["n"])}の地図" src="https://maps.google.com/maps?q={q}&amp;z=16&amp;output=embed" referrerpolicy="no-referrer-when-downgrade"></iframe></div>'
            f'<p class="sp-chk">日付・場所・時間は、{E(srcname)}をもとに {chk.year}年{chk.month}月{chk.day}日に確かめました。変わることがあるので、出かける前に公式の発表をご確認ください。</p>')
    body = body.replace('<div class="sp-map">', (afi_links(x) if x.get("k") == "close" else "") + quick_next(x, near) + '<div class="sp-map">', 1)
    # 12/4 そのお店だけの中身（見出しごとに）：どんなお店？・行き方・同じ建物・近くで同じ時期に開くお店・この街の数字
    stn = stations(x)
    itx, has_og = intro_html(x, g, dl, srcname, stn)
    if itx.count("。") >= 2:
        body += f'<section class="sp-sec"><h2>{E(x["n"])}はどんなお店？</h2><p class="sp-pt">{E(itx)}</p></section>'
    else:  # 12/11 1文だけ（上の欄と同じ中身）の時は見出しを立てない
        body += f'<section class="sp-sec"><p class="sp-pt">{E(itx)}</p></section>'
    # 12/23 その店だけの「行く前に知りたい事」（shosai の qa＝[[質問, 答え], …]。公式の発表で確かめた物だけ）
    if _sh.get("qa"):
        body += '<section class="sp-sec"><h2>行く前に知りたい事</h2><dl class="sp-dl">' + "".join(f"<dt>{E(a)}</dt><dd>{E(b)}</dd>" for a, b in _sh["qa"]) + "</dl></section>"
    vk, vl = venue(x)
    if stn:
        rr = ([("建物", E(vl))] if vl else []) + ([("住所", E(x["p"] + "・" + pl2))] if pl2 else []) + [("駅から", E(f"{a} {b}")) for a, b in stn]
        body += ('<section class="sp-sec"><h2>行き方</h2><dl class="sp-dl">' + "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in rr) + "</dl>"
                 + (f'<p class="sp-chk">駅からの道のりは{E(srcname)}の発表に書いてある物です。</p>' if stn else "") + "</section>")
    bl, sb, cty, sc = same_time(x, SP)
    shown = set()
    if sb or sc:
        body += '<section class="sp-sec"><h2>' + E('同じ建物で同じ時期に開くお店' if sb and not sc else ('同じ建物・' if sb else '') + cty + 'で同じ時期に開くお店') + '</h2>'
        lead = []
        if sb: lead.append(f"{bl or '同じ住所の建物'}では、このお店の前後30日に、ほかに{len(sb)}店が開きます（開きました）。")
        if sc: lead.append(f"{cty}では、同じ時期にほかに{len(sc)}店。")
        body += f'<p class="sp-chk">{E("".join(lead))}関西の開店・閉店ニュースの記録（各社の公式の発表）から数えています。</p>'
        # 12/11 ほかの店のカード（1店あたり全文）を最大13枚付けていた＝そのページだけの字が13％（中央241字／全体1,627字）で、どのページも似て見える。
        # Google は表紙まで「読んだが登録しない」。ほかの店は 名前と日だけの短いリンクにする（行き先は同じ）。
        _qn = {id(y) for y in (sb + sc)[:3]}  # 上の「近くで新しく開くお店」に出した3店は、ここでくり返さない
        _ys = [y for y in (sb[:6] + sc[:6]) if id(y) not in _qn][:5]
        if _ys:  # 12/17 PC の目視：上に出した3店を除くと空になり、見出しの下に空の一覧が出ていた
            body += '<ul class="sp-ls">'
            for y in _ys:
                dy = datetime.date.fromisoformat(y["d"]); shown.add(id(y))
                body += f'<li><a href="/kaiten/{slug(y)}" data-k="1店｜同じ建物・近く">{dy.month}/{dy.day} {E(y["n"])}{('<span class="nw">（閉店）</span>' if y.get("k") == "close" else '<span class="nw">（開いた）</span>') if dy < TODAY else ""}</a></li>'
            body += "</ul>"
        body += "</section>"
    mk, mu, mn = machi_nums(pl2)
    if mn:
        # 12/17 PC の目視：どの1店ページにも同じ「この街の数字」（地価・人口）の文が入り、ジムにまで出ていた＝同じ文の山 → 数字の文は外し、相場への1行だけ
        body += f'<p class="sp-more"><a href="{mu}" data-k="1店｜この街の数字">{E(mk)}の家と土地の相場を見る →</a></p>'
    # 12/11 外した：body += shop_links(x)。店の名前をそのまま楽天・Yahoo で検索する広告リンクが317枚すべてに付いていた（例「伊藤潤二 POP UP STORE 残叫 守口」で検索）＝
    # 役に立たない・広告だけのページの山に見える元。売上も0（afi.py）。戻す時は「その店の品が本当に通販にある店だけ」にする。
    body += __import__('kan').link_of(x, items, TODAY)  # 12/23 館のまとめへ
    body += __import__('kouji').link_of(pl2, TODAY)  # 12/25 同じ市・区の工事へ
    if x.get("k") != "close": body += afi_links(x)   # 12/16 決めた語の表の店だけ戻す（12/31 閉まる店は、公式のボタンのすぐ下に出す。下の方に置いていて、だれにも押されなかった）
    near = [c for c, y in near if id(y) not in shown][:5] if near and isinstance(near[0], tuple) else near
    near = None  # 12/11 府県のほかの店のカード5枚はやめた（上の「近くで新しく開くお店」と一覧へのリンクで足りる・同じ文の山を減らす）
    pk = {"大阪": "osaka", "京都": "kyoto", "兵庫": "hyogo", "奈良": "nara", "滋賀": "shiga", "和歌山": "wakayama"}.get(x["p"])
    if pk:  # 下の「あわせて見る」は一覧と同じ物がそのまま付くので、ここは府県のおでかけへの1本だけ
        body += f'<p class="sp-more"><a href="/odekake-{pk}" data-k="1店｜府県のおでかけ">{E(x["p"])}のおでかけ先も見る →</a></p>'
    if not mn:
        body += machi_link(pl2)
    # 12/5 お店の方への窓口（地域サイトは開店・PR記事で1本1万〜33万円＝お店は載せたい。まずは無料で受けて実績を作る）
    body += ('<section class="sp-sec"><h2>このお店の方へ</h2><p class="sp-chk">写真・オープン記念の特典・チラシを載せたい時や、日付・場所の訂正は、'
             'お問い合わせからお送りください（無料で載せます）。</p><p class="sp-more"><a href="/contact" data-k="1店｜お店の方へ">お問い合わせへ →</a></p></section>')
    url = BASE + "kaiten/" + slug(x)
    ldj = [{"@context": "https://schema.org", "@type": "NewsArticle", "headline": title[:110], "description": desc,
            "datePublished": _pubd(x.get("added") or x["d"]) + "T07:00:00+09:00", "dateModified": _pubd(x.get("checked") or x.get("added") or x["d"]) + "T07:00:00+09:00",
            "mainEntityOfPage": url, "author": {"@type": "Organization", "name": "TOWN NOTE"}, "publisher": {"@type": "Organization", "name": "TOWN NOTE"},
            "about": {"@type": "Place", "name": x["n"], "address": {"@type": "PostalAddress", "addressRegion": {"大阪": "大阪府", "京都": "京都府"}.get(x["p"], x["p"] + "県"), "streetAddress": pl2[:80]}}},
           {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
               {"@type": "ListItem", "position": 1, "name": "関西の開店・閉店ニュース", "item": BASE + "kaiten"},
               {"@type": "ListItem", "position": 2, "name": x["n"], "item": url}]}]
    # 12/4 よくある問い（ページに書いてある事実だけ：日・場所・駅・時間・いつまで）
    qa = [(f"{x['n']}の{'閉店' if x['k'] == 'close' else 'オープン'}日はいつですか？", f"{when}です（{srcname}の発表による）。"),
          (f"{x['n']}の場所はどこですか？", x["p"] + ("・" + pl2 if pl2 else "") + "です。")]
    if stn: qa.append((f"{x['n']}の最寄り駅は？", "・".join(f"{a}から{b}" for a, b in stn) + "です（発表による）。"))
    if x.get("tm"): qa.append((f"{x['n']}の営業時間は？", x["tm"].lstrip("は") + "です（発表による）。"))
    if x.get("end"): qa.append((f"{x['n']}はいつまでですか？", wdate(datetime.date.fromisoformat(x["end"])) + "までの期間限定です。"))
    # 12/5 行く前の質問（【夜 開店 詳しく】の駐車場・オープン記念。表に出している物だけ）
    if _sh.get("park") and "記載なし" not in _sh["park"]:  # 12/22 「専用なし」の店が「あります（専用なし台）」と出ていた
        _pk = _sh["park"]; _na = re.match(r"なし|無(?!料)|(?:専用|駐車|駐輪)[^、。（(]*なし", _pk); _yo = re.sub(r"^[^、（(]*[、（(]?|[）)]$", "", _pk) if _na else ""
        qa.append((f"{x['n']}に駐車場はありますか？", (("お店専用の駐車場はありません" + (f"（{_yo}）" if _yo else "")) if _na else "あります" if re.fullmatch(r"(?:駐車場)?あり", _pk) else "あります（" + _pk + ("台" if _pk[-1:].isdigit() else "") + "）") + "。公式の発表によります。"))
    if x["k"] == "close" and _sh.get("sale"): qa.append((f"{x['n']}の閉店セールは？", _sh["sale"].rstrip("。") + "（公式の発表による。品切れや終わる日は店でご確認ください）。"))
    if x["k"] == "close" and _sh.get("ato"): qa.append((f"{x['n']}が閉まった後の問い合わせ先は？", _sh["ato"] + "です。"))
    if _sh.get("perk"): qa.append((f"{x['n']}のオープン記念は？", _sh["perk"].rstrip("。") + "（公式の発表による。数や条件は公式でご確認ください）。"))
    qa += [(f"{x['n']}：{a}", b) for a, b in _sh.get("qa", [])]
    ldj.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]})
    thin = (not fz and (TODAY - d).days > 45 and not has_og and not stn and not sb and not sc and not ptc(x))
    t = shell
    t = re.sub(r"<title>.*?</title>", f"<title>{E(title)}</title>", t, count=1)
    for prop in ('<meta name="description" content="', '<meta property="og:description" content="'):
        t = re.sub("(" + re.escape(prop) + ')[^"]*', lambda m: m.group(1) + E(desc), t, count=1)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(x["n"] + "｜" + when), t, count=1)
    t = t.replace(f'"{BASE}kaiten"', f'"{url}"')
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', "", t, flags=re.S)
    if thin:  # 12/4 開いてから45日より前で、発表の紹介文も駅も同じ時期のお店も無い＝型だけのページ → 検索に出さない（tools/seo/usuku.py と同じ印）
        t = t.replace("</head>", '<meta name="robots" content="noindex,follow">' + "</head>", 1)
    t = t.replace("</head>", SCSS + "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in ldj) + "</head>", 1)
    a = t.index('<div class="head">'); b = t.index('</main>') + len('</main>')
    t = t[:a] + body + t[b:]
    t = re.sub(r'<p class="note">.*?</p>', "", t, count=1, flags=re.S)
    t = re.sub(r'<nav class="also".*?</nav>', "", t, count=1, flags=re.S)
    t = t.replace('<a class="back" href="/odekake">関西おでかけリストを見る</a>', '<a class="back" href="/kaiten" onclick="try{var r=new URL(document.referrer);if(r.origin===location.origin&amp;&amp;r.pathname===&quot;/kaiten&quot;&amp;&amp;history.length&gt;1){history.back();return false}}catch(e){}">関西の開店・閉店ニュースへ戻る</a>', 1)
    j0 = t.index('<script>(function(){var O'); j1 = t.index("</script>", j0) + len("</script>")
    SJS = ('<script>(function(){var O=false;try{O=localStorage.getItem("usagi_owner")==="1";}catch(e){}'
           'function c(k){if(O)return;try{var b=JSON.stringify({k:k});if(!(navigator.sendBeacon&&navigator.sendBeacon("/c",b)))fetch("/c",{method:"POST",body:b,keepalive:true});}catch(e){}}'
           'c("表示：開店・閉店の1店"+(document.referrer&&!/townnote\\.(pages|app)/.test(document.referrer)?"（外から）":""));'
           'document.addEventListener("click",function(e){var a=e.target.closest?e.target.closest("[data-k]"):null;if(a)c("クリック："+a.getAttribute("data-k"));});'
           'var N=new Date();N=new Date(N.getTime()+(N.getTimezoneOffset()+540)*6e4);var T=N.getFullYear()+"-"+("0"+(N.getMonth()+1)).slice(-2)+"-"+("0"+N.getDate()).slice(-2);'
           'var w=document.querySelector(".sp-when"),n=Math.round((new Date(w.dataset.d+"T00:00:00")-new Date(T+"T00:00:00"))/864e5),cd=document.getElementById("cd");'
           'cd.textContent=n>0?"あと"+n+"日":n===0?"きょう":(w.dataset.k==="close"?"閉店しました":"オープンから"+(-n)+"日");if(n<=0)cd.className="cd done";'
           'document.getElementById("sh").onclick=function(){var t=document.querySelector("h1").textContent+"（"+w.querySelector("b").textContent+"）",u=location.href.split("#")[0];'
           'if(navigator.share){navigator.share({title:t,text:t,url:u}).catch(function(){})}else{window.open("https://line.me/R/share?text="+encodeURIComponent(t+" "+u),"_blank","noopener")}};'
           '[].forEach.call(document.querySelectorAll(".sp-sec .it"),function(x){var l=x.querySelector(".left");if(!l)return;var m=Math.round((new Date(x.dataset.d+"T00:00:00")-new Date(T+"T00:00:00"))/864e5);l.textContent=m===0?"きょう":m>0?"あと"+m+"日":"オープンから"+(-m)+"日";l.className="cdn left"+(m>=0&&m<=7?" hot":"")});'
           '})();</script>')
    t = t[:j0] + SJS + t[j1:]
    t = re.sub(r'((?:src|href)=")(?![a-z]+:|/|#)', r'\1/', t)  # 1つ下の階層なので、部品（assets/・logo.png）は根っこから読む
    assert "kbar" not in t[t.index("<body"):], "一覧の部品が残っている"
    return t


SP = [x for x in items if not is_chain(x) and (TODAY - datetime.date.fromisoformat(x["d"])).days <= 120]
SPD = os.environ.get("KAITEN_SP_DIR") or os.path.join(ROOT, "links", "kaiten")
os.makedirs(SPD, exist_ok=True)
for f in os.listdir(SPD):  # 一覧から外れたお店の古いページは消す（同じ印は同じ中身で作り直す）
    if f.endswith(".html"):
        os.remove(os.path.join(SPD, f))
# 12/17 22時 同じ店の2行をまとめると、落とした行の1店ページのアドレス（投稿・検索から来る）が消えていた（みつぼしや 20261223-a01b02）。
# → 落とした行のアドレスには、残した行のページへ案内するだけの小さなページを置く（noindex・canonical は残した方）。
def moved_pages(spd, kept):
    n = 0
    for x in _DROPPED:
        try:
            k = next((y for y in kept if y["n"] == x.get("_to")), None) or next((y for y in kept if y.get("d") == x.get("d") and (y.get("u") == x.get("u") or (len(re.sub(r"\s", "", y["n"])) >= 4 and re.sub(r"\s", "", y["n"]) in re.sub(r"\s", "", x.get("pt", "") + x.get("n", ""))))), None)
            if not k or slug(k) == slug(x): continue
            to = "/kaiten/" + slug(k); nm = html.escape(k["n"])
            open(os.path.join(spd, slug(x) + ".html"), "w", encoding="utf-8").write(
                f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{nm}｜TOWN NOTE</title>'
                f'<meta name="robots" content="noindex"><link rel="canonical" href="https://kansai.townnote.app{to}"><meta http-equiv="refresh" content="0;url={to}"></head>'
                f'<body data-moved="1" style="font-family:sans-serif;padding:24px"><p>このお店のページは <a href="{to}">{nm}</a> にまとめました。</p></body></html>')
            n += 1
        except Exception:
            pass
    return n


SHELL = open(os.environ.get("KAITEN_OUT") or os.path.join(ROOT, "links", "kaiten.html"), encoding="utf-8").read()
made = []
noidx = []  # 12/4 検索に出さない1店（サイトマップに入れない）
for x in SP:
    nb = [y for y in live if y is not x and y["p"] == x["p"] and not is_chain(y) and bucket(y) in ("soon", "done") and not (y["d"] == x["d"] and re.sub(r"\s", "", y["n"])[:3] == re.sub(r"\s", "", x["n"])[:3])]
    nb.sort(key=lambda y: (bucket(y) != "soon", abs((datetime.date.fromisoformat(y["d"]) - datetime.date.fromisoformat(x["d"])).days)))
    near = [(card(y), y) for y in nb[:12]]
    out = os.path.join(os.environ.get("KAITEN_SP_DIR") or os.path.join(ROOT, "links", "kaiten"), slug(x) + ".html")
    _pg = store_page(x, SHELL, near)
    open(out, "w", encoding="utf-8").write(_pg)
    if 'name="robots" content="noindex' in _pg[:_pg.index("</head>")]:
        noidx.append(slug(x))
    else:
        made.append(slug(x))
print("まとめた店の前のアドレス（案内だけ）", moved_pages(SPD, SP))
import kan as _kan  # 12/23 館ごとの開店・閉店まとめ
made += (_km := _kan.pages(items, TODAY, SPD, slug, shosai, E, BASE, afi_brand)); print("館のまとめ", _km)
import kouji as _kouji  # 12/25 あの工事、何ができる？（役所の公開書類・kouji.json）
made += (_kj := _kouji.pages(TODAY, SPD, E, BASE, ICON, machi_nums)); print("あの工事", _kj)
for sm in ("sitemap.xml", "sitemap-all.xml"):
    p = os.path.join(ROOT, "links", sm)
    if os.path.exists(p):
        t0 = t = open(p, encoding="utf-8").read()
        t = re.sub(r"<url><loc>" + re.escape(BASE) + r"kaiten/([0-9a-z-]+)</loc>.*?</url>\n?", lambda m: m.group(0) if m.group(1) in made else "", t)
        add = "".join(f"<url><loc>{BASE}kaiten/{m}</loc><lastmod>{TODAY}</lastmod></url>\n" for m in made if f"{BASE}kaiten/{m}<" not in t)
        t = t.replace("</urlset>", add + "</urlset>", 1)
        if t != t0:
            open(p, "w", encoding="utf-8").write(t)
print("kaiten 1店のページ", len(made) + len(noidx), "（うち検索に出さない", len(noidx), "）")
