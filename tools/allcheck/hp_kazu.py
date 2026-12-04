#!/usr/bin/env python3
"""HP の全ページの「件数」と「中身の日付」を本番から数えて stats/hp_kazu.json に毎日書く（関西・関東）。
12/4 owner「全部更新されていかないと意味ない」「全部チェックリスト・どれが最新じゃないか」：
おかいものが 11/3 から21種類のまま・関東は 11/19 の中身のまま誰も気づかなかった → 機械が毎日数えて × を出す。
× の決まり：①件数が7日前の最大から2割以上減った ②中身の日付（at/made）が2日より古い ③14日間1件も変わらない（町・解体など元から決まった数の物は除く）
④関西と関東で同じページの件数が半分以下。
使い方：python3 tools/allcheck/hp_kazu.py            → 本番を数えて書く（Actions hp-kazu.yml）
        python3 tools/allcheck/hp_kazu.py --hyou     → stats/hp_kazu.json から ×／○ の表だけ出す（kikai.py・毎朝）
"""
import datetime as dt, json, os, re, sys, urllib.request, concurrent.futures as cf

B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(B, "stats", "hp_kazu.json")
SITES = {"関西": "https://kansai.townnote.app", "関東": "https://lifenote-kanto.pages.dev"}
MAPS = ["/sitemap-main.xml", "/sitemap-all.xml"]
# 目標の数（足りなければ「足りない」× ＝足す仕事。12/4 owner「足りてないもの追加するものとか仕組みとして」）
# おかいもの=家で買う物を一回り・開店閉店=1か月先まで・おでかけ=府県ごと・泊まる=人気の宿
MOKU = {"/okaimono": 100, "/nesage": 300, "/kaiten": 300, "/odekake": 250, "/ima": 200,
        "/tomari": 120, "/illumination": 80, "/ranking": 60, "/nenmatsu": 40, "/hatsumode": 40,
        "/christmas": 30, "/hatsuuri": 40, "/toshikoshi": 20}
# 元から数が決まっていて増えなくてよいページ（町・市の一覧・説明だけのページ）
KOTEI = re.compile(r"^/(kaitai|chika|gyosha|ie|fudosan-list|jikka|akiya-ranking|kaitai-ranking|about|contact|ikura|uru|index|furusato-tp|furusato-rice|404)")
EXTRA = ["/okaimono", "/nesage", "/kaimawari", "/tomari", "/kaiten", "/odekake"]
UA = "Mozilla/5.0 (hp-kazu; townnote check)"
JST = dt.timezone(dt.timedelta(hours=9))


def get(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=30) as r:
            return r.read().decode("utf-8", "ignore")
    except Exception as e:
        return "ERR " + str(e)[:80]


def one(base, path):
    h = get(base + path)
    if h.startswith("ERR"):
        return path, {"err": h}
    m = re.search(r'<script[^>]*id="d"[^>]*>(.*?)</script>', h, re.S)
    r = {}
    if m:
        try:
            d = json.loads(m.group(1))
            ls = {k: len(v) for k, v in d.items() if isinstance(v, list) and k not in ("icons", "nav", "menu", "pa", "map", "tabs", "sns", "ft")}
            if ls:
                k = max(ls, key=ls.get)
                r["n"], r["k"] = ls[k], k
            for k in ("at", "made", "last"):
                if isinstance(d.get(k), str) and re.match(r"20\d\d-\d\d-\d\d", d[k]):
                    r["at"] = max(r.get("at", ""), d[k][:10])
        except Exception:
            r["bad"] = 1
    return path, r


def sokutei():
    day = dt.datetime.now(JST).date().isoformat()
    allr = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    today, nosm = {}, []
    for site, base in SITES.items():
        locs = set()
        for mp in MAPS:
            locs |= set(re.findall(r"<loc>https?://[^/<]+(/[^<]*)</loc>", get(base + mp)))
        dirs, tops = {}, []
        for p in locs:
            seg = [s for s in p.split("/") if s]
            if len(seg) >= 2:
                dirs[seg[0]] = dirs.get(seg[0], 0) + 1
            elif seg:
                tops.append("/" + seg[0].replace(".html", ""))
        # サイトマップに無くても MENU から行くページ（12/4 関西の /okaimono・/nesage がサイトマップに無かった）
        for p in EXTRA:
            if p not in tops:
                tops.append(p)
                nosm.append(f"{site} {p}")
        pages = {}
        with cf.ThreadPoolExecutor(8) as ex:
            for p, r in ex.map(lambda p: one(base, p), sorted(set(tops))):
                pages[p] = r
        today[site] = {"pages": pages, "dirs": dirs, "sitemap": len(locs)}
    today["_nosm"] = nosm
    allr[day] = today
    for k in sorted(allr)[:-60]:
        del allr[k]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(allr, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    return allr


def hyou(allr):
    """× と ○ の行を返す（新しい日が無い時は × 1行）"""
    bad, ok = [], []
    if not allr:
        return ["× HPの数え：stats/hp_kazu.json が無い → Actions hp-kazu を動かす"], []
    days = sorted(allr)
    last = days[-1]
    age = (dt.datetime.now(JST).date() - dt.date.fromisoformat(last)).days
    if age > 1:
        bad.append(f"× HPの数え：最後 {last}（{age}日前）→ Actions hp-kazu が止まっている")
    now = {k: v for k, v in allr[last].items() if not k.startswith("_")}
    for x in allr[last].get("_nosm", []):
        if (now.get(x.split()[0], {}).get("pages", {}).get(x.split()[1]) or {}).get("n"):
            bad.append(f"× {x} は中身があるのにサイトマップに無い → 検索に出ない（sitemap に足す）")
    for site, v in now.items():
        for p, r in sorted(v["pages"].items()):
            nm = f"{site} {p}"
            if r.get("err"):
                bad.append(f"× {nm} 開けない {r['err']}")
                continue
            n = r.get("n")
            if r.get("at"):
                a = (dt.date.fromisoformat(last) - dt.date.fromisoformat(r["at"])).days
                if a > 2:
                    bad.append(f"× {nm} 中身が古い：{r['at']}（{a}日前）→ 作る機械が止まっていないか")
            if n is None:
                continue
            past = [allr[d].get(site, {}).get("pages", {}).get(p, {}).get("n") for d in days[-8:-1] if site in allr[d]]
            past = [x for x in past if x]
            if past and n < 0.8 * max(past):
                bad.append(f"× {nm} 件数が減った：{max(past)}→{n}")
            hist = [allr[d][site]["pages"].get(p, {}).get("n") for d in days if site in allr[d]]
            same = 0
            for x in reversed(hist):
                if x == n:
                    same += 1
                else:
                    break
            if same >= 14 and not KOTEI.match(p):
                bad.append(f"× {nm} {same}日間ずっと {n}件のまま → 増やす元が止まっていないか")
            other = [s for s in now if s != site]
            if other and site == "関西":
                o = now[other[0]]["pages"].get(p, {}).get("n")
                if o and n and min(o, n) < 0.5 * max(o, n) and not KOTEI.match(p):
                    bad.append(f"△ {p} 関西 {n}件・関東 {o}件（片方が半分以下）")
            if p in MOKU and n < MOKU[p]:
                bad.append(f"× {nm} 足りない：{n}／目標 {MOKU[p]} → 足す（担当スレッドか夜へ）")
            ok.append(f"○ {nm} {n}件" + (f"・{r['at']}" if r.get("at") else ""))
        for dname, c in sorted(v["dirs"].items()):
            past = [allr[d][site]["dirs"].get(dname) for d in days[-8:-1] if site in allr[d]]
            past = [x for x in past if x]
            if past and c < 0.8 * max(past):
                bad.append(f"× {site} /{dname}/ の1件ページが減った：{max(past)}→{c}")
    return bad, ok


if __name__ == "__main__":
    if "--hyou" in sys.argv:
        allr = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    else:
        allr = sokutei()
    bad, ok = hyou(allr)
    print("\n".join(bad) or "○ HPの数え：× なし")
    if "-v" in sys.argv:
        print("\n".join(ok))
