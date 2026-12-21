# mk23.py <r> <out.mp4> : kata-1223 の組み立て（全カット閃の動く動画・曲の拍で切る・2カットで声1文）
# H（既定 /tmp/h23）の m/<名>.mp4 を使う。曲 tools/brand/reel_bgm.m4a の拍（librosa）にカットの頭を合わせる。
import os, sys, json, math, wave, subprocess as sp
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = '/home/user/usagi-fudosan-media'; H = os.environ.get('H', '/tmp/h23'); r, OUT = sys.argv[1], sys.argv[2]
W = f'{H}/{r}'; os.makedirs(f'{W}/p', exist_ok=True); F = f'{R}/tools/reel-mv/mincho.ttf'
VO = {'nb': 'shots/voice/nunobiki-1223', 'gm': 'shots/voice/garasu-1223'}[r]
# 群＝(声の番号, [(動画, 元の何秒から, 字幕), (動画, 秒, 字幕)])。字幕が None なら前の字幕を続ける。
G = {'nb': [
    (0, [('nb-05', 0.8, '神戸・布引ハーブ園'), ('nb-01', 1.0, '12/28（月）まで')]),
    (1, [('nb-09', 2.5, '高さ25m・電球 約1,600球'), ('nb-05', 3.4, None)]),
    (2, [('nb-02', 0.0, '神戸クリスマスマーケット'), ('nb-02', 2.8, None)]),
    (3, [('nb-08', 0.0, 'ロープウェイから360度の夜景'), ('nb-08', 3.2, None)]),
    (4, [('nb-07', 0.0, '展望プラザ 標高約400m'), ('nb-07', 3.0, None)]),
    (5, [('nb-06', 0.5, 'グリューワイン 900円'), ('nb-06', 3.0, None)]),
    (6, [('nb-03', 1.0, '12/28まで 毎日9:30〜21:00'), ('nb-04', 1.5, None)]),
    (7, [('nb-09', 0.0, 'ロープウェイ上り最終 20:15'), ('nb-01', 3.3, None)])],
  'gm': [
    (0, [('gm-01', 0.3, '箱根ガラスの森'), ('gm-01', 3.0, '夜の特別営業 12/23〜25')]),
    (1, [('gm-03', 0.2, '約15万粒のクリスタル・ガラス'), ('gm-03', 3.0, None)]),
    (2, [('gm-09', 0.0, '高さ約10m・開館30周年'), ('gm-09', 3.0, None)]),
    (3, [('gm-08', 0.5, '夜の特別営業は きょうから3日'), ('gm-02', 0.0, None)]),
    (4, [('gm-06', 0.0, '12/25まで 19:00まで'), ('gm-02', 2.8, None)]),
    (5, [('gm-06', 2.8, '森と水面が もうひとつの景色に'), ('gm-04', 0.5, None)]),
    (6, [('gm-04', 3.0, '最終入館18:30・当日は再入館OK'), ('gm-05', 1.0, None)]),
    (7, [('gm-07', 0.0, '日が暮れると急に冷えます'), ('gm-07', 3.0, None)])]}[r]
GUIDE = {'nb': ("神戸クリスマスマーケット2026", ["〜12/28（月）毎日 9:30〜21:00", "ロープウェイ上り最終 20:15", "大人 往復3,300円", "小人 往復1,650円", "新神戸駅から歩いて約5分", "変更のことあり・公式で確かめて"]),
         'gm': ("箱根ガラスの森美術館", ["12/23（水）〜25（金）は19:00まで", "最終入館18:30・当日は再入館OK", "入館料 大人1,800円", "高大1,300円・小中600円", "強羅駅からバス約15分", "ツリーは1/11（月・祝）まで・変更あり"])}[r]
ED = 5.6
def dur(f): w = wave.open(f); return w.getnframes() / w.getframerate()
# 拍：曲の頭 0.2 秒を飛ばした所が 0（bgm_bed.py と同じ）
bw = f'{H}/bgm22.wav'
if not os.path.exists(bw): sp.run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.2', '-t', '60', '-i', f'{R}/tools/brand/reel_bgm.m4a', '-ac', '1', '-ar', '22050', bw], check=True)
import librosa
y, srr = librosa.load(bw, sr=22050); _, B = librosa.beat.beat_track(y=y, sr=srr, units='time'); B = list(B)
P = float(np.median(np.diff(B)))
def beat_after(t):  # t 以上で一番近い拍
    for b in B:
        if b >= t - 1e-3: return b
    return B[-1] + P * math.ceil((t - B[-1]) / P)
cuts = []; voices = []; t = 0.0
for vi, pair in G:
    vd = dur(f'{R}/{VO}/20-{vi:02d}.wav'); g0 = t
    need = vd + 0.55; nb_ = max(4, math.ceil(need / P))
    mid = beat_after(g0 + P * (nb_ // 2) - 0.05); end = beat_after(g0 + need)
    if end - g0 < 2.2: end = beat_after(g0 + 2.2)
    if mid - g0 < 1.0: mid = beat_after(g0 + 1.0)
    voices.append((f'{R}/{VO}/20-{vi:02d}.wav', g0 + 0.25, end - 0.1))
    for k, (n, s0, cap) in enumerate(pair):
        a, b = (g0, mid) if k == 0 else (mid, end)
        cuts.append(dict(n=n, s0=s0, d=round(b - a, 3), j=cap))
    t = end
# カットを作る（等速・24→30 は framerate で混ぜる・色を少し上げる）
segs = []; JOB = []
# 24→30 は 0.8 倍速で1コマずつ（setpts 1.25）。framerate の混ぜ・minterpolate だと5コマおきに跳ねが出た（dif の周期）
VF = 'settb=1/30,setpts=N,fps=30,scale=1080:1920:flags=lanczos,eq=gamma=1.05:saturation=1.08,unsharp=5:5:0.5'
for i, c in enumerate(cuts):
    src = f'{H}/m/{c["n"]}.mp4'; L = 5.0; s0 = min(c['s0'], max(0, L - c['d'] * 0.8 - 0.05)); p = f'{W}/p/c{i+1:02d}.mp4'
    if not os.path.exists(p) or os.environ.get('RE'):
        JOB.append(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s0:.3f}', '-i', src, '-t', f'{c["d"]*0.8+0.1:.3f}', '-an', '-vf', VF,
                    '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', p])
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(int(os.environ.get('NJ', '4'))) as ex: list(ex.map(lambda a: sp.run(a, check=True), JOB))
for i, c in enumerate(cuts):
    p = f'{W}/p/c{i+1:02d}.mp4'
    seg = {'f': p, 'd': c['d'], 'cut': i > 0}
    if c['j']:
        j = c['j']; fs = 84
        while ImageFont.truetype(F, fs).getlength(j) * 1.12 > 960: fs -= 2
        nxt = cuts[i + 1] if i + 1 < len(cuts) else None
        seg.update(j=j, fs=fs, ext=(nxt['d'] if nxt and nxt['j'] is None else 0))
    segs.append(seg)
# 案内：最後のカットの続きを半分の速さで暗くぼかし、上に字
last = cuts[-1]; bg = f'{W}/p/ed-bg.mp4'
sp.run(['ffmpeg', '-v', 'error', '-y', '-ss', '0', '-i', f'{H}/m/{last["n"]}.mp4', '-an', '-vf',
        f'setpts=2.0*PTS,scale=1080:1920,framerate=fps=30,boxblur=18:2,eq=brightness=-0.10:saturation=0.85,tpad=stop_mode=clone:stop_duration=6', '-t', f'{ED+0.2}',
        '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', bg], check=True)
top, L = GUIDE; im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
def ctext(y, s, fs, fill=(255, 255, 255, 255)):
    f = ImageFont.truetype(F, fs); w = d.textlength(s, font=f)
    d.text(((1080 - w) / 2 + 2, y + 3), s, font=f, fill=(0, 0, 0, 150)); d.text(((1080 - w) / 2, y), s, font=f, fill=fill)
d.rectangle([(70, 500), (1010, 1420)], fill=(0, 0, 0, 120)); ctext(560, top, 70, (255, 236, 190, 255)); d.line([(260, 672), (820, 672)], fill=(255, 236, 190, 200), width=2)
for k, s in enumerate(L):
    fz = 60
    while ImageFont.truetype(F, fz).getlength(s) > 900: fz -= 2
    ctext(720 + k * 110, s, fz)
im.save(f'{W}/guide.png')
ed = f'{W}/p/ed.mp4'
sp.run(['ffmpeg', '-v', 'error', '-y', '-i', bg, '-loop', '1', '-t', f'{ED}', '-i', f'{W}/guide.png', '-filter_complex',
        '[1:v]format=rgba,fade=t=in:st=0:d=0.35:alpha=1[g];[0:v][g]overlay=0:0:shortest=1', '-t', f'{ED}', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', ed], check=True)
segs.append({'f': ed, 'd': ED, 'cut': True})
json.dump({'segs': segs, 'cy': 0.13, 'cap_b': 0.45, 'cap_bw': 3}, open(f'{W}/spec.json', 'w'), ensure_ascii=False, indent=0)
os.chdir(R); sp.run(['python3', 'tools/muse_reel/build6.py', f'{W}/spec.json', f'{W}/v.mp4'], check=True)
T = sum(s['d'] for s in segs)
for f, a, lim in voices:
    e = a + dur(f); print(f'{os.path.basename(f)} {a:.2f}-{e:.2f} (limit {lim:.2f})')
    if e > lim: sys.exit('声がはみ出す ' + f)
IN = []; FC = ''; Ls = ''
for k, (f, a, _) in enumerate(voices):
    ms = int(a * 1000); IN += ['-i', f]; FC += f'[{k+1}:a]aresample=48000,adelay={ms}|{ms},apad[v{k}];'; Ls += f'[v{k}]'
FC += f'{Ls}amix=inputs={len(voices)}:normalize=0:duration=first[vo];[0:a]volume=0.22[b];[b][vo]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5,aresample=48000[a]'
sp.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/v.mp4', *IN, '-filter_complex', FC, '-map', '0:v', '-map', '[a]', '-t', f'{T:.2f}', '-c:v', 'libx264', '-crf', '20', '-preset', 'slow',
        '-maxrate', '12M', '-bufsize', '24M', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True)
json.dump({'cuts': cuts, 'beat': P, 'total': T}, open(f'{W}/plan.json', 'w'), ensure_ascii=False, indent=0)
print('ok', OUT, round(T, 2), 'cuts', len(cuts), [c['d'] for c in cuts])
