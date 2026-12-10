# mk12.py rn|ej : 12/12 リールの作業場（12/11 owner「昔の本開くやつからやり直したい」＝mk9 の 12/7 の形に戻す）
# 表紙は閉じた本（/tmp/bk の cover-kn/rpk に地名の札）＋ intro.py fx "g"。1秒以内に開き始める。82.0秒ちょうど。
import json,sys,os,copy
R='/home/user/usagi-fudosan-media'; H='/tmp/h12'
r=sys.argv[1]; W=f'{H}/{r}'; os.makedirs(W+'/p',exist_ok=True); M=f'{H}/m'
VO={'rn':'shots/voice/renaissance-1212','ej':'shots/voice/enoshima-1212'}[r]
v=lambda n:f'{VO}/20-{n:02d}.wav'
MAP={k:f'{r}-{k:02d}' for k in range(1,13)}
for kv in sys.argv[2:]: k,s=kv.split('='); MAP[int(k)]=s
CAP={'rn':[("100年前の建物が、夜だけ動く","A 100-year-old hall comes alive"),("大阪市中央公会堂","Osaka City Central Public Hall"),("1918年に完成","Completed in 1918"),("お金を出したのは、ひとりの商人","Built with one merchant's gift"),("答え：壁いっぱいの光の映像","Projection mapping"),("「大阪、光の祝夜祭」","Osaka, a Night of Light"),("約7分・12分ごとに上映","7 min, every 12 min"),("USJ 25周年の映像も","USJ 25th anniversary show"),("曲はVaundyの書き下ろし","Music by Vaundy"),("中之島公園から無料で","Free from Nakanoshima Park"),("最後の上映は21:20","Last show 9:20 pm"),("17:30〜・12月25日まで","5:30 pm, until Dec 25")],
'ej':[("光が降ってくる塔","A tower that rains light"),("神奈川・江の島","Enoshima, Kanagawa"),("点灯の前は、夕日の海","Sunset before the lights"),("晴れた日は富士山も","Mt. Fuji on clear days"),("17時、島の庭に光","Lights on at 5 pm"),("入口の大きなシャンデリア","The grand chandelier"),("答え：江の島シーキャンドル","Enoshima Sea Candle"),("てっぺんから光の雨","Light falling from the top"),("塔のまわりは光の海","A sea of light"),("日本三大イルミネーション","One of Japan's top three"),("7回目・2月28日まで","7th year, until Feb 28"),("庭は大人500円","Garden 500 yen")]}[r]
N=12; d=round((82.0-8.0-17.4+0.8*(N+1))/N,3); spd=round(5.0/(d+0.1),3)
segs=[{'f':f'{W}/intro.mp4','d':8.0}]; jobs=[]; miss=[]
for k in range(1,N+1):
    src=MAP[k]; n,_,fl=src.partition(':'); p=f'{W}/p/p{k:02d}.mp4'; mp=f'{M}/{n}.mp4'
    if not os.path.exists(mp): miss.append(n)
    ex=(',hflip' if 'f' in fl else '')+(',reverse' if 'r' in fl else '')
    jobs.append(f'ffmpeg -v error -y -i {mp} -an -vf "hqdn3d=1.2:1.2:3:3,setpts=PTS/{spd}{ex},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,eq=gamma=1.08:saturation=1.08,unsharp=5:5:0.7" -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p {p}')
    j,e=CAP[k-1]; fs=32 if len(j)<=11 else 28 if len(j)<=13 else 24
    segs.append({'f':p,'d':d,'j':j,'e':e,'fs':fs,'v':[v(k-1)]})
segs.append({'f':f'{W}/outro.mp4','d':17.4,'v':[v(12)]})
json.dump({'segs':segs},open(W+'/spec.json','w'),ensure_ascii=False,indent=0)
open(W+'/jobs.txt','w').write('\n'.join(jobs)+'\n')
I={"cover":f"{H}/cov-{r}.png","scene":f"{W}/sc-first.png","board":[268,858,552,1420],"pagebox":[272,850,560,1412],"pic":[88,456,228,795],"inset":40,"push":0.22,
 "rule":199,"hook_end":4.6,"dur":8.0,"open":[0.6,2.6],"dive":[5.2,8.0],"fx":"g","hook_scale":1.1,"motes":0,"dust":0,"spk":0,"tag":"e"}
if r=='rn':
    I.update(hook_en='Osaka Festival of Lights · Renaissance 2026',page=[[69,"冬の夜の記録",24,215],[114,"大阪市中央公会堂",30,235],[164,"光の祝夜祭",46,240]],hook=[["100年前の建物が、",56],["夜だけ動き出す",56]])
    top=[[62,"大阪市中央公会堂",30,235],[108,"OSAKA光のルネサンス",34,240],[146,"Osaka Festival of Lights",20,200]]
    L=["12月25日まで 毎晩","17:30〜21:30（最終上映21:20）","約7分の映像を12分ごとに","USJ 25周年の映像（約2分）も","中之島公園から 見るのは無料","大阪・中之島"]
else:
    I.update(hook_en='Shonan no Hoseki · Enoshima 2026-27',page=[[69,"冬の夜の記録",24,215],[114,"江の島",30,235],[164,"湘南の宝石",46,240]],hook=[["光が降ってくる塔、",56],["知っていますか",56]])
    top=[[62,"江の島",30,235],[108,"湘南の宝石",40,240],[146,"Shonan no Hoseki 2026-27",20,200]]
    L=["2027年2月28日まで（7回目）","土日祝 17:00〜21:00","平日 17:00〜20:00","サムエル・コッキング苑 大人500円","17時までは無料","シーキャンドル 大人800円"]
E=copy.deepcopy(I)
E.update(scene=f'{W}/sc-last.png',pic=[152,392,192,552],inset=30,rule=172,hook=[],hook_end=0,dur=15.6,open=[1.2,3.0],dive=[13.4,15.6],
  page=top+[[600,L[0],30,240],[645,L[1],21,225],[680,L[2],21,225],[715,L[3],21,225],[752,L[4],20,220],[782,L[5],20,220]])
json.dump(I,open(W+'/in.json','w'),ensure_ascii=False); json.dump(E,open(W+'/end.json','w'),ensure_ascii=False)
print(r,'d=',d,'spd=',spd,'missing:',miss)
