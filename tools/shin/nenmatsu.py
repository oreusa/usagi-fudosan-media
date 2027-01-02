"""11/27 年末年始の2枚（/hatsuuri 初売り・福袋、/nenmatsu ごみ・役所）。関西 tools/shin/lists.py・関東 scripts/shin_kanto_lists.py から同じ形で呼ぶ。
元のデータは夜が公式から集めた行（関西 tools/nenmatsu/*.tsv・関東 data/nenmatsu/*.tsv。もとは project-files kanri/nenmatsu）。
「未確認」「不明」「未照合」「要確認」の区切りは書かず、全部消えた欄は「公式で確認」（カードの公式リンクへ）。"""
import datetime, hashlib, json, os, re, runpy

# 12/11 夜（owner「また穴あったのか・全て無くせ」）：夜や集める機械の中のメモ（不明・未確認・要確認…）がお客さんのページに約300か所出ていた → 読み込んだ所で必ず落とす
_MEMO = re.compile(r"未確認|要確認|未照合|不明|確認中|発表なし|ではなく|と区別|同時予定|通常案内")


def yoru_densha(tpath):
    """大晦日の夜の電車（初詣の一覧と同じ表）。list.js が「朝まで動く電車・動かない電車」の行に分けて出す"""
    f = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hatsu_chips.py"))["shuya"]
    return f(os.path.join(os.path.dirname(tpath), "../hatsumode/shuya.tsv"))


def mclean(v):
    if isinstance(v, str) and not v.startswith("http"): v = re.sub(r"[\U0001F000-\U0001FAFF\ufe0f\x00-\x08\x0b\x0c\x0e-\x1f]", "", v)   # 12/12 絵文字（📢）は落とす
    if isinstance(v, str) and not v.startswith("http"): v = re.sub(r"[（(][^）)]{0,30}(?:公式追補|追補|夜の|月の|確認済|照合)[^）)]{0,30}[）)]", "", v)   # 12/15 夜の書き手メモのかっこ（「そごう千葉店（全館営業の公式追補）」）は落とす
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
        _cl = [c for c in re.split(r"、", sent.rstrip("。")) if not re.search(r"(?:[はがも]\s*)?(?:不明|未確認|要確認|未照合|確認中)\s*(?:[（(][^）)]*[）)])?\s*$", c)]   # 12/15 夜の UI/UX：「受取時刻・残枠未確認」が「受取時刻」だけ残った → 未確認で終わる区切りは丸ごと落とす   # 12/12「混雑の時間帯・駐車場は不明」は 丸ごと落とす（前は「混雑の時間帯」だけ残った）
        keep = [s for c in _cl for s in re.split(r"[・／]", c) if s.strip() and not _MEMO.search(s)]
        if keep: out.append(sep.join(keep) + ("。" if sent.endswith("。") else ""))
    return re.sub(r"・{2,}", "・", "".join(out)).strip(" ・、")
def mclean_all(o):
    if isinstance(o, dict): return {k: (mclean_all(x) if k not in ("u", "n", "id", "img", "src") else x) for k, x in o.items()}
    if isinstance(o, list): return [mclean_all(x) for x in o]
    return mclean(o)
NG = re.compile(r"未確認|不明|未照合|要確認|確認中|断定|リンク先|を使用|ではなく|通常案内")
RAKUTEN_XMAS = "https://hb.afl.rakuten.co.jp/hgc/58b50f43.00cd84ff.58b50f44.4872e82d/?pc=https%3A%2F%2Fsearch.rakuten.co.jp%2Fsearch%2Fmall%2F%25E3%2582%25AF%25E3%2583%25AA%25E3%2582%25B9%25E3%2583%259E%25E3%2582%25B9%2520%25E3%2582%25AE%25E3%2583%2595%25E3%2583%2588%2F"
RAKUTEN_SAMUI = "https://hb.afl.rakuten.co.jp/hgc/58b50f43.00cd84ff.58b50f44.4872e82d/?pc=https%3A%2F%2Fsearch.rakuten.co.jp%2Fsearch%2Fmall%2F%25E3%2582%25AB%25E3%2582%25A4%25E3%2583%25AD%2B%25E6%2589%258B%25E8%25A2%258B%2B%25E9%2598%25B2%25E5%25AF%2592%2F"
RAKUTEN = "https://hb.afl.rakuten.co.jp/hgc/58b50f43.00cd84ff.58b50f44.4872e82d/?pc=https%3A%2F%2Fsearch.rakuten.co.jp%2Fsearch%2Fmall%2F%25E7%25A6%258F%25E8%25A2%258B%25202027%2F"


def clean(v):
    out, cut = [], False
    for s in re.split(r"。", (v or "").strip()):
        s = s.strip()
        if not s: continue
        if NG.search(s):
            cut = True
            cs = [c for c in re.split(r"、", s) if c.strip() and not NG.search(c)]
            if cs: out.append("、".join(cs))
        else: out.append(s)
    t = "。".join(out)
    _k = t.count("（") + t.count("(") - t.count("）") - t.count(")")
    if _k > 0: t += "）" * _k   # 12/16 変さがし：「（浅草梅園の福袋に限る。…残数不明）」の後ろの文を落とすと「）」も消えて片割れが残った
    if not t: return "公式で確認"
    return t + ("（ほかは公式で確認）" if cut else "")


def _owari(t, tj=None):
    """12/26 変さがし：福袋の予約の締め切りが過ぎても「締切 12/20」「11/27〜12/21に店頭予約」のまま（両サイト57行）で、まだ申し込めると読めた。
    過ぎた日のすぐ後ろに「（終わりました）」を付ける。日が変わるたびに作り直すので、手で直さなくてよい。"""
    tj = tj or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    def f(m):
        if "終わ" in t[m.end():m.end() + 8]: return m.group(0)
        mo, d = int(m.group("m") or m.group("m2")), int(m.group("d") or m.group("d2"))
        try: dd = datetime.date(tj.year + (1 if tj.month >= 10 and mo <= 9 else -1 if tj.month <= 3 and mo >= 10 else 0), mo, d)  # 年末に見る「6/30まで」の券は来年
        except ValueError: return m.group(0)
        return m.group(0) + ("（終わりました）" if dd < tj else "")
    ji = r"(?:\s*(?:（.）|\(.\)))?(?:\s*\d{1,2}(?::\d\d|時(?:\d+分)?))?"
    return re.sub(rf"(?:締切|締め切り|[〜～])\s*(?P<m>\d{{1,2}})/(?P<d>\d{{1,2}})(?![\d/]){ji}(?:\s*(?:まで|締切|締め切り))?"
                  rf"|(?<![\d/〜～])(?P<m2>\d{{1,2}})/(?P<d2>\d{{1,2}})(?![\d/]){ji}\s*(?:まで(?!に?(?:発送|お?届))|締切|締め切り)", f, t)


# 12/24 夜の知らせ：カプリチョーザの福袋の欄に「館全体・福袋ではない」と出ていた（会社は福袋を売る）。同じ種類の作り手の覚え書きが約150店に残っていた
#   → お客に見せる直前に落とす。元の表の言葉は、上の「年始営業か初売りか」の見分けに使うので消さない
_OBOE = re.compile(r"(?:施設|館|百貨店|全館|店舗)全体(?:の[^、。]*)?(?:で(?:は)?な[いく]|とは別|と.*分ける)|全館ではな|(?:福袋|時間|時刻|条件)ではない|記載な[しく]|確認でき(?:ず|な)|未照合|索引|直接open|既存の|テナント(?:は別|単店)|併設店は別|個店(?:別|の|$)|サロンの(?:案内|営業)|当店は例外"
                   # 12/26 Bing に出す前に全部読んだ：「当該店は営業例外なし」「福袋の案内なし」「初売り企画の告知なし」など調べた人の言葉が71か所
                   r"|共通案内|(?:近畿圏|首都圏)の公式案内|例外なし|告知なし|告知に時刻なし|特別案内なし|福袋の案内なし|未記載|変更記載|取り置き保証|個別表参照")
def okyaku(v):
    if isinstance(v, str): v = v.replace("当該店の", "この店の").replace("当該店", "この店の").replace("当該売場", "この売場")
    if not isinstance(v, str) or not (_OBOE.search(v) or "個店" in v): return v
    v = v.replace("年始は個店の時間・休業例外あり", "年始は店ごとに違う").replace("1/3個店の例外は別案内", "1/3は一部の店が違う")
    v = re.sub(r"（([^（）]*)）", lambda m: "" if _OBOE.search(m.group(1)) else m.group(0), v)
    out = []
    for s in v.split("。"):
        c = [x for x in s.split("、") if x.strip() and not _OBOE.search(x)]
        if c: out.append("、".join(c))
    t = "。".join(out).replace("個店の例外あり", "一部の店は別").replace("個店例外あり", "一部の店は別").replace("個店例外", "一部の店は別").replace("個店", "店")
    return t.strip(" 、。・") or "公式で確認"


def _rows(path, region):
    if not os.path.exists(path): return []
    rr = [[mclean(c) for c in l.rstrip("\n").split("\t")] for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")]
    # 12/6 見た目の総点検：クリスマスに同じ催し（京都駅ビルのサンタ）が2行あり「ほかの催し」に2回並んだ・同じ id のページになる → 同じ府県・同じ名前は先の1行だけ
    seen, out = set(), []
    for r in rr:
        if len(r) < 8 or r[0] != region: continue
        k = (r[1], re.sub(r"\s", "", r[2]))
        if k in seen: continue
        seen.add(k); out.append(r)
    return out


def _pf(x): return re.sub(r"(都|府|県)$", "", x)


def toshiake(): return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date() >= datetime.date(2027, 1, 1)  # 1/1 年が明けたら「12/31は何時まで」は終わった話＝出さない


HATSU_SUE = datetime.date(2027, 1, 8)  # 1/1 この日から初売りのページは「終わりました」に変わる（katachi.py の HATSU_SUE と同じ日）
SUE = {"cake": "2026-12-26", "christmas": "2026-12-26", "toshikoshi": "2027-01-01", "hatsumode": "2027-01-20"}  # この日から題に「終わりました」（katachi.py の SUE と同じ日）
def sumi(name): return (datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))) - datetime.timedelta(hours=6)).date().isoformat() >= SUE[name]
def sue(name, t): return re.sub(r"｜", "（終わりました）｜", t, count=1) if sumi(name) else t


def hatsu_sumi(): return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date() >= HATSU_SUE


def hatsuuri(path, region):
    its, _ake1 = [], toshiake()
    for _r in _rows(path, region):
        _, pf, n, ganjitsu, hatsu, fuku, close, urls = _r[:8]
        us = urls.split()
        it = {"t": n, "p": _pf(pf), "a": pf, "k": "uri", "u": us[0] if us else "", "ub": "公式の案内を見る", "id": hashlib.sha1(n.encode()).hexdigest()[:6],
              "rows": [["元日・1/2", clean(ganjitsu)], ["初売り", clean(hatsu)], ["福袋", clean(fuku)], ["閉店時刻", clean(close)]],
              "d": "元日〜初売り", "mq": f"{n} {pf}"}
        if _ake1: it["rows"].pop()  # 閉店時刻＝12/31 の話
        if clean(fuku).startswith("あり"): it["bg"] = "福袋あり"
        # 12/1 owner「初売り福袋も見やすいページに」：一覧の1行目は「初売りはいつ・何時から」を先に短く、元日・1/2 は「休み」か「営業」だけ。
        # 下の小さな行の「元日〜初売り」（全部同じ）は出さず、福袋が分かる店だけ「福袋 …」。分からない店は一番下へまとめる。
        # 12/17 PC の目視：そごう千葉「初売り 12/31は全館10:00〜19:00」＝大晦日の時間を初売りとして出していた → 12/2x・12/3x で始まる欄は初売りに出さない
        if re.match(r"\s*12/[23]\d", clean(hatsu)): hatsu = "未確認"; it["rows"][1][1] = "公式で確認"  # 12/17 夜 C-3：一覧の欄にも大晦日の時間が残っていた
        # 12/19 夜の使いにくい（17:30）：伊勢丹浦和「福袋の対象商品は1/2正午から受け取り」・滋賀竜王「ACEは12/5〜24予約」を初売りの日として出していた
        #   → 初売りの欄が予約・受け取り・引き換え・一部の店の話なら、館の初売りの日ではない：初売りは「公式で確認」、その文は福袋の欄へ（時間順にも入れない）
        if not re.match(r"\s*\d{1,2}/\d", clean(hatsu)) and (re.search(r"予約|受け?取|引き?換", clean(hatsu)) or re.match(r"\s*[A-Za-z]{2,}\s*は", clean(hatsu))):  # 日付で始まる欄（大阪高島屋「1/3 10:00〜」）は館の初売りなので触らない
            _hx = re.sub(r"^\s*(全館)?初売り?未確認[。、]?\s*", "", clean(hatsu))
            hatsu = "未確認"; it["rows"][1][1] = "公式で確認"
            if _hx and _hx not in it["rows"][2][1]:
                it["rows"][2][1] = (it["rows"][2][1] + "。" if it["rows"][2][1] not in ("", "公式で確認") else "") + _hx
        _yasumi = re.search(r"1/1・2\s*休|1/1(?:〜\d)?\s*休", clean(hatsu))
        hs, gj, fk = _short(clean(hatsu)), _gan(clean(ganjitsu) + ("　" + clean(hatsu) if _yasumi else "")), _short(clean(fuku), 22)
        if re.search(r"別案内|^\s*年始(初)?営業", clean(fuku)): fk = ""  # 12/17 夜 C-3：柏モディ「年始営業のみ、個店例外・福袋は別案内」が「福袋 のみ」と出ていた
        # 12/13 穴さがし：初売りの欄が「1/1〜3休業」だけの店は「初売り 1/1〜3休業」と出ていた（休みを初売りと読める）→ 休みの欄は初売りに出さない
        if _yasumi and re.fullmatch(r"[\d/〜・\s]*休(業|み)?[。]?", clean(hatsu)):
            hs = ""
            _m3 = re.match(r"\s*1/1〜(\d)", clean(hatsu))
            if _m3: gj = f"1/1〜{_m3.group(1)} 休み"
        elif _yasumi and re.match(r"\s*1/1(?:・2|〜\d)?\s*休(?:業|み)?[、。]\s*\S", clean(hatsu)):
            # 12/13 見回り：「1/1・2休業、1/3 10:00〜20:00」が「初売り 1/1・2休業」と出ていた → 休みの部分を外して初売りの日だけ
            hs = _short(re.sub(r"^\s*1/1(?:・2|〜\d)?\s*休(?:業|み)?[、。]\s*", "", clean(hatsu)))
        if hs and not re.search(r"\d{1,2}/\d{1,2}", hs): hs = ""  # 12/17 PC の目視：「初売り 売場・福袋ごとの条件は別」など日付の無い文を初売りの行に出さない
        # 12/17 夜の提案 #17：公式が営業時刻だけ（初売りの企画・福袋の記載なし）の店は「初売り」と呼ばず「年始営業」（企画があると読ませない）
        _eigyo = bool(re.search(r"企画[^。]*(記載なし|確認できず|なし)|記載なし|確認できず", clean(fuku))) or bool(re.match(r"\s*(年始営業|年始初営業)", clean(hatsu)))
        # 12/23：元日の欄に「1/1・2休業、1/3 9:30〜19:00」と開く日と時刻があるのに、初売りの欄が「公式で確認」のままの店が多かった → 休みのすぐ後ろの日と時刻を「年始の営業」に出す
        if not hs and not re.search(r"\d", clean(hatsu)):
            _ake, _k = _aku(clean(ganjitsu))
            if _ake:
                _eigyo = "初売り" not in _ake; gj = {1: "元日 休み", 2: "元日・1/2 休み"}.get(_k, f"1/1〜{_k} 休み")  # 「1/2物販10:00〜」の店が「元日・1/2 休み」になっていた
                _ake = re.sub(r"\s*初売り[・り]?\s*", " ", _ake).strip(); hs = _short(_ake); it["rows"][1][1] = _ake
        # 12/23 見回り：ハーバーセンター「初売り B1F業務スーパーは1/1〜3休業　元日 営業」＝館の中の1店の休みを初売りとして出していた → 日付で始まらない休みの文は初売りに出さない
        if re.match(r"\s*[^\d\s].*休", hs) and not re.search(r"\d:\d\d|から", hs): hs = ""
        if _eigyo: it["rows"][1][0] = "年始の営業"
        if gj == "元日・1/2 休み" and re.match(r"1/2(?!\d)", hs): gj = "元日 休み"  # 1/1：初売りが 1/2 なのに「1/2 休み」と並んでいた（アトレ大船・ピオレ姫路）
        if gj == "元日 営業" and not re.search(r"\d:\d\d", hs): gj = _gan_jikan(clean(ganjitsu)) or gj
        it["hk"] = "　".join(x for x in ([(("年始営業 " if _eigyo else "初売り ") + hs) if hs else ""] + [gj]) if x) or "初売り・元日の営業は公式で確認"
        if len(_r) > 8 and _r[8].strip(): it["hk"] = _r[8].strip()  # 12/29 チェーン全体の行（54店は営業・23店は休み）は機械で短くできない → 表の9列目に書いた一言をそのまま
        if _ake1: it["hk"] = "　".join(re.sub(r"^12/31・(?=1/1)", "", x) for x in it["hk"].split("　") if not re.match(r"12/31(?!・1/1)", x)) or it["hk"]
        # 12/22 「福袋 企画・福袋はこの案内に記載なし」「公式営業案内で確認」（200店あまり）は福袋の情報ではない → 小さな行は出さない（詳しい欄は残す）
        if fk and not re.search(r"\d", fk) and re.search(r"記載なし|で確認|から確認|確認できず|ではない|未確認|不明", clean(fuku)) and not clean(fuku).startswith("あり"): fk = ""
        if fk and (re.fullmatch(r"[\d,]+", fk) or not re.search(r"\d", fk) and re.search(r"条件は|^各店|案内なし|対象外|混雑|一部例外|別の案内|とは別|別営業|^企画・福袋の予約", fk)): fk = ""
        fk = re.sub(r"^福袋(?:は|の|：|:)?\s*", "", fk) if fk else fk  # 12/17 夜の提案：「福袋 福袋は11/27〜」の二重を消す
        it["d"] = ("福袋 " + fk) if fk else ""
        it["_ok"] = bool(hs or gj)
        # 12/13 夜（Astra）の提案「まだ申し込める福袋を先頭に」：福袋の欄に「締切 12/20」があり、まだ過ぎていない店は札をつけて締切の近い順に一番上へ
        _m = re.search(r"締切\s*(\d{1,2})/(\d{1,2})", clean(fuku)); it["_dl"] = 9999
        if _m:
            _tj = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
            _y = _tj.year + (1 if int(_m.group(1)) < _tj.month - 6 else 0)
            try:
                _dd = datetime.date(_y, int(_m.group(1)), int(_m.group(2)))
                if _dd >= _tj: it["_dl"] = (_dd - _tj).days; it["bg"] = f"福袋 申込{_dd.month}/{_dd.day}まで"
                else: it["d"] = "福袋の予約は終了"  # 12/17 PC の目視：締切 12/15 を過ぎても締切の文を出していた（柏・横浜高島屋）
            except ValueError: pass
        _ow = _owari(it["rows"][2][1])
        if _ow != it["rows"][2][1]:
            it["rows"][2][1] = _ow
            # 「1/2から店で販売…予約は12/25まで」は店でまだ買える → 一覧の1行はそのまま
            if it["d"] and not it.get("bg", "").startswith("福袋 申込") and not re.search(r"(?<!\d)1/[1-9]", _ow.split("（終わりました）")[0].replace("2027/", "")): it["d"] = "福袋の予約は終了" if re.search(r"予約|締切|承り|応募", _ow) else ""
        it["_hs"] = bool(hs)
        it["rows"] = [[k_, okyaku(v_)] for k_, v_ in it["rows"]]
        its.append(it)
    # 12/17 PC の目視「先頭に初売りの日・何時からが無い」：初売りの日が分かる店を先に（その中は申し込める福袋の締切が近い順）
    its.sort(key=lambda x: (not x.pop("_hs"), x.pop("_dl"), not x.pop("_ok")))  # 申し込める福袋（締切の近い順）→ 分かっている店 → 「公式で確認」だけの店
    return its


def _short(t, n=26):
    """「年始営業1/3 全館9:00〜19:00、…」→「1/3 全館9:00〜19:00」。公式で確認・未確認は空"""
    t = re.sub(r"^(年始初営業|年始営業|初売り)\s*", "", (t or "").strip())
    if not t or "公式で確認" in t or "未確認" in t or "不明" in t: return ""
    t = re.split(r"[、。]", t)[0]
    t = re.sub(r"（[^）]*$", "", t)
    if len(t) <= n: return t
    c = t[:n - 1]
    c = re.sub(r"（[^）]*$", "", c).rstrip()   # 12/19 変さがし：「NEW YEAR SALE（時間は…」＝切った所でかっこが片割れ（関西1074か所）→ 閉じない「（」から後ろを落とす
    return c + "…"


def _aku(t):
    """「1/1・2休業、1/3 9:30〜19:00（この売場）」→「1/3 9:30〜19:00」と休みの最後の日2、「1/1休業、1/2初売り11:00〜20:00」→「1/2 初売り11:00〜20:00」。
    元日から続く休みのすぐ次の日に、時刻か「通常営業」が書いてある時だけ"""
    t = t.strip(); k = 0
    while True:  # 「1/1 休業、1/2 休業、…」「12/29〜1/3休業、…」と続く休みを読み進める
        m = re.match(r"(?:12/\d+\s*[〜～]\s*)?(?:2027/)?(?:1/(\d)|元日)(?:[・〜～、](?:1/)?(\d))?\s*(?:は)?(?:全館|店舗|店|直営)?(?:は)?\s*休(?:業|館|み)?(?:（[^）]*）)?[、。]\s*", t)
        if not m or int(m.group(1) or 1) > k + 1 and not t.startswith("12/"): break
        k = int(m.group(2) or m.group(1) or 1); t = t[m.end():]
    if not k: return "", 0
    m = re.match(r"([^\d、。]{0,10}?)(?:2027/)?(1/(\d)(?:[・〜～](?:1/)?\d(?![\d:：]))?)\s*(?:は)?([^、。]{0,60})", t)
    if not m or int(m.group(3)) != k + 1: return "", 0
    a = re.sub(r"（[^）]*(?:）|$)", "", m.group(4)).strip()
    if re.search(r"休|店別|店舗別|表|例外|異なる|一部", a) or not re.search(r"\d:\d\d|通常営業|から営業|から通常", a) or re.search(r"ガラポン|抽選|福袋|イベント", a): return "", 0
    a = re.sub(r"で(?=初売り|$)", "", a)
    if "初売り" in m.group(1) and "初売り" not in a: a = "初売り" + a
    return (f"{m.group(2)} {a}" if not re.match("から|まで", a) else m.group(2) + a), k


def _gan_jikan(t):
    """元日の営業時間 →「元日 9:00〜21:00」「元日 専門店9:00〜21:00」。1/1 のすぐ後ろに時刻が書いてある時だけ（読めなければ空）"""
    # 12/23 見回り：公式の時刻を持っているのに一覧と「同じ府県」の行が「元日 営業」だけの店が約240あった
    m = re.search(r"(?<![\d/])(?:2027/)?(?:1/1|元日)(?:[〜~～・](?:1/)?\d(?![\d:：/]))*\s*[はの]?\s*((?:(?:\d・)?\d{1,2}[F階]|[^\d、。（）()休除閉]){0,14}?)(\d{1,2}:\d\d[〜～–](?:翌|L\.O\.)?\d{1,2}(?::\d\d|時))", t)
    if not m or "案内所" in m.group(1): return ""  # 総合案内所の時間は店の開く時間ではない
    b, *_hoka = re.split(r"(?<!\d)[・／/\s]", m.group(1).strip().replace("各", ""))
    b = re.sub(r"^(?:み|日)(?:は)?$", "", b)  # 「1/1のみ」「元日・1日」の残り
    if _hoka: b += "ほか"
    return f"元日 {b if len(b) <= 9 and not re.search('通常|営業|各日|特別', b) else ''}{m.group(2)}"


# !! 1/1 朝：アトレ恵比寿「1/1休業、1/2・3は物販10:00〜」・ルミネ新宿「1/1原則休、1/2物販10:30〜」など、1/2 に開く店が「元日・1/2 休み」と出ていた → 1/2 の開く時刻か「営業・通常・から」が続けば 1/2 は開く
_FUTSUKA = re.compile(r"(?<![\d/・〜])1/2(?!\d)(?:（[^（）/休]*）)?(?:[・、〜](?:1/)?\d+(?![\d:時]))?(?:[^。休/]{0,20}?\d{1,2}\s*(?::\d\d|時|〜\d)|[^。休/、]{0,8}(?:営業|通常|から|開)(?![^。、]{0,8}休))")


def _gan(t):
    # 1/1 朝：「12/31〜1/3休業」（有楽町マルイなど）が「元日・1/2 休み」止まり・アリオ上尾「12/31〜1/3は営業短縮…」が「休み」だった
    if re.search(r"12/\d+\s*[〜~～]\s*(?:2027/)?1/[1-9]\s*は?\s*(?:営業短縮|短縮営業|時間短縮)", t): return "元日 営業"
    m = re.search(r"12/\d+\s*[〜~～]\s*(?:2027/)?1/([1-9])\s*(?:は)?\s*休", t)
    if m and "のみ" not in t: k = int(m.group(1)); return {1: "元日 休み", 2: "元日・1/2 休み"}.get(k, f"1/1〜{k} 休み")
    if re.search(r"(?<!一部店舗は)1/2・3も休|(?<!薬局は)1/1〜3(?:は|原則)休業?(?!.{0,6}専門店)", t) and not re.search(r"1/1\D{0,12}\d{1,2}:\d\d", t): return "1/1〜3 休み"
    g = _gan0(t)
    return "元日 休み" if g == "元日・1/2 休み" and _FUTSUKA.search(t) else g


def _gan0(t):
    """元日・1/2 の列 →「元日・1/2 休み」「元日 休み」「元日 営業」。分からなければ空"""
    if not t or "公式で確認" in t: return ""
    # 12/12 夜 変さがし：「の年始営業初日 1/3」「1/1・2休業」が「元日 営業」と出ていた → 初日が 1/2・1/3 なら元日は休み
    # 12/13 穴さがし：「新年営業1/4 10:00から」が「元日 営業」と出ていた → 年始の初日が 1/2 以降なら元日は休み
    # 12/17 夜の提案（ライフ等 30店）：「1/1〜3休業」が「元日 休み」だけになり 1/2・3 も休みと読めなかった → 何日まで休みかをそのまま出す
    # 12/22 夜の至急：小山「1/1専門店街9:00〜21:00」・木曽路「1/1〜3 各日11:00〜…。1/6休業」・「1/1 10:00〜、調剤薬局は休業」など約60店が、後ろの「休」や 1/2 を読んで「元日 休み」と出ていた → 1/1 のすぐ後に時刻があれば営業
    # 12/22 夜：DCM「1/1 休業、1/2 休業、1/3 休業、1/4通常営業」が「元日・1/2 休み」だけになっていた → 続けて休みと書いてある日を数える
    k = 0
    while re.search(rf"(?<![\d/])(?:2027/)?1/{k + 1}\s*(?:全館|店舗)?\s*(?:は)?\s*休", t): k += 1
    if k >= 3: return f"1/1〜{k} 休み"
    if re.search(r"(?:^|[^\d/])(?:2027/)?(?:1/1|元日)(?:[〜~～・、](?:1/)?\d(?!\d*[/:：時]))*\s*(?:(?!除|以外|休|[、。,])(?:\d+(?:〜\d+)?(?:F|階)|\D)){0,24}(?<!\d)\d{1,2}[:：時](?!間)", t): return "元日 営業"
    m = re.search(r"1/1\s*[〜~～-]\s*(?:1/)?([3-9])\s*(?:日)?\s*(?:まで)?\s*休", t)
    if m: return f"1/1〜{m.group(1)} 休み"
    # 12/17 夜の提案770：「元日休館、1/2・3 10:00〜20:00」（ビック埼玉3店）が「元日・1/2 休み」と出ていた → 1/2 に時刻があれば 1/2 は営業
    # 12/17 PC の目視：「1/1 店舗休業、1/2 10:00〜」（三越）・「元日全館休業、2027/1/2 10:00〜」（そごう千葉）が「元日・1/2 休み」と出ていた → 休の前に「店舗・全館」が挟まっても読む
    # 12/17 夜 C-3：酒々井「2027/1/1〜1/3 NEW YEAR SALE」が「元日・1/2 休み」と出ていた → 1/1 から始まる期間で「休」が無ければ元日は営業
    if re.search(r"(?<![\d])1/1\s*[〜~～]\s*(?:1/)?\d", t) and "休" not in t: return "元日 営業"
    if re.search(r"(元日|1/1)[^、。,\d]{0,4}休", t) and re.search(r"1/2(?:[・、]\s*3)?\s*(?:は)?\s*\d{1,2}[:：時]", t): return "元日 休み"
    m = re.search(r"(?:新年|年始)(?:初)?営業\s*1/([2-9])", t)
    if m:
        k = int(m.group(1))
        return "元日 休み" if k == 2 else "元日・1/2 休み" if k == 3 else f"1/1〜{k - 1} 休み"
    if re.search(r"(初日|から|〜|は)\s*1/[23]|1/[23]\s*から|1/1・2\s*休|1/1(?:〜\d)?\s*休", t) and not re.search(r"1/1\s*\d", t): return "元日・1/2 休み" if re.search(r"1/3|1/1・2", t) else "元日 休み"
    if "休" in t: return "元日・1/2 休み" if re.search(r"1/2|1・2|2日|1/1・2", t) else "元日 休み"
    if "営業" in t: return "元日 営業"
    return ""


ID_KEEP = {"交野市": "交野市（昨年の案内・2025–2026）", "五條市": "五條市（昨年の案内・2025〜2026）"}


# 1/1 夜：「〇〇 1/2 営業時間」でさがす人に、1ページ目の時間が元日（1/1）の物だった → 1/1 の18時から1/4まで、これからの日の時間を一番上に出す
_JI = r"(?:翌)?\d{1,2}(?::\d\d|時(?:半|\d\d分)?)"
_HITOK = re.compile(r"(?<![\d/:.〜～\-])(?:12/\d+\s*[〜～]\s*)?(?:2027/)?(?:1/(\d{1,2})|(元日)|(三が日))(?![\d:])(?:（[月火水木金土日・祝]+）)?((?:[・、〜～](?:2027/)?(?:1/)?\d{1,2}(?![\d:時,，]|〜\d)(?:（[月火水木金土日・祝]+）)?)*)")
_MOYO = re.compile(r"福袋|抽選|券|予約|受付|配布|応募|ガラポン|イベント|セール|SALE|販売|引換|受取|プレゼント|獅子舞|調剤|薬局|大祭|歳旦祭")
_HIWARU = re.compile(r"未確認|未掲|不明|案内なし|記載|公式|例外")


def hi_jikan(text, d):
    """年始の文から 1/d の時間（または休み）だけを、書いてあるとおりに。食い違う・迷う時は空（まちがった時間を出さない）"""
    t = re.sub(r"\s+", " ", text or "")
    if "案内所" in t: return ""  # 総合案内所の時間は店の開く時間ではない
    ms, got = list(_HITOK.finditer(t)), []
    for i, m in enumerate(ms):
        ds = {1} if m.group(2) else {1, 2, 3} if m.group(3) else {int(m.group(1))}
        if m.group(0).startswith("12/") and m.group(1): ds = set(range(1, int(m.group(1)) + 1))
        cur = max(ds)
        for s, n in re.findall(r"([・、〜～])(?:2027/)?(?:1/)?(\d{1,2})", re.sub(r"（.*?）", "", m.group(4) or "")):
            ds |= set(range(cur, int(n) + 1)) if s in "〜～" else {int(n)}
            cur = int(n)
        if d not in ds: continue
        seg = re.split(r"。", t[m.end():ms[i + 1].start() if i + 1 < len(ms) else len(t)])[0].strip(" 、・/／（")
        bun = t[t.rfind("。", 0, m.start()) + 1:m.start()]  # 「スーパーの〇〇は1/3まで休み、1/4 10:00〜24:00」＝館の中の1店だけの話は使わない
        nusi = re.match(r"\s*([^\d、。（）]{2,})は(?=\s*(?:2027/)?(?:1/|12/|元日|三が日))", bun + t[m.start():m.start() + 6])
        if nusi and not re.fullmatch(r"(?:全館|全店|店舗|店舗本体|店|館|販売|営業|年始の営業|.*初売り|この店)", nusi.group(1)) and _hi1("", seg): got.append("？"); continue
        g = _hi1(t[max(0, m.start() - 8):m.start()], seg)
        kai = re.match(r"\s*(食品|B?\d+(?:・\d+)*[F階])([^、。：は]{0,14}?)[：は\s]*(?=(?:2027/)?(?:1/\d|元日))", bun + t[m.start():m.start() + 6])
        got.append(f"{kai.group(1)}{kai.group(2)} {g}" if kai and g not in ("", "？", "休み") else g)  # 「1F食品 1/1〜3 9:00〜21:00」＝どの階の時間かを残す
    got = list(dict.fromkeys(g for g in got if g))
    naga = [g for g in got if re.search(r"[〜～–-]", g)]
    if len(naga) == 1 and all(g == naga[0] or g.endswith("から") and naga[0].startswith(g[:-2]) for g in got): return naga[0]
    return got[0] if len(got) == 1 else ""


def _hi1(pre, seg):
    if not seg or _MOYO.search(pre + seg): return ""  # 「超！初売り」は1/1〜1/4、福袋・抽選会の日など＝店の開く時間の話ではない
    if re.match("も", seg) or re.search(r"一部[^、。]{0,8}は$", pre) or "売場別" in seg: return "？"
    seg = re.sub(r"^の?み?(?:は|：|:|に)?\s*", "", seg)
    if re.match(r"(?:全館|全店|店舗本体|店舗|店|直営|専門店|万代の?店舗)?(?:は)?\s*(?:全館|全店|直営|店舗)?(?:定休|休館|休業|休み|お休み|休)(?=$|[、。（ ])", seg): return "休み"
    m = re.match(r"(?:初売り)?(\d{1,2}:\d\d)\s*(?:に)?(?:営業再開|再開|開店|年始営業開始|営業開始|から|〜$|〜通常閉店)", seg)
    if m: return m.group(1) + "から"
    if re.fullmatch(r"(?:から)?通常(?:営業|の営業|の時間)?", seg): return "ふだんどおりの営業"
    seg = re.sub(r"、[^、\d（）]*(?:は|が|も|で|の)$", "", re.sub(r"^から(?:通常)?(?=\d{1,2}:\d\d\s*[〜～])", "", seg))
    if _HIWARU.search(seg) or "休" in seg or re.match(r"から|より|まで|以降", seg): return "？"
    if re.match(r"(?:通常|平常)(?:どおり|通り)?(?:の)?営業(?:$|。)", seg): return "ふだんどおりの営業"
    if not re.search(_JI + r"\s*[〜～–-]\s*(?:L\.O\.)?" + _JI, seg): return "？"
    seg = re.sub(r"^(?:営業短縮|短縮営業|各日|各(?=\d)|初売り|(?:館の基本|店舗通常|通常)営業(?=\d)|営業再開|当該売場|通常の(?=専門店))[、 ]*|から再開$|、薬店とは別$", "", seg).rstrip("、・ （")
    return "？" if seg.count("（") != seg.count("）") or len(seg) > 60 else seg


def kore_kara(n, rows):
    """これからの日の営業 → [("1/2（土）", "10:00〜21:00"), …]。1/1 の18時から 1/4 まで。会社全体の行（店で違う）には出さない"""
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))) + datetime.timedelta(hours=6)
    if not datetime.date(2027, 1, 2) <= now.date() <= datetime.date(2027, 1, 4) or re.search(r"全店|(?:関東|関西)の店|・\S*（", n): return []
    rv = dict(rows); t = "。".join(rv.get(k, "") for k in ("元日・1/2", "初売り", "年始の営業") if "公式で確認" not in rv.get(k, ""))
    out = [(f"1/{d}（{'土日月'[d - 2]}）", hi_jikan(t, d)) for d in range(now.day, 5)]
    return [(a, b) for a, b in out if b and b != "？"]


_SANPAI_NG = re.compile(r"祈祷|祈願|護摩|お札|お守り|おみくじ|大日堂|ケーブル|交通|道は|車は|駅から|バス|法要|お百度|御朱印")


def sanpai(rows):
    """初詣の「時間」の欄から、これからの日（1/2・1/3…）の参拝の時間 → [("1/2（土）", "6:00〜19:00"), …]。ご祈祷・お守り・道の話は使わない"""
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))) + datetime.timedelta(hours=6)
    if not datetime.date(2027, 1, 2) <= now.date() <= datetime.date(2027, 1, 5): return []
    if re.search(r"24時間お参り|お参りはいつでも|境内はいつでも入れ", dict(rows).get("時間", "")): return [(f"1/{d}（{'土日月火'[d - 2]}）", "いつでもお参りできます") for d in range(now.day, 4)]
    for x in re.split(r"。", dict(rows).get("時間", "")):  # 「本堂が閉まる予定は元日 20:30、2日 19:30」「2・3日は 18:30、…に閉門」＝閉まる時刻だけの文
        if re.search(r"閉まる予定は|に閉門$", x):
            dou, out = (re.match(r"\s*(本堂|本殿)", x) or [""])[0], []
            for d in range(now.day, 6):
                m = re.search(rf"(?<![\d/:])(?:{d}日|{d}・{d + 1}日|{d - 1}・{d}日)は?\s*(\d{{1,2}}:\d\d)(?!\s*[〜～])", x)
                if m: out.append((f"1/{d}（{'土日月火'[d - 2]}）", f"{dou + ' ' if dou else ''}{m[1]}まで"))
            return out
    bun, ng = [], False
    for x in re.split(r"。(?![^（]*）)", dict(rows).get("時間", "")):
        ng = bool(_SANPAI_NG.search(x)) or ng and bool(re.match(r"\s*(?:\d|元日|大晦日)", x))  # 「ケーブルカーは…。2日は 5:00〜」＝前の文の続きも使わない
        if not ng and not re.search(r"昨年|例年", x): bun.append(x)
    t = "。".join(bun)
    t = re.sub(r"^\s*(?:拝殿|境内|本堂|開門)は\s*", "", t)
    t = re.sub(r"(?<![\d/:])(\d)日?((?:[〜・]\d)?)日", lambda m: "1/" + m[1] + m[2] + " ", t)  # 「2・3日」「4・5日」「2日」→ 1/2・3
    t = re.sub(r"(?<![\d:])(\d{1,2})〜(\d{1,2})時", r"\1時〜\2時", t)
    out = [(f"1/{d}（{'土日月火'[d - 2]}）", re.sub(r"\s*(?:開門|・[^\d・（）]*)$", "", hi_jikan(t, d))) for d in range(now.day, 6)]
    return [(a, b) for a, b in out if b and b not in ("？", "休み")]


def gomi(path, region):
    its = []
    for _r in _rows(path, region):
        _, pf, n, sh, sodai, mochi, yaku, urls = _r[:8]
        _ex = (_r + ["", ""])[8:10]  # 12/14 夜の【夜 年末年始 生活】：施設の休み・休日診療
        # 12/6 全部押す点検：南丹市は欄が1つ右へずれ「役所の休み」にURLがそのまま出ていた → 字の欄にURLが来たら出さずに知らせる
        _x = [sh, sodai, mochi, yaku]
        if any(re.match(r"\s*https?://", v or "") for v in _x):
            print("!! nenmatsu gomi 欄ずれ", n); sh, sodai, mochi, yaku = [("公式で確認" if re.match(r"\s*https?://", v or "") else v) for v in _x]
        # 12/26 役所の欄の「証明書」で始まる文（コンビニ交付・自動交付機が止まる日）は別の行に出す
        syo = "。".join(c[4:] for c in yaku.split("。") if c.startswith("証明書："))
        yaku = "。".join(c for c in yaku.split("。") if not c.startswith("証明書："))
        us = urls.split()
        # 12/16 昨年の案内を今季に差し替えた市は、名前から「（昨年の案内…）」を外してもページのアドレス（id）を変えない
        _idn = ID_KEEP.get(n, n)
        its.append({"t": n, "p": _pf(pf), "a": pf, "k": "gomi", "u": us[0] if us else "", "ub": ("区" if n.endswith("区") else "町" if n.endswith("町") else "村" if n.endswith("村") else "市") + "の公式の案内を見る", "id": hashlib.sha1(_idn.encode()).hexdigest()[:6],
                    "rows": [["ごみの収集", clean(sh)]] + [[k_, v_] for k_, v_ in (["粗大ごみ", clean(sodai)], ["持ち込み", clean(mochi)], ["役所の休み", clean(yaku)], ["証明書の交付", syo]) if v_ and v_ != "公式で確認"] + [[k_, v_] for k_, v_ in zip(("施設の休み", "休日診療"), _ex) if (v_ or "").strip()],  # 12/17 PC の目視：「公式で確認」だけの欄は出さない
                    "d": "年末年始", "mq": f"{n}{'役場' if n[-1:] in '町村' else '役所'} {pf}"})
        # 12/6 見た目の総点検：一覧の行が「年末年始 大阪」「年末年始・大阪府」と同じ事を2回 → 下の行は役所の休み（短い時）にして中身を1つ増やす
        _y = clean(yaku)
        if _y and _y != "公式で確認" and len(_y) <= 18: its[-1]["d"] = "役所の休み " + _y
        # 12/28 中身は証明書や持ち込みの休みなのに、一覧の行だけ「役所の休み 公式で確認」と出ていた → 分かっている欄を出す
        _wa = next(((k_, v_) for k_, v_ in its[-1]["rows"] if v_ != "公式で確認"), None)
        its[-1]["hk"] = ("ごみ " + clean(sh)) if clean(sh) != "公式で確認" else f"{_wa[0]} {_wa[1]}" if _wa else "公式で確認"
    return its


def _md(t, today):
    """「11/27〜12/25」などから (始まり, 終わり) の日付。年は今日に近い方（1〜5月は次の年）"""
    t = re.sub(r"(\d{1,2})[/月](\d{1,2})日?〜(\d{1,2})(?![/月\d])", lambda m: f"{m.group(1)}/{m.group(2)}〜{m.group(1)}/{m.group(3)}", t or "")  # 12/18〜20 → 12/18〜12/20
    # 12/22 夜：「10/17〜2027/2/14、12/31休園」が 12/31 まで・「〜2027/2/28の開催日、12/5〜31は毎日」が 12/5 までと出ていた → 年と休みの句を外し、いちばん遅い日を終わりに
    t = re.sub(r"20\d\d[/年]\s*", "", t)
    t = "、".join(c for i, c in enumerate(re.split(r"[、。]", re.sub(r"（[^）]*(?:休|だけ|点灯)[^）]*）", "", t))) if i == 0 or not re.search(r"休|のみ|だけ", c))
    while re.search(r"(\d{1,2})/(\d{1,2})・(\d{1,2})(?![/月\d:：時])", t): t = re.sub(r"(\d{1,2})/(\d{1,2})・(\d{1,2})(?![/月\d:：時])", r"\1/\2、\1/\3", t, count=1)  # 12/12・13・24 → 24 まで
    mm = re.findall(r"(\d{1,2})[/月](\d{1,2})", t)
    if not mm: return "", ""
    def d(m, dd):
        m, dd = int(m), int(dd); y = today.year + (1 if m < 6 <= today.month else -1 if m >= 9 and today.month < 6 else 0)  # 1/1 終わった12月の催しが 2027年12月の予定に化けた
        try: return datetime.date(y, m, dd).isoformat()
        except ValueError: return ""
    s0, e0 = d(*mm[0]), d(*mm[-1])
    if re.match(r"\D*\d{1,2}/\d{1,2}\s*〜", t) and s0: e0 = max(d(*x) for x in mm if d(*x))
    if s0 and e0 and e0 < s0:  # 12/17 「一部企画12/25まで、紙芝居は12/19・20」が「12/25〜12/19」になっていた。並びが逆の時は期間として読まない（いちばん遅い日だけ）
        return "", max(d(*x) for x in mm if d(*x))
    return s0, e0


def christmas(path, region, today=None):
    """列：地域・都府県・名前・場所・期間・時間・入場料・見どころ・公式URL。終わった行は出さない"""
    today = today or datetime.date.today(); td = today.isoformat(); its = []
    if not os.path.exists(path): return its
    for r in ([mclean(c) for c in l.rstrip("\n").split("\t")] for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")):
        if len(r) < 9 or r[0] != region: continue
        _, pf, n, place, per, tm, fee, mie, urls = r[:9]
        st, en = _md(per, today)
        if en and en < td: continue
        us = urls.split(); fe = clean(fee)
        it = {"t": n, "p": _pf(pf), "a": pf, "v": place, "k": "xmas", "u": us[0] if us else "", "ub": "公式の案内を見る", "id": hashlib.sha1(n.encode()).hexdigest()[:6],
              "rows": [["期間", clean(per)], ["時間", clean(tm)], ["入場料", fe], ["見どころ", clean(mie)]], "mq": f"{place or n} {pf}"}
        if st and en: it.update({"s": st, "e": en})
        else: it["d"] = clean(per)
        it["hk"] = "／".join(x for x in (clean(tm) if clean(tm) != "公式で確認" else "", fe if fe != "公式で確認" else "") if x) or clean(mie)
        if fe.startswith("無料"): it["f"] = 1
        if any(x.get("id") == it.get("id") and x.get("p") == it.get("p") for x in its): continue  # 12/6 同じ催しの2行目は出さない
        its.append(it)
    return its


def toshi_itsu(tm):
    """12/31の時間 →「12/31の昼」「12/31の夜」「12/31〜元日」。昼の11時につく鐘まで「夜」「〜元日」と出ていた（12/25）"""
    h = [int(x) for x in re.findall(r"(?<![\d:])(\d{1,2}):\d\d", tm)]
    if re.search(r"翌|1/1|元日|三が日|年明け", tm): return "12/31〜元日"
    return "12/31の昼" if h and 5 <= min(h) and max(h) <= 18 else "12/31の夜"


def toshikoshi(path, region, today=None):
    """列：地域・都府県・名前・場所・12/31の時間・人数と料金・2026年か例年か・公式URL。終わった後も記録として残す"""
    today = today or datetime.date.today(); its = []
    if today.isoformat() >= "2027-06-01": return its  # 1/2 空にするとページが作り直されず、終わる前の古い題のまま残った（終わった印は sue()・一覧は e で消える）
    if not os.path.exists(path): return its
    end = datetime.date(today.year + (1 if today.month >= 6 else 0), 1, 1).isoformat()
    for r in ([mclean(c) for c in l.rstrip("\n").split("\t")] for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")):
        if len(r) < 8 or r[0] != region: continue
        _, pf, n, place, tm, ppl, yr, urls = r[:8]
        us = urls.split(); rei = "2026" not in yr
        it = {"t": n, "p": _pf(pf), "a": pf, "v": place, "k": "toshi", "u": us[0] if us else "", "ub": "公式の案内を見る", "id": hashlib.sha1(n.encode()).hexdigest()[:6],
              "rows": [["12/31の時間", clean(tm)], ["人数・料金", clean(ppl)], ["案内", "例年の案内（2026年の案内が出たら書き換えます）" if rei else "2026年の案内"]],
              "bg": "例年の案内" if rei else "2026年の案内", "bgc": "off" if rei else "", "d": toshi_itsu(clean(tm)), "e": end, "mq": f"{place or n} {pf}"}
        it["hk"] = clean(tm) if clean(tm) != "公式で確認" else clean(ppl)
        if any(x.get("id") == it.get("id") and x.get("p") == it.get("p") for x in its): continue  # 12/6 同じ催しの2行目は出さない
        its.append(it)
    return its


def _hizuke(text, today):
    """「2027/01/18〜2027/01/22」→「1/18（月）〜1/22（金）」。半年より離れた日だけ年を残す（1/2）"""
    def one(m):
        day = datetime.date(int(m[1]), int(m[2]), int(m[3]))
        week = "月火水木金土日"[day.weekday()]
        year = "" if abs((day - today).days) < 180 else f"{day.year}年"
        return f"{year}{day.month}/{day.day}（{week}）"
    return re.sub(r"(20\d\d)/(\d{1,2})/(\d{1,2})(?: (?=から|まで|廃止|最終))?", one, text)


def kawaru(path, region, today=None):
    """11/28 月：道と電車・バスが変わる日（夜の【夜 変わる日】）。列：地域・都府県・市区・何が・いつ・どう変わる・ひとこと・公式URL。
    書いてある一番遅い日の14日後まで出す（「◯◯ いつから」で検索する人の入口）"""
    today = today or datetime.date.today(); its = []; seen = {}
    if not os.path.exists(path): return its
    for r in ([mclean(c) for c in l.rstrip("\n").split("\t")] for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")):
        if len(r) < 8 or r[0] != region: continue
        _, pf, city, n, when, how, tip, urls = r[:8]
        _k = (city, (urls.split() or [n])[0])  # 12/9 夜が同じお知らせを言い方違いで2回書く→同じ市・同じ公式URLは1件だけ（同じ題のページを作らない）
        if _k in seen:  # 中身（どう変わる＋使う人へ）が長い方を残す。名前と id は最初の行のまま＝URL を変えない
            o = seen[_k]
            if len(clean(how)) + len(clean(tip)) > sum(len(x[1]) for x in o["rows"][1:]):
                o["rows"] = [["いつ", clean(when)], ["どう変わる", clean(how)], ["使う人へ", clean(tip)]]; o["hk"] = clean(when)
            continue
        ds = [datetime.date(int(a), int(b), int(c)) for a, b, c in re.findall(r"(20\d\d)/(\d{1,2})/(\d{1,2})", when)]
        if not ds: continue
        if max(ds) + datetime.timedelta(days=14) < today: continue
        when = _hizuke(when, today)
        us = urls.split()
        it = {"t": n, "p": _pf(pf), "a": pf, "v": city, "k": "kawa", "u": us[0] if us else "", "ub": "公式のお知らせを見る", "id": hashlib.sha1(n.encode()).hexdigest()[:6],
              "rows": [["いつ", clean(when)], ["どう変わる", clean(how)], ["使う人へ", clean(tip)]],
              "d": when, "s": min(ds).isoformat(), "e": (max(ds) + datetime.timedelta(days=14)).isoformat(), "mq": f"{pf}{city} {n}", "hk": clean(when)}
        its.append(it); seen[_k] = it
    # 12/11 一覧の札が「あと4日」（＝ページを下げる日まで）で、もう変わった物なのに「これから」に見えた → 札は変わる日から数える。
    # 行の1行目は日付の繰り返しではなく「どう変わる」。並びは これから（近い順）→ もう変わった物（新しい順）
    jt = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date()
    for it in its:
        n = (datetime.date.fromisoformat(it["s"]) - jt).days
        it["bg"] = f"あと{n}日" if n > 0 else "きょうから" if n == 0 else f"{-n}日前から"
        # 12/14 夜の UI/UX 調べ：開いた板の大きな字が「終わりまで あと13日」（＝ページを下げる日まで）で、12/13だけの臨時便も12/27まで続くように見えた → 変わる日・期間の終わりから言う
        _end = datetime.date.fromisoformat(it["e"]) - datetime.timedelta(days=14); m = (_end - jt).days
        it["big"] = (f"あと{n}日で変わります" if n > 0 else "きょうから変わります" if n == 0 and m <= 0 else
                     (f"{_end.month}/{_end.day}まで（あと{m}日）" if m > 0 else "きょうまで" if m == 0 else f"{-n}日前に変わりました"))
        how = it["rows"][1][1]
        if how and "公式で確認" not in how: it["hk"] = how if len(how) <= 60 else re.split(r"[、。]", how)[0][:60]
        it["_o"] = (0, n) if n >= 0 else (1, -n)
    its.sort(key=lambda x: x.pop("_o"))
    return its


RAKUTEN_CAKE = "https://hb.afl.rakuten.co.jp/hgc/58b50f43.00cd84ff.58b50f44.4872e82d/?pc=https%3A%2F%2Fsearch.rakuten.co.jp%2Fsearch%2Fmall%2F%25E3%2582%25AF%25E3%2583%25AA%25E3%2582%25B9%25E3%2583%259E%25E3%2582%25B9%25E3%2582%25B1%25E3%2583%25BC%25E3%2582%25AD%2F"


def cake(path, region, today=None):
    """12/6 月：クリスマスケーキの予約の締切（夜の【夜 ケーキ締切】）。列：地域・名前・締切・受け取り・ネット・公式URL。
    地域が「全国」の行は両方に出す。締切の早い順・締切が過ぎた行は外す・12/26から全部消す"""
    today = today or (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).date(); its = []  # 「あと◯日」は日本の日付で
    if not os.path.exists(path) or (today.month == 12 and today.day >= 26) or today.month < 11: return its
    for r in ([mclean(c) for c in l.rstrip("\n").split("\t")] for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")):
        if len(r) < 6 or r[0] not in (region, "全国"): continue
        rg, n, sime, uke, net, urls = r[:6]
        mm = re.search(r"(?<![\d/])(\d{1,2})/(\d{1,2})(?![\d/])(?:\s*(\d{1,2}):(\d{2}))?", re.sub(r"20\d\d/", "", sime))   # 12/15「2026/12/20」で月を26と読んで組み立てが落ちた → 年を外して読む
        if not mm: continue
        try: dl = datetime.date(today.year, int(mm.group(1)), int(mm.group(2)))
        except ValueError: continue
        if dl < today: continue
        # 12/12 夜 本番の絵：「締切 12/12 20:00」が21時過ぎも「きょう締切」で出ていた → 時刻が過ぎたきょうの締切は外す（日本の時刻）
        _now = datetime.datetime.utcnow() + datetime.timedelta(hours=9)
        if dl == _now.date() and mm.group(3) and (_now.hour, _now.minute) >= (int(mm.group(3)), int(mm.group(4))): continue
        left = (dl - today).days
        us = urls.split()
        it = {"t": n, "p": "全国" if rg == "全国" else region, "a": "全国チェーン" if rg == "全国" else region, "v": "", "k": "cake", "u": us[0] if us else "", "ub": "公式の予約ページを見る",
              "id": hashlib.sha1(n.encode()).hexdigest()[:6],
              "rows": [["予約の締切", clean(sime)], ["受け取り", clean(uke)], ["ネット予約", clean(net)]],
              "s": today.isoformat(), "e": dl.isoformat(), "d": f"締切 {mm.group(1)}/{mm.group(2)}",
              "bg": "きょう締切" if left == 0 else (f"あと{left}日" if left <= 7 else ""), "bgc": "" if left <= 3 else "off",
              "hk": f"締切 {clean(sime)}", "mq": n, "_o": dl.isoformat() + (mm.group(3) or "99").zfill(2)}
        # 12/14 夜の UI/UX 調べ：配送だけの品に地図ボタン（店の場所でなく商品名で地図を探していた）→ 配送・冷凍で店頭受け取りの無い物は地図を出さない
        if re.search(r"配送(?!なし)|冷凍|宅配(?!なし)|お取り寄せ", n + uke) and not re.search(r"店頭|店舗|受け取り場所|受取場所|地下|階|売場|会場", uke): it["nomap"] = 1
        its.append(it)
    # 12/12 19時 月：夜が同じ店を言い方違いで2行書く（コンラッド大阪（持ち帰り）／コンラッド大阪（中之島）など関西13・関東5）。
    # かっこの前の名前が同じ行は、あとから書かれた行（新しい確かめ）だけ残す
    last = {}
    for i, it in enumerate(its): last[(it["p"], re.sub(r"[（(].*$", "", it["t"]).strip())] = i
    its = [it for i, it in enumerate(its) if last[(it["p"], re.sub(r"[（(].*$", "", it["t"]).strip())] == i]
    its.sort(key=lambda x: x.pop("_o"))
    return its



def _dd(its):
    """12/9 夜が同じ店・寺を言い方違いで2回書く（新宿高島屋／新宿高島屋（百貨店）・大山寺 除夜の鐘／伊勢原 大山寺の除夜の鐘）。
    同じ公式URLで、名前の芯が片方に含まれる物は1件だけ残す（同じ題の1件ページを作らない＝Google に重複と見られない）"""
    def core(t): return re.sub(r"[\s・（）()]|の?除夜の鐘|年越し|カウントダウン|百貨店", "", t or "")
    out = []
    for it in its:
        a = core(it.get("t"))
        if any(it.get("u") and it.get("u") == o.get("u") and a and (a in core(o.get("t")) or core(o.get("t")) in a) for o in out): continue
        out.append(it)
    return out

def pages2(region, site, cpath, tpath):
    """12月の2枚：/christmas と /toshikoshi。5件未満なら作らない（夜の行が入るまで出さない）"""
    out = []
    c = christmas(cpath, region)
    if len(c) >= (1 if sumi("christmas") else 5):  # 1/2 終わった後に5件を切ると作り直されず古い題が残る
        out.append(("christmas", "/christmas", f"{region}のクリスマスの催し2026（終わりました）｜いまも続く冬のイルミネーションの期間・時間・入場料（{len(c)}か所）｜{site}" if sumi("christmas") else f"{region}のクリスマスマーケット・クリスマスの催し2026｜期間・時間・入場料（{len(c)}か所）｜{site}",
                    f"{region}のクリスマスマーケットとクリスマスの催し{len(c)}か所の、期間・時間・入場料・見どころを、各主催の公式ページからまとめました。終わった催しは自動で外します。",
                    {"h1": f"{region}のクリスマスのあとも続く光" if sumi("christmas") else f"{region}のクリスマス", "sub": f"いまも続く冬のイルミネーション・{len(c)}か所" if sumi("christmas") else f"マーケットと催し 2026・{len(c)}か所", "K": {"xmas": ["イルミ" if sumi("christmas") else "クリスマス", "#2E6B4F"]}, "cnt": "か所", "unit": "イルミネーション" if sumi("christmas") else "クリスマス", "view": "list",
                     "note": "期間・時間・入場料は各主催の公式の案内です。確かめられていない所は「公式で確認」です。",
                     "pr": {"h": "夜の寒さに", "t": "楽天市場でカイロと手袋を見る", "u": RAKUTEN_SAMUI, "n": "楽天市場の検索ページです（広告・PR）。"} if sumi("christmas") else {"h": "クリスマスの準備に", "t": "楽天市場のクリスマスギフトを見る", "u": RAKUTEN_XMAS, "n": "楽天市場の検索ページです（広告・PR）。"}}, c))
    t = toshikoshi(tpath, region)
    if len(t) >= 5:
        n26 = sum(1 for x in t if x["bgc"] == "")
        out.append(("toshikoshi", "/toshikoshi", sue("toshikoshi", f"{region}の除夜の鐘・年越しカウントダウン2026-2027｜12/31の時間・人数・料金（{len(t)}か所）｜{site}"),
                    f"{region}の除夜の鐘と年越しカウントダウン{len(t)}か所の、大晦日の時間・つける人数や料金を、各寺社・主催の公式ページからまとめました。",
                    {"h1": f"{region}の除夜の鐘・年越し", "sub": f"2026-2027・大晦日・{len(t)}か所", "dl": f"2026年の案内が出た所 <b>{n26}</b>か所",
                     "K": {"toshi": ["年越し", "#3B4B7A"]}, "cnt": "か所", "unit": "年越し", "view": "list",
                     "none": "2026年の年越しの催しは、全部終わりました。" if sumi("toshikoshi") else "",
                     "note": "2026年の除夜の鐘・年越しは終わりました。お寺や神社ごとの時間と整理券は、下の一覧から見られます。" if sumi("toshikoshi") else "2026年の案内がまだの所は例年の案内を載せ、出たら書き換えます。" + yoru_densha(tpath)}, t))
    k = kawaru(os.path.join(os.path.dirname(tpath), "kawaru.tsv"), region)
    if len(k) >= 3:  # 5件より減ると作り直されず、終わった物が残った
        out.append(("kawaru", "/kawaru", f"{region}の道と電車・バスが変わる日 2026-2027｜新しい改札・乗り場の変更・路線の廃止・通行止め（{len(k)}件）｜{site}",
                    f"{region}で、これから変わる駅の改札・バスの乗り場や路線・道路の規制{len(k)}件を、鉄道会社・バス会社・国や市の公式のお知らせからまとめました。いつから、どう変わるかを1件ずつ。",
                    {"h1": f"{region}の道と電車が変わる日", "sub": f"駅・バス・道路・{len(k)}件", "K": {"kawa": ["変わる日", "#3E6A8A"]}, "cnt": "件", "unit": "件", "view": "list",
                     "note": "鉄道会社・バス会社・国や市の公式のお知らせです。変わることがあるので、使う前に公式のお知らせを確かめてください。"}, k))
    ck = cake(os.path.join(os.path.dirname(tpath), "cake.tsv"), region)
    if len(ck) >= 5:
        out.append(("cake", "/cake", sue("cake", f"{region}のクリスマスケーキ予約の締切2026｜百貨店・人気店の締切日と受け取り日（{len(ck)}件）｜{site}"),
                    f"{region}の百貨店と人気店のクリスマスケーキ{len(ck)}件の、予約の締切・受け取り日・ネット予約の有無を、各店の公式ページからまとめました。締切の早い順。締切が過ぎた店は自動で外します。",
                    {"h1": f"{region}のクリスマスケーキ 予約の締切", "sub": f"2026・締切の早い順・{len(ck)}件", "K": {"cake": ["ケーキ", "#B0485A"]}, "cnt": "件", "unit": "件", "view": "list",
                     "note": "締切・受け取り日は各店の公式の案内です。商品ごとに締切が違う店があります。予約の前に公式ページで確かめてください。",
                     "pr": {"h": "締切に間に合わなかったら", "t": "楽天市場のクリスマスケーキ（お取り寄せ）を見る", "u": RAKUTEN_CAKE, "n": "楽天市場の検索ページです（広告・PR）。"}}, ck))
    return out


# 12/17 PC の目視「初売り 横浜 何時から」に答える上位ページが無い → 一覧の上に「街ごと・初売りの日と時間（早い順）」の表。よそに無い、うちだけの表
_MACHI = {"関西": ["梅田", "なんば", "難波", "心斎橋", "天王寺", "あべの", "京橋", "京都", "神戸", "三宮", "西宮", "堺", "奈良", "和歌山", "大津", "草津", "枚方", "高槻"],
          "関東": ["横浜", "新宿", "池袋", "渋谷", "銀座", "日本橋", "上野", "立川", "吉祥寺", "町田", "川崎", "大宮", "浦和", "千葉", "船橋", "柏", "藤沢", "所沢"]}
# 初売りで行く人が多い店（名前の最初の言葉で見る。「叙々苑 大丸心斎橋店」のような館の中の1店は入らない）
_OOKII = re.compile(r"百貨店|高島屋|阪急うめだ|阪急スクエア|^阪神|^大丸|三越|伊勢丹|松坂屋|松屋銀座|近鉄本店|そごう|^西武|東急|マルイ|モディ|パルコ|ルクア|ロフト|ハンズ|"
                    r"ヨドバシ|ビックカメラ|イオンモール|ららぽーと|プレミアム・アウトレット|三井アウトレット|アトレ|アリオ|グランフロント|ソラマチ|サンシャインシティ|ダイバーシティ|グランベリーパーク|ランドマークプラザ|表参道ヒルズ|^GINZA|アクアシティ|ミオ$")


def _ookii(n):
    return bool(_OOKII.search(n.split()[0])) and not re.search(r"\sB?\d+F?\s", n)


_GAISHOKU = re.compile(r"寿司|スシロー|ガスト|ココス|ロイヤルホスト|丸亀|デニーズ|和食さと")
_SUPER2 = re.compile(r"平和堂|いなげや|ロピア|ライフ|スーパー|ヨーカドー|ヨークマート|ベルク|ヤオコー|マミーマート|小田急OX|ベイシア|カスミ|東急ストア|東武ストア|ローゼン|とりせん|オオゼキ")


# 12/31：福袋の通販の道がページのいちばん下（街の表の後）にしか無かった → 店の表のすぐ下にも1行
FUKU_NET = ('<p style="margin:14px 0 4px"><a href="https://hb.afl.rakuten.co.jp/hgc/58b50f43.00cd84ff.58b50f44.4872e82d/?pc=https%3A%2F%2Fsearch.rakuten.co.jp%2Fsearch%2Fmall%2F%25E7%25A6%258F%25E8%25A2%258B%25202027%2F" '
            'target="_blank" rel="nofollow noopener sponsored" data-k="初売り｜福袋の通販（楽天）" style="display:flex;justify-content:space-between;align-items:center;gap:10px;min-height:52px;padding:10px 16px;border:1px solid var(--line);border-radius:16px;font-weight:600;text-decoration:none;color:inherit">'
            '<span>家で買える福袋を見る<small style="display:block;font-weight:400;font-size:12px;opacity:.75">楽天市場の「福袋 2027」の検索（広告・PR）</small></span><span aria-hidden="true">›</span></a></p>')


def _nokori(hk, today):
    """1/1 月：よく行く店の表で、過ぎた日だけの話（1/2 に「1/1 11:00〜21:00」）を落とす。日付の無い続き（「10:00〜19:00」）は前の話と一緒に落とす"""
    if today < datetime.date(2027, 1, 2): return hk
    out, keep = [], True
    for x in hk.split("　"):
        m = re.match(r"(?:ほかは)?(?:1/(\d)|元日)(?:[・〜](?:1/)?(\d)(?![\d:]))?", x)
        if m:
            d = int(m.group(2) or m.group(1) or 1)
            keep = d >= today.day or bool(re.match(r"1/1から", x)) or (d > 1 and bool(re.search(r"から$|〜$", x)))
        e = re.search(r"は1/(\d)まで$", x)
        if e and int(e.group(1)) < today.day: continue
        if keep: out.append(re.sub(r"^ほかは(?=1/)", "", x))
    return "　".join(out)


def zenkoku_table(h, today=None):
    """12/30 月：「ガストは4時まで」の投稿から来た人が、街ごとの表と数百店の一覧の下までさがす形だった → よく行く店（会社全体の1行）を種類ごとに先に。1/5 からは出さない"""
    import html as _h
    today = today or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    if today >= datetime.date(2027, 1, 5): return ""
    g = {"外食": [], "スーパー": [], "そのほかの店": []}
    for it in h:
        if not re.search(r"（(?:(?:関西|関東)の店|全店)）$|^Olympic", it["t"]): continue
        g["外食" if _GAISHOKU.search(it["t"]) else "スーパー" if _SUPER2.search(it["t"]) else "そのほかの店"].append(it)
    if sum(map(len, g.values())) < 5: return ""
    o = '<section class="ht-tb"><h2 style="font-size:17px;margin:18px 0 6px">' + ("よく行く店の元日：開く店・休む店" if today < datetime.date(2027, 1, 2) else "よく行く店のお正月：いつから開く") + "</h2>"
    o += '<p style="font-size:13px;margin:0 0 8px">会社の公式の案内からです。店により違うことがあるので、店名を押して、休む店の名前と公式の案内を見てください。<a href="#machi" data-k="初売り｜街の表へ" style="display:inline-block;padding:10px 0;text-decoration:underline">街ごとの初売りへ</a></p>'
    for k, v in g.items():
        v = [(it, _nokori(it["hk"], today)) for it in v]
        v = [x for x in v if x[1]]
        if not v: continue
        o += f'<h3 style="font-size:15px;margin:12px 0 4px">{k}</h3><div class="htc"><table>'
        for it, _hk in sorted(v, key=lambda x: not re.search(r"スシロー|ガスト|イトーヨーカドー|ドン・キホーテ|ロピア|ライフ", x[0]["t"])):
            n = re.sub(r"（[^（）]*）$", "", it["t"])
            o += f'<tr><td style="padding:0 8px 0 0;width:40%"><a href="/hatsuuri/{it["id"]}" data-k="初売り｜よく行く店" style="display:block;padding:10px 0">{_h.escape(n)}</a></td><td style="padding:4px 0">{_h.escape(_hk).replace("　", "<br>")}</td></tr>'
        o += "</table></div>"
    return o + "</section>"


def hatsu_table(h, region):
    if hatsu_sumi():  # 1/1 先の日付で作って見つけた：終わった後も「何日の何時から」の表と休む店の表が並び続けた → 次に見る所だけにする
        return ('<p style="margin:14px 0 4px"><a href="/kaiten" data-k="初売り｜終わった後 開店閉店" style="display:flex;justify-content:space-between;align-items:center;gap:10px;min-height:52px;padding:10px 16px;border:1px solid var(--line);border-radius:16px;font-weight:600">'
                f'<span>これから閉まる店・開く店を見る<small style="display:block;font-weight:400;font-size:12px;opacity:.75">{region}の百貨店・ショッピングセンターの閉店セールと新しいお店</small></span><span aria-hidden="true">›</span></a></p>') + FUKU_NET
    import html as _h
    rows = {}
    for it in h:
        hk = it.get("hk", "").split("　")[0]
        m = re.match(r"(?:初売り|年始営業) (\d{1,2})/(\d{1,2})", hk); tmm = re.search(r"\d{1,2}:\d\d", hk)
        gan = re.match(r"元日 (?:.*?\s)?(\d{1,2}):\d\d", hk) if not m and _ookii(it["t"]) else None  # 12/27：初売りの欄が無くても、元日の開店時刻が公式にある大きな店（ビックカメラ・アウトレットなど）は入れる
        if not m and not gan: continue
        mc = next((k for k in _MACHI.get(region, []) if k in it["t"].replace("泉大津", "").replace("下藤沢", "")), None)  # 店名の中の街の名前だけ（都府県名の「千葉」「京都」で拾わない）
        if not mc or not tmm: continue  # 「時刻が分かる店だけ」の表なので、時刻の無い館は入れない
        mc = {"難波": "なんば", "あべの": "天王寺", "三宮": "神戸"}.get(mc, mc)
        rows.setdefault(mc, []).append((*((int(m.group(1)), int(m.group(2))) if m else (1, 1)), tmm.group(0).zfill(5) if tmm else "99:99", it["t"], it["id"]))
    rows = {k: sorted(sorted(v, key=lambda r: (not _ookii(r[3]), r))[:6]) for k, v in rows.items() if v}  # 6つに入れるのは百貨店や大きな店から
    if not rows: return zenkoku_table(h)
    o = zenkoku_table(h) + FUKU_NET + '<section class="ht-tb" id="machi"><h2 style="font-size:17px;margin:18px 0 6px">街ごとの初売り：何日の何時から（早い順）</h2>'
    o += '<p style="font-size:13px;margin:0 0 8px">各店の公式の案内から、初売り（年明けに初めて開く日）の開店時刻が分かる店だけを街ごとに並べました。店名を押すとくわしいページです。</p>'
    for mc in [k for k in _MACHI[region] if k in rows]:
        o += f'<h3 style="font-size:15px;margin:12px 0 4px">{_h.escape(mc)}</h3><div class="htc"><table>'
        for mo, d, tm, n, i in rows[mc]:
            o += f'<tr><td style="padding:4px 6px;white-space:nowrap">{mo}/{d}</td><td style="padding:4px 6px;white-space:nowrap">{(_h.escape(tm.lstrip("0") if not tm.startswith("0:") else tm) + "から") if tm != "99:99" else "時刻は公式で"}</td><td style="padding:0 6px"><a href="/hatsuuri/{i}" data-k="初売り｜街の表" style="display:block;padding:11px 0">{_h.escape(n)}</a></td></tr>'
        o += "</table></div>"
    return o + "</section>"


def pages(region, site, hpath, gpath):
    """[(name, url, title, desc, page, items)]。5件未満のページは作らない"""
    out = []
    h = hatsuuri(hpath, region)
    if len(h) >= 5:
        out.append(("hatsuuri", "/hatsuuri", (f"{region}の初売り・福袋2027（終わりました）｜{len(h)}店の記録｜{site}" if hatsu_sumi() else f"{region}の初売り・福袋2027｜百貨店の元日休み・初売りの時間・福袋の予約（{len(h)}店）｜{site}"),
                    f"{region}（" + ("梅田・なんば・天王寺・京都・神戸" if region == "関西" else "横浜・新宿・池袋・銀座・大宮・千葉") + f"）の百貨店・ショッピングセンター{len(h)}店の、初売りは何日の何時から・元日の休み・福袋の予約や抽選・閉店時刻を、各店の公式ページからまとめました。",
                    {"h1": f"{region}の初売り・福袋", "sub": f"2027年・元日から初売りまで・{len(h)}店", "K": {"uri": ["初売り", "#B5553C"]}, "cnt": "店", "unit": "初売り・福袋", "view": "list",
                     "note": ("2027年の初売りは終わりました。下の一覧は、元日の休みと初売りの時間の記録です。" if hatsu_sumi() else "元日の休み・初売り・福袋は各店の公式の案内です。確かめられていない所は「公式で確認」です。") + hatsu_table(h, region),
                     "pr": {"h": "ネットで買える福袋", "t": "楽天市場の福袋2027を見る", "u": RAKUTEN, "n": "楽天市場の検索ページです（広告・PR）。"}}, h))
        for it in h:  # 1/1 夜：一覧の行も、過ぎた元日でなくこれからの日の時間に（上の「よく行く店」の表を作った後で替える）
            if not hatsu_sumi() and (k_ := kore_kara(it["t"], it["rows"])): it["hk"] = "　".join(f"{a} {b}" for a, b in k_[:2])
            if re.match(r"福袋 締切 1[0-2]/", it.get("d", "")): it["d"] = "福袋の予約は終了"
    g = gomi(gpath, region)
    if len(g) >= 5:
        out.append(("nenmatsu", "/nenmatsu", f"{region}の年末年始のごみ・役所2026-2027｜最終収集日・年始の開始・粗大ごみ（{len(g)}市区）｜{site}",
                    f"{region}の{len(g)}市区の、年末の最終収集日と年始の開始・粗大ごみ・持ち込み・役所の休みを、各市区の公式ページからまとめました。",
                    {"h1": f"{region}の年末年始のごみ・役所", "sub": f"2026-2027・{len(g)}市区", "K": {"gomi": ["年末年始", "#4F7A6B"]}, "cnt": "市区", "unit": "市区", "view": "list",
                     "note": "収集日は地区で違う所が多いので、自分の地区は各市区の公式の表で確かめてください。"}, g))
    return out


# ---------- 11/27 月：1件ずつのページ（/hatsuuri/<id>・/nenmatsu/<id>・/christmas/<id>・/toshikoshi/<id>） ----------
# 検索の帳面で、開店の1店ページ（「◯◯ いつ開店」に1件1ページで答える）が一番見られていた → 年末年始も「◯◯市 年末年始 ごみ」「◯◯ 初売り 2027」に1件1ページで答える。
# 関西 tools/shin/lists.py・関東 scripts/shin_kanto_lists.py から同じ形で呼ぶ。中身は一覧と同じ行（夜が公式で集めた物）だけ。
def machi_map(mdir):
    """街のページの名前 → /machi/<id>（ごみのページから「この街の家と土地の相場」へ1本）"""
    out = {}
    if not os.path.isdir(mdir): return out
    for f in os.listdir(mdir):
        if not f.endswith(".html"): continue
        try: m = re.search(r"<title>([^<｜|]*?)の地価", open(os.path.join(mdir, f), encoding="utf-8").read(3000))
        except Exception: m = None
        if m: out[m.group(1)] = "/machi/" + f[:-5]
    return out


def _e(s):
    import html as _h
    return _h.escape(str(s or ""), quote=True)


# スーパーの店（名前の頭で見る。「ライフサイクル」「イオンモール」のような別の店は入れない）
_SUPER = re.compile(r"ライフ(?!サイクル|スタイル)|万代|(?:スーパーセンター|メッサ)?オークワ|平和堂|マックスバリュ|イズミヤ|関西スーパー|業務スーパー|KOHYO|西友|ロピア|マルハチ|コープ|阪急オアシス|フレスコ|"
                    r"イトーヨーカドー|ヨークマート|ヤオコー|ベルク|マルエツ|サミット|いなげや|カスミ|東急ストア|京王ストア|オーケー|ベイシア|フレッセイ|とりせん|マミーマート|イオンスタイル|イオン(?!モール|タウン|シネマ|ペット|バイク)")


def _maze(xs, me):
    """同じ会社の店を先に4つまで、そのあと会社が続かないように1つずつ"""
    g = {}
    for x in xs: g.setdefault(_SUPER.match(x["t"]).group(0), []).append(x)
    out = g.pop(me, [])[:4]
    while g:
        for k in list(g):
            out.append(g[k].pop(0))
            if not g[k]: del g[k]
    return out


_KAN = None


def _kan_of(name, region, today):
    """初売りのページの館で、これから閉まる店・開く店。[(日, 種類, 店名, 行き先)]（1/1 月：Bing からいちばん来るのが館の初売りのページで、読んだ後の行き先が一覧だけだった）"""
    global _KAN
    import json
    h0 = os.path.dirname(os.path.abspath(__file__))
    if _KAN is None:
        kp, sd = ((os.path.join(h0, "../kaiten/kansai.json"), os.path.join(h0, "../../links/kaiten")) if region == "関西" else
                  (os.path.join(h0, "../data/kaiten.json"), os.path.join(h0, "../site/kaiten")))
        try: _KAN = (json.load(open(kp, encoding="utf-8"))["items"], sd)
        except Exception: _KAN = ([], sd)
    nm = lambda s: re.sub(r"[\s　・]", "", s or "")
    h = nm(re.sub(r"（.*?）", "", name))
    if len(h) < 5 or _SUPER.match(name): return []
    # 「イオンモール大和」が「イオンモール大和郡山」を拾わないように、館の名前のすぐ後の字を見る
    at = re.compile(re.escape(h) + r"(?=$|[店内本館専の、。（）()|\dB地])")
    out = []
    for x in _KAN[0]:
        if x["d"] < today.isoformat() or x.get("fuzzy") or nm(x["n"]).startswith(h): continue
        if not (at.search(nm(x["n"])) or at.search(nm(x.get("pl")))): continue
        sl = x.get("slug") or x["d"].replace("-", "") + "-" + hashlib.sha1((x["n"] + "|" + x["u"]).encode()).hexdigest()[:6]
        f = os.path.join(_KAN[1], sl + ".html")
        if os.path.exists(f) and "data-moved" not in open(f, encoding="utf-8").read(900): out.append((x["d"], x["k"], x.get("n0") or x["n"], "/kaiten/" + sl))
    return sorted(out)


def _kan_all(name, region, n):
    """館の開店・閉店まとめ（/kaiten/kan-〇〇）がある館は、そこへ1本"""
    h0 = os.path.dirname(os.path.abspath(__file__))
    try: ks = runpy.run_path(os.path.join(h0, "../kaiten/kan.py" if region == "関西" else "kaiten_kan.py"))["KAN"]
    except Exception: return ""
    for k in ks:
        if re.search(k[2], name) and os.path.exists(os.path.join(_KAN[1], f"kan-{k[1]}.html")):
            return f'<a href="/kaiten/kan-{k[1]}" data-k="1件｜館のまとめ">{_e(k[0])}の開店・閉店まとめ<small>これからの{n}店と、最近動いた店</small></a>'
    return ""


def _kan_html(name, region, today):
    xs = _kan_of(name, region, today)
    if not xs: return ""
    nm = re.sub(r"（.*?）", "", name)
    ks = {k for _, k, _, _ in xs}
    hd = f"{nm}で" + ("これから閉まる店" if ks == {"close"} else "これから開く店" if "close" not in ks else "これから閉まる店・開く店")
    w = lambda d: f"{int(d[5:7])}/{int(d[8:])}"
    return (f'<section class="dsec"><h2>{_e(hd)}</h2><div class="drel">'
            + "".join(f'<a href="{u}" data-k="1件｜館の店">{_e(n)}<small>{w(d)} {"閉店" if k == "close" else "期間限定" if k == "pop" else "オープン"}</small></a>' for d, k, n, u in xs[:8]) + _kan_all(name, region, len(xs)) + "</div></section>")


def details(name, items, region, site, machi=None, today=None):
    """一覧の行 → [(path, url, title, desc, data)]。一覧の行には it["sp"]（くわしいページ）を足す"""
    import urllib.parse as _up
    if name == "cake": return []  # 12/6 ケーキの締切は一覧だけ（1件ページは作らない）
    today = today or datetime.date.today()
    machi = machi or {}
    LBL = {"hatsumode": "初詣2027", "hatsuuri": "初売り・福袋2027", "nenmatsu": "年末年始のごみ・役所", "christmas": "クリスマスの催し", "toshikoshi": "除夜の鐘・年越し", "kawaru": "道と電車が変わる日"}[name]
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "photo_ok.json"), encoding="utf-8") as _f: _KNG = set(json.load(_f).get("kisetsu_ng", []))
    out = []
    for it in items:
        it["sp"] = f"/{name}/{it['id']}"
    for it in items:
        n, pf, rows = it["t"], it.get("a") or it["p"], it.get("rows", [])
        rv = {a: b for a, b in rows}
        if "年始の営業" in rv: rv.setdefault("初売り", rv["年始の営業"])  # 12/17 名前を変えた欄も同じに読む
        if name == "hatsuuri":
            title = f"{n}の初売り2027はいつ？元日の営業・福袋{'' if toshiake() else '・閉店時刻'}｜{pf}｜{site}"
            sub = f"{pf}・初売り2027"
            desc = f"{n}の2027年の初売り。元日・1/2：{rv.get('元日・1/2', '公式で確認')}。初売り：{rv.get('初売り', '公式で確認')}。福袋：{rv.get('福袋', '公式で確認')}。"
            # 12/11 初売りの日がまだ出ていない店（8割）は、分かっている「年始の営業時間」を題と説明の頭に（「店名 元日 営業」で探す人に合わせる）
            if ("年始の営業" in rv or not re.search(r"\d", rv.get('初売り', ''))) and re.search(r"\d", rv.get('元日・1/2', '') + rv.get('年始の営業', '')):
                title = f"{n}の年始の営業時間2027｜元日・1/2・1/3は開いてる？初売り・福袋｜{pf}｜{site}"
                desc = f"{n}の2027年の年始の営業。元日・1/2：{rv['元日・1/2']}。" + (f"大晦日の閉店：{rv['閉店時刻']}。" if re.search(r"\d", rv.get('閉店時刻', '')) else "") + "公式の案内で確かめた時間です。"
            if re.match(r"^(スシロー|くら寿司|かっぱ寿司|ガスト・|ココス|ロイヤルホスト|丸亀製麺|デニーズ|和食さと|ラウンドワン)[^（]*（(関西|関東)の店）$", n):  # 1/1 飲食・遊びのチェーンは「初売り・福袋」と呼ばない（katachi.py の GOHAN と同じ）
                title = f"{n}の元日・お正月の営業時間2027｜1/1・1/2・{'1/3は何時から' if toshiake() else '大晦日は何時まで'}｜{site}"
                sub = f"{pf}・お正月の営業時間2027"
                desc = f"{n}の2027年のお正月の営業時間。{rv.get('元日・1/2', '')}。" + (f"大晦日：{rv['閉店時刻']}。" if re.search(r"\d", rv.get('閉店時刻', '')) else "")
            _kk = kore_kara(n, rows) if not hatsu_sumi() else []
            if _kk:
                rows = _kk + rows
                _hs = [x[0][:3] for x in _kk]
                title = f"{n}の{'・'.join(_hs)}の営業時間｜お正月{'・初売り・福袋' if '年始の営業' not in rv else ''}2027｜{pf}｜{site}"
                sub = f"{pf}・お正月の営業時間2027"
                desc = f"{n}の" + "、".join(f"{a}は{b}" for a, b in _kk) + "。" + desc
            if hatsu_sumi():  # 「初売り2027はいつ？」で来た人に、終わった事を題で言う。館は、いま役に立つ閉店・開店を題に
                _ka = _kan_of(n, region, today); _ks = {k for _, k, _, _ in _ka}; _nm = re.sub(r"（.*?）", "", n)
                title = (f"{_nm}で{'閉まる店' if _ks == {'close'} else '開く店' if 'close' not in _ks else '閉まる店・開く店'}（これからの{len(_ka)}店）｜初売り2027は終わりました｜{pf}｜{site}" if _ka else
                         f"{n}の{'お正月の営業時間' if 'お正月の営業時間' in title else '年始の営業' if '年始の営業' in rv else '初売り'}2027（終わりました）｜{pf}｜{site}")
                sub = f"{pf}・終わりました"
                desc = (f"{_nm}でこれから動く店：" + "、".join(f"{x[2]}（{int(x[0][5:7])}/{int(x[0][8:])}）" for x in _ka[:4]) + "。" if _ka else "") + f"{n}の2027年の年始の案内は終わりました。次の予定は、年の終わりごろに公式で出ます。"
        elif name == "nenmatsu":
            # 12/17 PC の目視：中身が「公式で確認」なのに題で「粗大ごみ・役所の休み」をうたっていた → 題は分かっている欄だけ
            _kn = lambda k: (rv.get(k) or "公式で確認") != "公式で確認"
            _tt = "・".join((["最終日・年始の開始"] if _kn("ごみの収集") else []) + [k for k in ("粗大ごみ", "役所の休み") if _kn(k)]) or "公式の案内"
            title = f"{n}の年末年始のごみ収集2026-2027｜{_tt}｜{site}"
            # 12/16 夜の調べ（2330 §4）：「五條市（昨年の案内・2025〜2026）…2026-2027」と年が2つ混ざった題 → 今季が未発表の所は題でそう言う
            if "昨年の案内" in n:
                title = f"{re.sub(r'（.*?）', '', n)}の年末年始のごみ収集｜2026-2027は未発表・昨年の日程｜{site}"
            sub = f"{pf}・年末年始のごみと役所"
            desc = f"{n}の年末年始。ごみの収集：{rv.get('ごみの収集', '公式で確認')}。役所の休み：{rv.get('役所の休み', '公式で確認')}。"
        elif name == "hatsumode":
            title = f"{n}の初詣2027｜大晦日・三が日の参拝時間・交通規制｜{it.get('a') or pf}｜{site}"
            sub = f"{it['p']}・初詣2027"
            desc = f"{n}（{it.get('a') or pf}）の初詣2027。時間：{rv.get('時間', '公式で確認')}。" + (f"車・混雑：{rv['車・混雑']}。" if rv.get('車・混雑') else "")
            _hs2 = [] if sumi(name) else sanpai(rows)
            if _hs2:  # 1/1 夜：三が日に来る人に、終わった大晦日の話が先に出ていた
                rows = _hs2 + rows
                title = f"{n}の初詣2027｜{'・'.join(x[0][:3] for x in _hs2[:2])}は何時まで？参拝時間・交通規制｜{it.get('a') or pf}｜{site}"
                desc = f"{n}（{it.get('a') or pf}）の初詣2027。" + "、".join(f"{a}は{b}" for a, b in _hs2) + "。" + (f"車・混雑：{rv['車・混雑']}。" if rv.get('車・混雑') else "")
        elif name == "toshikoshi":
            title = f"{n}{'' if re.search(r'20\d\d|\d\d[-–〜~]\d\d', n) else ' 2026-2027'}｜大晦日の時間・人数・料金｜{pf}｜{site}"  # 12/16 夜 2330 §4：「カウントダウン2027 2026-2027」と年が重なった
            sub = f"{pf}・除夜の鐘・年越し"
            desc = f"{n}（{it.get('v') or pf}）。12/31の時間：{rv.get('12/31の時間', '公式で確認')}。人数・料金：{rv.get('人数・料金', '公式で確認')}。"
        elif name == "kawaru":
            title = f"{n}はいつから？{rv.get('いつ', '')}｜{it.get('v') or pf}｜{site}"
            sub = f"{pf}{it.get('v') or ''}・変わる日"
            desc = f"{n}。いつ：{rv.get('いつ', '公式で確認')}。{rv.get('どう変わる', '')}"
        else:
            title = f"{n}｜期間・時間・入場料｜{pf}のクリスマス2026｜{site}"
            sub = f"{pf}・クリスマスの催し"
            desc = f"{n}（{it.get('v') or pf}）。期間：{rv.get('期間', '公式で確認')}。時間：{rv.get('時間', '公式で確認')}。入場料：{rv.get('入場料', '公式で確認')}。"
        if name in ("toshikoshi", "hatsumode") and sumi(name):  # 1/1 元日の昼も「大晦日の時間は？」の題のままだった
            title = f"{n}{' 2026-2027' if name == 'toshikoshi' and not re.search(r'20\d\d', n) else 'の初詣2027' if name == 'hatsumode' else ''}（終わりました）｜今回の時間の記録｜{it.get('a') or pf}｜{site}"
            sub, desc = sub + "・終わりました", "終わりました。次の案内は、年の終わりごろに公式で出ます。" + desc
        desc = desc[:150]
        big = '<div class="big">' + "".join(f'<div class="w"><span>{_e(a)}</span><b>{_e(b)}</b></div>' for a, b in rows) + "</div>"
        q = _up.quote(it.get("mq") or f"{n} {pf}")
        act = ('<div class="oact">' + (f'<a class="dbtn" href="{_e(it["u"])}" target="_blank" rel="noopener" data-k="1件｜公式">{_e(it.get("ub") or "公式の案内を見る")} ↗</a>' if it.get("u") else "")
               + f'<a class="dbtn2" href="https://www.google.com/maps/search/?api=1&amp;query={q}" target="_blank" rel="noopener" data-k="1件｜地図">地図アプリで開く</a></div>')
        note = ('<p class="dnote">収集日は地区で違う所が多いので、自分の地区は市区の公式の表で確かめてください。</p>' if name == "nenmatsu" else
                '<p class="dnote">鉄道会社・バス会社・国や市の公式のお知らせをもとにしています。変わることがあるので、使う前に公式のお知らせをご確認ください。</p>' if name == "kawaru" else
                '<p class="dnote">各主催・各店の公式の案内をもとにしています。変わることがあるので、出かける前に公式の案内をご確認ください。「公式で確認」は、まだ確かめられていない所です。</p>')
        # 1/2 初詣の1か所のページに写真が1枚も無かった（一覧にはある）→ おでかけの1件ページと同じ形で先頭に
        ph = ""
        if name == "hatsumode" and it.get("im") and "/" not in it["im"] and it["im"] not in _KNG:  # 桜の時期の写真などは出さない
            ph = f'<figure class="kph"><img src="/assets/ph/{it["im"]}" alt="{_e(n)}" fetchpriority="high" decoding="async"><figcaption>写真：<a href="{_e(it.get("cu") or "")}" target="_blank" rel="noopener">{_e(it.get("cr") or "")}</a></figcaption></figure>'
        html_ = '<section class="dsec osp">' + ph + big + act + note + "</section>"
        if name == "hatsuuri":
            html_ += _kan_html(n, region, today)
            if today < datetime.date(2027, 1, 16): html_ += (f'<section class="dsec"><h2>ネットで買える福袋</h2><div class="oact"><a class="dbtn2" href="{_e(RAKUTEN)}" target="_blank" rel="nofollow noopener sponsored" data-k="1件｜楽天 福袋">楽天市場の福袋2027を見る ↗</a></div>'
                      '<p class="dnote">楽天市場の検索ページです（広告・PR）。</p></section>')
        mk = max((k for k in machi if n.startswith(k) or (it.get("v") or "").startswith(k)), key=len, default="")
        # 12/6 同じ名前の催しが別の元（odekake_more）からも来て2回並んだ → 名前で1つに
        _sn, sibs = {re.sub(r"\s", "", it.get("t", ""))}, []
        for x in items:
            k_ = re.sub(r"\s", "", x.get("t", ""))
            if x is it or x.get("p") != it.get("p") or k_ in _sn: continue
            _sn.add(k_); sibs.append(x)
        _hd = f'{it["p"]}のほかの{ {"nenmatsu": "市区", "hatsumode": "初詣", "kawaru": "変わる予定"}.get(name, LBL.split("・")[0]) }'
        if name == "hatsuuri" and _SUPER.match(it["t"]):  # 12/29 スーパーの年始を見に来た人に百貨店の初売りを8つ並べていた → 元日に開くスーパーを先に
            ake = [x for x in sibs if _SUPER.match(x["t"]) and re.search(r"元日 (?:\S+ )?\d{1,2}:\d\d", x.get("hk", ""))]
            if len(ake) >= 3:
                me = _SUPER.match(it["t"]).group(0)
                sibs, _hd = _maze(ake, me), f'{it["p"]}で元日に開くスーパー'
        if name == "hatsuuri" and _kk:  # 1/1 夜：「ほかの店」の行も、過ぎた元日でなくこれからの日に。その日に開く店を先に
            _x = {id(x): kore_kara(x["t"], x.get("rows", [])) for x in sibs}
            _d1 = _kk[0][0]
            if _SUPER.match(it["t"]): sibs = _maze([x for x in items if x is not it and x.get("p") == it.get("p") and _SUPER.match(x["t"]) and dict(kore_kara(x["t"], x.get("rows", []))).get(_d1, "休み") != "休み"], _SUPER.match(it["t"]).group(0)); _hd = f'{it["p"]}で{_d1}に開くスーパー'
            else: sibs.sort(key=lambda x: dict(_x[id(x)]).get(_d1, "休み") == "休み")
            sibs = [{**x, "hk": "　".join(f"{a} {b}" for a, b in kore_kara(x["t"], x.get("rows", []))[:2]) or x.get("hk", "")} for x in sibs]
        if name == "hatsuuri" and (it.get("p") or "").count("・") >= 2:  # 1/2 何県もの店の頁で「大阪府・京都府・…のほかの初売り」「くら寿司（関西の店）」と長かった → 題と名前を短く
            _hd = _hd.replace(it["p"] + "のほかの初売り", "ほかの店のお正月").replace(it["p"] + "で", "")
            sibs = [{**x, "t": re.sub(r"（(?:関西|関東)の店）$", "", x["t"])} for x in sibs]
        sibs = sibs[:8]
        if sibs:
            html_ += (f'<section class="dsec"><h2>{_e(_hd)}</h2><div class="drel">'
                      + "".join(f'<a href="{x["sp"]}" data-k="1件｜同じ府県">{_e(x["t"])}<small>{_e(re.sub(r"（[^）]*$|[、。・／]+$", "", re.sub(r"[、。・／（(][^、。・／（(]*$", "", x.get("hk", "")[:40])) if len(x.get("hk", "")) > 40 else x.get("hk", ""))}</small></a>' for x in sibs) + "</div></section>")
        rel = [(f"{region}の{LBL}（一覧）", f"/{name}")]
        if mk: rel.append((f"{mk}の家と土地の相場", machi[mk]))
        html_ += ('<section class="dsec"><h2>あわせて見る</h2><div class="drel">'
                  + "".join(f'<a href="{u}" data-k="あわせて：{_e(l)}">{_e(l)}</a>' for l, u in rel) + "</div></section>")
        out.append((f"{name}/{it['id']}", it["sp"], title, desc, {"h1": n, "sub": sub, "html": html_, "js": ""}))
    return out


# ---------- 12/5 owner「10も」：クリスマスプレゼントを年齢で（/present）。中身は燈の data/present.json（楽天市場・レビューが多く評価の高い物） ----------
PRESENT_RAW = "https://raw.githubusercontent.com/oreusa/akari-auto/main/data/present.json"
PCOL = ["#C0504D", "#D9775A", "#E09A3E", "#5FA06A", "#4F86C6", "#8A6BB8", "#B5553C", "#3E6A8A"]


def xmas(): return "10-15" <= (datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))).strftime("%m-%d") <= "12-25"


def _pname(n):
    """楽天の長い商品名（検索の言葉の並び）を、見て分かる短い名前に"""
    n = re.sub(r"＼[^／]{0,40}／|《[^》]{0,40}》|★[^★]{0,40}★|〈[^〉]{0,30}〉|楽天\d+位|送料無料|期間限定|あす楽|ポイント\d+倍|クーポン|\d+%OFF|SALE|セール|即納|公式", " ", n)
    if not xmas(): n = re.sub(r"(?:クリスマス|Xmas|X'mas)(?:ギフト|プレゼント)?", " ", n)
    out = ""
    for w in n.split():
        if len(out) + len(w) > 26 and out: break
        out += (" " if out else "") + w
    return out or n[:26]


def present(jpath, region, site):
    """[(name, url, title, desc, page, items)]。json が無い・少ない時は作らない"""
    import json
    try:
        if jpath and os.path.exists(jpath):
            d = json.load(open(jpath, encoding="utf-8"))
        else:
            import urllib.request
            with urllib.request.urlopen(PRESENT_RAW, timeout=20) as r:
                d = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print("present: 読めない", repr(e)); return []
    its, K = [], {}
    for i, c in enumerate(d.get("cats", [])):
        K[c["key"]] = [c["title"] if xmas() else re.sub(r"（[^）]*クリスマス[^）]*）", "", c["title"]), PCOL[i % len(PCOL)]]
        for x in c["items"]:
            pr = f"{int(x['price']):,}円"; rv = f"★{x['av']:.1f}（{int(x['rc']):,}件）"
            its.append({"t": _pname(x["name"]), "p": "", "a": "", "k": c["key"], "u": x["url"], "ub": "楽天市場で見る（PR）", "nomap": 1,
                        "id": hashlib.sha1((c["key"] + x.get("plain", x["name"])).encode()).hexdigest()[:6],
                        "rows": [["値段", pr], ["レビュー", rv], ["お店", x.get("shop", "")]], "hk": f"{K[c["key"]][0]}・{pr}・{rv}", "d": "", "im": x.get("img", "")})
    if len(its) < 12:
        return []
    n = len(its)
    if not xmas():  # 1/1 クリスマスが終わっても「クリスマスプレゼント2026」のままだった → 一年中の「誕生日・お祝い」に
        return [("present", "/present", f"誕生日プレゼントを年齢で選ぶ｜0歳・1歳・2〜3歳・小学生・ペット（レビューの多い{n}品）｜{site}",
                 f"誕生日やお祝いのプレゼントを年齢と相手で選べるように、楽天市場でレビューが多く評価の高い物を{n}品集めました。値段の安い順。毎日しらべ直しています。",
                 {"h1": "誕生日・お祝いのプレゼント", "sub": f"年齢と相手で選ぶ・レビューの多い{n}品", "K": K, "cnt": "品", "unit": "品", "view": "list",
                  "note": "値段とレビューは楽天市場で調べた時のものです（変わることがあります）。このページの商品へのリンクは広告（PR）です。"}, its)]
    return [("present", "/present", f"クリスマスプレゼント{datetime.date.today().year} 年齢で選ぶ｜0歳・1歳・2〜3歳・小学生・ペット（レビューの多い{n}品）｜{site}",
             f"クリスマスプレゼントを年齢と相手で選べるように、楽天市場でレビューが多く評価の高い物を{n}品集めました。値段の安い順。毎日しらべ直しています。",
             {"h1": "クリスマスプレゼント", "sub": f"年齢と相手で選ぶ・レビューの多い{n}品", "K": K, "cnt": "品", "unit": "品", "view": "list",
              "note": "値段とレビューは楽天市場で調べた時のものです（変わることがあります）。このページの商品へのリンクは広告（PR）です。"}, its)]


# 12/9 同じ店・寺の2重を、数（題の「N店」）を数える前に外す
for _n in ("hatsuuri", "christmas", "toshikoshi", "kawaru"):
    if _n in globals():
        globals()[_n] = (lambda _f: (lambda *a, **k: _dd(_f(*a, **k))))(globals()[_n])
