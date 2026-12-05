# 魔導書の表紙（cover_p）→ 光がもれる → 表紙が背を軸に開く → ページの絵 → 絵に寄ると本物の景色に。usage: intro.py cfg.json out.mp4
import numpy as np, cv2, subprocess, math, json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D='tools/muse_reel'; F='tools/reel-mv/mincho.ttf'
C=json.load(open(sys.argv[1])); OUT=sys.argv[2]
OW,OH,FPS=1080,1920,30
cov=cv2.imread(C['cover']).astype(np.float32); H,W=cov.shape[:2]; s0=max(OW/W,OH/H)
# 12/4 10:30 owner「日差しが夕方なの？もっとお洒落に」：光の色と時間を変える（grade＝表紙の絵だけの色。金のロゴは別に塗るので金のまま）
if C.get('grade'):
    _g=C['grade']; cov=cov*np.array(_g.get('gain',[1,1,1]),np.float32)*_g.get('bright',1.0)
    _l=cov.mean(2,keepdims=True); cov=_l+(cov-_l)*_g.get('sat',1.0)
    cov=cov*(1-_g.get('lift',0)/255)+_g.get('lift',0)
    if _g.get('con'): cov=(cov-128)*_g['con']+128
    cov=np.clip(cov,0,255)
BEAMC=np.array(C.get('beam_col',[40,90,140]),np.float32); DUSTC=np.array(C.get('dust_col',[170,215,255]),np.float32)
HX,R,T,B=C['board']; PX0,PX1,PY0,PY1=C['pagebox']
# ---- 下のページ（紙）を作る
pw0,ph0=PX1-PX0,PY1-PY0; rg=np.random.default_rng(9)
fib=cv2.GaussianBlur(rg.normal(0,1,(ph0,pw0)).astype(np.float32),(0,0),0.8)*2.2+cv2.resize(cv2.GaussianBlur(rg.normal(0,1,(ph0//8,pw0//8)).astype(np.float32),(0,0),2),(pw0,ph0))*5
yv,xv=np.mgrid[0:ph0,0:pw0].astype(np.float32); vg=1-0.10*(((xv-pw0/2)/(pw0/2))**2+((yv-ph0/2)/(ph0/2))**2)
paper=(np.array([196,228,243],np.float32)[None,None,:]+fib[...,None])*vg[...,None]
rng=np.random.default_rng(2); paper+=rng.normal(0,3.2,paper.shape[:2])[...,None]
pp=paper.copy()
ink=(18,34,58)  # BGR
def font(s): return ImageFont.truetype(F,s)
L=Image.new('RGBA',(PX1-PX0,PY1-PY0),(0,0,0,0)); d=ImageDraw.Draw(L); cx=(PX1-PX0)//2
for y,t,s,a in C['page']: d.text((cx,y),t,font=font(s),fill=(58,34,18,a),anchor='mm')
d.line((cx-150,C.get('rule',300),cx+150,C.get('rule',300)),fill=(150,105,35,210),width=2)
# 細い二重の罫
for k,(o,wd) in enumerate([(22,3),(31,1)]): d.rectangle((o,o,PX1-PX0-o,PY1-PY0-o),outline=(176,132,52,230),width=wd)
L=np.asarray(L.filter(ImageFilter.GaussianBlur(0.5))).astype(np.float32); la=L[...,3:]/255
pp=pp*(1-la)+L[...,:3][...,::-1]*la
# 絵（水彩のように）と本物
sc=cv2.imread(C['scene']).astype(np.float32); sh,sw=sc.shape[:2]
qx0,qx1,qy0,qy1=C['pic']; pw,ph=qx1-qx0,qy1-qy0; r=pw/ph; ch=int(sw/r)
crop=sc[(sh-ch)//2:(sh-ch)//2+ch] if ch<=sh else sc[:, (sw-int(sh*r))//2:(sw-int(sh*r))//2+int(sh*r)]
real=cv2.resize(crop,(pw,ph),interpolation=cv2.INTER_AREA)
ep=cv2.edgePreservingFilter(real.astype(np.uint8),flags=1,sigma_s=30,sigma_r=0.3).astype(np.float32)
gs,_=cv2.pencilSketch(real.astype(np.uint8),sigma_s=40,sigma_r=0.06,shade_factor=0.04); gs=gs.astype(np.float32)[...,None]/255
pap=pp[qy0:qy1,qx0:qx1]; paint=255*(ep/255)**0.8*(0.72+0.28*gs); paint=paint*(0.6+0.4*pap/pap.reshape(-1,3).max(0))
n=cv2.resize(rng.random((ph//40,pw//40)).astype(np.float32),(pw,ph),interpolation=cv2.INTER_CUBIC)
yy,xx=np.mgrid[0:ph,0:pw].astype(np.float32); dd=np.minimum.reduce([xx,yy,pw-1-xx,ph-1-yy])
al=cv2.GaussianBlur(np.clip((dd-4-14*n)/40,0,1)**1.2,(0,0),4)[...,None]
pageP=pp.copy(); pageP[qy0:qy1,qx0:qx1]=pap*(1-al)+(paint*0.92+pap*0.08)*al
pageR=pp.copy(); pageR[qy0:qy1,qx0:qx1]=pap*(1-al)+real*al
# 下の全体（机＋開いた本の地）：表紙の場所に紙を置き、ふちは本の地（紺）
under=cov.copy()
edge=np.zeros((H,W),np.float32); edge[PY0:PY1,PX0:PX1]=1; edge=cv2.GaussianBlur(edge,(0,0),1.5)[...,None]
def full(pg):
    u=under.copy(); u[T:B,HX:R]=u[T:B,HX:R]*0.5; z=np.zeros_like(u); z[PY0:PY1,PX0:PX1]=pg; return u*(1-edge)+z*edge
UP,UR=full(pageP),full(pageR)
# 表紙（表）と裏（見返し）
tex=cov[T:B,HX:R].copy(); th,tw=tex.shape[:2]
back=np.zeros_like(tex); back[:]=(88,42,22)  # 紺の見返し（BGR）
if C.get('fx'): back[:]=np.clip(tex.reshape(-1,3).mean(0)*0.55,0,255)  # 本に合わせた見返しの色
mb=rng.normal(0,1,(th//6,tw//6)).astype(np.float32); mb=cv2.resize(cv2.GaussianBlur(mb,(0,0),2),(tw,th))
back=back*(1+0.12*mb[...,None]); cv2.rectangle(back,(26,26),(tw-26,th-26),(70,150,205),3); cv2.rectangle(back,(36,36),(tw-36,th-36),(70,150,205),1)
back=back[:, ::-1].copy()
# 字（最初の問い）＝表紙のタイトル：小さな英字＋金の細い罫と菱形＋シャンパン金のグラデの明朝（12/2 owner「表紙だろ・お洒落に」）
def spaced(dr,cx,y,t,fnt,fill,track):
    ws=[fnt.getlength(c) for c in t]; tot=sum(ws)+track*(len(t)-1); x=cx-tot/2
    for c,w in zip(t,ws): dr.text((x,y),c,font=fnt,fill=fill,anchor='lm'); x+=w+track
    return tot
GOLD=(236,206,148)
hm=Image.new('L',(OW,OH),0); dm=ImageDraw.Draw(hm)
deco=Image.new('RGBA',(OW,OH),(0,0,0,0)); dd_=ImageDraw.Draw(deco)
y0=int(OH*0.085); ys=[]
if C['hook']:
    en=C.get('hook_en','')
    if en: spaced(dd_,OW//2,y0,en.upper(),font(24),GOLD+(255,),6); y0+=40
    def rule(y,wd):
        dd_.line((OW//2-wd,y,OW//2-14,y),fill=GOLD+(255,),width=2); dd_.line((OW//2+14,y,OW//2+wd,y),fill=GOLD+(255,),width=2)
        dd_.polygon([(OW//2,y-6),(OW//2+6,y),(OW//2,y+6),(OW//2-6,y)],outline=GOLD+(255,),fill=GOLD+(255,))
    rule(y0,170); y0+=50
    for i,(t,sz) in enumerate(C['hook']):
        sz=int(sz*0.92*C.get('hook_scale',1.0)); y=y0+i*int(sz*1.5)+sz//2; ys.append(y)
        spaced(dm,OW//2,y,t,font(sz),255,sz*0.10)
    yb=ys[-1]+int(C['hook'][-1][1]*0.92*C.get('hook_scale',1.0)*0.5)+34; rule(yb,110)
hm_=np.asarray(hm).astype(np.float32)/255
gy=np.linspace(0,1,OH)[:,None]; top=np.array([250,246,236]); bot=np.array([226,196,140])
if ys: t_=np.clip((gy-(ys[0]-40)/OH)/max(1e-3,(ys[-1]+40-ys[0]+40)/OH),0,1)
else: t_=gy*0
grad_rgb=top*(1-t_[...,None])+bot*t_[...,None]; grad_rgb=np.broadcast_to(grad_rgb,(OH,OW,3))
glow=cv2.GaussianBlur(hm_,(0,0),14)*0.55; sh_=cv2.GaussianBlur(np.roll(hm_,3,axis=0),(0,0),5)*0.6
D_=np.asarray(deco).astype(np.float32); da=D_[...,3]/255
hook=np.zeros((OH,OW,4),np.float32)
rgb=grad_rgb*hm_[...,None]+np.array(GOLD)*glow[...,None]*(1-hm_[...,None])
a_=np.clip(hm_+glow*0.5+sh_*0.0,0,1)
# 影（暗く沈める層）は別に：下地を少し暗く
shadow=np.clip(sh_+cv2.GaussianBlur(np.maximum(hm_,np.asarray(deco)[...,3].astype(np.float32)/255),(0,0),18)*0.55,0,1)
rgb=rgb*(1-da[...,None])+D_[...,:3]*da[...,None]; a_=np.maximum(a_,da)
hook[...,:3]=np.where(a_[...,None]>0,rgb/np.maximum(a_[...,None],1e-3)*np.minimum(1,a_[...,None]),0); hook[...,3]=a_*255
hook=Image.fromarray(np.clip(hook,0,255).astype(np.uint8),'RGBA')
hook=np.asarray(hook.filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32); ha=hook[...,3:]/255; hrgb=hook[...,:3][...,::-1]
grad=np.clip(1-np.arange(OH)/(OH*0.32),0,1)[:,None,None]**1.5*0.45
# 時間
D=C['dur']; N=int(D*FPS)
tO0,tO1=C['open']; tD0,tD1=C['dive']
def ss(x): x=min(1,max(0,x)); return x*x*(3-2*x)
c0=np.array([W/2,H/2]); f0=2600.0*W/1024
def proj(X,Y,Z): k=f0/(f0-Z); return np.array([c0[0]+(X-c0[0])*k, c0[1]+(Y-c0[1])*k])
qc=np.array([(qx0+qx1)/2+PX0,(qy0+qy1)/2+PY0]); kend=OH/((qy1-qy0)-2*C.get('inset',50))
P=rng.random((22,4))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
yyF,xxF=np.mgrid[0:H,0:W].astype(np.float32)
# 12/4 owner「表紙ももっと目を引くようなオシャレに」：style＝mado（表紙の窓から動く景色）／kin（大きな題に金の光が走る）／iro（その場所の色がにじむ）
ST=C.get('style',''); svid=None
if ST=='mado':
    svid=cv2.VideoCapture(C['scene_vid']); svid.set(cv2.CAP_PROP_POS_MSEC,C.get('scene_t',0)*1000)
    wcx=(HX+R)/2; wcy=T+(B-T)*0.44; ww=(R-HX)*0.62; wh=(B-T)*0.50
    wm=np.zeros((H,W),np.float32); x0,x1=int(wcx-ww/2),int(wcx+ww/2); y0_,y1_=int(wcy-wh/2),int(wcy+wh/2)
    cv2.rectangle(wm,(x0,int(y0_+ww/2)),(x1,y1_),1,-1); cv2.ellipse(wm,(int(wcx),int(y0_+ww/2)),(int(ww/2),int(ww/2)),0,180,360,1,-1)
    rim=cv2.dilate(wm,np.ones((15,15),np.uint8))-wm; wmb=cv2.GaussianBlur(wm,(0,0),1.2)[...,None]
    rimg=cv2.GaussianBlur(rim,(0,0),2)[...,None]; halo_w=cv2.GaussianBlur(rim,(0,0),30)[...,None]
    def winframe():
        ok,fr=svid.read()
        if not ok: svid.set(cv2.CAP_PROP_POS_MSEC,C.get('scene_t',0)*1000); ok,fr=svid.read()
        fh,fw=fr.shape[:2]; bw,bh=x1-x0,y1_-y0_; sc_=max(bw/fw,bh/fh)*1.05; fr=cv2.resize(fr,(int(fw*sc_)+1,int(fh*sc_)+1)); oy=(fr.shape[0]-bh)//2; ox=(fr.shape[1]-bw)//2
        z=np.zeros((H,W,3),np.float32); z[y0_:y1_,x0:x1]=fr[oy:oy+bh,ox:ox+bw]*1.12; return z
    def mado(f,gl):
        z=winframe(); f=f*(1-wmb)+z*wmb
        return f+rimg*np.array([110,190,240])*1.3+halo_w*np.array([120,200,255])*(0.8+gl)
IRO=[np.array(c,np.float32) for c in C.get('iro',[])]
# 12/4 owner「本気？もっとできるだろ5こ」：本そのものを変えた5案（夜の絵 hy-*.png）に、その本だけの動き
FX=C.get('fx',''); FXP=C.get('fxp',{}); rgf=np.random.default_rng(21)
if FX in ('kawa','nuno','hoshi','koori','mado2'):
    PD=rgf.random((260,5))
if FX=='hoshi':
    hsv0=cv2.cvtColor(np.clip(cov,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
    starm=((hsv0[...,2]>200)).astype(np.float32); starm[:T]=0; starm[B:]=0
    PH=cv2.resize(rgf.random((H//6,W//6)).astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST)*6.28
    FOG2=cv2.resize(cv2.GaussianBlur(rgf.random((H//16,W//8)).astype(np.float32),(0,0),3),(W*2,H)); FOG2=np.clip((FOG2-0.5)*2.0,0,1)
if FX=='mado2':
    svid=cv2.VideoCapture(C['scene_vid']); svid.set(cv2.CAP_PROP_POS_MSEC,C.get('scene_t',0)*1000)
    mcx,mcy,mr=FXP['win']; cm_=np.zeros((H,W),np.float32); cv2.circle(cm_,(mcx,mcy),mr,1,-1); cmb=cv2.GaussianBlur(cm_,(0,0),1.5)[...,None]
    refl=np.zeros((H,W),np.float32); cv2.ellipse(refl,(mcx-mr//3,mcy-mr//2),(mr//2,mr//6),-30,0,360,1,-1); refl=cv2.GaussianBlur(refl,(0,0),12)*cm_
    def winc():
        ok,fr=svid.read()
        if not ok: svid.set(cv2.CAP_PROP_POS_MSEC,C.get('scene_t',0)*1000); ok,fr=svid.read()
        fh,fw=fr.shape[:2]; d_=2*mr; sc_=d_/min(fw,fh)*1.1; fr=cv2.resize(fr,(int(fw*sc_)+1,int(fh*sc_)+1)); oy=(fr.shape[0]-d_)//2; ox=(fr.shape[1]-d_)//2
        z=np.zeros((H,W,3),np.float32); z[mcy-mr:mcy+mr,mcx-mr:mcx+mr]=fr[oy:oy+d_,ox:ox+d_]*1.15; return z
    def mado2(f,t):
        f=f*(1-cmb)+winc()*cmb; f=f+refl[...,None]*60
        return f
def plate_text(img):
    if 'plate' not in FXP: return img
    x,y,s=FXP['plate']; L_=Image.new('RGBA',(W,H),(0,0,0,0)); d_=ImageDraw.Draw(L_)
    pf=tuple(C.get('plate_fill',[40,24,8,235])); ps=tuple(C.get('plate_shadow',[255,230,170,90]))
    d_.text((x+1,y+2),C.get('plate_t',''),font=font(s),fill=ps,anchor='mm'); d_.text((x,y),C.get('plate_t',''),font=font(s),fill=pf,anchor='mm')
    a=np.asarray(L_).astype(np.float32); al=a[...,3:]/255; return img*(1-al)+a[...,:3][...,::-1]*al
# 12/4 8:45 owner「好きなら緑・ロゴはいる・もっとお洒落で目を引く」：緑の布の本＋金箔押しのロゴ（fx=midori・mv＝動きの種類）
if FX=='midori':
    PD=rgf.random((300,5)); MV=C.get('mv','hikari')
    lcx,lcy,lsz=FXP['logo']; lx0,ly0=lcx-lsz//2,lcy-lsz//2
    if 'erase' in FXP:  # 元の星を布で消す [x0,y0,x1,y1,dx]
        ex0,ey0,ex1,ey1,edx=FXP['erase']; cov[ey0:ey1,ex0:ex1]=cov[ey0:ey1,ex0+edx:ex1+edx].copy()
    _lg=np.array(Image.open(C['logo']).convert('RGBA').resize((lsz,lsz),Image.LANCZOS)).astype(np.float32)/255
    _a=_lg[...,3]; _lum=_lg[...,:3]@np.array([.3,.59,.11])
    _ed=cv2.morphologyEx((_a>0.5).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)).astype(np.float32)
    _ln=cv2.GaussianBlur(np.clip(_a*(_lum<C.get('logo_th',0.62))+_ed,0,1),(0,0),0.7)
    LN=np.zeros((H,W),np.float32); LN[ly0:ly0+lsz,lx0:lx0+lsz]=_ln
    LA=np.zeros((H,W),np.float32); LA[ly0:ly0+lsz,lx0:lx0+lsz]=_a
    _b=cv2.GaussianBlur(LN,(0,0),1.6); _gx=cv2.Sobel(_b,cv2.CV_32F,1,0,ksize=3); _gy=cv2.Sobel(_b,cv2.CV_32F,0,1,ksize=3); EM=np.clip((_gx+_gy)*2.2,-1,1)
    _u=(xxF*0.6+yyF)/(W+H); GOLD=np.stack([np.interp(_u*3%1,[0,.3,.5,.7,1],c) for c in ([40,90,150,70,40],[120,180,225,150,110],[170,220,245,200,160])],-1).astype(np.float32)
    GOLD=GOLD*(1+0.45*EM)[...,None]
    _sh=np.roll(np.roll(cv2.GaussianBlur(LA,(0,0),2.5),2,0),2,1)
    cov=cov*(1-0.35*_sh*(1-LA))[...,None]*(1-0.15*np.clip(LA-LN,0,1))[...,None]
    BLIND=cov*(1-0.25*LN[...,None])+(np.clip(-EM,0,1)*LN)[...,None]*25   # 金の無い型押し
    def foil(img,rev,sweep,amp=120):
        g=GOLD.copy()
        if sweep is not None:
            d=((xxF-lx0)+(yyF-ly0))/(2*lsz)-sweep; g=g+(np.exp(-(d/0.07)**2)*amp)[...,None]
        m=(LN*rev)[...,None]; return img*(1-m)+np.clip(g,0,255)*m
    COVF=foil(cov.copy(),1.0,None)
    if MV=='bokeh': PBK=np.random.default_rng(8).random((60,6))
if FX: cov=plate_text(cov) if FX!='midori' else plate_text(COVF); tex[:]=cov[T:B,HX:R]
if FX=='midori': BLIND=plate_text(BLIND); COVF=cov.copy()
if ST=='gen':
    rg2=np.random.default_rng(11); FOG=cv2.resize(cv2.GaussianBlur(rg2.random((H//16,W//8)).astype(np.float32),(0,0),3),(W*2,H)); FOG=np.clip((FOG-0.45)*2.2,0,1)
    FOG=FOG*np.clip(1-np.abs(np.linspace(-1,1,H))[:,None]*0.3,0,1); PM=rg2.random((160,4))
if ST=='iro':
    PB=np.random.default_rng(5).random((40,4))
# 雪・ぼけ・光の筋・金の粉は「背景の空気」なので、表紙が開いても止めずに続ける（12/4 9:51 owner「開く時に消えるな」）
if FX=='midori':
    SWM=np.ones((H,W),np.float32); SWM[T:B+60,HX-20:R+10]=0; SWM=cv2.GaussianBlur(SWM,(0,0),8)[...,None]
    def mid_sway(f,t):
        if not C.get('sway',1): return f
        return f*(1-SWM)+np.roll(f,int(6*math.sin(t*1.1)),axis=1)*SWM
    def mid_fg(f,t):
        if MV=='kirameki':
            br=0.8+0.2*math.sin(t*1.3); u=(xxF*0.8+yyF*0.6)/1000.0; beam=np.exp(-((u-0.95-0.03*math.sin(t*0.5))**2)/0.03)*np.clip(1-yyF/1700,0,1)
            f=f*(1+0.22*beam[...,None]*br)+beam[...,None]*BEAMC*br*0.45
            mo=np.zeros((H,W),np.float32)
            for k in (range(220) if C.get('motes',1) else []):
                x=int((PD[k,0]*W+t*(6+10*PD[k,2])+12*math.sin(t*0.7+k))%W); y=int((PD[k,1]*H*0.9-t*(4+8*PD[k,3]))%H)
                cv2.circle(mo,(x,y),1 if PD[k,4]<0.8 else 2,0.4+0.6*abs(math.sin(t*2+k)),-1)
            f=f+(cv2.GaussianBlur(mo,(0,0),0.9)*beam*2.4)[...,None]*DUSTC
        if MV=='bokeh':
            # 手前をクリスマスの電球のぼけがゆっくり横切る（奥行き）
            bm=np.zeros((H,W,3),np.float32); cols=[(60,170,255),(80,200,255),(120,120,255),(90,210,140),(200,220,255)]
            for k in range(len(PBK)):
                r_=int(40+70*PBK[k,3]); x=int((PBK[k,0]*(W+300)-150+t*(25+35*PBK[k,2]))%(W+300))-150; y=int(PBK[k,1]*H)
                if y<560 or (T-60<y<B+60 and HX-60<x<R+60): continue
                c=np.array(cols[k%len(cols)],np.float32)*(0.55+0.45*math.sin(t*1.6+k)); cv2.circle(bm,(x,y),r_,c.tolist(),-1)
                cv2.circle(bm,(x,y),r_,(c*1.3).tolist(),3)
            bm=cv2.GaussianBlur(bm,(0,0),6); f=f*0.95+bm*0.6
        if MV=='yuki':
            f=f*np.array([1.18,0.95,0.78])
            sn=np.zeros((H,W),np.float32)
            for k in range(300):
                sp_=50+110*PD[k,2]; x=int((PD[k,0]*W+20*math.sin(t*0.8+k))%W); y=int((PD[k,1]*H+t*sp_)%H); cv2.circle(sn,(x,y),2+int(6*PD[k,3]**2),0.7+0.3*PD[k,4],-1)
            f=f+cv2.GaussianBlur(sn,(0,0),1.8)[...,None]*np.array([255,245,235])*1.1
        if MV=='mahou':
            mo=np.zeros((H,W),np.float32)
            for k in range(140):
                ang=PD[k,0]*6.28+t*(0.6+0.6*PD[k,2]); rad=lsz*0.55+80*PD[k,1]+30*math.sin(t+k)
                x=int(lcx+rad*math.cos(ang)); y=int(lcy+rad*0.75*math.sin(ang)-t*20*PD[k,3])
                cv2.circle(mo,(x,y),1+int(2*PD[k,4]),0.5+0.5*math.sin(t*4+k),-1)
            f=f+cv2.GaussianBlur(mo,(0,0),1.5)[...,None]*np.array([140,210,255])*1.8
        return f
YO,XO=np.mgrid[0:OH,0:OW].astype(np.float32)
YS=np.random.default_rng(3).uniform(ys[0]-30 if ys else 200,(ys[-1]+30) if ys else 400,18)
# 12/4 14:00 owner「開く時上下の光？」→ 光は開く側（右の小口）のすきまからだけ。上下の辺は右の角の近くだけ、角から離れるほど消える
_sm=np.zeros((H,W),np.float32); cv2.line(_sm,(R-12,T+14),(R-12,B-14),1,6)
_tb=np.zeros((H,W),np.float32); cv2.line(_tb,(R-160,B-6),(R-14,B-6),1,4); cv2.line(_tb,(R-160,T+6),(R-14,T+6),1,4)
_xr=np.clip(1-(R-14-np.arange(W,dtype=np.float32))/150,0,1)**2; _sm=np.maximum(_sm,_tb*_xr[None,:]*0.55)
SEAMG=cv2.GaussianBlur(_sm,(0,0),8)*2.0+cv2.GaussianBlur(_sm,(0,0),46)*1.6
# 12/4 11:48 owner「開く時の光急に消えてる・もっと工夫して」：開く時の光は消さずに、すきまの光→光の筋→ページのまわりのやわらかい光へ つないで残す
OFX=C.get('open_fx',1 if FX=='midori' else 0)
_q4=4; PG4=np.zeros((H//_q4,W//_q4),np.float32); PG4[PY0//_q4:PY1//_q4,PX0//_q4:PX1//_q4]=1
PCX,PCY=(PX0+PX1)/2/_q4,(PY0+PY1)/2/_q4
def rays(src4):
    acc=np.zeros_like(src4); wsum=0
    for k_ in range(12):
        sc=1+0.07*k_; wk=0.86**k_
        M_=np.float32([[sc,0,PCX*(1-sc)],[0,sc,PCY*(1-sc)]]); acc+=cv2.warpAffine(src4,M_,(src4.shape[1],src4.shape[0]))*wk; wsum+=wk
    acc=cv2.GaussianBlur(acc/wsum,(0,0),3); return cv2.resize(acc,(W,H),interpolation=cv2.INTER_LINEAR)
SPK=np.random.default_rng(21).random((90,5))
PGM=np.zeros((H,W),np.float32); PGM[PY0:PY1,PX0:PX1]=1; PGM=cv2.GaussianBlur(PGM,(0,0),10)
for i in range(N):
    t=i/FPS
    po=ss((t-tO0)/(tO1-tO0)); th_=math.radians(168*po)
    # 下の絵：寄るにつれて絵→本物
    e=ss((t-tD0)/(tD1-tD0))
    mix=ss((e-0.30)/0.55)
    base=UP*(1-mix)+UR*mix if mix>0 else UP.copy()
    # ページの光（開く時に満ちて、やわらかく残る）
    # 光：開く1.6秒前からすきまに満ちていき、開く瞬間に一番明るく、そのあとやわらかく残る
    GL=C.get('glow',1.0); PRE=C.get('pre',1.6)
    pre=ss((t-(tO0-PRE))/PRE)**1.6
    if t<tO0: glow=pre*GL*(1+0.05*math.sin(t*7.0)*pre)
    elif OFX: glow=GL*(0.32+0.68*(1-ss((po-0.15)/0.85)))*(1+0.04*math.sin(t*2.2))+0.15*GL*math.sin(math.pi*min(1,po/0.5))
    else: glow=GL*(0.25+0.75*(1-ss((po-0.2)/0.6)))+0.35*GL*math.sin(math.pi*min(1,po/0.45))
    gm=np.zeros((H,W),np.float32); cv2.rectangle(gm,(PX0,PY0),(PX1,PY1),1,-1); gm=cv2.GaussianBlur(gm,(0,0),60)
    f=base.copy()
    if po<=0:
        f=cov.copy()
        f=f+(SEAMG*glow)[...,None]*np.array([150,215,255])
        # 金に光が走る
        sw_=(t-0.5)/1.2; band=np.exp(-((xxF+yyF*0.55)/(W+H*0.55)-sw_)**2/0.003)
        hsv=cv2.cvtColor(np.clip(cov,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
        gold=((hsv[...,0]>10)&(hsv[...,0]<35)&(hsv[...,1]>80)&(hsv[...,2]>100)).astype(np.float32)
        f=f+(band*gold*90)[...,None]*np.array([0.6,0.85,1.0])
        if ST=='mado': f=mado(f,glow)
        if FX=='kawa':
            # 窓からの斜めの光の帯がゆっくり息をする・その中をほこりが舞う
            br=0.75+0.25*math.sin(t*1.3); u=(xxF*0.8+yyF*0.6)/1000.0; beam=np.exp(-((u-0.55-0.04*math.sin(t*0.5))**2)/0.02)*np.clip(1-yyF/1500,0,1)
            f=f*(1+0.25*beam[...,None]*br)+beam[...,None]*np.array([40,90,140])*br*0.5
            mo=np.zeros((H,W),np.float32)
            for k in (range(220) if C.get('motes',1) else []):
                x=int((PD[k,0]*W+t*(6+10*PD[k,2])+12*math.sin(t*0.7+k))%W); y=int((PD[k,1]*H*0.85-t*(4+8*PD[k,3]))%H)
                cv2.circle(mo,(x,y),1 if PD[k,4]<0.8 else 2,0.4+0.6*abs(math.sin(t*2+k)),-1)
            f=f+(cv2.GaussianBlur(mo,(0,0),0.9)*beam*2.2)[...,None]*np.array([170,215,255])
        if FX=='midori':
            m_=SWM; f=mid_sway(f,t)
            if MV=='hikari':
                # 金箔が上から流れ込んでロゴが浮き出る（0.15〜1.1秒）→ つやが走る
                fr_=ly0-20+(lsz+40)*ss((t-0.15)/0.95); rv=np.clip((fr_-yyF)/6,0,1)
                lead=np.exp(-((yyF-fr_)/10)**2)*LN*(1 if t<1.2 else 0)
                fb=BLIND.copy(); 
                if C.get('sway',1): fb=fb*(1-m_)+np.roll(BLIND,int(6*math.sin(t*1.1)),axis=1)*m_
                f=fb*(1-(LN*rv)[...,None])+f*(LN*rv)[...,None]
                f=foil(f,rv,(t-1.3)/1.2 if t>1.2 else None,140)
                f=f+(cv2.GaussianBlur(lead,(0,0),3)*3+cv2.GaussianBlur(lead,(0,0),18)*4)[...,None]*np.array([150,220,255])
            else:
                f=foil(f,1.0,((t-0.2)/1.3)%1.6-0.2,130)
            if MV in ('kirameki','hikari'):
                # ロゴの3点が順にきらり（hikari は浮き出たあと）
                g0=0.25 if MV=='kirameki' else 1.15
                for j,(px,py) in enumerate(FXP['glints']):
                    fl=max(0,math.sin((t-g0-0.4*j)*3.0))**4 if 0<t-g0-0.4*j<1.05 else 0
                    if fl>0:
                        st_=np.zeros((H,W),np.float32); cv2.line(st_,(px-120,py),(px+120,py),1,2); cv2.line(st_,(px,py-120),(px,py+120),1,2); cv2.circle(st_,(px,py),6,1,-1)
                        f=f+(cv2.GaussianBlur(st_,(0,0),3)*fl*1.8+cv2.GaussianBlur(st_,(0,0),20)*fl*1.3)[...,None]*np.array([150,215,255])
            if MV=='yuki':
                pul=0.6+0.4*math.sin(t*2.2); f=f+(cv2.GaussianBlur(LN,(0,0),6)*60*pul+cv2.GaussianBlur(LN,(0,0),30)*90*pul)[...,None]*np.array([0.45,0.8,1.0])
            if MV=='mahou':
                pul=0.5+0.5*math.sin(t*2.8); f=f+(cv2.GaussianBlur(LN,(0,0),4)*80*pul+cv2.GaussianBlur(LN,(0,0),26)*110*pul)[...,None]*np.array([0.5,0.85,1.0])
            f=mid_fg(f,t)
        if FX=='nuno':
            # 葉の影が少しゆれる（光の当たる所がゆっくり動く）・金の星がきらりと光る
            sh=np.roll(cov,int(6*math.sin(t*1.1)),axis=1); m_=np.zeros((H,W),np.float32); m_[:,:]=1; m_[T:B+60,HX-20:R+10]=0; m_=cv2.GaussianBlur(m_,(0,0),8)[...,None]
            f=f*(1-m_)+sh*m_
            sx,sy=FXP['star']; fl=max(0,math.sin((t-0.3)*2.2))**3
            st_=np.zeros((H,W),np.float32); cv2.line(st_,(sx-160,sy),(sx+160,sy),1,2); cv2.line(st_,(sx,sy-160),(sx,sy+160),1,2); cv2.circle(st_,(sx,sy),10,1,-1)
            f=f+(cv2.GaussianBlur(st_,(0,0),4)*fl*1.6+cv2.GaussianBlur(st_,(0,0),25)*fl*1.2)[...,None]*np.array([150,215,255])
        if FX=='hoshi':
            # 星座の星が1つずつまたたく・霧がゆっくり流れる・ほたるの光
            tw_=0.5+0.5*np.sin(t*3.0+PH); f=f+(cv2.GaussianBlur(starm*tw_,(0,0),2.5)*120+cv2.GaussianBlur(starm*tw_,(0,0),9)*90)[...,None]*np.array([1.0,0.9,0.7])
            fx_=int(t*35)%FOG2.shape[1]; fg=np.roll(FOG2,fx_,axis=1)[:H,:W]; f=f*(1-0.3*fg[...,None])+fg[...,None]*np.array([200,190,170])*0.3
            mo=np.zeros((H,W),np.float32)
            for k in range(40):
                x=int(PD[k,0]*W+30*math.sin(t*0.6+k)); y=int(PD[k,1]*H+20*math.cos(t*0.5+k*1.3)); cv2.circle(mo,(x,y),2+int(2*PD[k,2]),max(0,math.sin(t*1.7+k*2.1)),-1)
            f=f+cv2.GaussianBlur(mo,(0,0),3)[...,None]*np.array([90,220,255])*2.2
        if FX=='koori':
            # 中の光が脈打つ・雪が手前を降る・氷がきらめく
            cx_,cy_=FXP['core']; rr=np.sqrt((xxF-cx_)**2+(yyF-cy_)**2); pul=0.6+0.4*math.sin(t*2.0)
            f=f+(np.exp(-rr**2/(2*160**2))*pul*120)[...,None]*np.array([1.0,0.85,0.55])
            sn=np.zeros((H,W),np.float32)
            for k in range(260):
                sp_=40+90*PD[k,2]; x=int((PD[k,0]*W+18*math.sin(t*0.8+k))%W); y=int((PD[k,1]*H+t*sp_)%H); cv2.circle(sn,(x,y),1+int(3*PD[k,3]**2),0.6+0.4*PD[k,4],-1)
            f=f+cv2.GaussianBlur(sn,(0,0),1.3)[...,None]*np.array([255,245,235])*0.9
        if FX=='mado2':
            # 丸い窓の中で本物の景色が動く・小口から金の光が脈打つ・ろうそくがゆらぐ
            f=mado2(f,t); ex,ey0,ey1=FXP['edge']; em=np.zeros((H,W),np.float32); cv2.line(em,(ex,ey0),(ex,ey1),1,8)
            pul=0.6+0.4*math.sin(t*2.6); f=f+(cv2.GaussianBlur(em,(0,0),10)*pul*1.5+cv2.GaussianBlur(em,(0,0),45)*pul*1.2)[...,None]*np.array([60,170,255])
            cx_,cy_=FXP['candle']; fk=0.85+0.15*math.sin(t*13)*math.sin(t*7.3); rr=np.sqrt((xxF-cx_)**2+(yyF-cy_)**2)
            f=f*(1+(np.exp(-rr**2/(2*260**2))*(fk-0.9)*1.2)[...,None])
        if ST=='gen':
            # 幻想：表紙の金の模様がゆっくり脈打って光る・まわりに霧が流れる・細かい光の粒
            pul=0.5+0.5*math.sin(t*2.4)
            f=f+(cv2.GaussianBlur(gold,(0,0),3)*(14+30*pul)+cv2.GaussianBlur(gold,(0,0),25)*(40*pul))[...,None]*np.array([0.55,0.85,1.0])
            fx=int(t*40)%FOG.shape[1]; fg=np.roll(FOG,fx,axis=1)[:H,:W]
            f=f*(1-0.5*fg[...,None])+fg[...,None]*np.array([235,215,200])*0.5
            mo=np.zeros((H,W),np.float32)
            for k in range(len(PM)):
                x=int((PM[k,0]*W+math.sin(t*0.8+k)*20)); y=int((PM[k,1]*H-t*(15+30*PM[k,2]))%H)
                cv2.circle(mo,(x,y),1+int(2*PM[k,3]),0.5+0.5*math.sin(t*3+k*1.7),-1)
            f=f+cv2.GaussianBlur(mo,(0,0),1.6)[...,None]*np.array([140,210,255])*1.6
        if ST=='iro':
            bm=np.zeros((H,W,3),np.float32)
            for k in range(len(PB)):
                c=IRO[k%len(IRO)]; x=int(PB[k,0]*W); y=int((PB[k,1]*H-(t*25*(0.5+PB[k,2])))%H); r_=int(10+22*PB[k,3])
                cv2.circle(bm,(x,y),r_,(c*(0.5+0.5*math.sin(t*1.5+k))).tolist(),-1)
            bm=cv2.GaussianBlur(bm,(0,0),7)
            ring=np.zeros((H,W),np.float32); cv2.rectangle(ring,(HX-10,T-10),(R+10,B+10),1,24); ring=cv2.GaussianBlur(ring,(0,0),40)[...,None]
            cm=IRO[int(t/1.0)%len(IRO)]*(1-((t%1.0)))+IRO[(int(t/1.0)+1)%len(IRO)]*(t%1.0)
            inb=np.zeros((H,W),np.float32); inb[T:B,HX:R]=1; inb=cv2.GaussianBlur(inb,(0,0),6)[...,None]
            f=f+bm*0.75*(1-inb)+ring*cm*1.1+inb*cm*0.06
    else:
        if (ST=='mado' or FX=='mado2') and not C.get('_tx'):
            fr_=mado(cov.copy(),0.3) if ST=='mado' else mado2(cov.copy(),0); tex[:]=np.clip(fr_[T:B,HX:R],0,255); C['_tx']=1
        if OFX: f=f+(gm*glow*ss(po/0.3)*(45+55*(1-ss(po/0.6))))[...,None]*np.array([0.55,0.82,1.0])
        else: f=f+(gm*glow*(70+110*(1-ss(po/0.5))))[...,None]*np.array([0.55,0.82,1.0])
        if FX=='midori': f=mid_sway(f,t)
        # 表紙の板（表 or 裏）
        c=math.cos(th_); s_=math.sin(th_); Wc=R-HX
        q=[proj(HX,T,0),proj(HX+Wc*c,T,Wc*s_),proj(HX+Wc*c,B,Wc*s_),proj(HX,B,0)]
        if c>=0: src=np.float32([[0,0],[tw,0],[tw,th],[0,th]]); tx=tex*(0.62+0.38*c); 
        else: src=np.float32([[tw,0],[0,0],[0,th],[tw,th]]); tx=back*(0.5+0.5*(-c))+np.array([40,90,150])*glow*0.25
        M=cv2.getPerspectiveTransform(src,np.float32(q))
        wr=cv2.warpPerspective(tx,M,(W,H),flags=cv2.INTER_LINEAR)
        wa=cv2.warpPerspective(np.ones((th,tw),np.float32),M,(W,H),flags=cv2.INTER_LINEAR)[...,None]
        # 表紙の影がページに落ちる
        shade=1-0.55*(1-po)*(np.clip(1-(xxF-HX)/(Wc*max(0.05,c) if c>0 else 1),0,1)*((xxF>=HX)&(yyF>=T)&(yyF<=B)))[...,None] if c>0 else 1
        f=f*shade
        f=f*(1-wa)+wr*wa
        # 開いていく表紙のふちから、中の光がこぼれる
        ed=np.zeros((H,W),np.float32); cv2.line(ed,tuple(int(v) for v in q[1]),tuple(int(v) for v in q[2]),1,8)
        cv2.line(ed,(R-12,T+20),(R-12,B-20),0.7,6)
        eb=cv2.GaussianBlur(ed,(0,0),9)*1.8+cv2.GaussianBlur(ed,(0,0),48)*1.5
        f=f+(eb*glow*(1-ss((po-0.25)/0.5)))[...,None]*np.array([150,215,255])
        if OFX:
            # すきまの光は消さずにゆっくり薄れる
            f=f+(SEAMG*glow*(1-ss(po/0.45)))[...,None]*np.array([150,215,255])
            # 開いたページから光の筋が布の上へこぼれ、ページのまわりに残る（息をするように）
            wa4=cv2.resize(wa[...,0],(W//_q4,H//_q4)); src4=PG4*(1-wa4)
            rs=GL*(0.75*math.sin(math.pi*min(1,po/0.75))**1.5+0.55*ss(po/0.6))*(1+0.06*math.sin(t*1.7))*(1-e)
            f=f+(rays(src4)*(1-0.85*PGM)*rs*80)[...,None]*np.array(C.get('ray_col',[110,190,255]),np.float32)/255*2.0
            # 開くすきまから金の粒が舞い上がる
            sp=np.zeros((H,W),np.float32); x1=float(q[1][0])
            for k_ in (range(len(SPK)) if C.get('spk',1) else []):
                age=(t-tO0)*(0.6+0.8*SPK[k_,2])-SPK[k_,0]*0.9
                if age<0: continue
                age=age%2.6; xb=x1+(R-x1)*SPK[k_,1]; x=xb+age*(60+90*SPK[k_,3])*(1 if SPK[k_,4]>0.35 else -0.6); y=T+(B-T)*(0.15+0.75*SPK[k_,4])-age*(110+120*SPK[k_,3])
                a_=math.sin(math.pi*min(1,age/2.6))*(0.6+0.4*math.sin(t*6+k_))*(1-e)
                cv2.circle(sp,(int(x),int(y)),1+int(2*SPK[k_,3]),a_,-1)
            f=f+(cv2.GaussianBlur(sp,(0,0),1.4)*2.2+cv2.GaussianBlur(sp,(0,0),6)*1.2)[...,None]*np.array([150,220,255])
        if FX=='midori': f=mid_fg(f,t)
    # 光の粒（少なく・ゆっくり上へ）
    if C.get('dust',1) and po>0.3 and e<0.6:
        gl=np.zeros((H,W),np.float32); amp=min(1,(po-0.3)/0.4)*(1-e/0.6)
        for k in range(len(P)):
            x=PX0+P[k,0]*(PX1-PX0); y=PY1-((t-tO0)*60*(0.5+P[k,2])+P[k,1]*(PY1-PY0))%(PY1-PY0); a=(0.5+0.5*math.sin(t*2+k))*amp
            cv2.circle(gl,(int(x),int(y)),int(2+2*P[k,3]),a,-1)
        f=f+cv2.GaussianBlur(gl,(0,0),2.2)[...,None]*np.array([120,200,255])
    # カメラ：ゆっくり寄る→絵へ（止まってから次へ）
    kA=s0*(1.0+C.get('push',0.045)*ss(t/max(0.01,tD0)))
    cA=c0*(1-ss(t/max(0.01,tD0)))+np.array([(PX0+PX1)/2,(PY0+PY1)/2])*ss(t/max(0.01,tD0))
    lk=math.log(kA)*(1-e)+math.log(kend)*e; k=math.exp(lk); cc=cA*(1-e)+qc*e
    A=np.float32([[k,0,OW/2-k*cc[0]],[0,k,OH/2-k*cc[1]]])
    o=cv2.warpAffine(np.clip(f,0,255),A,(OW,OH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    hv=(1-ss((t-C['hook_end']+0.4)/0.4)) if C['hook'] else 0
    if hv>0: o=o*(1-grad*hv)*(1-0.45*shadow[...,None]*hv); o=o*(1-ha*hv)+hrgb*ha*hv
    if hv>0 and ST=='kin':
        sw2=(t-0.15)/1.3; bd=np.exp(-((XO+YO*0.35)/(OW+OH*0.35)*3.2-sw2*1.4)**2/0.12)
        o=o+(bd*ha[...,0]*hv*240)[...,None]*np.array([0.75,0.92,1.0])
        sp=np.zeros((OH,OW),np.float32)
        for k in range(18):
            xs=int(((sw2*1.4)*(OW+OH*0.35)/3.2-YS[k]*0.35)); 
            if 0<xs<OW: cv2.circle(sp,(xs+int(8*math.sin(k)),int(YS[k])),int(2+3*abs(math.sin(t*9+k))),1,-1)
        o=o+cv2.GaussianBlur(sp,(0,0),3)[...,None]*np.array([170,230,255])*hv*1.4
    p.stdin.write(np.clip(o,0,255).astype(np.uint8).tobytes())
    pass
p.stdin.close(); p.wait(); print('ok',N)
