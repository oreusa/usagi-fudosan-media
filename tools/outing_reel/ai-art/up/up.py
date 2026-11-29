# 11/29 owner「もっと綺麗に解像度あげろ」：AIの絵を Real-ESRGAN x4plus で4倍に描き足し、横2176に縮めて保存（引き伸ばしより葉・瓦がくっきり）
import sys, os, torch, numpy as np
from PIL import Image
from spandrel import ModelLoader
src, out, w = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2176
torch.set_num_threads(os.cpu_count())
m = ModelLoader().load_from_file('RealESRGAN_x4plus.pth').model.eval()
im = Image.open(src).convert('RGB'); a = np.asarray(im, dtype=np.float32) / 255.
H, W, _ = a.shape; T, P = 256, 16; o = np.zeros((H*4, W*4, 3), np.float32)
with torch.no_grad():
    for y in range(0, H, T):
        for x in range(0, W, T):
            y0, x0 = max(y-P, 0), max(x-P, 0); y1, x1 = min(y+T+P, H), min(x+T+P, W)
            t = torch.from_numpy(a[y0:y1, x0:x1].transpose(2, 0, 1)).unsqueeze(0)
            r = m(t)[0].clamp(0, 1).numpy().transpose(1, 2, 0)
            oy, ox = (y-y0)*4, (x-x0)*4; hh, ww = min(T, H-y)*4, min(T, W-x)*4
            o[y*4:y*4+hh, x*4:x*4+ww] = r[oy:oy+hh, ox:ox+ww]
r = Image.fromarray((o*255+.5).astype(np.uint8)); r = r.resize((w, round(w*H/W)), Image.LANCZOS)
r.save(out, quality=96); print('ok', src, r.size)
