"""絵→動画（Wan 2.2 I2V A14B＋Lightx2v の速い版・480p・6回）を Lightning AI の無料分で回す。
GitHub の lightning-i2v.yml から。鍵は LIGHTNING_USER_ID / LIGHTNING_API_KEY（GitHub の鍵の置き場）。
job: tools/i2v/lightning_job.json {"machine":"L40S","probe":false,"steps":6,"frames":81,"items":[{"name","img","prompt"}]}
結果: shots/ai-i2v/lt/<name>.mp4"""
import json, os, sys, time
from lightning_sdk import Studio, Machine
from lightning_sdk.utils.resolve import _get_teamspace_names_for_authed_user, _get_authed_user

J = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'tools/i2v/lightning_job.json'))
user = _get_authed_user().name
ts = os.environ.get('LIGHTNING_TEAMSPACE') or _get_teamspace_names_for_authed_user()[0]
print('user', user, 'teamspace', ts, flush=True)
st = Studio(name='usagi-wan', teamspace=ts, user=user, create_ok=True)
mach = getattr(Machine, J.get('machine', 'L40S'))
t0 = time.time()
st.start(mach)
print('started', mach, round(time.time() - t0), 's', flush=True)
try:
    print(st.run('nvidia-smi --query-gpu=name,memory.total --format=csv; free -g; df -h ~ | tail -1; nproc'), flush=True)
    if J.get('probe'):
        raise SystemExit(0)
    st.run('pip install -q diffusers==0.35.1 transformers==4.55.4 accelerate ftfy imageio imageio-ffmpeg sentencepiece peft "huggingface_hub[hf_transfer]"')
    st.upload_file('tools/i2v/wan_gen.py', 'wan_gen.py', progress_bar=False)
    os.makedirs('shots/ai-i2v/lt', exist_ok=True)
    items = [it for it in J['items'] if not os.path.exists(f"shots/ai-i2v/lt/{it['name']}.mp4")]
    for it in items:
        st.upload_file(it['img'], f"in/{it['name']}.jpg", progress_bar=False)
    json.dump({**J, 'items': items}, open('/tmp/job.json', 'w'))
    st.upload_file('/tmp/job.json', 'job.json', progress_bar=False)
    print(st.run('cd ~ && HF_HUB_ENABLE_HF_TRANSFER=1 python wan_gen.py job.json 2>&1 | grep -vE "it/s|s/it" | tail -40'), flush=True)
    for it in items:
        try:
            st.download_file(f"out/{it['name']}.mp4", f"shots/ai-i2v/lt/{it['name']}.mp4"); print('got', it['name'], flush=True)
        except Exception as e:
            print('missing', it['name'], repr(e)[:200], flush=True)
finally:
    st.stop(); print('stopped', round(time.time() - t0), 's', flush=True)
