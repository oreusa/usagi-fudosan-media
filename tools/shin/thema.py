"""12/25 月：季節の行事ごとのまとめ（/setsubun・/ume・/ichigo・/hina・/ebisu）。
節分だけで関西・関東あわせて約50件を持っているのに、「節分 豆まき 2027 大阪」のように探す人が着く1枚が無かった。
おでかけの一覧に入っている催しから、題で選んで日の順に並べるだけ（事実は足さない・終わった催しは自動で外れる）。
関西 tools/shin/thema.py と関東 scripts/shin_thema.py は同じ物（片方を直したら両方）。"""
import re

W = "月火水木金土日"
# 道・題・題で選ぶ形・外す形・種類 [(鍵, 名前, 色, 題と説明にある言葉)]（上から当てる・最後は「それ以外」）
THEMA = [
    {"id": "setsubun", "h": "節分・豆まき", "ti": "節分・豆まき2027｜何日の何時から・無料で行ける神社とお寺", "re": r"節分|豆まき|追儺", "ng": r"鬼追い",
     "k": [("mame", "豆まき", "#B0533A", r"豆まき|豆撒|福豆"), ("sechi", "節分の行事", "#5B4B8A", "")],
     "n": "豆まきは1日に何回もある所と、1回だけの所があります。福豆が無くなり次第終わる所も多いので、始まりの少し前に着くのが安心です。"},
    {"id": "ebisu", "h": "十日えびす・初えびす", "ti": "十日えびす2027｜宵えびす・本えびす・残り福の日と時間", "re": r"えびす|戎", "ng": r"橋筋|恵比寿|イルミ",
     "k": [("ebisu", "えびす", "#B7862A", "")],
     "n": "福笹や福娘の時間、夜どおし開くかどうかは神社ごとに違います。まわりの道は車が通れない時間があるので、電車が安心です。"},
    {"id": "ume", "h": "梅まつり・盆梅展", "ti": "梅まつり・盆梅展2027｜開く日・時間・入園料", "re": r"(?<!青)梅(?!田|小路|酒|雨|干|宮)", "ng": r"陶器|マラソン|だるま",
     "k": [("bon", "盆梅", "#8A5A3B", r"盆梅"), ("ume", "梅まつり・梅林", "#C2557A", "")],
     "n": "日にちは主催が発表した開く期間です。花の見ごろは寒さで前後するので、出かける前に公式の開花のお知らせを見てください。盆梅は鉢植えの梅を室内で見る展示なので、雨の日も行けます。"},
    {"id": "ichigo", "h": "いちご狩り・いちごの催し", "ti": "いちご狩り2027｜いつからいつまで・料金・予約", "re": r"いちご|イチゴ|苺|ストロベリー|Strawberry", "ng": r"",
     "k": [("gari", "いちご狩り", "#C0392B", r"狩り|摘み"), ("fair", "いちごの催し", "#B0485A", "")],
     "n": "いちご狩りの料金は時期で変わり、春に近いほど安くなる園が多いです。育ち具合で急に休む日もあるので、行く日の朝に公式を見てください。"},
    {"id": "hina", "h": "ひなまつり・ひな人形", "ti": "ひなまつり2027｜ひな人形の展示・つるし雛めぐりの日と時間", "re": r"ひな祭|ひなまつり|ひな人形|ひなかざり|ひなめぐり|おひなさま|雛", "ng": r"奉仕会",
     "k": [("hina", "ひなまつり", "#C2557A", "")],
     "n": "3月3日より前に終わる展示もあります。町を歩いて回る催しは、店や家ごとに休みの日が違います。"},
]

# MENU に出す季節（月日・から〜まで）。過ぎた行事は MENU から外れる（ページと下の一覧のリンクは残る）
KISETSU = {"/koyo": ("09-01", "12-31"), "/christmas": ("11-01", "12-25"), "/cake": ("10-01", "12-25"), "/toshikoshi": ("11-15", "01-01"), "/hatsumode": ("11-15", "01-20"),
           "/illumination": ("10-15", "03-31"), "/ebisu": ("12-20", "01-12"), "/setsubun": ("12-20", "02-03"), "/ume": ("12-20", "03-31"), "/ichigo": ("12-01", "05-31"), "/hina": ("01-10", "04-05")}


def menu(rows, td):
    def ok(u):
        if u not in KISETSU: return True
        a, b = KISETSU[u]; m = td[5:10]
        return a <= m <= b if a <= b else (m >= a or m <= b)
    return [x for x in rows if ok(x[1])]


def _kiru(v, n):
    v = re.sub(r"\s+", " ", str(v or "")).strip()
    if len(v) > n:
        v = v[:n]
        m = re.search(r"[。、・／][^。、・／]*$", v)
        if m and m.start() >= n * .4: v = v[:m.start()]
    if v.count("（") > v.count("）"): v = v[:v.rfind("（")]
    return v.rstrip("・、（ ／")


def _hi(d):
    import datetime
    x = datetime.date.fromisoformat(d)
    return f"{x.month}月{x.day}日（{W[x.weekday()]}）"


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
            jikan, nedan = _kiru(r.get("time") or x.get("h"), 44), _kiru(r.get("price") or x.get("fe"), 40)
            bun = t + str(x.get("ds") or "") + str(r.get("note") or "") + str(r.get("time") or "")
            it["k"] = next(k for k, _, _, w in T["k"] if not w or re.search(w, bun))
            if it.get("f"): it["ks"] = [it["k"], "muryo"]
            it["hk"] = "／".join(v for v in (jikan, nedan) if v) or "時間は公式ページで"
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
                    {"h1": f"{region}の{na(T['h'])}", "sub": f"2027年・{len(its)}件", "dl": dl, "K": K, "cnt": "件", "unit": na(T["h"]), "view": "list", "note": na(T["n"])}, its))
        made.append((f"{region}の{na(T['h'])}", "/" + T["id"]))
    for o in out:
        o[4]["also"] = [list(m) for m in made if m[1] != o[1]] + [[f"{region}のおでかけ・イベント", "/odekake"], ["いまから行けるおでかけ", "/ima"]]
    return out
