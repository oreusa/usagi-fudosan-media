#!/usr/bin/env python3
"""参考の型（止めて撮る・手前に本物・小さな明朝の地名）の15秒リール。
python3 kata.py spec.json out.mp4
spec: {"cuts":[{"src":"a.png|a.mp4","d":3.2,"z":[1.0,1.045],"ss":0}], "jp":"ひらかたパーク",
       "en":"HIRAKATA PARK · OSAKA JAPAN", "sub":"光の遊園地", "title_to":6.0, "bgm":"x.wav", "vol":0.20,
       "mist":0.10, "xf":0.5}
"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'fonts')


def cover(img):
    h, w = img.shape[:2]
    s = max(W / w, H / h)
    img = cv2.resize(img, (int(round(w * s)) + 2, int(round(h * s)) + 2), interpolation=cv2.INTER_LANCZOS4)
    h, w = img.shape[:2]
    y, x = (h - H) // 2, (w - W) // 2
    return img[y:y + H, x:x + W]


def zoom(img, z, px=0.0, py=0.0, mg=0.0):
    # px/py: 画面の幅・高さに対するずらし（横すべり・上へのティルト）。mg＝そのカットで一番大きいずらし（一定。12/10 前は px ごとに z が変わり寄りが途中で戻っていた）
    z = z * (1 + 2 * mg)
    M = np.float32([[z, 0, (1 - z) * W / 2 - px * W * z], [0, z, (1 - z) * H * 0.55 - py * H * z]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def ease(t):
    # 12/10 owner「カメラ変」：一定の速さ（ジンバルで歩く）。ゆっくり始めて止まる動きはやめる
    return t


def clip_frames(path, n, ss=0, sp=1.0):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', path, '-vf',
           f'setpts=PTS/{sp},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1',
           '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    fr = [np.frombuffer(raw[i * W * H * 3:(i + 1) * W * H * 3], np.uint8).reshape(H, W, 3) for i in range(len(raw) // (W * H * 3))]
    while len(fr) < n:
        fr.append(fr[-1])
    return fr


class Mist:
    def __init__(self, a):
        rng = np.random.default_rng(7)
        n = rng.random((H // 16 + 8, W // 16 + 8)).astype(np.float32)
        n = cv2.resize(n, (W + 256, H + 128), interpolation=cv2.INTER_CUBIC)
        n = cv2.GaussianBlur(n, (0, 0), 60)
        n = (n - n.min()) / (n.max() - n.min())
        g = np.linspace(0, 1, H + 128)[:, None] ** 1.5  # 下ほど濃い
        self.m = (n * g * a).astype(np.float32)
        self.a = a

    def get(self, t):
        x = int(t * 14) % 256
        return self.m[64:64 + H, x:x + W][..., None]


def text_layer(jp, sub, en, spec_y=0.30, ts=1.0):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fj = ImageFont.truetype(os.path.join(FONT, 'ZenKakuGothicNew-Bold.ttf'), int(46 * ts))
    fs = ImageFont.truetype(os.path.join(FONT, 'ZenKakuGothicNew-Bold.ttf'), int(38 * ts))
    fe = ImageFont.truetype(os.path.join(FONT, 'Jost-VF.ttf'), int(22 * ts))
    try:
        fe.set_variation_by_axes([500])
    except Exception:
        pass
    y = int(H * spec_y)

    def spaced(txt, f, y, sp, col):
        ws = [d.textlength(c, font=f) for c in txt]
        tot = sum(ws) + sp * (len(txt) - 1)
        x = (W - tot) / 2
        for c, w in zip(txt, ws):
            d.text((x, y), c, font=f, fill=col)
            x += w + sp
    spaced(jp, fj, y, 4, (255, 255, 255, 250))
    if sub:
        spaced(sub, fs, y + int(78 * ts), 10, (240, 240, 240, 225))
    spaced(en, fe, y + int((130 if sub else 82) * ts), 9, (235, 235, 235, 215))
    sh = im.split()[3].filter(ImageFilter.GaussianBlur(5)).point(lambda v: min(255, v * 0.9))
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shadow.putalpha(sh)
    out = Image.alpha_composite(shadow, im)
    a = np.asarray(out).astype(np.float32) / 255
    return a[..., :3][..., ::-1].copy(), a[..., 3:4].copy()


def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    xf = spec.get('xf', 0.5); nx = int(xf * FPS)
    mist = Mist(spec.get('mist', 0.10)) if spec.get('mist', 0.10) > 0 else None
    trgb, ta = text_layer(spec['jp'], spec.get('sub', ''), spec['en'], spec.get('ty', 0.30), spec.get('ts', 1.0))
    t_to = spec.get('title_to', 6.0)
    seqs = []; caps = []
    for c in spec['cuts']:
        caps.append(text_layer(c['cap'][0], c['cap'][1] if len(c['cap']) > 1 else '', c['cap'][2] if len(c['cap']) > 2 else '', c.get('cy', spec.get('cy', 0.70)), c.get('cs', spec.get('cs', 1.0))) if c.get('cap') else None)
        n = int(c['d'] * FPS) + nx
        z0, z1 = c.get('z', [1.0, 1.04])
        if c['src'].endswith('.mp4'):
            base = clip_frames(c['src'], n, c.get('ss', 0), c.get('sp', 1.0))
            pa = c.get('pan', [0, 0]); ti = c.get('tilt', [0, 0]); mg = max(map(abs, pa + ti))
            fr = [zoom(base[i], z0 + (z1 - z0) * ease(i / (n - 1)), pa[0] + (pa[1] - pa[0]) * ease(i / (n - 1)), ti[0] + (ti[1] - ti[0]) * ease(i / (n - 1)), mg) for i in range(n)]
        else:
            img = cv2.imread(c['src'])
            if 'crop' in c:
                h0, w0 = img.shape[:2]; x, y, cw = c['crop']; ch = cw * w0 * H / W / h0
                img = img[int(y * h0):int((y + ch) * h0), int(x * w0):int((x + cw) * w0)]
            img = cover(img)
            pa = c.get('pan', [0, 0]); ti = c.get('tilt', [0, 0]); mg = max(map(abs, pa + ti))
            on = c.get('on')  # [t0,t1]：青白い電球の光が消えた状態から一斉に点く（同じ絵の光だけを落とす）
            if on:
                f32 = img.astype(np.float32); b, g_, r = f32[..., 0], f32[..., 1], f32[..., 2]
                lum = f32.max(2); m = np.clip((lum - 150) / 80, 0, 1) * np.clip((b - r) / 60 + 0.4, 0, 1)
                m = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)), (0, 0), 3)[..., None]
                off = f32 * (1 - 0.93 * m); off = off * 0.80 + np.array([38, 20, 8], np.float32) * 0.20 * (1 - m)
            hue = c.get('hue')  # [[t,deg],...]：壁に映る光の色だけが時間で替わる（明るい暖色の所だけ）
            if hue:
                hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
                hm = np.clip((hsv[..., 2] - 110) / 80, 0, 1) * np.clip((hsv[..., 1] - 70) / 60, 0, 1) * ((hsv[..., 0] < 32) | (hsv[..., 0] > 170))
                hm = cv2.GaussianBlur(hm.astype(np.float32), (0, 0), 2)[..., None]
                keys = hue
            fr = []
            for i in range(n):
                e = ease(i / (n - 1)); src = img
                if hue:
                    t = i / FPS; dg = float(np.interp(t, [k[0] for k in keys], [k[1] for k in keys]))
                    h2 = hsv.copy(); h2[..., 0] = (h2[..., 0] + dg / 2) % 180; h2[..., 1] = np.minimum(255, h2[..., 1] * 0.85)
                    sh = cv2.cvtColor(h2.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
                    src = np.clip(img.astype(np.float32) * (1 - hm) + sh * hm, 0, 255).astype(np.uint8)
                if on:
                    t = i / FPS; s_ = np.clip((t - on[0]) / max(0.01, on[1] - on[0]), 0, 1); s_ = s_ * s_ * (3 - 2 * s_)
                    src = np.clip(off + (f32 - off) * s_ + (f32 * m * 0.12) * np.exp(-((t - on[1]) / 0.25) ** 2), 0, 255).astype(np.uint8)
                fr.append(zoom(src, z0 + (z1 - z0) * e, pa[0] + (pa[1] - pa[0]) * e, ti[0] + (ti[1] - ti[0]) * e, mg))
        seqs.append(fr)
    tmp = out + '.v.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    k = 0
    for si, fr in enumerate(seqs):
        last = si == len(seqs) - 1
        body = fr if last else fr[:len(fr) - nx]
        start = nx if si > 0 else 0
        for i in range(start, len(body)):
            if caps[si] is not None:
                same = si > 0 and spec['cuts'][si - 1].get('cap') == spec['cuts'][si].get('cap')
                spec['_cap'] = (caps[si], 1.0 if same else min(1.0, (i + 1) / 5.0))
            else:
                spec['_cap'] = None
            emit(p, body[i].astype(np.float32) / 255, k, mist, trgb, ta, t_to, 0, dict(spec, look=spec['cuts'][si].get('look', spec.get('look', 1)), mist_off=spec['cuts'][si].get('raw', 0))); k += 1
        if not last:
            a, b = fr[len(fr) - nx:], seqs[si + 1][:nx]
            for j in range(nx):
                w = (j + 1) / (nx + 1); w = w * w * (3 - 2 * w)
                f = (a[j].astype(np.float32) * (1 - w) + b[j].astype(np.float32) * w) / 255
                emit(p, f, k, mist, trgb, ta, t_to, 0, spec); k += 1
    p.stdin.close(); p.wait()
    T = k / FPS
    fade = f'afade=t=in:d=0.6,afade=t=out:st={T - 1.5:.2f}:d=1.5'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', spec['bgm'], '-filter_complex',
                    f"[1:a]atrim=0:{T:.2f},volume={spec.get('vol', 0.20)},{fade},loudnorm=I=-16[a];[0:v]fade=t=out:st={T - 0.6:.2f}:d=0.6[v]",
                    '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    os.remove(tmp)
    print(out, f'{T:.2f}s', k)


def emit(p, f, k, mist, trgb, ta, t_to, _n, spec):
    t = k / FPS
    if mist is not None:
        m = mist.get(t)
        f = f * (1 - m) + m * 0.82
    # 12/9 測った結果：参考は光の芯が白に近く（白の点190〜220）・細部はやわらかい（くっきり度300〜600）。AIの絵は光が眠く・ざらざら
    if spec.get('look', 1):
        sf = spec.get('soft', 1.5)
        if sf > 0: f = cv2.addWeighted(f, 0.45, cv2.GaussianBlur(f, (0, 0), sf), 0.55, 0)
        L = f.max(axis=2, keepdims=True)
        m = np.clip((L - 0.30) / 0.40, 0, 1); m = m * m * (3 - 2 * m)
        f = f * (1 + spec.get('hi', 0.7) * m)
        g = cv2.GaussianBlur(f * m, (0, 0), 18)
        f = 1 - (1 - f) * (1 - spec.get('glow', 0.4) * g)
    # 少しだけ持ち上げる（暗部を潰さない）
    f = np.clip(f * spec.get('gain', 1.0) + spec.get('lift', 0.0), 0, 1)
    if spec.get('_cap'):
        (cr, ca), a_ = spec['_cap']
        # 字の後ろだけ少し沈める（明るい絵でも2段目まで読めるように）
        bm = cv2.GaussianBlur(ca, (0, 0), 38)
        bm = bm[..., None] if bm.ndim == 2 else bm
        f = f * (1 - np.clip(bm * 2.2, 0, 0.55) * a_)
        f = f * (1 - ca * a_) + cr * ca * a_
    if t < t_to:
        a = min(1, max(0, (t - 0.4) / 0.9)) * min(1, max(0, (t_to - t) / 0.8))
        rise = (1 - min(1, max(0, (t - 0.4) / 0.9))) * 10
        tr, tal = trgb, ta
        if rise > 0.5:
            M = np.float32([[1, 0, 0], [0, 1, rise]])
            tr = cv2.warpAffine(trgb, M, (W, H)); tal = cv2.warpAffine(ta, M, (W, H))[..., None]
        f = f * (1 - tal * a) + tr * tal * a
    p.stdin.write((f * 255 + 0.5).astype(np.uint8).tobytes())


if __name__ == '__main__':
    main()
