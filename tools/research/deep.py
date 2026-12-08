# deep.py rows.csv outdir : 伸びたショートと伸びなかったショートを落として、中身を機械で測る（場面の替わる速さ・動きの量・明るさ・色の濃さ・最初の場面の長さ）
import sys, csv, json, os, re, random, subprocess, statistics as st
from concurrent.futures import ThreadPoolExecutor
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
R = [r for r in csv.DictReader(open(src)) if r['views'] and r['dur'] and 8 <= float(r['dur']) <= 90]
for r in R: r['v'] = int(float(r['views'])); r['d'] = float(r['dur'])
R.sort(key=lambda r: -r['v'])
TOP = int(os.environ.get('TOP', '200')); LOW = int(os.environ.get('LOW', '200'))
med = st.median([r['v'] for r in R])
low = [r for r in R if r['v'] < med]; random.seed(7)
pick = [dict(r, grp='top') for r in R[:TOP]] + [dict(r, grp='low') for r in random.sample(low, min(LOW, len(low)))]
def sh(c, t=300): return subprocess.run(c, capture_output=True, text=True, timeout=t)
def one(r):
    vid = r['id']; d = f'/tmp/dp/{vid}'; os.makedirs(d, exist_ok=True)
    try:
        sh(['yt-dlp', '-q', '-f', 'b[height<=480]/bv*[height<=480]/b', '-o', f'{d}/v.%(ext)s', f'https://www.youtube.com/watch?v={vid}'])
        fs = [f for f in os.listdir(d) if f.startswith('v.')]
        if not fs: return dict(id=vid, grp=r['grp'], err='dl')
        v = f'{d}/{fs[0]}'
        p = sh(['ffmpeg', '-hide_banner', '-i', v, '-vf', 'fps=10,scale=180:-1,scdet=t=10,signalstats,metadata=print', '-an', '-f', 'null', '-'])
        cut_t = [float(x) for x in re.findall(r'lavfi.scd.time=([0-9.]+)', p.stderr)]
        yd = [float(x) for x in re.findall(r'YDIF=([0-9.]+)', p.stderr)]
        ya = [float(x) for x in re.findall(r'YAVG=([0-9.]+)', p.stderr)]
        sa = [float(x) for x in re.findall(r'SATAVG=([0-9.]+)', p.stderr)]
        dur = r['d']; h = 30  # 最初の3秒（10fps）
        row = dict(id=vid, grp=r['grp'], views=r['v'], dur=dur, title=r['title'], ch=r['ch'], q=r['q'],
                   cuts=len(cut_t), cut_sec=round(dur / (len(cut_t) + 1), 2), first_cut=round(cut_t[0], 2) if cut_t else dur,
                   cuts_3s=sum(1 for t in cut_t if t <= 3), motion=round(st.mean(yd), 2) if yd else 0,
                   motion_3s=round(st.mean(yd[:h]), 2) if yd else 0, bright=round(st.mean(ya), 1) if ya else 0,
                   bright_3s=round(st.mean(ya[:h]), 1) if ya else 0, sat=round(st.mean(sa), 1) if sa else 0)
        if r['grp'] == 'top' and r.get('rank', 0) < 80:
            for i in range(10):
                sh(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{i*0.3:.1f}', '-i', v, '-frames:v', '1', '-vf', 'scale=144:-1', f'{d}/h{i:02d}.jpg'])
            sh(['ffmpeg', '-loglevel', 'error', '-y', '-pattern_type', 'glob', '-i', f'{d}/h*.jpg', '-vf', 'tile=10x1', '-frames:v', '1', '-q:v', '5', f'{out}/head-{vid}.jpg'])
        return row
    except Exception as e:
        return dict(id=vid, grp=r['grp'], err=str(e)[:100])
    finally:
        subprocess.run(['rm', '-rf', d])
for i, r in enumerate(pick): r['rank'] = i
with ThreadPoolExecutor(8) as ex: rows = list(ex.map(one, pick))
json.dump(rows, open(f'{out}/deep.json', 'w'), ensure_ascii=False, indent=1)
ok = [r for r in rows if 'err' not in r]; print('ok', len(ok), 'err', len(rows) - len(ok))
for g in ('top', 'low'):
    x = [r for r in ok if r['grp'] == g]
    if not x: continue
    print(g, len(x), {k: round(st.median([r[k] for r in x]), 2) for k in ('dur', 'cut_sec', 'first_cut', 'cuts_3s', 'motion', 'motion_3s', 'bright', 'bright_3s', 'sat')})
