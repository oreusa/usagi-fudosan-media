# mk13.py fl|eb : 12/13 リール（和歌山フェスタ・ルーチェ／恵比寿バカラ）。mk12.py と同じ形・本の設定は 1 行も変えていない。
# 使い方：動画を /tmp/h13/m/<名>.mp4・絵を /tmp/h13/m/png/<名>.png に置き、python3 tools/muse_reel/mk13.py fl → kata-1212.md の 7 の順で組み立て
import json,sys,os,copy
R='/home/user/usagi-fudosan-media'; H='/tmp/h13'
r=sys.argv[1]; W=f'{H}/{r}'; os.makedirs(W+'/p',exist_ok=True); M=f'{H}/m'
VO={'fl':'shots/voice/festaluce-1213b','eb':'shots/voice/ebisu-1213b'}[r]
v=lambda n:f'{VO}/20-{n:02d}.wav'
MAP={k:f'{r}-{k:02d}' for k in range(1,13)}
for kv in sys.argv[2:]: k,s=kv.split('='); MAP[int(k)]=s
CAP={'fl':[("海の上の、ヨーロッパの港町","A port town on the sea"),("人工の島・和歌山マリーナシティ","Wakayama Marina City"),("地中海の港町を写した街","A Mediterranean port town"),("17時、街ごと光に","Lights on at 5 pm"),("10周年のレッドカーペット","A red carpet for the 10th year"),("2017年に始まり、10周年","Since 2017"),("累計115万人","1.15 million visitors"),("ツリーとレーザーの光のショー","Anniversary Tree"),("LIGHTS OF MEMORIES","10 years of light"),("土日祝は、光る遊園地も","Rides on weekends"),("12/25・26 ドローン500機","500 drones"),("12月は毎日 17:00〜21:00","Daily in December")],
'eb':[("街の名前は、ビールから","Named after a beer"),("1890年 ヱビスビール誕生","Yebisu Beer, 1890"),("1901年 ビールを運ぶ駅","A station built for beer"),("1994年 工場の跡地に","Opened in 1994"),("高さ約5m・幅約3m","5 m tall"),("バカラの世界最大級","By Baccarat of France"),("250灯・クリスタル8,000超","250 lights"),("バカラの始まりは1764年","Founded in 1764"),("シャンパンゴールド 約10万球","100,000 lights"),("時計広場のツリー 約10m","A 10 m tree"),("無料・11:00〜23:00","Free, until 11 pm"),("2027年1月11日まで","Until Jan 11")]}[r]
N=12; d=round((82.0-8.0-17.4+0.8*(N+1))/N,3); spd=round(5.0/(d+0.1),3)
segs=[{'f':f'{W}/intro.mp4','d':8.0}]; jobs=[]; miss=[]
for k in range(1,N+1):
    src=MAP[k]; n,_,fl=src.partition(':'); p=f'{W}/p/p{k:02d}.mp4'; mp=f'{M}/{n}.mp4'
    ex=(',hflip' if 'f' in fl else '')+(',reverse' if 'r' in fl else '')
    if not os.path.exists(mp):
        miss.append(n); jobs.append(f'HU_Z=0 python3 tools/muse_reel/hikari_ugoki.py {M}/png/{n}.png {d+0.6} {p} {k}')
    else:
        import subprocess as sp_
        L=float(sp_.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',mp]).decode())
        sx=round(min(1.0,(L-0.15)/(d+0.1)),3)  # 8秒の Veo は等速で頭から・5秒の閃は少しゆっくり
        jobs.append(f'ffmpeg -v error -y -i {mp} -an -vf "hqdn3d=1.2:1.2:3:3,setpts=PTS/{sx}{ex},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,eq=gamma=1.08:saturation=1.08,unsharp=5:5:0.7" -t {d+0.6} -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p {p}')
    j,e=CAP[k-1]; fs=32 if len(j)<=11 else 28 if len(j)<=13 else 24
    segs.append({'f':p,'d':d,'j':j,'e':e,'fs':fs,'v':[v(k-1)]})
segs.append({'f':f'{W}/outro.mp4','d':17.4,'v':[v(12)]})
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
I.update(logo=f'{R}/tools/muse_reel/a/'+('logo_k.png' if r=='fl' else 'logo_kanto.png'),plate_t=('和歌山' if r=='fl' else '恵比寿'))
if r=='fl':
    I.update(hook_en='FeStA LuCe in Wakayama Marina City 2026-27',page=[[69,"冬の夜の記録",24,215],[114,"和歌山マリーナシティ",30,235],[164,"フェスタ・ルーチェ",40,240]],hook=[["和歌山の海の上に、",54],["ヨーロッパの港町",56]])
    top=[[62,"和歌山マリーナシティ",30,235],[108,"フェスタ・ルーチェ",38,240],[146,"FeStA LuCe 2026-27",20,200]]
    L=["2027年2月14日まで","12月は毎日 17:00〜21:00","1月2日からは土日祝だけ（1月1日は休み）","大人 当日1,800円・前売1,600円","ドローン500機 12/25 20:00〜・12/26 19:30〜","JR海南駅からバス約15分"]
else:
    I.update(hook_en='Baccarat ETERNAL LIGHTS · Yebisu Garden Place',page=[[69,"冬の夜の記録",24,215],[114,"恵比寿ガーデンプレイス",28,235],[164,"バカラの光",46,240]],hook=[["恵比寿の名前は、",56],["ビールから付いた",56]])
    top=[[62,"恵比寿ガーデンプレイス",28,235],[108,"バカラ シャンデリア",36,240],[146,"Baccarat ETERNAL LIGHTS",20,200]]
    L=["シャンデリア 2027年1月11日まで","11:00〜23:00・見るのは無料","並木の光 16:00〜23:00（2月28日まで）","時計広場のツリー 12月25日まで","恵比寿ガーデンプレイス センター広場","恵比寿駅から歩いて約5分"]
E=copy.deepcopy(I)
E.update(scene=f'{W}/sc-last.png',pic=[152,392,192,552],inset=30,tag='o',rule=172,hook=[],hook_end=0,dur=15.6,open=[1.2,3.0],dive=[13.4,15.6],base_dur=9.2,base_dive=[7.0,9.2],
  page=top+[[600,L[0],30,240],[645,L[1],21,225],[680,L[2],21,225],[715,L[3],21,225],[752,L[4],20,220],[782,L[5],20,220]])
json.dump(I,open(W+'/in.json','w'),ensure_ascii=False); json.dump(E,open(W+'/end.json','w'),ensure_ascii=False)
print(r,'d=',d,'spd=',spd,'missing:',miss)
