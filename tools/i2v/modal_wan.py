"""絵→動画（Wan 2.2 I2V A14B＋Lightx2v の速い版・480p・6回。HF の faster と同じ作り方）を Modal の無料枠（毎月30ドル分）で回す。
動かし方: tools/i2v/modal_job.json を claude/** に押す → shots/ai-i2v/modal/<name>.mp4
job: {"steps":30,"frames":81,"items":[{"name","img","prompt"}]}  img はリポジトリ内のパス"""
import json, os, sys, modal

app = modal.App("usagi-wan")
vol = modal.Volume.from_name("usagi-wan-cache", create_if_missing=True)
image = (modal.Image.debian_slim(python_version="3.11").apt_install("ffmpeg")
         .pip_install("torch==2.6.0", "diffusers==0.35.1", "transformers==4.55.4", "accelerate", "ftfy",
                      "imageio", "imageio-ffmpeg", "pillow", "sentencepiece", "peft", "huggingface_hub[hf_transfer]")
         .env({"HF_HOME": "/cache", "HF_HUB_ENABLE_HF_TRANSFER": "1"}))
REPO = "Wan-AI/Wan2.2-I2V-A14B-Diffusers"
NEG = ("色調艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，"
       "多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走")


@app.function(image=image, volumes={"/cache": vol}, timeout=1800)
def fetch():
    from huggingface_hub import snapshot_download
    snapshot_download(REPO); vol.commit(); return "ok"


GPU = os.environ.get("WAN_GPU", "L4")  # 12/1 A100・L40S はカード登録が要る→カード無しで使える L4（24GB）に、塊ごとのCPU退避で載せる


@app.function(image=image, gpu=GPU, memory=98304, volumes={"/cache": vol}, timeout=5400)
def gen_all(items, steps, frames):
    import io, time, torch, tempfile
    from PIL import Image
    from diffusers import WanImageToVideoPipeline
    from diffusers.utils import export_to_video
    t0 = time.time()
    pipe = WanImageToVideoPipeline.from_pretrained(REPO, torch_dtype=torch.bfloat16)
    LR = "Kijai/WanVideo_comfy"; LW = "Lightx2v/lightx2v_I2V_14B_480p_cfg_step_distill_rank128_bf16.safetensors"
    pipe.load_lora_weights(LR, weight_name=LW, adapter_name="lx")
    pipe.load_lora_weights(LR, weight_name=LW, adapter_name="lx2", load_into_transformer_2=True)
    pipe.set_adapters(["lx", "lx2"], adapter_weights=[1., 1.])
    pipe.fuse_lora(adapter_names=["lx"], lora_scale=3., components=["transformer"])
    pipe.fuse_lora(adapter_names=["lx2"], lora_scale=1., components=["transformer_2"])
    pipe.unload_lora_weights(); vol.commit()
    from diffusers.hooks import apply_group_offloading
    for m in (pipe.transformer, pipe.transformer_2):
        m.enable_group_offload(onload_device=torch.device("cuda"), offload_device=torch.device("cpu"), offload_type="block_level", num_blocks_per_group=4, use_stream=True)
    apply_group_offloading(pipe.text_encoder, onload_device=torch.device("cuda"), offload_device=torch.device("cpu"), offload_type="block_level", num_blocks_per_group=4)
    pipe.vae.to("cuda"); pipe.image_encoder.to("cuda") if getattr(pipe, "image_encoder", None) is not None else None
    print("loaded", round(time.time() - t0), "s", flush=True)
    res = []
    for item in items:
        t1 = time.time()
        try:
            im = Image.open(io.BytesIO(item["png"])).convert("RGB")
            w, h = (480, 832) if im.height >= im.width else (832, 480)
            s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
            l, t = (im.width - w) // 2, (im.height - h) // 2; im = im.crop((l, t, l + w, t + h))
            out = pipe(image=im, prompt=item["prompt"], negative_prompt=NEG, height=h, width=w, num_frames=frames,
                       guidance_scale=1.0, guidance_scale_2=1.0, num_inference_steps=steps,
                       generator=torch.Generator("cuda").manual_seed(item.get("seed", 7))).frames[0]
            p = tempfile.mktemp(suffix=".mp4"); export_to_video(out, p, fps=16)
            res.append((item["name"], open(p, "rb").read(), round(time.time() - t1)))
            print(item["name"], "done", round(time.time() - t1), "s", flush=True)
        except Exception as e:
            res.append((item["name"], None, repr(e)[:300])); print(item["name"], "fail", repr(e)[:300], flush=True)
    return res


@app.local_entrypoint()
def main(job: str = "tools/i2v/modal_job.json"):
    J = json.load(open(job)); os.makedirs("shots/ai-i2v/modal", exist_ok=True)
    print(fetch.remote())
    items = []
    for it in J["items"]:
        if os.path.exists(f"shots/ai-i2v/modal/{it['name']}.mp4"): continue
        it = dict(it); it["png"] = open(it.pop("img"), "rb").read(); items.append(it)
    log = []
    for n, b, info in gen_all.remote(items, J.get("steps", 6), J.get("frames", 81)):
        if b: open(f"shots/ai-i2v/modal/{n}.mp4", "wb").write(b); log.append(f"{n} OK {info}s")
        else: log.append(f"{n} 失敗 {info}")
    open("shots/ai-i2v/modal/log.txt", "a").write("\n".join(log) + "\n"); print("\n".join(log))
