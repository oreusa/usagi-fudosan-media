# mk11.py ms|om : 12/9 リールの作業場（mk10 と同じ形・摩耶山 掬星台／表参道イルミネーション）
import json,sys,os,copy
S='/tmp/claude-0/-home-user/26a03ff5-4665-5ecb-80de-75bf562d97ce/scratchpad'; R='/home/user/usagi-fudosan-media'
r=sys.argv[1]; W=f'{S}/{r}9'; os.makedirs(W+'/p',exist_ok=True); M=f'{S}/m1209'
VO={'ms':'shots/voice/maya-1209','om':'shots/voice/omotesando-1209'}[r]
v=lambda n:f'{VO}/20-{n:02d}.wav'
# 閃の合格 摩耶山5本（ゴンドラは2回頼んで動かせず＝絵）・表参道9本。止め絵を3つ続けない・最後の4カットで絵は1枚まで
MAP={'ms':{1:'ms-02',2:'ms-06',3:'ms-03',4:'ms-04',5:'ms-05',6:'ms-06:f',7:'ms-07',8:'ms-02:f',9:'ms-09',10:'ms-01',11:'ms-12',12:'ms-03:rf'},
     'om':{1:'om-01',2:'om-02',3:'om-03',4:'om-04',5:'om-05',6:'om-06',7:'om-07',8:'om-08',9:'om-09',10:'om-10',11:'om-11',12:'om-12'}}[r]
if len(sys.argv)>2:
    for kv in sys.argv[2:]: k,s=kv.split('='); MAP[int(k)]=s
CAP={'ms':[("春まで乗れなくなる夜景","Closed until spring"),("海ぞいの街がぜんぶ光る","The whole coast lights up"),("まずはケーブルカーで","First, the cable car"),("ロープウェーに乗りかえ","Then the ropeway"),("摩耶山 掬星台","Mt. Maya Kikuseidai"),("日本三大夜景のひとつ","One of Japan's top 3 night views"),("星をすくう台と書く","Its name: 'scooping stars'"),("1000万ドルの夜景","The $10 million view"),("見上げると冬の星","Winter stars above"),("週末の最終は夜7時50分","Last ropeway 7:50 pm, weekends"),("平日も5時半まで","Weekdays until 5:30 pm"),("往復1560円・火曜休み","¥1,560 return · closed Tue")],
'om':[("27日で消える光の並木","Gone after Dec 27"),("車も人も金色の下へ","Cars and people under gold"),("原宿駅 神宮橋から","From Jingu Bridge, Harajuku"),("枝の先まで光の粒","Light to every branch tip"),("表参道イルミネーション","Omotesando Illumination"),("今年はディオールの光","Lit by Dior this year"),("もとは明治神宮への参道","Once the road to Meiji Jingu"),("入場無料・どこからでも","Free · walk in anywhere"),("表参道の交差点まで約1km","About 1 km of lights"),("日の入りから夜10時まで","Sunset to 10 pm"),("点いてすぐの青い空","Best: the blue hour"),("12月の日の入りは4時半ごろ","Sunset around 4:30 pm")]}[r]
N=12; d=round((82.0-8.0-17.4+0.8*(N+1))/N,3); spd=round(5.0/(d+0.1),3)
segs=[{'f':f'{W}/intro.mp4','d':8.0}]; jobs=[]; still=[]
for k in range(1,N+1):
    src=MAP[k]; n,_,fl=src.partition(':'); p=f'{W}/p/p{k:02d}.mp4'; mp=f'{M}/{n}.mp4'
    if os.path.exists(mp):
        ex=(',hflip' if 'f' in fl else '')+(',reverse' if 'r' in fl else '')
        jobs.append(f'ffmpeg -v error -y -i {mp} -an -vf "setpts=PTS/{spd}{ex},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,eq=gamma=1.12:saturation=1.15,unsharp=5:5:0.6" -c:v libx264 -crf 16 -preset fast -pix_fmt yuv420p {p}')
    else:
        still.append((k,n)); jobs.append(f'python3 tools/muse_reel/hikari_ugoki.py {M}/png/{n}.png {d+0.6} {p} {k}')
    j,e=CAP[k-1]; fs=32 if len(j)<=11 else 28 if len(j)<=13 else 24
    segs.append({'f':p,'d':d,'j':j,'e':e,'fs':fs,'v':[v(k-1)]})
segs.append({'f':f'{W}/outro.mp4','d':17.4,'v':[v(12)]})
json.dump({'segs':segs},open(W+'/spec.json','w'),ensure_ascii=False,indent=0)
open(W+'/jobs.txt','w').write('\n'.join(jobs)+'\n')
# 表紙・案内（12/6b で OK の形・粒なし）
grade={"gain":[1.3,0.95,0.7],"bright":0.62,"sat":0.85,"con":1.1}
I={"cover":f"{S}/hy5/nuno.png","scene":f"{W}/sc-first.png","board":[279,857,553,1419],"pagebox":[284,829,563,1409],"pic":[88,456,228,795],"inset":40,"push":0.22,
 "rule":199,"hook_end":9.0,"dur":8.0,"open":[2.0,4.4],"dive":[5.2,8.0],"fx":"midori",
 "fxp":{"plate":[564,1237,22],"logo":[564,928,300],"erase":[504,819,624,1039,190],"glints":[[569,793],[494,898],[669,993]]},
 "scene_vid":f"{W}/p/p01.mp4","scene_t":0.0,"hook_scale":1.1,"mv":"kirameki","grade":grade,"beam_col":[150,115,80],"dust_col":[255,235,210],
 "plate_fill":[255,238,200,245],"plate_shadow":[20,10,0,160],"motes":0,"dust":0,"spk":0}
if r=='ms':
    I.update(logo=f'{R}/tools/muse_reel/a/logo_k.png',plate_t='摩耶山 掬星台',hook_en='Mt. Maya Kikuseidai · Kobe Night View',
      page=[[69,"冬の夜の記録",24,215],[114,"摩耶山 掬星台",30,235],[164,"星をすくう夜景",42,240]],hook=[["1月から春まで、",54],["乗れなくなる夜景",56]])
    top=[[62,"摩耶山 掬星台",30,235],[108,"1000万ドルの夜景",40,240],[146,"Mt. Maya Kikuseidai",20,200]]
    L=["2027年1月12日〜3月19日は運休","ロープウェー最終 金土日祝19:50","月水木は17:30まで・火曜定休","ケーブル＋ロープウェー往復1560円","標高約700m・日本三大夜景のひとつ","まやケーブル駅（三宮から市バス）"]
else:
    I.update(logo=f'{R}/tools/muse_reel/a/logo_kanto.png',plate_t='表参道の光',hook_en='Omotesando Illumination 2026',
      page=[[69,"冬の夜の記録",24,215],[114,"表参道",30,235],[164,"1キロの光の並木",40,240]],hook=[["27日で消える、",54],["1キロの光の並木",56]])
    top=[[62,"表参道イルミネーション",28,235],[108,"金色のケヤキ並木",40,240],[146,"Omotesando Illumination",20,200]]
    L=["12月27日まで・入場無料","日の入り〜22:00","ケヤキ並木 約1km","シャンパンゴールドの光","特別協力 明治神宮","原宿駅・表参道駅・明治神宮前駅"]
E=copy.deepcopy(I); [E.pop(x) for x in ('scene_vid','scene_t')]
E.update(scene=f'{W}/sc-last.png',pic=[152,392,192,552],inset=30,tag='o',rule=172,hook=[],hook_end=0,dur=15.6,open=[1.2,3.0],dive=[13.4,15.6],base_dur=9.2,base_dive=[7.0,9.2],
  page=top+[[600,L[0],30,240],[645,L[1],21,225],[680,L[2],21,225],[715,L[3],21,225],[752,L[4],20,220],[782,L[5],20,220]])
json.dump(I,open(W+'/in.json','w'),ensure_ascii=False); json.dump(E,open(W+'/end.json','w'),ensure_ascii=False)
print(r,'d=',d,'spd=',spd,'stills:',still)
