# 魔法の本リール 組み立て: build2.py spec.json out.mp4
import subprocess, os, json, sys
spec=json.load(open(sys.argv[1])); out=sys.argv[2]; F='tools/reel-mv/mincho.ttf'; X=0.8
segs=spec['segs']; tmp=out+'.tx'; os.makedirs(tmp,exist_ok=True)
inp=[]; fc=[]
for i,s in enumerate(segs):
    inp+=['-i',s['f']]
    fc.append(f"[{i}:v]tpad=stop_mode=clone:stop_duration=3,trim=0:{s["d"]},setpts=PTS-STARTPTS,fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv420p,settb=1/30[s{i}]")
cur='s0'; t=segs[0]['d']; starts=[0]
for i in range(1,len(segs)):
    if segs[i].get('cut'):
        off=t; fc.append(f'[{cur}][s{i}]concat=n=2:v=1:a=0,settb=1/30[x{i}]')
    else:
        off=t-X; fc.append(f"[{cur}][s{i}]xfade=transition={segs[i].get('tr','fade')}:duration={X}:offset={off:.3f}[x{i}]")
    starts.append(off); cur=f'x{i}'; t=off+segs[i]['d']
L=t; dt=[]
from PIL import ImageFont
def _chars(txt,fs,track):
    f=ImageFont.truetype(F,fs); ws=[f.getlength(c) for c in txt]; tot=sum(ws)+track*(len(txt)-1); x=-tot/2; out=[]
    for c,w in zip(txt,ws): out.append((c,x)); x+=w+track
    return out
k=0
for i,s in enumerate(segs):
    if not s.get('j'): continue
    a0=starts[i]+(0.15 if i==0 else 0.5); a1=starts[i]+s['d']+s.get('ext',0)-0.6
    Y=spec.get('cy',0.115); fs=s.get('fs',36)
    for n,(c,x) in enumerate(_chars(s['j'],fs,fs*0.12)):
        t0=a0+n*0.045; k+=1; open(f'{tmp}/c{k}.txt','w').write(c)
        p=f"min(1,max(0,(t-{t0:.3f})/0.5))"; q=f"min(1,max(0,(t-{a1-0.45:.3f})/0.45))"
        dt.append(f"drawtext=fontfile={F}:textfile={tmp}/c{k}.txt:y_align=font:fontsize={fs}:fontcolor=white:borderw={spec.get('cap_bw',2)}:bordercolor=black@{spec.get('cap_b',0.28)}:shadowcolor=black@0.75:shadowx=0:shadowy=3:x=w/2+({x:.1f}):y='h*{Y}+22*(1-{p})*(1-{p})-14*{q}':alpha='{p}*(1-{q})':enable='between(t,{t0:.2f},{a1:.2f})'")
    if s.get('e'):
        e=s['e'].upper(); t0=a0+0.35
        for n,(c,x) in enumerate(_chars(e,19,5)):
            if c==' ': continue
            k+=1; open(f'{tmp}/c{k}.txt','w').write(c)
            p=f"min(1,max(0,(t-{t0:.3f})/0.8))"; q=f"min(1,max(0,(t-{a1-0.45:.3f})/0.45))"
            dt.append(f"drawtext=fontfile={F}:textfile={tmp}/c{k}.txt:y_align=font:fontsize=19:fontcolor=0xF2E3BC:borderw={spec.get('cap_bw',2)-1}:bordercolor=black@{max(0.35,spec.get('cap_b',0.28))}:shadowcolor=black@0.7:shadowx=0:shadowy=2:x=w/2+({x:.1f}):y='h*{Y}+{int(fs*1.5)}-14*{q}':alpha='{p}*(1-{q})*0.95':enable='between(t,{t0:.2f},{a1:.2f})'")
# 12/9 冒頭B：1カット目に大きな問いの字（spec["hook"]=[["行1",大きさ],...]・"hook_en"・"hook_t"秒）
for hi,(txt,hfs) in enumerate(spec.get('hook',[])):
    k+=1; open(f'{tmp}/c{k}.txt','w').write(txt); ht=spec.get('hook_t',2.8); yy=0.40+hi*0.075
    q=f"min(1,max(0,(t-{ht-0.3:.2f})/0.3))"
    dt.append(f"drawtext=fontfile={F}:textfile={tmp}/c{k}.txt:fontsize={hfs}:fontcolor=white:borderw=5:bordercolor=black@0.55:shadowcolor=black@0.8:shadowx=0:shadowy=5:x=(w-text_w)/2:y=h*{yy:.3f}:alpha='1-{q}':enable='between(t,0,{ht:.2f})'")
if spec.get('hook_en'):
    k+=1; open(f'{tmp}/c{k}.txt','w').write(spec['hook_en']); ht=spec.get('hook_t',2.8); yy=0.40+len(spec.get('hook',[]))*0.075+0.01
    dt.append(f"drawtext=fontfile={F}:textfile={tmp}/c{k}.txt:fontsize=34:fontcolor=0xF2E3BC:borderw=3:bordercolor=black@0.55:x=(w-text_w)/2:y=h*{yy:.3f}:enable='between(t,0,{ht:.2f})'")
inp+=['-loop','1','-i','tools/muse_reel/a/grad.png']; GI=len(segs); fc.append(f'[{cur}][{GI}:v]overlay=0:0:shortest=1[g]' if not spec.get('grad2') else f'[{GI}:v]split[ga][gb];[{cur}][ga]overlay=0:0:shortest=1[g0];[g0][gb]overlay=0:0:shortest=1[g]'); fc.append('[g]'+(','.join(dt) if dt else 'null')+'[v]')
bgm=out+'.bgm.wav'; subprocess.run(['python3','tools/brand/bgm_bed.py',str(L+0.2),bgm],check=True)
inp+=['-i',bgm]
fc.append(f'[{len(segs)+1}:a]afade=t=in:d=0.03,afade=t=out:st={L-2.0:.2f}:d=2.0,loudnorm=I=-14:TP=-1.5[a]')
open(tmp+'/fc.txt','w').write(';'.join(fc))
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex_script',tmp+'/fc.txt','-map','[v]','-map','[a]','-t',f'{L:.2f}','-c:v','libx264','-crf','18','-preset','medium','-c:a','aac','-b:a','256k','-movflags','+faststart',out],check=True)
print('ok',out,round(L,2))
