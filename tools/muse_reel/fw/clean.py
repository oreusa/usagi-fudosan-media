# clean.py name hz x0 x1 y0 [keep_x0 keep_x1] : remove baked fireworks/drones from the sky above horizon hz (1080x1920 coords)
import cv2, numpy as np, sys
n = sys.argv[1]; hz, x0, x1, y0 = map(int, sys.argv[2:6]); keep = list(map(int, sys.argv[6:8])) if len(sys.argv) > 7 else None
im = cv2.imread(f'/tmp/h19/m/{n}.png'); h, w = im.shape[:2]; s = w / 1080
HZ, X0, X1, Y0 = int(hz * s), int(x0 * s), int(x1 * s), int(y0 * s)
f = im.astype(np.float32)
v = f.max(2)
# per-row sky level from the darkest 40% in the row
rowlev = np.percentile(v, 35, axis=1)[:, None]
m = (v > rowlev + 22).astype(np.uint8)
reg = np.zeros_like(m); reg[Y0:HZ, X0:X1] = 1
if keep: reg[:, int(keep[0] * s):int(keep[1] * s)] = 0
m = m * reg
m = cv2.dilate(m, np.ones((15, 15), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8)); m = cv2.dilate(m, np.ones((21, 21), np.uint8)) * reg
# 空はなめらかな色の坂＝空の見えている所に2次元の3次式を当てはめて穴を埋める
sm = 4; fs = cv2.resize(f, (w // sm, h // sm), interpolation=cv2.INTER_AREA); ms = cv2.resize(m, (w // sm, h // sm), interpolation=cv2.INTER_NEAREST)
vs = fs.max(2); rl = np.percentile(vs, 35, axis=1)[:, None]
ok = (ms == 0) & (vs < rl + 14); ok[(HZ - int(40 * s)) // sm:] = False; ok[:max(Y0 - int(200 * s), 0) // sm] &= True
yy, xx = np.nonzero(ok); X = xx / (w / sm); Y = yy / (h / sm)
def basis(X, Y): return np.stack([X ** i * Y ** j for i in range(4) for j in range(4 - i)], 1)
A = basis(X, Y); fill = np.zeros_like(f)
gy, gx = np.mgrid[0:h, 0:w]; B = basis((gx / w).ravel(), (gy / h).ravel())
for c in range(3):
    co, *_ = np.linalg.lstsq(A, fs[yy, xx, c], rcond=None); fill[..., c] = (B @ co).reshape(h, w)
rng = np.random.default_rng(1); fill += rng.normal(0, 1.6, fill.shape).astype(np.float32)
a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 6)[..., None]
out = f * (1 - a) + fill * a
cv2.imwrite(f'/tmp/h19/m/{n}c.png', np.clip(out, 0, 255).astype(np.uint8)); print(n, round(m.mean(), 3))
