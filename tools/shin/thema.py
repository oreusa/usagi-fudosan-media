"""12/25 月：季節の行事ごとのまとめ（/setsubun・/ume・/ichigo・/hina・/ebisu）。
節分だけで関西・関東あわせて約50件を持っているのに、「節分 豆まき 2027 大阪」のように探す人が着く1枚が無かった。
おでかけの一覧に入っている催しから、題で選んで日の順に並べるだけ（事実は足さない・終わった催しは自動で外れる）。
関西 tools/shin/thema.py と関東 scripts/shin_thema.py は同じ物（片方を直したら両方）。"""
import json
import os
import re

W = "月火水木金土日"
# 道・題・題で選ぶ形・外す形・種類 [(鍵, 名前, 色, 題と説明にある言葉)]（上から当てる・最後は「それ以外」）
THEMA = [
    {"id": "setsubun", "h": "節分・豆まき", "ti": "節分・豆まき2027｜何日の何時から・無料で行ける神社とお寺", "re": r"節分|豆まき|追儺", "ng": r"鬼追い",
     "k": [("mame", "豆まき", "#B0533A", r"豆まき|豆撒|福豆"), ("sechi", "節分の行事", "#5B4B8A", "")],
     "n": "豆まきは1日に何回もある所と、1回だけの所があります。福豆が無くなり次第終わる所も多いので、始まりの少し前に着くのが安心です。"},
    {"id": "ebisu", "h": "十日えびす・初えびす", "ti": "十日えびす2027｜宵えびす・本えびす・残り福の日と時間", "re": r"えびす|ゑびす|戎", "ng": r"橋筋|恵比寿|イルミ|展[（(]|展$",
     "k": [("ebisu", "えびす", "#B7862A", "")],
     "n": "福笹や福娘の時間、夜どおし開くかどうかは神社ごとに違います。まわりの道は車が通れない時間があるので、電車が安心です。"},
    {"id": "tondo", "h": "どんど焼き・とんど", "ti": "どんど焼き・とんど焼き2027｜正月飾りを燃やす日・点火の時間・場所", "re": r"どんど|とんど|左義長|古神札|古札焼納", "ng": r"",
     "k": [("jinja", "神社とお寺", "#B0533A", r"神社|八幡|天神|大社|神宮|寺(?!尾|町|田)"), ("machi", "公園・町の行事", "#8A6A2F", "")],
     "n": "燃やせる物は所ごとに決まりがあります。プラスチックや人形、ミカンなどを外してから持って行くと安心です。前の日までに預ける所や、風が強いと日が変わる所もあるので、行く日の朝に公式を見てください。"},
    {"id": "dezome", "h": "消防出初式", "ti": "消防出初式2027｜いつ・何時から・一斉放水とはしご乗りの時間", "re": r"出初", "ng": r"クイズラリー",
     "k": [("dezome", "出初式", "#B0322F", "")],
     "n": "一斉放水は式の終わりごろの所が多いです。水がかかる場所があるので、タオルがあると安心です。会場に駐車場が無い所も多く、火事や地震、強い風などで中止になることがあります。"},
    {"id": "ume", "h": "梅まつり・盆梅展", "ti": "梅まつり・盆梅展2027｜開く日・時間・入園料", "re": r"(?<!青)梅(?!田|小路|酒|雨|干|宮)", "ng": r"陶器|マラソン|だるま",
     "k": [("bon", "盆梅", "#8A5A3B", r"盆梅"), ("ume", "梅まつり・梅林", "#C2557A", "")],
     "n": "日にちは主催が発表した開く期間です。花の見ごろは寒さで前後するので、出かける前に公式の開花のお知らせを見てください。盆梅は鉢植えの梅を室内で見る展示なので、雨の日も行けます。"},
    {"id": "ichigo", "h": "いちご狩り・いちごの催し", "ti": "いちご狩り2027｜いつからいつまで・料金・予約", "re": r"いちご|イチゴ|苺|ストロベリー|Strawberry", "ng": r"",
     "k": [("gari", "いちご狩り", "#C0392B", r"狩り|摘み"), ("fair", "いちごの催し", "#B0485A", "")],
     "n": "いちご狩りの料金は時期で変わり、春に近いほど安くなる園が多いです。育ち具合で急に休む日もあるので、行く日の朝に公式を見てください。"},
    {"id": "hina", "h": "ひなまつり・ひな人形", "ti": "ひなまつり2027｜ひな人形の展示・つるし雛めぐりの日と時間", "re": r"ひな祭|ひなまつり|ひな人形|ひなかざり|ひなめぐり|おひなさま|雛", "ng": r"奉仕会",
     "k": [("hina", "ひなまつり", "#C2557A", "")],
     "n": "3月3日より前に終わる展示もあります。町を歩いて回る催しは、店や家ごとに休みの日が違います。"},
    {"id": "tenrankai", "h": "展覧会・展示", "ti": "展覧会2027｜いつまで・料金・時間（美術館・博物館・百貨店）", "re": r"展$|展[（(「『 　]|展覧会|美術館|展示|原画展", "ng": r"盆梅|梅花展|物産|ひな|雛|ぼたん展|親子で|ワークショップ|工作|講座|講演|茶会|花火|イルミ|クリスマス|福引|スケート|出初|休館前の特別イベント",
     "k": [("bi", "美術・工芸", "#3B5BA5", r"美術館|画家|絵画|日本画|工芸|陶|版画|彫刻|浮世絵|アート"), ("hiroba", "いろいろな展示", "#2F7D9A", "")],
     "n": "いま見られる物を終わる日が近い順に、そのあとにこれから始まる物を並べています。美術館と博物館は月曜や祝日の次の日に休む所が多く、最後の日は早く閉まることがあります。入れるのは閉まる30分前までの所がほとんどです。"},
    {"id": "yuki", "h": "スケート・スキー・雪遊び", "ti": "スケートリンク・スキー場・雪あそび2026-2027｜いつまで・料金", "re": r"スケート|アイスリンク|アートリンク|雪あそび|雪遊び|雪まつり|雪祭|雪上|ソリ|そり遊び|スノー(?!ファンタジー|マン)|スキー", "ng": r"クリスマス|イルミ|シナぷしゅ|ソング|ザルカ",
     "k": [("sk", "スケート", "#3E6A8A", r"スケート|アイスリンク|アートリンク"), ("yu", "雪あそび・スキー", "#5B6B8C", "")],
     "n": "スケートは手袋が無いとすべれない所が多く、借りられる物は場所ごとに違います。雪の量で開く日や使えるコースが変わるので、行く日の朝に公式を見てください。"},
    {"id": "valentine", "h": "バレンタインの催し", "ti": "バレンタイン2027｜チョコの催事はいつから・どこで・時間", "re": r"バレンタイン|ショコラ|チョコ", "ng": r"明治ミルク",
     "k": [("saiji", "チョコの催事", "#7A4A34", r"催事|百貨店|近鉄|そごう|西武|東武|博覧会|パラダイス|チョコフェス|高島屋|タカシマヤ|阪急|阪神|三越|伊勢丹|サロン"), ("va", "作る・聞く", "#B0485A", "")],
     "n": "百貨店の催事は、はじめの数日だけ会員や予約の人が先に入れることがあります。人気の品は朝のうちに無くなるので、目当てがある時は公式で売り方を見てから出かけてください。"},
    {"id": "tokubetsu", "h": "冬の特別公開・特別拝観", "ti": "冬の特別公開・特別拝観2027｜京の冬の旅ほか・いつまで・拝観料", "re": r"特別公開|特別拝観|冬の旅|秘仏|初公開|特別開扉", "ng": r"展$",
     "k": [("fuyu", "京の冬の旅", "#6B4F8F", r"京の冬の旅"), ("toku", "ほかの特別公開", "#3E6A8A", "")],
     "n": "ふだんは入れないお堂や庭を、この時期だけ見られる物です。法要などで見られない日や時間があるので、行く日を決めてから公式の案内を見てください。"},
]

# MENU に出す季節（月日・から〜まで）。過ぎた行事は MENU から外れる（ページと下の一覧のリンクは残る）
KISETSU = {"/koyo": ("09-01", "12-31"), "/christmas": ("11-01", "12-25"), "/cake": ("10-01", "12-25"), "/toshikoshi": ("11-15", "01-01"), "/hatsumode": ("11-15", "01-20"), "/hatsuuri": ("11-01", "01-07"), "/nenmatsu": ("11-15", "01-07"),
           "/illumination": ("10-15", "03-31"), "/ebisu": ("12-20", "01-12"), "/tondo": ("12-28", "01-23"), "/dezome": ("12-28", "01-17"), "/setsubun": ("12-20", "02-03"), "/ume": ("12-20", "03-31"), "/ichigo": ("12-01", "05-31"), "/hina": ("01-10", "04-05"),
           "/yuki": ("12-01", "03-31"), "/valentine": ("01-05", "02-14"), "/tokubetsu": ("12-20", "03-31")}


def menu(rows, td):
    def ok(u):
        if u not in KISETSU: return True
        a, b = KISETSU[u]; m = td[5:10]
        return a <= m <= b if a <= b else (m >= a or m <= b)
    return [x for x in rows if ok(x[1])]


def owatta(folder, td, aru=()):
    """行事の時期が終わって作られなくなったまとめのページ（前に作った物が残っている）を「終わりました」に直す。
    1/1 先の日付で作って見つけた：どんど焼き・十日えびす・出初式が、終わると「0件 いまはありません」の空のページのまま残っていた。下の一覧（その年の日と時間）は記録として残す"""
    naoshita = []
    for T in THEMA:
        u = "/" + T["id"]; p = os.path.join(folder, T["id"] + ".html")
        if T["id"] in aru or u not in KISETSU or not os.path.exists(p): continue  # aru＝いま5件以上あって作り直した行事
        a, b = KISETSU[u]; y = td[:4]
        if not (td[5:] > b and (a > b and td[5:] < a or a <= b)): continue
        t = open(p, encoding="utf-8").read(); bun = f"{y}年の{T['h']}は終わりました。"
        if bun in t: continue
        n = re.sub(r'"note":"(?:[^"\\]|\\.)*"', lambda m: f'"note":"{bun}日と時間の記録は、下の一覧から見られます。","none":"{bun}"', t, count=1)
        if n == t: continue
        n = re.sub(r"(<title>[^｜<]*)", rf"\1（終わりました）", n, count=1)
        n = re.sub(r'(<meta name="description" content=")', lambda m: m.group(1) + bun, n, count=1)
        def also(m): return '"also":' + json.dumps(menu(json.loads(m.group(1)), td), ensure_ascii=False, separators=(",", ":"))
        n = re.sub(r'"also":(\[\[.*?\]\])', also, n, count=1)
        open(p, "w", encoding="utf-8").write(n); naoshita.append(T["id"])
    return naoshita


def _kiru(v, n):
    v = re.sub(r"\s+", " ", str(v or "")).strip()
    if len(v) > n:
        v = v[:n]
        m = re.search(r"(?:[。、／]|\s(?=[①-⑳]))(?:(?!\s[①-⑳])[^。、／])*$", v) or re.search(r"・[^・]*$", v)  # 1/2 「④14:45」が「④14:4」で切れていた
        if m and m.start() >= n * .4: v = v[:m.start()]
    if v.count("（") > v.count("）"): v = v[:v.rfind("（")]
    return v.rstrip("・、（ ／")


def _hitokoto(note, n=88):
    """説明の初めの文を n 字まで（文の途中では切らない）。1文目が長い時はその1文だけ"""
    out = ""
    for v in re.findall(r"[^。]*。", re.sub(r"\s+", " ", note).strip()):
        if out and len(out) + len(v) > n: break
        out += v
    return out


def _hi(d):
    import datetime
    x = datetime.date.fromisoformat(d)
    return f"{x.month}月{x.day}日（{W[x.weekday()]}）"


# 行事ごとに、その時に家で要る物だけ（1つずつ）。さがす言葉, 札の文
KAU = {"valentine": ("バレンタイン チョコレート", "行けない時は、チョコを楽天市場でさがす（PR）"),
       "hina": ("ひな人形 コンパクト", "家に飾るひな人形を楽天市場でさがす（PR）"),
       "setsubun": ("節分 豆 お面", "家の豆まきの豆とお面を楽天市場でさがす（PR）"),
       "yuki": ("キッズ スキー 手袋", "子どもの雪遊びの手袋を楽天市場でさがす（PR）")}


def _kau(i):
    """1/1 一覧に来た人が買える物が無かった → 楽天の道を「あわせて見る」の1枚目に"""
    k = KAU.get(i)
    if not k: return []
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sakuhin
    return [sakuhin.ichiran_link(*k)]


def pages(region, site, items, more, td, minimum=5):
    """[(id, 道, 題, 説明, page, items)]。minimum 件に届かない行事は作らない（関東の十日えびす など）"""
    key = lambda s: re.sub(r"\s", "", s or "")
    mo = {key(k): v for k, v in (more or {}).items()}
    made, out = [], []
    for T in THEMA:
        its, seen = [], set()
        for x in items:
            t = x.get("t") or ""
            if not re.search(T["re"], t) or (T["ng"] and re.search(T["ng"], t)): continue
            if not x.get("s") or not x.get("e") or x["e"] < td or key(t) in seen: continue
            seen.add(key(t))
            r = mo.get(key(t)) or mo.get(re.sub(r"20\d\d$", "", key(t))) or {}
            it = {k: x[k] for k in ("t", "u", "p", "s", "e", "a", "v", "ds", "f", "o", "im", "cr", "cu", "th", "cl", "dy") if x.get(k)}
            if not it.get("ds") and r.get("note"): it["ds"] = _hitokoto(r["note"])  # 12/27 関西は一覧の元に説明が無く、押した板と HTML の一覧が場所と日だけだった
            jikan, nedan = _kiru(r.get("time") or x.get("h"), 64), _kiru(r.get("price") or x.get("fe"), 40)
            bun = t + str(x.get("ds") or "") + str(r.get("note") or "") + str(r.get("time") or "")
            it["k"] = next(k for k, _, _, w in T["k"] if not w or re.search(w, bun))
            if it.get("f"): it["ks"] = [it["k"], "muryo"]
            it["hk"] = "／".join(v for v in (jikan, nedan) if v) or "時間は公式ページで確認"
            it["rows"] = [[a, b] for a, b in (("時間", _kiru(r.get("time") or x.get("h"), 160)), ("料金", _kiru(r.get("price") or x.get("fe"), 160))) if b]
            it["id"] = x.get("o") or key(t)[:20]
            its.append(it)
        if len(its) < minimum: continue
        its.sort(key=lambda i: (max(i["s"], td), i["e"], i["t"]))
        hi = {}
        for i in its:
            if i["s"] == i["e"]: hi[i["s"]] = hi.get(i["s"], 0) + 1
        ooi = max(hi, key=lambda d: (hi[d], d)) if hi else ""
        mur = sum(1 for i in its if i.get("f"))
        dl = (f"いちばん多い日は {_hi(ooi)}・<b>{hi[ooi]}</b>件" if ooi and hi[ooi] >= 3 else f"いま開催中 <b>{sum(1 for i in its if i['s'] <= td)}</b>件")
        # 盆梅が1つも無い地域（関東）で「盆梅展」と言わない
        bon = T["id"] != "ume" or any(i["k"] == "bon" for i in its)
        na = (lambda v: v) if bon else (lambda v: re.sub(r"盆梅は[^。]*。", "", v.replace("・盆梅展", "")))
        K = {k: [n, c] for k, n, c, _ in T["k"] if any(i["k"] == k for i in its)}
        if 0 < mur < len(its): K["muryo"] = ["無料", "#1D7A46"]
        out.append((T["id"], "/" + T["id"], f"{region}の{na(T['ti'])}（{len(its)}件）｜{site}",
                    f"{region}の{na(T['h'])}{len(its)}件を、日の早い順にまとめました。開く日・時間・料金は各主催の公式の案内をもとにしています。" + (f"無料と分かっている所は{mur}件。" if mur else "") + "終わった催しは自動で外します。",
                    {"h1": f"{region}の{na(T['h'])}", "sub": f"{'2026-2027' if td < '2027' else '2027年'}・{len(its)}件", "dl": dl, "K": K, "cnt": "件", "unit": na(T["h"]), "view": "list", "note": na(T["n"])}, its))
        made.append((f"{region}の{na(T['h'])}", "/" + T["id"]))
    for o in out:
        o[4]["also"] = _kau(o[0]) + menu([list(m) for m in made if m[1] != o[1]], td) + [[f"{region}のおでかけ・イベント", "/odekake"], ["いまから行けるおでかけ", "/ima"]]
    return out


# ---------- 1件ページ（/o/）から同じ行事のまとめへ ----------
_OLD = re.compile(r'<section class="dsec" data-thema="1">.*?</section>', re.S)
_MAE = re.compile(r'<section class="dsec"><h2>[^<]*(?:同じ時期に開かれる|ほかのおでかけ|この街の数字|次の一歩)')


def link(root):
    """/o/ の1件ページに「ほかの節分・豆まき」（日の近い順に4件・同じ府県を先に）とまとめページへのリンクを入れる。何度回しても同じ"""
    import html, json, os
    n = 0
    for T in THEMA:
        p = next((q for q in (os.path.join(root, "shin", T["id"] + ".html"), os.path.join(root, T["id"] + ".html")) if os.path.exists(q)), None)
        if not p: continue
        s = open(p, encoding="utf-8").read()
        na = html.unescape(re.search(r"<title>([^<｜]*)", s).group(1)); h1 = html.unescape((re.search(r'aria-label="([^"]*)の一覧"', s) or [0, na])[1])
        L = [(o, html.unescape(t), sub.split("・")[0], (re.findall(r"・(\d+/\d+)〜(\d+/\d+)(?=・|$)", sub) or [("", "")])[0]) for o, t, sub in re.findall(r'<li><a href="/o/([0-9a-f]{8})">([^<]*)</a><span>([^<]*)</span>', s)]
        for i, (o, _, pf, _) in enumerate(L):
            f = next((q for q in (os.path.join(root, "shin", "o", o + ".html"), os.path.join(root, "o", o + ".html")) if os.path.exists(q)), "")
            if not f: continue
            hoka = sorted((j for j in range(len(L)) if j != i), key=lambda j: (L[j][2] != pf, abs(j - i)))[:4]
            hi = lambda d: ("・" + d[0] if d[0] == d[1] else f"・{d[0]}〜{d[1]}") if d[0] else ""
            b = (f'<section class="dsec" data-thema="1"><h2>ほかの{html.escape(h1.split("の", 1)[-1])}</h2><div class="drel">'
                 + "".join(f'<a href="/o/{L[j][0]}" data-k="1件｜同じ行事">{html.escape(L[j][1])}<small>{html.escape(L[j][2])}{hi(L[j][3])}</small></a>' for j in sorted(hoka))
                 + f'</div><a class="dlk" href="/{T["id"]}" data-k="1件｜まとめへ">{html.escape(h1)}を日の順に見る</a></section>')

            def ireru(h):
                h = _OLD.sub("", h); m = _MAE.search(h)
                return h[:m.start()] + b + h[m.start():] if m else h
            t0 = open(f, encoding="utf-8").read(); d = re.search(r'(<script id="d" type="application/json">)(.*?)(</script>)', t0, re.S)
            if d:
                D = json.loads(d.group(2)); D["html"] = ireru(D.get("html", ""))
                t = ireru(t0[:d.start()]) + d.group(1) + json.dumps(D, ensure_ascii=False).replace("</", "<\\/") + d.group(3) + t0[d.end():]
            else: t = ireru(t0)
            if t != t0: open(f, "w", encoding="utf-8").write(t); n += 1
    print("同じ行事のまとめへのリンク", n, "ページ")
