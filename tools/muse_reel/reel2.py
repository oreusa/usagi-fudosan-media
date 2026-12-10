# reel2.py spec.json 出力.mp4 : 1210a の作り直し（12/9 owner「カクカク・字体気持ち悪い・全部無理」）
#  ・1場面＝1本の滑らかなカメラの動き（pb3：奥行きで進む／回り込む／上がる）。切り抜き・反転で刻まない
#  ・場面の替わりは「押し抜け」（前の場面が寄りながらボケて消え、次がボケから戻る）0.6秒・曲の拍に合わせる
#  ・明るさを上げる・bloom（光のにじみ）・光の粒（少なく大きなボケ）
#  ・字は Zen Kaku Gothic New Bold＋Jost（ふちなし・やわらかい影・1字ずつ浮かぶ）
#  ・最後は地図の細い線（Hairline 風）が描かれ、日付・時間・料金が出る札（Lottie 風の線の動き）
import sys, os, json, subprocess, math, numpy as np, cv2
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'fonts')
FPS = 30; W, H = 1080, 1920; X = 0.4  # 重なり（押し抜け）の秒

def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def eout(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3

# ---------- 1場面の描画（pb3 と同じ後ろ向きの写し）----------
def render_scene(a):
    sc, d, out = a
    N = int(round(d * FPS))
    if sc.get('clip'):
        # 閃の動画：24→30コマは混ぜて作る・ゆっくり寄る。足りなければ最大1.15倍まで伸ばす
        cl = sc['clip']; L = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', cl]).decode())
        # 24コマ→30コマは動きを補って作る（混ぜる・zoompan は小刻みに揺れるので使わない）。寄りは小数の位置で
        tmp = out + '.mi.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', cl, '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1',
                        '-an', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', tmp], check=True)
        cap = cv2.VideoCapture(tmp); fr = None; frs = []
        while True:
            ok, f = cap.read()
            if not ok: break
            frs.append(f)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        # 速さの山（替わり目で速く・真ん中でゆっくり）。元の長さが足りない時は全体を少しゆっくり（最大 1/0.87）
        RAMP = float(sc.get('ramp', 0.45)); L0 = len(frs) - 1
        use = min(L0, max(N - 1, 1) * float(sc.get('speed', 1.0)))
        if use < (N - 1) * 0.87: use = L0
        off = (L0 - use) * float(sc.get('src_pos', 0.5))
        for i in range(N):
            t = i / max(N - 1, 1); u = t + RAMP * math.sin(2 * math.pi * t) / (2 * math.pi)
            q = min(off + u * use, L0); j = int(q); w = q - j
            f = frs[j].astype(np.float32) if w < 1e-3 or j + 1 >= len(frs) else frs[j] * (1 - w) + frs[j + 1].astype(np.float32) * w
            z = 1.0 + float(sc.get('zoom', 0.07)) * i / N; M = cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, z)
            f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait(); os.remove(tmp)
        return out
    MOVE = sc.get('move', 'push'); AMT = float(sc.get('amt', 1.0)); DIR = float(sc.get('dir', 1)); RAMP = float(sc.get('ramp', 0.55))
    im = cv2.resize(cv2.imread(sc['img']), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    dd0 = cv2.imread(sc['dep'], cv2.IMREAD_UNCHANGED).astype(np.float32); dd0 /= max(dd0.max(), 1)
    dd0 = cv2.resize(dd0, (W, H)); dd0 = cv2.dilate(dd0, np.ones((7, 7), np.uint8)); dd0 = cv2.GaussianBlur(dd0, (0, 0), 4)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = W / 2, H * 0.45
    def fwd(s, dv):
        if MOVE == 'push':   return 1.03 + AMT * 0.10 * s * (0.2 + 1.5 * dv), 0 * dv, AMT * 28 * s * dv
        if MOVE == 'pull':   return 1.03 + AMT * 0.10 * (1 - s) * (0.2 + 1.5 * dv), 0 * dv, AMT * 28 * (1 - s) * dv
        if MOVE == 'arc':    return 1.06 + AMT * 0.04 * s * (0.3 + dv), DIR * AMT * (s - 0.5) * (-150) * (dv - 0.2), 0 * dv
        return 1.06 + AMT * 0.04 * s * (0.3 + dv), 0 * dv, AMT * (s - 0.5) * (-140) * (dv - 0.15)  # rise
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(N):
        t = i / max(N - 1, 1); s = t + RAMP * math.sin(2 * math.pi * t) / (2 * math.pi)  # 替わり目で速く・真ん中でゆっくり（止まらない）
        mx, my = xx, yy
        for _ in range(3):
            dv = cv2.remap(dd0, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            sc2, dx2, dy2 = fwd(s, dv)
            mx = (cx + (xx - cx - dx2) / sc2).astype(np.float32); my = (cy + (yy - cy - dy2) / sc2).astype(np.float32)
        fr = cv2.remap(im, mx, my, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); return out

# ---------- 字 ----------
def font(name, size, wght=None):
    f = ImageFont.truetype(os.path.join(FONT, name), size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

class Cap:
    """1字ずつ下から浮かぶ字。lines=[(文字, フォント, 色, 字間)]"""
    def __init__(self, lines, cy, gap=18, align='c', x0=80, cx=W / 2):
        self.chars = []  # (sprite RGBA np, shadow np, x, y, order)
        y = cy; order = 0; tot_h = 0; lay = []
        for txt, f, col, tr in lines:
            asc, desc = f.getmetrics(); h = asc + desc
            ws = [f.getlength(c) + tr for c in txt]; wsum = sum(ws) - tr
            x = cx - wsum / 2 if align == 'c' else x0
            lay.append((txt, f, col, ws, x, h)); tot_h += h + gap
        y = cy - tot_h / 2
        for txt, f, col, ws, x, h in lay:
            for c, w in zip(txt, ws):
                if c != ' ':
                    pad = 30; cw = int(w + 2 * pad); chh = int(h + 2 * pad)
                    im = Image.new('RGBA', (cw, chh), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad, pad), c, font=f, fill=col)
                    sh = Image.new('L', (cw, chh), 0); ImageDraw.Draw(sh).text((pad, pad + 4), c, font=f, fill=150)
                    sh = sh.filter(ImageFilter.GaussianBlur(10))
                    self.chars.append((np.asarray(im).astype(np.float32) / 255, np.asarray(sh).astype(np.float32) / 255, int(x - pad), int(y - pad), order))
                x += w; order += 1
            y += h + gap
        self.n = max(order, 1)
    def draw(self, fr, t, dur, stag=0.035, rise=26):
        # t：出てからの秒。0.5秒で浮かび、最後の0.35秒で消える
        out_a = 1 - ease((t - (dur - 0.35)) / 0.35)
        for spr, sh, x, y, o in self.chars:
            u = eout((t - o * stag) / 0.55); a = u * out_a
            if a <= 0.002: continue
            yy = int(y + (1 - u) * rise)
            h, w = sh.shape; y0, x0 = max(yy, 0), max(x, 0); y1, x1 = min(yy + h, H), min(x + w, W)
            if y1 <= y0 or x1 <= x0: continue
            sy, sx = y0 - yy, x0 - x
            reg = fr[y0:y1, x0:x1]
            s = sh[sy:sy + y1 - y0, sx:sx + x1 - x0, None] * a * 0.55
            reg *= (1 - s)
            al = spr[sy:sy + y1 - y0, sx:sx + x1 - x0, 3:4] * a
            reg[:] = reg * (1 - al) + spr[sy:sy + y1 - y0, sx:sx + x1 - x0, 2::-1] * 255 * al

def hairline(fr, pts, prog, col=(255, 255, 255), th=2):
    # 折れ線を prog（0〜1）まで描く・先に光る点
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; L = sum(seg); r = prog * L; last = pts[0]
    ov = np.zeros_like(fr)
    for i, s in enumerate(seg):
        if r <= 0: break
        k = min(1, r / s); b = (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)
        cv2.line(ov, tuple(map(int, pts[i])), tuple(map(int, b)), col, th, cv2.LINE_AA); last = b; r -= s
    if prog > 0:
        cv2.circle(ov, tuple(map(int, last)), 7, col, -1, cv2.LINE_AA)
        g = cv2.GaussianBlur(ov, (0, 0), 6); fr[:] = 255 - (255 - fr) * (255 - np.minimum(ov + g * 1.5, 255)) / 255
    return last

# ---------- 光の粒（少なく・大きく・ゆっくり上へ）----------
class Motes:
    def __init__(self, n=12, seed=3):
        r = np.random.default_rng(seed)
        self.x = r.uniform(0, W, n); self.y = r.uniform(0, H, n); self.s = r.uniform(10, 22, n)
        self.v = r.uniform(18, 45, n); self.ph = r.uniform(0, 6.28, n); self.sw = r.uniform(10, 30, n)
        self.col = np.array([[150, 215, 255], [190, 200, 255], [120, 190, 255]], np.float32)[r.integers(0, 3, n)]
    def draw(self, fr, t, k=1.0):
        if k <= 0: return
        ov = np.zeros((H // 2, W // 2, 3), np.float32)
        for i in range(len(self.x)):
            y = (self.y[i] - self.v[i] * t) % (H + 100) - 50; x = self.x[i] + self.sw[i] * math.sin(t * 0.6 + self.ph[i])
            a = 0.22 + 0.14 * math.sin(t * 1.3 + self.ph[i] * 2)
            cv2.circle(ov, (int(x / 2), int(y / 2)), int(self.s[i] / 2), (self.col[i] * a * k).tolist(), -1, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 5); ov = cv2.resize(ov, (W, H))
        fr[:] = 255 - (255 - fr) * (255 - ov) / 255

def zblur(g, z, spread):
    # 寄りながら放射にブレる（カメラが飛び込む感じ）
    acc = None; n = 5 if spread > 0.004 else 1
    for q in range(n):
        zz = z * (1 + spread * q / max(n - 1, 1)); M = cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, zz)
        w = cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        acc = w if acc is None else acc + w
    return acc / n

BLOOM = 0.42
def grade(fr, lift):
    # 明るく（暗い所を持ち上げ・光は飛ばさない）＋光のにじみ
    x = fr / 255.0
    x = 1 - (1 - x) ** lift
    small = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    br = np.clip(small - 0.62, 0, 1) * 2.2
    bl = cv2.GaussianBlur(br, (0, 0), 9) * 0.55 + cv2.GaussianBlur(br, (0, 0), 28) * 0.45
    bl = cv2.resize(bl, (W, H))
    x = 1 - (1 - x) * (1 - bl * float(BLOOM))
    g = x.mean(axis=2, keepdims=True); x = g + (x - g) * 1.12
    return np.clip(x * 255, 0, 255)

def n_in(ins): return sum(1 for x in ins if x == '-i') - 1

def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]; wd = spec['wd']; os.makedirs(wd, exist_ok=True)
    T = spec['T']; scenes = spec['scenes']; endd = spec.get('end_d', 6.0)
    vlen = [float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', s['vo']]).decode()) if s.get('vo') else 0 for s in scenes]
    # 拍
    import librosa
    y, sr = librosa.load(spec['bgm'], sr=22050, mono=True, duration=T + 1)
    _, bt = librosa.beat.beat_track(y=y, sr=sr); beats = librosa.frames_to_time(bt, sr=sr)
    # 長さ：声＋0.9秒を土台に、残りを均等に足す（閃の動画は 5.5 秒まで）
    body = T - endd
    base = [v + 0.9 for v in vlen]; extra = (body - sum(base)) / len(scenes)
    dur = [b + extra for b in base]
    st = [0.0]
    for d in dur[:-1]:
        b = st[-1] + d; nb = beats[np.argmin(abs(beats - b))] if len(beats) else b
        st.append(nb if abs(nb - b) < 0.35 else b)
    st.append(body)
    dur = [st[i + 1] - st[i] for i in range(len(scenes))]
    # 1場面を2ショット（同じ場所を別の角度で）に分ける。分け目は拍に合わせる。閃の動画は1ショット
    COMP = {'push': ('arc', 1), 'arc': ('push', 1), 'rise': ('push', 1), 'pull': ('arc', -1)}
    shots = []
    for i, s in enumerate(scenes):
        if s.get('clip') or dur[i] < 3.2:
            shots.append((dict(s), st[i], dur[i])); continue
        m = st[i] + dur[i] / 2; nb = beats[np.argmin(abs(beats - m))] if len(beats) else m
        m = nb if abs(nb - m) < 0.4 else m
        a = dict(s); a['amt'] = s.get('amt', 1.0) * spec.get('amp', 2.2)
        b = dict(s); mv, dr = COMP.get(s.get('move', 'push'), ('arc', 1)); b['move'] = mv; b['dir'] = -s.get('dir', 1) if mv == 'arc' else dr; b['amt'] = a['amt']
        if s.get('img2'): b['img'], b['dep'] = s['img2'], s['dep2']
        shots.append((a, st[i], m - st[i])); shots.append((b, m, st[i] + dur[i] - m))
    jobs = []
    for j, (s, s0, d) in enumerate(shots):
        f = f'{wd}/h{j:02d}.mp4'; s['f'] = f
        if not os.path.exists(f) or spec.get('force'): jobs.append((s, d + X, f))
    endsc = dict(spec['end_img']); endsc['move'] = 'push'; endsc['amt'] = 0.6; endsc['ramp'] = 0; ef = f'{wd}/end.mp4'
    if not os.path.exists(ef) or spec.get('force'): jobs.append((endsc, endd + X, ef))
    with Pool(4) as pl: pl.map(render_scene, jobs)
    print('scenes ok', [round(d, 2) for d in dur])

    # ---------- 合成 ----------
    caps = []
    FJ = 'ZenKakuGothicNew-Bold.ttf'; FJB = 'ZenKakuGothicNew-Black.ttf'
    fe = font('Jost-VF.ttf', 36, 500)
    for i, s in enumerate(scenes):
        if s.get('jp'):
            fs = 74 if len(s['jp']) <= 10 else (64 if len(s['jp']) <= 13 else 56)
            caps.append((st[i] + 0.25, dur[i] - 0.1, Cap([(s['jp'], font(FJ, fs), (255, 255, 255), 2), (s.get('en', '').upper(), fe, (235, 240, 255), 4)], H * 0.70, gap=14)))
    hk = spec['hook']
    hook = Cap([(hk[0], font(FJB, 92), (255, 255, 255), 4), (hk[1], font(FJB, 100), (255, 255, 255), 4), (hk[2].upper(), font('Jost-VF.ttf', 36, 500), (230, 236, 255), 6)], H * 0.42, gap=22)
    hook_d = spec.get('hook_d', 2.6)
    # 札
    E = spec['end']; e0 = body
    fe_big = font(FJB, 76); fe_mid = font(FJ, 44); fe_sm = font('Jost-VF.ttf', 30, 500)
    ecap = Cap([(E['name'], fe_big, (255, 255, 255), 3), (E['name_en'].upper(), fe_sm, (225, 232, 255), 6)], H * 0.55, gap=16)
    elines = Cap([(l, fe_mid, (255, 255, 255), 1) for l in E['lines']], H * 0.71, gap=14)
    etag = Cap([(E['tag'], font('Jost-VF.ttf', 40, 600), (255, 255, 255), 10)], H * 0.12)
    mp = E['map']  # {"pts":[[x,y],...] 0〜1, "labels":[[i,"字"],...]}
    box = (140, int(H * 0.20), W - 140, int(H * 0.44))
    mpts = [(box[0] + (box[2] - box[0]) * x, box[1] + (box[3] - box[1]) * y) for x, y in mp['pts']]
    flab = font(FJ, 36)
    labs = []
    for ix, txt in mp['labels']:
        x, y = mpts[ix]; dy = -44 if y > box[1] + 70 else 44
        labs.append((ix, Cap([(txt, flab, (255, 255, 255), 1)], y + dy, cx=min(max(x, 120 + len(txt) * 19), W - 120 - len(txt) * 19))))
    global BLOOM; BLOOM = spec.get('bloom', 0.42)
    motes = Motes(); lift = spec.get('lift', 1.25)
    caps_v = [cv2.VideoCapture(s['f']) for s, _, _ in shots] + [cv2.VideoCapture(ef)]
    starts = [a for _, a, _ in shots] + [body]; durs = [d for _, _, d in shots] + [endd]
    total = int(round(T * FPS))
    skipv = spec.get('reuse_v') and os.path.exists(wd + '/v.mp4')
    p = None if skipv else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', wd + '/v.mp4'], stdin=subprocess.PIPE)
    cur = {}
    def get(k):
        ok, f = caps_v[k].read()
        if not ok: f = cur.get(k)
        cur[k] = f; return f.astype(np.float32)
    for n in range(0 if skipv else total):
        t = n / FPS
        act = [k for k in range(len(starts)) if starts[k] <= t < starts[k] + durs[k] + X]
        fr = None; v = 1
        for k in act:
            g = get(k); lt = t - starts[k]
            if lt > durs[k]:  # 出ていく：寄りながらボケる
                u = ease((lt - durs[k]) / X)
                z = 1 + 0.28 * u * u; g = zblur(g, z, 0.06 * u)
            if lt < X and k > 0:  # 入ってくる：少し寄った所からボケが取れる
                v = ease(lt / X)
                z = 0.86 + 0.14 * v; g = zblur(g, 1 / z if False else 1.0 + 0.0, 0) if False else zblur(g, 1.0 + 0.16 * (1 - v) ** 2, 0.05 * (1 - v))
                fr = g if fr is None else fr * (1 - v) + g * v
            else:
                fr = g if fr is None else fr
        fr = grade(fr, lift)
        if spec.get('motes', 1): motes.draw(fr, t, 0.8 if t < body else 0.5)
        # 1秒目の大きな字（場面1の上・すぐ出る）
        if t < hook_d:
            vg = np.linspace(0, 1, H)[:, None, None]; fr *= 1 - 0.28 * np.exp(-((vg - 0.42) / 0.18) ** 2)
            hook.draw(fr, t + 0.4, hook_d + 0.4, stag=0.02)
        for c0, cd, c in caps:
            if c0 <= t < c0 + cd and t >= hook_d: c.draw(fr, t - c0, cd)
        if t >= e0:
            lt = t - e0; k = ease(lt / 0.7)
            if k > 0.01: fr[:] = fr * (1 - k) + cv2.GaussianBlur(fr, (0, 0), 1 + 16 * k) * k
            fr *= 1 - 0.5 * k
            etag.draw(fr, lt, endd + 1, stag=0.02)
            # 地図の枠（細い線）と線
            if lt > 0.2:
                gk = ease((lt - 0.2) / 0.6)
                cv2.rectangle(fr, box[:2], box[2:], (255 * 0.35 * gk,) * 3, 1, cv2.LINE_AA)
                for gx in range(1, 6):
                    xg = int(box[0] + (box[2] - box[0]) * gx / 6); cv2.line(fr, (xg, box[1]), (xg, box[3]), (255 * 0.12 * gk,) * 3, 1, cv2.LINE_AA)
                for gy in range(1, 4):
                    yg = int(box[1] + (box[3] - box[1]) * gy / 4); cv2.line(fr, (box[0], yg), (box[2], yg), (255 * 0.12 * gk,) * 3, 1, cv2.LINE_AA)
            pr = eout((lt - 0.5) / 1.8)
            hairline(fr, mpts, pr)
            for ix, lc in labs:
                frac = sum(math.dist(mpts[j], mpts[j + 1]) for j in range(ix)) / max(sum(math.dist(mpts[j], mpts[j + 1]) for j in range(len(mpts) - 1)), 1)
                if pr >= frac - 1e-3 and lt > 0.5:
                    x, y = mpts[ix]; cv2.circle(fr, (int(x), int(y)), 9, (255, 255, 255), 2, cv2.LINE_AA)
                    lc.draw(fr, (lt - 0.5) - frac * 1.2, endd + 1, stag=0.015, rise=12)
            ecap.draw(fr, lt - 1.2, endd + 1)
            elines.draw(fr, lt - 1.8, endd + 1, stag=0.012)
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    if p: p.stdin.close(); p.wait()
    # ---------- 音：曲0.20＋声・-14LUFS ----------
    ins = ['-i', wd + '/v.mp4', '-i', spec['bgm']]; fc = ''; n = 0
    for i, s in enumerate(scenes):
        if s.get('vo'):
            ins += ['-i', s['vo']]; ms = int((starts[i] + (0.45 if i else 0.3)) * 1000); fc += f'[{n_in(ins)}:a]adelay={ms}|{ms},aresample=48000[v{n}];'; n += 1
    import wave
    sr = 48000; L = int(T * sr); wz = np.zeros(L, np.float32); rng = np.random.default_rng(1)
    for a in (starts[1:] if spec.get('whoosh') else []):
        nn = int(0.55 * sr); x = rng.standard_normal(nn).astype(np.float32)
        tt = np.linspace(0, 1, nn); env = np.sin(np.pi * tt) ** 2 * np.exp(-2 * tt)
        x = np.convolve(x, np.ones(6) / 6, 'same')  # 少し丸い音
        i0 = int((a - 0.3) * sr)
        if 0 <= i0 < L - nn: wz[i0:i0 + nn] += x * env * 0.09
    with wave.open(wd + '/wz.wav', 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((np.clip(wz, -1, 1) * 32767).astype(np.int16).tobytes())
    ins += ['-i', wd + '/wz.wav']; fc += f'[{n_in(ins)}:a]aresample=48000[v{n}];'; n += 1
    if spec.get('end_vo'):
        ins += ['-i', spec['end_vo']]; ms = int((body + 0.4) * 1000); fc += f'[{n_in(ins)}:a]adelay={ms}|{ms},aresample=48000[v{n}];'; n += 1
    fc += ''.join(f'[v{i}]' for i in range(n)) + f'amix=inputs={n}:normalize=0[vo];[1:a]atrim=0:{T},afade=t=out:st={T - 1.5}:d=1.5,volume=0.20,aresample=48000[b];[b][vo]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5,aresample=48000[a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(T), '-movflags', '+faststart', out], check=True)
    print('ok', out)

if __name__ == '__main__':
    main()
