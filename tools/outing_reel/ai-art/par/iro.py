#!/usr/bin/env python3
"""色の仕上げ：明るく華やか（12/1 owner「いつも暗い」「お出かけだよ？華やかで高画質で」・見本 TikTok の iPhone HDR の明るさ）・灯りの色・細部のくっきり。usage: iro.py in out"""
import sys, subprocess, numpy as np, cv2

LUT = None
def tone():
    x = np.linspace(0, 1, 256)
    # やわらかいS字：黒は少し締め・白は飛ばさない
    y = x + 0.10 * np.sin(2 * np.pi * x) * (-1) * 0.5
    y = np.clip(0.99 * (x + (x - 0.5) * 0.06 - 0.06 * (x - 0.5) ** 3 * 4) + 0.006, 0, 1)
    return (y * 255).astype(np.uint8)

VIG = None
def proc(img):
    global LUT, VIG
    h, w = img.shape[:2]
    if LUT is None:
        LUT = tone()
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h * 0.48) / (h / 2)) ** 2)
        VIG = (1 - 0.06 * np.clip(r - 0.55, 0, 1) ** 1.6)[..., None].astype(np.float32)
    f = img.astype(np.float32) / 255
    lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB)
    L = lab[..., 0] / 100
    # 明るく：暗い所と中間を持ち上げる（iPhone の夜の写り）。白は肩で丸めて飛ばさない
    L = np.clip(L, 0, 1)
    L = 1 - (1 - L) ** 1.85
    L = L * 0.94 + 0.02
    # くっきり：中くらいの細部（clarity）＋ごく細かい所
    big = cv2.GaussianBlur(L, (0, 0), 18)
    mid = cv2.GaussianBlur(L, (0, 0), 1.2)
    m = np.clip(1 - np.abs(L - 0.45) * 1.6, 0, 1)  # 中間の明るさにだけ
    L2 = L + (L - big) * 0.28 * m + (L - mid) * 0.35
    lab[..., 0] = np.clip(L2, 0, 1) * 100
    # 灯りの色：明るい所は少し暖かく、暗い所は少し青く（夜の深さ）
    sh = np.clip(1 - L / 0.35, 0, 1); hi = np.clip((L - 0.6) / 0.4, 0, 1)
    # 明るい青空（夕方の空）は少し深い青へ＝夜の始まりの色
    sky = np.clip((L - 0.45) / 0.3, 0, 1) * np.clip(-lab[..., 2] / 25, 0, 1)
    lab[..., 1] += hi * 2.0
    lab[..., 2] += hi * 5.0 - sh * 1.0
    # 色の濃さ：くすんだ所だけ少し上げる（vibrance）
    c = np.sqrt(lab[..., 1] ** 2 + lab[..., 2] ** 2)
    k = 1.20 + 0.30 * np.clip(1 - c / 45, 0, 1)
    lab[..., 1] *= k; lab[..., 2] *= k
    f = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    f = np.clip(f * VIG, 0, 1)
    # 写真の細かい粒（AIっぽいつるつるを消す・ごく弱く）
    n = cv2.GaussianBlur(np.random.randn(h, w).astype(np.float32), (0, 0), 0.7) * 0.012
    f = np.clip(f + n[..., None] * (0.5 + 0.5 * (1 - f.mean(axis=2, keepdims=True))), 0, 1)
    u = cv2.LUT((f * 255 + 0.5).astype(np.uint8), LUT)
    return u

def main():
    a, b = sys.argv[1], sys.argv[2]
    if a.lower().endswith(('.jpg', '.png')):
        cv2.imwrite(b, proc(cv2.imread(a))); return
    cap = cv2.VideoCapture(a); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', b], stdin=subprocess.PIPE)
    while True:
        ok, fr = cap.read()
        if not ok: break
        p.stdin.write(proc(fr).tobytes())
    p.stdin.close(); p.wait()

main()
