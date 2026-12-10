#!/usr/bin/env python3
"""ページの分野の表 kbn.json → sora.js・shin.js・skin.js の頭の1行（var TNK=…）を書き直す。12/11 月
使い方: python3 tools/shin/kbn.py [jsのフォルダ…]（無ければ links/shin）   --check でずれを見るだけ（ずれたら exit 1）"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, "kbn.json"), encoding="utf-8"))
line = "var TNK={" + ",".join('%s:new RegExp("^/(%s)")' % (k, "|".join(d[k]).replace("\\", "\\\\")) for k in ("ka", "od", "ie")) + "};/*KBN 自動：kbn.json から。手で直さない*/\n"
chk = "--check" in sys.argv; dirs = [a for a in sys.argv[1:] if not a.startswith("--")] or [os.path.join(H, "..", "..", "links", "shin")]
bad = 0
for dr in dirs:
    for f in ("sora.js", "shin.js", "skin.js"):
        p = os.path.join(dr, f)
        if not os.path.exists(p): continue
        s = open(p, encoding="utf-8").read()
        m = re.search(r"^var TNK=.*/\*KBN[^\n]*\n", s, re.M)
        n = (s[:m.start()] + line + s[m.end():]) if m else line + s
        if n != s:
            bad += 1
            if chk: print("!! 分野の表がずれている:", p)
            else: open(p, "w", encoding="utf-8").write(n); print("書いた", p)
sys.exit(1 if chk and bad else 0)
