"""関西の費用ページ links/kaitai.html を、関東 LIFE NOTE 用に写す（11/11。オーナー「直したら関西と関東の両方」）。
値段は全国の目安なので中身は同じ。名前・アドレス・対象の都県・部品の版だけ替える。
使い方：python3 tools/kaitai/build.py の後に  python3 tools/kaitai/to_life.py ../akari-auto  → akari-auto/site/kaitai.html
（関西の費用ページを直したら、必ずこれも回して akari に入れる）"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
dst = os.path.join(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "akari-auto"), "site", "kaitai.html")
s = open(os.path.join(ROOT, "links", "kaitai.html"), encoding="utf-8").read()
PAIRS = (
    # 関東の側の部品の名前と版（akari-auto site/moushikomi.html と同じ）
    ("https://kansai.townnote.app/assets/og/ie.jpg", "https://kanto.townnote.app/assets/og/ie.jpg"),  # 12/3 関西の og が og/ie.jpg に変わり、ここで止まって関東 /kaitai が古いままだった
    ('href="assets/ogp.png"', 'href="/logo-s.png"'),
    ('src="assets/logo-s.png?v=2"', 'src="/logo-s.png"'),
    ("townnote\\.(pages|app)", "(lifenote-kanto\\.pages|kanto\\.townnote)"),
    ("kansai.townnote.app", "kanto.townnote.app"),
    ("TOWN NOTE", "LIFE NOTE"),
    ("関西（大阪・京都・兵庫・奈良・滋賀・和歌山）", "関東（東京・神奈川・埼玉・千葉・茨城・栃木・群馬）"),
    ("関西不動産リスト", "関東不動産リスト"),
    ("関西の無料", "関東の無料"),
    ("（関西）", "（関東）"),
)
# 市の補助の表：関西の市の段を外し、関東の市区（tools/kaitai/kanto_hojo.tsv。公式ページで月が確かめた行だけ）があれば、同じ形で入れる
import html as _h
_kp = os.path.join(HERE, "kanto_hojo.tsv")
_rows = [l.rstrip("\n").split("\t") for l in open(_kp, encoding="utf-8") if l.strip() and not l.startswith("#")] if os.path.exists(_kp) else []
_rows = [r for r in _rows if len(r) == 5]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kigen as _kigen
_rows = [[r[0], r[1], _kigen.fix_st(r[1], r[2]), r[3], r[4]] for r in _rows]  # 12/17 締め切り後は受付終了
_E = _h.escape
_kh = ""
if _rows:
    # 12/3 夜の見回り（ryouhou ×）：関東の /kaitai から市区ごとのページ（/kaitai-<slug>）へのリンクが0で、内リンクが関西48・関東9だった。関西と同じ丸いボタンの列を足す
    import ast as _ast
    _sl = {}
    for _nd in _ast.parse(open(os.path.join(HERE, "city_life.py"), encoding="utf-8").read()).body:
        if isinstance(_nd, _ast.Assign) and any(getattr(t, "id", "") == "SLUG" for t in _nd.targets):
            _sl = _ast.literal_eval(_nd.value)
    _site = os.path.dirname(dst)
    _ci = "".join(f'<a href="/kaitai-{_sl[c][0]}" style="font-size:13px;padding:7px 12px;border:1px solid #D9D2CB;border-radius:99px;background:#fff;color:inherit;text-decoration:none" data-k="費用｜市ごとのページ｜{_E(c)}">{_E(c)}</a>'
                  for c in dict.fromkeys(r[0] for r in _rows) if c in _sl and os.path.exists(os.path.join(_site, f"kaitai-{_sl[c][0]}.html")))
    _kh = ('<section id="hojo" class="ps" style="--c:#4F7BA8"><h2>解体の補助がある市区</h2><p class="rk-sub">公式ページで確かめられた市区だけ・順に足します</p>'
           + (f'<p class="kt-ci" style="display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px">{_ci}</p>' if _ci else "")
           + f'<details class="kt-hd"><summary style="cursor:pointer;min-height:48px;display:flex;align-items:center;justify-content:center;border:1px solid currentColor;border-radius:12px;font-weight:700;font-size:14px;margin:0 0 12px">{len(set(r[0] for r in _rows))}市区の補助の中身をぜんぶ見る</summary>'  # 12/23 夜の指摘 C-5：市の補助が150枚ならび、下の「片付けの費用」まで約1.6万px あった → 市ごとの中身は押すと開く形に（市ごとのページへの丸いボタンはそのまま）
           + "".join(f'<div class="kt-hj"><b>{_E(c)}</b>' + (f'<em class="{"x" if st in ("受付停止", "受付終了") else ""}">{_E(st)}</em>' if st else "")
                     + f'<p>{_E(tx)}</p><a href="{_E(u)}" target="_blank" rel="noopener" data-k="費用｜市の補助｜{_E(c)}">{_E(c)}の公式ページ（{_E(d)}に確認） →</a></div>' for c, tx, st, u, d in _rows)
           + '</details><p class="kt-n">もらえるかどうかと金額は、役所の審査で決まります（このページは、確かめた日の公式の内容をまとめた物で、受け取りを約束するものではありません）。受付・条件・上限は変わります。交付が決まる前に契約や工事を始めると、対象外になる市区が多いので、見積りの前に公式ページで確かめてください。ここに無い市区も、役所の「空き家」の窓口で聞けます。</p></section>')
# 部品の版：関西の側の数字は何でもよく、関東の側は akari-auto site/moushikomi.html の今の版に合わせる（11/12 古い版の数字に戻してしまう穴を塞いだ）
_mo = open(os.path.join(os.path.dirname(dst), "moushikomi.html"), encoding="utf-8").read()
for _js in ("night", "menu", "v2sub"):
    _v = re.search(r'src="/assets/' + _js + r'\.js\?v=(\d+)"', _mo)
    if not _v: sys.exit("関東の申し込みページに部品の版が見つかりません: " + _js)
    s, _k = re.subn(r'src="assets/' + _js + r'\.js\?v=\d+"', f'src="/assets/{_js}.js?v={_v.group(1)}"', s)
    if _k != 1: sys.exit("元のページに部品が見つかりません: " + _js)
s, _n = re.subn(r"<!--hojo-->.*?<!--/hojo-->", lambda m: _kh, s, flags=re.S)
if _n != 1:
    sys.exit("市の補助の段が見つかりません（to_life.py を直す）")
# 12/4 毎朝の作り直しは og_sec.py の前なので og がまだ ogp.png（ここで止まり関東 /kaitai が作れなかった）→ 先にそろえる
s = re.sub(r"https://kansai\.townnote\.app/assets/(?:ogp\.png|og/[a-z0-9-]+\.jpg)", "https://kansai.townnote.app/assets/og/ie.jpg", s)  # 12/29 作りたてのページは og/ranking.jpg のまま来て止まった
for a, b in PAIRS:
    if a not in s:
        sys.exit("元のページに見つかりません（to_life.py を直す）: " + a)
    s = s.replace(a, b)
# 11/13 関東はアフィリエイトが本来（オーナー 11/9）。解体そのものの提携先は無いので、解体の前の片付けに A8 ぽいみつ（11/13 提携）を1つ。広告の断りはページの上と下だけ。
_POI = "4BGK80+84BWCI+5Y1K+5YZ76"
_KATA = ('<a class="kt-b" href="https://px.a8.net/svt/ejp?a8mat=' + _POI + '" rel="nofollow sponsored noopener" target="_blank" data-k="片付けの一括見積り" style="margin-top:12px">'
         '解体の前に、家の中の片付けの見積りをくらべる<small>無料・不用品回収をまとめて見積り（ぽいみつ）</small></a>'
         '<img border="0" width="1" height="1" src="https://www16.a8.net/0.gif?a8mat=' + _POI + '" alt="" style="position:absolute;width:1px;height:1px;opacity:0">')
for _a, _b in (('</li></ul><button type="button" class="kt-k"', '</li></ul>' + _KATA + '<button type="button" class="kt-k"'),
               ('更新</div></div>', '更新・広告（PR）を含みます</div></div>'),
               ('<a class="back" href="/fudosan-list">', '<p class="kt-n" style="text-align:center;margin:18px 0">このページのリンクの一部は広告（PR）です</p><a class="back" href="/fudosan-list">')):
    if s.count(_a) != 1:
        sys.exit("広告の段の目印が見つかりません（to_life.py を直す）: " + _a)
    s = s.replace(_a, _b, 1)
# 11/17 関東の本当の住所が kanto.townnote.app になった（それは関東の物なので数えない。kansai.townnote.app や townnote.app だけは止める）
bad = re.findall(r"[^\n]{0,12}(?:関西|近畿|大阪|神戸|townnote|TOWN|assets/ogp|\"assets/)[^\n]{0,12}", s.replace("kanto.townnote.app", "KANTO-HOST").replace("kanto\\.townnote", "KANTO-HOST"))
if bad:
    sys.exit("関西の言葉・部品が残っています: " + " / ".join(bad[:5]))
open(dst, "w", encoding="utf-8").write(s)
print("書いた:", dst, len(s))
