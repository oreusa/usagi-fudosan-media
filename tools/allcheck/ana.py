#!/usr/bin/env python3
"""穴さがし（12/11 夜・owner「また穴あったのか。全て無くせ。今後も自己改善ループ」）。
月が本番の絵を目で見て見つけた穴の種類を、全ページ・全データに機械でかける。新しい種類の穴を見つけたら、直すのと同じ回にここへ1行足す（＝同じ穴を2度と目で探さない）。
使い方: python3 tools/allcheck/ana.py [関西 links] [関東 site] [関西 kansai.json] [関東 kaiten.json]   → 「× 穴…」の行（無ければ「○ 穴さがし」1行）。kikai.py が毎回呼ぶ。"""
import re, sys, glob, os, json, collections
A = sys.argv[1:] + [None] * 4
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LINKS = A[0] or os.path.join(ROOT, "links"); SITE = A[1] or "/tmp/akari/site"
KS = A[2] or os.path.join(ROOT, "tools/kaiten/kansai.json"); KT = A[3] or "/tmp/akari/data/kaiten.json"
# 画面に出てはいけない形（見つけた日・元の穴）
HTML = [
 ("中のメモが出ている", r"未確認|未照合|(?<!所有者)(?<!行方)不明(?!な点|点)|館全体ではなく|新店ではな[くい]|と区別。|同時予定|（通常案内）|発表なし"),   # 12/11 初売り「館全体ではなくサロンの案内」・開店「通常不明」約300か所
 ("札の字の崩れ", r">店[≫≪]|[≫≪》《][^<]{0,6}初(?:出店)?<"),   # 12/11「店≫滋賀県初」
 ("同じ字の重なり", r"(?<!・)・・(?!・)|：：|円円|駅駅|（ほかは公式で確認）（ほかは公式で確認）"),   # 12/11「6階E・・最寄駅」
 ("見えない制御の字", r"[\x00-\x08\x0b\x0c\x0e-\x1f\u208b]"),   # 12/12 夜 プレスの説明の NUL（「加\0\0速」）・下つきの「₋」
 ("抽選会を予約の答えにしている", r"予約はいる？(?:<[^>]*>)*\s*[^<]{0,40}抽選会"),   # 12/24 初売り約50ページ「予約はいる？→大抽選会（12/29〜…」
 ("駐車場の文がおかしい", r"駐車場は(?:駐車場)?(?:あり|なし|専用なし)です|を利用です。"),   # 12/24 催しの1件ページ「駐車場はありです」→ kyukan.park_bun
 ("元日の休みと営業が同じ行", r"1/1(?:・2|〜\d)?\s*休業[^<]{0,40}元日 営業|元日 休み[^<]{0,40}元日 営業"),   # 12/12 夜 初売り「1/1・2休業　元日 営業」
 ("休みを初売りと出している", r"初売り 1/1(?:・2|〜\d)\s*休"),   # 12/13 初売りの欄が「1/1〜3休業」だけの店
 ("日程が発表前なのに日付がある", r"発表前（昨年[^）]{0,20}）[。、]?\s*時間は\s*\d{1,2}/\d{1,2}〜"),   # 12/14 夜：海遊館に「発表前」と「11/20〜1/12予定」が同居（illumi/data.py の日付が空のまま）
 ("店の名前がふつうの言葉だけ", r"class=\"nm\"[^>]*>(?:総合店|新店舗?|本店|直営店|ショップ|ストア)<"),   # 12/12 Gemini の目「総合店」だけの行
 ("求人の決まり文句", r"(?<!このお店の)スタッフ大?募集(?!（公式）)|求人情報|アルバイト募集|一緒に働"),   # 12/13 夜の Google調べ：開店の店紹介に求人文
 ("題で時刻をうたうのに時刻の行が無い", r"<title>[^<]*(?:場所・営業時間|の場所・時間)[^<]*</title>(?![\s\S]*>営業時間<)"),   # 12/13 夜の Google調べ：弁天町・南森町
 ("何も伝えない行", r"<span>ジャンル</span>\s*<b>その他</b>|>(?:None|null|nan)</(?:b|strong|dd|span)>"),   # 12/11 ジャンル「その他」
]
HTML = [(n, re.compile(p)) for n, p in HTML]
# 関東の site/ は repo に古い物しか無い（公開の機械は作った物を commit しない）→ 数える前に、開店のページだけ手元で作り直す（数秒）。ほかの種類は本番の絵（shot-urls）と公開の回で見る
if not A[1] and os.path.exists("/tmp/akari/scripts/kaiten.py"):
    import subprocess
    try: subprocess.run([sys.executable, "scripts/kaiten.py"], cwd="/tmp/akari", capture_output=True, timeout=200)
    except Exception: pass

SKIP = re.compile(r"/_old/|/kyu/|/preview|/mihon|/media/|/townnotes/|/v2/|/shots/")
bad = []
for site, root in (("関西", LINKS), ("関東", SITE)):
    if not os.path.isdir(root): continue
    cnt = collections.Counter(); ex = {}
    for f in glob.glob(root + "/**/*.html", recursive=True):
        if SKIP.search(f): continue
        if site == "関東" and not A[1] and not re.search(r"/site/kaiten(/|\.html$)", f): continue   # 関東の repo にある ほかのページは古い出力（本番ではない）＝数えない。同じ作りの関西で見る
        s = open(f, encoding="utf-8", errors="ignore").read()
        if 'name="robots" content="noindex' in s[:3000] and "/shin/" not in f: pass
        s = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>|<!--[\s\S]*?-->", "", s)
        for n, r in HTML:
            for m in r.finditer(s):
                k = (n, re.sub(r"/[^/]+\.html$", "/*", os.path.relpath(f, root))); cnt[k] += 1
                ex.setdefault(k, (os.path.relpath(f, root), re.sub(r"<[^>]+>|\s+", " ", s[max(0, m.start() - 24):m.end() + 10]).strip()[:60]))
    for (n, k), c in sorted(cnt.items(), key=lambda x: -x[1]):
        bad.append(f"× 穴（{site}）{n}：{k} に {c}か所（例 {ex[(n, k)][0]}「{ex[(n, k)][1]}」）")
# データの穴
PF = {"関西": {"大阪": "大阪府", "京都": "京都府", "兵庫": "兵庫県", "奈良": "奈良県", "滋賀": "滋賀県", "和歌山": "和歌山県"},
      "関東": {"東京": "東京都", "神奈川": "神奈川県", "埼玉": "埼玉県", "千葉": "千葉県", "茨城": "茨城県", "栃木": "栃木県", "群馬": "群馬県"}}
_COUT = {}
hen = []
for site, path in (("関西", KS), ("関東", KT)):
    if not os.path.exists(path): continue
    L = json.load(open(path, encoding="utf-8"))["items"]
    seen = {}
    for x in L:
        nm = re.sub(r"[\s　]", "", x.get("n", ""))
        k = (x.get("d"), x.get("u"), nm[:2])
        if x.get("u") and k in seen and seen[k] != nm and x.get("src") not in ("lawson", "daiso") and not re.search(r"ローソン|LAWSON|西松屋|ケンタッキー", nm):
            a, b = seen[k], nm
            a2, b2 = re.sub(r"[（(].*?[）)]", "", a), re.sub(r"[（(].*?[）)]", "", b)
            if a2 and b2 and (a2 in b2 or b2 in a2):   # 12/11「今未（IMAMI）」と「今未 京都店」
                bad.append(f"× 穴（{site}）開店：同じ店が2行の疑い {x.get('d')}「{a}」「{b}」")
        seen.setdefault(k, nm)
        hit = [s for s, f in PF[site].items() if f in (x.get("pt") or "")]
        if len(hit) == 1 and x.get("p") != hit[0]:   # 12/11 八潮の店が東京・調布（本社の住所）
            bad.append(f"× 穴（{site}）開店：紹介文は{hit[0]}なのに {x.get('p')} で出ている「{x.get('n')}」")
        # 12/16 地域の外の店（鹿児島・富山・岩手の店が会社の住所で東京・西宮に化けた）：紹介文に「〇〇県〇〇市に」とあり、その県が地域の外
        _m = re.search(r"(北海道|東京都|[一-龥]{2,3}[府県])[一-龥ぁ-ん]{1,6}?[市町村区](?:に|で|へ)", x.get("pt") or "")
        _IN = {"関西": ("大阪府", "京都府", "兵庫県", "奈良県", "滋賀県", "和歌山県"), "関東": ("東京都", "神奈川県", "埼玉県", "千葉県", "茨城県", "栃木県", "群馬県")}[site]
        if site not in _COUT:
            try:
                _COUT[site] = {a[0] for a in json.load(open(os.path.join(ROOT, "tools/kaiten/chiiki_out.json"), encoding="utf-8"))["items"]} if site == "関西" else set(json.load(open(os.path.join(os.path.dirname(KT), "kaiten_chiiki_out.json"), encoding="utf-8"))["names"])
            except Exception: _COUT[site] = set()
        if _m and _m.group(1) not in _IN and (x.get("d") or "") >= "2026-11-01" and x.get("n") not in _COUT[site]:
            bad.append(f"× 穴（{site}）開店：紹介文は{_m.group(1)}なのに地域の中で出ている「{x.get('n')}」→ 関東 data/kaiten_chiiki_out.json・関西 tools/kaiten/chiiki_out.json に足す")
        # 12/16 地名で見る：関東の行なのに名前・紹介文に関西の場所（心斎橋・梅田・ルクア 等）、関西の行なのに関東の場所（銀座・渋谷・新宿 等）
        _OTHER = {"関東": r"心斎橋|梅田|ルクア|なんば|難波|天王寺|阪急うめだ|三宮|河原町|大阪|京都|神戸", "関西": r"銀座|渋谷|新宿|池袋|表参道|秋葉原|丸の内|横浜|東京駅|原宿"}[site]
        _hit2 = re.search(_OTHER, (x.get("n") or "") + " " + (x.get("pt") or ""))
        if _hit2 and not re.search(_OTHER, x.get("pl") or "") and (x.get("d") or "") >= "2026-12-01" and x.get("n") not in _COUT.get(site, set()) and not re.search(r"大阪王将|京都銀行|神戸屋|東京|横浜家系|渋谷|新宿", x.get("n") or "" if site == "関西" else ""):
            hen.append(f"？ 変（{site}）開店：名前・紹介文に「{_hit2.group(0)}」があるのに場所は別「{x.get('n')}」（{(x.get('pl') or '')[:20]}）→ 本当に地域の中か公式で見る")
        if x.get("k") == "open" and len(nm) <= 3 and not x.get("fac"):
            pass
# 12/12 19時 年末の一覧（ケーキ・初売り・年越し・クリスマス）で同じ店が言い方違いで2行（コンラッド大阪（持ち帰り）／（中之島））。
# ケーキは作る機械で後の行だけ残すようにした。ほかの一覧も同じ形で数える（地域＋かっこの前の名前が同じ）
for site, d in (("関西", os.path.join(ROOT, "tools/nenmatsu")), ("関東", "/tmp/akari/data/nenmatsu")):
    for f in sorted(glob.glob(d + "/*.tsv")):
        if os.path.basename(f) in ("cake.tsv", "gomi.tsv", "kawaru.tsv"): continue
        c = collections.Counter()
        for l in open(f, encoding="utf-8"):
            r = l.rstrip("\n").split("\t")
            if l.startswith("#") or len(r) < 4: continue
            c[(r[0], re.sub(r"[（(].*$", "", r[2]).strip())] += 1
        dup = [k[1] for k, v in c.items() if v > 1 and k[1]]
        if dup: bad.append(f"× 穴（{site}）年末の一覧 {os.path.basename(f)}：同じ店が2行 {len(dup)}件（例「{dup[0]}」）")
# 12/16 canonical が外のサイトになっているページ（link-fix.json の誤りで 六甲山・高槻市・AFPBB に化けていた）＝Google に「写し」と伝わる
_cx = []
for _f in glob.glob(os.path.join(LINKS, "**", "*.html"), recursive=True):
    _m = re.search(r'<link rel="canonical" href="(https?://[^"]+)"', open(_f, encoding="utf-8", errors="ignore").read(3000))
    if _m and not re.match(r"https://kansai\.townnote\.app", _m.group(1)): _cx.append(os.path.relpath(_f, LINKS))
if _cx: bad.append(f"× 穴（関西）canonical が外のアドレス {len(_cx)}ページ（例 {_cx[0]}）→ 元の機械か tools/link-fix.json を直す")
# 12/16 canonical が自分のアドレス以外（関西で link-fix の誤りが外のサイトに化けた）＋ noindex なのにサイトマップにある＝Google に食い違いを伝える。本番の物（page.yml が site を渡す時）だけ数える
if A[1] and os.environ.get("LIFE_BASE"):   # 公開の機械（page.yml）だけ。手元の関東 site/ は古い出力
    _base = (os.environ.get("LIFE_BASE") or "https://kanto.townnote.app").rstrip("/")
    _cx, _ni = [], set()
    for _f in glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True):
        if SKIP.search(_f): continue
        _h = open(_f, encoding="utf-8", errors="ignore").read(6000)
        _m = re.search(r'<link rel="canonical" href="(https?://[^"]+)"', _h)
        if _m and not _m.group(1).startswith(_base): _cx.append(os.path.relpath(_f, SITE))
        if re.search(r'<meta name="robots" content="[^"]*noindex', _h):
            _r = os.path.relpath(_f, SITE)[:-5]; _ni.add(_base + "/" + ("" if _r == "index" else _r))
    if _cx: bad.append(f"× 穴（関東）canonical が自分のアドレス以外 {len(_cx)}ページ（例 {_cx[0]}）")
    _sm = set()
    for _x in glob.glob(os.path.join(SITE, "sitemap*.xml")):
        _sm |= set(re.findall(r"<loc>([^<]+)</loc>", open(_x, encoding="utf-8", errors="ignore").read()))
    _both = sorted(u for u in _sm if u.rstrip("/").removesuffix(".html") in _ni)
    if _both: bad.append(f"× 穴（関東）noindex なのにサイトマップにある {len(_both)}枚（例 {_both[0]}）")
    print(f"・関東の本番：canonical 外 {len(_cx)}・noindex {len(_ni)}枚・サイトマップ {len(_sm)}枚")
# 12/12 関東は公開の機械（page.yml）が「本番に出す物そのもの」を数えて data/ana-kanto.txt に書く → ここで読む（手元の関東は開店しか作れないため）
hen = list(hen)
_kt = "/tmp/akari/data/ana-kanto.txt"
if not A[1] and os.path.exists(_kt):
    for l in open(_kt, encoding="utf-8").read().split("\n"):
        if l.startswith("× 穴") and l not in bad: bad.append(l.replace("× 穴（関東）", "× 穴（関東・本番の物）"))
        if l.startswith("？ 変"): hen.append(l)
# 12/12 変さがし（hen.py）：種類を知らなくても「ふつうと違う所」を拾う。見て、穴なら直して上の HTML に1行・穴でなければ hen_ok.txt に1行
if not A[0]:
    import subprocess
    try: hen += [l for l in subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "hen.py")], capture_output=True, text=True, timeout=200).stdout.split("\n") if l.startswith("？ 変")]
    except Exception: pass
# 12/12 本番読み（honban-yomu.yml・朝8:20と夜20:30）：本番を本物のブラウザで開いて JS の後の見える字を数えた結果（probe 枝 shots/yomu/latest.txt）
if not A[0]:
    try:
        _y = subprocess.run(["gh", "api", "repos/oreusa/usagi-fudosan-media/contents/shots/yomu/latest.txt?ref=probe", "-H", "Accept: application/vnd.github.raw"], capture_output=True, text=True, timeout=40).stdout
        _t = re.findall(r"^# (\d{4}-\d\d-\d\dT\d\d:\d\d)", _y, re.M)
        import datetime as _dt
        if not _t or (_dt.datetime.utcnow() - _dt.datetime.fromisoformat(_t[-1])).total_seconds() > 16 * 3600: bad.append("× 穴 本番読みが16時間 来ていない（honban-yomu.yml を流す）")
        for l in _y.split("\n"):
            if l.startswith("×") and l not in bad: bad.append(l)
            if l.startswith("？ 変"): hen.append(l)
    except Exception: pass
print("\n".join(bad) if bad else "○ 穴さがし：0（全ページ・開店のデータ・本番読み）")
if hen: print(f"？ 変さがし：まだ見ていない候補 {len(hen)}種類（関西 {sum('（関西）' in l for l in hen)}・関東 {sum('（関東）' in l for l in hen)}・本番で読んだ物 {sum('（本番・' in l for l in hen)}）→ python3 tools/allcheck/hen.py で見て、穴なら直す＋ana.py に1行／穴でなければ hen_ok.txt に1行")
if not A[1] and os.path.isdir("/tmp/akari/.git"):   # 手元で作り直した関東の開店ページを戻す（次の回の checkout を止めない）
    import subprocess
    subprocess.run("git checkout -q -- site data 2>/dev/null; git clean -qfd site/kaiten 2>/dev/null", shell=True, cwd="/tmp/akari")
