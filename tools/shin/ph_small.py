"""12/2 一覧の小さな枠用に写真の小さい版を作る（assets/ph/m/、幅720・画質78）。無い物だけ作る。
使い方: python3 tools/shin/ph_small.py links/assets/ph   （関東は site/assets/ph）"""
import os, sys
from PIL import Image
d = sys.argv[1] if len(sys.argv) > 1 else 'links/assets/ph'
o = os.path.join(d, 'm'); os.makedirs(o, exist_ok=True); n = 0
for f in sorted(os.listdir(d)):
    p = os.path.join(d, f)
    if not os.path.isfile(p) or not f.lower().endswith(('.webp', '.jpg', '.jpeg', '.png')): continue
    q = os.path.join(o, f)
    if os.path.exists(q) and os.path.getmtime(q) >= os.path.getmtime(p): continue
    im = Image.open(p); im.load()
    if im.width > 720: im = im.resize((720, round(im.height * 720 / im.width)), Image.LANCZOS)
    im.save(q, 'WEBP', quality=78, method=6) if f.lower().endswith('.webp') else im.convert('RGB').save(q, quality=84, optimize=True)
    n += 1
# 元が消えた小さい版は消す
for f in os.listdir(o):
    if not os.path.exists(os.path.join(d, f)): os.remove(os.path.join(o, f))
print('small', n)
