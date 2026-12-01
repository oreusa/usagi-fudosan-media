# Kaggle の無料GPUで「絵→動画」（LTX-Video）。GitHub の kaggle-i2v.yml が JOB を埋めて押す。
# 出力: /kaggle/working/<name>.mp4 （縦 512x768 → 月が 1080x1920 に上げる）
import json, os, subprocess, sys, time, urllib.request

JOB = json.loads(r'''__JOB__''')

subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '-U', 'diffusers', 'transformers', 'accelerate',
                'sentencepiece', 'imageio', 'imageio-ffmpeg', 'protobuf'], check=False)
import torch
from PIL import Image
from diffusers.utils import export_to_video

print('gpu', torch.cuda.device_count(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'none', flush=True)
dt = torch.bfloat16 if torch.cuda.is_available() and torch.cuda.get_device_capability(0)[0] >= 8 else torch.float16

MODEL = JOB.get('model', 'ltx097d')
pipe = None
if MODEL == 'wan5b':
    # 12/1 Wan 2.2 TI2V-5B（720p・24fps）。T4 は bf16 が遅いので fp16
    from diffusers import WanImageToVideoPipeline
    pipe = WanImageToVideoPipeline.from_pretrained('Wan-AI/Wan2.2-TI2V-5B-Diffusers', torch_dtype=torch.float16)
    KIND = 'wan5b'
elif MODEL == 'ltx097d':
    try:
        from diffusers import LTXConditionPipeline, LTXVideoTransformer3DModel
        from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
        pipe = LTXConditionPipeline.from_pretrained('Lightricks/LTX-Video-0.9.7-distilled', torch_dtype=dt)
        KIND = 'cond'
    except Exception as e:
        print('ltx097d fail', repr(e)[:300], flush=True); pipe = None
if pipe is None and MODEL != 'wan5b':
    from diffusers import LTXImageToVideoPipeline
    pipe = LTXImageToVideoPipeline.from_pretrained('Lightricks/LTX-Video', torch_dtype=dt)
    KIND = 'i2v'
pipe.enable_model_cpu_offload()
try:
    pipe.vae.enable_tiling()
except Exception:
    pass
print('model', KIND, dt, flush=True)

NEG = ('worst quality, inconsistent motion, blurry, jittery, distorted, deformed people, extra limbs, warped buildings, '
       'flicker, morphing, text, watermark, camera shake')
W, H = JOB.get('w', 512), JOB.get('h', 768)
NF = JOB.get('frames', 97)  # 8k+1 = 約4秒(24fps)

os.makedirs('/kaggle/working', exist_ok=True)
for it in JOB['items']:
    name = it['name']; t0 = time.time()
    try:
        p = f'/kaggle/tmp_{name}.img'
        urllib.request.urlretrieve(it['url'], p)
        im = Image.open(p).convert('RGB')
        # 縦 2:3 の真ん中を W:H に
        sw, sh = im.size; tr = W / H
        if sw / sh > tr:
            nw = int(sh * tr); im = im.crop(((sw - nw) // 2, 0, (sw - nw) // 2 + nw, sh))
        else:
            nh = int(sw / tr); im = im.crop((0, (sh - nh) // 2, sw, (sh - nh) // 2 + nh))
        im = im.resize((W, H), Image.LANCZOS)
        g = torch.Generator('cpu').manual_seed(it.get('seed', 7))
        if KIND == 'wan5b':
            WN = ('色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，'
                  '多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走')
            fr = pipe(image=im, prompt=it['prompt'], negative_prompt=WN, width=W, height=H, num_frames=NF,
                      num_inference_steps=JOB.get('steps', 30), guidance_scale=JOB.get('cfg', 5.0), generator=g).frames[0]
        elif KIND == 'cond':
            cond = LTXVideoCondition(image=im, frame_index=0)
            fr = pipe(conditions=[cond], prompt=it['prompt'], negative_prompt=NEG, width=W, height=H, num_frames=NF,
                      num_inference_steps=JOB.get('steps', 10), guidance_scale=1.0, decode_timestep=0.05,
                      decode_noise_scale=0.025, image_cond_noise_scale=0.0, generator=g, output_type='pil').frames[0]
        else:
            fr = pipe(image=im, prompt=it['prompt'], negative_prompt=NEG, width=W, height=H, num_frames=NF,
                      num_inference_steps=JOB.get('steps', 40), guidance_scale=3.0, generator=g).frames[0]
        export_to_video(fr, f'/kaggle/working/{name}.mp4', fps=JOB.get('fps', 24))
        print('OK', name, round(time.time() - t0), 's', flush=True)
    except Exception as e:
        print('FAIL', name, repr(e)[:400], flush=True)
    torch.cuda.empty_cache()
print('DONE', flush=True)
