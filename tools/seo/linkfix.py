#!/usr/bin/env python3
"""切れた公式リンク（404）を差し替える。12/11 月：リンクの確かめ（stats/linkcheck.md）は毎日「開けない」を出していたが、直す機械が無く
404 の「公式ページを見る」が本番に残っていた（12/10 は26本）。
決まり：tools/link-fix.json の fix（元→新しい。夜の【夜 リンク直し】で月が足す）があればそれ。無ければ、linkcheck.md に 404 と出た URL は
その公式サイトのトップ（https://ドメイン/）へ。開かないボタンより、公式サイトのトップの方が役に立つ。
使い方: python3 tools/seo/linkfix.py links   （katachi.py の最後が呼ぶ＝公開の回ごと・何度回しても同じ）"""
import json, os, re, sys, html
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def table():
    fix = {}
    try:
        for l in open(os.path.join(R, "stats/linkcheck.md"), encoding="utf-8"):
            m = re.match(r"- ✗ .*）404 (https?://\S+)", l)
            if m:
                u = m.group(1); r = re.match(r"https?://[^/]+/", u)
                if r and r.group(0) != u: fix[u] = r.group(0)
    except Exception: pass
    try: fix.update(json.load(open(os.path.join(R, "tools/link-fix.json"), encoding="utf-8")).get("fix", {}))
    except Exception: pass
    # 12/16 うちのページ（townnote.app・*.pages.dev）を「切れたリンク」として外のURLに替えない（canonical まで外のサイトになり検索から落ちていた）
    return {a: b for a, b in fix.items() if b and not re.search(r"townnote\.app|\.pages\.dev", a)}


def main(root):
    fix = table(); n = 0
    if not fix: print("linkfix 0"); return
    pairs = []
    for a, b in fix.items():
        ea, eb = html.escape(a), html.escape(b)
        ja, jb = json.dumps(a)[1:-1], json.dumps(b)[1:-1]
        pairs += [(f'href="{ea}"', f'href="{eb}"'), (f'href=\\"{ea}\\"', f'href=\\"{eb}\\"'), (f'"u":"{ja}"', f'"u":"{jb}"'), (f'"u": "{ja}"', f'"u": "{jb}"'), (f'"url":"{ja}"', f'"url":"{jb}"')]
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith(".html"): continue
            p = os.path.join(dp, f); s0 = open(p, encoding="utf-8", errors="ignore").read(); s = s0
            if not any(a in s or html.escape(a) in s for a in fix): continue
            for x, y in pairs: s = s.replace(x, y)
            if s != s0: open(p, "w", encoding="utf-8").write(s); n += 1
    print(f"linkfix 切れた公式リンクを差し替えた {n}ページ（表 {len(fix)}本）")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "links"))
