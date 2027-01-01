"""夜の【夜 1件の中身】の関西の行を tools/odekake_more.json に入れる（11/27・akari scripts/yoru_more.py の関西版）。
使い方: python3 tools/yoru_more.py 報告の文.txt   （燈への報告を写した文。関西の行だけ拾う）
- 名前ごとに一番新しい行を使う。1件ページ（spot_pages.py）は、ここの時間・料金・駐車場・注意を note から作った物より優先して出す
- 「不明」「未確認」「記載なし」などの言葉がある区切りは出さない（全部消えた欄は書かない）
- 「11/27の営業…」のような その日だけの言い方も出さない（古くなるため）"""
import datetime, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(R, "tools", "odekake_more.json")
NG = re.compile(r"不明|未確認|記載なし|記載がない|明記なし|案内しない|確認中|わからない|分からない|発表なし|未発表|要確認|情報なし|案内なし")
ONEDAY = re.compile(r"^\d{1,2}/\d{1,2}(の|は)")
NOPRICE = re.compile(r"\d|無料")


def clean(t, sep="、"):
    out = []
    for s in re.split(r"[。]", t or ""):
        if re.search(r"(いずれも|すべて|全て|ともに|とも)[^、]{0,6}$", s) and NG.search(s.split("、")[-1]): continue   # 12/12「時間、料金、駐車場、休館日はいずれも未発表」は文ごと落とす（前は「時間、料金、駐車場」だけ残った）
        cs = [c.strip() for c in re.split(r"、", s) if c.strip() and not NG.search(c) and not ONEDAY.match(c.strip())]
        if cs: out.append("、".join(cs))
    return sep.join(out).strip("、。 ")


# 12/23 夜の行の名前 → 一覧の名前（違うと詳しい説明が1件ページに出ない。見張り＝kanri/kakunin/na_chigai.py）
NAME = {}
# 夜の作り手の覚え書き（お客の文に出さない）
OBOE = re.compile(r"既報別枠の補足。|演出時刻の補足。|不足の利用案内：|【夜 年越し】には別枠で既報。|学園クリスマスのプログラムとは別枠。")


def hi(d):
    """day の並べ方をそろえる（「1215 12:00」→「2026-12-15」）"""
    m = re.match(r"(\d\d)(\d\d) ", d or "")
    t = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
    return f"{t.year - (int(m[1]) > t.month + 1)}-{m[1]}-{m[2]}" if m else d or ""


def awase(rows, nm):
    """一覧の名前・空白だけ違う前の名前にそろえる（同じ催しの説明が2つにならないように）"""
    nm = NAME.get(nm, nm)
    if nm in rows: return nm
    k = re.sub(r"\s", "", nm)
    return next((x for x in rows if re.sub(r"\s", "", x) == k), nm)


def parse(line):
    f = line.strip().split("｜")
    if len(f) < 4 or not f[0].startswith("【夜 1件の中身】") or f[1] != "関西": return None
    day = f[0].replace("【夜 1件の中身】", "").strip()[:10]
    kv, src = {}, []
    for x in f[3:]:
        m = re.match(r"^(時間|料金|駐車場|休み|注意)：(.*)$", x.strip())
        if m: kv[m.group(1)] = m.group(2)
        else: src += [u for u in re.findall(r"https?://\S+", x) if "townnote.app" not in u]  # うちのページは出典ではない
    r = {}
    for lb, k in (("時間", "time"), ("駐車場", "park")):
        v = clean(kv.get(lb))
        if v: r[k] = v
    v = clean(kv.get("料金"))
    if v and NOPRICE.search(v): r["price"] = v
    n = []
    h = clean(kv.get("休み"))
    if h: n.append("休み：" + h)
    c = clean(kv.get("注意"), "。")
    if c: n.append(c)
    # 12/4 夜の新しい形「｜対象 URL｜本文｜出典」（欄の名前なし）も拾う。前は黙って飛ばしていた（14行）
    if not kv and not re.match(r"^\S{2,12}(市|区|町|村)$", f[2].strip()):  # 欄の名前が無い形（場所名だけの行は除く）（｜対象 URL｜本文｜出典 や ｜本文｜出典）
        free = [x.strip() for x in f[3:] if x.strip() and not x.strip().startswith("対象") and not re.match(r"^https?://", x.strip())]
        c = clean(" ".join(free), "。")
        if c: n.append(c)
    if n: r["note"] = "。".join(n) + "。"
    if not r: return None
    r["day"] = day
    if src: r["src"] = src[0].replace("\\", "")  # ドライブの写しの「\_」を戻す
    # 12/23 名前に見えない字（U+200B）や「\\!」が混ざった行は、一覧の名前と合わず詳しい説明が消えていた → ここで外す
    return re.sub("[\u200b\u200c\u200d\ufeff\\\\]", "", f[2]).replace("&amp;", "&").strip(), r


REG = "関西"


def main():
    t = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else sys.stdin.read()
    try: D = json.load(open(P, encoding="utf-8"))
    except Exception: D = {"rows": {}}
    n, bad = 0, []
    for ln in t.splitlines():
        p = parse(ln)
        if not p:
            g = ln.strip().split("｜")
            if len(g) > 3 and g[0].startswith("【夜 1件の中身】") and g[1] == REG and not re.match(r"^\S{2,12}(市|区|町|村)$", g[2].strip()): bad.append(g[2])
            continue
        nm, r = p
        nm = awase(D["rows"], nm)
        if r.get("note"): r["note"] = OBOE.sub("", r["note"])
        o = D["rows"].get(nm, {})
        # 12/23 毎時、前の報告も読み直すので、同じ日の行や、短い行で手の直し・詳しい説明を上書きしない
        if o and (hi(o.get("day")) >= hi(r["day"]) or len(o.get("note", "")) > 1.5 * len(r.get("note", ""))): continue
        if re.search("未確認|既報", nm): continue  # 名前に作り手の覚え書きがある行は載せない
        r = {**D["rows"].get(nm, {}), **r}  # 11/27 新しい行に無い欄（駐車場・注意など）は前の物を残す
        D["rows"][nm] = r; n += 1
    json.dump(D, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(P, "a").write("\n")
    print("関西の行", n, "件を入れた →", P)
    if bad: print("!! 1件の中身 読めない形の行", len(bad), "件（12/4〜 形が変わったら parse を直す）:", "・".join(sorted(set(bad))[:5]))


if __name__ == "__main__": main()
