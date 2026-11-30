#!/usr/bin/env python3
"""光の仕上げ（自然版）：絵にある灯りだけから にじみ・光の筋・玉ボケを作る。
usage: hikari.py in.(jpg|mp4) out.(jpg|mp4) [bok_strength]
"""
import sys, subprocess, numpy as np, cv2

def star_kernel(L=31, ang=(45, 135)):
    k = np.zeros((2 * L + 1, 2 * L + 1), np.float32)
    for a in ang:
        t = np.deg2rad(a)
        for r in np.arange(-L, L + 0.5, 0.5):
            x = int(round(L + r * np.cos(t))); y = int(round(L + r * np.sin(t)))
            k[y, x] = max(k[y, x], np.exp(-abs(r) / (L * 0.28)))
    k[L, L] = 0
    return k / k.sum() * 6.0

SK = None
DISC = None

def proc(img, t, bokS):
    global SK, DISC
    f = img.astype(np.float32) / 255.0
    h, w = f.shape[:2]
    s = w / 1080.0
    if SK is None:
        SK = star_kernel(int(34 * s))
        r = int(20 * s); d = np.zeros((2 * r + 1, 2 * r + 1), np.float32)
        cv2.circle(d, (r, r), r, 1.0, -1, cv2.LINE_AA); DISC = d / d.sum()
    L = f.max(axis=2)
    # 1) にじみ：明るい所だけ・黒は締めたまま
    hi = np.clip((L - 0.62) / 0.38, 0, 1) ** 2
    src = f * hi[..., None]
    bloom = cv2.GaussianBlur(src, (0, 0), 7 * s) * 0.45 + cv2.GaussianBlur(src, (0, 0), 28 * s) * 0.30
    # 2) 光の筋：小さな点の灯りだけ（大きな明るい面からは出さない）
    th = L - cv2.GaussianBlur(L, (0, 0), 5 * s)
    pt = np.clip((th - 0.10) / 0.20, 0, 1) * np.clip((L - 0.82) / 0.18, 0, 1)
    pt = cv2.GaussianBlur(pt, (0, 0), 1.0)
    col = cv2.GaussianBlur(f, (0, 0), 2 * s)
    star = cv2.filter2D(col * pt[..., None], -1, SK) * 0.55
    # 3) 玉ボケ：絵の灯りを手前でぼけた灯りとして少しだけ（色は絵の灯りのまま・ふちは柔らかく）
    bok = 0
    if bokS > 0:
        sm = cv2.resize(f * np.clip((L - 0.7) / 0.3, 0, 1)[..., None], (w // 4, h // 4), interpolation=cv2.INTER_AREA)
        sc = 1.35 + 0.03 * np.sin(t * 0.25)
        M = cv2.getRotationMatrix2D((w / 8, h / 8 * 1.1), 0, sc)
        M[0, 2] += -0.02 * w / 4 * t / 10
        sm = cv2.warpAffine(sm, M, (w // 4, h // 4))
        sm = cv2.resize(sm, (w, h), interpolation=cv2.INTER_LINEAR)
        bok = cv2.filter2D(sm, -1, DISC)
        bok = cv2.GaussianBlur(bok, (0, 0), 2 * s) * (0.9 * bokS)
        # 上の空や字の場所には出さない：画面の端と下寄りだけ
        yy = np.linspace(0, 1, h)[:, None]; xx = np.linspace(0, 1, w)[None, :]
        edge = np.clip((np.abs(xx - 0.5) - 0.18) / 0.25, 0, 1) * np.clip((yy - 0.15) / 0.3, 0, 1)
        bok = bok * edge[..., None]
    add = bloom + star + bok
    out = 1 - (1 - f) * (1 - np.clip(add, 0, 1))
    return np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)

def main():
    a, b = sys.argv[1], sys.argv[2]
    bokS = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    if a.lower().endswith(('.jpg', '.png')):
        im = cv2.imread(a)
        if im.shape[1] != 1080:
            im = cv2.resize(im, (1080, int(im.shape[0] * 1080 / im.shape[1])), interpolation=cv2.INTER_AREA)
        cv2.imwrite(b, proc(im, 3.0, bokS)); return
    cap = cv2.VideoCapture(a)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', b], stdin=subprocess.PIPE)
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        p.stdin.write(proc(fr, i / fps, bokS).tobytes()); i += 1
    p.stdin.close(); p.wait()

main()
