"""12/12 書き足しの比べ（A/B）：大阪・兵庫の実家ノート（/jikka/<id>）を、名前の md5 で半分に分ける。
偶数＝書き足す組（毎日10か所ずつ足す）・奇数＝そのまま（比べる相手）。足した日は kakitashi.json に残す。
使い方: python3 tools/uru_guide/kakitashi.py add 10 [YYYY-MM-DD]   ／  python3 tools/uru_guide/kakitashi.py show"""
import hashlib, json, os, sys, datetime
R = os.path.dirname(os.path.abspath(__file__)) + "/../../"
F = os.path.dirname(os.path.abspath(__file__)) + "/kakitashi.json"
ids = sorted(f[:-5] for f in os.listdir(R + "links/jikka") if f.endswith(".html") and f.split("-")[0] in ("osaka", "hyogo"))
grp = lambda i: "足す" if int(hashlib.md5(i.encode()).hexdigest(), 16) % 2 == 0 else "そのまま"
d = json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {"about": __doc__.split("\n")[0], "jikka": {}}
if sys.argv[1:2] == ["daily"] and (sys.argv[3] if len(sys.argv) > 3 else datetime.date.today().isoformat()) in d["jikka"].values():
    print("きょうの分は済み"); sys.exit(0)  # 12/12 link-stats が毎回呼ぶ＝1日1回だけ足す
if sys.argv[1:2] in (["add"], ["daily"]):
    k = int(sys.argv[2]); day = sys.argv[3] if len(sys.argv) > 3 else datetime.date.today().isoformat()
    o = [i for i in ids if i.startswith("osaka") and grp(i) == "足す" and i not in d["jikka"]]
    h = [i for i in ids if i.startswith("hyogo") and grp(i) == "足す" and i not in d["jikka"]]
    todo = [x for ab in zip(o, h) for x in ab][:k] or (o + h)[:k]  # 大阪と兵庫を交互に
    for i in todo: d["jikka"][i] = day
    json.dump(d, open(F, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("足した", len(todo), todo)
else:
    a = [i for i in ids if grp(i) == "足す"]
    print("足す組", len(a), "うち済み", len(d["jikka"]), "／そのまま", len(ids) - len(a))
