# tabi.py <sm|mj|hj|ss> <out.mp4>  「◯秒の旅」の形（12/28 20:52 owner が自分で作った動画を手本に渡した：細い明朝・秒数は題と最後だけ・owner の曲）
# 字：Noto Serif JP の細い字だけ・ふち／帯なし・やわらかい影。曲：tools/brand/reel_bgm4.m4a（owner が作った曲・12/28「俺が作ったやつだから」）を頭から・同じ大きさ。
# カット8つ・カットの頭は曲の拍・閃の 24fps 等速・同じ動画は1回だけ。声は無し。
import os, sys, json, wave, math, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
r, OUT = sys.argv[1], sys.argv[2]
C = json.load(open(f'{R}/tools/muse_reel/tabi.json'))[r]
H = os.environ.get('H', C['H']); W = f'{H}/tabi-{r}'; os.makedirs(W, exist_ok=True)
FPS, BGM = 24, f'{R}/tools/brand/reel_bgm4.m4a'
M = lambda n: f'{H}/m/{n}b.mp4' if os.path.exists(f'{H}/m/{n}b.mp4') else f'{H}/m/{n}.mp4'
# ---- 時間割り（曲の拍・8拍＝約3.3秒ずつ。12/28 21:18 owner「急ぎ気味なのが嫌」「ナレーションなし・音楽と文字だけ」「音楽が綺麗に聞こえない」）
#   曲は1音もさわらず（音量・音色・切り取りなし＝そのままコピー）頭から曲の終わりまで。動画の長さ＝曲の長さ。
B = [3.23, 6.55, 9.87, 13.21, 16.53, 19.83, 23.15]  # reel_bgm4 の拍
T = float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', BGM])); NF = int(T * FPS)
ed = [0] + [round(x * FPS) for x in B] + [NF]
cuts = [(n, (ed[k + 1] - ed[k]) / FPS) for k, (n, _) in enumerate(C['c'])]; assert len(cuts) == 8
caps = [(ed[k] / FPS, ed[k + 1] / FPS, c) for k, (_, c) in enumerate(C['c']) if c]
TG = ed[7] / FPS
VF = 'settb=1/24,setpts=N,fps=24,scale=1080:1920:flags=lanczos,eq=gamma=1.04:saturation=0.92,unsharp=5:5:0.4,noise=alls=5:allf=t+u'
XF, XN = C.get('xf', []), 24  # xf＝前のカットと1秒かけて溶け合うカットの番号（昼→夜の変わり目だけに使う）
def enc(k):
    n, d = cuts[k]; nf = round(d * FPS); src = float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', M(n)]))
    if d > src: print(f'!! {n} は {src:.2f}秒しか無い（要 {d:.2f}）')
    ss = 0 if k in (0, len(cuts) - 1) else max(0, (src - d) / 2)
    ss = C.get('ss', {}).get(n, ss)
    if k + 1 in XF: nf += XN // 2  # 次のカットと溶け合う分だけ長く
    if k in XF: nf += XN // 2; ss = max(0, ss - XN / 2 / FPS)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ss:.3f}', '-i', M(n), '-an', '-vf', VF + ',tpad=stop_mode=clone:stop_duration=2', '-frames:v', str(nf),
            '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f'{W}/c{k:02d}.mp4'], check=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(enc, range(len(cuts))))
def join(k):  # 前のカットとつないで1本に（全体のコマ数は変わらない）
    na = round(cuts[k - 1][1] * FPS) + XN // 2; a, b, o = f'{W}/c{k - 1:02d}.mp4', f'{W}/c{k:02d}.mp4', f'{W}/x{k:02d}.mp4'
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', a, '-i', b, '-filter_complex', f'[0:v][1:v]xfade=transition=fade:duration={XN / FPS}:offset={(na - XN) / FPS:.4f}[v]', '-map', '[v]',
            '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', o], check=True)
    return o
seq = [join(k) if k in XF else f'{W}/c{k:02d}.mp4' for k in range(len(cuts)) if k + 1 not in XF]
open(f'{W}/l.txt', 'w').write(''.join(f"file '{f}'\n" for f in seq))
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
        y0, y1, a = band; col = Image.new('L', (1, 1920)); [col.putpixel((0, q), int(a * math.sin(math.pi * (q - y0) / (y1 - y0)) ** 1.5)) for q in range(max(0, y0), min(1920, y1))]
        g = Image.new('RGBA', (1080, 1920), tuple(C.get('sh', (0, 0, 0))) + (0,)); g.putalpha(col.resize((1080, 1920))); g.alpha_composite(im); im = g
    return im
def title2(n):  # 始まりの形2（1/2 から）：場所の名前を縦に大きく＋ひとこと。景色がよく見えるように字は片側へ寄せる
    o = C['op']; z, x0, y0 = o.get('z', 190), o['x'], o['y']; nm = C['place'][0]
    def fn(d):
        for k, c in enumerate(nm): d.text((x0, y0 + k * z * 1.12), c, font=F(z), fill=WHITE)
        sx, sy = o['sx'], o['sy']
        line(d, sx, sy, C['pref'], F(54, 400), 10)
        x = line(d, sx, sy + 74, str(n), F(150, 250), 8); line(d, x + 4, sy + 142, '秒の旅', F(66), 8)
        fitc(d, o['hy'], o['h'], o.get('hz', 76), 6, 450)
    im = Image.new('RGBA', (1080, 1920)); fn(ImageDraw.Draw(im)); return soft(im, 22, 1.25, 5, 0.7)
def title(n):  # 手本の形：左に縦の地名・右に「◯秒 の旅」・下に小さく場所
    if 'op' in C: return title2(n)
    v = C.get('ty', 0)  # 題を上へ（空の広いカットで始める時）
    def fn(d):
        for k, c in enumerate(C['pref']): d.text((150, 600 + v + k * (150 if len(C['pref']) < 4 else 126)), c, font=F(118), fill=WHITE)
        x = line(d, 345, 570 + v, str(n), F(190, 250), 14); d.text((x + 6, 628 + v), '秒', font=F(124), fill=WHITE)
        line(d, 600, 806 + v, 'の旅', F(118), 16)
        fitc(d, 1100 + v + C.get('py', 0), C['place'][0], C.get('ps', 62), 12, 400)  # ps＝場所の名前の大きさ（1/2 から 92。小さくて読めなかった）
        fitc(d, 1200 + v + C.get('py', 0) + int((C.get('ps', 62) - 62) * 1.1), C['place'][1], 38, 3, 500)
    return layer(fn, (max(0, 400 + v), 1400 + v, C.get('tb', 125)))
def count(n):  # 最後の 3・2・1・0
    im = Image.new('RGBA', (420, 160)); f = F(96, 350); t = str(n)
    ImageDraw.Draw(im).text(((420 - f.getlength(t)) / 2, 8), t, font=f, fill=WHITE); return soft(im, 12, 1.1, 3, 0.7)
def fade(im, a):
    if a >= 0.999: return im
    o = im.copy(); o.putalpha(im.split()[3].point(lambda v: int(v * a))); return o
CY = [C.get('cy', {}).get(n) for n, c in C['c'] if c]  # cy＝字の高さ（空や地面など、静かな所へ動かす時だけ書く。暗がりも薄く広くなる）。sh＝暗がりの色（青空の上なら紺にすると灰色の帯に見えない）
capL = [(a, b, layer(lambda d, s=s, y=y: fitc(d, y or 1270, s, 78, 8, 400), (y - 290, y + 390, 80) if y else (1120, 1520, 120))) for (a, b, s), y in zip(caps, CY)]
def gfn(d):
    y = 800 + C.get('dy', 0)
    fitc(d, y, C['guide'][0], 72, 8)
    for k, s in enumerate(C['guide'][1:]): fitc(d, y + 134 + k * 88, s, 54, 4, 400)
    fitc(d, y + 336, '何秒の景色が好き？', 54, 8, 400)
assert len(C['guide']) == 3, '案内は 名前＋2行まで（約5秒で読み切れる量・12/28 21:43）'
guide = layer(gfn, (520 + C.get('dy', 0), 1600 + C.get('dy', 0), 165))
HK = 3.0  # 題は 27・26・25 の3つ分（手本と同じ）
N0 = 27  # 手本と同じ数え方：0秒で27・1秒ごとに1つ減り・27秒から終わりまで0（曲も動画も28秒なので4本とも必ず同じ）
# 秒数は「はじめの題」と「最後の 3・2・1・0」だけ（12/28 21:33 owner「カウント出るのが変・出過ぎも気になる」→ 途中は出さない・小数もやめた）
cc = {}
def cnt(n):
    if n not in cc: cc[n] = count(n)
    return cc[n]
memo = {}
def still(key, im):  # 動かない字のコマは1回だけ作る
    if key not in memo: memo[key] = im().tobytes()
    return memo[key]
tc = {}
def lay(parts):
    im = Image.new('RGBA', (1080, 1920))
    for L, a, pos in parts:
        if a > 0: im.alpha_composite(fade(L, a), pos)
    return im
def frame(i):
    tt = i / FPS; n = max(0, N0 - i // FPS); ps = []; key = None
    if tt < HK:
        a = min(1, (HK - tt) / 0.6)
        if n not in tc: tc[n] = title(n)
        ps = [(tc[n], a, (0, 0))]; key = ('t', n) if a == 1 else None
    elif tt >= TG:
        q = min(1, (tt - TG) / 0.5 + 0.05); ps = [(guide, q, (0, 0))]
        if n <= 3: ps.append((cnt(n), 1, (330, C.get('gy', 600))))
        key = ('g', min(n, 4)) if q == 1 else None
    else:
        for k, (a0, b0, L) in enumerate(capL):
            if a0 <= tt < b0:
                a = max(0, min(1, (tt - a0 - 0.25) / 0.5, (b0 - tt) / 0.35)); ps = [(L, a, (0, 0))]; key = ('c', k) if a == 1 else None
        if not ps or ps[0][1] == 0: ps = []; key = 'blank'
    return still(key, lambda: lay(ps)) if key else lay(ps).tobytes()
if __name__ == '__main__':
    p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/l.txt', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1080x1920', '-r', '24', '-i', '-', '-i', BGM,
                  '-filter_complex', '[0:v][1:v]overlay=0:0:format=auto[v]', '-map', '[v]', '-map', '2:a', '-frames:v', str(NF), '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                  '-maxrate', '12M', '-bufsize', '24M', '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=sp.PIPE)
    for i in range(NF): p.stdin.write(frame(i))
    p.stdin.close(); assert p.wait() == 0
    print('ok', OUT, round(T, 2), [(n, round(d, 2)) for n, d in cuts])
