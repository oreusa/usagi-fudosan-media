# mk14.py hp|mt : 12/14 リール（ひらかたパーク 光の遊園地／東京ミッドタウン しゃぼん玉の夜）。mk13 の写し。mk12.py と同じ形・本の設定は 1 行も変えていない。
# 使い方：動画を /tmp/h14/m/<名>.mp4・絵を /tmp/h14/m/png/<名>.png に置き、python3 tools/muse_reel/mk14.py hp → kata-1212.md の 7 の順で組み立て
import json,sys,os,copy
R='/home/user/usagi-fudosan-media'; H='/tmp/h14'
r=sys.argv[1]; W=f'{H}/{r}'; os.makedirs(W+'/p',exist_ok=True); M=f'{H}/m'
VO={'hp':'shots/voice/hirapa-1214','mt':'shots/voice/midtown-1214'}[r]
v=lambda n:f'{VO}/20-{n:02d}.wav'
MAP={k:f'{r}-{k:02d}' for k in range(1,13)}
for kv in sys.argv[2:]: k,s=kv.split('='); MAP[int(k)]=s
CAP={'hp':[("1912年から続く遊園地","Since 1912"),("続く遊園地で日本最古","Japan's oldest"),("光の遊園地 13年目","13th year"),("高さ約17mのお城","A 17 m castle"),("8つの塔","Eight towers"),("15分ごとのショー","Every 15 minutes"),("約500のランタン","500 lanterns"),("推し活ドア 8色","Doors in 8 colors"),("ゴールドのローズガーデン","Golden roses"),("夜も乗れる乗り物","Night rides"),("光るわたあめ 700円","Glowing cotton candy"),("土日祝 17時から","Weekends from 5 pm")],
'mt':[("江戸の大名屋敷のあと","A daimyo's garden"),("長州藩 毛利家の屋敷","The Mori estate"),("2007年 東京ミッドタウン","Since 2007"),("光の散歩道 約34万球","340,000 lights"),("毎正時と30分の演出","Every half hour"),("星空とオーロラの光","Stars and aurora"),("しゃぼん玉のショー","Bubble show"),("しゃぼん玉は12/20まで","Until Dec 20"),("入場無料・23時まで","Free until 11 pm"),("本物のもみの木 8.5m","A real fir tree"),("初登場 MIDWINTER LOUNGE","New lounge"),("12月25日まで","Until Dec 25")]}[r]
N=12; d=round((82.0-8.0-17.4+0.8*2)/N,3); spd=round(5.0/(d+0.1),3)  # 12/12〜 カットの間は重ねず直に切る（本の出入りの2か所だけ重ねる）＝4.85秒
VX={'hp':'shots/voice/hirapa-1214x','mt':'shots/voice/midtown-1214x'}[r]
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
 "rule":199,"hook_end":9.0,"dur":8.0,"open":[2.0,4.4],"dive":[5.2,8.0],"fx":"midori",
 "fxp":{"plate":[564,1237,22],"logo":[564,928,300],"erase":[504,819,624,1039,190],"glints":[[569,793],[494,898],[669,993]]},
 "hook_scale":1.1,"mv":"kirameki","grade":grade,"beam_col":[150,115,80],"dust_col":[255,235,210],
 "plate_fill":[255,238,200,245],"plate_shadow":[20,10,0,160],"motes":0,"dust":0,"spk":0}
I.update(logo=f'{R}/tools/muse_reel/a/'+('logo_k.png' if r=='hp' else 'logo_kanto.png'),plate_t=('枚方' if r=='hp' else '六本木'))
if r=='hp':
    I.update(hook_en='Hirakata Park · Park of Lights 2026-27',page=[[69,"冬の夜の記録",24,215],[114,"ひらかたパーク",34,235],[164,"光の遊園地",46,240]],hook=[["1912年から続く、",54],["光の遊園地",58]])
    top=[[62,"ひらかたパーク",32,235],[108,"光の遊園地",40,240],[146,"Hirakata Park 2026-27",20,200]]
    L=["2027年4月4日まで（土日祝と特定日）","17:00〜閉園（2月17:30〜・3〜4月18:00〜）","お城のショー 毎時00・15・30・45分","入園 大人2,000円・小学生まで1,200円","12/19・20・23〜25 19:30〜 Christmas Gnome Night","京阪 枚方公園駅から歩いて約5分"]
else:
    I.update(hook_en='MIDTOWN CHRISTMAS 2026 · Roppongi',page=[[69,"冬の夜の記録",24,215],[114,"東京ミッドタウン",32,235],[164,"しゃぼん玉の夜",42,240]],hook=[["江戸の大名の庭に、",54],["しゃぼん玉が舞う",56]])
    top=[[62,"東京ミッドタウン",30,235],[108,"しゃぼん玉の夜",38,240],[146,"MIDTOWN CHRISTMAS 2026",20,200]]
    L=["芝生の光 12月25日まで・17:00〜23:00","しゃぼん玉は12月20日まで（4分ごと）","入場無料","光の散歩道 2027年2月23日まで","本物のもみの木のツリー 8.5m","都営大江戸線 六本木駅 直結"]
E=copy.deepcopy(I)
E.update(scene=f'{W}/sc-last.png',pic=[152,392,192,552],inset=30,tag='o',rule=172,hook=[],hook_end=0,dur=15.6,open=[1.2,3.0],dive=[13.4,15.6],base_dur=9.2,base_dive=[7.0,9.2],
  page=top+[[600,L[0],30,240],[645,L[1],21,225],[680,L[2],21,225],[715,L[3],21,225],[752,L[4],20,220],[782,L[5],20,220]])
json.dump(I,open(W+'/in.json','w'),ensure_ascii=False); json.dump(E,open(W+'/end.json','w'),ensure_ascii=False)
print(r,'d=',d,'spd=',spd,'missing:',miss)
