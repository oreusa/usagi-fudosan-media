# pb3_depth.py src_dir out_dir part nparts : 絵の奥行き（白＝近い・16bit PNG）を Depth Anything V2 Large で。
import sys, os, glob
import numpy as np
from PIL import Image
from transformers import pipeline
src, out, part, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(out, exist_ok=True)
fs = sorted(glob.glob(f'{src}/*.jpg') + glob.glob(f'{src}/*.png'))[part::n]
pipe = pipeline('depth-estimation', model='depth-anything/Depth-Anything-V2-Large-hf', device='cpu')
for f in fs:
    name = os.path.splitext(os.path.basename(f))[0]; o = f'{out}/{name}.png'
    if os.path.exists(o): continue
    im = Image.open(f).convert('RGB')
    r = pipe(im)['predicted_depth']
    a = r.squeeze().numpy().astype(np.float32)
    a = np.asarray(Image.fromarray(a).resize(im.size, Image.BICUBIC), dtype=np.float32)
    lo, hi = np.percentile(a, 0.5), np.percentile(a, 99.5); a = np.clip((a - lo) / max(hi - lo, 1e-6), 0, 1)
    Image.fromarray((a * 65535).astype(np.uint16)).save(o)
    print('ok', name, im.size, flush=True)
