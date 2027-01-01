"""駅の順位（まちランキング）に「その駅の近くの土地の値段」を付ける。12/31 月
投稿から来る人がいちばん多いのは駅の順位なのに、家と土地への道が無かった（7日で23人・相談へ0）。
データ：tools/uru_guide/eki_chika.json（国土数値情報 地価公示 L01-26＝2026年1月1日・大阪と兵庫だけ）。
同じ名前の駅がほかの府県にもある（小野・山田・志賀）ので、①京都・奈良・滋賀・和歌山の路線は付けない
②順位の駅の半分以上がデータに見つかる路線だけ ③ほかの駅から12km以上はなれた物は外す。"""
import json, math, os, re, unicodedata

# 会社がちがう別の場所の駅が同じ名前（JR尼崎と阪神尼崎など）。データの駅名には会社が無いので付けない
ONAJI = set("尼崎 西宮 芦屋 野田 福島 春日野道 住吉 御影 平野 吹田 伊丹 塚口 中津 灘 長田 大久保 塩屋 垂水 須磨 高砂 堺".split())
H = os.path.dirname(os.path.abspath(__file__))
_D = {}
for _k, _v in json.load(open(os.path.join(H, "../uru_guide/eki_chika.json"), encoding="utf-8")).items():
    _p, _n = _k.split("|", 1)
    _D.setdefault(unicodedata.normalize("NFKC", _n), []).append((_p, _v))


def _km(a, b):
    return math.hypot((a["lat"] - b["lat"]) * 111, (a["lon"] - b["lon"]) * 91)


def _eki(text):
    out = []
    for l in text.split("\n"):
        m = re.match(r"[\s　・⊹]*(\d+)位[\s　]+([^\s　：（]+)", l)
        if not m: continue
        if m[2] in out or (out and int(m[1]) == 1): break   # 前の年の表
        out.append(m[2])
    return out


def chikaku(text, pref, towns, n=4):
    """[[駅の名前, /machi/…, 説明, ''], …]。付けない時は []"""
    if pref not in ("関西", "大阪", "兵庫"): return []
    names = _eki(text)
    if len(names) < 3: return []
    hit = []
    for nm in names:
        c = _D.get(unicodedata.normalize("NFKC", re.sub(r"駅$", "", nm)), [])
        c = [(p, [x for x in v if x["yo"] == "住宅"]) for p, v in c]
        c = [(p, sorted(v, key=lambda x: x["m"])[0]) for p, v in c if v]
        if len(c) == 1 and re.sub(r"駅$", "", nm) not in ONAJI: hit.append((nm, c[0][0], c[0][1]))
    if len(hit) < len(names) * .5 or len(hit) < 2: return []
    hit = [h for h in hit if any(o is not h and _km(h[2], o[2]) < 12 for o in hit)]
    out = []
    for nm, p, x in hit:
        ad = x["jusho"][len(p):] if x["jusho"].startswith(p) else x["jusho"]
        t = next((t for t in towns if t["p"] == p[:-1] and ad.startswith(t["n"])), None)
        if not t or x["m"] > 1500: continue
        man = x["en"] / 10000
        out.append([f"{re.sub(r'駅$', '', nm)}駅の近く", "/machi/" + t["id"], f"{t['n']}・家が建つ土地 1㎡ {man:g}万円（駅から{x['m']:,}m・2026年の地価公示）", ""])
        if len(out) == n: break
    return out


def toshi(t, day):
    """1/1 投稿の「今年・去年・昨年度」は、年が変わると違う年の事になる（2026年の地価公示が「今年」のまま）→ 投稿した日から数えた年に直して載せる"""
    y, m = int(day[:4]), int(day[5:7])
    t = re.sub(r'昨年度|去年度', f'{y - (1 if m >= 4 else 2)}年度', t)
    t = re.sub(r'今年度', f'{y - (0 if m >= 4 else 1)}年度', t)
    t = re.sub(r'今年(?!度)の?(?=\d+月)', f'{y}年', t)
    t = re.sub(r'今年(?!度)', f'{y}年', t)
    return re.sub(r'(?:去年|昨年)(?!度)', '前の年', t)
