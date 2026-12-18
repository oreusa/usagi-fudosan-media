# fw.py r k mode : real-motion fireworks / drones over the depth-parallax base s0k.mp4 → f0k.mp4
# 花火：打ち上げの光の筋→頂点で開く（3D 球の投影）→空気抵抗と重力で尾を引いて垂れる→色が変わり瞬いて消える。
# 種類：牡丹・菊（尾）・柳（金で長く垂れる）・輪・二重芯・はじけ（最後に瞬き）。海に映る・手前の物（奥行き）の後ろに隠れる。
import sys, json, math, subprocess as sp, numpy as np, cv2
W, H, FPS = 1080, 1920, 30
r, k, mode = sys.argv[1], int(sys.argv[2]), sys.argv[3]
import os
WD = os.environ.get('H', '/tmp/h19'); DP = os.environ.get('DP', 'h19')
C = json.load(open(f'{WD}/fw/cfg.json'))[f'{r}-{k:02d}']
base = f'{WD}/{r}/p/s{k:02d}.mp4'; out = f'{WD}/{r}/p/f{k:02d}.mp4'
N = int(round(float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', base])) * FPS))
HZ = C['hz']; WB = C.get('wb', HZ + 420)
dep = cv2.imread(f"/home/user/usagi-fudosan-media/shots/pb3/depth/{DP}-{C['depth']}.png", cv2.IMREAD_UNCHANGED).astype(np.float32)
dep = cv2.resize(dep / max(dep.max(), 1), (W, H))
sky_d = np.percentile(dep[:max(HZ - 100, 50)], 30)
# 空に出せる所（手前の塔・人・柵の後ろには出さない）
occ = np.clip(1 - (dep - sky_d - 0.06) / 0.08, 0, 1); occ[HZ + 6:] = 0
if 'dnear' in C:  # 花火が山より手前（間近の打ち上げ）：手前の草・人だけで隠す
    occ = np.clip(1 - (dep - C['dnear']) / 0.08, 0, 1); occ[C.get('lowcut', HZ + 6):] *= 0
occ = cv2.GaussianBlur(occ, (0, 0), 2)
# 水面（映り込み）：水平線より下・手前の物でない所
wat = np.zeros((H, W), np.float32); wat[HZ + 4:WB] = 1
wat *= np.clip(1 - (dep - np.percentile(dep[HZ + 10:WB], 40) - 0.08) / 0.1, 0, 1)
wat = cv2.GaussianBlur(wat, (0, 0), 6)
for (x0, y0, x1, y1) in C.get('nowat', []): wat[y0:y1, x0:x1] = 0
rng = np.random.default_rng(C.get('seed', k * 7 + (1 if r == 'km' else 2)))
PAL = {'gold': [(255, 196, 92), (255, 140, 40)], 'red': [(255, 70, 70), (255, 140, 60)], 'pink': [(255, 110, 200), (255, 190, 230)],
       'blue': [(90, 140, 255), (200, 220, 255)], 'green': [(90, 255, 140), (220, 255, 200)], 'white': [(255, 250, 240), (255, 220, 170)],
       'purple': [(190, 110, 255), (255, 150, 220)], 'silver': [(235, 240, 255), (180, 200, 255)]}
G = 120.0  # px/s^2 (遠くの花火なので弱め)
class Shell:
    def __init__(s, t0, x, apex, R, typ, col, col2=None, lx=None, ly=None):
        s.t0, s.x, s.apex, s.R, s.typ = t0, x, apex, R, typ
        s.lx = x if lx is None else lx; s.ly = HZ if ly is None else ly
        s.c1 = np.array(PAL[col][0], np.float32); s.c2 = np.array(PAL[col2 or col][1], np.float32)
        s.tr = (0.55 + 0.15 * rng.random()) if typ == 'mine' else (1.0 + 0.25 * rng.random())  # 上がる時間
        n = {'peony': 360, 'chrys': 320, 'willow': 240, 'ring': 150, 'double': 420, 'crackle': 280, 'mine': 110}[typ]
        if typ == 'ring':
            a = np.linspace(0, 2 * math.pi, n, endpoint=False); tilt = rng.uniform(0.3, 0.9); rot = rng.uniform(0, math.pi)
            d = np.stack([np.cos(a), np.sin(a) * tilt], 1); cr, sr = math.cos(rot), math.sin(rot); d = d @ np.array([[cr, -sr], [sr, cr]])
            sp_ = np.ones(n)
        else:
            u = rng.normal(size=(n, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True)
            d = u[:, :2]; sp_ = 1 + rng.normal(0, 0.04, n)
        s.d = d.astype(np.float32); s.sp = sp_.astype(np.float32)
        s.inner = np.zeros(n, bool)
        if typ == 'double': s.inner[: n // 3] = True; s.sp[s.inner] *= 0.5
        s.drag = {'mine': 1.6, 'willow': 0.6, 'chrys': 1.25, 'peony': 1.4, 'ring': 1.4, 'double': 1.4, 'crackle': 1.3}[typ]
        s.life = {'mine': 1.3, 'willow': 3.6, 'chrys': 2.3, 'peony': 1.9, 'ring': 1.9, 'double': 2.1, 'crackle': 2.4}[typ] * (1 + 0.15 * rng.random(n)).astype(np.float32)
        # v0 so that radius at drag-limit ~= R
        s.v0 = R * 1.35 * s.drag
        s.ph = rng.random(n).astype(np.float32) * 6.28
    def pos(s, tau):  # tau = time since burst
        e = (1 - np.exp(-s.drag * tau)) / s.drag
        dx = s.d[:, 0] * s.v0 * s.sp * e
        dy = s.d[:, 1] * s.v0 * s.sp * e + 0.5 * G * (tau - e) / s.drag * (2.2 if s.typ == 'willow' else 1.0)
        return s.x + dx, s.apex + dy
    def draw(s, t, L, Lg, flash):
        tt = t - s.t0
        if tt < 0: return
        if tt < s.tr:  # 打ち上げ：減速しながら上がる光の筋と火の粉
            def P(f):
                g = 1 - (1 - f) ** 2
                return s.lx + (s.x - s.lx) * g, s.ly - (s.ly - s.apex) * g
            f = tt / s.tr; xh, y = P(f); xp, yp = P(max(f - 0.12, 0))
            wob = 2.0 * math.sin(tt * 23 + s.x)
            cv2.line(L, (int(xh + wob), int(y)), (int(xp), int(yp)), (150, 200, 255), 2, cv2.LINE_AA)
            cv2.circle(L, (int(xh + wob), int(y)), 3, (210, 235, 255), -1, cv2.LINE_AA)
            for j in range(6):
                q = P(max(f - 0.03 * (j + 1), 0))
                cv2.circle(L, (int(q[0] + rng.normal(0, 2)), int(q[1] + rng.random() * 6)), 1, (60, 120, 200), -1, cv2.LINE_AA)
            return
        tau = tt - s.tr
        if tau < 0.12: flash.append((s.x, s.apex, (1 - tau / 0.12), s.c1, s.R))
        a = np.clip(1 - tau / s.life, 0, 1)
        if a.max() <= 0: return
        x, y = s.pos(tau)
        trail = {'mine': 0.18, 'chrys': 0.32, 'willow': 0.7, 'peony': 0.12, 'ring': 0.1, 'double': 0.14, 'crackle': 0.16}[s.typ]
        xb, yb = s.pos(max(tau - trail, 0))
        mix = np.clip(tau / 0.9, 0, 1)[None] if True else 0
        col = s.c1[None] * (1 - mix.T) + s.c2[None] * mix.T if False else None
        k2 = min(tau / 1.0, 1)
        c = s.c1 * (1 - k2) + s.c2 * k2
        bright = np.clip(a / 0.35, 0, 1) ** 1.2 * 1.25 * np.clip(((1 - math.exp(-s.drag * tau)) / s.drag * s.v0 / s.R) / 0.55, 0.06, 1.0) ** 2 * (0.7 if s.typ == 'mine' else 1.0)  # 広がるまで暗く 開いた瞬間は星が重なるので暗く（白い玉＝月に見えるのを防ぐ）
        if s.typ == 'crackle' or s.typ == 'willow':
            tw = 0.5 + 0.5 * np.sin(s.ph + tau * 38)
            bright = bright * np.where(tau > 0.55 * s.life, tw, 1)
        if s.typ == 'double':
            pass
        segs = [s.pos(max(tau - trail * j / 3, 0)) for j in range(4)]
        fade = (1.0, 0.5, 0.22)
        for i in np.nonzero(a > 0.02)[0]:
            ci = (s.c2 * 0.9 + 25) if s.inner[i] else c
            b = float(bright[i]); col = tuple(float(v) * b for v in ci[::-1])
            for j in range(3):
                p0 = (int(segs[j][0][i] * 4), int(segs[j][1][i] * 4)); p1 = (int(segs[j + 1][0][i] * 4), int(segs[j + 1][1][i] * 4))
                cv2.line(L, p0, p1, tuple(v * fade[j] for v in col), 2 if (tau < 0.5 and j == 0) else 1, cv2.LINE_AA, 2)
            cv2.circle(L, (int(x[i] * 4), int(y[i] * 4)), 4 if tau < 0.6 else 3, tuple(min(v * 1.1, 255) for v in col), -1, cv2.LINE_AA, 2)
            cv2.circle(Lg, (int(x[i] / 4), int(y[i] / 4)), 1, tuple(v * 0.6 for v in col), -1)

class Drones:
    def __init__(s):
        s.n = 500; s.cx, s.cy, s.sz = C['dc']
        s.shapes = [s.shape(nm) for nm in C['shapes']]
        s.start = np.stack([rng.uniform(-1, 1, s.n), rng.uniform(-0.6, 0.6, s.n)], 1).astype(np.float32)
        s.ph = rng.random(s.n).astype(np.float32) * 6.28
        s.col = np.where(rng.random(s.n)[:, None] < 0.75, np.array([255, 245, 225]), np.array([140, 200, 255])).astype(np.float32)
    def shape(s, nm):
        n = s.n; t = np.linspace(0, 1, n, endpoint=False)
        if nm == 'heart':
            a = t * 2 * math.pi; x = 16 * np.sin(a) ** 3; y = -(13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))
            p = np.stack([x, y], 1) / 17
        elif nm == 'tree':
            v = np.array([[0, -1.0], [0.38, -0.45], [0.2, -0.45], [0.58, 0.1], [0.34, 0.1], [0.78, 0.7], [0.1, 0.7], [0.1, 0.95], [-0.1, 0.95], [-0.1, 0.7], [-0.78, 0.7], [-0.34, 0.1], [-0.58, 0.1], [-0.2, -0.45], [-0.38, -0.45], [0, -1.0]])
            sl = np.linalg.norm(np.diff(v, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(sl)]) / sl.sum()
            p = np.stack([np.interp(t, cum, v[:, 0]), np.interp(t, cum, v[:, 1])], 1)
        elif nm == 'star':
            a = np.linspace(0, 2 * math.pi, 11); rr = np.where(np.arange(11) % 2 == 0, 1.0, 0.42)
            v = np.stack([rr * np.sin(a), -rr * np.cos(a)], 1); seg = (t * 10); i = seg.astype(int) % 10; f = (seg - seg.astype(int))[:, None]
            p = v[i] * (1 - f) + v[i + 1] * f
        elif nm == 'snow':
            arm = (np.arange(n) % 6) * math.pi / 3; u = (np.arange(n) // 6) / (n / 6)
            br = np.arange(n) // 6 % 5
            L0 = np.where(br < 3, u * 1.0, 0.0)
            # main arms (3/5) + side branches (2/5)
            px = np.where(br < 3, u, 0.45 + (u % 0.2) * 1.4); side = np.where(br == 3, 1, -1) * np.where(br >= 3, (u % 0.2) * 1.2, 0)
            ca, sa = np.cos(arm), np.sin(arm)
            p = np.stack([px * sa + side * ca, -(px * ca - side * sa)], 1)
        return p.astype(np.float32)
    def draw(s, t, L, Lg, dur):
        k = len(s.shapes); seg = dur / (k + 0.0)
        # 0〜0.25seg 散らばり→形へ、形を保つ、次の形へ
        tf = 0.9
        i = min(int(t / seg), k - 1); f = (t - i * seg) / tf; f = min(max(f, 0), 1); e = f * f * (3 - 2 * f)
        A = s.start if i == 0 else s.shapes[i - 1]; B = s.shapes[i]
        p = A * (1 - e) + B * e
        p = p + 0.006 * np.stack([np.sin(s.ph + t * 1.7), np.cos(s.ph * 1.3 + t * 1.3)], 1)
        x = s.cx + p[:, 0] * s.sz; y = s.cy + p[:, 1] * s.sz
        tw = 0.8 + 0.2 * np.sin(s.ph + t * 9)
        for j in range(s.n):
            col = tuple(float(v) * float(tw[j]) for v in s.col[j][::-1])
            cv2.circle(L, (int(x[j] * 4), int(y[j] * 4)), 7, col, -1, cv2.LINE_AA, 2)
            cv2.circle(Lg, (int(x[j] / 4), int(y[j] / 4)), 1, tuple(v * 0.5 for v in col), -1)
shells = []
for sh in C.get('shells', []):
    sh = list(sh) + [None] * (9 - len(sh))
    shells.append(Shell(*sh[:9]))
# 音のための出来事（打ち上げ・破裂の時刻と大きさ）→ f0k.json（snd.py が読む）
pre = C.get('pre', 0)
json.dump([{'t_up': s.t0 - pre, 't_burst': s.t0 + s.tr - pre, 'R': s.R, 'typ': s.typ, 'x': s.x} for s in shells], open(out.replace('.mp4', '.json'), 'w'))
dr = Drones() if mode == 'drone' else None
dec = sp.Popen(['ffmpeg', '-v', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE)
enc = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=sp.PIPE)
yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None]
for fi in range(N):
    raw = dec.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
    t = fi / FPS + C.get('pre', 0)
    L = np.zeros((H, W, 3), np.float32); Lg = np.zeros((H // 4, W // 4, 3), np.float32); flash = []
    for s in shells: s.draw(t, L, Lg, flash)
    if dr: dr.draw(fi / FPS, L, Lg, N / FPS)
    glow = cv2.resize(cv2.GaussianBlur(Lg, (0, 0), 1.5) * 1.2 + cv2.GaussianBlur(Lg, (0, 0), 14) * 1.2, (W, H))
    for (fx, fy, fa, fc, fR) in flash:
        g = np.exp(-((xx - fx) ** 2 + (yy - fy) ** 2) / (2 * (fR * 0.22) ** 2)) * fa * 0.12
        glow += g[..., None] * (fc[::-1] * 0.9)
    lay = (L + glow) * occ[..., None]
    # 映り込み：水平線で上下を返し、さざ波で横にゆらし、縦にのばして暗く
    src = cv2.GaussianBlur(L * 0.5 + glow, (0, 0), 2)
    ry = (2 * HZ - yy) * np.ones((1, W), np.float32)
    ry = HZ - (yy - HZ) * 1.25; ry = np.broadcast_to(ry, (H, W)).astype(np.float32)
    rx = (xx + 7 * np.sin(yy * 0.09 + fi * 0.35) + 4 * np.sin(yy * 0.23 - fi * 0.5)).astype(np.float32)
    rx = np.broadcast_to(rx, (H, W)).astype(np.float32)
    refl = cv2.remap(src, rx, ry, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    refl = cv2.GaussianBlur(refl, (0, 0), sigmaX=1.5, sigmaY=6) * 0.42 * wat[..., None]
    # 花火の光で景色が少し照らされる
    amb = sum(fa for (_, _, fa, _, _) in flash) * 0 + min(1.0, Lg.sum() / 2.5e6)
    tint = np.array(C.get('amb', [1.0, 1.0, 1.0]), np.float32)
    o = fr * (1 + 0.10 * amb * tint) + lay + refl
    # 白飛びを柔らかく
    o = np.where(o > 230, 230 + (o - 230) * 0.35, o)
    enc.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print('ok', out)
