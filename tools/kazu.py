"""12/4 オーナー「お買い物21種類？少なすぎない？」「なんで今までやってなかったの」「徹底的に仕組みかえろ」
→ HPの全ページの「中身の数」を毎朝機械が数える帳面（stats/kazu.json・stats/kazu.md）。
  !! 目標より少ない ／ !! 関東と関西で大きくちがう（片方が半分未満） ／ !! きのうより2割以上へった
  を朝の回のいちばん上に出し、その回に足す（kanri/teiki/asa.md）。
数えるのは各ページの #d の中の主な一覧（items・rows・towns・cats・tw）。おかいものは okai-shin.json の種類の数。
使い方：python3 tools/kazu.py（関東は本番のページを読む）／ python3 tools/kazu.py <akari-auto のフォルダ>（手元で試す時）
"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JST = timezone(timedelta(hours=9))
KEYS = ("items", "rows", "towns", "cats", "tw")
# 目標（ページの名前 → この数より少なければ !!）。季節の物は季節の間だけ（月で決める）
GOAL = {"kau": 100, "odekake": 250, "kaiten": 200, "tomari": 120, "ima": 150, "nesage": 200,
        "illumination": 60, "christmas": 40, "hatsumode": 40, "hatsuuri": 40, "nenmatsu": 50, "toshikoshi": 30,
        "ranking": 50, "kawaru": 15}
SEASON = {"illumination": (11, 12, 1, 2), "christmas": (11, 12), "hatsumode": (12, 1), "hatsuuri": (12, 1),
          "nenmatsu": (12, 1), "toshikoshi": (12,), "koyo": (10, 11, 12)}
# 関東の名前 → 関西の名前（同じ役目のページ）
KANTO = {"fudosan-list": "ie", "okaimono": "kau"}


def count(path):
    try:
        s = open(path, encoding="utf-8", errors="ignore").read()
        m = re.search(r'<script id="d" type="application/json">(.*?)</script>', s, re.S)
        if not m:
            return None
        d = json.loads(m.group(1))
    except Exception:
        return None
    for k in KEYS:
        v = d.get(k)
        if isinstance(v, (list, dict)) and len(v) > 0:
            return len(v)
    return None


def okai():
    for u in ("https://kanto.townnote.app/okai-shin.json", "https://raw.githubusercontent.com/oreusa/akari-auto/main/site/okai-shin.json"):
        try:
            q = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (townnote kazu)"})
            with urllib.request.urlopen(q, timeout=20) as r:
                return len(json.loads(r.read().decode("utf-8")).get("cats", []))
        except Exception:
            pass
    return None


def pages(root):
    out = {}
    if not root or not os.path.isdir(root):
        return out
    for f in sorted(os.listdir(root)):
        if not f.endswith(".html") or f.startswith(("kaitai-", "gyosha", "cover")):
            continue
        n = count(os.path.join(root, f))
        if n is not None:
            k = f[:-5]
            out[KANTO.get(k, k)] = n
    return out


KT_URL = {"ie": "fudosan-list", "kau": "okaimono"}


def kanto_live(names):
    """関東は本番のページを読む（手元の site/ は古いことがある）。無いページは数えない。"""
    out = {}
    for k in names:
        for host in ("https://kanto.townnote.app/", "https://lifenote-kanto.pages.dev/"):
            try:
                q = urllib.request.Request(host + KT_URL.get(k, k), headers={"User-Agent": "Mozilla/5.0 (townnote kazu)"})
                with urllib.request.urlopen(q, timeout=20) as r:
                    s = r.read().decode("utf-8", "ignore")
                m = re.search(r'<script id="d" type="application/json">(.*?)</script>', s, re.S)
                if m:
                    d = json.loads(m.group(1))
                    v = next((len(d[x]) for x in KEYS if isinstance(d.get(x), (list, dict)) and d[x]), None)
                    if v is not None:
                        out[k] = v
                break
            except Exception:
                continue
    return out


def main():
    now = datetime.now(JST)
    day = now.strftime("%Y-%m-%d")
    ks = pages(os.path.join(R, "links", "shin"))
    kt = pages(os.path.join(sys.argv[1], "site")) if len(sys.argv) > 1 else kanto_live([k for k in ks if not re.search(r"-(osaka|kyoto|hyogo|nara|shiga|wakayama|kansai|muryo)$", k)])
    n = okai()
    if n:
        ks["kau"] = kt["kau"] = n
    p = os.path.join(R, "stats", "kazu.json")
    try:
        hist = json.load(open(p, encoding="utf-8"))
    except Exception:
        hist = {"days": {}}
    prev = None
    for d in sorted(hist["days"], reverse=True):
        if d < day:
            prev = hist["days"][d]
            break
    hist["days"][day] = {"kansai": ks, "kanto": kt}
    hist["days"] = {d: v for d, v in sorted(hist["days"].items())[-21:]}
    warn, rows = [], []
    base = lambda k: re.sub(r"-(osaka|kyoto|hyogo|nara|shiga|wakayama|tokyo|kanagawa|saitama|chiba|ibaraki|tochigi|gunma|muryo)$", "", k)
    for k in sorted(set(ks) | set(kt)):
        b = base(k)
        if b != k:
            continue  # 府県ごとのページは親と同じ一覧なので親だけ見る
        a, t = ks.get(k), kt.get(k)
        g = GOAL.get(b)
        if b in SEASON and now.month not in SEASON[b]:
            g = None
        rows.append(f"| {k} | {a if a is not None else '—'} | {t if t is not None else '—'} | {g or ''} |")
        for side, v in (("関西", a), ("関東", t)):
            if v is None:
                continue
            if g and v < g:
                warn.append(f"!! 少ない：{side} {k} {v}件（目標{g}）")
            pv = ((prev or {}).get("kansai" if side == "関西" else "kanto") or {}).get(k)
            if pv and v < pv * 0.8:
                warn.append(f"!! へった：{side} {k} {pv}→{v}件")
        if a and t and min(a, t) < max(a, t) / 2:
            warn.append(f"!! 関東と関西がちがう：{k} 関西{a}・関東{t}（少ない方を足す）")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(hist, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    md = [f"# 中身の数（{now.strftime('%m/%d %H:%M')}）", "",
          "朝の回で !! を全部その回に直す（足す・取り込む・関東と関西をそろえる）。目標は kazu.py の GOAL。", ""]
    md += (warn or ["!! なし"]) + ["", "| ページ | 関西 | 関東 | 目標 |", "|---|---|---|---|"] + rows
    open(os.path.join(R, "stats", "kazu.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(warn) or "kazu: !! なし")


if __name__ == "__main__":
    main()
