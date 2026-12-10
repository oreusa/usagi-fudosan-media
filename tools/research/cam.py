# 12/9 owner「動きもない・撮り方下手・センスない・調査して改善」：参考の作り手の動画を落として、カットごとのカメラの動き（横・縦・寄り・回り）と被写体の動き・色を数で測る
import sys, json, subprocess, os, re
import numpy as np, cv2
lst, out = sys.argv[1], sys.argv[2]; QUAL = {}; os.makedirs(out, exist_ok=True)
TOPN = int(os.environ.get('TOPN', '8'))
def sh(c): return subprocess.run(c, capture_output=True, text=True)
rows = []
def analyze(v, d):
    cap = cv2.VideoCapture(v); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    prev = None; per = []; frames_small = []; q_sharp, q_p5, q_p95 = [], [], []
    global QUAL
    k = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(f, (180, 320)), cv2.COLOR_BGR2GRAY)
        if k % 10 == 0:
            gq = cv2.cvtColor(cv2.resize(f, (540, 960), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
            q_sharp.append(float(cv2.Laplacian(gq, cv2.CV_64F).var())); q_p5.append(float(np.percentile(gq, 5))); q_p95.append(float(np.percentile(gq, 95)))
        hsv = cv2.cvtColor(cv2.resize(f, (90, 160)), cv2.COLOR_BGR2HSV)
        rec = {'t': k / fps, 'Y': float(g.mean()), 'S': float(hsv[..., 1].mean())}
        if prev is not None:
            diff = float(np.abs(g.astype(np.float32) - prev.astype(np.float32)).mean()); rec['diff'] = diff
            p0 = cv2.goodFeaturesToTrack(prev, 200, 0.01, 6)
            if p0 is not None and len(p0) > 12:
                p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None)
                a, b = p0[st == 1], p1[st == 1]
                if len(a) > 10:
                    M, inl = cv2.estimateAffinePartial2D(a, b, ransacReprojThreshold=2)
                    if M is not None:
                        s = float(np.hypot(M[0, 0], M[1, 0])); r = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
                        rec.update(dx=float(M[0, 2]), dy=float(M[1, 2]), zoom=s - 1, rot=r)
                        res = np.linalg.norm((a @ M[:, :2].T + M[:, 2]) - b, axis=1)
                        rec['local'] = float(np.median(res))  # 被写体の動き（カメラ以外）
        per.append(rec); prev = g; k += 1
    diffs = [p.get('diff', 0) for p in per]
    cuts = [i for i in range(1, len(diffs)) if diffs[i] > max(18, 4 * np.median(diffs[max(0, i - 15):i + 15]) )]
    shots = []; bnd = [0] + cuts + [len(per)]
    for a, b in zip(bnd[:-1], bnd[1:]):
        seg = [p for p in per[a + 1:b] if 'dx' in p]
        if b - a < 3: continue
        def m(key): return float(np.mean([p[key] for p in seg])) if seg else 0.0
        shots.append({'t0': round(per[a]['t'], 2), 'len': round((b - a) / fps, 2), 'dx': round(m('dx') * fps, 1), 'dy': round(m('dy') * fps, 1),
                      'zoom%/s': round(m('zoom') * fps * 100, 2), 'rot/s': round(m('rot') * fps, 2), 'local': round(m('local'), 2),
                      'Y': round(float(np.mean([p['Y'] for p in per[a:b]])), 1), 'S': round(float(np.mean([p['S'] for p in per[a:b]])), 1)})
    QUAL = {'sharp': round(float(np.median(q_sharp)), 1) if q_sharp else None, 'black': round(float(np.median(q_p5)), 1) if q_p5 else None,
            'white': round(float(np.median(q_p95)), 1) if q_p95 else None}
    cap.release()
    return shots, fps, len(per)
srcs = [l.strip() for l in open(lst) if l.strip() and not l.startswith('#')]
for u in srcs:
    if u.startswith('http') and '/video/' in u: es = [{'url': u, 'id': u.rstrip('/').split('/')[-1]}]
    else:
        r = sh(['yt-dlp', '--flat-playlist', '-J', '--playlist-end', '60', u])
        if r.returncode: print('NG', u, r.stderr[-300:]); rows.append({'src': u, 'err': r.stderr[-300:]}); continue
        es = [e for e in (json.loads(r.stdout).get('entries') or []) if e]
        es.sort(key=lambda e: -(e.get('view_count') or 0)); es = es[:TOPN]
    print(u, len(es))
    for e in es:
        vu = e.get('url') or e.get('webpage_url'); vid = str(e.get('id')); d = f'{out}/{vid}'; os.makedirs(d, exist_ok=True)
        sh(['yt-dlp', '-f', 'b[height<=1080]/b', '-o', f'{d}/v.%(ext)s', '--write-info-json', vu])
        fs = [f for f in os.listdir(d) if f.startswith('v.') and not f.endswith('.json')]
        info = {}
        try: info = json.load(open(f'{d}/v.info.json'))
        except Exception: pass
        row = {'src': u, 'id': vid, 'url': vu, 'title': info.get('title') or e.get('title'), 'views': info.get('view_count') or e.get('view_count'),
               'likes': info.get('like_count'), 'saves': info.get('save_count') or info.get('repost_count'), 'dur': info.get('duration'),
               'uploader': info.get('uploader'), 'track': info.get('track'), 'date': info.get('upload_date')}
        if fs:
            v = f'{d}/{fs[0]}'
            shots, fps, n = analyze(v, d); row['shots'] = shots; row['n_shots'] = len(shots); row['qual'] = QUAL
            row['res'] = sh(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,bit_rate', '-of', 'csv=p=0', v]).stdout.strip()
            # カットごとに 頭・真ん中・終わり の3コマ
            ims = []
            for s in shots[:14]:
                for q in (0.1, 0.5, 0.9):
                    t = s['t0'] + s['len'] * q; fn = f'{d}/c{len(ims):03d}.jpg'
                    sh(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{t:.2f}', '-i', v, '-frames:v', '1', '-vf', 'scale=180:-1', fn]); ims.append(fn)
            if ims:
                sh(['ffmpeg', '-loglevel', 'error', '-y', '-pattern_type', 'glob', '-i', f'{d}/c*.jpg', '-vf', 'tile=9x5:padding=2', '-frames:v', '1', f'{out}/{vid}-shots.jpg'])
            sh(['ffmpeg', '-loglevel', 'error', '-y', '-i', v, '-t', '30', '-vf', 'scale=360:-2', '-c:v', 'libx264', '-crf', '28', '-an', f'{out}/{vid}-360.mp4'])
            sh(['bash', '-c', f'rm -rf {d}'])
        rows.append(row); print(json.dumps({k: row.get(k) for k in ('id', 'views', 'dur', 'n_shots')}, ensure_ascii=False))
json.dump(rows, open(f'{out}/list.json', 'w'), ensure_ascii=False, indent=1)
