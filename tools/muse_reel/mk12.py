# mk12.py hp|es 82|45 B|A : 12/10 リール（12/9 しらべの結論で作り替えた形）
#  ・本は最初に出さない（B）／景色1.5秒→本が開く（A）・本は最後の案内だけ
#  ・閃の5秒は遅回ししない。1行（声1文）を約1.8秒ずつに切って替える（寄り・左右反転で替わって見えるように）
#  ・明るく（伸びた動画の真ん中の明るさ107に近づける）
import json, sys, os, copy, wave
S='/tmp/claude-0/-home-user/26a03ff5-4665-5ecb-80de-75bf562d97ce/scratchpad'; R='/home/user/usagi-fudosan-media'
r, L, head = sys.argv[1], float(sys.argv[2]), sys.argv[3]
W=f'{S}/{r}10{int(L)}{head}'; os.makedirs(W+'/p',exist_ok=True); M=f'{S}/m1210'
VO={'hp':'shots/voice/hirapa-1210','es':'shots/voice/enoshima-1210'}[r]+('s' if L<60 else '')
KEEP={'hp':[0,1,4,5,6,8,10,11,12],'es':[0,1,2,4,5,7,9,11,12]}[r] if L<60 else list(range(13))
GRADE=os.environ.get('GRADE','eq=brightness=0.05:gamma=1.22:contrast=1.04:saturation=1.32')
MAP={k:f'{r}-{k:02d}' for k in range(1,13)}
for kv in sys.argv[4:]: k,s=kv.split('='); MAP[int(k)]=s
CAP={'hp':[("15分ごとに動き出す光のお城","Every 15 min, the castle comes alive"),("遊園地がまるごと光の庭に","A whole park of light"),("花の光の道へ","A path of flower lights"),("足もとは花の光","Flowers of light at your feet"),("ひらかたパーク 光の遊園地","Hirakata Park, Osaka"),("お城の高さ 約17m","The castle: about 17 m tall"),("木のコースターも夜に走る","The wooden coaster runs at night"),("ランタン広場でもショー","Light show at the lantern square"),("今年はノームの花の庭が初登場","New: the Gnome flower garden"),("ショーは約3分半","Each show: about 3.5 min"),("ショーは15分ごと","Shows every 15 minutes"),("見るだけなら入園料2000円","Lights only: ¥2,000 admission")],
'es':[("500円で入れる光の島","A glowing island for ¥500"),("江ノ電で海ぞいの駅へ","Take the Enoden to the sea"),("海の上の橋を歩いて島へ","Walk the bridge to the island"),("坂をのぼって島のてっぺんへ","Up to the top of the island"),("江の島 湘南の宝石","Enoshima, Shonan no Hoseki"),("塔から星空のように光が降る","Light falls like a starry sky"),("入口に大きなシャンデリア","A giant chandelier at the gate"),("クリスマスは緑とピンクの光","Green & pink at Christmas"),("夜の海と冬の星","Night sea and winter stars"),("点灯は夕方5時・平日は夜8時まで","5 pm–8 pm on weekdays"),("12/19からは毎日夜9時まで","Until 9 pm daily from Dec 19"),("5時の点灯は空がまだ青い","At 5 pm the sky is still blue")]}[r]
HOOK={'hp':([["15分ごとに",96],["光のお城が動き出す",84]],"A castle of light · every 15 min"),
      'es':([["500円で入れる",96],["海の上の光の島",92]],"A glowing island for ¥500")}[r]
def dur(f): w=wave.open(f); return w.getnframes()/w.getframerate()
lines=[k for k in KEEP if k<12]; vfiles=[f'{VO}/20-{i:02d}.wav' for i in range(len(KEEP))]
OUT_D=10.0; A_INTRO=6.0 if head=='A' else 0.0; A_SCENE=1.5 if head=='A' else 0.0
body=L-OUT_D+0.8-A_INTRO-A_SCENE+(0.8 if head=='A' else 0)
need=[dur(vfiles[i])+0.9 for i in range(len(lines))]; extra=(body-sum(need))/len(lines)
assert extra>-0.2, f'時間が足りない {body} {sum(need)}'
segs=[]; jobs=[]; still=[]
def clip(k):
    n=MAP[k].split(':')[0]; mp=f'{M}/{n}.mp4'
    return (mp,True) if os.path.exists(mp) else (f'{M}/png/{n}.png',False)
if head=='A':
    segs.append({'f':f'{W}/p/a00.mp4','d':A_SCENE,'cut':True}); jobs.append(('a00',1,0.0,A_SCENE,0))
    segs.append({'f':f'{W}/intro.mp4','d':A_INTRO})
for li,k0 in enumerate(lines):
    k=k0+1; T=need[li]+extra; n=max(2,round(T/1.8)); ds=round(T/n,3)
    for j in range(n):
        o=0.0 if n==1 else round(j*max(0,5.0-ds)/(n-1),3)
        name=f'p{k:02d}{j}'; jobs.append((name,k,o,ds,j))
        sg={'f':f'{W}/p/{name}.mp4','d':ds,'cut':True}
        if li==0 and head=='A' and j==0: sg.pop('cut')
        if j==0:
            sg['v']=[vfiles[li]]
            if not (li==0 and head=='B'):
                jj,e=CAP[k-1]; sg.update(j=jj,e=e,fs=32 if len(jj)<=11 else 28 if len(jj)<=13 else 24,ext=round(T-ds,3))
        segs.append(sg)
segs.append({'f':f'{W}/outro.mp4','d':OUT_D,'v':[vfiles[len(lines)]]})
sh=[]
for name,k,o,ds,j in jobs:
    src,isv=clip(k); p=f'{W}/p/{name}.mp4'
    var=j%3; crop='' if var!=1 else (',crop=iw/1.32:ih/1.32:(iw-iw/1.32)*%s:(ih-ih/1.32)*0.45' % ('0.25' if k%2 else '0.75'))
    flip=',hflip' if (var==2 and k%2==0) else ''
    vf=f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920{crop},scale=1080:1920:flags=lanczos{flip},fps=30,{GRADE},unsharp=5:5:0.5"
    if isv: sh.append(f'ffmpeg -v error -y -ss {o} -i {src} -t {ds+0.05} -an -vf "{vf}" -c:v libx264 -crf 16 -preset fast -pix_fmt yuv420p {p}')
    else:
        base=f'{W}/p/st{k:02d}.mp4'
        if base not in [x[0] for x in still]: still.append((base,src,k))
        sh.append(f'ffmpeg -v error -y -ss {o*0.6} -i {base} -t {ds+0.05} -an -vf "{vf}" -c:v libx264 -crf 16 -preset fast -pix_fmt yuv420p {p}')
pre=[f'python3 tools/muse_reel/hikari_ugoki.py {src} 6.5 {base} {k}' for base,src,k in still]
open(W+'/jobs.txt','w').write('\n'.join(pre+sh)+'\n')
spec={'segs':segs,'cap_bw':3,'cap_b':0.5}
if head=='B': spec.update(hook=HOOK[0],hook_en=HOOK[1],hook_t=2.8)
json.dump(spec,open(W+'/spec.json','w'),ensure_ascii=False,indent=0)
# 終わり（案内のページ・本が閉じる）＝ mk11 と同じ形を10秒に
grade={"gain":[1.3,0.95,0.7],"bright":0.62,"sat":0.85,"con":1.1}
I={"cover":f"{S}/hy5/nuno.png","scene":f"{W}/sc-first.png","board":[279,857,553,1419],"pagebox":[284,829,563,1409],"pic":[88,456,228,795],"inset":40,"push":0.22,
 "rule":199,"hook_end":4.0,"dur":A_INTRO or 8.0,"open":[0.6,2.6],"dive":[3.6,A_INTRO or 8.0],"fx":"midori",
 "fxp":{"plate":[564,1237,22],"logo":[564,928,300],"erase":[504,819,624,1039,190],"glints":[[569,793],[494,898],[669,993]]},
 "scene_vid":f"{W}/p/p0{lines[0]+1}0.mp4" if False else f"{W}/p/p010.mp4","scene_t":0.0,"hook_scale":1.1,"mv":"kirameki","grade":grade,"beam_col":[150,115,80],"dust_col":[255,235,210],
 "plate_fill":[255,238,200,245],"plate_shadow":[20,10,0,160],"motes":0,"dust":0,"spk":0}
if r=='hp':
    I.update(logo=f'{R}/tools/muse_reel/a/logo_k.png',plate_t='ひらかたパーク',hook_en='Hirakata Park · Winter Lights',
      page=[[69,"冬の夜の記録",24,215],[114,"ひらかたパーク",30,235],[164,"光の遊園地",42,240]],hook=[["15分ごとに、",54],["動き出す光のお城",54]])
    top=[[62,"ひらかたパーク",30,235],[108,"光の遊園地",40,240],[146,"Hirakata Park, Osaka",20,200]]
    Lx=["2027年4月4日まで・土日祝と特定日","光は入園料（大人2,000円）だけで","お城のショー 毎時0・15・30・45分","ランタン広場 毎時10・25・40・55分","お城は高さ約17m・ノームの庭 初登場","京阪 枚方公園駅から"]
else:
    I.update(logo=f'{R}/tools/muse_reel/a/logo_kanto.png',plate_t='湘南の宝石',hook_en='Enoshima · Shonan no Hoseki',
      page=[[69,"冬の夜の記録",24,215],[114,"江の島",30,235],[164,"湘南の宝石",42,240]],hook=[["500円で入れる、",54],["海の上の光の島",56]])
    top=[[62,"江の島 湘南の宝石",28,235],[108,"海の上の光の島",40,240],[146,"Enoshima Illumination",20,200]]
    Lx=["2027年2月28日まで","平日17:00〜20:00・土日祝〜21:00","12/19〜30は毎日21:00まで","サムエル・コッキング苑 17時から500円","シーキャンドル（展望の塔）800円","片瀬江ノ島駅・江ノ島駅から"]
E=copy.deepcopy(I); [E.pop(x) for x in ('scene_vid','scene_t')]
E.update(scene=f'{W}/sc-last.png',pic=[152,392,192,552],inset=30,tag='o',rule=172,hook=[],hook_end=0,dur=OUT_D,open=[1.2,3.0],dive=[OUT_D-2.2,OUT_D],
  page=top+[[600,Lx[0],24,240],[645,Lx[1],21,225],[680,Lx[2],21,225],[715,Lx[3],21,225],[752,Lx[4],20,220],[782,Lx[5],20,220]])
json.dump(I,open(W+'/in.json','w'),ensure_ascii=False); json.dump(E,open(W+'/end.json','w'),ensure_ascii=False)
tot=sum(s['d'] for s in segs)-0.8*sum(1 for s in segs[1:] if not s.get('cut'))
print(r,L,head,'W=',W,'cuts=',len(segs),'total=',round(tot,2),'stills=',[k for _,_,k in still])
