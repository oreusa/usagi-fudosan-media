# mk9.py nj|mg : 12/7 リールの作業場（届いた mp4 は加工・無い所は絵を hikari_ugoki・順番は MAP で入れ替え）
import json,sys,os,copy
S='/tmp/claude-0/-home-user/26a03ff5-4665-5ecb-80de-75bf562d97ce/scratchpad'; R='/home/user/usagi-fudosan-media'
r=sys.argv[1]; W=f'{S}/{r}7'; os.makedirs(W+'/p',exist_ok=True); M=f'{S}/m1207'
VO={'nj':'shots/voice/ninnaji-1207','mg':'shots/voice/megaillumi-1207'}[r]
v=lambda n:f'{VO}/20-{n:02d}.wav'
# カット番号 -> 使う素材（'nj-10' / 'mg-04:rf' = 左右反転＋逆再生）
MAP={'nj':{1:'nj-01',2:'nj-10',3:'nj-03',4:'nj-04',5:'nj-05',6:'nj-06',7:'nj-07',8:'nj-08',9:'nj-09',10:'nj-02',11:'nj-11',12:'nj-12'},
     'mg':{1:'mg-04',2:'mg-05',3:'mg-03',4:'mg-11',5:'mg-02',6:'mg-06',7:'mg-07',8:'mg-08',9:'mg-09',10:'mg-10',11:'mg-04:rf',12:'mg-12'}}[r]
if len(sys.argv)>2:
    for kv in sys.argv[2:]: k,s=kv.split('='); MAP[int(k)]=s
CAP={'nj':[("雲海に浮かぶお寺","A temple above the clouds"),("今年はあと3晩だけ","Only 3 nights left"),("京都駅からバスで約45分","45 min by bus from Kyoto"),("紅葉の参道に白い霧","Mist on the maple path"),("国宝の金堂が雲海に","National Treasure Kondo"),("888年に建った千年のお寺","Founded in 888"),("528ヘルツの癒しの音","528 Hz healing sound"),("夜は観音堂の中へ","Inside the Kannon Hall"),("五重塔と経蔵も重要文化財","Pagoda & sutra hall"),("高校生以下は無料","Free for high school & under"),("もう一度、金堂の前へ","Back to the Kondo"),("18:30〜21:00（受付20:30）","6:30 – 9 pm")],
'mg':[("この冬で見納めのイルミ","The final season"),("品川・大井競馬場","Oi Racecourse, Shinagawa"),("モノレールの駅から歩いて2分","2 min from the monorail"),("長さ100mの桜のトンネル","100 m cherry tunnel"),("東京メガイルミ 今季でファイナル","Tokyo Mega Illumination"),("ひとつずつ花びらの形","Every bulb a petal"),("光の大噴水は20分おき","Fountain every 20 min"),("本物のスターティングゲート","A real starting gate"),("オーロラの森と光の大滝","Aurora forest & falls"),("ミニチュアホースに毎日会える","Mini horses every day"),("もう一度、桜のトンネルへ","Back to the tunnel"),("16:30〜21:00（入場20:00）","4:30 – 9 pm")]}[r]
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
if r=='nj':
    I.update(logo=f'{R}/tools/muse_reel/a/logo_k.png',plate_t='仁和寺',hook_en='Ninna-ji Temple · Sea of Clouds 2026',
      page=[[69,"冬の夜の記録",24,215],[114,"仁和寺",30,235],[164,"紅葉と雲海",46,240]],hook=[["雲の海に浮かぶお寺、",54],["見たことありますか",56]])
    top=[[62,"仁和寺",30,235],[108,"紅葉雲海ライトアップ",34,240],[146,"Ninna-ji Night of Clouds",20,200]]
    L=["12月11日〜13日の3晩","18:30〜21:00（受付20:30まで）","大人2,800円・高校生以下無料","観音堂の夜の特別拝観も","嵐電 御室仁和寺駅から歩いて3分","京都駅から市バス約45分"]
else:
    I.update(logo=f'{R}/tools/muse_reel/a/logo_kanto.png',plate_t='東京メガイルミ',hook_en='Tokyo Mega Illumination · Final 2026-27',
      page=[[69,"冬の夜の記録",24,215],[114,"東京メガイルミ",30,235],[164,"ファイナル",46,240]],hook=[["この冬で見納めのイルミ、",52],["知っていますか",58]])
    top=[[62,"東京メガイルミ",30,235],[108,"今季でファイナル",40,240],[146,"Tokyo Mega Illumination",20,200]]
    L=["2027年1月10日まで","16:30〜21:00（最終入場20:00）","前売り 大人800円〜","競馬の開催日などはお休み","大井競馬場（東京・品川）","モノレール 大井競馬場前駅 歩いて2分"]
E=copy.deepcopy(I); [E.pop(x) for x in ('scene_vid','scene_t')]
E.update(scene=f'{W}/sc-last.png',pic=[152,392,192,552],inset=30,tag='o',rule=172,hook=[],hook_end=0,dur=15.6,open=[1.2,3.0],dive=[13.4,15.6],base_dur=9.2,base_dive=[7.0,9.2],
  page=top+[[600,L[0],30,240],[645,L[1],21,225],[680,L[2],21,225],[715,L[3],21,225],[752,L[4],20,220],[782,L[5],20,220]])
json.dump(I,open(W+'/in.json','w'),ensure_ascii=False); json.dump(E,open(W+'/end.json','w'),ensure_ascii=False)
print(r,'d=',d,'spd=',spd,'stills:',still)
