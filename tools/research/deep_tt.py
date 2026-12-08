# deep_tt.py list.txt outdir : 同じ作り手の中で、伸びた動画（上位N）と伸びなかった動画（下位N）を落として中身をくらべる（作り手の差を消す）
import sys, json, os, re, subprocess, statistics as st
from concurrent.futures import ThreadPoolExecutor
lst, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
N = int(os.environ.get('N', '8'))
def sh(c, t=300): return subprocess.run(c, capture_output=True, text=True, timeout=t)
pick = []
for u in [l.strip() for l in open(lst) if l.strip().startswith('https://www.tiktok.com/@')]:
    r = sh(['yt-dlp', '--flat-playlist', '-J', '--playlist-end', '60', u], 600)
    try: es = [e for e in (json.loads(r.stdout).get('entries') or []) if e and e.get('view_count') is not None]
    except Exception: es = []
    es.sort(key=lambda e: -e['view_count']); print(u, len(es), flush=True)
    if len(es) < 2 * N: continue
    for e in es[:N]: pick.append(dict(e, grp='top', acct=u))
    for e in es[-N:]: pick.append(dict(e, grp='low', acct=u))
def one(e):
    vid = str(e['id']); d = f'/tmp/dt/{vid}'; os.makedirs(d, exist_ok=True)
    try:
        sh(['yt-dlp', '-q', '-f', 'b[height<=720]/b', '-o', f'{d}/v.%(ext)s', e.get('url') or e.get('webpage_url')])
        fs = [f for f in os.listdir(d) if f.startswith('v.')]
        if not fs: return dict(id=vid, grp=e['grp'], acct=e['acct'], err='dl')
        v = f'{d}/{fs[0]}'
        dur = float(sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v]).stdout.strip() or 0)
        p = sh(['ffmpeg', '-hide_banner', '-i', v, '-vf', 'fps=10,scale=180:-1,scdet=t=10,signalstats,metadata=print', '-an', '-f', 'null', '-'])
        ct = [float(x) for x in re.findall(r'lavfi.scd.time=([0-9.]+)', p.stderr)]
        yd = [float(x) for x in re.findall(r'YDIF=([0-9.]+)', p.stderr)]; ya = [float(x) for x in re.findall(r'YAVG=([0-9.]+)', p.stderr)]
        sa = [float(x) for x in re.findall(r'SATAVG=([0-9.]+)', p.stderr)]
        aud = sh(['ffmpeg', '-hide_banner', '-t', '3', '-i', v, '-af', 'volumedetect', '-vn', '-f', 'null', '-']).stderr
        mv = re.search(r'mean_volume: (-?[0-9.]+)', aud)
        row = dict(id=vid, grp=e['grp'], acct=e['acct'], views=e['view_count'], likes=e.get('like_count'), dur=round(dur, 1),
                   title=(e.get('title') or e.get('description') or '')[:120], cuts=len(ct), cut_sec=round(dur / (len(ct) + 1), 2),
                   first_cut=round(ct[0], 2) if ct else round(dur, 1), cuts_3s=sum(1 for t in ct if t <= 3),
                   motion=round(st.mean(yd), 2) if yd else 0, motion_3s=round(st.mean(yd[:30]), 2) if yd else 0,
                   bright=round(st.mean(ya), 1) if ya else 0, bright_3s=round(st.mean(ya[:30]), 1) if ya else 0,
                   sat=round(st.mean(sa), 1) if sa else 0, vol_3s=float(mv.group(1)) if mv else None)
        for i in range(10):
            sh(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{i*0.3:.1f}', '-i', v, '-frames:v', '1', '-vf', 'scale=144:-1', f'{d}/h{i:02d}.jpg'])
        sh(['ffmpeg', '-loglevel', 'error', '-y', '-pattern_type', 'glob', '-i', f'{d}/h*.jpg', '-vf', 'tile=10x1', '-frames:v', '1', '-q:v', '5', f'{out}/head-{e["grp"]}-{vid}.jpg'])
        return row
    except Exception as x:
        return dict(id=vid, grp=e['grp'], acct=e['acct'], err=str(x)[:100])
    finally: subprocess.run(['rm', '-rf', d])
with ThreadPoolExecutor(6) as ex: rows = list(ex.map(one, pick))
json.dump(rows, open(f'{out}/deep_tt.json', 'w'), ensure_ascii=False, indent=1)
ok = [r for r in rows if 'err' not in r]; print('ok', len(ok), 'of', len(rows))
for g in ('top', 'low'):
    x = [r for r in ok if r['grp'] == g]
    if x: print(g, len(x), {k: round(st.median([r[k] for r in x if r[k] is not None]), 2) for k in ('views', 'dur', 'cut_sec', 'first_cut', 'cuts_3s', 'motion', 'motion_3s', 'bright', 'bright_3s', 'sat', 'vol_3s')})
