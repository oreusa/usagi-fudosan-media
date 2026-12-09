"""12/2 一覧の小さな枠用に写真の小さい版を作る（assets/ph/m/、幅720・画質78）。無い物だけ作る。
12/9 おでかけの輪（丸い小さな写真）用に、もっと小さい版 assets/ph/s/（短い辺240・画質72）も作る（輪の写真が1枚100KB→約10KBで、スマホが軽くなる）。
使い方: python3 tools/shin/ph_small.py links/assets/ph   （関東は site/assets/ph）"""
import os, sys
from PIL import Image
d = sys.argv[1] if len(sys.argv) > 1 else 'links/assets/ph'
SIZES = (('m', 'w', 720, 78), ('s', 'short', 240, 72))
for sub, mode, px, q_ in SIZES:
    o = os.path.join(d, sub); os.makedirs(o, exist_ok=True); n = 0
    for f in sorted(os.listdir(d)):
        p = os.path.join(d, f)
        if not os.path.isfile(p) or not f.lower().endswith(('.webp', '.jpg', '.jpeg', '.png')): continue
        q = os.path.join(o, f)
        if os.path.exists(q) and os.path.getmtime(q) >= os.path.getmtime(p): continue
        im = Image.open(p); im.load()
        if mode == 'w':
            if im.width > px: im = im.resize((px, round(im.height * px / im.width)), Image.LANCZOS)
        else:
            k = px / min(im.width, im.height)
            if k < 1: im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        im.save(q, 'WEBP', quality=q_, method=6) if f.lower().endswith('.webp') else im.convert('RGB').save(q, quality=min(84, q_ + 6), optimize=True)
        n += 1
    # 元が消えた小さい版は消す
    for f in os.listdir(o):
        if not os.path.exists(os.path.join(d, f)): os.remove(os.path.join(o, f))
    print('small', sub, n)
