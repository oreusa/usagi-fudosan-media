# lights.py r k : 絵の中の灯りに本物の動きをつける。s0k.mp4 → f0k.mp4（mapping/fw の後にも重ねられる：IN=f で f0k を読む）
# chase＝電球の明るさの波が流れる（色送り）／flame＝火のゆらぎ（灯りのかたまりごとに別のゆれ）／breath＝灯りがゆっくり明るく暗く
# cars＝道の線（cfg "path"）に沿って車のライトの光の筋が流れる（手前の物の後ろに隠れる）
# 設定 H/fw/lights.json の "r-0k": {"mode":"chase","thr":40,"amp":0.6,"speed":1.2,"dir":[1,0.4], "path":[[x,y],...], "n":3}
import os, sys, json, math, subprocess as sp, numpy as np, cv2
W, Hh, FPS = 1080, 1920, 30
WD = os.environ.get('H', '/tmp/h20')
r, k = sys.argv[1], int(sys.argv[2])
C = json.load(open(f'{WD}/fw/lights.json'))[f'{r}-{k:02d}']
src = f'{WD}/{r}/p/f{k:02d}.mp4' if os.environ.get('IN') == 'f' else f'{WD}/{r}/p/s{k:02d}.mp4'
out = f'{WD}/{r}/p/f{k:02d}.mp4' + ('.tmp.mp4' if os.environ.get('IN') == 'f' else '')
N = int(round(float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src])) * FPS))
mode = C['mode']; THR = C.get('thr', 40); AMP = C.get('amp', 0.6); SPD = C.get('speed', 1.0)
dx, dy = C.get('dir', [1, 0.3]); nrm = math.hypot(dx, dy); dx, dy = dx / nrm, dy / nrm
yy = np.arange(Hh, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None]
rng = np.random.default_rng(k * 17 + 3)
# 火のゆらぎ用：低い周波数のノイズ場（場所ごとに別の位相）
ph = cv2.resize(rng.random((24, 14)).astype(np.float32), (W, Hh), interpolation=cv2.INTER_CUBIC) * 6.28
ph2 = cv2.resize(rng.random((24, 14)).astype(np.float32), (W, Hh), interpolation=cv2.INTER_CUBIC) * 6.28
if mode == 'cars':
    path = np.array(C['path'], np.float32); seg = np.linalg.norm(np.diff(path, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)]); PL = cum[-1]
    def ptat(s):
        s = np.clip(s, 0, PL); i = min(np.searchsorted(cum, s) - 1, len(seg) - 1); i = max(i, 0); f = (s - cum[i]) / max(seg[i], 1e-3)
        return path[i] * (1 - f) + path[i + 1] * f
    cars = [(rng.uniform(-0.2, 1.0), C.get('cv', 0.28) * rng.uniform(0.8, 1.2), 1 if j % 2 == 0 else -1) for j in range(C.get('n', 3))]
    occ = None
    if C.get('depth'):
        dep = cv2.imread(f"/home/user/usagi-fudosan-media/shots/pb3/depth/{os.environ.get('DP','h20')}-{C['depth']}.png", cv2.IMREAD_UNCHANGED).astype(np.float32)
        dep = cv2.resize(dep / max(dep.max(), 1), (W, Hh)); occ = np.clip(1 - (dep - C.get('dnear', 0.7)) / 0.08, 0, 1)
dec = sp.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE)
enc = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{Hh}', '-r', str(FPS), '-i', '-',
                '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=sp.PIPE)
for fi in range(N):
    raw = dec.stdout.read(W * Hh * 3)
    if len(raw) < W * Hh * 3: break
    fr = np.frombuffer(raw, np.uint8).reshape(Hh, W, 3).astype(np.float32); t = fi / FPS
    if mode in ('chase', 'flame', 'breath'):
        lum = cv2.cvtColor(fr.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
        pt = np.clip((lum - cv2.GaussianBlur(lum, (0, 0), 9) - THR) / 40, 0, 1)  # 小さな光の点
        if mode == 'flame': pt = np.clip((lum - C.get('lv', 150)) / 60, 0, 1)  # 灯籠のあかり（明るい暖色の所）
        pt = cv2.GaussianBlur(pt, (0, 0), 1.2)
        if mode == 'chase':
            w = 0.5 + 0.5 * np.sin((xx * dx + yy * dy) * 0.018 - t * 6.0 * SPD)
            g = 1 + AMP * (w - 0.5) * 2
        elif mode == 'flame':
            g = 1 + AMP * (0.55 * np.sin(t * 7.3 * SPD + ph) + 0.3 * np.sin(t * 13.1 * SPD + ph2) + 0.15 * np.sin(t * 23 + ph * 2))
        else:
            g = 1 + AMP * np.sin((yy * 0.004 + xx * 0.001) - t * 1.6 * SPD)
        g = 1 + (g - 1) * pt
        o = fr * g[..., None]
        glow = cv2.resize(cv2.GaussianBlur(cv2.resize(fr * pt[..., None] * np.clip(g - 1, 0, 1)[..., None], (W // 4, Hh // 4)), (0, 0), 4), (W, Hh))
        o += glow * 0.6
    else:  # cars
        L = np.zeros((Hh, W, 3), np.float32)
        for (s0, v, d) in cars:
            s = ((s0 + v * t) % 1.4 - 0.2) * PL
            if d < 0: s = PL - s
            col = (235, 245, 255) if d > 0 else (40, 40, 255)
            for j in range(14):  # 光の筋（シャッターを開けたまま撮った光の流れ）
                a = ptat(s - d * j * PL * 0.012); b = ptat(s - d * (j + 1) * PL * 0.012)
                if not (0 <= a[1] < Hh): continue
                sc = 0.4 + 0.6 * (a[1] / Hh)  # 手前ほど太い
                for off in (-6 * sc, 6 * sc):
                    cv2.line(L, (int(a[0] + off), int(a[1])), (int(b[0] + off), int(b[1])), tuple(c * (1 - j / 14) for c in col), max(1, int(3 * sc)), cv2.LINE_AA)
        Lb = cv2.GaussianBlur(L, (0, 0), 1.2) + cv2.resize(cv2.GaussianBlur(cv2.resize(L, (W // 4, Hh // 4)), (0, 0), 5), (W, Hh)) * 0.9
        if occ is not None: Lb *= occ[..., None]
        o = fr + Lb
    o = np.where(o > 235, 235 + (o - 235) * 0.3, o)
    enc.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
if os.environ.get('IN') == 'f': os.replace(out, f'{WD}/{r}/p/f{k:02d}.mp4')
print('ok', mode, out)
