"""12/5 owner「対策できることは全てやれ」。sm-status（Googlebot の目）で、季節の1件ページ（初詣・初売り・変わる・クリスマス・年末年始・年越し）の
多くが本文600字未満＝薄い と出た（関西144・関東121）。Google 11月コアアップデートで落ちた型。
本文が600字未満のページは noindex,follow・サイトマップから外す。ページは残す（人は開ける）。中身が増えれば次に回した時に自動で戻る。
使い方: python3 usuku_kisetsu.py <links か site> <ホスト>   例: links kansai.townnote.app
関西 usagi tools/seo/usuku_kisetsu.py ＝ 関東 akari scripts/usuku_kisetsu.py（写し。片方を直したら cp）"""
import os, re, sys
R, HOST = sys.argv[1], sys.argv[2]
# 12/26 もう過ぎた締め切り・「12/25までのツリー」に「（終わりました）」を付ける（owari.py）
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import owari
owari.run(R)
SEGS = ("hatsumode", "hatsuuri", "kawaru", "christmas", "nenmatsu", "toshikoshi", "kaiten", "o")  # 12/13 開店1店・おでかけ1件も（自前の字が中央290字・夜が書き足せば自動で戻る）
META = '<meta name="robots" content="noindex,follow" data-usuku="k">'
# 12/26 年末年始に店や寺の名前で探す人は Bing から着いていた（三宮オーパ2・西宮阪急の年始の営業時間、神戸ラピスホールの除夜の鐘）のに、初売りの1店 約1,170枚は
# 全部の検索から外れていた。薄いと困るのは Google の評価だけ → この3つは googlebot だけの noindex にし、全部入りのサイトマップ（Bing・IndexNow 用）には残す
META_G = META.replace('name="robots"', 'name="googlebot"')
# 12/30 店の名前で探す人は Bing から来るのに、開店・閉店の1店 117/423枚（関西）が全部の検索から外れていた（コムサ和泉など閉店の店も）→ 開店も Google だけ外す
GDAKE = ("hatsuuri", "toshikoshi", "hatsumode", "kaiten")
dup = set()  # 同じ店の2枚目は、どの検索にも出さない
MIN = 600
def text_len(s):
    b = re.sub(r"<script.*?</script>|<style.*?</style>|<nav.*?</nav>|<footer.*?</footer>", "", s, flags=re.S | re.I)
    return len(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b)).strip())
# 12/11 Google は表紙まで「読んだが登録しない」。数えると季節の1件は「そのページだけの字」が中央139字（初売り494枚・どれも楽天の広告リンク付き）
# ＝広告だけ違う同じページの山に見える。全体の字数ではなく「ほかの2枚までにしか出ない文」の字数（自前の字）で決める：自前 OWN_MIN 字未満は薄い。
# 12/17 Google は関西・関東とも0枚登録（表紙も「クロール済み・未登録」）。Google に出すのは自前の字が400字以上の厚い1件だけにし、残りは noindex で待たせる（書き足されれば自動で戻る）
OWN_MIN = 400
import collections
_cnt = collections.Counter(); _segs = {}; _O = [False]
# 12/22 おでかけ1件：近くの宿（PR）・ほかの催しの名前・公式の紹介文の引き写しまで「自前の字」に数え、自分の文が無い19枚が検索に出ていた → その段は数えない
_YOSO = re.compile(r"<h[23][^>]*>[^<]*(?:近くの宿|近くのホテル|同じ時期に開かれる|ほかのおでかけ|この街の数字|次の一歩|公式ページの紹介).*?(?=<h[23][ >]|</main>|<footer|</body>)", re.S)
def _seg_list(s):
    if _O[0]: s = _YOSO.sub(" ", s)
    b = re.sub(r"<(script|style|svg|noscript)[^>]*>.*?</\1>", "", s.replace(META, ""), flags=re.S | re.I)
    return [x.strip() for x in re.split(r"<[^>]+>", b) if len(x.strip()) >= 8]
for seg in SEGS:
    _O[0] = seg == "o"
    for base in (os.path.join(R, seg), os.path.join(R, "shin", seg)):
        if not os.path.isdir(base): continue
        for f in os.listdir(base):
            if not f.endswith(".html") or f == "index.html": continue
            p = os.path.join(base, f); _segs[p] = _seg_list(open(p, encoding="utf-8").read())
            if f.startswith("kan-"): continue  # 12/27 館のまとめは1店のページの文をくり返す。数えると1店の側が薄く見えて一覧から落ちた
            for x in set(_segs[p]): _cnt[x] += 1
def own_len(p):
    return sum(len(x) for x in _segs.get(p, []) if _cnt[x] <= 2)
thin, keep = set(), set()
for seg in SEGS:
    for base in (os.path.join(R, seg), os.path.join(R, "shin", seg)):
        if not os.path.isdir(base): continue
        for f in os.listdir(base):
            if not f.endswith(".html") or f == "index.html": continue
            p = os.path.join(base, f); s = open(p, encoding="utf-8").read()
            u = f"{seg}/{f[:-5]}"
            if text_len(s.replace(META, "")) < MIN or own_len(p) < OWN_MIN:
                thin.add(u)
                if seg in GDAKE:
                    t = s.replace(META, "").replace(META_G, "")
                    if 'name="robots"' not in t: t = t.replace("</head>", META_G + "</head>", 1)
                    if t != s: open(p, "w", encoding="utf-8").write(t)
                    continue
                if 'name="robots"' not in s: open(p, "w", encoding="utf-8").write(s.replace("</head>", META + "</head>", 1))
            else:
                keep.add(u)
                if META in s or META_G in s: open(p, "w", encoding="utf-8").write(s.replace(META, "").replace(META_G, ""))
# 12/5 府県ごとの紅葉・イルミの一覧（/koyo-nara 等）も、載る物が1〜2件だと本文が175〜560字で薄い → 同じ扱い（親の /koyo・/illumination は外さない）
for sd, f in [(d, f) for d in (R, os.path.join(R, "shin")) if os.path.isdir(d) for f in sorted(os.listdir(d))]:  # 関西は links/shin/・関東は site/ の直下
    if not re.fullmatch(r"(koyo|illumination)-[a-z]+\.html", f) or f == "illumination-muryo.html": continue
    p = os.path.join(sd, f); s = open(p, encoding="utf-8").read(); u = f[:-5]
    if text_len(s.replace(META, "")) < MIN:
        thin.add(u)
        if 'name="robots"' not in s: open(p, "w", encoding="utf-8").write(s.replace("</head>", META + "</head>", 1))
    else:
        keep.add(u)
        if META in s: open(p, "w", encoding="utf-8").write(s.replace(META, ""))
# 12/5 総点検：同じ店の開店1店ページが2枚ずつ（公式と PR TIMES の両方から入る）＝同じ題。古い方（番号の小さい方）を残し、ほかは noindex・サイトマップから外す
seen = {}
for d in (os.path.join(R, "kaiten"), os.path.join(R, "shin", "kaiten")):
    if not os.path.isdir(d): continue
    for f in sorted(os.listdir(d)):
        if not re.fullmatch(r"\d{8}-[0-9a-f]{6}\.html", f): continue
        p = os.path.join(d, f); s = open(p, encoding="utf-8").read()
        m = re.search(r"<title>([^<]+)</title>", s); u = "kaiten/" + f[:-5]
        if not m: continue
        k = m.group(1).strip()
        if seen.get(k, u) != u:
            thin.add(u); dup.add(u)
            if 'name="robots"' not in s: open(p, "w", encoding="utf-8").write(s.replace("</head>", META + "</head>", 1))
        else:
            seen[k] = u
# 12/5 総点検＋owner「月が決めろ」：街・実家の型ページ（関西374・関東659＝全体の約4割）は国の統計を入れ替えた同じ型で、検索から来た人はほぼ0。
# Google 11月コアアップデートで落ちる型 → 全部 noindex,follow・サイトマップから外す（人は今までどおり開ける）。戻す時は KATA_OFF = True
KATA_OFF = False
for seg in (() if KATA_OFF else ("machi", "jikka")):
    for d in (os.path.join(R, seg), os.path.join(R, "shin", seg)):
        if not os.path.isdir(d): continue
        for f in os.listdir(d):
            if not re.fullmatch(r"[a-z]+-\d+\.html", f): continue
            p = os.path.join(d, f); s = open(p, encoding="utf-8").read(); thin.add(f"{seg}/{f[:-5]}")
            if 'name="robots"' not in s: open(p, "w", encoding="utf-8").write(s.replace("</head>", META + "</head>", 1))
rm = 0
for sm in ("sitemap.xml", "sitemap-all.xml", "sitemap-main.xml"):
    p = os.path.join(R, sm)
    if not os.path.exists(p): continue
    x = open(p, encoding="utf-8").read(); y = x
    # 12/26 作る係が2つ同時に走ると、同じ住所の行が両方から入り2行になる（初売り 921枚）→ 先の1行だけ残す
    _mita = set()
    y = re.sub(r"<url>\s*<loc>([^<]+)</loc>.*?</url>\s*", lambda m: "" if m.group(1) in _mita else (_mita.add(m.group(1)) or m.group(0)), y, flags=re.S)
    for u in thin:
        if sm != "sitemap-main.xml" and u.split("/")[0] in GDAKE and u not in dup: continue  # Google に渡してあるのは main だけ
        y = re.sub(r"<url>\s*<loc>https://" + re.escape(HOST) + "/" + re.escape(u) + r"/?</loc>.*?</url>\s*", "", y, flags=re.S)
    if y != x: rm += x.count("<url>") - y.count("<url>"); open(p, "w", encoding="utf-8").write(y)
print(f"季節の1件ページ：薄い {len(thin)}枚 noindex・サイトマップから {rm}行外した／中身あり {len(keep)}枚")

# 12/22 20:35 の回が保存できずに終わっていた：この回が作った新しい開店ページ（links/kaiten の未登録の物）を保存の対象に入れておらず、
#   同じ頃に kaiten-collect が同じページを保存すると、取り込みが「上書きされる」と止まって、その回の数字もページも全部消えた → 保存の対象に入れる（同じ名前はいま作った物を残す）
if os.environ.get("GITHUB_ACTIONS"):
    import subprocess
    r = subprocess.run(["git", "ls-files", "--others", "--exclude-standard", os.path.join(R, "kaiten")], capture_output=True, text=True)
    new = r.stdout.split()
    if new:
        subprocess.run(["git", "add", "--"] + new)
        print(f"新しい開店ページを保存の対象に入れた {len(new)}枚")

# 12/24 関東だけ：サイトマップの更新日を本当に中身が変わった日にする（関西は tools/sitemap_dates.py がする）。同じ場所に sitemap_hi.py がある時だけ動く
_hi = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sitemap_hi.py")
if os.path.exists(_hi):
    import subprocess
    subprocess.run([sys.executable, _hi, R, HOST])

# 12/25 関西だけ：Google に見せるページを濃い物だけに絞る（google_shiboru.py が同じ場所にある時だけ動く）
_gs = os.path.join(os.path.dirname(os.path.abspath(__file__)), "google_shiboru.py")
if os.path.exists(_gs):
    import subprocess
    subprocess.run([sys.executable, _gs, R, HOST])
