"""「あの工事、何ができる？」（/kaiten/kouji と /kaiten/kouji-〇〇）。12/25 月。
大きな店（売り場1,000㎡をこえる店）は、開く8か月ほど前に役所へ届け出て、その書類が公開される（大規模小売店舗立地法）。
会社の発表より先に「何ができるか」を書けるので、街で工事を見た人の問いに答えるページを作る。
元は tools/kaiten/kouji.json だけ。書類にある事だけを書き、日は「早くて」か「予定」と書く。
日の読み方（12/25 に気づいた）：大きな店は、届け出から8か月たつまで開けない（法5条4項）。書類の日は「8か月ちょうど後」が多く、
開店日ではなく「いちばん早い日」。haya() がそれを見分け、その時は「早くて〇月〇日」と書く。
会社が正式に発表したら、kansai.json に足して kouji.json の kaiten に1店ページの名前を書く（こちらのページから案内する）。
開店の投稿・件数の機械とは混ぜない（届け出の日に「きょうオープン」と出さないため、kansai.json には入れない）。"""
import datetime
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
W = "月火水木金土日"
YAKUSHO = [  # 新しい届け出の一覧がある所（毎日の見張りは kanri/kakunin/kouji_yomi.py）
    ("大阪府", "https://www.pref.osaka.lg.jp/o110060/shogyoshien/daikibokouritenpo/08-5-1.html"),
    ("大阪市", "https://www.city.osaka.lg.jp/keizaisenryaku/page/0000373985.html"),
    ("堺市", "https://www.city.sakai.lg.jp/sangyo/shienyuushi/kojoricchi/daikibo/todokede/shinsetsu/r8_shinsetsu/index.html"),
    ("豊中市", "https://www.city.toyonaka.osaka.jp/machi/sangyoushinkou/kigyoricchi/daikibokouritenpo/todokede.html"),
    ("茨木市", "https://www.city.ibaraki.osaka.jp/kikou/sangyo/shoukou/menu/daikibotyukibokouritenpo/tensyutsu/50375.html"),
    ("京都市", "https://www.city.kyoto.lg.jp/sankan/page/0000353256.html"),
    ("京都府", "https://www.pref.kyoto.jp/daikibo/juran.html"),
    ("滋賀県", "https://www.pref.shiga.lg.jp/fb00/6536.html"),
    ("神戸市", "https://www.city.kobe.lg.jp/a31812/business/sangyoshinko/shokogyo/koritenporitchi/daitenhp/index.html"),
    ("兵庫県", "https://web.pref.hyogo.lg.jp/ks21/wd24_000000018.html"),
    ("兵庫県の会議", "https://web.pref.hyogo.lg.jp/ks21/wd24_000000025.html"),  # 1/1 届け出の前の計画（議案書・議事録）が出る＝いちばん早い
    ("奈良県", "https://www.pref.nara.lg.jp/n101/31662.html"),
    ("和歌山県", "https://www.pref.wakayama.lg.jp/prefg/060300/rittiho/rittihou.html"),
]
from urllib.parse import quote
TENNIS = 23.77 * 10.97  # ダブルスのコート1面（㎡）


def load():
    p = os.path.join(HERE, "kouji.json")
    return json.load(open(p, encoding="utf-8"))["items"] if os.path.exists(p) else []


def _d(s): return datetime.date.fromisoformat(s)
def _j(d): return f"{d.year}年{d.month}月{d.day}日"
def _basho(x): return re.sub(r"^(大阪|京都)市(?=.+区)", "", x["city"]) + x["machi"]


def haya(x):
    """書類の日が、届け出の8か月後（＝開いてよい最初の日）と同じなら True。plan＝届け出の前の計画書（兵庫県の部会の議案書）で、月までしか無い物"""
    if x.get("plan"): return False
    t = _d(x["todoke"]); m = t.month + 7; y, m = t.year + m // 12, m % 12 + 1
    hajime = datetime.date(y, m, 1) + datetime.timedelta(days=t.day - 1)
    return (_d(x["d"]) - hajime).days <= 3


def _jun(x):
    """並べる日。会社が「2027年秋」のように発表した店（kou）は、書類の日ではなく発表の方で並べる"""
    return x["kou"]["d"] if x.get("kou") else x["d"]


def live(today):
    """予定の日から30日（会社の発表が「秋」などの時は120日）たった物は外す（開いた店は 1店ページ が受け持つ）"""
    return sorted((x for x in load() if (today - _d(_jun(x))).days <= (120 if x.get("kou") else 180 if haya(x) else 30)), key=_jun)


def sugi(x, today=None):
    """届け出の「早くて」の日が過ぎたのに、会社の開店日がまだ分からない店（1/1 平和堂 城陽が 1/3 から「予定日は過ぎました」と出る所だった）"""
    return haya(x) and not x.get("kou") and (today or datetime.date.today()) > _d(x["d"])


def link_of(pl2, today):
    """同じ市・区の1店ページから、工事のページへの1行"""
    xs = [x for x in live(today) if pl2 and pl2.startswith(x["city"])]
    return "".join(f'<p class="sp-more"><a href="/kaiten/kouji-{x["id"]}" data-k="1店｜あの工事">{_basho(x)}の工事、何ができる？ →</a></p>' for x in xs[:2])


def _sec(h, inner): return f'<section class="sp-sec"><h2>{h}</h2>{inner}</section>'


def _dl(rows): return '<dl class="sp-dl">' + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows) + "</dl>"


def _page(shell, esc, base, name, title, h1, desc, kata, icon, when, lead, rows, btn, secs, ld):
    """1店ページ・館のまとめと同じ部品で組む"""
    t = shell
    a = t.index('<nav class="sp-bc"'); b = t.index('<div class="kfol">')
    bc = (f'<nav class="sp-bc" aria-label="現在地"><a href="/kaiten">関西の開店・閉店ニュース</a> › '
          + ('<a href="/kaiten/kouji">あの工事、何ができる？</a> › ' if name != "kouji" else "") + f"{esc(h1)}</nav>")
    hero = re.search(r'<div class="sp-hero">.*?<div class="tp">', t, re.S).group(0)
    hero = re.sub(r'<svg.*?</svg>', icon, hero, count=1, flags=re.S)
    hero = re.sub(r'(<span class="lb">)[^<]*', r'\1NEXT', hero, count=1)  # 借りた皮の種類の字（DRUG など）が残るのを防ぐ（12/29）
    body = (bc + hero + f'<span class="gn">{esc(kata)}</span><span class="tag open">工事中・計画</span></div><h1>{esc(h1)}</h1></div></div>' + when
            + f'<p class="sp-pt">{esc(lead)}</p>' + (_dl(rows) if name != "kouji" else "")
            + f'<div class="sp-btn">{btn}<button type="button" class="s" id="sh" data-k="あの工事｜送る">LINEなどで送る</button></div>' + "".join(secs))
    t = t[:a] + body + t[b:]
    url = f"{base}kaiten/{name}"; old = re.search(r'<link rel="canonical" href="([^"]+)"', t)
    t = re.sub(r"<title>.*?</title>", lambda m: f"<title>{esc(title)}</title>", t, count=1, flags=re.S)
    for prop in ('<meta name="description" content="', '<meta property="og:description" content="'):
        t = re.sub("(" + re.escape(prop) + ')[^"]*', lambda m: m.group(1) + esc(desc), t, count=1)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc(h1), t, count=1)
    if old: t = t.replace(f'"{old.group(1)}"', f'"{url}"')
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', "", t, flags=re.S).replace('<meta name="robots" content="noindex,follow">', "")
    return t.replace("</head>", "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in ld) + "</head>", 1)


def _when(x):
    if x.get("kou"):
        return (f'<div class="sp-when" data-d="{_jun(x)}" data-k="open"><b>{x["kou"]["t"]}<small>に、{(x["kou"]["n"][:-1] + "が" if x["kou"].get("n") else x["mise"] + "が") if x.get("sai") else x["mise"] + "が"}{"完成する" if x.get("sai") else "開く"}{"見込み" if x["kou"].get("h") else "予定"}</small></b>'
                '<span class="cd" id="cd" style="display:none"></span></div>')
    if sugi(x):  # 日付（data-d）を入れない＝「〇日前に開店」と出さない
        return f'<div class="sp-when"><b>開く日はこれから<small>　{x["mise"]}の正式な開店日は、まだ見つかっていません</small></b></div>'
    d = _d(x["d"])
    y = f"{d.year}年" if (d - datetime.date.today()).days > 300 else ""  # 1年近く先の日は年も書く（2028年の店が「10/1」だけだった・12/29）
    return (f'<div class="sp-when" data-d="{x["d"]}" data-k="open"><b>{y}{d.month}/{d.day}<small>（{W[d.weekday()]}）{"以降に、" + x["mise"] + "が開く予定" if haya(x) else x["mise"] + "が開く予定"}</small></b>'
            f'<span class="cd" id="cd"{" style=display:none" if haya(x) else ""}></span></div>')


def _oku(man):
    """11320 → 1億1,320万円"""
    o, m = divmod(int(man), 10000)
    return (f"{o}億" if o else "") + (f"{m:,}万" if m or not o else "") + "円"


def _chikaku(k, today, spd):
    """同じ市か区で、これから開く店・閉まる店（と、この30日に開いた店）。1/1 来た人の行き先が、遠い街の工事とおでかけだけだった"""
    import hashlib
    try: its = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kansai.json"), encoding="utf-8"))["items"]
    except Exception: return []
    machi = re.sub(r"^.+市(?=.+区$)", "", k or "")
    if len(machi) < 2: return []
    shi = (k or "")[:-len(machi)] if k.endswith(machi) else ""  # 「北区」「西区」は市の名前も合う時だけ
    out = []
    for x in its:
        pl = re.sub(r"\s", "", (x.get("pl") or ""))
        if x.get("fuzzy") or not re.search(r"(?:^|[都府県市・（])" + re.escape(machi), pl) or (shi and shi not in pl) or (not shi and machi.endswith("区") and "市" + machi in pl): continue  # 東京の中央区に相模原市中央区の店が出ていた
        n = (_d(x["d"]) - today).days
        if n < (-30 if x["k"] == "open" else 0): continue
        sl = x.get("slug") or x["d"].replace("-", "") + "-" + hashlib.sha1((x["n"] + "|" + x["u"]).encode()).hexdigest()[:6]
        f = os.path.join(spd, sl + ".html")
        if os.path.exists(f) and "data-moved" not in open(f, encoding="utf-8").read(900): out.append((n < 0, abs(n), x, sl))
    return [(x, sl) for _, _, x, sl in sorted(out, key=lambda v: v[:2])[:4]]


def _tochi_meyasu(x, eki):
    """1/1 いちばん近い駅の近くの、家が建つ土地の値段（国の地価公示の1か所をそのまま・大阪と兵庫だけ）。
    57人が来て31人が半分まで読むのに「いくらで売れる」は0＝聞く前に見える答えが無かった。
    同じ市で、駅から1.5km以内の物だけ。工事の場所が駅から2kmより遠い時は出さない"""
    global _CHIKA
    if _CHIKA is None:
        try: _CHIKA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../uru_guide/eki_chika.json"), encoding="utf-8"))
        except OSError: _CHIKA = {}
    m = re.search(r"約([\d,.]+)(km|m)", eki)
    if m and float(m[1].replace(",", "")) * (1000 if m[2] == "km" else 1) > 2000: return ""
    shi = re.sub(r"^.+郡", "", x["city"]); machi = re.sub(r"[\d０-９一二三四五六七八九十]+丁目.*$|[\d０-９].*$", "", x.get("machi") or "")
    c = []
    for k, v in _CHIKA.items():
        ken, n = k.split("|", 1); n = re.sub(r"駅$", "", n)
        if not ken.startswith(x["p"]) or not re.search(r"(?<![一-龥ァ-ヴー])" + re.escape(n) + r" ?駅", eki): continue
        c += [(machi not in q["jusho"] if machi else True, q["m"], n, q, ken) for q in v if q["yo"] == "住宅" and q["m"] <= 1500 and shi in q["jusho"]]
    if not c: return ""
    _, mm, n, q, ken = min(c, key=lambda t: t[:2])
    ad = q["jusho"].replace(ken, "", 1).replace(x["city"], "", 1); ad = re.split(r"字|[\d０-９一二三四五六七八九十]+(?:丁目|番)|[\d０-９]", ad)[0].strip()
    man = f"{q['en'] / 10000:g}"
    return f"{n}駅の近く（{ad}・駅から{mm:,}m）の家が建つ土地は、1㎡{man}万円です。100㎡（約30坪）なら、約{_oku(round(q['en'] / 10000 * 100, -1 if q['en'] >= 100000 else 0))}の計算です（2026年1月1日の地価公示の1か所。売れる値段とはちがいます）。"


_CHIKA = None

def _tochi_hyou(ty, num, k=""):
    """1/2 表の中に「近くの土地」の1行。押されるのは最初の画面のボタンばかり（1店ページの「公式の発表」18回・ほかは全部あわせて約10回）
    なのに、土地の話は画面2つ下にしか無かった。数字はすぐ下の段と同じ物。数字が無い街は出さない"""
    m = re.search(r"^(.+?駅の近く).*?1㎡([\d.]+)万円", ty or "") or re.search(r"^(.+?)の家が建つ土地は、平均で1㎡([\d.]+)万円", ty or "")
    if m: return f"1㎡ {m[2]}万円（{m[1]}{'の1か所' if m[1].endswith('近く') else 'の平均'}・2026年の地価公示）"
    m = re.search(r"前の年から([+\-−]?[\d.]+%)", num or "")
    return f"住宅地の値段は前の年から{m[1]}（{k}の平均・2026年の地価公示）" if m and k else ""



def pages(today, spd, esc, base, icons, machi_nums):
    xs = live(today); made = []
    if not xs: return made
    # 皮は、写真の無い1店ページを借りる
    shell = next((t for t in (open(os.path.join(spd, f), encoding="utf-8").read() for f in sorted(os.listdir(spd)) if re.match(r"\d{8}-", f))
                  if '<nav class="sp-bc"' in t and '<div class="kfol">' in t and 'class="sp-ph"' not in t), None)
    if not shell: return made
    ic = lambda x: f'<svg viewBox="0 0 24 24">{icons["pill" if x["kata"] == "ドラッグストア" else "cart"]}</svg>'

    def li(x):
        d = _d(x["d"]); itsu = "開く日はまだ分かっていません" if sugi(x, today) else x["kou"]["t"] + ("の見込み" if x["kou"].get("h") else "の予定") if x.get("kou") else f"{'早くて' if haya(x) else ''}{d.year}年{d.month}/{d.day}{'' if haya(x) else 'の予定'}"
        hint = x["ekin"] + "の近く" if x.get("ekin") else f"{'建物' if x.get('shi') else '売り場'}{x['m2']:,}㎡"
        return (f'<a href="/kaiten/kouji-{x["id"]}" data-k="あの工事｜1件">{esc(_basho(x))} → {esc(x["mise"])}'
                f'<small>{itsu}・{esc(x["kata"])}・{esc(hint)}</small></a>')

    chui = ("ここに書いた日・広さ・時間は、店が役所へ届け出た書類の予定です。大きな店は、届け出から8か月たつまで開けません。「早くて」と書いた日は、その8か月がすぎる日です。本当の開店は、もっとおそくなることがあります。"
            "会社が正式な開店日を発表したら、このページも書きかえます。")
    for x in xs:
        hy = haya(x); d, td = _d(x["d"]), _d(x.get("todoke") or x["d"]); b = _basho(x); nani = x.get("nani") or f"{x['kata']}の「{x['mise']}」"; men = x["m2"] / TENNIS
        h1 = f"{b}の工事、何ができる？"
        kou = x.get("kou"); itu = kou["t"] if kou else f"{'早ければ' if hy else ''}{d.year}年{d.month}月"
        # 街の人は番地より駅の名前で探す → 近い駅（ekin）がある所は、題と書き出しに駅の名前を入れる
        if x.get("ekin"): title = f"{x['ekin']}の近くの工事、何ができる？｜{b}に{x['mise']}・{itu}{'完成' if x.get('sai') else ''}"
        else: title = f"{b}の工事、何ができる？｜{x['mise']}が{itu}に{'開店' if hy and not kou else '開く予定'}"
        sg = sugi(x, today)
        if sg: title = f"{x['ekin'] + 'の近く' if x.get('ekin') else b}の工事、何ができる？｜{b + 'に' if x.get('ekin') else ''}{x['mise']}・開く日はこれから"
        lead = f"{b}には、{nani}ができる予定です。" + (f"{x['yaku']}への届け出では、早くて{_j(d)}（{W[d.weekday()]}）。" if hy else f"開く日は、{x['yaku']}が公開している書類で{_j(d)}（{W[d.weekday()]}）となっています。")
        # kou の h＝会社の発表ではなく、専門メディアの記事で分かった日（12/26 オーケー若江岩田：書類は 1/23・記事は 5月）。「発表」と書かない
        kh = (kou or {}).get("h")
        if kh: lead = f"{b}には、{nani}ができる予定です。開くのは{kou['t']}の見込みと、{kou['k']}が伝えています。{x['yaku']}への届け出では、早くて{_j(d)}（{W[d.weekday()]}）から開けます。"
        elif kou and kou.get("s"): lead = f"{b}には、{nani}ができる予定です。開くのは{kou['t']}と、{x['yaku']}が公開している計画の書類に書いてあります。"
        elif kou: lead = f"{b}には、{nani}ができます。{kou['k']}が「{kou['t']}に開業」と発表しています。広さや駐車場は、{x['yaku']}が公開している書類で分かりました。"
        elif sg: lead = f"{b}には、{nani}ができる予定です。{x['yaku']}への届け出では、{_j(d)}から店を開けられます。正式な開店日は、まだ見つけられていません。"
        elif today > d: lead = f"{b}には、{nani}ができる予定です。{x['yaku']}が公開している書類の予定日（{_j(d)}）は過ぎました。開いたかどうかは、店の公式ページでご確認ください。"
        if x.get("sai"): lead = f"{b}には、{nani}ができます。{kou.get('n', '')}完成は{kou['t']}の予定と、{kou['k']}が発表しています。"  # 1/2 駅前の大きな再開発：元は届け出でなく市と会社の発表
        if x.get("ekin"): lead = f"{x['ekin']}の近く、" + lead
        hiro = f"{x['m2']:,}㎡（テニスコート約{men:.0f}面分）"
        rows = [("できる物", esc(x["mise"] if x.get("nani") else f"{x['mise']}（{x['kata']}）")), ("いつ", f'{esc(kou["t"])}の{"見込み" if kh else "予定"}（<a href="{esc(kou["u"])}" target="_blank" rel="noopener" data-k="あの工事｜会社の発表">{"伝えた記事" if kh else "発表のくわしい内容"} ↗</a>）' if kou and not kou.get("s") else f'{esc(kou["t"])}の予定' if kou else esc(f"正式な日はまだ分かっていません（届け出では{_j(d)}から開けます）" if sg else (f"早くて {_j(d)}（{W[d.weekday()]}）" if hy else f"{_j(d)}（{W[d.weekday()]}）の予定"))), ("場所", esc(x["p"] + "・" + x["ad"]))]
        if x.get("eki"): rows.append(("駅から", esc(x["eki"])))
        if x.get("tm"): rows.append(("営業時間", esc(x["tm"] + "の予定")))
        rows.append(("建物の広さ" if x.get("shi") else "売り場の広さ", esc(hiro)))
        if x.get("car"): rows.append(("駐車場", f"{x['car']}台" + (f"（{esc(x['cart'])}）" if x.get("cart") else "") + (f"・自転車{x['bike']}台" if x.get("bike") else "")))
        # 12/31 表が長く、「いくらで売れる」が画面3つ分下だった → 書類だけの事（店名・建てる会社・届け出た日）は下の段へ
        sho = [("事業の名前" if x.get("sai") else "書類の店名", esc(x["na"]))]
        if x.get("tate"): sho.append(("建てる会社", esc(x["tate"])))
        if not x.get("sai"): sho.append(("計画書を出した日" if x.get("plan") else "届け出た日", esc(_j(td))))
        _k0, _u0, _n0 = machi_nums(x["ad"]); _th = _tochi_hyou(_tochi_meyasu(x, str(x.get("eki") or "")), _n0, _k0)
        if _u0 and _th: rows.append(("近くの土地の値段", f'{esc(_th)}<br><a href="/moushikomi?lite=1&amp;want={quote("査定してほしい")}&amp;memo={quote(_k0 + "の家か土地が、いくらで売れるか知りたいです。")}" data-k="あの工事｜表の土地">うちならいくら？ 無料で聞く →</a>'))
        rows += [("元の発表" if x.get("sai") else "元の書類", f'<a href="{esc(x["u"])}" target="_blank" rel="noopener" data-k="あの工事｜元の書類">{esc(x["yaku"])}{"の発表" if x.get("sai") else "の公開書類"} ↗</a>'
                  + (f'　<a href="{esc(x["u2"])}" target="_blank" rel="noopener" data-k="あの工事｜くわしい書類">{"もう1つの発表" if x.get("sai") else "くわしい届出書"} ↗</a>' if x.get("u2") else ""))]
        secs = [_sec("どう変わる？" if x.get("shi") else "どんな店になる？", f'<p class="sp-pt">{esc(x["memo"])}</p>')]
        qa = [(f"{x['ekin'] + 'の近くの' if x.get('ekin') else b + 'の'}工事は何ができる？", f"{nani.translate(str.maketrans('', '', '「」'))}です。{x['yaku']}が公開している書類で分かります。"),
              ("いつ開く？", f"{kou['t']}の見込みです。{kou['k']}が伝えています。会社の正式な開店日はまだ見つけられていません。役所の書類では、早くて{_j(d)}から開けます。" if kh else f"{kou['t']}の予定です。{x['yaku']}が公開している計画の書類に書いてあります。会社の正式な開店日は、まだ見つけられていません。" if kou and kou.get("s") else f"{kou['t']}の予定です。{kou['k']}が発表しています。" if x.get("plan") else f"{kou['t']}の予定です。{kou['k']}が発表しています。役所の書類では、早くて{_j(d)}から開けます。" if kou else f"正式な開店日は、まだ見つけられていません。届け出では{_j(d)}から開けますが、その日に開くとは決まっていません。" if sg else f"早くて{_j(d)}です。届け出から8か月たつまで開けない決まりで、これはその最初の日です。正式な開店日は、会社の発表を待ってください。" if hy else f"書類では{_j(d)}の予定です。変わることがあります。"),
              ] + ([("車で行ける？", f"駐車場は{x['car']}台の予定です。" + (("24時間使えます。" if x["cart"] == "24時間" else f"使えるのは{x['cart']}です。") if x.get("cart") else ""))] if x.get("car") else []) + [tuple(q) for q in x.get("qa", [])]
        if x.get("sai"): qa[0], qa[1] = (qa[0][0], f"{nani}です。"), ("いつできる？", f"{kou.get('n', '')}完成は{kou['t']}の予定と、{kou['k']}が発表しています。店やビルが開く日は、まだ見つけられていません。")
        secs.append(_sec("よくある質問", '<dl class="sp-dl">' + "".join(f"<dt>{esc(q)}</dt><dd>{esc(a)}</dd>" for q, a in qa) + "</dl>"))
        hoka = sorted((y for y in xs if y is not x), key=lambda y: (y["city"] != x["city"], y["p"] != x["p"], _jun(y)))[:4]
        secs.append(_sec("工事の名前と会社" if x.get("sai") else "役所の書類にある事", _dl(sho)))
        if hoka: secs.append(_sec("ほかの工事は何ができる？", '<div class="drel">' + "".join(li(y) for y in hoka) + "</div>"
                                  + '<p class="sp-more"><a href="/kaiten/kouji" data-k="あの工事｜一覧">「あの工事、何ができる？」の一覧 →</a></p>'))
        if x.get("kaiten"): secs.insert(0, f'<p class="sp-more"><a href="/kaiten/{esc(x["kaiten"])}" data-k="あの工事｜正式な発表">正式な開店日が発表されました：店のページへ →</a></p>')
        k, u, num = machi_nums(x["ad"])
        if u:  # 12/30 いちばん人が来る形（山科のイオン 1本で25人）なのに、近くに家を持つ人の行き先が無かった
            # 12/31 よくある質問の後ろでは、半分の人が届く前に帰っていた → 「どんな店になる？」のすぐ後へ
            secs.insert(2 if x.get("kaiten") else 1, _sec(f"{re.sub(r'^(?:大阪|京都|神戸|堺|横浜|川崎|さいたま|千葉|相模原)市(?=.+区)', '', k)}の家と土地は、いまいくら？",
                (f'<p class="sp-pt">{esc(_ty)}</p>' if (_ty := _tochi_meyasu(x, str(x.get("eki") or ""))) else "")
                + (f'<p class="sp-pt">{esc(num)}街全体の数字です。</p>' if num else "")
                + f'<p class="sp-chk">近くに家や土地がある方は、いまの値段を無料で聞けます。お名前は書かなくても大丈夫です。</p><p class="sp-more oki"><a href="/moushikomi?lite=1&amp;want={quote("査定してほしい")}&amp;memo={quote(k + "の家か土地が、いくらで売れるか知りたいです。")}" data-k="あの工事｜いくらで売れる">いくらで売れるか、無料で聞く →</a></p>'
                + f'<p class="sp-more"><a href="{u}" data-k="あの工事｜街の相場">街の相場をくわしく見る →</a></p>'))
        km = k or x["city"]; ck = _chikaku(km, today, spd)
        if not ck and re.search(r".市.+区$", km): km = re.sub(r"(?<=市).+区$", "", km); ck = _chikaku(km, today, spd)  # 区に無ければ市で
        if ck:
            def li2(y, sl):
                dy = _d(y["d"]); return (f'<a href="/kaiten/{sl}" data-k="あの工事｜この街の店">{esc(y["n"])}<small>{dy.month}/{dy.day} '
                                         + ("閉店" if y["k"] == "close" else "期間限定" if y["k"] == "pop" else "オープン") + "</small></a>")
            cl, op, dn = (any(f(y) for y, _ in ck) for f in (lambda y: y["k"] == "close", lambda y: y["k"] != "close" and _d(y["d"]) >= today, lambda y: _d(y["d"]) < today))
            hd = "・".join(w for w, f in (("開く店", op), ("閉まる店", cl), ("最近開いた店", dn)) if f)
            ix = next((i for i, v in enumerate(secs) if "<h2>よくある質問</h2>" in v), len(secs))
            secs.insert(ix, _sec(f"{re.sub(r'^.+市(?=.+区$)', '', km)}で{hd}", '<div class="drel">' + "".join(li2(y, sl) for y, sl in ck) + "</div>"))
        _ch = "広さ・時間・駐車場は、建てる会社が県に出した計画の書類の予定です。変わることがあります。" if x.get("shi") and not x.get("sai") else "完成の時期と中身は、市と会社の発表にある予定です。変わることがあります。" if x.get("sai") else chui
        secs.append(f'<p class="sp-chk">{_ch}書類は{_j(_d(x["seen"]))}に確かめました。</p>')
        q = "".join(["https://www.google.com/maps/search/?api=1&amp;query=", __import__("urllib.parse").parse.quote({"大阪": "大阪府", "京都": "京都府"}.get(x["p"], x["p"] + "県") + re.split(r"の一部|ほか", x["ad"])[0])])
        btn = (   # 12/31 黒い大きいボタンは「いくらで売れる」1つに。書類は表の「元の書類」から
               f'<a class="s" href="{q}" target="_blank" rel="noopener" data-k="あの工事｜地図">この辺りの地図</a>'
               # 1/2 着いた65人の半分が途中まで読むのに、次に押す物がほとんど無かった（下の方の1行は0回）→ 続きを毎日見られる所を上のボタンに
               f'<a class="s" style="order:9;flex:1 1 100%;grid-column:1/-1" href="https://www.threads.com/@fudousan_ai_si" target="_blank" rel="noopener" data-k="あの工事｜Threads">街の工事と開店を毎日 Threads で見る ↗</a>')
        url = f"{base}kaiten/kouji-{x['id']}"
        ld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q_, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q_, a_ in qa]},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "関西の開店・閉店ニュース", "item": base + "kaiten"},
                  {"@type": "ListItem", "position": 2, "name": "あの工事、何ができる？", "item": base + "kaiten/kouji"},
                  {"@type": "ListItem", "position": 3, "name": h1, "item": url}]}]
        desc = f"{lead}{'建物' if x.get('shi') else '売り場'}は{x['m2']:,}㎡" + (f"、駐車場は{x['car']}台" if x.get("car") else "") + (f"、営業は{x['tm']}の予定" if x.get("tm") else "") + "。"
        desc = desc[:150]
        name = f"kouji-{x['id']}"
        open(os.path.join(spd, name + ".html"), "w", encoding="utf-8").write(
            _page(shell, esc, base, name, title, h1, desc, x["kata"], ic(x), _when(x), lead, rows, btn, secs, ld)); made.append(name)

    # 一覧
    nx = next((x for x in xs if _d(x["d"]) >= today and not x.get("kou")), xs[0])
    lead = f"街で見かける工事が何になるかを、役所の公開書類から調べています。いま分かっているのは{len(xs)}か所。つぎは{_basho(nx)}の{nx['mise']}。店を開けるのは、早くて{_d(nx['d']).month}月{_d(nx['d']).day}日からです。"
    towns = {}
    for x in xs: towns.setdefault(x["city"], []).append(x)
    rows = [("載せている所", esc("・".join(f"{c}{len(v)}" for c, v in towns.items()))),
            ("元の書類", "　".join(f'<a href="{u}" target="_blank" rel="noopener" data-k="あの工事｜元の一覧">{n} ↗</a>' for n, u in YAKUSHO))]
    qa = [("どうして開店の前に分かる？", "売り場が1,000㎡をこえる店は、開く前に都道府県か大きな市へ届け出る決まりがあります（大規模小売店舗立地法）。その書類は、だれでも見られます。"),
          ("載っていない工事は？", "売り場が1,000㎡までの店・マンション・病院などは、この届け出がいりません。工事の現場にある「建築計画のお知らせ」や「確認済」の板に、建物の使い道が書いてあります。"),
          ("書いてある日に必ず開く？", "必ずではありません。大きな店は、届け出から8か月たつまで開けない決まりです。書類には、その8か月がすぎる日を書く店が多く、本当の開店はもっとおそくなることがあります。このページでは、そういう日を「早くて」と書いています。")]
    secs = [_sec("場所から見る", '<div class="drel">' + "".join(li(x) for x in xs) + "</div>"),
            _sec("気になる工事がある？", '<p class="sp-pt">場所を教えてください。役所の書類で調べて、分かった物をこの一覧に足します。</p><p class="sp-more"><a href="/contact" data-k="あの工事｜場所を教える">工事の場所を教える →</a></p>'),
            _sec("何を見て調べている？", _dl(rows)),
            _sec("よくある質問", '<dl class="sp-dl">' + "".join(f"<dt>{q}</dt><dd>{a}</dd>" for q, a in qa) + "</dl>"),
            f'<p class="sp-chk">{chui}</p>']
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "name": "あの工事、何ができる？", "numberOfItems": len(xs), "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": f"{_basho(x)}の工事：{x['mise']}", "url": f"{base}kaiten/kouji-{x['id']}"} for i, x in enumerate(xs)]}]
    title = f"あの工事、何ができる？｜関西の大きな新しい店{len(xs)}か所（{'・'.join(list(dict.fromkeys(x['mise'] for x in xs))[:4])}ほか）"
    open(os.path.join(spd, "kouji.html"), "w", encoding="utf-8").write(
        _page(shell, esc, base, "kouji", title, "あの工事、何ができる？", lead + "店の名前・開く予定の日・広さ・駐車場が分かります。", "関西", f'<svg viewBox="0 0 24 24">{icons["bldg"]}</svg>', _when(nx), lead, rows,
              '<a class="p" href="/kaiten" data-k="あの工事｜開店一覧">関西の開店・閉店を見る</a>', secs, ld)); made.append("kouji")
    return made
