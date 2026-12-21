"""投稿の絵（news.js の nw:map）の地図の場所を入れる。
spec の各行で nw が map で ll が無く pl（住所）がある物に、国土地理院の住所検索で [緯度, 経度] を入れる。
一度引いた住所は tools/post_img/geo-cache.json に残す。住所が町名まで当たらない時（番地なしで市の役所に飛ぶ等）は入れずに × を出す。
使い方：python3 tools/post_img/geo.py <spec.json>
"""
import json, os, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "geo-cache.json")


def look(pl, cache):
    if pl in cache:
        return cache[pl]
    u = "https://msearch.gsi.go.jp/address-search/AddressSearch?q=" + urllib.parse.quote(pl)
    with urllib.request.urlopen(u, timeout=20) as r:
        js = json.load(r)
    if not js:
        return None
    lng, lat = js[0]["geometry"]["coordinates"]
    t = js[0]["properties"].get("title", "")
    cache[pl] = [round(lat, 6), round(lng, 6), t]
    return cache[pl]


def main(fp):
    sp = json.load(open(fp, encoding="utf-8"))
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    bad = 0
    for x in sp:
        if x.get("nw") != "map" or x.get("ll"):
            continue
        pl = x.get("pl")
        g = look(pl, cache) if pl else None
        if not g:
            print("× 場所が引けない：", x.get("name"), pl)
            bad += 1
            continue
        x["ll"] = g[:2]
        print("○", x["name"], pl, "→", g[2])
    json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(sp, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1])
