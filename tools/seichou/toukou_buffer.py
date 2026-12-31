# 夜の点検（投稿スレッド 20:33）が使う：Buffer の list_posts（sent・includeMetrics）の保存ファイルから stats/toukou.json を上書きで足す。
# 使い方: python3 tools/seichou/toukou_buffer.py <list_posts の保存ファイル> <D: YYYY-MM-DD>
# 12/10 夜：作業場にあった手元の道具をリポジトリへ（入れ物が消えても残るように）。
import json,re,sys,os
from datetime import datetime,timedelta,timezone
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','book')); import book
F,DD=sys.argv[1],sys.argv[2]; JST=timezone(timedelta(hours=9))
src=open('tools/seichou/gakushu.py',encoding='utf-8').read()
g={'_r2':re}; exec(src[src.index('KATA = ['):src.index('_kt = {}')],g); kata=g['kata']
a=json.load(open(F)); t=a[0]['text']; k=t.find('{"rateLimit'); d=json.loads(t[:k] if k>0 else t)
T=json.load(open('stats/toukou.json')); old={(r['day'],r['svc'],r['slot']):r for r in T['rows']}; sch={}
for p in d['edges']:
    n=p['node']; due=datetime.fromisoformat(n['dueAt'].replace('Z','+00:00')).astimezone(JST)
    day=due.strftime('%Y-%m-%d'); slot=due.strftime('%H:%M'); svc='threads' if n['channelService']=='threads' else 'x'
    if day not in sch:
        fp=f'schedule/{day}.json'; v=json.load(open(fp)) if os.path.exists(fp) else []
        sch[day]=v.get('posts',[]) if isinstance(v,dict) else v
    dr=next((r for r in sch[day] if r.get('time')==slot and ((svc=='threads' and r.get('threads_text')) or (svc=='x' and r.get('x_text')))),{})
    m={x['type']:x['value'] for x in n.get('metrics') or []}
    views=int(m.get('views',m.get('impressions',0)) or 0); likes=int(m.get('reactions',0) or 0)
    own=dr.get('threads_thread' if svc=='threads' else 'x_thread') or []
    if svc=='threads' and day>='2027-01-01': own=book.hp_saki_th([dr.get('threads_text') or '']+own)[1:]  # 予約の時に返信を1つにまとめた分は、出た数で引く
    rep=max(0,int(m.get('comments',0) or 0)-len(own))
    head=(n['text'] or '').strip().splitlines()[0] if n['text'] else ''
    row={'day':day,'svc':svc,'slot':slot,'type':dr.get('type') or '','head':head,'kata':kata(head),'pic':bool(n.get('assets')),'views':views,'likes':likes,'replies':rep}
    o=old.get((day,svc,slot))
    if o and views==0 and (o.get('views') or 0)>0: row['views']=o['views']; row['likes']=max(likes,o.get('likes',0))
    old[(day,svc,slot)]=row
cut=(datetime.fromisoformat(DD)-timedelta(days=60)).strftime('%Y-%m-%d')
T['rows']=sorted([r for r in old.values() if r['day']>=cut],key=lambda r:(r['day'],r['slot'],r['svc']))
kc={'Threads':{},'X':{}}
for r in T['rows']:
    if r['day']==DD: b=kc['Threads' if r['svc']=='threads' else 'X']; b[r['kata']]=b.get(r['kata'],0)+1
T['kata_count'][DD]=kc
json.dump(T,open('stats/toukou.json','w'),ensure_ascii=False,indent=1)
y=(datetime.fromisoformat(DD)-timedelta(days=1)).strftime('%Y-%m-%d')
for r in T['rows']:
    if r['day']>=y: print(r['day'][5:],r['svc'][:2],r['slot'],r['type'][:7],r['views'],r.get('likes',0),r.get('replies',0),r['head'][:34])
