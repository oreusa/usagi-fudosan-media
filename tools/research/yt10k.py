# yt10k.py q10k.txt out.csv : 検索1行ごとに YouTube ショートを200本、数字だけ集める（動画は落とさない）
import sys, json, subprocess, csv, os, collections
qs = [l.strip() for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]
N = int(os.environ.get('PERQ', '200'))
seen = {}; rows = []
for q in qs:
    for suf in ('',):
        import urllib.parse
        u = 'https://www.youtube.com/results?search_query=' + urllib.parse.quote(q) + '&sp=EgIYAQ%253D%253D'  # 4分未満だけ（12/9 1回目は #shorts を付けても8割が長い動画だった）
        r = subprocess.run(['yt-dlp', '--flat-playlist', '-J', '-I', f'1:{N}', '--extractor-args', 'youtube:lang=ja', u], capture_output=True, text=True, timeout=900)
        try: es = json.loads(r.stdout).get('entries') or []
        except Exception: es = []
        n = 0
        for e in es:
            if not e or not e.get('id') or e['id'] in seen: continue
            seen[e['id']] = 1; n += 1
            rows.append({'q': q, 'id': e['id'], 'url': e.get('url') or '', 'title': (e.get('title') or '').replace('\n', ' '),
                         'views': e.get('view_count') or '', 'dur': e.get('duration') or '', 'ch': e.get('channel') or e.get('uploader') or '',
                         'ch_id': e.get('channel_id') or '', 'short': 1 if '/shorts/' in (e.get('url') or '') else 0})
        print(q, len(es), 'new', n, flush=True)
with open(sys.argv[2], 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('rows', len(rows))
