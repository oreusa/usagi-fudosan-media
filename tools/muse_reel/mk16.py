# mk16.py mp|mr : 12/16 リール（萬福寺／丸の内イルミネーション）。mk15 の写し。mk12.py と同じ形・本の設定は 1 行も変えていない。
# 使い方：動画を /tmp/h16/m/<名>.mp4・絵を /tmp/h16/m/png/<名>.png に置き、python3 tools/muse_reel/mk16.py mp → kata-1212.md の 7 の順で組み立て
import json,sys,os,copy
R='/home/user/usagi-fudosan-media'; H='/tmp/h16'
r=sys.argv[1]; W=f'{H}/{r}'; os.makedirs(W+'/p',exist_ok=True); M=f'{H}/m'
VO={'mp':'shots/voice/manpuku-1216','mr':'shots/voice/marunouchi-1216'}[r]
v=lambda n:f'{VO}/20-{n:02d}.wav'
MAP={k:f'{r}-{k:02d}' for k in range(1,13)}
if r=='mr': MAP.update({1:'mr-02',2:'mr-01'})  # 12/15 表紙の窓に暗い空しか映らないので仲通りの絵を1番に
for kv in sys.argv[2:]: k,s=kv.split('='); MAP[int(k)]=s
CAP={'mp':[("京都・宇治 萬福寺","Manpuku-ji, Uji"),("隠元禅師が開く","Founded by Ingen"),("1661年 明の形の伽藍","Ming-style, 1661"),("いんげん豆の名の由来","Ingen beans"),("光のアート 2年目","2nd year"),("国宝3棟・重文20棟","3 national treasures"),("木と影を照らす光","Wood and shadow"),("テーマ 国宝を抱く紅龍","The red dragon"),("時を知らせる木の魚","The wooden fish, kaipan"),("煎茶会は完全予約制","Tea by reservation"),("17:00〜21:00","5 pm to 9 pm"),("金土日だけ 12/18〜","Fri–Sun only")],
'mr':[("東京 丸の内","Marunouchi, Tokyo"),("25年目の冬","25th winter"),("仲通り 約1.2km","1.2 km street"),("エリアの約200本","200 trees"),("シャンパンゴールド","Champagne gold"),("行幸通り","Gyoko-dori"),("行幸通り 約20本","20 trees"),("石だたみに映る光","Lights on stone"),("有楽町・大手町にも","Yurakucho, Otemachi"),("12月は24時まで","Till midnight in Dec"),("16:00 点灯","Lights on at 4 pm"),("2027年2月14日まで","Until Feb 14")]}[r]
N=12; d=round((82.0-8.0-17.4+0.8*2)/N,3); spd=round(5.0/(d+0.1),3)  # 12/12〜 カットの間は重ねず直に切る（本の出入りの2か所だけ重ねる）＝4.85秒
VX={'mp':'shots/voice/manpuku-1216x','mr':'shots/voice/marunouchi-1216x'}[r]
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
I.update(logo=f'{R}/tools/muse_reel/a/'+('logo_k.png' if r=='mp' else 'logo_kanto.png'),plate_t=('宇治' if r=='mp' else '丸の内'))
if r=='mp':
    I.update(hook_en='Manpuku-ji · Night Light Art 2026',page=[[69,"冬の夜の記録",24,215],[114,"萬福寺",36,235],[164,"明の寺の灯り",46,240]],hook=[["宇治にある、",54],["中国・明の形の寺",56]])
    top=[[62,"萬福寺",34,235],[108,"明の寺の灯り",40,240],[146,"Manpuku-ji Night 2026",20,200]]
    L=["2027年2月21日までの指定の金・土・日","12月は18〜20日・25〜27日","17:00〜21:00","大人1,000円・中高生500円・小学生以下無料","煎茶会・普茶弁当は完全予約制","京阪・JR 黄檗駅から歩いて5分"]
else:
    I.update(hook_en='Marunouchi Illumination 2026',page=[[69,"冬の夜の記録",24,215],[114,"丸の内",36,235],[164,"金色の並木",46,240]],hook=[["行幸通りの金の並木、",50],["12月25日まで",56]])
    top=[[62,"丸の内",34,235],[108,"金色の並木",40,240],[146,"MARUNOUCHI ILLUMINATION 2026",18,200]]
    L=["行幸通り 12/25まで 16:00〜24:00","仲通り 2027/2/14まで 16:00〜23:00","12月は24:00まで（一部例外）","丸の内仲通り 約1.2km","シャンパンゴールドの街路樹","JR東京駅 丸の内南口から徒歩1分"]
E=copy.deepcopy(I)  # 12/14 夜の見直し：案内の字を大きく（24px）
E.update(scene=f'{W}/sc-last.png',pic=[152,392,192,552],inset=30,tag='o',rule=172,hook=[],hook_end=0,dur=15.6,open=[1.2,3.0],dive=[13.4,15.6],base_dur=9.2,base_dive=[7.0,9.2],
  page=top+[[592,L[0],28,240],[634,L[1],24,232],[672,L[2],22,225],[710,L[3],24,232],[748,L[4],24,232],[786,L[5],24,232]])
json.dump(I,open(W+'/in.json','w'),ensure_ascii=False); json.dump(E,open(W+'/end.json','w'),ensure_ascii=False)
print(r,'d=',d,'spd=',spd,'missing:',miss)
