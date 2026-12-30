"""Bing など（IndexNow）へ、変わったページのアドレスを知らせる。11/12 月：Google に載っているのが 関西8枚・関東1枚 と分かった。
Google は人の手（Search Console）でしか頼めないが、Bing・Copilot・ChatGPT の検索はここへ送るだけで見に来る。
はじめての日は全部、次の日からは sitemap の lastmod がきょうの物だけ（月曜は lastmod の無い物も）。結果は stats/indexnow.json。
鍵は公開してよい物（links/<鍵>.txt と同じ文字。持ち主の証明に使うだけ）。"""
import json, os, re, sys, urllib.request, datetime
KEY = "e38dec9c8189c4506a483aa2fd97fcfb"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "stats", "indexnow.json")
day = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
SITES = [("kansai", "kansai.townnote.app"), ("kanto", "kanto.townnote.app")]
try: st = json.load(open(OUT, encoding="utf-8"))
except Exception: st = {"about": "IndexNow（Bing など）へ送った数。rows: {day, site, n, code}。code 200/202 が成功", "rows": []}
monday = datetime.date.fromisoformat(day).weekday() == 0
for site, host in SITES:
    row = {"day": day, "site": site, "n": 0, "code": None}
    try:
        # 12/17 毎日 800〜1,000件（薄いページも全部・lastmod が毎日きょう）を送っていた → Google に出すのと同じ厚いページだけ（sitemap-main.xml）
        # 12/25 Google に見せるページを絞ったので（google_shiboru.py）、Bing・Yahoo へは全部入りの一覧から、きょう中身が変わった物だけを知らせる
        req = urllib.request.Request(f"https://{host}/sitemap-all.xml", headers={"User-Agent": "Mozilla/5.0"})
        xml = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
        ent = re.findall(r"<url>\s*<loc>([^<]+)</loc>(?:\s*<lastmod>([^<]*)</lastmod>)?", xml)
        first = not any(r.get("site") == site and r.get("code") in (200, 202) and r.get("n", 0) > 50 for r in st["rows"])
        ent = list(dict(ent).items())  # 同じ住所が2行ある時は1つに
        # 12/29 朝8:20に送った後に出したページ（夕方の新しいページ）は更新日が「きのう」になり、知らせが届かなかった → 前に届いた日から後の物を全部
        mae_hi = max((r["day"] for r in st["rows"] if r.get("site") == site and r.get("code") in (200, 202) and r.get("n") and r["day"] < day), default=day)
        urls = [u for u, lm in ent if first or mae_hi <= lm[:10] <= day or (monday and not lm)]
        # 12/26 検索に出していなかった種類（初売りの1店 約1,170枚）を出しても、更新日が前の日のままで知らせが届かない → 種類ごとの枚数が前の回より50枚以上ふえたら、その種類は全部知らせる
        kubun = {}
        for u in {u for u, _ in ent}: k = u.split("/")[3]; kubun[k] = kubun.get(k, 0) + 1
        mae = st.setdefault("kubun", {}).get(site)
        fueta = {k for k, n in kubun.items() if mae and n - mae.get(k, 0) >= 50}
        urls = list(dict.fromkeys(urls + [u for u, _ in ent if u.split("/")[3] in fueta]))
        urls = [u for u in urls if u.startswith(f"https://{host}/")][:10000]
        row["all"] = len(ent)
        if fueta: row["fueta"] = sorted(fueta)
        if urls:
            body = json.dumps({"host": host, "key": KEY, "keyLocation": f"https://{host}/{KEY}.txt", "urlList": urls}).encode()
            r = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
            try: row["code"] = urllib.request.urlopen(r, timeout=30).status
            except urllib.error.HTTPError as e: row["code"] = e.code; row["err"] = e.read().decode("utf-8", "ignore")[:200]
            row["n"] = len(urls)
            if row["code"] in (200, 202): st["kubun"][site] = kubun  # 届いた時だけ、くらべる元を新しくする
        else: row["code"] = 0
    except Exception as e: row["err"] = str(e)[:200]
    st["rows"] = [r for r in st["rows"] if not (r.get("day") == day and r.get("site") == site)] + [row]
    print(row)
st["rows"] = st["rows"][-120:]
json.dump(st, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
