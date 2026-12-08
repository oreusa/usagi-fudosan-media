# mixw.py <dir> <out.mp4> : mk12 の spec（"cut"＝つなぎ目なし／無し＝0.8秒の重ね）に声を置いて混ぜる。声は行の頭から0.25秒（冒頭Bの1文目は0.3秒）。
import sys, json, wave, subprocess, os
K, OUT = sys.argv[1], sys.argv[2]; X = 0.8
segs = json.load(open(f'{K}/spec.json'))['segs']
st = [0.0]; t = segs[0]['d']
for s in segs[1:]:
    a = t if s.get('cut') else t - X; st.append(a); t = a + s['d']
L = t
def dur(f): w = wave.open(f); return w.getnframes() / w.getframerate()
plan = []; end = 0; vi = [i for i, s in enumerate(segs) if s.get('v')]
for n, i in enumerate(vi):
    f = segs[i]['v'][0]; a = 0.3 if st[i] == 0 else st[i] + (1.0 if i == len(segs) - 1 else 0.25)
    a = max(a, end + 0.2); end = a + dur(f); plan.append((f, a))
    lim = (st[vi[n + 1]] + 0.3) if n + 1 < len(vi) else L - 0.4
    print(f'{os.path.basename(f)} {a:.2f}-{end:.2f} (limit {lim:.2f})')
    if end > lim: sys.exit(f'声がはみ出す: {f}')
subprocess.run(['python3', 'tools/muse_reel/build6.py', f'{K}/spec.json', f'{K}/v.mp4'], check=True)
IN = []; FC = ''; Ls = ''
for k, (f, a) in enumerate(plan):
    ms = int(a * 1000); IN += ['-i', f]; FC += f'[{k+1}:a]aresample=48000,adelay={ms}|{ms},apad[v{k}];'; Ls += f'[v{k}]'
FC += f'{Ls}amix=inputs={len(plan)}:normalize=0:duration=first[vo];[0:a]volume=0.20[b];[b][vo]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5,aresample=48000[a]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{K}/v.mp4', *IN, '-filter_complex', FC, '-map', '0:v', '-map', '[a]', '-t', f'{L:.2f}', '-c:v', 'libx264', '-crf', '20', '-preset', 'slow',
                '-maxrate', '12M', '-bufsize', '24M', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True)
print('ok', OUT, round(L, 2))
