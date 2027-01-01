"""検索の帳面（Drive をテキストで落とした物）の新しい日を stats/kensaku.json の rows に入れる。
使い方: python3 tools/seichou/kensaku_in.py <帳面.txt>
新しいアドレス（kansai.townnote.app / kanto.townnote.app）の【検索】【言葉】【ページ】【登録】【地図】を日ごとにまとめる。
既にある (day, site) は上書きする。12/4 から（11/30 で取り込みが止まっていた穴の直し）。"""
import json, re, sys
P = "stats/kensaku.json"
SITE = {"kansai.townnote.app": "kansai", "kanto.townnote.app": "kanto"}
def site_of(s):
    for k, v in SITE.items():
        if k in s: return v
def num(s): return int(s.replace(",", ""))
rows = {}
for line in open(sys.argv[1], encoding="utf-8", errors="ignore"):
    m = re.match(r"^【(検索|言葉|ページ|登録|地図)】(20\d\d-\d\d-\d\d)｜([^｜]+)｜(.*)", line.strip())
    if not m: continue
    kind, day, where, rest = m.groups()
    st = site_of(where)
    if not st: continue
    r = rows.setdefault((day, st), {"day": day, "site": st})
    if kind == "検索":
        c = re.search(r"クリック([\d,]+)", rest); i = re.search(r"表示([\d,]+)", rest); p = re.search(r"順位([\d.]+)", rest)
        if c: r["clicks"] = num(c.group(1))
        if i: r["imps"] = num(i.group(1))
        if p: r["pos"] = float(p.group(1))
    elif kind == "登録":
        a = re.search(r"登録済み([\d,]+)", rest); b = re.search(r"未登録([\d,]+)", rest); w = re.search(r"理由：(.*)", rest)
        if a: r["idx"] = num(a.group(1))
        if b: r["noidx"] = num(b.group(1))
        if w: r["why"] = w.group(1)
    elif kind == "地図":
        r["map"] = (r.get("map", "") + "／" if r.get("map") else "") + rest
    elif kind == "言葉":
        r["words"] = [{"w": x.group(1).strip(), "c": int(x.group(2)), "i": int(x.group(3))}
                      for x in re.finditer(r"([^／]+?) クリック(\d+) 表示(\d+)", rest)]
    elif kind == "ページ":
        r["pages"] = [{"u": re.sub(r"^https?://[^/]+", "", x.group(1)), "c": int(x.group(2)), "i": int(x.group(3))}
                      for x in re.finditer(r"(https?://\S+) クリック(\d+) 表示(\d+)", rest)]
d = json.load(open(P, encoding="utf-8"))
have = {(x["day"], x["site"]): n for n, x in enumerate(d["rows"])}
add = 0
for k, r in sorted(rows.items()):
    if k in have:
        old = d["rows"][have[k]]; old.update(r)
    else:
        d["rows"].append(r); add += 1
d["rows"].sort(key=lambda x: (x["day"], x["site"]))
json.dump(d, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("検索の帳面：", len(rows), "日×サイト・新しく", add, "・最後", max(k[0] for k in rows) if rows else "なし")
