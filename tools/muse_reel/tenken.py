# tenken.py <記号> <動画.mp4>  出す前の点検（12/31 12:57 owner「自己改善しておけ」）。!! が出たら直してから見せる。
#  動き＝1/6秒ごとの差÷絵の細かさ（大きいほど速い。細かい絵が速く見えないように割る）／字の下＝字を置く帯の細かさ（建物や枝の上だと読みにくい）／明るさ＝字の帯の明るさ（白い字）／つなぎ＝前のカットとの明るさの差／似た絵＝前のカットと構図が近い
import sys, os, json, subprocess as sp
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
key, mp4 = sys.argv[1:3]; C = json.load(open(f'{R}/tools/muse_reel/tabi.json'))[key]; H = C['H']
B = [0, 3.23, 6.55, 9.87, 13.21, 16.53, 19.83, 23.15, 28.0]; w, h = 108, 192
def frames(f, vf): return np.frombuffer(sp.check_output(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'{vf},scale={w}:{h},format=gray', '-f', 'rawvideo', '-']), np.uint8).reshape(-1, h, w).astype(float)
bad = 0; prev = None
for k, (n, c) in enumerate(C['c']):
    f = f'{H}/tabi-{key}/c{k:02d}.mp4'; v = frames(f, 'fps=6'); m = np.abs(np.diff(v, axis=0)).mean() / max(3, np.hypot(np.diff(v, axis=2)[:, :-1], np.diff(v, axis=1)[:, :, :-1]).mean()); a = v.mean(0); mid = v[len(v) // 2]; w_ = []
    top = {0: 600 + C.get('ty', 0), 7: 800 + C.get('dy', 0)}.get(k, C.get('cy', {}).get(n, 1270) if c else None)
    s = ''
    if top is not None:
        hh = {0: 660, 7: 420}.get(k, 110); z = mid[int(top / 10):int((top + hh) / 10), 7:101]
        e = np.abs(np.diff(z, axis=1)).mean(); l = z.mean(); s = f' 字の下 {e:4.1f} 明 {l:3.0f}'
        if e > 9: w_.append('字の下が細かい')
        if l > 170: w_.append('字の下が明るい')
    if m > .78: w_.append('動きが速い')
    if prev is not None:
        j = abs(v[0].mean() - prev[-1].mean()); r = np.corrcoef(v[0].ravel(), prev[-1].ravel())[0, 1]; s += f' つなぎ {j:3.0f} 似 {r:4.2f}'
        if j > 60 and k not in C.get('xf', []): w_.append('明るさが急に変わる')
        if r > 0.8: w_.append('前と似た絵')
    bad += len(w_); prev = v; print(f'{k} {n} 動き {m:4.2f}{s} {c or ""}', '!! ' + '・'.join(w_) if w_ else '')
d = {l.split(',')[0]: float(l.split(',')[1]) for l in sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,duration', '-of', 'csv=p=0', mp4], text=True).split()}
if abs(d['video'] - 28.04) > .05 or abs(d['audio'] - 28.026) > .01: bad += 1; print('!! 長さ', d)
print('点検', '直す所', bad)
