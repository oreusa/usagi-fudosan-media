"""11/18 今のHPのクオリティアップ（見本）：写真・【地名】の一言・時間・説明を1つの表にまとめる。
links/assets/mihon.json と links/assets/ph/（写真）を作る。mihon.js が今のページ（カード・おすすめ5・1件ページ）に足す。
見本の間は ?mihon=1 を付けた人だけに出る（night.js が読み込む）。"""
import os, re, sys, json, html, hashlib, shutil
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H))
sys.path.insert(0, os.path.join(R, "tools/new"))
NEW = os.path.join(R, "tools/new")
PH = json.load(open(os.path.join(NEW, "photos.json"), encoding="utf-8"))
IG = {}
try:
    IG = {re.sub(r"\s+", "", k): v for k, v in json.load(open(os.path.join(NEW, "ig.json"), encoding="utf-8")).items()}
except Exception:
    pass
VP, KV = {}, {}
# 11/30 owner「全部適当に付けるなよ」：月が目で見て「場所違い・関係の無い写真」と決めた物は写真なし（tools/photo/override.json の kansai.reject）
try:
    NOPH = {re.sub(r"\s+", "", x) for x in json.load(open(os.path.join(R, "tools/photo/override.json"), encoding="utf-8"))["kansai"].get("none", [])}
except Exception:
    NOPH = set()
try:
    VP = json.load(open(os.path.join(NEW, "venue_photos.json"), encoding="utf-8"))
    VP = {k: v for k, v in VP.items() if not v.get("auto") or v.get("me")}   # 11/30 自動で付いた写真は月が目で見た物（me）だけ出す
    AL = json.load(open(os.path.join(R, "tools/photo/venue_alias.json"), encoding="utf-8"))
    for vn, ks in json.load(open(os.path.join(R, "tools/photo/venues.json"), encoding="utf-8")).items():
        for kk in ks: KV[kk] = AL.get(vn, vn)
except Exception:
    pass
HK = json.load(open(os.path.join(NEW, "hooks.json"), encoding="utf-8"))
DS = json.load(open(os.path.join(NEW, "desc.json"), encoding="utf-8"))
MORE = {re.sub(r"\s+", "", k): v for k, v in json.load(open(os.path.join(R, "tools/odekake_more.json"), encoding="utf-8"))["rows"].items()}
OUT = os.path.join(R, "links/assets/ph"); os.makedirs(os.path.join(OUT, "t"), exist_ok=True)
SRC = os.path.join(R, "links/new/img") if os.path.isdir(os.path.join(R, "links/new/img")) else OUT


def txt(x): return re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", "", x or ""))).strip()


def area(city):
    c = re.sub(r"^(大阪府|京都府|兵庫県|奈良県|滋賀県|和歌山県)", "", city).strip()
    m = re.match(r"(.+?)市", c)
    if m: return m.group(1)
    m = re.match(r"(?:.+?郡)?(.+?[町村])", c)
    return m.group(1) if m else c[:4]


def hours(t, alt=""):
    # 12/22 夜の「使いにくい」：平日と土日祝で開く時間が違う会場（ビバスクエア京都）の、平日の時間だけを一覧に出していた → 曜日で違う時は言い方ごと出す
    if re.search(r"平日", t) and re.search(r"土|日祝|休日", t) and len(set(re.findall(r"\d{1,2}:\d\d\s*〜\s*\d{1,2}:\d\d", t))) > 1:
        c = re.sub(r"（[^）]*）", "", t).split("。")[0].strip()
        return c if len(c) <= 60 else ""
    m = re.search(r"(日没後?|\d{1,2}:\d\d)(?:ごろ)?〜(\d{1,2}:\d\d)", t)
    if m: return f"{'17:00' if m.group(1).startswith('日没') else m.group(1)}-{m.group(2)}"
    m = re.search(r"(\d{1,2})時(半)?〜(\d{1,2})時(半)?", alt)
    if m: return f"{m.group(1)}:{'30' if m.group(2) else '00'}-{m.group(3)}:{'30' if m.group(4) else '00'}"
    return ""


import glob
src = "".join(open(f, encoding="utf-8").read() for f in [os.path.join(R, "links/index.html")] + sorted(glob.glob(os.path.join(R, "links/illumination*.html"))) + sorted(glob.glob(os.path.join(R, "links/koyo*.html"))) + [os.path.join(R, "links/hatsumode.html")])
data = {}
for m in re.finditer(r'<a class="card[^"]*"([^>]*)>(.*?)</a>', src, re.S):
    a = {k: html.unescape(v) for k, v in re.findall(r'(data-[\w-]+|href)="([^"]*)"', m.group(1))}
    b = m.group(2); t = re.search(r'class="t">(.*?)</div>', b, re.S)
    if not t: continue
    name = txt(t.group(1)); key = re.sub(r"\s+", "", name)
    if key in data: continue
    mm = re.search(r'class="m">(.*?)</div>', b, re.S); city, _, venue = txt(mm.group(1) if mm else "").partition("｜")
    i = hashlib.md5(key.encode()).hexdigest()[:8]
    o = {"n": name, "u": a.get("href", ""), "s": a.get("data-s", ""), "e": a.get("data-e", ""), "p": a.get("data-pref", "")}
    for k2, k3 in (("data-days", "dy"), ("data-cl", "cl")):
        if a.get(k2): o[k3] = a[k2]
    if os.path.exists(os.path.join(R, f"links/o/{i}.html")): o["id"] = i
    ar = area(city.strip()); hk = HK.get(name, "")
    if hk: o["hk"] = hk
    if ar: o["ar"] = ar
    d = DS.get(name, "")
    if d: o["ds"] = d
    h = hours(MORE.get(key, {}).get("time", "") or "", venue + " " + d)
    if h: o["h"] = h
    p = PH.get(name)
    if p:
        f = p["img"]
        for sub in ("", "s/"):
            s = os.path.join(SRC, sub + f); dst = os.path.join(OUT, sub + f)
            if os.path.exists(s) and os.path.abspath(s) != os.path.abspath(dst):
                os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(s, dst)
        th = os.path.join(OUT, "t", f)
        if not os.path.exists(th):
            from PIL import Image
            im = Image.open(os.path.join(OUT, f)).convert("RGB"); w, hh = im.size; s0 = min(w, hh)
            im = im.crop(((w - s0) // 2, (hh - s0) // 2, (w - s0) // 2 + s0, (hh - s0) // 2 + s0)).resize((200, 200), Image.LANCZOS)
            im.save(th, "WEBP", quality=74)
        o.update(im=f, cr=p["cr"], cu=p.get("page", ""))
        if p.get("weak"): o["wk"] = 1
    vn = None if key in NOPH else (KV.get(key) or (name if name in VP else None))   # 11/18 初詣など、名前そのものが場所（住吉大社など）
    if vn and vn not in VP and vn in PH and not PH[vn].get("weak"):   # 会場が名所として写真を持っている時（奈良公園など）
        VP[vn] = {"img": PH[vn]["img"], "cr": PH[vn]["cr"], "page": PH[vn].get("page", "")}
    if (not o.get("im") or o.get("wk")) and vn in VP:
        o.pop("wk", None); o.update(im=VP[vn]["img"], cr=VP[vn]["cr"], cu=VP[vn].get("page", ""), vn=re.sub(r"\s*\(.*\)$", "", vn))
        # 駅・市・町などの写真は「会場」ではなく「場所」と書く（その建物の写真ではないため）
        if re.search(r"駅$|市$|町$|村$|^(梅田|なんば|心斎橋|八日市|天満橋|宇治橋|河原町)$", o["vn"]): o["vk"] = 1
    g = IG.get(key)
    if g:
        if g.get("posts"): o["ig"] = g["posts"][:1]
        if g.get("acc"): o["ia"] = g["acc"][0]
    data[key] = o
json.dump(data, open(os.path.join(R, "links/assets/mihon.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("見本の表", len(data), "件・写真", sum(1 for v in data.values() if "im" in v), "・1件ページ", sum(1 for v in data.values() if "id" in v))
