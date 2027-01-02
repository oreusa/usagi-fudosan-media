"""大阪・兵庫の「家を売る・相続」の深いページ（links/uru-<slug>.html）を作る。
12/12 owner「大阪・兵庫を極める・大手が書かない細かい言葉で・1日 新しい3枚」。
決まり：1枚ごとに、公式で確かめた事実と出典だけ。会社名は出さない。大阪・兵庫だけ（関東には置かない）。
入口は /moushikomi（無料で相談）。中身は pages.py（手で書く事実）と、towns.py の J_CITY（市の補助・毎日の作り直しで最新）。
使い方: python3 tools/uru_guide/build.py [YYYY-MM-DD]（link-stats の毎朝の作り直しでも回る）"""
import unicodedata, datetime, html, os, re, sys
from urllib.parse import quote
R = os.path.dirname(os.path.abspath(__file__)) + "/../../"
L = R + "links/"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pages as PG
E = html.escape
TODAY = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.date.today()

HEAD = open(L + "gyosha-saikenchiku.html", encoding="utf-8").read()  # 12/12 moushikomi の頭は形が変わった→業者さまページの頭を借りる（本番は /shin の皮がかぶる）
HEAD = HEAD[HEAD.index("<style data-kyu-old"):HEAD.index("</head>")]
HEAD = re.sub(r'<script type="application/ld\+json">.*?</script>', "", HEAD, flags=re.S)
assert "noindex" not in HEAD
CSS = """<style>
nav.toc{background:#fff;border-radius:14px;padding:12px 14px;margin:12px 0;display:flex;flex-direction:column;gap:6px;font-size:14px}nav.toc b{font-size:12px;color:#6e6e73}nav.toc a{color:#1d1d1f;text-decoration:none;border-bottom:1px solid rgba(0,0,0,.08);padding:4px 0}nav.toc a:after{content:" ↓";color:#999}
.g1{font-size:15.5px;line-height:1.95;color:#2B2622;margin:16px 0 22px}
.g1 small{display:block;font-size:12.5px;color:#857A70;margin-top:6px;line-height:1.8}
.ut{width:100%;border-collapse:collapse;font-size:13.5px;line-height:1.7}.ut th,.ut td{border-top:1px solid #EFEFEF;padding:9px 6px;text-align:left;vertical-align:top}.ut th{font-size:12px;color:#857A70;font-weight:700}
.ut td b{font-weight:700}.ut .st{white-space:nowrap;font-size:12px}
.gl{list-style:none;margin:0;padding:0}.gl li{position:relative;padding:9px 0 9px 18px;border-top:1px solid #EFEFEF;font-size:14px;line-height:1.8;color:#3A332E}.gl li:first-child{border-top:0}
.gl li:before{content:"";position:absolute;left:3px;top:1.25em;width:6px;height:6px;border-radius:50%;background:#C9B4A3}
.gf{list-style:none;margin:6px 0 0;padding:0;counter-reset:g}.gf li{counter-increment:g;position:relative;padding:8px 0 8px 34px;font-size:14px;line-height:1.75;color:#3A332E}
.gf li:before{content:counter(g);position:absolute;left:0;top:7px;width:24px;height:24px;border-radius:50%;border:1px solid #A07E66;color:#8C6A55;font-size:12px;display:flex;align-items:center;justify-content:center}
.src{display:block;font-size:11.5px;color:#857A70;margin-top:8px;line-height:1.7}.src a{color:#857A70}
.cta{display:block;text-align:center;text-decoration:none;background:#2B2622;color:#fff;border-radius:14px;padding:15px;font-weight:700;font-size:15px;margin:6px 0 0}
.cta small{display:block;font-weight:400;font-size:12px;opacity:.8;margin-top:3px}
.gq{display:grid;gap:8px}.gq a{display:block;text-decoration:none;color:#2B2622;border:1px solid #E3E3E3;border-radius:14px;padding:13px 16px;font-weight:700;font-size:14.5px}
</style>"""
BEACON = """<script>try{if(localStorage.getItem("usagi_owner")!=="1")navigator.sendBeacon&&navigator.sendBeacon("/c",JSON.stringify({k:"表示："+document.title.split("｜")[0]+(document.referrer&&!/townnote/.test(document.referrer)?"（外から）":"")}))}catch(x){}</script>"""


def sec(sn, h2, body):
    return f'<section class="s3" id="{sn.lower()}"><div class="sn">{sn}</div><h2>{h2}</h2>{body}</section>'


def toc(body):
    """12/12 夜の HP見回り「冒頭を読んだ時点では担当窓口が見えない」→ 最初に目次（押すとその段へ）"""
    hs = re.findall(r'<section class="s3" id="([a-z0-9-]+)"><div class="sn">[^<]*</div><h2>([^<]+)</h2>', body)
    if len(hs) < 3: return body
    return '<nav class="toc" aria-label="このページの中身"><b>このページの中身</b>' + "".join(f'<a href="#{i}">{h}</a>' for i, h in hs) + '</nav>' + body


def src(items):
    return '<small class="src">出典：' + "・".join(f'<a href="{u}" target="_blank" rel="noopener">{E(n)}</a>' for n, u in items) + "</small>"


def moushikomi(want, place=""):
    # 12/31 申し込みの用紙は place を読んでいなかった（読むのは pl）・査定と解体は書く所が2つの用紙へ
    return "/moushikomi?" + ("" if "相続" in want else "lite=1&amp;") + "want=" + quote(want) + (f"&amp;pl={quote(place)}" if place else "")


def cta(want, place=""):
    u = moushikomi(want, place)
    return sec("CONTACT", "無料で相談する", f'<p>売るか決めていなくても大丈夫です。分かる範囲で送っていただければ、考えられる道と目安をお返しします。</p><a class="dbtn" href="{u}" data-k="売るガイド｜相談">無料で相談する<small>お名前は任意・メールかお電話でお返事</small></a>')


def others(me):
    li = "".join(f'<a href="/uru-{p["slug"]}" data-k="売るガイド｜ほか">{E(p["h1"])}</a>' for p in PAGES if p["slug"] != me)
    li += '<a href="/jikka/" data-k="売るガイド｜実家">街ごとの実家・空き家ノート（売れた値段・空き家の割合）</a>'
    return sec("MORE", "大阪・兵庫で家を売る時に", f'<div class="gq">{li}</div>')


def page(p, body):
    url = f"https://kansai.townnote.app/uru-{p['slug']}"
    upd = f"{TODAY.year}年{TODAY.month}月{TODAY.day}日 更新"
    ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Article","headline":"' + E(p["h1"]) + '","dateModified":"' + TODAY.isoformat()
          + '","inLanguage":"ja","publisher":{"@type":"Organization","name":"TOWN NOTE"}}</script>')
    h = f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{E(p['desc'])}">
<link rel="icon" href="assets/ogp.png"><link rel="apple-touch-icon" href="/assets/icon-180.png"><link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#FFFFFF">
<title>{E(p['title'])}</title><link rel="canonical" href="{url}">
<meta property="og:title" content="{E(p['title'])}"><meta property="og:description" content="{E(p['desc'])}"><meta property="og:image" content="https://kansai.townnote.app/assets/ogp.png">
{HEAD}{CSS}{ld}
</head><body><div class="wrap">
<div class="s3h"><img src="assets/logo-s.png?v=2" width="52" height="52" alt="ロゴ"><div><div class="en">{p['en']}</div><h1>{E(p['h1'])}</h1></div></div>
<p class="g1">{p['lead']}<small>{upd}・大阪府と兵庫県の方へ</small></p>
<a class="dbtn" href="{moushikomi(p['want'], p.get('basho', ''))}" data-k="売るガイド｜相談（上）">売るか決めていなくても、無料で聞く<small>お名前は任意・メールかお電話でお返事</small></a>
{body}
{cta(p['want'], p.get('basho', ''))}
{others(p['slug'])}
<a class="back" href="fudosan-list">関西不動産リストへ戻る</a>
<div class="ft">TOWN NOTE</div></div>
{BEACON}
</body></html>
"""
    open(L + f"uru-{p['slug']}.html", "w", encoding="utf-8").write(h)


# ---- 市の補助（towns.py の J_CITY をそのまま読む＝毎朝の作り直しで最新）
def j_city():
    s = open(R + "tools/fudosan_list/towns.py", encoding="utf-8").read()
    i = s.index("J_CITY = ["); j = s.index("\n]\n", i)
    ns = {}; exec(s[i:j + 3], ns)
    sys.path.insert(0, R + "tools/kaitai"); import kigen  # 12/17 締め切り後は受付終了
    return kigen.fix_j(ns["J_CITY"])


def kaitai_slug():
    s = open(R + "tools/kaitai/city.py", encoding="utf-8").read()
    return {a: b for a, b in re.findall(r'"([^"]+?[市町村])": \("([a-z]+)", "(?:大阪府|兵庫県)"', s)}


OSAKA_HYOGO = set(PG.OSAKA_CITIES) | set(PG.HYOGO_CITIES)


def deadline(body):
    body = re.sub(r"\d{1,2}月\d{1,2}日まで(?:は|が|の間)?、?(?:窓口[はが])?(?:お正月)?(?:お?休|閉)", "", body)  # 1/2 神戸市「窓口は1月3日まで休み」を締め切り（あと1日）と書いていた
    m = re.findall(r"(\d{4})年(\d{1,2})月(\d{1,2})日まで|(?<![年\d])(\d{1,2})月(\d{1,2})日まで", body)
    out = []
    for y, mo, d, mo2, d2 in m:
        if y: out.append(datetime.date(int(y), int(mo), int(d)))
        else:
            mm, dd = int(mo2), int(d2)
            yy = TODAY.year - 1 if mm >= 4 > TODAY.month else TODAY.year if (mm, dd) >= (TODAY.month, TODAY.day) or mm >= 4 and TODAY.month >= 4 else TODAY.year + 1
            out.append(datetime.date(yy, mm, dd))
    fut = [x for x in out if x >= TODAY]
    return min(fut) if fut else (max(out) if out else None)


def kaitai_page(p):
    ks = kaitai_slug()
    rows = []
    for c, items in j_city():
        if c not in OSAKA_HYOGO: continue
        for t, body, st, u in items:
            if not ("解体" in t or "除却" in t): continue
            dl = deadline(body)
            ended = st in ("受付終了", "受付停止") or (dl is not None and dl < TODAY)
            rows.append((ended, dl or datetime.date(2100, 1, 1), c, t, body, st, u))
    rows.sort(key=lambda r: (r[0], r[5] != "受付中" and r[1].year == 2100, r[1], r[2]))
    def tr(r):
        ended, dl, c, t, body, st, u = r
        when = ("受付は終わりました" if ended else (f"{dl.month}月{dl.day}日まで" + (f"（あと{(dl - TODAY).days}日）" if (dl - TODAY).days <= 31 else "")) if dl.year < 2100
                else "受付中・締め切りは市のページで" if st == "受付中" else "受付の状況は市へ")
        # 12/12 変さがし：かっこの中の「。」で切ると「上限80万円（管理されず…対象。」のように閉じかっこが消える → かっこの外の最初の「。」で切る
        _d, short = 0, body
        for _i, _c in enumerate(body):
            _d += _c in "（(" ; _d -= _c in "）)" 
            if _c == "。" and _d <= 0: short = body[:_i + 1]; break
        if short.count("（") + short.count("(") > short.count("）") + short.count(")"): short = short.rstrip("。") + "）。"
        lk = f' <a href="/kaitai-{ks[c]}">くわしく</a>' if c in ks else ""
        return f'<li><b>{E(c)}・{E(when)}</b><br>{E(t)}。{E(short)}{lk} <a href="{u}" target="_blank" rel="noopener">市のページ</a></li>'
    open_n = sum(1 for r in rows if not r[0] and (r[5] == "受付中" or r[1].year < 2100))
    tbl = '<ul class="gl">' + "".join(tr(r) for r in rows) + "</ul>"  # 12/12 表はスマホで詰まった→1行ずつ
    body = sec("DEADLINE", f"締め切りが近い順（いま受付中 {open_n}件）", tbl + '<small class="src">市の公式ページで確かめた内容です。予算がなくなると締め切り前でも終わる事があります。申し込む前に、必ず市へ確かめてください。</small>')
    body += "".join(sec(s["sn"], s["h2"], s["html"]) for s in p["sections"])
    page(p, toc(body))
    return len(rows), open_n


# ---- 駅のページ（eki.py が選んだ駅だけ・eki_list.json）
import json as _json
import statistics as _st


def _sold():
    try: return _json.load(open(L + "assets/gyosha-sold.json", encoding="utf-8"))
    except Exception: return {}


def _muni(jusho, S):
    s = re.sub(r"^(大阪府|兵庫県)", "", jusho); s = re.sub(r"^[^市]+?郡", "", s)
    best = ""
    for k in S:
        if s.startswith(k) and len(k) > len(best): best = k
    if not best:
        m = re.match(r"(.+?[市町村])(.+?区)?", s)
        best = (m.group(1) + (m.group(2) or "")) if m else ""
    return best


def _jikka_ids():
    out = {}
    for f in os.listdir(L + "jikka"):
        if not f.endswith(".html") or not f.split("-")[0] in ("osaka", "hyogo"): continue
        m = re.search(r"<h1>(.*?)の実家", open(L + "jikka/" + f, encoding="utf-8").read())
        if m: out[m.group(1)] = f[:-5]
    return out


def man(v):
    return f"{v // 10000:,}億{v % 10000:,}万円" if v >= 10000 else f"{v:,}万円"


def eki_pages():
    import eki as EK
    try: lst = _json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/eki_list.json", encoding="utf-8"))["eki"]
    except Exception: return []
    S, JI, KS = _sold(), _jikka_ids(), kaitai_slug()
    made = []
    for key, day in lst.items():
        if key not in EK.D or day > TODAY.isoformat(): continue  # 先の日付の駅は、その日の朝に出る
        pf, st = key.split("|")
        pts = sorted([x for x in EK.D[key] if x["yo"] == "住宅" and x["m"] <= EK.NEAR], key=lambda x: x["m"])
        if len(pts) < 2: continue
        med = _st.median(x["en"] for x in pts) / 10000
        chg = _st.mean(x["hen"] for x in pts)
        munis = []
        for x in pts:
            mu = _muni(x["jusho"], S)
            if mu and mu not in munis: munis.append(mu)
        name = st if st.endswith("駅") else st + "駅"
        slug = "eki-" + EK.slug(key)
        # 1/2 1地点が3行の長い文で、値段がどこか分からなかった → 左に場所、右に1㎡の値段。番地の全角の数字も半角に
        def _li(x):
            ba = re.sub(r"^(大阪府|兵庫県)", "", unicodedata.normalize("NFKC", x["jusho"]))
            ugoki = "前の年と同じ" if x["hen"] == 0 else f'1年で{x["hen"]:+.1f}%'
            hiro = f'{x["chiseki"]}㎡の土地なら約{man(round(x["en"] * x["chiseki"] / 10000))}' if x["chiseki"] else ""
            return f'<li><span class="epn"><b>{E(ba)}</b><small>駅から{x["m"]:,}m{"<br>" + hiro if hiro else ""}</small></span><span class="epy"><b>1㎡ {x["en"] / 10000:.1f}万円</b><small>{ugoki}</small></span></li>'
        li = "".join(_li(x) for x in pts)
        land = sec("LAND PRICE", f"{E(name)}のまわりの住宅地の値段（国の地価公示）", f'<ul class="gl epl">{li}</ul><small class="src">出典：国土交通省「令和8年地価公示」（2026年1月1日時点・国土数値情報）。「〇㎡の土地なら約」は1㎡の値段×その地点の広さの計算で、建物は入りません。1軒ずつの値段は、場所・形・前の道で変わります。</small>')
        sold_li = ""
        for mu in munis:
            v = S.get(mu)
            if not v: continue
            for k, na in (("k", "中古一戸建て"), ("m", "中古マンション")):  # 1/2 黒い点の箇条書き → 上の値段の表と同じ形
                if v.get(k): sold_li += f'<li><span class="epn"><b>{E(mu)}</b><small>{na}・{v[k][0]:,}件</small></span><span class="epy"><small>平均</small><b>{man(v[k][1])}</b></span></li>'
        sold = sec("SOLD", "この辺りで2025年度に売れた家", f'<ul class="gl epl">{sold_li}</ul><small class="src">出典：近畿レインズ「2025年度 年刊市況レポート」市区町村別成約状況（市区町村ごとの平均）。</small>') if sold_li else ""
        mado = ""; mli = []
        for mu in munis:
            ks = PG.kasai_of(mu, pf)
            city = re.match(r"(大阪市|堺市|神戸市)", mu)
            c = city.group(1) if city else mu
            if ks: mado += f'<li><span class="epn"><b>{E(ks)}</b><small>{E(mu)}・親が認知症で家を売る時の家庭裁判所</small></span></li>'
            if c in KS: mli.append(f'<a href="/kaitai-{KS[c]}">{E(c)}の解体の補助</a>')
            if mu in JI: mli += [f'<a href="/jikka/{JI[mu]}">{E(mu)}の実家・空き家ノート</a>', f'<a href="/machi/{JI[mu]}">{E(mu)}の地価と相場</a>']
        mli = "".join(dict.fromkeys(mli)); mado = f'<ul class="gl epl">{mado}</ul>' if mado else ""
        mado = sec("OFFICE", "相続・後見・解体の窓口", f'{mado}<div class="gq" style="margin-top:12px">{mli}<a href="/uru-kouken">親が認知症で、実家を売る時の順番</a><a href="/uru-kaitai-shimekiri">解体の補助金 締め切り一覧</a></div>') if mado or mli else ""
        p = {"slug": slug, "want": "査定してほしい", "basho": (munis[0] if munis else "") + f"（{name}の近く）", "en": "STATION",
             "title": f"{name}のまわりの土地の値段 2026｜住宅地1㎡ {med:.1f}万円・1年で{chg:+.1f}%｜家を売る前に",
             "desc": f"{pf}{name}のまわりにある国の地価公示の住宅地{len(pts)}地点を、駅から近い順に。1㎡の値段と1年の動き、この辺りで2025年度に売れた家の平均、相続・後見・解体の窓口まで。",
             "h1": f"{name}のまわりの土地の値段",
             "lead": f"{name}の近くには、国が毎年1月1日の土地の値段を調べる住宅地の地点が{len(pts)}か所あります。真ん中の値段は1㎡ {med:.1f}万円で、1年で平均{chg:+.1f}%{'上がりました' if chg > 0 else '下がりました' if chg < 0 else '変わりませんでした'}。家や土地を売る前の目安にしてください。"}
        page(p, land + sold + mado)
        made.append(slug)
    sm = open(L + "sitemap.xml", encoding="utf-8").read()
    for s_ in made:
        loc = f"<url><loc>https://kansai.townnote.app/uru-{s_}</loc>"
        if loc not in sm: sm = sm.replace("</urlset>", f"{loc}<lastmod>{TODAY.isoformat()}</lastmod></url>\n</urlset>")
    open(L + "sitemap.xml", "w", encoding="utf-8").write(sm)
    return made


PAGES = PG.PAGES
if __name__ == "__main__":
    n = {}
    for p in PAGES:
        if p["slug"] == "kaitai-shimekiri":
            n[p["slug"]] = kaitai_page(p)
        else:
            page(p, toc("".join(sec(s["sn"], s["h2"], s["html"]) for s in p["sections"])))
            n[p["slug"]] = "ok"
    sm = open(L + "sitemap.xml", encoding="utf-8").read()
    for p in PAGES:
        loc = f"<url><loc>https://kansai.townnote.app/uru-{p['slug']}</loc>"
        if loc not in sm:
            sm = sm.replace("</urlset>", f"{loc}<lastmod>{TODAY.isoformat()}</lastmod></url>\n</urlset>")
    open(L + "sitemap.xml", "w", encoding="utf-8").write(sm)
    print("uru_guide:", n, "駅", len(eki_pages()))
