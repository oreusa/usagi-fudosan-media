import json,sys
R='/home/user/usagi-fudosan-media/shots/pb3'; V='/tmp/e1210/vo'
P={'hp':dict(vo='hirapa-1210',bgm82='/tmp/e1210/S/hp1082B/v.mp4.bgm.wav',bgm45='/tmp/e1210/S/hp1045B/v.mp4.bgm.wav',
 hook=['15分ごとに','光のお城が動き出す','Hirakata Park · Osaka'],
 seq=[('clip','/tmp/e1210/mp4/hp-10.mp4'),('hp-02','arc',1),('hp-03','push',1),('hp-04','push',1),('hp-05','rise',1),('hp-06','rise',1),('hp-07','arc',-1),('hp-08','push',1),('hp-09','arc',1),('hp-01b','push',1),('hp-11','arc',-1),('hp-12','push',1)],
 end=dict(name='ひらかたパーク 光の遊園地',name_en='Hirakata Park — Winter Lights',tag='WINTER LIGHTS  #5',
  lines=['2027年4月4日まで（土日祝と特定日）','音楽と光のショー 15分ごと','光を見るだけなら 入園料 大人2,000円'],
  map=dict(pts=[[0.09,0.92],[0.19,0.90],[0.52,0.58],[0.9,0.08]],labels=[[0,'淀屋橋'],[2,'枚方公園駅・ひらかたパーク'],[3,'京都']])),
 end_img=dict(img=R+'/src/hp-01.jpg',dep=R+'/depth/hp-01.png')),
'es':dict(vo='enoshima-1210',bgm82='/tmp/e1210/S/es1082B/v.mp4.bgm.wav',bgm45='/tmp/e1210/S/es1045B/v.mp4.bgm.wav',
 hook=['500円で入れる','海の上の光の島','Enoshima · Kanagawa'],
 seq=[('clip','/tmp/e1210/mp4/es-01.mp4'),('clip','/tmp/e1210/mp4/es-02.mp4'),('es-03','push',1),('es-04','push',1),('es-05','arc',1),('es-06','rise',1),('es-07','push',1),('es-08','arc',-1),('clip','/tmp/e1210/mp4/es-09.mp4'),('es-10','arc',1),('es-11','push',1),('es-12','arc',-1)],
 end=dict(name='江の島 湘南の宝石',name_en='Enoshima — Shonan no Hoseki',tag='WINTER LIGHTS  #5',
  lines=['2027年2月28日まで 毎日17時点灯','平日20時まで・土日祝と12/19〜30は21時','サムエル・コッキング苑 17時以降 大人500円'],
  map=dict(pts=[[0.89,0.28],[0.20,0.47],[0.17,0.66],[0.12,0.86]],labels=[[0,'鎌倉'],[1,'江ノ島駅'],[3,'江の島シーキャンドル']])),
 end_img=dict(img=R+'/src/es-12.jpg',dep=R+'/depth/es-12.png'))}
k,T=sys.argv[1],float(sys.argv[2]); n=int(sys.argv[3]) if len(sys.argv)>3 else 12
p=P[k]; sp=json.load(open(f'/tmp/e1210/S/{k}1082B/spec.json'))
je={g['v'][0].split('/')[-1]:(g.get('j'),g.get('e')) for g in sp['segs'] if 'v' in g}
sc=[]
for i,s in enumerate(p['seq'][:n]):
    vo=f"{V}/{p['vo']}/20-{i:02d}.wav"; j,e=je.get(f'20-{i:02d}.wav',(None,None))
    d=dict(vo=vo,jp=j,en=e)
    if s[0]=='clip': d['clip']=s[1]
    else: d.update(img=f'{R}/src/{s[0]}.jpg',dep=f'{R}/depth/{s[0]}.png',move=s[1],dir=s[2],amt=0.9 if T<60 else 1.0)
    sc.append(d)
out=dict(wd=f'/tmp/e1210/r2/{k}{int(T)}n{n}',T=T,bgm=p['bgm82'] if T>60 else p['bgm45'],hook=p['hook'],end=p['end'],end_img=p['end_img'],end_vo=f"{V}/{p['vo']}/20-12.wav",end_d=6.0 if T>60 else 5.6,scenes=sc)
json.dump(out,open(f'/tmp/e1210/r2/{k}{int(T)}n{n}.json','w'),ensure_ascii=False,indent=1); print(out['wd'])
