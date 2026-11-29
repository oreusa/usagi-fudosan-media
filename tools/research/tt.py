# 競合の TikTok を集める：各アカウント/タグの動画を再生の多い順に4本 → 1秒ごとの絵の一覧（はじめは0.5秒ごと）と数字
import sys, json, subprocess, os, re
lst, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
try: rows = json.load(open(f'{out}/list.json'))
except Exception: rows = []
def sh(c): return subprocess.run(c, capture_output=True, text=True)
for u in [l.strip() for l in open(lst) if l.strip() and not l.startswith('#')]:
    r = sh(['yt-dlp', '--flat-playlist', '-J', '--playlist-end', '40', u])
    if r.returncode: print('NG', u, r.stderr[-300:]); rows.append({'src': u, 'err': r.stderr[-300:]}); continue
    es = [e for e in (json.loads(r.stdout).get('entries') or []) if e]
    es.sort(key=lambda e: -(e.get('view_count') or 0)); print(u, len(es))
    N = int(os.environ.get('TOPN', '4'))
    for e in es[:N]:
        if os.path.exists(f"{out}/{e.get('id')}-sheet.jpg"): continue
        vu = e.get('url') or e.get('webpage_url'); vid = str(e.get('id'))
        d = f'{out}/{vid}'; os.makedirs(d, exist_ok=True)
        r2 = sh(['yt-dlp', '-f', 'b[height<=1080]/b', '-o', f'{d}/v.%(ext)s', '--write-info-json', vu])
        fs = [f for f in os.listdir(d) if f.startswith('v.') and not f.endswith('.json')]
        info = {}
        try: info = json.load(open(f'{d}/v.info.json'))
        except Exception: pass
        row = {'src': u, 'id': vid, 'url': vu, 'title': info.get('title') or e.get('title'), 'desc': info.get('description'),
               'views': info.get('view_count') or e.get('view_count'), 'likes': info.get('like_count'), 'comments': info.get('comment_count'),
               'saves': info.get('save_count') or info.get('repost_count'), 'dur': info.get('duration') or e.get('duration'),
               'uploader': info.get('uploader') or info.get('channel'), 'track': info.get('track'), 'artist': info.get('artist'), 'date': info.get('upload_date')}
        if fs:
            v = f'{d}/{fs[0]}'; dur = float(row['dur'] or 30)
            ts = [0, .5, 1, 1.5, 2, 3] + [t for t in range(4, int(dur), 2)]
            for i, t in enumerate(ts[:36]):
                sh(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(t), '-i', v, '-frames:v', '1', '-vf', 'scale=270:-1', f'{d}/f{i:02d}.jpg'])
            sh(['ffmpeg', '-loglevel', 'error', '-y', '-pattern_type', 'glob', '-i', f'{d}/f*.jpg', '-vf', 'tile=9x4', '-frames:v', '1', f'{out}/{vid}-sheet.jpg'])
            # 最初の3秒を0.2秒ごと（字の出方・動き方を見る）
            for i in range(15):
                sh(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{i*0.2:.1f}', '-i', v, '-frames:v', '1', '-vf', 'scale=216:-1', f'{d}/h{i:02d}.jpg'])
            sh(['ffmpeg', '-loglevel', 'error', '-y', '-pattern_type', 'glob', '-i', f'{d}/h*.jpg', '-vf', 'tile=15x1', '-frames:v', '1', f'{out}/{vid}-head.jpg'])
            # カットの数（場面の切り替わり）と動きの量（となりのコマとの差の平均）
            r3 = sh(['ffmpeg', '-hide_banner', '-i', v, '-vf', 'scale=270:-1,scdet=t=10,signalstats,metadata=print', '-an', '-f', 'null', '-'])
            cuts = len(re.findall(r'lavfi.scd.time', r3.stderr)); yd = [float(x) for x in re.findall(r'YDIF=([0-9.]+)', r3.stderr)]
            row['cuts'] = cuts; row['cut_sec'] = round(dur / (cuts + 1), 2); row['motion'] = round(sum(yd) / max(1, len(yd)), 2)
            sh(['bash', '-c', f'rm -f {d}/f*.jpg {d}/h*.jpg {d}/v.mp4 {d}/v.webm'])
        rows.append(row); print(json.dumps(row, ensure_ascii=False)[:300])
json.dump(rows, open(f'{out}/list.json', 'w'), ensure_ascii=False, indent=1)
