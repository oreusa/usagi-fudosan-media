"""Wikimedia Commons から使える許諾（CC0・PD・CC BY・CC BY-SA）の音だけを集める。list.txt：key|検索語"""
import json, os, re, subprocess, sys, time, urllib.parse, urllib.request, urllib.error
API = 'https://commons.wikimedia.org/w/api.php'
UA = {'User-Agent': 'SfxFetchBot/1.1 (small personal script; 1 request per 3s)'}
OK = re.compile(r'(cc0|public domain|^pd|cc by(-sa)? ?[0-9.]*$|cc-by)', re.I)
def fetch(url, t=60):
    for i in range(6):
        time.sleep(3)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=t).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(20 * (i + 1))
    raise RuntimeError('429 x6')
def get(params):
    return json.loads(fetch(API + '?' + urllib.parse.urlencode({**params, 'format': 'json', 'maxlag': 5})))
BAD = re.compile(r'(music|song|ISRC|kevin macleod|album|podcast|speech|LL-Q|pronunciation|interview|woman|human|man |voice|car|rain)', re.I)
SH, NS = int(os.environ.get('SHARD', 0)), int(os.environ.get('NSHARD', 1))
out = 'dino/sfx/raw'; os.makedirs(out, exist_ok=True)
cred = {}
lines = [l for l in open('dino/sfx/list.txt') if '|' in l]
for line in lines[SH::NS]:
    key, terms = [s.strip() for s in line.split('|', 1)]
    got = 0
    for term in [t.strip() for t in terms.split(' OR ')]:
        if got >= 3: break
        try:
            r = get({'action': 'query', 'list': 'search', 'srnamespace': 6, 'srlimit': 30, 'srsearch': term + ' filetype:audio'})
        except Exception as e:
            print('search fail', term, e); continue
        titles = [h['title'] for h in r.get('query', {}).get('search', [])]
        if not titles: continue
        info = get({'action': 'query', 'prop': 'imageinfo', 'iiprop': 'url|extmetadata|mime|size', 'titles': '|'.join(titles[:30])})
        for p in info.get('query', {}).get('pages', {}).values():
            if got >= 3: break
            ii = (p.get('imageinfo') or [{}])[0]
            em = ii.get('extmetadata', {})
            lic = em.get('LicenseShortName', {}).get('value', '')
            words = [w for w in re.findall(r'[a-z]+', term.lower()) if len(w) > 3 and w not in ('call', 'ambience', 'morning', 'heavy', 'away', 'into', 'water')] or [term.split()[0].lower()]
            if not OK.search(lic.strip()) or ii.get('size', 0) > 25e6: continue
            if BAD.search(p.get('title', '')) or not any(w in p.get('title', '').lower() for w in words): continue
            if 'audio' not in ii.get('mime', '') and not ii.get('url', '').lower().endswith(('.ogg', '.oga', '.wav', '.flac', '.mp3', '.opus')): continue
            if any(v['url'] == ii['url'] for v in cred.values()): continue
            name = f'{key}_{got + 1}'
            src = os.path.join(out, name + '.src')
            try:
                open(src, 'wb').write(fetch(ii['url'], 120))
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-t', '60', '-ac', '2', '-ar', '48000', os.path.join(out, name + '.wav')], check=True)
            except Exception as e:
                print('dl fail', p.get('title'), e); continue
            finally:
                if os.path.exists(src): os.remove(src)
            artist = re.sub('<[^>]+>', '', em.get('Artist', {}).get('value', '')).strip()
            cred[name] = {'title': p.get('title'), 'url': ii['url'], 'page': ii.get('descriptionurl', ''), 'license': lic, 'artist': artist, 'term': term}
            got += 1; print('OK', name, lic, p.get('title'), flush=True)
            json.dump(cred, open(f'dino/sfx/credits_{SH}.json', 'w'), ensure_ascii=False, indent=1)
    if got == 0: print('NONE', key)
json.dump(cred, open(f'dino/sfx/credits_{SH}.json', 'w'), ensure_ascii=False, indent=1)
print('total', len(cred))
