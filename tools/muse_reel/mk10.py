# mk10.py sgt|yn : 12/8 リールの作業場（mk9 と同じ形・届いた mp4 は加工・無い所は絵を hikari_ugoki・順番は MAP）
import json,sys,os,copy
S='/tmp/claude-0/-home-user/26a03ff5-4665-5ecb-80de-75bf562d97ce/scratchpad'; R='/home/user/usagi-fudosan-media'
r=sys.argv[1]; W=f'{S}/{r}8'; os.makedirs(W+'/p',exist_ok=True); M=f'{S}/m1208'
VO={'sgt':'shots/voice/sagano-1208','yn':'shots/voice/yorunoyo-1208'}[r]
v=lambda n:f'{VO}/20-{n:02d}.wav'
# カット番号 -> 素材（':f' 左右反転 ':r' 逆再生）。閃の合格は 嵯峨野5本・ヨルノヨ5本 → 同じ動画を反転で使い回し、止め絵を3つ続けない
MAP={'sgt':{1:'sgt-01',2:'sgt-02',3:'sgt-03',4:'sgt-04',5:'sgt-05',6:'sgt-09:f',7:'sgt-07',8:'sgt-08',9:'sgt-09',10:'sgt-10',11:'sgt-01:rf',12:'sgt-02:f'},
     'yn':{1:'yn-01',2:'yn-02',3:'yn-03',4:'yn-04',5:'yn-05',6:'yn-06',7:'yn-07',8:'yn-08',9:'yn-09',10:'yn-02:f',11:'yn-11',12:'yn-01:rf'}}[r]
if len(sys.argv)>2:
    for kv in sys.argv[2:]: k,s=kv.split('='); MAP[int(k)]=s
CAP={'sgt':[("この冬で引退する列車","Retiring this winter"),("最後の冬だけの光の列車","One last winter of light"),("トロッコ嵯峨駅へ","To Torokko Saga Station"),("木の椅子に裸電球","Wooden seats, bare bulbs"),("嵯峨野トロッコ 光の幻想列車","Sagano Romantic Train"),("約1000台の照明が谷を照らす","1,000 lights in the gorge"),("もとJRの線路","Once a JR line"),("窓ガラスのない5号車","Car No.5 has no windows"),("さかさまに光る木々","Trees mirrored in the river"),("保津峡駅の光る狸","Glowing tanuki at Hozukyo"),("速さは自転車くらい","About bicycle speed"),("片道約25分・夕方4時半から","25 min one way, from 4:30 pm")],
'yn':[("街が5分間だけ光で踊る","A city dancing for 5 minutes"),("ビルも船もいっせいに","Buildings & ships in sync"),("日本大通り駅から歩いて7分","7 min from Nihon-odori Sta."),("大さん橋の屋上へ","Up to the Osanbashi rooftop"),("ヨルノヨ 今年で7回目","YORUNOYO, 7th edition"),("25mの光のくじら","A 25 m whale of light"),("電気の75%以上が再生可能","75%+ renewable power"),("帆船日本丸にも光の絵","Light art on the Nippon Maru"),("高さ10mの光の箱","A 10 m cube of light"),("5時は氷川丸の汽笛が合図","Hikawa Maru's horn at 5 pm"),("山下公園側のデッキがおすすめ","Best view: the park-side deck"),("17:00〜21:05・30分おき","Every 30 min, 5 – 9 pm")]}[r]
N=12; d=round((82.0-8.0-17.4+0.8*(N+1))/N,3); spd=round(5.0/(d+0.1),3)
segs=[{'f':f'{W}/intro.mp4','d':8.0}]; jobs=[]; still=[]
for k in range(1,N+1):
    src=MAP[k]; n,_,fl=src.partition(':'); p=f'{W}/p/p{k:02d}.mp4'; mp=f'{M}/{n}.mp4'
    if os.path.exists(mp):
        ex=(',hflip' if 'f' in fl else '')+(',reverse' if 'r' in fl else '')
        jobs.append(f'ffmpeg -v error -y -i {mp} -an -vf "setpts=PTS/{spd}{ex},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,eq=gamma=1.12:saturation=1.15,unsharp=5:5:0.6" -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p {p}')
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
if r=='sgt':
    I.update(logo=f'{R}/tools/muse_reel/a/logo_k.png',plate_t='嵯峨野トロッコ',hook_en='Sagano Romantic Train · Light Fantasy 2026',
      page=[[69,"冬の夜の記録",24,215],[114,"嵯峨野トロッコ",30,235],[164,"光の幻想列車",42,240]],hook=[["35年走った列車、",54],["この冬で引退です",56]])
    top=[[62,"嵯峨野トロッコ",30,235],[108,"光の幻想列車",40,240],[146,"Sagano Romantic Train",20,200]]
    L=["12月29日まで（16日は運休）","夕方4時半ごろから最終列車まで","片道 大人880円","片道7.3km・約25分","初代の車両は12月29日で引退","トロッコ嵯峨駅（嵯峨嵐山駅となり）"]
else:
    I.update(logo=f'{R}/tools/muse_reel/a/logo_kanto.png',plate_t='ヨルノヨ',hook_en='YORUNOYO · Yokohama Night Lights 2026',
      page=[[69,"冬の夜の記録",24,215],[114,"ヨルノヨ",30,235],[164,"街が踊る5分",44,240]],hook=[["横浜の街が、5分間だけ",52],["光で踊ります",58]])
    top=[[62,"ヨルノヨ 2026",30,235],[108,"横浜の夜の光",40,240],[146,"YORUNOYO Yokohama",20,200]]
    L=["12月30日まで・入場無料","17:00〜21:05","ショーは30分おき・約5分","5時は氷川丸の汽笛が合図","大さん橋 山下公園側のデッキ","日本大通り駅から歩いて7分"]
E=copy.deepcopy(I); [E.pop(x) for x in ('scene_vid','scene_t')]
E.update(scene=f'{W}/sc-last.png',pic=[152,392,192,552],inset=30,tag='o',rule=172,hook=[],hook_end=0,dur=15.6,open=[1.2,3.0],dive=[13.4,15.6],base_dur=9.2,base_dive=[7.0,9.2],
  page=top+[[600,L[0],30,240],[645,L[1],21,225],[680,L[2],21,225],[715,L[3],21,225],[752,L[4],20,220],[782,L[5],20,220]])
json.dump(I,open(W+'/in.json','w'),ensure_ascii=False); json.dump(E,open(W+'/end.json','w'),ensure_ascii=False)
print(r,'d=',d,'spd=',spd,'stills:',still)
