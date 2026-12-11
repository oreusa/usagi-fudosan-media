# hikari_ugoki.py <絵.png> <秒> <出力.mp4> [seed]
# 横長（1920×1080）: HU_W=1920 HU_H=1080 python3 hikari_ugoki.py ...
# 止め絵を「動いて見える」1カットにする：灯り（明るい点）だけが波のように明るくなり、1粒ずつまたたく。
# カメラはゆっくり寄る（ずっと同じ速さで、急に止まらない）。絵の形は変えない（灯り以外はそのまま）。
import sys, subprocess, numpy as np, cv2, math
src, dur, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 7
import os
W, H, FPS = int(os.environ.get("HU_W", 1080)), int(os.environ.get("HU_H", 1920)), 30  # 横長は HU_W=1920 HU_H=1080
img = cv2.imread(src, cv2.IMREAD_COLOR)
img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LANCZOS4) if img.shape[:2] != (H, W) else img
# 余白を持たせて大きめに（寄っても端が出ないように）
S = 1.12
big = cv2.resize(img, (int(W * S), int(H * S)), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255
bh, bw = big.shape[:2]
lum = cv2.cvtColor((big * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
hsv = cv2.cvtColor((big * 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
# 灯り＝まわりより明るい所（空の明るさで灯りにしない）
loc = lum - cv2.GaussianBlur(lum, (0, 0), 9)
M = np.clip((lum - 0.42) / 0.4, 0, 1) * np.clip(loc / 0.10 + 0.35, 0, 1)
M = cv2.GaussianBlur(M, (0, 0), 1.2)
rg = np.random.default_rng(seed)
HUE = float(os.environ.get('HU_HUE', 0))
CM = cv2.GaussianBlur(np.clip((hsv[..., 1] / 255 - 0.25) / 0.3, 0, 1) * np.clip((lum - 0.3) / 0.3, 0, 1), (0, 0), 3)
# 1粒ずつのまたたき（電球くらいの大きさの粒）
ph = cv2.resize(rg.random((bh // 5, bw // 5)).astype(np.float32), (bw, bh), interpolation=cv2.INTER_NEAREST) * 2 * math.pi
sp = cv2.resize((1.5 + 2.5 * rg.random((bh // 5, bw // 5))).astype(np.float32), (bw, bh), interpolation=cv2.INTER_NEAREST)
yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
ang = rg.uniform(0.3, 1.2)
proj = (xx * math.cos(ang) + yy * math.sin(ang)) / 520.0  # 波の幅（約半画面）
glow_src = cv2.GaussianBlur(big * M[..., None], (0, 0), 14)
n = int(round(dur * FPS))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
cx0, cy0 = rg.uniform(-0.25, 0.25), rg.uniform(-0.15, 0.1)
for i in range(n):
    t = i / FPS
    wave = 0.5 + 0.5 * np.sin(2 * math.pi * (0.32 * t - proj))
    tw = 0.5 + 0.5 * np.sin(sp * t + ph)
    gain = 1 + M * (0.55 * (wave - 0.45) + 0.30 * (tw - 0.5))
    f = big * gain[..., None] + glow_src * (0.35 + 0.55 * wave[..., None])
    if HUE:  # 壁に映る映像の色がゆっくり流れて替わる（色のついた明るい所だけ）
        h = hsv.copy(); sh = HUE * np.sin(2 * math.pi * (0.11 * t - proj * 0.6)) + HUE * 0.6 * math.sin(2 * math.pi * t / dur)
        h[..., 0] = (h[..., 0] + sh * CM) % 180
        alt = cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32) / 255
        f = f + (alt - big) * CM[..., None] * gain[..., None]
    # 寄り：1.0→1.08 を同じ速さで（止まらない）
    k = t / dur
    zz = 1.03 + 0.08 * k
    if os.environ.get('HU_Z') == '0': zz = 1.0  # 12/10 owner「変に拡大」→ 寄らない
    cw, ch = bw / zz, bh / zz
    mx, my = (bw - cw) / 2, (bh - ch) / 2
    x0 = mx + cx0 * mx * k; y0 = my + cy0 * my * k
    M2 = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    fr = cv2.warpAffine(np.clip(f, 0, 1), M2, (W, H), flags=cv2.INTER_LINEAR)
    p.stdin.write((fr * 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
print('ok', out, n)
