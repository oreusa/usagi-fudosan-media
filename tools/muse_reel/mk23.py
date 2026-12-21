# mk23.py <r> <out.mp4> : kata-1223 の組み立て（全カット閃の動く動画・曲の拍で切る・2カットで声1文）
# H（既定 /tmp/h23）の m/<名>.mp4 を使う。曲 tools/brand/reel_bgm.m4a の拍（librosa）にカットの頭を合わせる。
# 12/21 owner「改善点は？」→ v2：0秒に大きなつかみの字（太いゴシック）・字幕も太く大きく速く出す・群の2カットは必ず別の映像・
#   1カットは最大4拍・案内は4.5秒で後ろの映像は動いたまま・群の頭に小さな「シュッ」。
import os, sys, json, math, wave, subprocess as sp
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = '/home/user/usagi-fudosan-media'; H = os.environ.get('H', '/tmp/h23'); r, OUT = sys.argv[1], sys.argv[2]
W = f'{H}/{r}'; os.makedirs(f'{W}/p', exist_ok=True)
FB = f'{R}/links/assets/ZenKakuGothicNew-Bold.ttf'
VO = {'nb': 'shots/voice/nunobiki-1223', 'gm': 'shots/voice/garasu-1223'}[r]
M = lambda n: f'{H}/m/{n}b.mp4' if os.path.exists(f'{H}/m/{n}b.mp4') else f'{H}/m/{n}.mp4'  # 差し替え（nb-06b 等）が届いていれば使う
# 群＝(声の番号, [(動画, 元の何秒から, 字幕), (動画, 秒, 字幕)])。字幕 None＝前の字幕を続ける。群の2カットは別の映像・隣の群とも続けない。
G = {'nb': [
    (0, [('nb-05', 0.8, None), ('nb-01', 1.0, None)]),
    (1, [('nb-09', 2.5, '電球 約1,600球'), ('nb-05', 3.4, None)]),
    (2, [('nb-02', 0.0, '神戸クリスマスマーケット'), ('nb-03', 1.0, None)]),
    (3, [('nb-08', 0.0, 'ロープウェイから360度の夜景'), ('nb-02', 2.8, None)]),
    (4, [('nb-07', 0.0, '展望プラザ 標高約400m'), ('nb-08', 3.2, None)]),
    (5, [('nb-06', 3.0, 'グリューワイン 900円'), ('nb-07', 3.0, None)]),
    (6, [('nb-04', 0.5, '12/28まで 毎日21:00まで'), ('nb-03', 3.0, None)]),
    (7, [('nb-09', 0.0, 'ロープウェイ上り最終 20:15'), ('nb-01', 3.3, None)])],
  'gm': [
    (0, [('gm-01', 0.3, None), ('gm-09', 3.0, None)]),
    (1, [('gm-03', 0.2, '約15万粒のクリスタル・ガラス'), ('gm-08', 0.5, None)]),
    (2, [('gm-02', 0.0, '開館30周年'), ('gm-03', 3.0, None)]),
    (3, [('gm-06', 0.0, '夜の特別営業は きょうから3日'), ('gm-01', 3.0, None)]),
    (4, [('gm-05', 1.0, '12/25まで 19:00まで'), ('gm-02', 2.8, None)]),
    (5, [('gm-04', 0.5, '日が暮れた森と水面'), ('gm-06', 2.8, None)]),
    (6, [('gm-08', 2.8, '最終入館18:30・再入館OK'), ('gm-05', 3.0, None)]),
    (7, [('gm-04', 3.0, '暖かくして'), ('gm-09', 1.0, None)])]}[r]
if r == 'nb' and os.path.exists(f'{H}/m/nb-10.mp4'): G[3] = (3, [('nb-10', 0.5, 'ロープウェイから360度の夜景'), ('nb-02', 2.8, None)])
if r == 'gm' and os.path.exists(f'{H}/m/gm-10.mp4'): G[6] = (6, [('gm-10', 0.5, '最終入館18:30・再入館OK'), ('gm-05', 3.0, None)])
if r == 'gm' and os.path.exists(f'{H}/m/gm-07b.mp4'): G[7] = (7, [('gm-04', 3.0, '暖かくして'), ('gm-07', 2.5, None)])
HOOK = {'nb': ["神戸の山の上に", "25mの光のツリー", "布引ハーブ園・12/28（月）まで"],
        'gm': ["箱根の森に", "ガラスのツリー", "夜の特別営業は 12/23〜25だけ"]}[r]
GUIDE = {'nb': ("神戸クリスマスマーケット2026", ["〜12/28（月）毎日 9:30〜21:00", "ロープウェイ上り最終 20:15", "大人 往復3,300円", "小人 往復1,650円", "新神戸駅から歩いて約5分", "変更のことあり・公式で確かめて"]),
         'gm': ("箱根ガラスの森美術館", ["12/23（水）〜25（金）は19:00まで", "最終入館18:30・当日は再入館OK", "入館料 大人1,800円", "高大1,300円・小中600円", "強羅駅からバス約15分", "ツリーは1/11（月・祝）まで・変更あり"])}[r]
ED = 4.5
def dur(f): w = wave.open(f); return w.getnframes() / w.getframerate()
bw = f'{H}/bgm22.wav'
if not os.path.exists(bw): sp.run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.2', '-t', '60', '-i', f'{R}/tools/brand/reel_bgm.m4a', '-ac', '1', '-ar', '22050', bw], check=True)
import librosa
y, srr = librosa.load(bw, sr=22050); _, B = librosa.beat.beat_track(y=y, sr=srr, units='time'); B = list(B)
P = float(np.median(np.diff(B)))
def beat_after(t):
    for b in B:
        if b >= t - 1e-3: return b
    return B[-1] + P * math.ceil((t - B[-1]) / P)
cuts = []; voices = []; gstart = []; t = 0.0
for vi, pair in G:
    vd = dur(f'{R}/{VO}/20-{vi:02d}.wav'); g0 = t; gstart.append(g0)
    need = vd + (0.25 if vi == 0 else 0.4)
    end = beat_after(g0 + need)
    if end - g0 < 2.2: end = beat_after(g0 + 2.2)
    mid = beat_after(g0 + (end - g0) / 2 - 0.15)
    if mid - g0 > 4 * P + 0.05: mid = beat_after(g0 + 4 * P - 0.05)
    voices.append((f'{R}/{VO}/20-{vi:02d}.wav', g0 + (0.05 if vi == 0 else 0.15), end - 0.05))
    for k, (n, s0, cap) in enumerate(pair):
        a, b = (g0, mid) if k == 0 else (mid, end)
        cuts.append(dict(n=n, s0=s0, d=round(b - a, 3), j=cap, g=vi))
    t = end
# つかみの字（0秒から・群0の終わりまで）
im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
def cline(y, s, fs, fill, sw):
    f = ImageFont.truetype(FB, fs); w = d.textlength(s, font=f)
    d.text(((1080 - w) / 2, y), s, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0, 200))
for k, s in enumerate(HOOK[:2]):
    fs = 118
    while ImageFont.truetype(FB, fs).getlength(s) > 980: fs -= 4
    cline(250 + k * 150, s, fs, (255, 255, 255, 255), 7)
fs = 52
while ImageFont.truetype(FB, fs).getlength(HOOK[2]) > 960: fs -= 2
cline(560, HOOK[2], fs, (255, 232, 170, 255), 5)
im.save(f'{W}/hook.png')
g0end = gstart[1]
segs = []; JOB = []
# 24→30 は 0.8 倍速で1コマずつ（settb=1/30,setpts=N）。framerate の混ぜ・minterpolate は5コマ周期の跳ね、setpts=1.25*PTS は丸めで重複コマ
VF = 'settb=1/30,setpts=N,fps=30,scale=1080:1920:flags=lanczos,eq=gamma=1.05:saturation=1.08,unsharp=5:5:0.5'
tt = 0.0
for i, c in enumerate(cuts):
    src = M(c['n']); s0 = min(c['s0'], max(0, 5.0 - c['d'] * 0.8 - 0.05)); p = f'{W}/p/c{i+1:02d}.mp4'
    base = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{s0:.3f}', '-t', f'{c["d"]*0.8+0.1:.3f}', '-i', src]
    if tt < g0end - 0.01:  # 群0のカットにつかみの字を焼く
        en = g0end - tt - 0.2
        fc = f'[0:v]{VF}[b];[1:v]format=rgba,fade=t=out:st={max(0.1, en - 0.25):.2f}:d=0.25:alpha=1[h];[b][h]overlay=0:0:shortest=1'
        JOB.append(base + ['-loop', '1', '-t', f'{c["d"]+0.1:.3f}', '-i', f'{W}/hook.png', '-an', '-filter_complex', fc,
                           '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', p])
    else:
        JOB.append(base + ['-an', '-vf', VF, '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', p])
    tt += c['d']
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(int(os.environ.get('NJ', '4'))) as ex: list(ex.map(lambda a: sp.run(a, check=True), JOB))
for i, c in enumerate(cuts):
    seg = {'f': f'{W}/p/c{i+1:02d}.mp4', 'd': c['d'], 'cut': i > 0}
    if c['j']:
        j = c['j']; fs = 76
        while ImageFont.truetype(FB, fs).getlength(j) * 1.12 > 980: fs -= 2
        nxt = cuts[i + 1] if i + 1 < len(cuts) else None
        seg.update(j=j, fs=fs, ext=(nxt['d'] if nxt and nxt['j'] is None else 0))
    segs.append(seg)
# 案内：最後のカットの映像を動かしたまま少し暗くぼかし、上に字
last = cuts[-1]; bg = f'{W}/p/ed-bg.mp4'
sp.run(['ffmpeg', '-v', 'error', '-y', '-i', M(last['n']), '-an', '-vf',
        'settb=1/30,setpts=N,fps=30,scale=1080:1920,boxblur=10:1,eq=brightness=-0.08:saturation=0.9,tpad=stop_mode=clone:stop_duration=2', '-t', f'{ED+0.2}',
        '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', bg], check=True)
top, L = GUIDE; im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle([(60, 470), (1020, 1400)], 36, fill=(0, 0, 0, 140))
def gl(y, s, fs, fill):
    f = ImageFont.truetype(FB, fs); w = d.textlength(s, font=f); d.text(((1080 - w) / 2, y), s, font=f, fill=fill)
fz = 66
while ImageFont.truetype(FB, fz).getlength(top) > 900: fz -= 2
gl(530, top, fz, (255, 232, 170, 255)); d.line([(240, 640), (840, 640)], fill=(255, 232, 170, 200), width=3)
for k, s in enumerate(L):
    fz = 56
    while ImageFont.truetype(FB, fz).getlength(s) > 900: fz -= 2
    gl(690 + k * 112, s, fz, (255, 255, 255, 255))
im.save(f'{W}/guide.png')
ed = f'{W}/p/ed.mp4'
sp.run(['ffmpeg', '-v', 'error', '-y', '-i', bg, '-loop', '1', '-t', f'{ED}', '-i', f'{W}/guide.png', '-filter_complex',
        '[1:v]format=rgba,fade=t=in:st=0:d=0.2:alpha=1[g];[0:v][g]overlay=0:0:shortest=1', '-t', f'{ED}', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', ed], check=True)
segs.append({'f': ed, 'd': ED, 'cut': True})
json.dump({'segs': segs, 'cy': 0.14, 'cap_b': 0.7, 'cap_bw': 5, 'font': FB, 'cap_in': 0.08, 'cap_step': 0.02, 'cap_fade': 0.2}, open(f'{W}/spec.json', 'w'), ensure_ascii=False, indent=0)
os.chdir(R); sp.run(['python3', 'tools/muse_reel/build6.py', f'{W}/spec.json', f'{W}/v.mp4'], check=True)
T = sum(s['d'] for s in segs)
for f, a, lim in voices:
    e = a + dur(f); print(f'{os.path.basename(f)} {a:.2f}-{e:.2f} (limit {lim:.2f})')
    if e > lim: sys.exit('声がはみ出す ' + f)
# シュッ（群の頭・案内の頭）：2.5kHz あたりの白い雑音 0.32 秒
sr = 48000; n = int(0.32 * sr); rng = np.random.default_rng(7); x = rng.standard_normal(n)
env = np.sin(np.linspace(0, np.pi, n)) ** 2; X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / sr)
X *= np.exp(-((np.log(fr + 1) - np.log(2500)) ** 2) / 0.8); x = np.fft.irfft(X, n) * env; x = x / np.abs(x).max() * 0.25
wf = wave.open(f'{W}/whoosh.wav', 'w'); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((x * 32767).astype(np.int16).tobytes()); wf.close()
sfx = [g - 0.12 for g in gstart[1:]] + [T - ED - 0.12]
IN = []; FC = ''; Ls = ''
for k, (f, a, _) in enumerate(voices):
    ms = int(a * 1000); IN += ['-i', f]; FC += f'[{k+1}:a]aresample=48000,adelay={ms}|{ms},apad[v{k}];'; Ls += f'[v{k}]'
nv = len(voices); Ss = ''
for k, a in enumerate(sfx):
    ms = int(a * 1000); IN += ['-i', f'{W}/whoosh.wav']; FC += f'[{nv+k+1}:a]aresample=48000,adelay={ms}|{ms},apad[s{k}];'; Ss += f'[s{k}]'
FC += f'{Ls}amix=inputs={nv}:normalize=0:duration=first[vo];{Ss}amix=inputs={len(sfx)}:normalize=0:duration=first[sx];[0:a]volume=0.22[b];[b][sx][vo]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5,aresample=48000[a]'
sp.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/v.mp4', *IN, '-filter_complex', FC, '-map', '0:v', '-map', '[a]', '-t', f'{T:.2f}', '-c:v', 'libx264', '-crf', '20', '-preset', 'slow',
        '-maxrate', '12M', '-bufsize', '24M', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True)
json.dump({'cuts': cuts, 'beat': P, 'total': T}, open(f'{W}/plan.json', 'w'), ensure_ascii=False, indent=0)
print('ok', OUT, round(T, 2), 'cuts', len(cuts), [round(float(c['d']), 2) for c in cuts])
