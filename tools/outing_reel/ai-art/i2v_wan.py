"""写真→動画AI（Wan 2.2・HF の無料の窓口）で i2v_list.txt の行を順に動かす。行＝ 名前|絵|英語の動き。結果 shots/ai-i2v/<名前>.mp4"""
import os, shutil, sys
from gradio_client import Client, handle_file
os.makedirs('shots/ai-i2v', exist_ok=True); log = []
for L in open('tools/outing_reel/ai-art/i2v_list.txt', encoding='utf-8'):
    L = L.strip()
    if not L or L.startswith('#'): continue
    name, img, prompt = L.split('|', 2)
    if os.path.exists(f'shots/ai-i2v/{name}.mp4'): continue
    try:
        c = Client('zerogpu-aoti/wan2-2-fp8da-aoti-faster')
        d = c.view_api(return_format='dict', print_info=False)['named_endpoints']['/generate_video']
        kw = {}
        for p in d['parameters']:
            n = p.get('parameter_name')
            if n in ('input_image', 'image', 'image_in'): kw[n] = handle_file(img)
            elif n in ('prompt', 'prompt_input'): kw[n] = prompt
            elif n == 'duration_seconds': kw[n] = 3.5
        r = c.predict(api_name='/generate_video', **kw)
        src = r[0] if isinstance(r, (list, tuple)) else r
        if isinstance(src, dict): src = src.get('video') or src.get('path')
        shutil.copy(src, f'shots/ai-i2v/{name}.mp4'); log.append(f'{name} OK')
    except Exception as e:
        log.append(f'{name} 失敗 {str(e)[:300]}')
open('shots/ai-i2v/wan-log.txt', 'a').write('\n'.join(log) + '\n'); print('\n'.join(log))
