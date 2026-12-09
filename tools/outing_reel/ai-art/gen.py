"""絵本のページの絵を画像AIで描く（11/19 owner「絵だけ画像AIで描く」）。GitHub の仕組みの中で動かす（作業場からは画像AIにつなげない）。
画像AI＝FLUX.1-schnell（Apache-2.0＝商用で使ってよい）を Hugging Face の公開の窓口から呼ぶ。鍵は要らない。
req.json の各絵を seed を変えて何枚か描き、out/ に置く。"""
import json, os, shutil, sys, time
from gradio_client import Client
req = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
style = req['style']; log = []
TOK = (os.environ.get('HF_TOKEN') or '').strip() or None
PROV = req.get('provider', 'hf')
c = Client(req.get('space', 'black-forest-labs/FLUX.1-schnell'), token=TOK) if PROV == 'hf' else None   # 鍵が無いと1回3枚まで

def poll(prompt, seed, w, h, model):
    # pollinations.ai（鍵なし・無料）。https://image.pollinations.ai/prompt/<文>?width=&height=&seed=&model=&nologo=true
    import urllib.parse, urllib.request
    u = 'https://image.pollinations.ai/prompt/' + urllib.parse.quote(prompt) + '?' + urllib.parse.urlencode(dict(width=w, height=h, seed=seed, model=model, nologo='true', enhance='false'))
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=240) as r:
        return r.read(), r.headers.get('Content-Type', '')
for it in req['items']:
    for s in it.get('seeds', [1, 2, 3]):
        p = f"{it['prompt']}. {style}"; f = f"{out}/{it['name']}-{s}.webp"
        for k in range(3):
            if PROV == 'inf':   # 12/9 HF の推論の窓口で直接（FLUX.1-dev など）
                try:
                    from huggingface_hub import InferenceClient
                    im = InferenceClient(provider=req.get('inf_provider', 'auto'), api_key=TOK).text_to_image(p, model=req.get('model', 'black-forest-labs/FLUX.1-dev'), width=it.get('w', 768), height=it.get('h', 1344), seed=s, num_inference_steps=it.get('steps', req.get('steps', 28)))
                    f = f"{out}/{it['name']}-{s}.png"; im.save(f); log.append(f'{f} OK（inf）'); break
                except Exception as e:
                    log.append(f'{f} inf 失敗{k} {str(e)[:300]}'); time.sleep(10); continue
            if PROV == 'pollinations':
                try:
                    b, ct = poll(p, s, it.get('w', 768), it.get('h', 1152), req.get('model', 'flux'))
                    if not ct.startswith('image'): raise Exception(f'{ct} {b[:200]!r}')
                    f = f"{out}/{it['name']}-{s}.jpg"; open(f, 'wb').write(b); log.append(f'{f} OK（pollinations {len(b)}）'); break
                except Exception as e:
                    log.append(f'{f} pollinations 失敗{k} {str(e)[:200]}'); time.sleep(15); continue
            try:
                kw = dict(prompt=p, seed=s, randomize_seed=False, width=it.get('w', 768), height=it.get('h', 1152), num_inference_steps=it.get('steps', req.get('steps', 4)), api_name='/infer')
                if 'guidance' in req: kw['guidance_scale'] = req['guidance']
                r = c.predict(**kw)
                src = r[0] if isinstance(r, (list, tuple)) else r
                ext = os.path.splitext(src)[1] or '.webp'; f = f"{out}/{it['name']}-{s}{ext}"; shutil.copy(src, f); log.append(f'{f} OK'); break
            except Exception as e:
                log.append(f'{f} 失敗{k} {str(e)[:200]}')
                if 'ZeroGPU' in str(e) and TOK:   # 無料の GPU 枠が切れたら、同じ絵の AI を HF の推論の窓口（毎月の無料分）で
                    try:
                        from huggingface_hub import InferenceClient
                        im = InferenceClient(provider='auto', api_key=TOK).text_to_image(p, model=req.get('model', 'black-forest-labs/FLUX.1-schnell'), width=it.get('w', 768), height=it.get('h', 1152), seed=s, num_inference_steps=kw['num_inference_steps'])
                        f = f"{out}/{it['name']}-{s}.png"; im.save(f); log.append(f'{f} OK（推論の窓口）'); break
                    except Exception as e2:
                        log.append(f'{f} 推論の窓口も失敗 {str(e2)[:200]}'); break
                time.sleep(20)
open(f'{out}/log.txt', 'w').write('\n'.join(log)); print('\n'.join(log))
