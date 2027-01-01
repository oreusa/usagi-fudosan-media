"""12/4 owner「開店閉店、写真少なすぎ・メモみたいなHPいらない・紹介する気ある？一つ一つ」
1店ずつ、公式の発表（PR TIMES・施設のお知らせ・会社のニュース）の og:image と紹介文を集めて ogp.json に置く。
- 集めるのは発表のページに載っている「報道向けの絵」と最初の説明文だけ。出典（発表元）と元のページへのリンクを必ず付けて出す。
- チェーンの決まった絵（ローソン・ダイソー・マクドナルド等の会社のロゴ）は使わない（どの店も同じ絵になるため）。
- 1回で新しいURLだけ取りに行く（取れなかった物は3日後にもう一度）。
使い方: python tools/kaiten/ogp.py tools/kaiten/kansai.json [他の json ...]
"""
import json, os, re, sys, time, html, urllib.request, urllib.parse, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.environ.get("KAITEN_OGP") or os.path.join(ROOT, "tools/kaiten/ogp.json")
SKIP_HOST = ("lawson.co.jp", "daiso-sangyo.co.jp", "mcdonalds.co.jp", "kfc.co.jp", "job-gear.net", "cando-web.co.jp")
BAD_IMG = re.compile(r"logo|favicon|noimage|no_image|default|ogp_common|common/ogp|/og\.(png|jpg)$|apple-touch", re.I)
UA = "Mozilla/5.0 (compatible; TownNoteBot/1.0; +https://townnote.app/)"


def meta(h, *keys):
    for k in keys:
        for pat in (r'<meta[^>]+(?:property|name)=["\']%s["\'][^>]*content=["\']([^"\']+)' % re.escape(k),
                    r'<meta[^>]+content=["\']([^"\']+)["\'][^>]*(?:property|name)=["\']%s["\']' % re.escape(k)):
            m = re.search(pat, h, re.I)
            if m:
                return html.unescape(m.group(1)).strip()
    return ""


def site_name(host, h):
    if re.search(r"prtimes\.(jp|com)", host):
        return "PR TIMES"
    s = meta(h, "og:site_name")
    return s[:30] if s else host.replace("www.", "")


def fetch(u):
    r = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "ja"})
    with urllib.request.urlopen(r, timeout=15) as f:
        b = f.read(600000)
        cs = f.headers.get_content_charset() or "utf-8"
    try:
        return b.decode(cs, "replace")
    except LookupError:
        return b.decode("utf-8", "replace")


def main():
    db = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    today = datetime.date.today().isoformat()
    urls = []
    for p in sys.argv[1:]:
        d = json.load(open(p, encoding="utf-8"))
        L = d if isinstance(d, list) else next((v for v in d.values() if isinstance(v, list)), [])
        if isinstance(d, dict) and not L:
            L = [v for v in d.values() if isinstance(v, dict)]
        for x in L:
            u = x.get("u") or ""
            if u.startswith("http") and u not in urls:
                urls.append(u)
    n = 0
    for u in urls:
        host = urllib.parse.urlparse(u).netloc
        if any(s in host for s in SKIP_HOST):
            continue
        o = db.get(u)
        if o and (o.get("img") or o.get("desc") or o.get("tried", "") > (datetime.date.today() - datetime.timedelta(days=3)).isoformat()):
            continue
        try:
            h = fetch(u)
        except Exception as e:
            db[u] = {"tried": today, "err": str(e)[:80]}
            continue
        img = meta(h, "og:image", "twitter:image", "og:image:url")
        if img:
            img = urllib.parse.urljoin(u, img)
            if BAD_IMG.search(img) or not img.startswith("https://"):
                img = ""
        desc = re.sub(r"\s+", " ", meta(h, "og:description", "description"))
        if len(re.findall(r"[,，]", desc)) >= 3 and not re.search(r"[。、]", desc): desc = ""   # 12/22 検索用の言葉の並び（ゆで太郎の「…,フランチャイズ,オーナー,蕎麦」）は紹介文ではない
        db[u] = {"img": img, "desc": re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", desc)[:300], "site": site_name(host, h), "tried": today}
        n += 1
        if n % 20 == 0:  # 途中で止まっても集めた分は残す
            json.dump(db, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
        time.sleep(0.6)
    # 同じ絵がいくつもの店に付いた（施設や会社の共通の絵）なら使わない
    cnt = {}
    for v in db.values():
        if v.get("img"):
            cnt[v["img"]] = cnt.get(v["img"], 0) + 1
    for v in db.values():
        if v.get("img") and cnt[v["img"]] >= 3:
            v["img"] = ""; v["shared"] = 1
    json.dump(db, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    print("new", n, "total", len(db), "img", sum(1 for v in db.values() if v.get("img")))


if __name__ == "__main__":
    main()
