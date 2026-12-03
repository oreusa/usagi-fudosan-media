"""動画を1コマずつ Real-ESRGAN（general-x4v3・速い型）で4倍→ 16:9 の 1920x1080 の mp4（コマ数・fps はそのまま）。
python3 upv.py 入力.mp4 出力.mp4 重み"""
import sys, os, time, subprocess, glob, torch, numpy as np
from PIL import Image
from spandrel import ModelLoader
src, dst, w = sys.argv[1], sys.argv[2], sys.argv[3]
torch.set_num_threads(os.cpu_count())
m = ModelLoader().load_from_file(w).model.eval()
fps = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip()
os.makedirs('fr', exist_ok=True); os.makedirs('fo', exist_ok=True)
for f in glob.glob('fr/*') + glob.glob('fo/*'): os.remove(f)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vsync', '0', 'fr/%04d.png'], check=True)
t0 = time.time()
for p in sorted(glob.glob('fr/*.png')):
    im = Image.open(p).convert('RGB')
    x = torch.from_numpy(np.asarray(im).astype(np.float32) / 255).permute(2, 0, 1)[None]
    with torch.no_grad(): o = m(x).clamp(0, 1)
    big = Image.fromarray((o[0].permute(1, 2, 0).numpy() * 255 + .5).astype(np.uint8))
    big.resize((1920, 1080), Image.LANCZOS).save('fo/' + os.path.basename(p))
print('frames', len(glob.glob('fo/*')), round(time.time() - t0), 's', flush=True)
os.makedirs(os.path.dirname(dst), exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', fps, '-i', 'fo/%04d.png', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', dst], check=True)
print('OK', dst, flush=True)
