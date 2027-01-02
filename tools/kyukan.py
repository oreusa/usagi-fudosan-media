"""11/24 休館日の判定（関西・関東おなじ。akari scripts/kyukan.py と同じ中身）。
夜の見回り：11/23（月・祝）の翌日 11/24 は「月曜休館（祝日は開館・翌日休館）」の館が振替で休みなのに、一覧と1件ページが「開催中」のままだった。
→ 決まりで止める：
  dy  = "wd:0123456h"  開く曜日（0=日〜6=土）。h＝祝日は開く＋その代わりに次の平日が休み（翌日休館）
        "2026-11-13,2026-11-14,…"  開く日だけ
  cl  = "-2026-11-24,+2026-11-23"  休む日（-）・開く日（+）を1日ずつ
  dline = カードの日付の文。「（11/16・11/24は休館）」「（11/16・11/24は休み）」も休む日として読む
shin.js の SHIN.shut と同じ答えを返す。"""
import datetime, json, os, re

# 日本の祝日（振替休日を含む）。shin.js の HOL と同じ
HOL = {"2026-11-03", "2026-11-23", "2027-01-01", "2027-01-11", "2027-02-11", "2027-02-23", "2027-03-21", "2027-03-22",
       "2027-04-29", "2027-05-03", "2027-05-04", "2027-05-05", "2027-07-19", "2027-08-11", "2027-09-20", "2027-09-23",
       "2027-10-11", "2027-11-03", "2027-11-23", "2028-01-01", "2028-01-10"}


def _d(x):
    return x if isinstance(x, datetime.date) else datetime.date.fromisoformat(x)


def cl_from_text(dline, year_of):
    """「（11/16・11/24は休館）」→ ["-2026-11-16", "-2026-11-24"]。year_of(month) で年を決める"""
    out = []
    for grp in re.findall(r"([\d/・、,\s]+)は(?:休館|休み|休園|休業|お休み)", dline or ""):
        for mo, da in re.findall(r"(\d{1,2})/(\d{1,2})", grp):
            try:
                out.append("-" + datetime.date(year_of(int(mo)), int(mo), int(da)).isoformat())
            except ValueError:
                pass
    return out


def wd(d):  # 0=日〜6=土
    return (d.weekday() + 1) % 7


def shut(dy, cl, day, extra_cl=()):
    """day に休みなら理由の文（「休館日」曜日の休み・「祝日の翌日で休館」・「休みの日」決まった日の休み）、開いていれば ''。"""
    day = _d(day); t = day.isoformat()
    cls = [c for c in (cl or "").split(",") if c] + list(extra_cl)
    if "+" + t in cls: return ""
    if "-" + t in cls: return "休みの日"
    dy = (dy or "").strip()
    if re.fullmatch(r"\d{4}-\d\d-\d\d(,\d{4}-\d\d-\d\d)*", dy):
        return "" if t in dy.split(",") else "休みの日"
    m = re.fullmatch(r"wd:(\d+)(h?)", dy)
    if not m: return ""
    days, h = m.group(1), m.group(2)
    if h and t in HOL: return ""
    if str(wd(day)) not in days: return "休館日"
    if h:  # 祝日に開けた代わりに、次の平日が休み（11/23 月・祝 → 11/24 火 休館）
        p = day - datetime.timedelta(days=1)
        while p.isoformat() in HOL:
            if str(wd(p)) not in days: return "祝日の翌日で休館"
            p -= datetime.timedelta(days=1)
    return ""


def hyou(r, day):
    """開催日の表（kaisaibi.json の1件）で day に開いているか。True/False。表で決まらない時は None"""
    day = _d(day); t = day.isoformat()
    if not r: return None
    if t in (r.get("yasumi") or []): return False
    if any(a <= t <= b for a, b in (r.get("yasumi_kikan") or [])): return False
    if r.get("days"): return t in r["days"]
    if r.get("from") and t < r["from"] or r.get("to") and t > r["to"]: return False
    if r.get("months"):
        m = r["months"].get(str(day.month))
        if m is None: return True if r.get("yasumi") or r.get("yasumi_kikan") else None  # 表に無い月＝休みの日だけが決まっている月（HIKARIUM の12月）
        return day.day in m
    if r.get("dow"): return "月火水木金土日"[day.weekday()] in r["dow"] or ("祝" in r["dow"] and t in HOL)
    return True if r.get("yasumi") or r.get("yasumi_kikan") else None


def tsugi(r, today, en):
    """12/22 開いていない日に1件ページが「開催中・あと◯日」と出していた → きょう休みなら、次に開く日（無ければ ''）。きょう開いている・分からない時は None"""
    if hyou(r, today) is not False: return None
    d = _d(today); en = _d(en)
    while d < en:
        d += datetime.timedelta(days=1)
        if hyou(r, d): return d
    return ""
def hyou_cl(r, today, st, en, hi=21):
    """12/23 開催日の表の休みが一覧に届かず、土日とも休みの催し（姫路の有本芳水展 12/26・27）が「今週末」に出ていた
    → きょうから hi 日の休む日を、一覧の cl（"-2026-12-26"）の形で返す。"""
    if not isinstance(r, dict): return []
    a, b = _d(today), min(_d(en), _d(today) + datetime.timedelta(days=hi)); o = []
    while a <= b:
        if a.isoformat() >= (st or "") and hyou(r, a) is False: o.append("-" + a.isoformat())
        a += datetime.timedelta(days=1)
    return o
def tomo(r1, r2, a, b):
    """12/27 「同じ時期のおでかけ」に、その日は両方とも閉まっている館が出ていた（1/3・1/4 の缶バッジの横に、1/4 まで休館の科学館）
    → a〜b のうち、開催日の表でどちらも休みでない日が1日でもあれば True。長く重なる物は調べなくても True"""
    a, b = _d(a), _d(b)
    if (b - a).days > 31: return True
    return any(hyou(r1, d) is not False and hyou(r2, d) is not False for d in (a + datetime.timedelta(days=i) for i in range((b - a).days + 1)))


def betsu(price):
    """12/27 「参加無料（入館料は別）」の催しに「無料」の札が付き、無料だけの一覧にも出ていた → 入るのにお金が要る催しなら True"""
    return bool(re.match(r"(?:参加)?無料", price or "") and re.search(r"入館料|入園料|入城料|入場料|観覧料|入山料", price))


def yasumi_bun(r, today, st, en):
    """12/23 休みの日を表に持っているのに1件ページに書いていなかった（46枚。テート美術館 ターナー展の年末の休みなど）→「月曜（1/11は開く）、12/28〜1/4」の1行にする。
    開く日の方が少ない催し・これからの休みが無い催しは ""。"""
    if not isinstance(r, dict) or r.get("days") or r.get("dow"): return ""
    a, b = max(_d(today), _d(st) if st else _d(today)), _d(en); one = datetime.timedelta(days=1)
    zen = [a + one * i for i in range((b - a).days + 1)]
    iso = set(r.get("yasumi") or []); kk = r.get("yasumi_kikan") or []
    off = [d for d in zen if d.isoformat() in iso or any(x <= d.isoformat() <= y for x, y in kk)]
    if not off or len(off) * 2 > len(zen): return ""
    shu, ake = [], []
    for w in range(7):
        al = [d for d in zen if d.weekday() == w]; op = [d for d in al if d not in off]
        if len(al) - len(op) >= 3 and len(op) <= 4 and len(op) * 3 <= len(al): shu.append(w); ake += op
    nokori = [d for d in off if d.weekday() not in shu]
    g = []
    for d in sorted(nokori):
        if g and d - g[-1][1] == one: g[-1][1] = d
        else: g.append([d, d])
    for x in g:   # 年末年始のような続いた休みは、両はしの曜日の休みも入れて書く（「12/29〜1/3」ではなく「12/28〜1/4」）
        if x[1] - x[0] >= one * 2:
            while x[0] - one in off: x[0] -= one
            while x[1] + one in off: x[1] += one
    for i in range(len(g) - 1, 0, -1):
        if g[i][0] <= g[i - 1][1] + one: g[i - 1][1] = max(g[i][1], g[i - 1][1]); del g[i]
    md = lambda d: f"{d.month}/{d.day}"
    nado = len(g) > 6; g = g[:4] if nado else g
    o = []
    if shu: o.append("・".join("月火水木金土日"[w] for w in shu) + "曜" + (f"（{'・'.join(md(d) for d in sorted(ake))}は開く）" if ake else ""))
    o += [md(x) if x == y else f"{md(x)}{'・' if y - x == one else '〜'}{md(y)}" for x, y in g]
    # 表にあるのが近い日だけの長い催しは、それで全部とは書かない
    return "、".join(o) + ("など（くわしくは公式で）" if nado else "（ほかの休みは公式で）" if not shu and b - off[-1] > one * 60 else "")


def _shimekiri():
    """申し込みの締め切りの表（関西 tools/shimekiri.json・関東 data/shimekiri.json）。{催しの名前: "2027-01-15"／"済"＝埋まった／""＝締め切りは一部だけの話}
    kaisaibi.json とは分ける：あちらは名前があるだけで「開く日だけの催し」と読む所がある"""
    global _SK
    if _SK is None:
        _SK = {}; h = os.path.dirname(os.path.abspath(__file__))
        for f in (os.path.join(h, "shimekiri.json"), os.path.join(h, "..", "data", "shimekiri.json")):
            if os.path.exists(f):
                with open(f, encoding="utf-8") as fp: _SK = {re.sub(r"\s+", "", k): v for k, v in json.load(fp).items()}
                break
    return _SK


_SK = None


def mosu_sumi(name, today):
    """12/23 申し込みが要る催しの受付が終わったか。終わった催しは一覧に並べない"""
    m = _shimekiri().get(re.sub(r"\s+", "", name or ""))
    return bool(m) and (m == "済" or _d(m) < _d(today))


def mosu_bun(name, today):
    """1件ページの「申し込み」の欄の文。締め切りの無い催しは "" """
    m = _shimekiri().get(re.sub(r"\s+", "", name or ""))
    if not m: return ""
    if m == "済": return "受付は終わりました"
    d = _d(m)
    if mosu_sumi(name, today): return f"受付は{d.month}月{d.day}日で終わりました"
    return f"{d.month}月{d.day}日（{'月火水木金土日'[d.weekday()]}）まで"


def park_bun(p):
    """12/24 夜の変さがし：「駐車場はありです」「駐車場は駐車場ありです」「駐車場はなしです」「駐車場は能登川支所を利用です」→ 人が書く文にする（関西・関東で同じ）"""
    p = (p or "").strip().rstrip("。")
    if not p: return ""
    m = re.fullmatch(r"(?:専用の?)?(?:駐車場)?(あり|なし)(?:[（(]([^（）()]*)[）)])?", p)
    if m:
        bun = "駐車場があります" if m.group(1) == "あり" else "専用の駐車場はありません" if p.startswith("専用") else "駐車場はありません"
        return bun + (f"（{m.group(2)}）" if m.group(2) else "") + "。"
    m = re.match(r"(?:(専用)(?:の?駐車場)?|駐車場)?(なし|あり)[、。・](.+)", p)
    if m:
        bun = "駐車場があります。" if m.group(2) == "あり" else f"{'専用の' if m.group(1) else ''}駐車場はありません。"
        nokori = m.group(3)
        return bun + (nokori if re.search(r"(?:ません|です|ます|ください)$", nokori) else f"案内：{nokori}") + "。"
    if re.search(r"(?:ません|です|ます|ください)$", p): return (p if p.startswith("駐車場") or re.match(r"[^、。]{1,8}は", p) else f"駐車場は{p}") + "。"
    if re.search(r"(?<!に)あり$", p) and not re.search(r"[、。]", p): return p[:-2] + ("があります。" if re.search(r"駐車場(?:案内)?あり$|スペースあり$", p) else "の駐車場があります。" if re.search(r"台あり$", p) else "があります。")
    if re.search(r"にあり$", p) and not re.search(r"[、。]", p): return p[:-2] + "駐車場があります。"
    if re.search(r"(?:利用|案内)$", p) and not re.search(r"[、。]", p): return (f"{p}します。" if "駐車場" in p or re.match(r"[^、。]{1,8}は", p) else f"駐車場は{p}します。") if re.search(r"を(?:利用|案内)$", p) else f"駐車場の案内：{p}。"
    if "駐車場" not in p and not re.search(r"[、。]", p) and re.match(r"(?:約?[\d,]+(?:〜[\d,]+)?台|無料|有料|1回|1日|普通車[\d,]+)", p): return f"駐車場は{p}です。"
    return f"駐車場の案内：{p}。"


_HANA = re.compile(r"(?<!い)ばら園|(?<!い)バラ園|ローズ|チューリップ|ぼたん|牡丹|水仙|ロウバイ|蝋梅|菜の花|菜な畑|植物|フラワー|ポインセチア|椿|桜まつり|桜並木|梅林|梅まつり|盆梅|梅花|花まつり|花の|花畑|花展|花絵|冬芽|あじさい|ひまわり|コスモス")
_IKIMONO = re.compile(r"レプタイル|爬虫|自然観察会|動物|どうぶつ|牧場|水族|いきもの|生きもの|生き物|アドベンチャーワールド|ひつじ|カピバラ|ペンギン|野鳥|探鳥|深海|さかな|昆虫|パンダ|アニマル|イルカ|サファリ|アクアリウム")


# 1/2 「ハイキュー!! カフェ」「初不動」「野鳥の観察会」が 光・イルミ に入っていた（説明の「点灯」「夜」を読んでいた）→ 題に光の言葉がある物だけ
_HIKARI = re.compile(r"ルミ|燈籠|万燈|イルミ|ライト|Ligh?t|LIGHT|ルミナ|ルーチェ|ILLUM|Illum|灯|あかり|明かり|ランタン|光の|光旅|光を|光源|ひかり|HIKARI|ナイト|NIGHT|Night |ツリー|ホタル|氷柱|夜桜|夜の特別|シャンデリア|瑠璃絵|ガーデン|Garden|GARDEN|Wonder|WONDER|Glow|SPARKLE|Rainbow|シナスタジア|クリスマス")


# 1/2 どんど焼き・とんど焼きがグルメ（「焼き」を読んでいた）、出初式・だるま市・梅林・スキー場がスポットだった → 題で決まる物は先に決める
_TSUYOI = ((r"[とど]んど|どんと[焼祭]|トンド|左義長|出初式|だるま市|初市|ダイコク市|えびす|えべっさん|[初十]日?戎|神事|節分会|節分祭|豆まき|修正会|法要|初弘法|初天神|初大師|初薬師|初不動|縁日|凧あげ大会|[釿斧]始|やぶさめ|酒祭|山焼き|裸踊り|大根焚き|五大力|潮神楽|船祝い|船おろし", "fes"),
           (r"梅林|観梅|冬ぼたん|梅つくし|水仙", "flower"), (r"探鳥会|野鳥観察", "animal"),
           (r"スキー場|スケート|アイスリンク|スノーパラダイス|雪遊び|雪・そり|かまくらあそび|スノーシュー|かんじき|むかし遊び|正月遊び|凧を|工作|教室", "play"),
           (r"コンサート|オペラ|歌舞伎|(?<!サーカス )(?<!橿原)(?<!西宮)公演|お笑い|窯跡", "art"), (r"カフェ(?!レース)|駅弁大会|デュ・ショコラ", "food"))


def bunrui(k, t, month):
    """催しの種類の読み違いを直す（1/2：「公園」が花、「ふれあい」がいきもの、「ツリーイング」がクリスマス、正月の仮装がハロウィンになっていた）。
    題にその種類の言葉が無ければ、題の言葉から選び直す。k＝機械の答え・t＝題・month＝今の月"""
    ok = {"light": _HIKARI.search(t) and not re.search(r"ペンギン|カフェ|POP UP|展$", t),
          "flower": _HANA.search(t) and not re.search(r"花のお江戸|花の郷", t), "animal": _IKIMONO.search(t) and not re.search(r"いちご", t),
          "hallo": month in (9, 10, 11), "xmas": re.search(r"クリスマス(?!ローズ)|X'?mas|サンタ", t, re.I) and not re.search(r"イルミ", t) or month in (11,)}
    if k != "quest" and not re.search(r"展$|展[（(]|イルミ|ライトアップ", t):
        for pat, new in _TSUYOI:
            if re.search(pat, t): return new
    if ok.get(k, True): return k
    if _IKIMONO.search(t) and not re.search(r"いちご|野鳥の巣箱", t): return "animal"
    for pat, new in ((r"イルミ|ライトアップ|シャンデリア|光の", "light"), (r"クリスマスローズ", "flower"), (r"カフェ|いちご|屋台|フェスin|料理|グルメ", "food"), (r"展$|展[（(]|岡倉天心|アート|演劇|伝統芸能", "art"),
                     (r"まつり|祭|十日戎|初不動|とんど|どんど|パレード|初神楽|ねぶた|縁日|七福神", "fes"), (r"体験|夜空|星空|茶会|づくり|作り|遊び|あそぼ|凧|ツリーイング|見学|ようちえん|くらぶ|気球|KidZania|クラフト|足湯", "play")):
        if re.search(pat, t, re.I): return new
    return "spot"


# 1/2 時間の欄に、もう過ぎた日だけの案内（「12/31は18:00まで」「12/26・27は10:00から」）が残っていた → その区切りだけ外す。きょう・これからの日と「〇日から」は残す
_SUGI = re.compile(r"(^|[（(。、])((?:\d{1,2}/\d{1,2}(?:[（(][月火水木金土日・祝]+[)）])?)(?:[・〜～](?:\d{1,2}/)?\d{1,2}(?![:：\d]))*)は(?!じ)[^、。（）()]*(?=[、。）)]|$)")


def sugi(t, today=None):
    import datetime as _dt
    today = today or (_dt.datetime.utcnow() + _dt.timedelta(hours=9)).date()
    if "/" not in (t or ""): return t
    # 1/2 「時間」の欄に日にちだけ（「11/13〜1/5」「12/14〜1/31」）が出ていた → 時刻が1つも無い日付だけの文は、日程の欄と同じなので出さない
    if re.fullmatch(r"(?:点灯)?[\d/年月日〜～・、（）()土祝火水木金\s]+(?:、?(?:今季終了|会期終了|詳細は主催発表))?", t): return ""
    def r(m):
        ds = re.sub(r"[（(][^）)]*[）)]", "", m.group(2)); mo = d = 0
        for a, b in re.findall(r"(?:(\d{1,2})/)?(\d{1,2})", ds): mo, d = int(a or mo), int(b)
        y = today.year + (1 if today.month >= 9 and mo <= 6 else -1 if today.month <= 3 and mo >= 9 else 0)
        try: return m.group(1) + "\0" if _dt.date(y, mo, d) < today else m.group(0)
        except ValueError: return m.group(0)
    n = _SUGI.sub(r, t); n = _SUGI.sub(r, n)
    if "\0" not in n: return t
    n = re.sub(r"\0[、。]?", "", n); n = re.sub(r"[、。](?=[）)])", "", n); n = re.sub(r"[（(][）)]", "", n); n = re.sub(r"([（(])[、。]+", r"\1", n)
    n = re.sub(r"[、。]{2,}", "。", n).strip("、 ")
    if not t.endswith("。"): n = n.rstrip("。")
    return n if re.search(r"\d", n) else t
