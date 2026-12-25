"""11/30 月：夜の【夜 おでかけ追加】の行を TOWN のおでかけ一覧（links/index.html の a.card）に足す。
使い方: python3 tools/odekake_add.py <燈への報告の本文txt>
行の形：【夜 おでかけ追加】府県｜名前｜期間｜時間｜料金｜会場（市区町村）｜休み｜公式URL（休みは無くてもよい）
・同じ公式URL・同じ名前のカードがあれば足さない。終わった物（終わり < 今日）は足さない。
・同じ府県の最後のカードの後ろに入れる。足した後は odekake_ld.py・odekake_pref.py・odekake_spot.py を回す（帳面 odekake-list-1947.md）。"""
import os, re, sys, datetime, html, json, hashlib
from muryou import tada
P = "links/index.html"
W = "月火水木金土日"
TODAY = datetime.date.today().isoformat()
PREF = {"大阪府": "大阪", "京都府": "京都", "兵庫県": "兵庫", "奈良県": "奈良", "滋賀県": "滋賀", "和歌山県": "和歌山"}
NG = r"未確認|不明|確認できず|not checked"


# 12/23 市の名前の無い札が約50枚あった（会場の名前だけでは、どの町か読む人に伝わらず、地図の点も外れる）→ 会場の名前から市を足す
KAIJO = [x.rstrip("\n").split("\t") for x in open(os.path.join(os.path.dirname(__file__), "kaijo_shi.tsv"), encoding="utf-8") if "\t" in x]


def betsu(a, b, x, y):
    """同じ公式ページの2件が別の催しか：日が重ならない、または片方だけが1日の催し（展覧会と、その中の無料の日）"""
    return b < x or y < a or (a == b) != (x == y)


def onaji_url(url, a, b, s):
    """同じ公式URLのカードがもう有るか。公園の講座の予定表や、美術館の次の展覧会のように、日が違えば別の催し"""
    if f'href="{html.escape(url)}"' not in s:  # 12/25 「…/saijireki/ume」が有るだけで「…/saijireki」が落ちていた → まるごと同じ時だけ
        return False
    ima = re.findall(r'data-s="([\d-]+)" data-e="([\d-]+)"[^>]*href="' + re.escape(html.escape(url)) + '"', s)
    return not ima or not all(betsu(a.isoformat(), b.isoformat(), x, y) for x, y in ima)


def nita(pf, name, a, b, place, s):
    """12/25 同じ展覧会が、市の案内と美術館の公式の2つの住所から別の題で2枚になった
    → 同じ府県・同じ会場・同じ期間で、題に5文字以上の同じ並びがある札の題を返す（無ければ空）"""
    w = lambda x: re.sub(r"\s", "", x)
    nm, pl = w(name), w(place)
    for m, t in re.findall(rf'data-pref="{pf}"[^>]*data-s="{a}" data-e="{b}"[^>]*data-map="([^"]*)".*?class="t">([^<]*)<', s):
        t, kai = html.unescape(t), html.unescape(m).split(" ")[0]
        if kai and kai in pl and any(w(t)[i:i + 5] in nm for i in range(len(w(t)) - 4)):
            return t
    return ""


def shi(place):
    """会場の名前から市区町村（表 tools/kaijo_shi.tsv → 「〇〇市立△△」の頭）。分からなければ空"""
    return next((c for k, c in KAIJO if k in place), "") or next(iter(re.findall(r"^([^\s・、]{1,5}?[市町村])立", place)), "")


def d(s):
    m = re.search(r"(\d{4})/(\d{1,2})/(\d{1,2})", s)
    return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def md(x):
    return f"{x.month}/{x.day}（{W[x.weekday()]}）"


src = open(sys.argv[1], "rb").read().decode("utf-8", "ignore")
s = open(P, encoding="utf-8").read()
# 12/22 1枚にまとめた ハーベストの丘 が毎時戻って2枚になった → イルミの表（data.py）に同じ公式ページがある物・hazure.json で外した物は足さない
ILLUMI = set(re.findall(r'"(https?://[^"]+)"', open("tools/illumi/data.py", encoding="utf-8").read()))
HAZURE = json.load(open("tools/hazure.json", encoding="utf-8"))


def shi_naosu(m):
    """12/24 会場の表に後から市を足しても、もう出ている札は市が抜けたままだった → 毎回、市の無い札（data-map が「会場 」で終わる）を表で埋める"""
    c = shi(html.unescape(m[2]))
    if not c:
        return m[0]
    return m[1] + m[2] + " " + c + m[3].replace(f'<div class="m">{m[2]}', f'<div class="m">{c}｜{m[2]}', 1)


s = re.sub(r'(<a class="card[^>]*? data-map=")([^"]+?) ("[^>]*>.*?</a>)', shi_naosu, s)
n = 0
for line in src.splitlines():
    m = re.match(r"【夜 おでかけ追加】(.*)", line)
    if not m:
        continue
    f = [x.strip() for x in m.group(1).split("｜")]
    if len(f) < 7:
        continue
    pref, name, per, tm, fee, ven = f[:6]
    url = next((x for x in reversed(f) if x.startswith("http")), "").split()[0]
    rest = "" if f[6].startswith("http") else f[6]
    pf = PREF.get(pref, pref if pref in PREF.values() else None)
    ds = re.findall(r"\d{4}/\d{1,2}/\d{1,2}", per)
    if not pf or not ds or not url:
        print("!! 読めない行（府県・日付・URL のどれかが無い）", line[:90])  # 12/24 「大阪」と短く書いた行が黙って落ちていた
        continue
    a, b = d(ds[0]), d(ds[-1])
    tail = re.findall(r"(?<![\d/])(\d{1,2})/(\d{1,2})(?![\d/])", per.split(ds[-1], 1)[1])
    if tail:  # 「2026/12/12・12/13・12/24」のような形は最後の日まで
        mm, dd = map(int, tail[-1])
        b = datetime.date(b.year + (mm < b.month), mm, dd)
        multi = per
    else:
        multi = ""
    if re.search(r"イルミ|ライトアップ", name):  # イルミ・ライトアップは tools/illumi/data.py の係
        continue
    if b.isoformat() < TODAY or f">{html.escape(name)}<" in s:
        continue
    if onaji_url(url, a, b, s):
        print("・同じ公式ページで日も重なる物がもう有る（足さない）", pf, name, url)
        continue
    if a != b and nita(pf, name, a, b, ven, s):
        print("・同じ会場・同じ期間で似た題の札がもう有る（足さない）", pf, name, "＝", nita(pf, name, a, b, ven, s))
        continue
    if (url in ILLUMI and url.count("/") > 3) or hashlib.md5(re.sub(r"\s", "", name).encode()).hexdigest()[:8] in HAZURE:
        continue
    city = re.search(r"（([^（）]*?[市町村区])）", ven)
    place = re.sub(r"（[^（）]*）", "", ven).strip()
    # 12/24 「会場（府県＋住所）」の形で渡すと市の名前が空のまま出ていた → 住所の頭からも読む（郡の名前は書かない）
    addr = re.search(r"（(?:..[都府県]|...県)?(?:[^（）\d]{1,4}郡(?!山))?([^（）\d]{1,6}?[市町村](?:[^（）\d市町村]{1,4}?区)?)", ven)
    cityn = city.group(1) if city else (shi(place) or (addr.group(1) if addr else ""))
    if not cityn:
        print("!! 市の名前が無い（tools/kaijo_shi.tsv に会場を足す）", pf, name, place)
    dtxt = (f"{md(a)}" if a == b else f"{md(a)}〜{md(b)}")
    if multi:
        dtxt = "・".join(re.sub(r"^\d{4}/", "", x) for x in re.split(r"[・、]", multi)) + "のみ"
    if rest and not re.search(NG, rest):
        if rest != "なし": dtxt += f"（{rest}）"  # 12/25 「1/11（月）（なし）」と出ていた
    free = "無料" if tada(fee) else ""
    if free:
        dtxt += "　入場無料"
    sub = "。".join(x for x in [tm, "" if free else fee] if x and not re.search(NG, x))
    meta = f"{cityn}｜{place}" if cityn else place
    if sub:
        meta += f"。{sub}"
    card = (f'<a class="card" data-pref="{pf}" data-tag="{free}" data-s="{a.isoformat()}" data-e="{b.isoformat()}" '
            f'data-map="{html.escape(re.split(r"[。、（(]|・[^・]{0,12}(?:集合|前|入口)", place)[0])} {html.escape(cityn)}" href="{html.escape(url)}"><div class="bd"><div class="d">{html.escape(dtxt)}</div>'
            f'<div class="t">{html.escape(name)}</div><div class="m">{html.escape(meta)}</div></div><div class="go">→</div></a>')
    last = [x for x in re.finditer(r'<a class="card[^"]*" data-pref="' + pf + r'".*?</a>', s, re.S)]
    if not last:
        continue
    i = last[-1].end()
    s = s[:i] + "\n" + card + s[i:]
    n += 1
    print("足した", pf, name, a, b)
open(P, "w", encoding="utf-8").write(s)
print("おでかけ追加", n)
