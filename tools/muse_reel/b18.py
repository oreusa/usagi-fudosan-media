# b18.py <r> : mk17 の spec を使い、絵のカットを奥行きの立体の動き＋電球のきらめきで作り直す（zoompan なし）
import sys, os, json, math, subprocess as sp, numpy as np, cv2
from multiprocessing import Pool
W, H, FPS = 1080, 1920, 30
R = '/home/user/usagi-fudosan-media'; D = f'{R}/shots/pb3/depth'
r = sys.argv[1]; HM = os.environ.get('H', '/tmp/h18'); Wd = f'{HM}/{r}'; DP = os.environ.get('DP', 'h18')
PLAN = {'md': {1: None, 2: ('push', 1.6), 3: ('arc', 1.8, 1), 4: ('push', 1.6), 5: ('rise', 1.9), 6: ('arc', 1.8, -1), 7: ('arc', 1.7, 1), 8: ('pull', 1.6)},
        'yf': {1: ('rise', 2.4), 2: ('push', 1.7), 3: ('push', 1.8), 4: ('rise', 2.0), 5: ('push', 1.6), 6: ('arc', 1.8, 1), 7: ('push', 1.6), 8: ('pull', 1.7)},
        'km': {1: ('rise', 2.2), 2: ('arc', 1.8, 1), 3: ('push', 1.8), 4: ('arc', 1.7, -1), 5: ('rise', 2.0), 6: ('push', 1.7), 7: ('arc', 1.7, 1), 8: ('push', 1.6)},
        'od': {1: ('rise', 2.2), 2: ('push', 1.8), 3: ('arc', 1.8, -1), 4: ('rise', 2.0), 5: ('push', 1.7), 6: ('arc', 1.8, 1), 7: ('rise', 1.9), 8: ('push', 1.6)},
        'tt': {1: ('rise', 2.0), 2: ('push', 1.8), 3: ('arc', 1.6, 1), 4: ('rise', 1.9), 5: ('arc', 1.8, -1), 6: ('push', 1.8), 7: ('arc', 1.7, 1), 8: ('pull', 1.6)},
        'hr': {1: ('rise', 2.0), 2: ('arc', 1.8, 1), 3: ('push', 1.8), 4: ('rise', 1.9), 5: ('arc', 1.7, -1), 6: ('push', 1.7), 7: ('rise', 1.8), 8: ('arc', 1.6, 1)}}[r]
NAME = {'md': {5: 'md-05b', 6: 'md-06b'}, 'yf': {}, 'km': {}, 'od': {}, 'tt': {}, 'hr': {}}[r]
for kv in sys.argv[3:]: _k, _n = kv.split('='); NAME[int(_k)] = _n
def job(a):
    k, d = a; mv = PLAN[k]; n = NAME.get(k, f'{r}-{k:02d}'); out = f'{Wd}/p/s{k:02d}.mp4'
    MOVE, AMT = mv[0], mv[1]; DIR = mv[2] if len(mv) > 2 else 1; RAMP = 0.35
    im = cv2.imread(f'{HM}/m/{n}.png'); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    dd0 = cv2.imread(f'{D}/{DP}-{n}.png', cv2.IMREAD_UNCHANGED).astype(np.float32); dd0 /= max(dd0.max(), 1)
    dd0 = cv2.resize(dd0, (W, H)); dd0 = cv2.dilate(dd0, np.ones((7, 7), np.uint8)); dd0 = cv2.GaussianBlur(dd0, (0, 0), 4)
    # きらめき：明るい点だけ、場所ごとに違う速さ・位相で 0.85〜1.15 倍
    lum = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    th = lum - cv2.GaussianBlur(lum, (0, 0), 9)  # 12/17 夜：広い明るい面（空・いす）に模様が出た→小さな光の点だけ
    mask = np.clip((lum - 0.45) / 0.35, 0, 1) * np.clip((th - 0.06) / 0.12, 0, 1); mask = cv2.GaussianBlur(mask, (0, 0), 1.2)
    rng = np.random.default_rng(k); ph = cv2.resize(rng.random((H // 24, W // 24)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 2 * math.pi
    sp_ = cv2.resize((0.6 + rng.random((H // 60, W // 60)) * 0.9).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = W / 2, H * 0.45
    def fwd(s, dv):
        if MOVE == 'push': return 1.03 + AMT * 0.10 * s * (0.2 + 1.5 * dv), 0 * dv, AMT * 28 * s * dv
        if MOVE == 'pull': return 1.03 + AMT * 0.10 * (1 - s) * (0.2 + 1.5 * dv), 0 * dv, AMT * 28 * (1 - s) * dv
        if MOVE == 'arc': return 1.06 + AMT * 0.04 * s * (0.3 + dv), DIR * AMT * (s - 0.5) * (-150) * (dv - 0.2), 0 * dv
        return 1.06 + AMT * 0.04 * s * (0.3 + dv), 0 * dv, AMT * (s - 0.5) * (-140) * (dv - 0.15)
    N = int(round(d * FPS))
    p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                  '-vf', 'eq=gamma=1.06:saturation=1.08', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=sp.PIPE)
    for i in range(N):
        t = i / max(N - 1, 1); s = t + RAMP * math.sin(2 * math.pi * t) / (2 * math.pi)
        g = 1 + 0.16 * mask * np.sin(ph + 2 * math.pi * sp_ * i / FPS)
        src = im * g[..., None]
        mx, my = xx, yy
        for _ in range(3):
            dv = cv2.remap(dd0, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            s2, dx2, dy2 = fwd(s, dv)
            mx = (cx + (xx - cx - dx2) / s2).astype(np.float32); my = (cy + (yy - cy - dy2) / s2).astype(np.float32)
        fr = cv2.remap(src, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); return out
if __name__ == '__main__':
    segs = json.load(open(f'{Wd}/spec.json'))['segs']
    ks = [(k, segs[k - 1]['d'] + 0.6) for k in range(1, 9) if PLAN[k]]
    if len(sys.argv) > 2: ks = [x for x in ks if x[0] in map(int, sys.argv[2].split(','))]
    with Pool(3) as pl: print(pl.map(job, ks))
