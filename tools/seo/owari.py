"""12/26 1件ページ（/o/）の文の中の、もう過ぎた締め切りや一部だけの期間に「（終わりました）」を付ける。
「前売りの販売は12月25日まで」「12月25日まではツリーも点灯」が、26日になってもこれからの事のように読めた（35枚）。日付は毎日の作り直しで見るので手で直さない。
usuku_kisetsu.py の始めに毎回通る。関東 scripts/owari.py は写し（両方直す）。
付け方：「〜まで。」「〜まで、」のように切れる所はすぐ後ろ。「〜までは／までの／までに …」と続く文は、後ろに別の日付があれば次の「、・」の前、無ければ文の終わり。"""
import datetime, glob, os, re

D = r"(?:(?P<y{0}>20\d\d)[年/])?(?<![\d/])(?P<m{0}>\d{{1,2}})(?:/|月)(?P<d{0}>\d{{1,2}})日?(?![\d/])(?:\s*[（(][^（）()]{{1,4}}[）)])?(?:\s*(?:午前|午後)?\d{{1,2}}(?::\d\d|時(?:\d+分)?))?"
P = re.compile(D.format(1) + r"\s*(?:[（(](?:必着|消印有効)[）)])?\s*(?:まで|必着|締切|締め切り)|[〜～]\s*" + D.format(2) + r"(?!\s*(?:から|[〜～]))")
DATE = re.compile(r"\d{1,2}(?:/|月)\d{1,2}(?!\d)")
SKIP = re.compile(r"終わ|終了|でした|ました|昨年|去年|前回|過ぎ|受付中")


def _hi(m, today):
    k = "1" if m.group("m1") else "2"
    y, mo, d = m.group("y" + k), int(m.group("m" + k)), int(m.group("d" + k))
    y = int(y) if y else today.year + (1 if today.month >= 10 and mo <= 6 else -1 if today.month <= 3 and mo >= 10 else 0)
    try: return datetime.date(y, mo, d)
    except ValueError: return None


def bun(s, today):
    """1つの文（。の前まで）を直す"""
    if SKIP.search(s): return s
    for m in reversed(list(P.finditer(s))):
        h = _hi(m, today)
        if not h or not 0 < (today - h).days <= 60: continue
        a, b = s[:m.end()], s[m.end():]
        if re.match(r"\s*(?:[のはに]|から|受付|延長)(?!て)", b) and not re.match(r"に?(?:なり|なっ)", b):
            if DATE.search(b):
                k = re.search(r"[、・]", b); i = k.start() if k else len(b)
                s = a + b[:i] + "（終わりました）" + b[i:]
            else: s = s + f"（{'受付は' if re.search('申込|申し込|予約|応募', s) else ''}{h.month}月{h.day}日で終わりました）"
        elif a.count("（") > a.count("）"): s = a + "・終わりました" + b   # もうかっこの中
        else: s = a + "（終わりました）" + b
    return s


def text(t, today): return "。".join(bun(x, today) for x in t.split("。"))


# script・style・ほかのページへのリンク・題は触らない。その間の文だけ直す
TOK = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<a\b.*?</a>|<title\b.*?</title>|<h1\b.*?</h1>|<[^>]+>)", re.S)


def page(h, today):
    if "data-ended=" in h or "data-hazure=" in h: return h
    kae, out = {}, TOK.split(h)
    for i in range(0, len(out), 2):
        if "まで" not in out[i] and not re.search(r"必着|締|[〜～]", out[i]): continue
        n = text(out[i], today)
        if n != out[i]: kae[out[i].strip()] = n.strip(); out[i] = n
    for i in range(1, len(out), 2):   # 検索に渡す「よくある質問」も画面と同じ文にする
        if kae and "ld+json" in out[i][:60]:
            for a, b in kae.items():
                if len(a) >= 12: out[i] = out[i].replace(a, b)
    return "".join(out)


def run(base, today=None):
    today = today or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date(); n = 0
    for p in glob.glob(os.path.join(base, "o", "*.html")) + glob.glob(os.path.join(base, "shin", "o", "*.html")):
        h = open(p, encoding="utf-8", errors="ignore").read(); x = page(h, today)
        if x != h: open(p, "w", encoding="utf-8").write(x); n += 1
    print("過ぎた締め切りに「終わりました」:", n, "枚")
