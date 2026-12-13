# 強いページだけのサイトマップ（11/12）。全部入りの sitemap.xml はそのまま残す。
# 似た形で数の多いページ（街・実家・スポット1件ずつ）を外し、入口・まとめ・市の補助・ランキングを先に Google へ見せる。
# 使い方: python3 tools/seo/sitemap_main.py <sitemap.xml> <出力> [外す頭 ...]
import re, sys
src, out = sys.argv[1], sys.argv[2]
skip = tuple(sys.argv[3:]) or ("machi/", "jikka/", "o/")
s = open(src, encoding="utf-8").read()
urls = re.findall(r"<url>.*?</url>", s, flags=re.S)
def path(u):
    m = re.search(r"<loc>https?://[^/]+/([^<]*)</loc>", u)
    return m.group(1) if m else ""
keep = [u for u in urls if path(u) in skip or not path(u).startswith(skip)]  # まとめの入口（machi/ など）は残す
# 12/13 Google が読む量が週1枚まで絞られている → 開店の1店は「14日前に開いた〜60日先に開く」店だけを強いページに（古い開店は sitemap.xml の全部入りにだけ残す）
import datetime as _dt
_t = _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=9))).date()
def _near(u):
    m = re.match(r"kaiten/(\d{8})-", path(u))
    if not m: return True
    try: d = _dt.datetime.strptime(m.group(1), "%Y%m%d").date()
    except ValueError: return True
    return -14 <= (d - _t).days <= 60
keep = [u for u in keep if _near(u)]
# 並び：入口 → ランキング → 市の補助 → そのほか
def rank(u):
    p = path(u)
    return 0 if p == "" else 1 if "ranking" in p else 2 if p.startswith("kaitai") else 3
keep.sort(key=rank)
open(out, "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(keep) + "\n</urlset>\n")
print("sitemap-main:", len(keep), "/", len(urls))
