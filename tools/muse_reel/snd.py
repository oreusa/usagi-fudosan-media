# snd.py ev.json out.wav dur [dist] : fw.py が書いた花火の出来事（打ち上げ・破裂の時刻と大きさ）から効果音を作る（作った音・素材なし）。
# 打ち上げ＝細い「シュー」／破裂＝鋭い立ち上がりの低い「ドン」＋空気の割れる音／遠さの分だけ遅れる／山のこだま2回／はじけ＝細かいパチパチ。
# mixv.py は <dir>/p/aNN.wav があればカットの頭に重ねる。
import sys, json, wave, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000
ev = json.load(open(sys.argv[1])); out = sys.argv[2]; D = float(sys.argv[3]); dist = float(sys.argv[4]) if len(sys.argv) > 4 else 0.35
rng = np.random.default_rng(len(ev) * 31 + int(D * 10))
n = int(D * SR) + SR * 3; y = np.zeros(n)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def put(x, t, g=1.0):
    i = int(t * SR)
    if i >= n or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    m = min(len(x), n - i); y[i:i + m] += x[:m] * g
def boom(R, typ):
    big = np.clip(R / 300, 0.35, 1.4)
    L = int(SR * (1.2 + 0.8 * big)); t = np.arange(L) / SR
    nz = rng.normal(size=L)
    crack = bp(nz, 400, 5000) * np.exp(-t / 0.035) * 0.9           # 空気が割れる「パン」
    body = lp(nz, 260 + 200 / big) * np.exp(-t / (0.35 + 0.35 * big)) * 3.2  # 低いうなり
    f0 = 52 / big ** 0.3; thump = np.sin(2 * np.pi * f0 * t * (1 - 0.2 * t)) * np.exp(-t / 0.22) * 0.9
    att = np.clip(t / 0.003, 0, 1)
    return (crack + body + thump) * att * (0.55 + 0.45 * big) * (0.45 if typ == 'mine' else 1.0)
def whoosh(dur):
    L = int(SR * dur); t = np.arange(L) / SR; nz = rng.normal(size=L)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    return bp(nz, 2500, 7000) * env * 0.05
def crackle(dur):
    L = int(SR * dur); x = np.zeros(L)
    for _ in range(int(dur * 70)):
        i = rng.integers(0, L - 400); c = rng.normal(size=300) * np.exp(-np.arange(300) / 40)
        x[i:i + 300] += c * rng.uniform(0.05, 0.25)
    return bp(x, 1500, 9000)
def chime():
    # 塔の模様が変わる時の光の音（澄んだ鐘＋きらめき）
    L = int(SR * 2.4); t = np.arange(L) / SR; x = np.zeros(L)
    for f, a in ((880, 1.0), (1320, 0.6), (1760, 0.35), (2637, 0.25)):
        x += np.sin(2 * np.pi * f * t) * a * np.exp(-t / (0.9 if f < 1500 else 0.4))
    sh = bp(rng.normal(size=L), 5000, 12000) * np.exp(-t / 0.5) * 0.15
    return (x * 0.25 + sh) * np.clip(t / 0.01, 0, 1)
for e in ev:
    if 'name' in e:
        if e['t'] > 0.05: put(chime(), e['t'], 0.6)
        continue
    put(whoosh(0.7 if e['typ'] != 'mine' else 0.4), e['t_up'] + 0.05)
    b = boom(e['R'], e['typ']); t = e['t_burst'] + dist
    put(b, t); put(lp(b, 900), t + 0.95, 0.30); put(lp(b, 600), t + 1.75, 0.16)  # 山のこだま
    if e['typ'] in ('crackle', 'willow'): put(crackle(1.1), t + 0.9, 0.8)
y = y[:int(D * SR)]
if not np.any(y): y[0] = 1e-6
y[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
pk = np.max(np.abs(y)) or 1; y = y / pk * 0.7
fade = int(0.08 * SR); y[-fade:] *= np.linspace(1, 0, fade)
w = wave.open(out, 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((y * 32767).astype('<i2').tobytes()); w.close(); print('ok', out, len(ev))
