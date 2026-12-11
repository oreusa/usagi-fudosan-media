#!/usr/bin/env python3
"""アフィリエイトの棚卸し（12/11 owner「アフィリエイト全般も」）。台帳 tools/asp.json の ASP ごとに
本番のページ（関西 links/shin・関東 <akari>/site）に置いたリンクの本数・置いたページ数・どの種類のページか を数え、
7日の「押された数」（関西 stats/link-30.json・関東 data/page-stats.json）を並べる。
使い方: python3 tools/kaizen/afi.py [akari のフォルダ]"""
import json, os, re, sys, glob, collections, datetime
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AK = sys.argv[1] if len(sys.argv) > 1 else ""
asp = json.load(open(os.path.join(R, "tools/asp.json"), encoding="utf-8"))["asp"]
D7 = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9) - datetime.timedelta(days=7)).date().isoformat()


def scan(root):
    out = collections.defaultdict(lambda: [0, set(), collections.Counter()])
    for f in glob.glob(os.path.join(root, "**/*.html"), recursive=True):
        s = open(f, encoding="utf-8", errors="ignore").read()
        rel = os.path.relpath(f, root); kind = rel.split(os.sep)[0] if os.sep in rel else rel[:-5]
        kind = re.sub(r"-.*$", "", kind)
        for a in asp:
            n = sum(s.count(d) for d in a["domains"] if d not in ("www.amazon.co.jp",)) + (len(re.findall(r"amazon\.co\.jp/[^\"']*tag=", s)) if "www.amazon.co.jp" in a["domains"] else 0)
            if n: o = out[a["name"]]; o[0] += n; o[1].add(rel); o[2][kind] += 1
    return out


def clicks():
    c = collections.Counter(); v = collections.Counter()
    pat = re.compile(r"PR|楽天|Yahoo|宿|福袋|チケット|券|アソビュー|査定|見積|品物|rice|tissue|water|値段を見る|buy|買")
    try:
        for x in json.load(open(os.path.join(R, "stats/link-30.json"), encoding="utf-8"))["by_day"]:
            if x["day"] >= D7:
                if x["k"].startswith("クリック") and pat.search(x["k"].split("｜", 1)[-1]): c["関西"] += x["n"]
                if x["k"].startswith("表示："): v["関西"] += x["n"]
    except Exception as e: print("関西の数が読めない", e)
    p = os.path.join(AK, "data/page-stats.json")
    if AK and os.path.exists(p):
        for day, d in json.load(open(p, encoding="utf-8"))["days"].items():
            if day >= D7:
                v["関東"] += d.get("views", 0)
                for src, m in (d.get("click") or {}).items():
                    for k, n in m.items():
                        if pat.search(k): c["関東"] += n
    return c, v


c, v = clicks()
print(f"# アフィリエイトの棚卸し（{datetime.date.today().isoformat()}・機械）\n")
print(f"7日：関西 表示 {v['関西']}・お金につながる押し {c['関西']}／関東 表示 {v['関東']}・お金につながる押し {c['関東']}\n")
for nm, root in (("関西", os.path.join(R, "links/shin")), ("関東", os.path.join(AK, "site") if AK else "")):
    if not root or not os.path.isdir(root): continue
    sc = scan(root)
    print(f"## {nm}\n\n| ASP | 台帳の状態 | リンクの本数 | 置いたページ | 多い種類 |\n|---|---|---|---|---|")
    for a in asp:
        o = sc.get(a["name"])
        print(f"| {a['name']} | {a['state'][:24]} | {o[0] if o else 0} | {len(o[1]) if o else 0} | {'・'.join(f'{k} {n}' for k, n in o[2].most_common(4)) if o else '—'} |")
    print()
