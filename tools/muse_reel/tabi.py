# tabi.py <sm|mj|hj|ss> <out.mp4>  「◯秒の旅」の形（12/28 20:52 owner が自分で作った動画を手本に渡した：細い明朝・残り秒数が小さく出続ける・owner の曲）
# 字：Noto Serif JP の細い字だけ・ふち／帯なし・やわらかい影。曲：tools/brand/reel_bgm4.m4a（owner が作った曲・12/28「俺が作ったやつだから」）を頭から・同じ大きさ。
# 群2カット＝声1文・カットの頭は曲の拍・閃の 24fps 等速・同じ動画は1回だけ、は今まで通り。
import os, sys, json, wave, math, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
r, OUT = sys.argv[1], sys.argv[2]
C = json.load(open(f'{R}/tools/muse_reel/tabi.json'))[r]
H = os.environ.get('H', C['H']); W = f'{H}/tabi-{r}'; os.makedirs(W, exist_ok=True)
FPS, ED, BGM = 24, 3.4, f'{R}/tools/brand/reel_bgm4.m4a'
M = lambda n: f'{H}/m/{n}b.mp4' if os.path.exists(f'{H}/m/{n}b.mp4') else f'{H}/m/{n}.mp4'
def dur(f):
    w = wave.open(f); return w.getnframes() / w.getframerate()
# ---- 時間割り（曲の拍）
bw = f'{W}/bgm.wav'; sp.run(['ffmpeg', '-v', 'error', '-y', '-i', BGM, '-ac', '1', '-ar', '22050', bw], check=True)
import librosa
y, sr = librosa.load(bw, sr=22050); _, B = librosa.beat.beat_track(y=y, sr=sr, units='time'); B = [float(b) for b in B]
def beat(t):
    for b in B:
        if b >= t - 1e-3: return round(round(b * FPS) / FPS, 4)
    sys.exit('曲が足りない')
cuts, voices, caps, t = [], [], [], 0.0
for vi, (a, b, cap) in enumerate(C['g']):
    f = f"{R}/shots/voice/{C['voice']}/20-{vi:02d}.wav"; lead = 0.05 if vi == 0 else 0.15
    end = beat(max(t + lead + dur(f) + 0.2, t + 2.2)); mid = beat(t + (end - t) / 2 - 0.2)
    if vi == len(C['g']) - 1: mid = max(mid, beat(end + ED - 4.9))  # 最後のカットは案内まで続く＝5秒の動画で止め絵を作らない
    voices.append((f, t + lead)); cuts += [(a, mid - t), (b, end - mid)]
    if cap: caps.append((t, end, cap))
    t = end
TG = mid  # 案内は最後のカットの頭から（約4.6秒・読み切れる長さ）
caps[-1] = (caps[-1][0], TG, caps[-1][2])
T0 = t; T = T0 + ED; NF = round(T * FPS)
if T > dur(bw) - 0.1: sys.exit(f'曲（{dur(bw):.1f}秒）より長い {T:.1f}')
cuts[-1] = (cuts[-1][0], cuts[-1][1] + ED)  # 案内は最後のカットの続き
VF = 'settb=1/24,setpts=N,fps=24,scale=1080:1920:flags=lanczos,eq=gamma=1.04:saturation=0.92,unsharp=5:5:0.4,noise=alls=5:allf=t+u'
def enc(k):
    n, d = cuts[k]; nf = round(d * FPS); src = float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', M(n)]))
    if d > src: print(f'!! {n} は {src:.2f}秒しか無い（要 {d:.2f}）')
    ss = min(0 if k in (0, len(cuts) - 1) else 0.2, max(0, src - d - 0.05))
    sp.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ss:.3f}', '-i', M(n), '-an', '-vf', VF + ',tpad=stop_mode=clone:stop_duration=2', '-frames:v', str(nf),
            '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f'{W}/c{k:02d}.mp4'], check=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(enc, range(len(cuts))))
open(f'{W}/l.txt', 'w').write(''.join(f"file '{W}/c{k:02d}.mp4'\n" for k in range(len(cuts))))
# ---- 字
FP = f'{R}/links/assets/NotoSerifJP-VF.ttf'; _fc = {}
def F(s, w=300):
    if (s, w) not in _fc: f = ImageFont.truetype(FP, s); f.set_variation_by_axes([w]); _fc[s, w] = f
    return _fc[s, w]
WHITE = (255, 255, 255, 255)
def wid(s, f, tr): return sum(f.getlength(c) + tr for c in s) - tr
def line(d, x, yy, s, f, tr=0):
    for c in s: d.text((x, yy), c, font=f, fill=WHITE); x += f.getlength(c) + tr
    return x
def fitc(d, yy, s, size, tr, w=350, mx=940):
    while wid(s, F(size, w), tr) > mx: size -= 2
    line(d, (1080 - wid(s, F(size, w), tr)) / 2, yy, s, F(size, w), tr)
def soft(im, r1=16, a1=1.0, r2=4, a2=0.55):  # 字のうしろだけ、やわらかい影
    al = im.split()[3]; out = Image.new('RGBA', im.size)
    for rr, a in ((r1, a1), (r2, a2)):
        s = Image.new('RGBA', im.size); s.putalpha(al.filter(ImageFilter.GaussianBlur(rr)).point(lambda v: min(255, int(v * a)))); out.alpha_composite(s)
    out.alpha_composite(im); return out
def layer(fn, band=None):
    im = Image.new('RGBA', (1080, 1920)); fn(ImageDraw.Draw(im)); im = soft(im)
    if band:
        y0, y1, a = band; col = Image.new('L', (1, 1920)); [col.putpixel((0, q), int(a * math.sin(math.pi * (q - y0) / (y1 - y0)) ** 1.5)) for q in range(y0, y1)]
        g = Image.new('RGBA', (1080, 1920)); g.putalpha(col.resize((1080, 1920))); g.alpha_composite(im); im = g
    return im
def title(n):  # 手本の形：左に縦の地名・右に「◯秒 の旅」・下に小さく場所
    def fn(d):
        for k, c in enumerate(C['pref']): d.text((150, 600 + k * 150), c, font=F(118), fill=WHITE)
        x = line(d, 345, 570, str(n), F(190, 250), 14); d.text((x + 6, 628), '秒', font=F(124), fill=WHITE)
        line(d, 600, 806, 'の旅', F(118), 16)
        fitc(d, 1100, C['place'][0], 62, 12, 400)
        fitc(d, 1200, C['place'][1], 38, 3, 500)
    return layer(fn, (400, 1400, 125))
def count(v):  # まん中に小さく、残りの秒
    im = Image.new('RGBA', (420, 160)); d = ImageDraw.Draw(im); a, b = f'{v:.1f}'.split('.')
    f = F(84, 400); x0 = 210 - wid(a, f, 10) / 2; x = line(d, x0, 18, a, f, 10); d.text((x - 2, 78), '.' + b, font=F(36, 500), fill=WHITE)
    return soft(im, 12, 1.1, 3, 0.7)
def fade(im, a):
    if a >= 0.999: return im
    o = im.copy(); o.putalpha(im.split()[3].point(lambda v: int(v * a))); return o
capL = [(a, b, layer(lambda d, s=s: fitc(d, 1270, s, 78, 8, 400), (1120, 1520, 120))) for a, b, s in caps]
def gfn(d):
    fitc(d, 800, C['guide'][0], 72, 8)
    for k, s in enumerate(C['guide'][1:]): fitc(d, 940 + k * 88, s, 52, 4, 400)
    fitc(d, 1270, '何秒の景色が好き？', 52, 8, 400)
guide = layer(gfn, (560, 1560, 165))
HK = min(caps[0][0], 2.9)  # 題は最大2.9秒（はじめから出ている）
# 残り秒数は「ちょいちょい」（12/28 21:08 owner「ずっと出てると気になる・ちょいちょい・カウント最後まで」）
#   ＝群ごとに1回、2カット目の頭に1.1秒だけ。最後の案内では 4→0 まで続けて出す。
starts = [0.0]
for _, dd in cuts[:-1]: starts.append(starts[-1] + dd)
def calm_y(k):  # 数字のうしろが一番静かな高さ（屋根・鳥居・灯りに重ねない）
    f = f'{W}/y{k}.png'; sp.run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.5', '-i', f'{W}/c{k:02d}.mp4', '-frames:v', '1', '-vf', 'scale=270:480', f], check=True)
    g = np.asarray(Image.open(f).convert('L'), float); best = None
    for yy in range(420, 1000, 20):
        q = g[(yy + 10) // 4:(yy + 130) // 4, 95:175]; sc = q.std() + max(0, q.mean() - 120) * 0.5 + abs(yy - 800) * 0.012
        if best is None or sc < best[0]: best = (sc, yy)
    return best[1]
SHOW = [(starts[k], min(starts[k] + 1.1, starts[k] + cuts[k][1]), calm_y(k)) for k in range(3, len(cuts) - 2, 2)]
tc = {}
def frame(i):
    tt = i / FPS; im = Image.new('RGBA', (1080, 1920)); left = T - tt
    if tt < HK:
        n = math.ceil(left - 1e-6)
        if n not in tc: tc[n] = title(n)
        im = fade(tc[n], min(1, (HK - tt) / 0.4)).copy()
    for a, b, yy in SHOW:
        if a <= tt < b: im.alpha_composite(fade(count(left), max(0, min(1, (tt - a) / 0.15 + 0.2, (b - tt) / 0.3))), (330, yy))
    for a, b, L in capL:
        if a <= tt < b: im.alpha_composite(fade(L, min(1, (tt - a) / 0.2 + 0.2, (b - tt) / 0.12 + 0.1)))
    if tt >= TG:
        q = min(1, (tt - TG) / 0.3 + 0.1); im.alpha_composite(fade(guide, q)); im.alpha_composite(fade(count(left), q), (330, C.get('gy', 600)))
    return im
if __name__ == '__main__':
    IN = []; FC = '[0:v][1:v]overlay=0:0:format=auto[v];'; lab = ''
    for k, (f, a) in enumerate(voices):
        ms = int(a * 1000); IN += ['-i', f]; FC += f'[{k+3}:a]aresample=48000,adelay={ms}|{ms},apad[v{k}];'; lab += f'[v{k}]'
    VB = os.environ.get('VB', '0.15')  # 声と同じ高さ（400〜2800Hz あたり）だけ曲を 5dB 引く＝声に被らない。大きさは終わりまで同じ（声で下げない）
    FC += f'{lab}amix=inputs={len(voices)}:normalize=0[vo];[2:a]aresample=48000,equalizer=f=1100:t=o:w=2.6:g=-5,volume={VB},afade=t=out:st={T-0.9:.2f}:d=0.9,apad[b];[b][vo]amix=inputs=2:normalize=0,atrim=0:{T:.3f},loudnorm=I=-14:TP=-1.5,aresample=48000[a]'
    p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/l.txt', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1080x1920', '-r', '24', '-i', '-', '-i', BGM, *IN,
                  '-filter_complex', FC, '-map', '[v]', '-map', '[a]', '-frames:v', str(NF), '-t', f'{T:.3f}', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                  '-maxrate', '12M', '-bufsize', '24M', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], stdin=sp.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); assert p.wait() == 0
    print('ok', OUT, round(T, 2), [(n, round(d, 2)) for n, d in cuts], [round(a, 2) for _, a in voices])
