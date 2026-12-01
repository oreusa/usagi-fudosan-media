"""絵→動画（Wan 2.2 I2V A14B・720p）を Modal の無料枠（毎月30ドル分）で回す。
動かし方: tools/i2v/modal_job.json を claude/** に押す → shots/ai-i2v/modal/<name>.mp4
job: {"steps":30,"frames":81,"items":[{"name","img","prompt"}]}  img はリポジトリ内のパス"""
import json, os, sys, modal

app = modal.App("usagi-wan")
vol = modal.Volume.from_name("usagi-wan-cache", create_if_missing=True)
image = (modal.Image.debian_slim(python_version="3.11").apt_install("ffmpeg")
         .pip_install("torch==2.6.0", "diffusers==0.35.1", "transformers==4.55.4", "accelerate", "ftfy",
                      "imageio", "imageio-ffmpeg", "pillow", "sentencepiece", "huggingface_hub[hf_transfer]")
         .env({"HF_HOME": "/cache", "HF_HUB_ENABLE_HF_TRANSFER": "1"}))
REPO = "Wan-AI/Wan2.2-I2V-A14B-Diffusers"
NEG = ("色調艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，"
       "多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走")


@app.function(image=image, volumes={"/cache": vol}, timeout=1800)
def fetch():
    from huggingface_hub import snapshot_download
    snapshot_download(REPO); vol.commit(); return "ok"


@app.function(image=image, gpu="A100-80GB", memory=98304, volumes={"/cache": vol}, timeout=3600)
def gen(item, steps, frames):
    import io, time, torch, tempfile
    from PIL import Image
    from diffusers import WanImageToVideoPipeline
    from diffusers.utils import export_to_video
    t0 = time.time()
    pipe = WanImageToVideoPipeline.from_pretrained(REPO, torch_dtype=torch.bfloat16)
    pipe.enable_model_cpu_offload()
    im = Image.open(io.BytesIO(item["png"])).convert("RGB")
    w, h = (720, 1280) if im.height >= im.width else (1280, 720)
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2; im = im.crop((l, t, l + w, t + h))
    out = pipe(image=im, prompt=item["prompt"], negative_prompt=NEG, height=h, width=w, num_frames=frames,
               guidance_scale=3.5, num_inference_steps=steps, generator=torch.Generator("cpu").manual_seed(item.get("seed", 7))).frames[0]
    p = tempfile.mktemp(suffix=".mp4"); export_to_video(out, p, fps=16)
    print(item["name"], "done", round(time.time() - t0), "s", flush=True)
    return item["name"], open(p, "rb").read()


@app.local_entrypoint()
def main(job: str = "tools/i2v/modal_job.json"):
    J = json.load(open(job)); os.makedirs("shots/ai-i2v/modal", exist_ok=True)
    print(fetch.remote())
    items = []
    for it in J["items"]:
        if os.path.exists(f"shots/ai-i2v/modal/{it['name']}.mp4"): continue
        it = dict(it); it["png"] = open(it.pop("img"), "rb").read(); items.append(it)
    log = []
    for r in gen.map(items, kwargs={"steps": J.get("steps", 30), "frames": J.get("frames", 81)}, return_exceptions=True):
        if isinstance(r, Exception): log.append(f"失敗 {repr(r)[:300]}"); continue
        n, b = r; open(f"shots/ai-i2v/modal/{n}.mp4", "wb").write(b); log.append(f"{n} OK")
    open("shots/ai-i2v/modal/log.txt", "a").write("\n".join(log) + "\n"); print("\n".join(log))
