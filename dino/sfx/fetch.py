"""Wikimedia Commons から使える許諾（CC0・PD・CC BY・CC BY-SA）の音だけを集める。list.txt：key|検索語"""
import json, os, re, subprocess, sys, urllib.parse, urllib.request
API = 'https://commons.wikimedia.org/w/api.php'
UA = {'User-Agent': 'dino-sfx-fetch/1.0 (personal film project)'}
OK = re.compile(r'(cc0|public domain|^pd|cc by(-sa)? ?[0-9.]*$|cc-by)', re.I)
def get(params):
    q = API + '?' + urllib.parse.urlencode({**params, 'format': 'json'})
    return json.load(urllib.request.urlopen(urllib.request.Request(q, headers=UA), timeout=60))
out = 'dino/sfx/raw'; os.makedirs(out, exist_ok=True)
cred = {}
for line in open('dino/sfx/list.txt'):
    if '|' not in line: continue
    key, terms = [s.strip() for s in line.split('|', 1)]
    got = 0
    for term in [t.strip() for t in terms.split(' OR ')]:
        if got >= 4: break
        try:
            r = get({'action': 'query', 'list': 'search', 'srnamespace': 6, 'srlimit': 15, 'srsearch': term + ' filetype:audio'})
        except Exception as e:
            print('search fail', term, e); continue
        titles = [h['title'] for h in r.get('query', {}).get('search', [])]
        if not titles: continue
        info = get({'action': 'query', 'prop': 'imageinfo', 'iiprop': 'url|extmetadata|mime|size', 'titles': '|'.join(titles[:15])})
        for p in info.get('query', {}).get('pages', {}).values():
            if got >= 4: break
            ii = (p.get('imageinfo') or [{}])[0]
            em = ii.get('extmetadata', {})
            lic = em.get('LicenseShortName', {}).get('value', '')
            if not OK.search(lic.strip()) or ii.get('size', 0) > 25e6: continue
            if 'audio' not in ii.get('mime', '') and not ii.get('url', '').lower().endswith(('.ogg', '.oga', '.wav', '.flac', '.mp3', '.opus')): continue
            if any(v['url'] == ii['url'] for v in cred.values()): continue
            name = f'{key}_{got + 1}'
            src = os.path.join(out, name + '.src')
            try:
                with urllib.request.urlopen(urllib.request.Request(ii['url'], headers=UA), timeout=120) as f, open(src, 'wb') as g: g.write(f.read())
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-t', '60', '-ac', '2', '-ar', '48000', os.path.join(out, name + '.wav')], check=True)
            except Exception as e:
                print('dl fail', p.get('title'), e); continue
            finally:
                if os.path.exists(src): os.remove(src)
            artist = re.sub('<[^>]+>', '', em.get('Artist', {}).get('value', '')).strip()
            cred[name] = {'title': p.get('title'), 'url': ii['url'], 'page': ii.get('descriptionurl', ''), 'license': lic, 'artist': artist, 'term': term}
            got += 1; print('OK', name, lic, p.get('title'), flush=True)
    if got == 0: print('NONE', key)
json.dump(cred, open('dino/sfx/credits.json', 'w'), ensure_ascii=False, indent=1)
print('total', len(cred))
