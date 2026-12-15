"""12/6 owner「常に見てもらえるHP・使いやすく」→ わたしの街：街を1回選ぶと、トップにその街の新しい店・閉まる店・週末のおでかけを毎日出す。
links/shin/mine.json（関東は site/shin/mine.json）を毎回の作り直しで書く（関西関東 同じ中身・akari scripts/shin_mine.py に写し）。
形：{"td":日付,"tw":[[街,府県,街ページid,地価の上がり幅]],"d":{キー:{"o":[[名前,リンク,一言]],"k":[...],"c":[...]}}}。
キー＝街の名前・市（区の上）・"@府県"。画面は 街→市→府県 の順に足して埋める。
街の決め方：住所の欄の先頭が街の名前→無ければ地図の位置（xy）でいちばん近い街（関東のおでかけは住所の欄が会場名のため）。"""
import datetime, json, re

PF = r"^(大阪府|京都府|兵庫県|奈良県|滋賀県|和歌山県|東京都|神奈川県|埼玉県|千葉県|茨城県|栃木県|群馬県|県・|都・|府・)"


def _norm(a):
    return re.sub(PF, "", (a or "").strip())


def _short(a):
    a = _norm(a)
    m = re.match(r"^(.+?市.{1,4}?区|.+?[市区町村])", a)
    return m.group(1) if m and len(m.group(1)) <= 10 else a[:10]


def _city(n):
    m = re.match(r"^(.+?市)(.+区)$", n or "")
    return m.group(1) if m else None


def build(od_items, kai_items, towns, td, path):
    TD = datetime.date.fromisoformat(td)
    end7 = (TD + datetime.timedelta(days=7)).isoformat()
    names = sorted({t["n"] for t in towns}, key=len, reverse=True)
    pts = [(t["xy"][0], t["xy"][1], t["n"], t["p"]) for t in towns if t.get("xy")]
    D = {}

    def town(x):
        a = _norm(x.get("a") or x.get("pl"))
        n = next((n for n in names if a.startswith(n)), None)
        if n: return n
        xy = x.get("xy")
        if xy and pts:
            b = min(pts, key=lambda q: (q[0] - xy[0]) ** 2 + (q[1] - xy[1]) ** 2 if q[3] == x.get("p") else 1e9)
            if (b[0] - xy[0]) ** 2 + (b[1] - xy[1]) ** 2 < 36: return b[2]
        c = re.match(r"^(.+?[市町村])", a)
        return c.group(1) if c else None

    def add(x, kind, row, cap):
        n = town(x)
        for k in (n, _city(n), "@" + (x.get("p") or "")):
            if not k or k == "@": continue
            L = D.setdefault(k, {"o": [], "k": [], "c": []})[kind]
            if len(L) < cap and row not in L: L.append(row)

    def md(s):
        d = datetime.date.fromisoformat(s); return f"{d.month}/{d.day}"
    od = [x for x in od_items if x.get("s") and x.get("e") and x["s"] <= end7 and x["e"] >= td]
    od.sort(key=lambda x: (0 if x["s"] <= td else 1, -(x.get("vb") or 0), x["e"]))
    for x in od:
        sub = ("きょうまで" if x["e"] == td else f"{md(x['e'])}まで") if x["s"] <= td else f"{md(x['s'])}から"
        v = (x.get("v") or "").strip()
        add(x, "o", [x["t"], "/o/" + x["o"] if x.get("o") else "/odekake", sub + ("・" + v if v and len(v) <= 16 else "")], 4)
    for w, kind, cap in (("soon", "k", 4), ("close", "c", 3)):
        L = sorted([x for x in kai_items if x.get("w") == w], key=lambda x: x.get("id", ""))
        for x in L:
            add(x, kind, [x["t"], x.get("sp") or "/kaiten", x.get("d", "")], cap)
    # 12/15 夜の UI/UX：「みやこじま」「ちよだく」とひらがなで打つと0件 → 6つ目に読み（関西 tools/shin/yomi.json・関東 data/yomi.json・pykakasi で作った表）
    import os
    _Y = {}
    for _yp in ("yomi.json", "../data/yomi.json"):  # 関西 tools/shin/yomi.json・関東 data/yomi.json（同じ中身の写しのため両方見る）
        try: _Y = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), _yp), encoding="utf-8")); break
        except Exception: pass
    tw = [[t["n"], t["p"], t.get("id", ""), t.get("r8"), t.get("xy"), _Y.get(t["n"], "")] for t in towns]  # 12/6 xy＝空の「街の灯」の位置
    # 12/6 1件ページの「この近くで、ほかに」：ページ → 街（無ければ府県）
    W = {}
    for x in kai_items:
        if x.get("sp"): W[x["sp"]] = town(x) or ("@" + x.get("p", ""))
    for x in od_items:
        if x.get("o"): W["/o/" + x["o"]] = town(x) or ("@" + x.get("p", ""))
    json.dump({"td": td, "tw": tw, "d": D, "w": W}, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return len(D)


def build_q(od_items, kai_items, towns, gomi, td, path):
    """12/6 まとめて検索：店・おでかけ・街・年末年始のごみを1つの箱で探す（/shin/q.json）。
    行＝[種類, 名前, 一言, リンク, 読み・場所（探す時だけ使う）]。種類 k=店 o=おでかけ m=街 g=ごみ"""
    Q = []
    WN = {"soon": "これから開く", "done": "開いた", "close": "閉店"}
    RK = {"soon": 0, "close": 1, "done": 2}
    for x in sorted(kai_items, key=lambda x: (RK.get(x.get("w"), 3), x.get("id", "") if x.get("w") != "done" else "~" + "".join(chr(255 - ord(c)) if c.isdigit() else c for c in x.get("id", "")))):
        if not x.get("sp"): continue
        Q.append(["k", x["t"], (WN.get(x.get("w"), "") + "・" + (x.get("d") or "")).strip("・") + "・" + _short(x.get("a") or x.get("p", "")), x["sp"], (x.get("a") or "") + " " + x.get("p", "") + " " + (x.get("k") or "")])
    for x in od_items:
        if not x.get("o") or (x.get("e") or "") < td: continue
        s = x.get("s") or ""
        when = (f"{int(x['e'][5:7])}/{int(x['e'][8:10])}まで" if s <= td else f"{int(s[5:7])}/{int(s[8:10])}から") if x.get("e") else ""
        Q.append(["o", x["t"], when + ("・" + x["v"][:18] if x.get("v") else ""), "/o/" + x["o"], (x.get("a") or "") + " " + x.get("p", "") + " " + (x.get("hk") or "")])
    for t in towns:
        if t.get("id"): Q.append(["m", t["n"], t["p"] + "・家と土地の値段" + (f"・地価 {'+' if t['r8'] > 0 else ''}{t['r8']}%" if t.get("r8") is not None else ""), "/machi/" + t["id"], (t.get("k") or "") + " " + (t.get("s") or "")])
    for x in gomi or []:
        sp = x.get("sp") or ("/nenmatsu/" + x["id"] if x.get("id") else "")
        if sp: Q.append(["g", x["t"] + "の年末年始", "ごみの収集・役所の休み", sp, x.get("p", "") + " ごみ 役所 ねんまつ"])
    json.dump({"td": td, "q": Q}, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return len(Q)
