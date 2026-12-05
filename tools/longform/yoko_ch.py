#!/usr/bin/env python3
"""横長の長尺の1章（1920×1080）を、横長の絵と声から作る（閃を使わない形・12/5〜）。
使い方: python3 tools/longform/yoko_ch.py <章.json> <作業dir> <出来.mp4>
章.json = {"voice_dir": "shots/voice/<名>", "segs": [{"img": "絵.png", "lines": [0], "seed": 3}, ...]}
1枚ごとに hikari_ugoki.py（灯りのまたたき＋ゆっくり寄るカメラ）で動かし、0.8秒の溶けでつなぐ。声は lines の順に置く。"""
import json, sys, os, subprocess
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def sh(c): subprocess.run(c, shell=True, check=True)
def dur(f): return float(subprocess.check_output(f'ffprobe -v error -show_entries format=duration -of csv=p=0 "{f}"', shell=True))
C = json.load(open(sys.argv[1])); D = sys.argv[2]; OUT = os.path.abspath(sys.argv[3]); os.makedirs(D, exist_ok=True)
V = os.path.join(R, C['voice_dir']); XF, LEAD, GAP, TAIL = 0.8, 1.0, 0.7, 1.1
env = dict(os.environ, HU_W='1920', HU_H='1080')
starts, segd, t0, files = [], [], 0.0, []
for k, s in enumerate(C['segs']):
    ds = [dur(f'{V}/20-{i:02d}.wav') for i in s['lines']]
    d = LEAD + sum(ds) + GAP * (len(ds) - 1) + TAIL
    t = t0 + LEAD
    for i, x in zip(s['lines'], ds): starts.append((i, t)); t += x + GAP
    f = f'{D}/s{k}.mp4'; files.append(f); segd.append(d)
    if not os.path.exists(f):
        subprocess.run(['python3', f'{R}/tools/muse_reel/hikari_ugoki.py', s['img'], str(d), f, str(s.get('seed', k + 3))], env=env, check=True)
    t0 += d - XF
total = sum(segd) - XF * (len(segd) - 1)
# 絵をつなぐ
fc, last, off = '', '0:v', 0.0
for k in range(1, len(files)):
    off += segd[k - 1] - XF; fc += f'[{last}][{k}:v]xfade=fade:duration={XF}:offset={off:.3f}[x{k}];'; last = f'x{k}'
ins = ' '.join(f'-i {f}' for f in files)
sh(f'ffmpeg -v error -y {ins} -filter_complex "{fc}[{last}]fade=in:d=0.5,fade=out:st={total-0.6:.3f}:d=0.6,format=yuv420p[v]" -map "[v]" -c:v libx264 -crf 18 -preset veryfast -r 30 {D}/v.mp4')
# 声と曲
sh(f'python3 {R}/tools/brand/bgm_bed.py {int(total)+2} {D}/bg.wav >/dev/null')
vin = ' '.join(f'-i {V}/20-{i:02d}.wav' for i, _ in starts)
fa = ''.join(f'[{n+1}:a]aresample=48000,adelay={int(t*1000)}:all=1[a{n}];' for n, (_, t) in enumerate(starts))
nb = len(starts) + 1
fa += f'[{nb}:a]aresample=48000,volume=0.35,afade=in:d=1,afade=out:st={total-1.5:.3f}:d=1.5[bg];'
fa += ''.join(f'[a{n}]' for n in range(len(starts))) + f'[bg]amix=inputs={len(starts)+1}:normalize=0:duration=longest,volume=9dB,alimiter=limit=0.89,atrim=0:{total:.3f},aformat=channel_layouts=stereo[a]'
sh(f'ffmpeg -v error -y -i {D}/v.mp4 {vin} -i {D}/bg.wav -filter_complex "{fa}" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -t {total:.3f} {OUT}')
print('ok', OUT, round(total, 1), 'starts', [(i, round(t, 1)) for i, t in starts])
