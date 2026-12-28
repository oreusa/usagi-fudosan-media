# リールの字（12/28 owner「字体とかオシャレにって言わなかった？」→ 12/9 の決まりに戻す：ふちなし・やわらかい影・Zen Kaku＋Jost）
# 黒いふち・黒い帯は使わない。読みやすさは「やわらかい影」と「下の薄い暗がり（グラデーション）」で出す。
import os, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = f'{R}/links/assets'
ZK = f'{A}/ZenKakuGothicNew-Black.ttf'
ZB = f'{A}/ZenKakuGothicNew-Bold.ttf'
ZM = f'{A}/ZenKakuGothicNew-Medium.ttf'
JO = f'{A}/Jost-VF.ttf'
GOLD = (246, 221, 170, 255)
W, H = 1080, 1920

def font(p, s, wt=None):
    f = ImageFont.truetype(p, s)
    if wt and p == JO:
        try: f.set_variation_by_axes([wt])
        except Exception: pass
    return f

def runs(s):  # 数字・英字は Jost、ほかは Zen
    return [(m.group(0), bool(re.match(r'[0-9A-Za-z:.,/\-〜~%+ ]', m.group(0)[0]) and re.match(r'[0-9A-Za-z]', m.group(0).strip()[:1] or 'x')))
            for m in re.finditer(r'[0-9A-Za-z:.,/\-+%]+(?: [0-9A-Za-z:.,/\-+%]+)*|[^0-9A-Za-z:.,/\-+%]+', s)]

def width(s, fz, zf, track=0):
    w = 0
    for t, lat in runs(s):
        f = font(JO, int(fz * 1.08), 560) if lat else font(zf, fz)
        w += f.getlength(t) + track * len(t)
    return w

def draw_line(d, x, y, s, fz, zf, fill, track=0):
    for t, lat in runs(s):
        f = font(JO, int(fz * 1.08), 560) if lat else font(zf, fz)
        yy = y - int(fz * 0.06) if lat else y
        for ch in t:
            d.text((x, yy), ch, font=f, fill=fill); x += f.getlength(ch) + track
    return x

def fit(s, fz, zf, maxw, track=0):
    while width(s, fz, zf, track) > maxw: fz -= 2
    return fz

def soft(im_txt, r=16, a=150, off=(0, 6)):
    # 字の形からやわらかい影を作り、字の下に敷く
    al = im_txt.split()[3].filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, v * a // 255))
    sh = Image.new('RGBA', im_txt.size, (0, 0, 0, 0)); sh.putalpha(al)
    base = Image.new('RGBA', im_txt.size, (0, 0, 0, 0)); base.alpha_composite(sh, off)
    near = im_txt.split()[3].filter(ImageFilter.GaussianBlur(3)).point(lambda v: v * 90 // 255)
    sh2 = Image.new('RGBA', im_txt.size, (0, 0, 0, 0)); sh2.putalpha(near); base.alpha_composite(sh2, (0, 2))
    base.alpha_composite(im_txt); return base

def grad(y0, y1, amax):  # 字のうしろだけ薄く暗く（上下ともなめらかに消える帯・切れ目なし）
    import math
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); col = Image.new('L', (1, H), 0)
    for y in range(max(0, y0), min(H, y1)):
        t = (y - y0) / max(1, y1 - y0); col.putpixel((0, y), int(amax * math.sin(math.pi * t) ** 1.6))
    g.putalpha(col.resize((W, H))); return g

def hook(lines, sub, kicker, path):
    t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    y = 250
    if kicker:
        k = kicker.upper(); fz = 34; tw = width(k, fz, ZM, 9)
        draw_line(d, (W - tw) / 2, y, k, fz, ZM, GOLD, 9); y += 74
    for s in lines:
        fz = fit(s, 150, ZK, 960, 2); tw = width(s, fz, ZK, 2)
        draw_line(d, (W - tw) / 2, y, s, fz, ZK, (255, 255, 255, 255), 2); y += int(fz * 1.22)
    if sub:
        y += 18; d.line([((W - 90) / 2, y), ((W + 90) / 2, y)], fill=GOLD, width=3); y += 30
        fz = fit(sub, 56, ZB, 940, 3); tw = width(sub, fz, ZB, 3)
        draw_line(d, (W - tw) / 2, y, sub, fz, ZB, (255, 255, 255, 245), 3)
    out = grad(0, 1, 0); top = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    col = Image.new('L', (1, H), 0)
    for yy in range(0, 900): col.putpixel((0, yy), int(95 * (1 - yy / 900) ** 1.3))
    top.putalpha(col.resize((W, H)))
    top.alpha_composite(soft(t, 20, 170)); top.save(path)

def cap(s, path):
    t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    fz = fit(s, 84, ZB, 940, 3); tw = width(s, fz, ZB, 3)
    draw_line(d, (W - tw) / 2, 1290, s, fz, ZB, (255, 255, 255, 255), 3)
    g = grad(1020, 1640, 125); g.alpha_composite(soft(t, 14, 170)); g.save(path)

def guide(top_s, L, path):
    t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    fz = fit(top_s, 64, ZK, 940, 2); tw = width(top_s, fz, ZK, 2)
    draw_line(d, (W - tw) / 2, 1030, top_s, fz, ZK, (255, 255, 255, 255), 2)
    d.line([((W - 120) / 2, 1130), ((W + 120) / 2, 1130)], fill=GOLD, width=3)
    for k, s in enumerate(L):
        fz = fit(s, 54, ZM, 940, 2); tw = width(s, fz, ZM, 2)
        draw_line(d, (W - tw) / 2, 1168 + k * 92, s, fz, ZM, (255, 255, 255, 250), 2)
    g = grad(760, 1720, 180); g.alpha_composite(soft(t, 14, 170)); g.save(path)
