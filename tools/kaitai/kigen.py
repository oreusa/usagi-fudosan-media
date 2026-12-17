"""12/17 月：補助の「受付中」が締め切りを過ぎても受付中のまま出ていた（夜の点検 C-5：伊丹市 12/11・河内長野市 12/15・町田市 12/11 など）。
本文の「〜まで」「締め切り」の日付がぜんぶ今日より前なら、状態を「受付終了」にする（毎朝の作り直しで自動）。
J_CITY（関西）・kanto_hojo.tsv（関東）を読むどの機械も、この fix_st / fix_j を通す。"""
import re, datetime

_D = re.compile(r"(?:(20\d\d)年)?(\d{1,2})(?:月|/)(末日|末|\d{1,2})日?")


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
    if st != "受付中":
        return st
    k = kigen(tx, today)
    return "受付終了" if k and k < (today or _today()) else st


def fix_j(J, today=None):
    """J_CITY の形 [(市, [(見出し, 本文, 状態, URL), ...]), ...] の状態を直した写しを返す。"""
    return [(c, [(r[0], r[1], fix_st(r[1], r[2], today), *r[3:]) for r in rows]) for c, rows in J]
