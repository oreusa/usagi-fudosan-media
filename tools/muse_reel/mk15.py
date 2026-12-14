# mk15.py nb|ao : 12/15 リール（なばなの里／青の洞窟 SHIBUYA）。mk14 の写し。mk12.py と同じ形・本の設定は 1 行も変えていない。
# 使い方：動画を /tmp/h15/m/<名>.mp4・絵を /tmp/h15/m/png/<名>.png に置き、python3 tools/muse_reel/mk15.py nb → kata-1212.md の 7 の順で組み立て
import json,sys,os,copy
R='/home/user/usagi-fudosan-media'; H='/tmp/h15'
r=sys.argv[1]; W=f'{H}/{r}'; os.makedirs(W+'/p',exist_ok=True); M=f'{H}/m'
VO={'nb':'shots/voice/nabana-1215','ao':'shots/voice/aodo-1215'}[r]
v=lambda n:f'{VO}/20-{n:02d}.wav'
MAP={k:f'{r}-{k:02d}' for k in range(1,13)}
if r=='nb': MAP.update({4:'nb-06',5:'nb-04',6:'nb-07',7:'nb-05'})  # 夜の台本見直し：トンネル3連続を崩す
for kv in sys.argv[2:]: k,s=kv.split('='); MAP[int(k)]=s
CAP={'nb':[("三重・桑名 なばなの里","Kuwana, Mie"),("23回目の冬","23rd winter"),("光のトンネル 約200m","A 200 m tunnel"),("光の大河","River of light"),("花びらの形の光","Petal lights"),("幅約8m・長さ約130m","8 m by 130 m"),("絶景に選ばれたトンネル","A world-class view"),("野生の楽園","Wild paradise"),("ショー 約10分30秒","A 10-minute show"),("初登場 ゴールデンサファリ","Golden Safari"),("鐘で灯るツインツリー","Twin trees"),("2027年5月31日まで","Until May 31")],
'ao':[("渋谷 青の洞窟","Shibuya Blue Cave"),("約50万球","500,000 lights"),("公園通り〜代々木公園","Koen-dori to Yoyogi"),("2014年 中目黒から","Since 2014"),("2016年から渋谷","In Shibuya since 2016"),("昨年までの渋谷8回で","8 seasons by 2025"),("累計1,650万人以上","16.5 million visitors"),("初登場 THE BLUE TREE","A new tree"),("映像で替わる表情","Changing faces"),("札幌・大阪・福岡でも","Also in other cities"),("17時 点灯","Lights on at 5 pm"),("12月27日まで","Until Dec 27")]}[r]
N=12; d=round((82.0-8.0-17.4+0.8*2)/N,3); spd=round(5.0/(d+0.1),3)  # 12/12〜 カットの間は重ねず直に切る（本の出入りの2か所だけ重ねる）＝4.85秒
VX={'nb':'shots/voice/nabana-1215x','ao':'shots/voice/aodo-1215x'}[r]
segs=[{'f':f'{W}/intro.mp4','d':8.0,'v':[f'{VX}/20-00.wav'],'va':0.8}]; jobs=[]; miss=[]  # つかみの声は表紙の上で0.8秒から
for k in range(1,N+1):
    src=MAP[k]; n,_,fl=src.partition(':'); p=f'{W}/p/p{k:02d}.mp4'; mp=f'{M}/{n}.mp4'
    ex=(',hflip' if 'f' in fl else '')+(',reverse' if 'r' in fl else '')
    if not os.path.exists(mp):
        miss.append(n); jobs.append(f'HU_Z=0 python3 tools/muse_reel/hikari_ugoki.py {M}/png/{n}.png {d+0.6} {p} {k}')
    else:
        import subprocess as sp_
        L=float(sp_.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',mp]).decode())
        sx=round(min(1.0,(L-0.15)/(d+0.1)),3)  # 4.85秒なのでほぼ等速＝動きが速く見える  # 8秒の Veo は等速で頭から・5秒の閃は少しゆっくり
        jobs.append(f'ffmpeg -v error -y -i {mp} -an -vf "hqdn3d=1.2:1.2:3:3,setpts=PTS/{sx}{ex},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,eq=gamma=1.08:saturation=1.08,unsharp=5:5:0.7" -t {d+0.6} -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p {p}')
    j,e=CAP[k-1]; fs=32 if len(j)<=11 else 28 if len(j)<=13 else 24
    segs.append({'f':p,'d':d,'j':j,'e':e,'fs':fs,'v':[v(k-1)],**({'cut':True} if k>1 else {})})
segs.append({'f':f'{W}/outro.mp4','d':17.4,'v':[v(12),f'{VX}/20-01.wav'],'vb':9.0})  # 締めの声で最後の無言を短く
json.dump({'segs':segs},open(W+'/spec.json','w'),ensure_ascii=False,indent=0)
open(W+'/jobs.txt','w').write('\n'.join(jobs)+'\n')
# 本は 12/7 に OK の形そのまま（mk9.py と同じ：布の表紙 nuno.png・fx midori・2.0秒から開く）。勝手に変えない。
NUNO='/mnt/project-files/reel-research/hon1207/nuno.png'
grade={"gain":[1.3,0.95,0.7],"bright":0.62,"sat":0.85,"con":1.1}
I={"cover":NUNO,"scene":f"{W}/sc-first.png","board":[279,857,553,1419],"pagebox":[284,829,563,1409],"pic":[88,456,228,795],"inset":40,"push":0.22,
 "rule":199,"hook_end":5.4,"dur":8.0,"open":[2.0,4.4],"dive":[5.2,8.0],"fx":"midori",
 "fxp":{"plate":[564,1237,22],"logo":[564,928,300],"erase":[504,819,624,1039,190],"glints":[[569,793],[494,898],[669,993]]},
 "hook_scale":1.1,"mv":"kirameki","grade":grade,"beam_col":[150,115,80],"dust_col":[255,235,210],
 "plate_fill":[255,238,200,245],"plate_shadow":[20,10,0,160],"motes":0,"dust":0,"spk":0}
I.update(logo=f'{R}/tools/muse_reel/a/'+('logo_k.png' if r=='nb' else 'logo_kanto.png'),plate_t=('桑名' if r=='nb' else '渋谷'))
if r=='nb':
    I.update(hook_en='Nabana no Sato · Winter Illumination 2026-27',page=[[69,"冬の夜の記録",24,215],[114,"なばなの里",36,235],[164,"光の花の里",46,240]],hook=[["長さ約200mの、",54],["光の花のトンネル",56]])
    top=[[62,"なばなの里",34,235],[108,"光の花の里",40,240],[146,"Nabana no Sato 2026-27",20,200]]
    L=["2027年5月31日まで（1/6・7休み）","〜12/22・12/26〜2/28 3,200円","（コンビニ前売り3,000円・金券つき）","12/23〜25は日付指定 5,500円","3/1〜5/31は2,500円・小学生未満無料","近鉄長島駅からバス約10分"]
else:
    I.update(hook_en='Shibuya Blue Cave 2026',page=[[69,"冬の夜の記録",24,215],[114,"青の洞窟 SHIBUYA",30,235],[164,"青い並木の夜",44,240]],hook=[["渋谷が、",54],["17日間だけ青くなる",56]])
    top=[[62,"青の洞窟 SHIBUYA",30,235],[108,"青い並木の夜",40,240],[146,"SHIBUYA BLUE CAVE 2026",20,200]]
    L=["2026年12月27日（日）まで","17:00〜22:00（雨で変わることあり）","青の光 約50万球","渋谷公園通り〜代々木公園ケヤキ並木","初登場 青の洞窟 THE BLUE TREE","JR原宿駅・明治神宮前駅から歩いて約10分"]
E=copy.deepcopy(I)  # 12/14 夜の見直し：案内の字を大きく（24px）
E.update(scene=f'{W}/sc-last.png',pic=[152,392,192,552],inset=30,tag='o',rule=172,hook=[],hook_end=0,dur=15.6,open=[1.2,3.0],dive=[13.4,15.6],base_dur=9.2,base_dive=[7.0,9.2],
  page=top+[[592,L[0],28,240],[634,L[1],24,232],[672,L[2],22,225],[710,L[3],24,232],[748,L[4],24,232],[786,L[5],24,232]])
json.dump(I,open(W+'/in.json','w'),ensure_ascii=False); json.dump(E,open(W+'/end.json','w'),ensure_ascii=False)
print(r,'d=',d,'spd=',spd,'missing:',miss)
