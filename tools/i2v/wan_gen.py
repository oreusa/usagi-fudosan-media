"""Wan 2.2 I2V A14B＋Lightx2v（6回・480p）。GPU の大きさで載せ方を変える。python wan_gen.py job.json → out/<name>.mp4"""
import json, os, sys, time, torch
from PIL import Image
from diffusers import WanImageToVideoPipeline
from diffusers.utils import export_to_video
J = json.load(open(sys.argv[1])); os.makedirs('out', exist_ok=True)
REPO = "Wan-AI/Wan2.2-I2V-A14B-Diffusers"
NEG = ("色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，"
       "多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走")
t0 = time.time()
pipe = WanImageToVideoPipeline.from_pretrained(REPO, torch_dtype=torch.bfloat16)
LR = "Kijai/WanVideo_comfy"; LW = "Lightx2v/lightx2v_I2V_14B_480p_cfg_step_distill_rank128_bf16.safetensors"
pipe.load_lora_weights(LR, weight_name=LW, adapter_name="lx")
pipe.load_lora_weights(LR, weight_name=LW, adapter_name="lx2", load_into_transformer_2=True)
pipe.set_adapters(["lx", "lx2"], adapter_weights=[1., 1.])
pipe.fuse_lora(adapter_names=["lx"], lora_scale=3., components=["transformer"])
pipe.fuse_lora(adapter_names=["lx2"], lora_scale=1., components=["transformer_2"])
pipe.unload_lora_weights()
vram = torch.cuda.get_device_properties(0).total_memory / 2**30
if vram > 70: pipe.to("cuda"); mode = "all-gpu"
else: pipe.enable_model_cpu_offload(); mode = "model-offload"
print("loaded", mode, round(vram), "GB", round(time.time() - t0), "s", flush=True)
for it in J["items"]:
    t1 = time.time()
    try:
        im = Image.open(f"in/{it['name']}.jpg").convert("RGB")
        w, h = (480, 832) if im.height >= im.width else (832, 480)
        s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        l, t = (im.width - w) // 2, (im.height - h) // 2; im = im.crop((l, t, l + w, t + h))
        fr = pipe(image=im, prompt=it["prompt"], negative_prompt=NEG, height=h, width=w, num_frames=J.get("frames", 81),
                  guidance_scale=1.0, guidance_scale_2=1.0, num_inference_steps=J.get("steps", 6),
                  generator=torch.Generator("cuda").manual_seed(it.get("seed", 7))).frames[0]
        export_to_video(fr, f"out/{it['name']}.mp4", fps=16); print("OK", it["name"], round(time.time() - t1), "s", flush=True)
    except Exception as e:
        print("FAIL", it["name"], repr(e)[:300], flush=True)
print("DONE", round(time.time() - t0), "s", flush=True)
