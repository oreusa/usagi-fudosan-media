#!/usr/bin/env python3
"""変さがし（12/11 23:46 owner「いいきれないなら いまから仕組み探していけ」）。
ana.py は「月が知っている種類の穴」しか数えない。これは種類を知らなくても「ふつうと違う所」を全ページから拾う機械。
拾った物は月が見て、本当の穴なら 元を直す＋ana.py に1行、穴でなければ tools/allcheck/hen_ok.txt に1行（次から出ない）。
＝きのう無かった「？」だけが毎回出る。
使い方: python3 tools/allcheck/hen.py [links か site の場所] [名前]   → 「？ 変（名前）種類：…」の行。無ければ「○ 変さがし：0」
見る事：①プログラムの字の漏れ ②空の札・空のリンク ③同じ文が1ページに2回 ④曜日の間違い ⑤めずらしい記号（全体で2ページ以下）
        ⑥句読点の崩れ・かっこの片割れ ⑦題が同じページ・題や見出しが空 ⑧終わった日付が「これから」の一覧に残る"""
import re, sys, glob, os, collections, datetime, html as H
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "links")
NAME = sys.argv[2] if len(sys.argv) > 2 else "関西"
OKF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hen_ok.txt")
OK = [l.strip() for l in open(OKF, encoding="utf-8") if l.strip() and not l.startswith("#")] if os.path.exists(OKF) else []
SKIP = re.compile(r"/kyu/|/_old/|/preview|/mihon|/media/|/townnotes/|/v2/|/shots/|/assets/|google[0-9a-f]+\.html")
TODAY = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)
YOBI = "月火水木金土日"
CODE = re.compile(r"undefined|\bNaN\b|\bNone\b|\bnull\b|\[object |\{\{|\}\}|%[sd]\b|\\n|&amp;(?:amp|lt|gt|quot);|Traceback|\bTrue\b|\bFalse\b|\$\{")
PUNC = re.compile(r"。。|、、|、。|。、|（\s*）|「\s*」|\(\s*\)|｜｜|／／|〜〜|：\s*$|^[、。）」]|・$|、$|（$")
EMPTY = re.compile(r"<(b|strong|dd|dt|li|h1|h2|h3|td|th|p)(?: [^>]*)?>\s*</\1>|href=[\"'](?:|#|undefined|null|None)[\"']|src=[\"'](?:|undefined|null|None)[\"']")
DATE = re.compile(r"(?<![0-9/.])(1[0-2]|[1-9])[/月]([12][0-9]|3[01]|[1-9])日?\s*[（(]([月火水木金土日])(?:[・･][祝休])?[）)]")
SYM = re.compile(r"[^\w\s぀-ヿ㐀-鿿０-９Ａ-Ｚａ-ｚ、。・「」（）()！？!?：:／/〜~－\-ー,.％%＆&＋+×円￥¥※『』【】\[\]'’\"“”…→←↑↓★☆♪#＃@＠=＝*＊|｜<>＜＞;；_°℃㎡㎞㍍①-⑳○●◎◆◇■□▲△▼▽〒々〆ヶ♡♥✓✔©®™–—‐−·•›÷―［］]")
def typ(rel):
    return re.sub(r"/[^/]+\.html$", "/*", rel) if "/" in rel else rel
find = collections.defaultdict(list)   # (種類, ページの型) -> [(ファイル, 例)]
def add(kind, rel, ex):
    find[(kind, typ(rel))].append((rel, re.sub(r"\s+", " ", ex).strip()[:70]))
titles = collections.defaultdict(list); symp = collections.defaultdict(set); symex = {}
files = [f for f in glob.glob(BASE + "/**/*.html", recursive=True) if not SKIP.search(f)]
for f in files:
    rel = os.path.relpath(f, BASE)
    raw = open(f, encoding="utf-8", errors="replace").read()
    if 'http-equiv="refresh"' in raw[:1500]: continue
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>|<!--[\s\S]*?-->|<template[\s\S]*?</template>", "", raw)
    m = re.search(r"<title>([\s\S]*?)</title>", raw); t = H.unescape(m.group(1).strip()) if m else ""
    if not t: add("題が空", rel, rel)
    else: titles[t].append(rel)
    if "<h1" in body and re.search(r"<h1[^>]*>\s*</h1>", body): add("見出しが空", rel, rel)
    for m in EMPTY.finditer(body):
        s = m.group(0)
        if 'href="#"' in s or "href='#'" in s:
            if re.search(r"onclick|role=|data-|class=\"[^\"]*(?:btn|tab|top|js)", body[max(0, m.start() - 160):m.end() + 60]): continue
        if re.match(r"<(p|li|td|th|dd|b|strong)", s) and re.search(r"id=|class=", s): continue   # JS が後から入れる箱
        add("空の札・空のリンク", rel, body[max(0, m.start() - 30):m.end() + 20])
    # 見える字を行に
    body2 = re.sub(r"<br\s*/?>", "", body)
    txt = re.sub(r"<(?:/?p|/?div|/?li|/?h[1-6]|/?tr|/?dd|/?dt|/?section|/?td|/?th|/?summary|/?details|/?ul|/?ol|/?table|/?header|/?footer|/?nav|/?main|/?article|/?figure|/?figcaption|/?label|/?button|/?option|/?small)(?: [^>]*)?/?>", "\n", body2)
    txt = H.unescape(re.sub(r"<[^>]+>", "", txt))
    lines = [l.strip() for l in txt.split("\n") if l.strip()]
    seen = collections.Counter()
    for l in lines:
        if CODE.search(l): add("プログラムの字の漏れ", rel, l)
        if PUNC.search(l) and len(l) > 3: add("句読点の崩れ", rel, l)
        if "�" in l: add("文字化け", rel, l)
        if l.count("（") + l.count("(") != l.count("）") + l.count(")") and len(l) < 80 and not re.search(r"^\d+[)）]|[:;]-?[)(]", l): add("かっこの片割れ", rel, l)
        for d in DATE.finditer(l):
            mo, da, yo = int(d.group(1)), int(d.group(2)), d.group(3)
            ys = {TODAY.year}
            if mo < TODAY.month: ys.add(TODAY.year + 1)
            if mo >= 9 and TODAY.month <= 4: ys.add(TODAY.year - 1)
            _y = re.search(r"(20\d\d)年$", l[:d.start()])
            if _y: ys = {int(_y.group(1))}  # 12/31 「2030年12月1日（日）」を今年の曜日とくらべていた
            cand = set()
            for yy in ys:
                try: cand.add(YOBI[datetime.date(yy, mo, da).weekday()])
                except ValueError: add("無い日付", rel, l)
            if cand and yo not in cand and not re.search(r"20(1\d|2[0-5])年|昨年|去年|前回", l): add("曜日の間違い", rel, l[max(0, d.start() - 20):d.end() + 12])
        if len(l) >= 22: seen[l] += 1
        for c in set(SYM.findall(l)):
            symp[c].add(typ(rel)); symex.setdefault(c, (rel, l))
    for l, c in seen.items():
        if c >= 2 and not re.search(r"公式|©|利用規約|プライバシー|NOTE|広告|PR|タップ|もっと見る|地図|保存", l): add("同じ文が1ページに2回", rel, l)
for t, fs in titles.items():
    ts = {typ(x) for x in fs}
    if len(fs) >= 2 and not all(x.startswith("shin/") or ("shin/" + x) in fs for x in fs[1:] + fs[:1]) and len(fs) <= 30:
        real = [x for x in fs if not x.startswith("shin/")]
        if len(real) >= 2: add("題が同じページ", real[0], f"{t}｜{len(real)}枚（{real[1]} ほか）")
for c, ps in symp.items():
    if len(ps) <= 2 and c not in "​️":
        rel, l = symex[c]; add("めずらしい記号", rel, f"「{c}」(U+{ord(c):04X}) {l}")
out = []
for (kind, tp), L in sorted(find.items(), key=lambda x: (x[0][0], -len(x[1]))):
    L = [(r, e) for r, e in L if not any(o in f"{kind}｜{r}｜{e}" for o in OK)]
    if not L: continue
    out.append(f"？ 変（{NAME}）{kind}：{tp} に {len(L)}か所（例 {L[0][0]}「{L[0][1]}」）")
print("\n".join(out) if out else f"○ 変さがし：0（{NAME}・{len(files)}ページ）")
