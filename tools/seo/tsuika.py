"""12/8 owner「仕事の幅を増やせ」：夜の【夜 アクセス】【夜 よくある質問】を1件ページに足す（本文が厚くなり、薄いページの noindex も外れる）。
データ：<データ json>（kanri/yoru/tsuika_add.py が毎時作る）。公式URLが同じページ、無ければ h1 が名前と同じページに入れる。
何度回しても同じ（前に入れた data-tsuika の節を外してから入れる）。usuku_kisetsu.py より前に回す。
使い方: python3 tsuika.py <links か site> <データ json>
関西 usagi tools/seo/tsuika.py ＝ 関東 akari scripts/tsuika.py（写し。片方を直したら cp）"""
import html, json, os, re, sys, unicodedata


def kasanari_faq(faq):
    """12/22 言い方を変えただけの同じ質問は1つに（大阪狭山：「消灯後に出庫できる？」「点灯終了後に車で出られる？」の答えが同じ）。答えの長い方を残す。
    質問どうしも似ている時だけ（答えだけで見ると「開門の時刻」と「参拝の料金」まで消えた）"""
    g = lambda a: (lambda t: {t[i:i+2] for i in range(len(t) - 1)})(re.sub(r"[\s、。・「」（）()]", "", str(a)))
    out = []
    for f in faq:
        for i, o in enumerate(out):
            x, y = g(f[1]), g(o[1])
            if min(len(x), len(y)) >= 8 and len(x & y) / min(len(x), len(y)) >= .6 and len(g(f[0]) & g(o[0])) / max(1, min(len(g(f[0])), len(g(o[0])))) >= .2 and set(re.findall(r"\d+", str(f[1]))) <= set(re.findall(r"\d+", str(o[1]))) :
                if len(str(f[1])) > len(str(o[1])): out[i] = f
                break
        else: out.append(f)
    return out


R, D = sys.argv[1], sys.argv[2]
if not os.path.exists(D): sys.exit(0)
# 12/11 夜（owner「また穴あったのか・全て無くせ」）：夜や集める機械の中のメモ（不明・未確認・要確認…）がお客さんのページに約300か所出ていた → 読み込んだ所で必ず落とす
_MEMO = re.compile(r"未確認|要確認|別確認|記載なし|年ごとに確認|別条件|条件は別|未照合|不明|確認中|発表なし|ではなく|と区別|同時予定|通常案内")
def mclean(v):
    if isinstance(v, str) and not v.startswith("http"): v = re.sub(r"[\U0001F000-\U0001FAFF\ufe0f\x00-\x08\x0b\x0c\x0e-\x1f]", "", v)   # 12/12 絵文字（📢）は落とす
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
def mclean_all(o):
    if isinstance(o, dict): return {k: (mclean_all(x) if k not in ("u", "n", "id", "img", "src") else x) for k, x in o.items()}
    if isinstance(o, list): return [mclean_all(x) for x in o]
    return mclean(o)
data = mclean_all(json.load(open(D, encoding="utf-8")))
for _r in data.get("rows", []):   # メモだけだった答え・欄は消す
    if isinstance(_r.get("faq"), list): _r["faq"] = [f for f in _r["faq"] if isinstance(f, list) and len(f) > 1 and str(f[1]).strip()]; _r["faq"] = kasanari_faq(_r["faq"])
    if isinstance(_r.get("access"), dict): _r["access"] = {k: v for k, v in _r["access"].items() if not isinstance(v, str) or v.strip()}
  # {"rows":[{"name","url","access":{...},"faq":[[q,a],...]}]}
SEGS = ("o", "hatsumode", "hatsuuri", "kawaru", "christmas", "nenmatsu", "toshikoshi")
norm = lambda u: re.sub(r"^https?://(www\.)?|/$|#.*$", "", (u or "").strip()).lower()
nk = lambda s: re.sub(r"[\s・（）()「」『』]", "", unicodedata.normalize("NFKC", html.unescape(s or "")))  # 12/23 「靖」の異体字で靖國神社の中身が出ていなかった
by_url, by_name = {}, {}
for r in data.get("rows", []):
    if r.get("url"): by_url.setdefault(norm(r["url"]), r)
    if r.get("name"): by_name.setdefault(nk(r["name"]), r)
# 12/22 夜：京都市の1つのページを元にした寺10か所全部に、最初の行（鞍馬寺「23時30分から・ケーブルなし」）の答えが出ていた
# → 名前で先に当てる。URL で当てるのは、その URL の行が1つで、その URL のページも1枚だけの時か、名前がほぼ同じ時だけ
url_names = {}
for r in data.get("rows", []):
    if r.get("url"): url_names.setdefault(norm(r["url"]), set()).add(nk(r.get("name")))
_core = lambda t: re.sub(r"20\d\d|2027年|除夜の鐘|初売り|福袋|初詣|年末年始|イルミネーション|クリスマス|の$", "", t)
def onaji(a, b):
    a, b = _core(nk(a)), _core(nk(b))
    return len(a) >= 2 and len(b) >= 2 and (a in b or b in a)
OFF = r'href="(https?://[^"]+)"[^>]*data-k="1件｜公式'
OLD = re.compile(r'<section class="dsec" data-tsuika="1">.*?</section>(<script type="application/ld\+json" data-tsuika="1">.*?</script>)?', re.S)
# 12/8 ngcheck：夜の行の書き手向けメモ（「断定しない」等）がページに出た → その文だけ外す
MEMO = re.compile(r"[^。]*(断定し|と書かない|書かないこと|書き手|月へ|夜へ)[^。]*。?")
def _clean(v):
    if isinstance(v, str): return re.sub(r"[^。、]*https?://\S*", "", MEMO.sub("", v)).strip(" 、")  # 12/11 文の中の生のURL（途中で切れた物も）は出さない
    if isinstance(v, list): return [_clean(x) for x in v]
    if isinstance(v, dict): return {k: _clean(x) for k, x in v.items()}
    return v
n = 0
def block(r):
    r = _clean(r)
    out = []
    miru = [x for x in (r.get("miru") or []) if x][:3]
    if miru:
        li = "".join(f"<li>{html.escape(x)}</li>" for x in miru)
        ex = "".join(f'<div class="w"><span>{k}</span><b>{html.escape(v)}</b></div>' for k, v in (("所要", r.get("jikan", "")), ("おすすめの時間", r.get("osusume", ""))) if v)
        out.append(f'<h2>見どころ</h2><ul>{li}</ul>' + (f'<div class="big">{ex}</div>' if ex else ""))
    info = [(k, v) for k, v in (("年末年始", r.get("nen", "")), ("雨の日", r.get("ame", ""))) if v]
    if info:
        out.append('<h2 style="margin-top:32px">行く前に</h2><div class="big">' + "".join(f'<div class="w"><span>{k}</span><b>{html.escape(v)}</b></div>' for k, v in info) + "</div>")
    a = r.get("access") or {}
    if any(a.values()):
        rows = "".join(f'<div class="w"><span>{k}</span><b>{html.escape(v)}</b></div>' for k, v in (("最寄り駅", a.get("eki", "")), ("駅から", a.get("toho", "")), ("駐車場", a.get("p", ""))) if v)
        out.append(f'<h2 style="margin-top:32px">アクセス</h2><div class="big">{rows}</div>')
    faq = [x for x in (r.get("faq") or []) if x[0] and x[1]][:5]
    if faq:
        out.append('<h2 style="margin-top:32px">よくある質問</h2>' + "".join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in faq))
    if not out: return ""
    s = f'<section class="dsec" data-tsuika="1">{"".join(out)}<p class="dnote">公式の案内をもとにしています（{html.escape(r.get("day", ""))}時点）。</p></section>'
    if faq:
        ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
        s += f'<script type="application/ld+json" data-tsuika="1">{json.dumps(ld, ensure_ascii=False)}</script>'
    return s
for seg in SEGS:
    for base in (os.path.join(R, seg), os.path.join(R, "shin", seg)):
        if not os.path.isdir(base): continue
        page_n = {}
        for f in os.listdir(base):
            if f.endswith(".html") and f != "index.html":
                for u in {norm(html.unescape(u)) for u in re.findall(OFF, open(os.path.join(base, f), encoding="utf-8").read())}: page_n[u] = page_n.get(u, 0) + 1
        for f in os.listdir(base):
            if not f.endswith(".html") or f == "index.html": continue
            p = os.path.join(base, f); s0 = open(p, encoding="utf-8").read(); s = OLD.sub("", s0)
            m = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
            if not m: continue
            h1 = re.sub(r"<[^>]+>", "", re.sub(r"<span.*?</span>", "", m.group(1), flags=re.S)); r = by_name.get(nk(h1)) or by_name.get(nk(re.sub(r"<[^>]+>", "", m.group(1))))  # 12/23 おでかけ1件は題の後ろに「2026 日程・場所」の span が付き、名前で一度も当たっていなかった
            if not r:
                for u in dict.fromkeys(norm(html.unescape(u)) for u in re.findall(OFF, s)):
                    c = by_url.get(u)
                    if c and ((len(url_names[u]) == 1 and page_n.get(u) == 1) or onaji(h1, c.get("name"))): r = c; break
            b = block(r) if r else ""
            if b:
                i = s.find("</section>", m.end())
                # 12/23 <section> も <article> も無いおでかけ1件（関西163枚）は入れる場所が無く、黙って出ていなかった → 近くの宿・ほかのおでかけの前
                q = None if i > 0 or "</article>" in s else re.search(r"<h2[^>]*>[^<]*(?:近くの宿|ほかのおでかけ|同じ時期に開かれる)", s[m.end():])
                if i > 0: s = s[:i + 10] + b + s[i + 10:]
                elif q: s = s[:m.end() + q.start()] + b + s[m.end() + q.start():]
                else: s = s.replace("</article>", b + "</article>", 1)
            # 12/8 doc.js は開いた時に <script id="d"> の html で描き直す → そちらにも入れないと人には見えない
            dm = re.search(r'(<script id="d" type="application/json">)(.*?)(</script>)', s, re.S)
            if dm:
                D = json.loads(dm.group(2)); h = OLD.sub("", D.get("html", ""))
                if b:
                    j = h.find("</section>")
                    h = h[:j + 10] + b + h[j + 10:] if j > 0 else h + b
                if h != D.get("html"):
                    D["html"] = h
                    s = s[:dm.start(2)] + json.dumps(D, ensure_ascii=False).replace("</", "<\\/") + s[dm.end(2):]
            if s != s0:
                open(p, "w", encoding="utf-8").write(s); n += 1 if b else 0
print(f"足した中身（見どころ・行く前に・アクセス・よくある質問） {n}ページ")
# 12/25 節分・梅・いちごなどの1件ページから、同じ行事のまとめページへ（関西 tools/shin/thema.py・関東 scripts/shin_thema.py）
try:
    _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_h, os.path.join(_h, "..", "shin")]
    try: import thema as _tm
    except ImportError: import shin_thema as _tm
    _tm.link(R)
except Exception as _e: print("まとめへのリンクは入れない", repr(_e))
