# リールの字（12/28 owner「字体とかオシャレにって言わなかった？」→ 12/9 の決まりに戻す：ふちなし・やわらかい影・Zen Kaku＋Jost）
# 黒いふち・黒い帯は使わない。読みやすさは「やわらかい影」と「下の薄い暗がり（グラデーション）」で出す。
import os, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = f'{R}/links/assets'
ZK = f'{A}/ZenKakuGothicNew-Regular.ttf'  # 12/28 16:22 owner「字ふといのやめろ」→ 細い字だけ（Black・Bold は使わない）
ZB = f'{A}/ZenKakuGothicNew-Regular.ttf'
ZM = f'{A}/ZenKakuGothicNew-Light.ttf'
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
        f = font(JO, int(fz * 1.08), 330) if lat else font(zf, fz)
        w += f.getlength(t) + track * len(t)
    return w

def draw_line(d, x, y, s, fz, zf, fill, track=0):
    for t, lat in runs(s):
        f = font(JO, int(fz * 1.08), 330) if lat else font(zf, fz)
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

LX = 84  # 左そろえ（雑誌の見出しの形）

def lgrad(amax, y0, y1):  # 左下から薄く暗く（字の側だけ）
    import math
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); col = Image.new('L', (1, H), 0)
    for y in range(max(0, y0), min(H, y1)):
        t = (y - y0) / max(1, y1 - y0); col.putpixel((0, y), int(amax * math.sin(math.pi * t) ** 1.5))
    row = Image.new('L', (W, 1)); [row.putpixel((x, 0), int(255 * max(0.35, 1 - x / W * 0.9))) for x in range(W)]
    m = Image.composite(col.resize((W, H)), Image.new('L', (W, H), 0), row.resize((W, H)))
    from PIL import ImageChops
    g.putalpha(ImageChops.multiply(col.resize((W, H)), row.resize((W, H)))); return g

def hook(lines, sub, kicker, path, idx=None):
    t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    y = 230
    kicker = None  # 12/28 16:23 owner「よくわからんサポート情報だすのやめろ」→ 英字の見出し・番号・INFORMATION は出さない
    if kicker:
        k = kicker.upper(); fz = 30
        d.line([(LX, y + 18), (LX + 46, y + 18)], fill=GOLD, width=3)
        draw_line(d, LX + 64, y, k, fz, ZM, GOLD, 8); y += 70
    for s in lines:
        fz = fit(s, 146, ZK, W - LX - 60, 1)
        draw_line(d, LX - 6, y, s, fz, ZK, (255, 255, 255, 255), 1); y += int(fz * 1.18)
    if sub:
        y += 14; fz = fit(sub, 52, ZB, W - LX - 60, 4)
        d.rectangle([(LX, y + 6), (LX + 6, y + fz + 4)], fill=GOLD)
        draw_line(d, LX + 26, y, sub, fz, ZB, (255, 255, 255, 245), 4)
    top = lgrad(120, -700, 1150); top.alpha_composite(soft(t, 18, 200)); top.save(path)

def cap(s, path, idx=None):
    t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    y = 1290
    idx = None  # 番号は出さない（owner 12/28）
    if idx:
        draw_line(d, LX, y, idx, 30, ZM, GOLD, 6); d.line([(LX + 70, y + 18), (LX + 150, y + 18)], fill=GOLD, width=2); y += 58
    fz = fit(s, 80, ZB, W - LX - 60, 3)
    draw_line(d, LX, y, s, fz, ZB, (255, 255, 255, 255), 3)
    g = lgrad(150, 1000, 1640); g.alpha_composite(soft(t, 12, 210)); g.save(path)

def guide(top_s, L, path):
    t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    y = 1000
    fz = fit(top_s, 64, ZK, W - LX - 60, 2)
    draw_line(d, LX, y, top_s, fz, ZK, (255, 255, 255, 255), 2); y += fz + 34
    for s in L:
        d.ellipse([(LX + 2, y + 22), (LX + 12, y + 32)], fill=GOLD)
        fz = fit(s, 50, ZM, W - LX - 90, 2)
        draw_line(d, LX + 34, y, s, fz, ZM, (255, 255, 255, 250), 2); y += 84
    g = lgrad(210, 720, 1760); g.alpha_composite(soft(t, 12, 210)); g.save(path)
