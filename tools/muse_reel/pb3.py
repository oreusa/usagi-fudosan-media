# pb3.py 絵 奥行き 出力.mp4 [秒] : 12/9 1枚の絵＋奥行き（白＝近い）で、カメラが奥へ進む・回り込む・上がる動きを作る（playbanana3 の考え方を縦リール用に）。
#  ・なめらかさ優先：出す画素ごとに「元のどこを見るか」を奥行きから計算して cv2.remap（小数の位置・lanczos）。層の継ぎ目が出ない。
#  ・手前の物の縁が伸びるのを抑える：奥行きを手前側へ少し太らせる（最大値フィルタ）→ 縁は手前の物に付いて動く。
#  ・速さはほぼ一定（cos で端だけ少し緩める）。環境変数 MOVE=push|arc|rise|pull AMT（強さ）
import sys, os, subprocess, numpy as np, cv2
img, dep, out = sys.argv[1], sys.argv[2], sys.argv[3]
T = float(sys.argv[4]) if len(sys.argv) > 4 else 5.0
FPS = 30; N = int(round(T * FPS)); W, H = 1080, 1920
MOVE = os.environ.get('MOVE', 'push'); AMT = float(os.environ.get('AMT', 1.0)); DIR = float(os.environ.get('DIR', 1))
im = cv2.resize(cv2.imread(img), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
d = cv2.imread(dep, cv2.IMREAD_UNCHANGED).astype(np.float32); d = d / max(d.max(), 1)
d = cv2.resize(d, (W, H), interpolation=cv2.INTER_LINEAR)
d = cv2.dilate(d, np.ones((7, 7), np.uint8)); d = cv2.GaussianBlur(d, (0, 0), 4)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = W / 2, H * 0.45
def fwd(s, d):
    # 元の画素 (x,y) が動いた先 = 中心からの拡大（手前ほど大きく）＋横/縦のずれ（手前ほど大きく）
    if MOVE == 'push':   sc = 1.03 + AMT * 0.11 * s * (0.2 + 1.5 * d); dx = 0 * d; dy = AMT * 30 * s * d
    elif MOVE == 'pull': sc = 1.03 + AMT * 0.11 * (1 - s) * (0.2 + 1.5 * d); dx = 0 * d; dy = AMT * 30 * (1 - s) * d
    elif MOVE == 'arc':  sc = 1.05 + AMT * 0.03 * s * (0.3 + d); dx = DIR * AMT * (s - 0.5) * (-150) * (d - 0.2); dy = 0 * d
    else:                sc = 1.05 + AMT * 0.03 * s * (0.3 + d); dx = 0 * d; dy = AMT * (s - 0.5) * (-140) * (d - 0.15)
    return sc, dx, dy
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for i in range(N):
    t = i / max(N - 1, 1); s = 0.3 * t + 0.7 * (0.5 - 0.5 * np.cos(np.pi * t))
    # 逆向き：出す画素 X について 元 x = cx + (X - cx - dx)/sc を、奥行きを x で読み直して2回くり返す
    mx, my = xx.copy(), yy.copy()
    for _ in range(3):
        dd = cv2.remap(d, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        sc2, dx2, dy2 = fwd(s, dd)
        mx = (cx + (xx - cx - dx2) / sc2).astype(np.float32); my = (cy + (yy - cy - dy2) / sc2).astype(np.float32)
    fr = cv2.remap(im, mx, my, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print('ok', out, N, MOVE)
