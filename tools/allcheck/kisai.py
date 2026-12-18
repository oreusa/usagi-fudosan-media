"""投稿の店名・日付を、行き先の1店ページの元データ（tools/kaiten/kansai.json）と照らす。

12/17 オーナー「絶対記載間違いやそのミスはだめ。絶対なし」（HP の開店ページの地図が別の店だった件）。
投稿の本文に書いた店名と日付が、返信で案内する /kaiten/<id> の店と違えば × を出す。

使い方：python3 tools/allcheck/kisai.py schedule/2026-12-18.json   （× の数を最後に出し、1つでもあれば終了コード1）
"""
import hashlib
import json
import os
import re
import sys

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def slug(x):
    if x.get("slug"):
        return x["slug"]
    return x["d"].replace("-", "") + "-" + hashlib.sha1((x["n"] + "|" + x["u"]).encode()).hexdigest()[:6]


def norm(s):
    s = re.sub(r"[\s　・･.．\-－‐ー〜~'’\"“”「」『』（）()【】&＆]", "", s or "")
    return s.lower()


def core_names(n):
    """店名の比べる部分：全体・カッコを外した物・最初の語（チェーン名）"""
    out = {norm(n), norm(re.sub(r"[（(].*?[）)]", "", n))}
    return {o for o in out if len(o) >= 2}


def md_forms(d):
    y, m, dd = d.split("-")
    m, dd = int(m), int(dd)
    return [f"{m}/{dd}", f"{m}月{dd}日"]


_BY = None


def _by():
    global _BY
    if _BY is None:
        items = json.load(open(os.path.join(R, "tools", "kaiten", "kansai.json"), encoding="utf-8")).get("items", [])
        _BY = {slug(x): x for x in items if x.get("n") and x.get("u") and x.get("d")}
    return _BY


def check_row(r):
    """1枠の × の文のリスト（gate.py からも呼ぶ）"""
    by = _by()
    out = []
    if True:
        links = " ".join((r.get("threads_thread") or []) + (r.get("x_thread") or []))
        ids = set(re.findall(r"/kaiten/([0-9]{8}-[0-9a-f]{6})", links))
        for body_key in ("threads_text", "x_text"):
            body = r.get(body_key) or ""
            if not body or not ids:
                continue
            nb = norm(body)
            for i in ids:
                x = by.get(i)
                if not x:
                    out.append(f"{body_key}: /kaiten/{i} が開店データに無い（行き先の1店ページが無い・店が分からない）")
                    continue
                probs = []
                if not any(c in nb for c in core_names(x["n"])):
                    # 長い正式名の時は、本文の「」の中が正式名に含まれていれば同じ店とみる
                    q = [norm(re.sub(r"[（(].*?[）)]", "", t)) for t in re.findall(r"[「〈]([^」〉]+)[」〉]", body)]
                    q += [t.split("×")[0] for t in q if "×" in t]
                    head = norm(re.split(r"[\s　（(]", x["n"].strip())[0])
                    places = [norm(t) for t in re.findall(r"[^\s0-9０-９\-－・、]{2,}?[市区町村]", x.get("pl") or "")]
                    chain_ok = len(head) >= 3 and head in nb and any(t in nb for t in places)
                    if not chain_ok and not any(t and len(t) >= 2 and (t in norm(x["n"]) or norm(x["n"]) in t) for t in q):
                        probs.append(f"店名が行き先と違う（行き先：{x['n']}）")
                dates = re.findall(r"(\d{1,2})/(\d{1,2})|(\d{1,2})月(\d{1,2})日", body)
                if dates and x.get("k") == "open":
                    want = md_forms(x["d"])
                    got = [f"{a}/{b}" if a else f"{c}月{e}日" for a, b, c, e in dates]
                    if not any(g in want for g in got):
                        probs.append(f"日付が行き先と違う（本文 {'・'.join(got)}／行き先 {x['d']}）")
                out += [f"{body_key}: {p}" for p in probs]
    return out


def main(fp):
    bad = 0
    for r in json.load(open(fp, encoding="utf-8")):
        for p in check_row(r):
            print(f"× {r['slot']} {p}")
            bad += 1
    print(f"× {bad} 件")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
