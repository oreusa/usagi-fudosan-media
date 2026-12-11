# mixv.py <dir> <out.mp4> : spec.json の各カットの "v"（声のwavのリスト）を、そのカットの頭から順に置いて混ぜる。
# 1カット目の1つ目の声は表紙の終わり（4.6秒）から。最後の案内の声は案内が始まって1.0秒後から。
# カットの声が次のカットに0.3秒より多くはみ出したら止める（声と絵がずれないように）。
import sys, json, wave, subprocess, os
K, OUT = sys.argv[1], sys.argv[2]; X = 0.8
spec = json.load(open(f'{K}/spec.json')); segs = spec['segs']
st = [0]; t = segs[0]['d']
for s in segs[1:]:
    st.append(t - X); t = t - X + s['d']
L = t
def dur(f):
    w = wave.open(f); return w.getnframes() / w.getframerate()
plan = []; end = 0
for i, s in enumerate(segs):
    vs = s.get('v', [])
    for n, f in enumerate(vs):
        if i == 1 and n == 0: a = 4.6
        elif i == len(segs) - 1 and n == 0: a = st[i] + 1.0
        elif n == 0: a = st[i] + 0.4
        else: a = end + 0.22
        a = max(a, end + 0.25); end = a + dur(f); plan.append((f, a))
        lim = (st[i + 1] + float(os.environ.get('MIXV_BLEED', '-0.15'))) if i + 1 < len(segs) else L - 0.5  # 12/12〜 声は次のカットに食い込ませない（前は +0.65）
        print(f'cut{i} {os.path.basename(f)} {a:.2f}-{end:.2f} (limit {lim:.2f})')
        if end > lim: sys.exit(f'声がはみ出す: cut{i} {f}')
subprocess.run(['python3', 'tools/muse_reel/build6.py', f'{K}/spec.json', f'{K}/v.mp4'], check=True)
IN = []; FC = ''; Ls = ''
for k, (f, a) in enumerate(plan):
    ms = int(a * 1000); IN += ['-i', f]; FC += f'[{k+1}:a]aresample=48000,adelay={ms}|{ms},apad[v{k}];'; Ls += f'[v{k}]'
n = len(plan)
FC += f'{Ls}amix=inputs={n}:normalize=0:duration=first[vo];[0:a]volume=0.20[b];[b][vo]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5,aresample=48000[a]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{K}/v.mp4', *IN, '-filter_complex', FC, '-map', '0:v', '-map', '[a]', '-t', f'{L:.2f}', '-c:v', 'libx264', '-crf', '20', '-preset', 'slow',
                '-maxrate', '12M', '-bufsize', '24M', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True)
print('ok', OUT, round(L, 2))
