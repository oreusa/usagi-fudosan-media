# mapping.py r k : 塔に光の映像を投影（プロジェクションマッピング）する。s0k.mp4（b18 の奥行きの動き）→ f0k.mp4
# 塔の形はコマごとに切り抜く（白く照らされた塔＝明るく色の少ない所・設定の箱の中の一番大きなかたまり）。
# 手前の人や枝は暗いので自然に塔の前に残る。映像は塔の明るさ（陰影）に掛けるので、凹凸に沿って見える。
# 模様：rain（虹の帯が下→上）・gold（金の朝日が顔から広がる）・dots（光の粒が上へ流れる）・r70（赤と白の輪＝1970）・b25（青の波紋と光の網＝2025）・sweep（白い光の帯がなでる）
# 地面と空に色がこぼれる。設定 H/fw/map.json の "r-0k": {"box":[x0,y0,x1,y1], "seq":[[t,"rain"],[t,"gold"]...], "face":[x,y], "thr":150, "ground":y}
import os, sys, json, math, subprocess as sp, numpy as np, cv2
W, Hh, FPS = 1080, 1920, 30
WD = os.environ.get('H', '/tmp/h20')
r, k = sys.argv[1], int(sys.argv[2])
C = json.load(open(f'{WD}/fw/map.json'))[f'{r}-{k:02d}']
base = f'{WD}/{r}/p/s{k:02d}.mp4'; out = f'{WD}/{r}/p/f{k:02d}.mp4'
N = int(round(float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', base])) * FPS))
x0, y0, x1, y1 = C['box']; THR = C.get('thr', 150); SAT = C.get('sat', 70)
seq = C['seq']; XF = C.get('xf', 0.8)  # 模様の切り替え（秒）
rng = np.random.default_rng(k * 13 + 5)
yy = np.arange(Hh, dtype=np.float32)[:, None] * np.ones((1, W), np.float32); xx = np.ones((Hh, 1), np.float32) * np.arange(W, dtype=np.float32)[None]
# 光の粒（dots）
NP = 900; P = np.stack([rng.random(NP), rng.random(NP)], 1).astype(np.float32); Pv = (0.08 + 0.12 * rng.random(NP)).astype(np.float32); Pc = rng.random(NP).astype(np.float32)
def hsv(h, s, v):
    h = (h % 1.0) * 6; i = np.floor(h); f = h - i; p = v * (1 - s); q = v * (1 - s * f); t = v * (1 - s * (1 - f)); i = i.astype(int) % 6
    r_ = np.choose(i, [v, q, p, p, t, v]); g = np.choose(i, [t, v, v, q, p, p]); b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([b, g, r_], -1)  # BGR
def pattern(name, t, u, v, fx, fy, sc):
    # u,v = 箱の中の位置 0..1（v=0 が上）。返り値 BGR 0..1.6
    if name == 'rain':
        h = (1 - v) * 1.2 - t * 0.35 + 0.08 * np.sin(u * 6.28)
        band = 0.55 + 0.45 * np.sin(((1 - v) * 9 - t * 3.2) * 1.0)
        return hsv(h, np.full_like(u, 0.85), band * 1.25)
    if name == 'gold':
        d = np.sqrt(((xx - fx) / sc) ** 2 + ((yy - fy) / sc) ** 2); a = np.arctan2(yy - fy, xx - fx)
        wave_ = 0.5 + 0.5 * np.cos(d * 9 - t * 4.5); rays = 0.65 + 0.35 * np.cos(a * 14 + t * 0.6)
        g = np.clip(1.25 - d * 0.55, 0.25, 1.25) * (0.55 + 0.45 * wave_) * rays
        return np.stack([g * 0.25, g * 0.72, g * 1.15], -1)
    if name == 'r70':
        d = np.sqrt(((xx - fx) / sc) ** 2 + ((yy - fy) / sc) ** 2)
        ring = (np.sin(d * 14 - t * 5.0) > 0.2).astype(np.float32); ring = cv2.GaussianBlur(ring, (0, 0), 2.5)
        red = np.stack([0.12 + 0 * d, 0.10 + 0 * d, 1.15 + 0 * d], -1); wht = np.stack([1.1 + 0 * d, 1.05 + 0 * d, 1.0 + 0 * d], -1)
        return red * (1 - ring[..., None]) + wht * ring[..., None]
    if name == 'b25':
        cell = 0.5 + 0.5 * np.sin(u * 22 + np.sin(v * 9 + t * 1.3) * 2) * np.sin(v * 30 - t * 2.4)
        net = np.clip((cell - 0.78) * 5, 0, 1)
        base_ = np.stack([0.95 + 0 * u, 0.45 + 0 * u, 0.12 + 0 * u], -1) * (0.55 + 0.25 * np.sin(v * 7 - t * 1.8))[..., None]
        return base_ + net[..., None] * np.array([1.0, 0.95, 0.85], np.float32)
    if name == 'sweep':
        s = np.exp(-((u + (1 - v) * 0.6 - ((t * 0.45) % 2.2) + 0.4) ** 2) / 0.012)
        bg = hsv(0.62 + 0.1 * v, np.full_like(u, 0.7), np.full_like(u, 0.55))
        return bg + s[..., None] * np.array([1.0, 1.0, 1.0], np.float32) * 1.1
    if name == 'dots':
        bg = hsv(0.68 - 0.1 * v, np.full_like(u, 0.8), np.full_like(u, 0.35))
        L = np.zeros((Hh // 2, W // 2), np.float32); Lc = np.zeros((Hh // 2, W // 2, 3), np.float32)
        py = (P[:, 1] - t * Pv) % 1.0; px = P[:, 0] + 0.02 * np.sin(t * 2 + Pc * 20)
        X = ((x0 + px * (x1 - x0)) / 2).astype(int); Y = ((y0 + py * (y1 - y0)) / 2).astype(int)
        for i in range(NP):
            c = hsv(np.array([0.08 + 0.5 * Pc[i]]), np.array([0.5]), np.array([1.0]))[0]
            cv2.circle(Lc, (int(X[i]), int(Y[i])), 3, tuple(float(q) for q in c), -1, cv2.LINE_AA)
        Lc = cv2.resize(cv2.GaussianBlur(Lc, (0, 0), 1.2) * 1.8, (W, Hh))
        return bg + Lc
    return np.ones((Hh, W, 3), np.float32)
def at(t):
    # その時の模様（切り替えは XF 秒で混ぜる）
    cur = seq[0][1]; prev = None; f = 1.0
    for i, (ts, nm) in enumerate(seq):
        if t >= ts: prev = seq[i - 1][1] if i > 0 else None; cur = nm; f = min((t - ts) / XF, 1.0) if i > 0 else 1.0
    return prev, cur, f
dec = sp.Popen(['ffmpeg', '-v', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE)
enc = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{Hh}', '-r', str(FPS), '-i', '-',
                '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=sp.PIPE)
fx0, fy0 = C.get('face', [(x0 + x1) / 2, y0 + (y1 - y0) * 0.25]); sc = (x1 - x0) / 2
GY = C.get('ground', y1); events = []; last = None
for fi in range(N):
    raw = dec.stdout.read(W * Hh * 3)
    if len(raw) < W * Hh * 3: break
    fr = np.frombuffer(raw, np.uint8).reshape(Hh, W, 3)
    t = fi / FPS
    # 塔の切り抜き：明るく色の少ない所・箱の中・一番大きなかたまり
    hs = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
    m = ((hs[..., 2] > THR) & (hs[..., 1] < SAT)).astype(np.uint8)
    box = np.zeros_like(m); box[y0:y1, x0:x1] = 1; m &= box
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 1:
        big = 1 + np.argsort(st[1:, cv2.CC_STAT_AREA])[::-1]
        keep = [b for b in big[:4] if st[b, cv2.CC_STAT_AREA] > st[big[0], cv2.CC_STAT_AREA] * 0.08]
        m = np.isin(lab, keep).astype(np.uint8)
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.6)
    ys, xs = np.nonzero(m > 0.5)
    if len(xs) > 50:  # 塔の外枠（模様は塔に貼りつく）
        bx0, bx1, by0, by1 = np.percentile(xs, 1), np.percentile(xs, 99), np.percentile(ys, 0.5), np.percentile(ys, 99.5)
        fx = bx0 + (fx0 - x0) / (x1 - x0) * (bx1 - bx0); fy = by0 + (fy0 - y0) / (y1 - y0) * (by1 - by0)
    else:
        bx0, bx1, by0, by1, fx, fy = x0, x1, y0, y1, fx0, fy0
    u = ((xx - bx0) / max(bx1 - bx0, 1)).astype(np.float32); v = ((yy - by0) / max(by1 - by0, 1)).astype(np.float32)
    prev, cur, f = at(t)
    Pm = pattern(cur, t, u, v, fx, fy, sc)
    if prev and f < 1: Pm = Pm * f + pattern(prev, t, u, v, fx, fy, sc) * (1 - f)
    if cur != last: events.append({'t': t, 'name': cur}); last = cur
    lum = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    shade = np.clip(lum / max(np.percentile(lum[m > 0.5], 90) if len(xs) > 50 else 1, 0.2), 0, 1.1)[..., None]
    f32 = fr.astype(np.float32)
    proj = f32 * 0.18 + 230 * shade * Pm  # 白い塔の上を映像の色で置きかえる（陰影はそのまま）
    o = f32 * (1 - m[..., None]) + proj * m[..., None]
    # こぼれる光：塔のまわりの空にうっすら・足もとの地面に色
    mean = (Pm * m[..., None]).reshape(-1, 3).sum(0) / max(m.sum(), 1)
    halo = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (W // 8, Hh // 8)), (0, 0), 6), (W, Hh))[..., None]
    o += halo * (1 - m[..., None]) * mean * 38
    gd = np.clip(1 - np.abs(yy - GY) / 260, 0, 1) * np.exp(-((xx - (bx0 + bx1) / 2) / (1.2 * (bx1 - bx0) + 1)) ** 2)
    o += (gd[..., None] * mean * 30) * (lum[..., None] < 0.6)
    pm = proj * m[..., None]; bl = cv2.resize(cv2.GaussianBlur(cv2.resize(pm, (W // 4, Hh // 4)), (0, 0), 5), (W, Hh))
    o += bl * 0.22  # 映像の光のにじみ
    o = np.where(o > 235, 235 + (o - 235) * 0.3, o)
    enc.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
json.dump(events, open(out.replace('.mp4', '.json'), 'w')); print('ok', out, events)
