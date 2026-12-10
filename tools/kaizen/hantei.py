#!/usr/bin/env python3
"""比べ（A/B）の判定の機械。12/10 owner「僕が居なくても最適解で成長」「改悪の可能性もある」→ 新しい手は半分の人だけに出し、数で勝ち負けを決める。
使い方: python3 tools/kaizen/hantei.py [akari の data/page-stats.json]
読む物: stats/link-30.json（関西・by_day）＋ 関東の page-stats.json（あれば）。tools/kaizen/kurabe.json の比べごとに
  A・B の 表示 と 良い押し（good）を足し、率（良い押し÷表示）を並べる。判定日が来た比べには「→ 勝ち／消す／のばす」を出す。
出す物: 標準出力（毎時の回・夜の回が読む）。判定日を過ぎた比べがあれば頭に「!! 比べ 判定」。"""
import json, os, sys, re, datetime
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TODAY = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date().isoformat()


def rows(kanto=None):
    """[(day, key, n)]。関東のキーは「card|クリック：…」の形 → 「|」より後ろを使う"""
    out = []
    try:
        for x in json.load(open(os.path.join(R, "stats/link-30.json"), encoding="utf-8"))["by_day"]:
            out.append((x["day"], x["k"], x["n"]))
    except Exception as e:
        print("!! 比べ 関西の数が読めない", e)
    if kanto and os.path.exists(kanto):
        for day, v in json.load(open(kanto, encoding="utf-8")).get("days", {}).items():
            for src, m in (v.get("click") or {}).items():
                for k, n in m.items():
                    out.append((day, k.split("|", 1)[-1], n))
    return out


def judge(t, rs):
    nm = t["name"]; c = {"A": {"v": 0, "g": 0}, "B": {"v": 0, "g": 0}}
    for day, k, n in rs:
        if day < t["start"]: continue
        m = re.match(r"クリック：" + re.escape(nm) + r"([AB])｜(.+)$", k)
        if m:
            arm, what = m.group(1), m.group(2)
            if what == "表示": c[arm]["v"] += n
            elif what in t.get("good", []): c[arm]["g"] += n
        elif t.get("good_key") and k.endswith(t["good_key"]):
            c["B"]["g"] += n
    ra = c["A"]["g"] / c["A"]["v"] if c["A"]["v"] else 0
    rb = c["B"]["g"] / c["B"]["v"] if c["B"]["v"] else 0
    due = TODAY >= t["judge"]
    if t.get("only_b"):
        enough = c["B"]["v"] >= 30
        v = "勝ち（全員に出す）" if enough and rb >= t.get("min_rate", 0.02) else "消す" if enough else "数が足りない（7日のばす・2回目は消す）"
        line = f"{nm}（{t['what']}）B 表示{c['B']['v']}・押し{c['B']['g']}＝{rb:.1%}（{t.get('min_rate', 0.02):.0%}以上で勝ち）"
    else:
        enough = c["A"]["v"] >= 30 and c["B"]["v"] >= 30
        v = "勝ち（全員に出す）" if enough and rb >= ra * 1.1 and rb > 0 else "消す（A に戻す）" if enough else "数が足りない（7日のばす・2回目は消す）"
        line = f"{nm}（{t['what']}）A 表示{c['A']['v']}・押し{c['A']['g']}＝{ra:.1%}｜B 表示{c['B']['v']}・押し{c['B']['g']}＝{rb:.1%}"
    return due, line + (f" → {v}" if due else f"（判定 {t['judge'][5:].replace('-', '/')}）")


def main():
    rs = rows(sys.argv[1] if len(sys.argv) > 1 else None)
    ts = json.load(open(os.path.join(R, "tools/kaizen/kurabe.json"), encoding="utf-8"))["tests"]
    res = [judge(t, rs) for t in ts if not t.get("done")]
    if any(d for d, _ in res): print("!! 比べ 判定の日（下の → のとおりに本番を直し、kurabe.json に done を書く）")
    for _, l in res: print("比べ：" + l)


if __name__ == "__main__":
    main()
