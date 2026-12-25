"""申し込みページの数から、人ではない分を抜く（12/25）。tools/funnel/build.py が最初に呼ぶ＝後の seichou・gakushu も抜いた後の数を読む。
1. 画面に見えない欄（hp）まで触った分：人には触れない所なので自動の機械。その日の 書きはじめ・欄・離れた・外から来た表示 を同じ数だけ引く。
2. 直に開いた数が1日 OOSUGI 回以上の日：1日の来た人より多いので、点検か機械。その日の「外から」でない申し込みページの数を丸ごと外す。
抜いた数は「機械：申し込みページ（…）」に残す。もう一度流しても二重に引かない（目印の行が無くなるため）。"""
import json

OOSUGI = 20
HP, CHOKU = "申し込み｜欄｜hp", "クリック：入口｜直接→売却・査定のお申し込み"
SOTO = ("表示：お申し込み（外から）", "表示：売却・査定のお申し込み（外から）")
UCHI = ("表示：お申し込み", "表示：売却・査定のお申し込み", CHOKU)


def nuku(d):
    """d＝link-30.json の中身。直した数を返す。"""
    hi = {}
    for r in d.get("by_day", []):
        hi.setdefault(r["day"], {})[r["k"]] = r
    kazu = 0

    def hiku(day, k, n):
        r = hi[day].get(k)
        if not r or n <= 0:
            return
        n = min(n, r["n"])
        r["n"] -= n
        if k in d.get("total", {}):
            d["total"][k] = max(0, d["total"][k] - n)

    def nokosu(day, k, n):
        if k in hi[day]:
            hi[day][k]["n"] += n
        else:
            r = {"day": day, "k": k, "n": n}
            hi[day][k] = r
            d["by_day"].append(r)
        d.setdefault("total", {})[k] = d.get("total", {}).get(k, 0) + n

    for day in hi:
        b = hi[day].get(HP, {}).get("n", 0)
        if b:
            for k in [k for k in hi[day] if k.startswith(("申し込み｜欄｜", "申し込み｜離れた｜hp")) or k == "申し込み｜書きはじめ" or k in SOTO]:
                hiku(day, k, b)
            nokosu(day, "機械：申し込みページ（見えない欄まで触った）", b)
            kazu += b
        c = hi[day].get(CHOKU, {}).get("n", 0)
        if c >= OOSUGI:
            for k in [k for k in hi[day] if k in UCHI or k.startswith(("申し込み｜かんたん", "申し込み｜街を入れた", "申し込み｜ご希望を入れた"))]:
                hiku(day, k, hi[day][k]["n"])
            nokosu(day, "機械：申し込みページ（1日に多すぎ）", c)
            kazu += c
    d["by_day"] = [r for r in d.get("by_day", []) if r["n"] > 0]
    d["total"] = {k: n for k, n in d.get("total", {}).items() if n > 0}
    return kazu


def file(path):
    d = json.load(open(path, encoding="utf-8"))
    n = nuku(d)
    if n:
        json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False)
        print("申し込みページから抜いた機械", n)
