"""Real-ESRGAN x4plus（CPU・タイルで）で4倍→ 9:16 に切って 2160x3840 の jpg。python3 up.py 番号 全体 重み"""
import sys, os, time, torch, numpy as np
from PIL import Image
from spandrel import ModelLoader
k, n, w = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
jobs = [l.split() for l in open('tools/upscale/list.txt') if l.strip()]
mine = [j for i, j in enumerate(jobs) if i % n == k]
torch.set_num_threads(os.cpu_count())
m = ModelLoader().load_from_file(w).model.eval()
T, P = 256, 16
for src, dst in mine:
    t0 = time.time()
    im = Image.open(src).convert('RGB'); W, H = im.size
    x = torch.from_numpy(np.asarray(im).astype(np.float32) / 255).permute(2, 0, 1)[None]
    out = torch.zeros(1, 3, H * 4, W * 4)
    with torch.no_grad():
        for y0 in range(0, H, T):
            for x0 in range(0, W, T):
                ya, xa = max(y0 - P, 0), max(x0 - P, 0); yb, xb = min(y0 + T + P, H), min(x0 + T + P, W)
                o = m(x[:, :, ya:yb, xa:xb]).clamp(0, 1)
                oy, ox = (y0 - ya) * 4, (x0 - xa) * 4; hh, ww = min(T, H - y0) * 4, min(T, W - x0) * 4
                out[:, :, y0 * 4:y0 * 4 + hh, x0 * 4:x0 * 4 + ww] = o[:, :, oy:oy + hh, ox:ox + ww]
    big = Image.fromarray((out[0].permute(1, 2, 0).numpy() * 255 + .5).astype(np.uint8))
    bw, bh = big.size; nw = int(bh * 9 / 16); xo = (bw - nw) // 2
    big = big.crop((xo, 0, xo + nw, bh)).resize((2160, 3840), Image.LANCZOS)
    os.makedirs(os.path.dirname('out/' + dst), exist_ok=True); big.save('out/' + dst, quality=95)
    print('OK', dst, round(time.time() - t0), 's', flush=True)
