#!/usr/bin/env python3
"""長尺YouTube（1本2か所・横長・約3分）を、その日のリール2本から作る。
使い方: python3 tools/longform/lf.py tools/longform/spec/<id>.json <作業dir> <出来.mp4>
spec は同じフォルダの README.md を見る。声は tools/voice/<voice>.json を voice.yml で先に作る（3文：問い・つなぎ・まとめ）。"""
import json,sys,os,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
M=R+'/tools/reel-mv/mincho.ttf'; G='/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
W,H=1920,1080; GOLD=(232,201,138); WH=(248,244,236)
def sh(c): subprocess.run(c,shell=True,check=True)
def dur(f): return float(subprocess.check_output(f'ffprobe -v error -show_entries format=duration -of csv=p=0 "{f}"',shell=True))
S=json.load(open(sys.argv[1])); D=sys.argv[2]; OUT=sys.argv[3]; os.makedirs(D,exist_ok=True); os.chdir(D)
YOKO=S.get('landscape',0)  # 1＝章の動画が横長（yoko_ch.py で絵から作った物）。両わきの案内の代わりに、左の章の札と下の案内の帯
LS='scale=1920:1080:flags=lanczos,fps=30,format=yuv420p' if YOKO else 'split[a][b];[a]scale=1920:-2,crop=1920:1080,gblur=sigma=40,eq=brightness=-0.22:saturation=1.1[bg];[b]scale=-2:1080:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:0,fps=30,format=yuv420p'
def ctext(d,y,s,f,sz,fill,sp=0,cx=W/2):
    F=ImageFont.truetype(f,sz); w=sum(d.textlength(ch,font=F) for ch in s)+sp*(len(s)-1); x=cx-w/2
    for ch in s: d.text((x,y),ch,font=F,fill=fill); x+=d.textlength(ch,font=F)+sp
def rule(d,y,w=360,cx=W/2):
    d.line([(cx-w/2,y),(cx-24,y)],fill=GOLD,width=2); d.line([(cx+24,y),(cx+w/2,y)],fill=GOLD,width=2)
    d.polygon([(cx,y-9),(cx+9,y),(cx,y+9),(cx-9,y)],outline=GOLD)
def frame(v,t,fn): sh(f'ffmpeg -v error -y -ss {t} -i "{v}" -frames:v 1 {fn}')
def bg(src,dark):
    im=Image.open(src).convert('RGB'); s=W/im.width; im=im.resize((W,int(im.height*s)))
    t=(im.height-H)//2; im=im.crop((0,t,W,t+H)).filter(ImageFilter.GaussianBlur(28))
    return ImageEnhance.Brightness(im).enhance(dark)
A,B=S['chapters']
for i,c in enumerate(S['chapters']): frame(c['video'],c.get('bg_t',30),f'f{i}.png')
# 題（透明）
o=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(o); d.rectangle([0,0,W,H],fill=(6,10,28,90))
ctext(d,300,S['title_en'],G,30,GOLD,6); rule(d,368)
ctext(d,410,S['q'][0],M,88,WH); ctext(d,530,S['q'][1],M,88,WH)
ctext(d,680,f"{A['name']} ・ {B['name']}",G,34,GOLD); o.save('title.png')
# つなぎ
b=bg('f1.png',.42); d=ImageDraw.Draw(b)
ctext(d,300,'CHAPTER  2',G,30,GOLD,8); rule(d,370)
ctext(d,420,S['bridge'][0],M,64,WH); ctext(d,520,S['bridge'][1],M,64,WH)
ctext(d,680,'次は  '+B['name'],G,40,GOLD); b.save('bridge.png')
# くらべ表
c=bg('f0.png',.28); d=ImageDraw.Draw(c)
ctext(d,90,'2か所をくらべると',M,60,WH); rule(d,185,420)
X0,X1,X2=170,420,1130; y=250; F1=ImageFont.truetype(G,30); FH=ImageFont.truetype(M,40)
d.text((X1,y),A['name'],font=FH,fill=GOLD); d.text((X2,y),B['name'],font=FH,fill=GOLD); y+=80
for k,a,bb in S['compare']:
    d.line([(X0,y-14),(W-170,y-14)],fill=GOLD,width=1)
    d.text((X0,y),k,font=F1,fill=GOLD); d.text((X1,y),a,font=F1,fill=WH); d.text((X2,y),bb,font=F1,fill=WH); y+=88
d.line([(X0,y-14),(W-170,y-14)],fill=GOLD,width=1)
ctext(d,y+30,S['conclusion'],M,40,WH)
ctext(d,y+110,'内容は変わることがあります。出かける前に公式サイトで確かめてください',G,24,(200,196,188)); c.save('compare.png')
# 両わきの案内
def grad(w,h,horiz,a0):
    g=Image.new('L',(w,h)); px=g.load()
    for u in range(w if horiz else h):
        v=int(a0*max(0,1-u/((w if horiz else h)*0.95))**1.4) if horiz else int(a0*(u/h)**0.7)
        for q in range(h if horiz else w):
            if horiz: px[u,q]=v
            else: px[q,u]=v
    return g
for i,ch in enumerate(S['chapters']) if YOKO else []:
    cd=dur(ch['video'])
    im=Image.new('RGBA',(W,H),(4,6,18,0)); im.putalpha(grad(W,H,True,195)); d=ImageDraw.Draw(im); cx=430
    ctext(d,330,f'CHAPTER  {i+1}',G,26,GOLD,6,cx); rule(d,392,260,cx)
    ctext(d,440,ch['jp'][0],M,96 if len(ch['jp'][0])<=4 else 72,WH,0,cx); ctext(d,570,ch['jp'][1],M,52,WH,0,cx); ctext(d,660,ch['en'],G,22,GOLD,4,cx)
    im.save(f'k{i}.png')
    im=Image.new('RGBA',(W,H),(4,6,18,0)); g=Image.new('L',(W,H),0); g.paste(grad(W,330,False,225),(0,H-330)); im.putalpha(g); d=ImageDraw.Draw(im)
    for j,(k,v) in enumerate(ch['info']):
        x=240+480*j; ctext(d,872,k,G,30,(240,214,156),3,x); ctext(d,926,v,G,34 if len(v)<=11 else 28,WH,0,x)
        if j: d.line([(x-240,890),(x-240,980)],fill=GOLD,width=1)
    im.save(f'n{i}.png')
    sh(f'ffmpeg -v error -y -i "{ch["video"]}" -loop 1 -i k{i}.png -loop 1 -i n{i}.png -filter_complex "[0:v]{LS}[v];[1]format=rgba,fade=in:st=0.4:d=0.9:alpha=1,fade=out:st=7:d=0.9:alpha=1[k];[2]format=rgba,fade=in:st={cd-16}:d=0.9:alpha=1,fade=out:st={cd-1.4}:d=0.9:alpha=1[n];[v][k]overlay=0:0:shortest=1[v2];[v2][n]overlay=0:0:shortest=1,format=yuv420p" -c:v libx264 -crf 21 -preset veryfast -c:a aac -b:a 192k -ar 48000 -ac 2 C{i}.mp4')
for i,ch in enumerate(S['chapters']) if not YOKO else []:
    im=Image.new('RGBA',(W,H),(0,0,0,0)); s=ImageDraw.Draw(im)
    s.rectangle([0,0,656,H],fill=(4,6,18,95)); s.rectangle([1264,0,W,H],fill=(4,6,18,95)); d=s; cx=328
    ctext(d,330,f'CHAPTER  {i+1}',G,26,GOLD,6,cx); rule(d,392,260,cx)
    ctext(d,440,ch['jp'][0],M,96 if len(ch['jp'][0])<=4 else 72,WH,0,cx); ctext(d,570,ch['jp'][1],M,52,WH,0,cx); ctext(d,660,ch['en'],G,22,GOLD,4,cx)
    y=380; F=ImageFont.truetype(G,34); FL=ImageFont.truetype(G,24)
    for k,v in ch['info']:
        ctext(d,y,k,G,24,GOLD,0,1592); y+=40; ctext(d,y,v,G,34 if len(v)<=12 else 28,WH,0,1592); y+=78
    im.save(f'p{i}.png')
    sh(f'ffmpeg -v error -y -i "{ch["video"]}" -loop 1 -i p{i}.png -filter_complex "[0:v]{LS}[v];[1]format=rgba[p];[v][p]overlay=0:0:shortest=1,format=yuv420p" -c:v libx264 -crf 21 -preset veryfast -c:a aac -b:a 192k -ar 48000 -ac 2 C{i}.mp4')
# 冒頭の4場面（A,B,A,B）
ts=[(A['video'],A['open'][0]),(B['video'],B['open'][0]),(A['video'],A['open'][1]),(B['video'],B['open'][1])]
for i,(v,t) in enumerate(ts): sh(f'ffmpeg -v error -y -ss {t} -t 3.5 -i "{v}" -filter_complex "[0:v]{LS}" -an -c:v libx264 -crf 18 -preset veryfast m{i}.mp4')
sh('ffmpeg -v error -y -i m0.mp4 -i m1.mp4 -i m2.mp4 -i m3.mp4 -loop 1 -i title.png -filter_complex "[0][1]xfade=fade:duration=0.5:offset=3[x1];[x1][2]xfade=fade:duration=0.5:offset=6[x2];[x2][3]xfade=fade:duration=0.5:offset=9,eq=brightness=-0.08,vignette=PI/4[x3];[4]format=rgba,fade=in:st=0.6:d=0.8:alpha=1[t];[x3][t]overlay=0:0:shortest=1,fade=in:st=0:d=0.5,format=yuv420p" -t 12.5 -c:v libx264 -crf 18 -preset veryfast open.mp4')
V=R+'/'+S['voice_dir']
v1=dur(V+'/20-01.wav'); v2=dur(V+'/20-02.wav'); bd=max(8,v1+1.4); ed=max(16,v2+4)
sh(f'ffmpeg -v error -y -loop 1 -i bridge.png -vf "scale=2112:-2,zoompan=z=\'1+0.0005*on\':d=1:x=\'iw/2-iw/zoom/2\':y=\'ih/2-ih/zoom/2\':s=1920x1080:fps=30,fade=in:d=0.6,fade=out:st={bd-0.6}:d=0.6,format=yuv420p" -t {bd} -c:v libx264 -crf 18 -preset veryfast bridge.mp4')
sh(f'ffmpeg -v error -y -loop 1 -i compare.png -vf "fps=30,fade=in:d=0.8,fade=out:st={ed-1}:d=1,format=yuv420p" -t {ed} -c:v libx264 -crf 18 -preset veryfast end.mp4')
def mix(v,vo,d,st,out):
    sh(f'python3 {R}/tools/brand/bgm_bed.py {int(d)+1} bg_{out}.wav >/dev/null')
    sh(f'ffmpeg -v error -y -i {v} -i {vo} -i bg_{out}.wav -filter_complex "[1:a]aresample=48000,adelay={st}s:all=1[vo];[2:a]aresample=48000,volume=0.35,afade=in:d=0.8,afade=out:st={d-1.2}:d=1.2[bg];[vo][bg]amix=inputs=2:normalize=0:duration=longest,volume=9dB,alimiter=limit=0.89,atrim=0:{d},aformat=channel_layouts=stereo[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -t {d} {out}')
mix('open.mp4',V+'/20-00.wav',12.466,1.4,'sOpen.mp4'); mix('bridge.mp4',V+'/20-01.wav',bd,0.6,'sBr.mp4'); mix('end.mp4',V+'/20-02.wav',ed,1.2,'sEnd.mp4')
open('list.txt','w').write(''.join(f"file '{f}'\n" for f in ['sOpen.mp4','C0.mp4','sBr.mp4','C1.mp4','sEnd.mp4']))
sh(f'ffmpeg -v error -y -f concat -safe 0 -i list.txt -c:v libx264 -crf 22 -preset veryfast -c:a aac -b:a 192k -ar 48000 -movflags +faststart "{OUT}"')
sh(f'ffmpeg -v error -y -ss 4 -i "{OUT}" -frames:v 1 -vf scale=1280:-2 "{os.path.splitext(OUT)[0]}-poster.jpg"')
o=dur('sOpen.mp4'); c0=dur('C0.mp4'); b_=dur('sBr.mp4'); c1=dur('C1.mp4')
mm=lambda t:f'{int(t//60)}:{int(t%60):02d}'
print('chapters:',f"0:00 はじめに / {mm(o)} {A['name']} / {mm(o+c0)} {A['short']}から{B['short']}へ / {mm(o+c0+b_)} {B['name']} / {mm(o+c0+b_+c1)} 2か所をくらべると")
print('size_mb',round(os.path.getsize(OUT)/1e6,1),'dur',round(dur(OUT),1))
