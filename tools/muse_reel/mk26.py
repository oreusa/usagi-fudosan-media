# mk26.py <ak|mf> <out.mp4>（12/26 分・mk25 の写し）
# 12/23 owner「クオリティ低いなぁ」「全体の質を今より上げろ」→ kata-1223 の6番：字幕は太く大きく下1/3の半透明の帯に群のあいだ出しっぱなし（カットに焼く）・
#   1本の映像は1回だけ（同じ動画の別の秒も使わない）・案内は3行2.5秒で明るい映像の上・彩度0.92＋薄い粒子。
#   12/24 閃が7日の上限で各12本まで → 群は6つ（12カット）。言わない群の事実は案内に入れた。
# mk23.py <r> <out.mp4> : kata-1223 の組み立て（全カット閃の動く動画・曲の拍で切る・2カットで声1文）
# H（既定 /tmp/h23）の m/<名>.mp4 を使う。曲 tools/brand/reel_bgm.m4a の拍（librosa）にカットの頭を合わせる。
# 12/21 owner「改善点は？」→ v2：0秒に大きなつかみの字（太いゴシック）・字幕も太く大きく速く出す・群の2カットは必ず別の映像・
#   1カットは最大4拍・案内は4.5秒で後ろの映像は動いたまま・群の頭に小さな「シュッ」。
import os, sys, json, math, wave, subprocess as sp
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = '/home/user/usagi-fudosan-media'; H = os.environ.get('H', '/tmp/h1226'); r, OUT = sys.argv[1], sys.argv[2]
W = f'{H}/{r}'; os.makedirs(f'{W}/p', exist_ok=True)
FB = f'{R}/links/assets/ZenKakuGothicNew-Bold.ttf'
VO = {'ak': 'shots/voice/akashi-1226', 'mf': 'shots/voice/mother-1226'}[r]
M = lambda n: f'{H}/m/{n}b.mp4' if os.path.exists(f'{H}/m/{n}b.mp4') else f'{H}/m/{n}.mp4'  # 差し替え（nb-06b 等）が届いていれば使う
# 群＝(声の番号, [(動画, 元の何秒から, 字幕), (動画, 秒, 字幕)])。字幕 None＝前の字幕を続ける。群の2カットは別の映像・隣の群とも続けない。
# 12/21 20:22 owner「なんか不自然」→ 人の後ろを追う（nb-04・gm-05：人が止まって画面だけ横へ流れる）と回り込み（gm-06：ツリーの周りの庭が作り替わる）を外した。
G = {'ak': [
    (0, [('ak-03', 0.3, None), ('ak-04', 0.3, None)]),
    (1, [('ak-01', 0.3, '土日祝は24:00まで'), ('ak-14', 0.3, None)]),
    (2, [('ak-02', 0.3, '週末はグリーンブルー'), ('ak-09', 0.3, None)]),
    (3, [('ak-13', 0.3, '毎正時の5分間は虹'), ('ak-10', 0.3, None)]),
    (4, [('ak-07', 0.3, '12月の毎30分はトルコ石の色'), ('ak-08', 0.3, None)]),
    (7, [('ak-12', 0.3, '見るのは無料・JR舞子駅から約5分'), ('ak-15', 0.3, None)])],
  'mf': [
    (0, [('mf-01', 0.3, None), ('mf-04', 0.3, None)]),
    (1, [('mf-05', 0.3, '夕方はオレンジの景色'), ('mf-10', 0.3, None)]),
    (5, [('mf-07', 0.3, 'ひつじのエサやり（16〜18時）'), ('mf-11', 0.3, None)]),
    (2, [('mf-02', 0.3, '日没後40分のマジックアワー'), ('mf-15', 0.3, None)]),
    (3, [('mf-03', 0.3, '東京湾の夜景を一望'), ('mf-09', 0.3, None)]),
    (4, [('mf-13', 0.3, 'ナイト遊園地 16:00〜19:30'), ('mf-06', 0.3, None)])]}[r]  # 夕方→夜の順・最後は光る観覧車の上に案内
HOOK = {'ak': ["毎時ちょうど", "橋が虹色に", "神戸・明石海峡大橋のライトアップ"],
        'mf': ["山の上の", "イルミネーション", "千葉・マザー牧場・東京湾の夜景つき"]}[r]
GUIDE = {'ak': ("明石海峡大橋ライトアップ", ["土日祝 日没〜24:00・毎正時5分は虹", "見るのは無料", "JR舞子駅から約5分（舞子公園）"]),
         'mf': ("マザーイルミ（千葉・マザー牧場）", ["12/24〜1/4は毎日 16:00〜19:30", "16時以降 大人900円・小人450円", "16時以降 駐車無料"])}[r]
ED = 2.6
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
    fs = 140
    while ImageFont.truetype(FB, fs).getlength(s) > 980: fs -= 4
    cline(230 + k * 175, s, fs, (255, 255, 255, 255), 8)
fs = 58
while ImageFont.truetype(FB, fs).getlength(HOOK[2]) > 960: fs -= 2
cline(600, HOOK[2], fs, (255, 232, 170, 255), 5)
im.save(f'{W}/hook.png')
g0end = gstart[1]
# 字幕の帯（下1/3・群のあいだ出しっぱなし）。インスタの下の文字に重ならない高さ（y 1250〜1420）
def capimg(j, path):
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im); fs = 92
    while ImageFont.truetype(FB, fs).getlength(j) > 960: fs -= 2
    f = ImageFont.truetype(FB, fs); w = d.textlength(j, font=f); bh = fs + 56; y0 = 1330 - bh // 2
    d.rounded_rectangle([(max(30, (1080 - w) / 2 - 40), y0), (min(1050, (1080 + w) / 2 + 40), y0 + bh)], 28, fill=(0, 0, 0, 120))
    d.text(((1080 - w) / 2, y0 + 22), j, font=f, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 220))
    im.save(path)
gcap = {}
for c in cuts:
    if c['j']: gcap[c['g']] = c['j']
for gi, j in gcap.items(): capimg(j, f'{W}/cap{gi}.png')
segs = []; JOB = []
# 12/21 owner「不自然」→ 0.8倍のゆっくりをやめ、閃の 24fps のまま等速で（仕上がりも 24fps）。30 へ変えると混ぜ・補間は5コマ周期の跳ね、0.8倍はふわふわ
VF = 'settb=1/24,setpts=N,fps=24,scale=1080:1920:flags=lanczos,eq=gamma=1.04:saturation=0.92,unsharp=5:5:0.4,noise=alls=5:allf=t+u'  # 12/23 彩度0.92＋薄い粒子（AI の濃い色を写真の質感に）
tt = 0.0
for i, c in enumerate(cuts):
    src = M(c['n']); s0 = min(c['s0'], max(0, 5.0 - c['d'] - 0.05)); p = f'{W}/p/c{i+1:02d}.mp4'
    base = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{s0:.3f}', '-t', f'{c["d"]+0.1:.3f}', '-i', src]
    if tt < g0end - 0.01:  # 群0のカットにつかみの字を焼く
        en = g0end - tt - 0.2
        fc = f'[0:v]{VF}[b];[1:v]format=rgba,fade=t=out:st={max(0.1, en - 0.25):.2f}:d=0.25:alpha=1[h];[b][h]overlay=0:0:shortest=1'
        JOB.append(base + ['-loop', '1', '-t', f'{c["d"]+0.1:.3f}', '-i', f'{W}/hook.png', '-an', '-filter_complex', fc,
                           '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', p])
    elif c['g'] in gcap:  # 字幕の帯を焼く（群の1カット目だけ 0.1 秒で出す・2カット目は出たまま）
        fi = ',fade=t=in:st=0:d=0.1:alpha=1' if c['j'] else ''
        fc = f'[0:v]{VF}[b];[1:v]format=rgba{fi}[h];[b][h]overlay=0:0:shortest=1'
        JOB.append(base + ['-loop', '1', '-t', f'{c["d"]+0.1:.3f}', '-i', f'{W}/cap{c["g"]}.png', '-an', '-filter_complex', fc,
                           '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', p])
    else:
        JOB.append(base + ['-an', '-vf', VF, '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', p])
    tt += c['d']
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(int(os.environ.get('NJ', '4'))) as ex: list(ex.map(lambda a: sp.run(a, check=True), JOB))
for i, c in enumerate(cuts):
    segs.append({'f': f'{W}/p/c{i+1:02d}.mp4', 'd': c['d'], 'cut': i > 0})
# 案内：最後のカットの映像の続き（明るいまま・ぼかさない）＋下に帯で題と3行
last = cuts[-1]; bg = f'{W}/p/ed-bg.mp4'; ls0 = min(last['s0'], max(0, 5.0 - last['d'] - 0.05)) + last['d']
sp.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ls0:.3f}', '-i', M(last['n']), '-an', '-vf',
        VF + ',tpad=stop_mode=clone:stop_duration=3', '-t', f'{ED+0.2}',
        '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', bg], check=True)
top, L = GUIDE; im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle([(50, 1010), (1030, 1480)], 32, fill=(0, 0, 0, 150))
def gl(y, s, fs, fill):
    f = ImageFont.truetype(FB, fs); w = d.textlength(s, font=f); d.text(((1080 - w) / 2, y), s, font=f, fill=fill, stroke_width=2, stroke_fill=(0, 0, 0, 200))
fz = 64
while ImageFont.truetype(FB, fz).getlength(top) > 920: fz -= 2
gl(1045, top, fz, (255, 232, 170, 255)); d.line([(200, 1140), (880, 1140)], fill=(255, 232, 170, 200), width=3)
for k, s in enumerate(L):
    fz = 62
    while ImageFont.truetype(FB, fz).getlength(s) > 920: fz -= 2
    gl(1170 + k * 98, s, fz, (255, 255, 255, 255))
im.save(f'{W}/guide.png')
ed = f'{W}/p/ed.mp4'
sp.run(['ffmpeg', '-v', 'error', '-y', '-i', bg, '-loop', '1', '-t', f'{ED}', '-i', f'{W}/guide.png', '-filter_complex',
        '[1:v]format=rgba,fade=t=in:st=0:d=0.15:alpha=1[g];[0:v][g]overlay=0:0:shortest=1', '-t', f'{ED}', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', ed], check=True)
segs.append({'f': ed, 'd': ED, 'cut': True})
json.dump({'segs': segs, 'cy': 0.14, 'cap_b': 0.7, 'cap_bw': 5, 'font': FB, 'fps': 24, 'cap_in': 0.08, 'cap_step': 0.02, 'cap_fade': 0.2}, open(f'{W}/spec.json', 'w'), ensure_ascii=False, indent=0)
os.chdir(R); sp.run(['python3', 'tools/muse_reel/build6.py', f'{W}/spec.json', f'{W}/v.mp4'], check=True)
T = sum(s['d'] for s in segs)
for f, a, lim in voices:
    e = a + dur(f); print(f'{os.path.basename(f)} {a:.2f}-{e:.2f} (limit {lim:.2f})')
    if e > lim: sys.exit('声がはみ出す ' + f)
# シュッ（群の頭・案内の頭）：2.5kHz あたりの白い雑音 0.32 秒
sr = 48000; n = int(0.32 * sr); rng = np.random.default_rng(7); x = rng.standard_normal(n)
env = np.sin(np.linspace(0, np.pi, n)) ** 2; X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / sr)
X *= np.exp(-((np.log(fr + 1) - np.log(2500)) ** 2) / 0.8); x = np.fft.irfft(X, n) * env; x = x / np.abs(x).max() * float(os.environ.get('WH', '0'))  # 12/21 シュッは外した（不自然の元になりうる）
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
