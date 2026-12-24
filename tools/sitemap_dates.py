# サイトマップの lastmod を「中身が本当に変わった日」にする（11/9 毎日すべて今日の日付だと Google が日付を信じなくなる）
# ページの中身（数え用のスクリプトは除く）の指紋を stats/sitemap-dates.json に残し、指紋が変わった日だけ日付を進める
import json, os, re, sys
from datetime import datetime, timedelta, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sitemap_naka import shimon
TODAY = sys.argv[1] if len(sys.argv) > 1 else (datetime.now(timezone.utc) + timedelta(hours=9)).strftime("%Y-%m-%d")
R = os.path.dirname(os.path.abspath(__file__)) + "/../"
SM, DB = R + "links/sitemap.xml", R + "stats/sitemap-dates.json"
SPECIAL = {"": "town-notes.html", "odekake": "index.html"}
try:
    db = json.load(open(DB, encoding="utf-8"))
except Exception:
    db = {}

def fp(path):
    f = R + "links/" + SPECIAL.get(path, path.removesuffix(".html") + ".html")
    if not os.path.exists(f):
        f = R + "links/shin/" + path.removesuffix(".html") + ".html"  # 12/24 初詣・年越しなど102枚は links/shin/ にあり、日付が毎日「今日」のままだった
    if not os.path.exists(f):
        return None
    h = open(f, encoding="utf-8", errors="ignore").read()
    # 12/24 指紋は「そのページ自身の文」だけから作る（sitemap_naka.py）。前は共通の下の段や「あと何日」で毎日934枚が「今日」になっていた
    return shimon(h)

sm = open(SM, encoding="utf-8").read()
def fix(m):
    loc = m.group(1); path = re.sub(r"^https?://[^/]+/?", "", loc)  # 11/17 新しい住所（townnote.app）でも道を取る。前は pages.dev だけで、全部が入口の指紋になっていた
    h = fp(path)
    old = db.get(path)
    if h is None:
        return m.group(0)
    if not old or old[0] != h:
        db[path] = [h, TODAY if old else (m.group(2) if m.group(2) and m.group(2) < TODAY else TODAY)]
    return f"<url><loc>{loc}</loc><lastmod>{db[path][1]}</lastmod></url>"
sm2 = re.sub(r"<url><loc>([^<]+)</loc>(?:<lastmod>([^<]*)</lastmod>)?</url>", fix, sm)
open(SM, "w", encoding="utf-8").write(sm2)
json.dump(db, open(DB, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
ds = re.findall(r"<lastmod>([^<]+)</lastmod>", sm2)
print("sitemap:", len(ds), "urls,", sum(d == TODAY for d in ds), "changed today")
