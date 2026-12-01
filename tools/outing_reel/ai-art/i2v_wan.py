"""写真→動画AI（Wan 2.2・HF の無料の窓口）で i2v_list.txt の行を順に動かす。行＝ 名前|絵|英語の動き[|秒]。結果 shots/ai-i2v/<名前>.mp4
12/1 owner「お金かかるのはやらん」→ 無料枠だけ使う：オーナーの無料アカウント（1日約5分）を先に使い、尽きたら名前なし（1日約2分）へ。
鍵ありで 403 になったのは結果の動画を落とす所だけ → download_files=False で URL を受け取り、自分で落とす。"""
import os, shutil, sys, re, urllib.request
from gradio_client import Client, handle_file
SPACE = os.environ.get('I2V_SPACE', 'zerogpu-aoti/wan2-2-fp8da-aoti-faster')
os.makedirs('shots/ai-i2v', exist_ok=True); log = []
TOK = (os.environ.get('HF_TOKEN') or '').strip() or None
pools = [('acct', TOK)] if TOK else []  # 12/1 名前なしで上限を越える使い方はしない（オーナーの無料枠だけ）
dead = set()


def fetch(x, tok, dst):
    if isinstance(x, (list, tuple)): x = x[0]
    if isinstance(x, dict): x = x.get('video') or x
    if isinstance(x, dict): x = x.get('url') or x.get('path')
    if os.path.exists(str(x)): shutil.copy(x, dst); return
    for h in ([{'Authorization': f'Bearer {tok}'}] if tok else []) + [{}]:
        try:
            req = urllib.request.Request(x, headers=h)
            with urllib.request.urlopen(req, timeout=120) as r, open(dst, 'wb') as f: f.write(r.read())
            if os.path.getsize(dst) > 10000: return
        except Exception as e: err = e
    raise RuntimeError(f'download {x} {err}')


for L in open('tools/outing_reel/ai-art/i2v_list.txt', encoding='utf-8'):
    L = L.strip()
    if not L or L.startswith('#'): continue
    parts = L.split('|'); name, img, prompt = parts[0], parts[1], parts[2]
    sec = float(parts[3]) if len(parts) > 3 else 3.5
    if os.path.exists(f'shots/ai-i2v/{name}.mp4'): continue
    for pool, tok in pools:
        if pool in dead: continue
        try:
            c = Client(SPACE, token=tok, download_files=False) if tok else Client(SPACE, download_files=False)
            d = c.view_api(return_format='dict', print_info=False)['named_endpoints']['/generate_video']
            kw = {}
            for p in d['parameters']:
                n = p.get('parameter_name')
                if n in ('input_image', 'image', 'image_in'): kw[n] = handle_file(img)
                elif n in ('prompt', 'prompt_input'): kw[n] = prompt
                elif n == 'duration_seconds': kw[n] = sec
            r = c.predict(api_name='/generate_video', **kw)
            fetch(r, tok, f'shots/ai-i2v/{name}.mp4'); log.append(f'{name} OK {pool} {sec}s'); break
        except Exception as e:
            m = str(e)[:300]; log.append(f'{name} 失敗 {pool} {m}')
            if 'quota' in m.lower():
                left = re.search(r'vs\. (\d+)s left', m)
                if not left or int(left.group(1)) < 40: dead.add(pool)
    if len(dead) == len(pools): break
open('shots/ai-i2v/wan-log.txt', 'a').write('\n'.join(log) + '\n'); print('\n'.join(log))
