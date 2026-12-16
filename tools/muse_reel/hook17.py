# hook17.py out.png "1行目" "2行目" : 12/17〜 新しい形の「つかみの字」（0秒から山場のカットの上に大きく出す）。
# 1080x1920 の透明 PNG。字の後ろに薄い黒のぼかし帯を敷き、明るい景色の上でも読めるようにする。
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = 'tools/reel-mv/mincho.ttf'; W, H = 1080, 1920
out, lines = sys.argv[1], sys.argv[2:]
sizes = [96, 116][:len(lines)] if len(lines) == 2 else [88] * len(lines)
fonts = [ImageFont.truetype(F, s) for s in sizes]
gap = 26; hs = [f.getbbox(t)[3] - f.getbbox(t)[1] for f, t in zip(fonts, lines)]
tot = sum(hs) + gap * (len(lines) - 1); import os
y0 = int(H * float(os.environ.get('HOOK_Y', '0.40')) - tot / 2)
band = Image.new('L', (W, H), 0); d = ImageDraw.Draw(band)
d.rectangle([0, y0 - 70, W, y0 + tot + 70], fill=150)
band = band.filter(ImageFilter.GaussianBlur(60))
img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); img.putalpha(band)
txt = Image.new('RGBA', (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(txt)
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
y = y0
for i, (t, s) in enumerate(zip(lines, sizes)):
    f = ImageFont.truetype(F, s)
    while f.getlength(t) > W - 90: s -= 4; f = ImageFont.truetype(F, s)
    bb = f.getbbox(t); x = (W - f.getlength(t)) / 2
    col = (255, 255, 255, 255) if i < len(lines) - 1 else (255, 226, 150, 255)  # 2行目（期限など）は金色
    sd.text((x, y - bb[1] + 6), t, font=f, fill=(0, 0, 0, 230))
    td.text((x, y - bb[1]), t, font=f, fill=col, stroke_width=3, stroke_fill=(0, 0, 0, 200))
    y += (bb[3] - bb[1]) + gap
sh = sh.filter(ImageFilter.GaussianBlur(10))
img = Image.alpha_composite(img, sh); img = Image.alpha_composite(img, txt)
img.save(out)
print('ok', out)
