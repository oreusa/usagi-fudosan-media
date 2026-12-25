"""12/25 関西だけ：Google に見せるページを、中身の濃い物だけに絞る（Yahoo・Bing・人には今までどおり見える）。
わけ：関西 1,258枚を出して登録 0/110・検索の表示も 11/24 から 0。出し続けるより、強いページだけにして読み直してもらう。関東はそのままにして比べる。
印は googlebot だけの noindex,follow。毎回付け直すので、中身が増えたページは次の回で自動で戻る。全部戻す時は OFF = True。
残す物：表紙・一覧・まとめ・手引き／1件ページは「そのページだけの字」が HIKUI 字以上／開店の1店は 14日前〜60日先に開く店だけ。
使い方: python3 tools/seo/google_shiboru.py links kansai.townnote.app（tools/seo/usuku_kisetsu.py の最後で毎回動く）"""
import collections
import datetime
import os
import re
import sys

OFF = False
META = '<meta name="googlebot" content="noindex,follow" data-shiboru="1">'
HIKUI = {"kaiten": 800}  # 開店の1店だけは、前に検索から来た人がいちばん多かったので少し低くする
HIKUI_1KEN = 900
KATA = re.compile(r"uru-eki-|koyo")  # 駅の名前と数字だけが違う型・終わった紅葉（市の解体補助は残す：11月に申し込みを開いた本物の人は、この市のページから来ていた）

root, host = sys.argv[1], sys.argv[2]


def files(u):
    """住所 u の元のファイル（旧の形と shin の両方）"""
    u = u.rstrip("/")
    c = [f"{u}.html", f"shin/{u}.html", f"{u}/index.html", f"shin/{u}/index.html"] if u else ["index.html", "shin/index.html"]
    return [p for p in (os.path.join(root, x) for x in c) if os.path.isfile(p)]


def bun(p):
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"<(script|style|svg|noscript)[^>]*>.*?</\1>", "", s, flags=re.S | re.I)
    return [x.strip() for x in re.split(r"<[^>]+>", s) if len(x.strip()) >= 8]


def chikai(u):
    m = re.match(r"kaiten/(\d{8})-", u)
    if not m:
        return True
    hi = datetime.datetime.strptime(m.group(1), "%Y%m%d").date()
    kyou = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    return -14 <= (hi - kyou).days <= 60


urls = re.findall(r"<loc>https://" + re.escape(host) + r"/([^<]*)</loc>", open(os.path.join(root, "sitemap-all.xml"), encoding="utf-8").read())
naka = {u: bun(files(u)[0]) for u in urls if files(u)}
kazu = collections.Counter(x for v in naka.values() for x in set(v))
hazusu = set()
for u, v in naka.items():
    if u.startswith("kaiten/kouji"):  # 12/25 あの工事、何ができる？：役所の書類から読んだ、ほかに無い中身。何か月も先の店なので日の線にも当てない
        continue
    if "/" in u.rstrip("/"):
        jimae = sum(len(x) for x in v if kazu[x] <= 2)
        if jimae < HIKUI.get(u.split("/")[0], HIKUI_1KEN) or not chikai(u):
            hazusu.add(u)
    elif KATA.match(u):
        hazusu.add(u)
if OFF:
    hazusu = set()
for u in naka:
    for p in files(u):
        s = open(p, encoding="utf-8").read()
        t = s.replace(META, "")
        if u in hazusu:
            t = t.replace("</head>", META + "</head>", 1)
        if t != s:
            open(p, "w", encoding="utf-8").write(t)
# Google に渡してあるサイトマップは、見せる物だけにする（全部入りの sitemap-all.xml はそのまま）
if not OFF:
    p = os.path.join(root, "sitemap-main.xml")
    x = open(p, encoding="utf-8").read()
    y = re.sub(r"<url>.*?</url>\s*", lambda m: "" if re.search(r"<loc>https?://[^/]+/([^<]*)</loc>", m.group(0)).group(1) in hazusu else m.group(0), x, flags=re.S)
    # 1件ページは前から外してあったので、残す物を足す
    aru = set(re.findall(r"<loc>https?://[^/]+/([^<]*)</loc>", y))
    zen = open(os.path.join(root, "sitemap-all.xml"), encoding="utf-8").read()
    tasu = [m for m in re.findall(r"<url>.*?</url>", zen, flags=re.S) if (k := re.search(r"<loc>https?://[^/]+/([^<]*)</loc>", m).group(1)) in naka and k not in hazusu and k not in aru]
    open(p, "w", encoding="utf-8").write(y.replace("</urlset>", "\n".join(tasu) + "\n</urlset>"))
print(f"Google に見せるページ：{len(naka) - len(hazusu)}枚（外した {len(hazusu)}枚）")
