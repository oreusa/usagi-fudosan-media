# pb3.py 絵 奥行き 出力.mp4 [秒] [背景の絵] : 12/9 playbanana3（1枚の絵＋奥行きの図→回り込める3D）の考え方を縦リール用に。
#  奥行き（白＝近い）で1画素ずつ3Dの点にして、カメラを「主役（塔）を中心に少し回り込む＋ゆっくり寄る」道で動かし、
#  手前→奥の順に点を置き直して描く（z-buffer）。手前の物の裏に空いた穴は 背景の絵（NB3 で手前を消した絵）か、無ければ周りから埋める。
#  環境変数 ARC（回り込みの強さ px）PUSH（寄り）FOCUS（中心の奥行き 0〜1・既定は真ん中の帯の中央値）
import sys, os, subprocess, numpy as np, cv2
img, dep, out = sys.argv[1], sys.argv[2], sys.argv[3]
T = float(sys.argv[4]) if len(sys.argv) > 4 else 5.0; bgp = sys.argv[5] if len(sys.argv) > 5 else ''
FPS = 30; N = int(T * FPS); W, H = 1080, 1920; SS = 1  # 1倍で描いて最後に軽く拡大
im = cv2.resize(cv2.imread(img), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
d = cv2.resize(cv2.imread(dep, 0), (W, H)).astype(np.float32) / 255
d = cv2.bilateralFilter(d, 9, 0.08, 7)
bg = cv2.resize(cv2.imread(bgp), (W, H)).astype(np.float32) if bgp else None
ARC = float(os.environ.get('ARC', 70)); PUSH = float(os.environ.get('PUSH', 0.07))
FOCUS = float(os.environ.get('FOCUS', np.median(d[int(H*.25):int(H*.5), int(W*.35):int(W*.65)])))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = W / 2, H * 0.42
order = np.argsort(d.ravel(), kind='stable')  # 遠い→近い（近い物を後から上書き）
def ease(t): return t * t * (3 - 2 * t)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for i in range(N):
    t = ease(i / max(N - 1, 1)); a = (t - 0.5) * 2  # -1→1
    rel = d - FOCUS                                    # 塔より手前は＋、奥は−
    sx = ARC * a * rel                                 # 横に回り込む（塔は止まって見える）
    sy = -0.25 * ARC * a * rel * 0.3
    z = 1 + PUSH * t * (1 + 1.6 * np.clip(rel, -0.5, 1))  # 寄る：手前ほど大きく
    X = cx + (xx - cx) * z + sx; Y = cy + (yy - cy) * z + sy
    xi = np.round(X).astype(np.int32).ravel()[order]; yi = np.round(Y).astype(np.int32).ravel()[order]
    ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
    fr = np.zeros((H, W, 3), np.float32); hit = np.zeros((H, W), np.uint8)
    src = im.reshape(-1, 3)[order]
    fr[yi[ok], xi[ok]] = src[ok]; hit[yi[ok], xi[ok]] = 1
    # 1画素の隙間はふさぐ（点の間のすき間）
    k = cv2.dilate(hit, np.ones((3, 3), np.uint8)); small = (k > 0) & (hit == 0)
    if small.any():
        fr2 = cv2.dilate(fr, np.ones((3, 3), np.uint8)); fr[small] = fr2[small]; hit[small] = 1
    hole = hit == 0
    if hole.any():
        if bg is not None:
            fr[hole] = bg[hole]
        else:
            fr = cv2.inpaint(np.clip(fr, 0, 255).astype(np.uint8), hole.astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA).astype(np.float32)
    p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print('ok', out, N, 'focus', round(FOCUS, 3))
