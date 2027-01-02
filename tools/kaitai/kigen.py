"""12/17 月：補助の「受付中」が締め切りを過ぎても受付中のまま出ていた（夜の点検 C-5：伊丹市 12/11・河内長野市 12/15・町田市 12/11 など）。
本文の「〜まで」「締め切り」の日付がぜんぶ今日より前なら、状態を「受付終了」にする（毎朝の作り直しで自動）。
J_CITY（関西）・kanto_hojo.tsv（関東）を読むどの機械も、この fix_st / fix_j を通す。"""
import re, datetime

_D = re.compile(r"(?:(20\d\d)年)?(\d{1,2})(?:月|/)(末日|末|\d{1,2})日?(?:（[月火水木金土日](?:・祝)?）)?")  # 12/25 「12月28日（月）まで」（四條畷市）が読めていなかった


def _today():
    return (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).date()


def kigen(tx, today=None):
    """本文の中の締め切りの日（いちばん遅い物）。無ければ None。"""
    today = today or _today()
    fy = today.year if today.month >= 4 else today.year - 1
    best = None
    for m in _D.finditer(tx or ""):
        after = tx[m.end():m.end() + 8]; before = tx[max(0, m.start() - 2):m.start()]
        if not (re.match(r"[）)]?(まで|が締め切り|が締切|締め切り|締切|必着|が期限)", after) or "〜" in before or "～" in before):
            continue
        if re.match(r"[）)]?まで(?:は|が|の間)?、?(?:窓口[はが])?(?:お正月)?(?:お?休|閉)", tx[m.end():m.end() + 18]):
            continue  # 1/2 神戸市「窓口は1月3日まで休み」を締め切りに数えていた
        y, mo, d = m.group(1), int(m.group(2)), m.group(3)
        if not 1 <= mo <= 12:
            continue
        y = int(y) if y else (fy if mo >= 4 else fy + 1)
        if d.startswith("末"):
            nx = datetime.date(y + (mo == 12), mo % 12 + 1, 1); dt = nx - datetime.timedelta(days=1)
        else:
            try:
                dt = datetime.date(y, mo, int(d))
            except ValueError:
                continue
        # 「〜」の左側（受付の始まり）は締め切りではない
        if tx[m.end():m.end() + 1] in "〜～":
            continue
        best = dt if best is None or dt > best else best
    return best


def fix_st(tx, st, today=None):
    if st not in ("受付中", ""):  # 12/25 状態が空の加古川市も締め切りを過ぎたら終わりにする
        return st
    k = kigen(tx, today)
    return "受付終了" if k and k < (today or _today()) else st


def fix_tx(tx, today=None):
    """12/25 丹波市：補助が2種類あり、片方（上限160万円）だけ12/25で終わる → 過ぎた締め切りの「受付は〇日まで」を「〇日で終わりました」に。"""
    today = today or _today()
    def r(m):
        k = kigen(m.group(2) + "まで", today)
        return f"{m.group(1)}{m.group(2)}で終わりました" if k and k < today else m.group(0)
    return re.sub(r"((?:受付|申し込み|申請|募集)は)((?:20\d\d年)?\d{1,2}月(?:末日|末|\d{1,2}日)(?:（[月火水木金土日](?:・祝)?）)?)まで(?:（予算[^）]*）|、[^。）]*)?(?=[）。（]|$)", r, tx or "")


def fix_j(J, today=None):
    """J_CITY の形 [(市, [(見出し, 本文, 状態, URL), ...]), ...] の状態を直した写しを返す。"""
    return [(c, [(r[0], fix_tx(r[1], today), fix_st(r[1], r[2], today), *r[3:]) for r in rows]) for c, rows in J]


def itsu(tx, today=None):
    """よくある質問「いつまで申し込めますか？」の答え。12/27 締め切りが本文にあるのに「公式で確認を」とだけ答えていた（大阪市 12/28 など）"""
    today = today or _today()
    k = kigen(tx, today)
    if not k or k < today:
        return "いまは受付中です。締め切りと残りの予算は、市の公式ページでご確認ください。"
    s = f"{k.year}年{k.month}月{k.day}日までです。予算に達すると、その前に終わる事があります。"
    if (k - today).days <= 10:
        s += "締め切りが近いので、書類のそろえ方と窓口の開いている日を、先に市の窓口へ聞いてください。"
    return s


def saisho(tx, ended, today=None):
    """最初の画面の1行「申し込みは1月29日（金）まで」。1/2 堺市は締め切りが本文にあるのに、最初の画面は「受付中」だけだった"""
    today = today or _today()
    k = None if ended else kigen(tx, today)
    if not k or k < today:
        return ""
    return f"申し込みは{k.month}月{k.day}日（{'月火水木金土日'[k.weekday()]}）まで"
