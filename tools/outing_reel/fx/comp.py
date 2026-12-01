# 赤レンガ v5：拍で切る・入り込むズーム／振り（モーションブラー付き）・切り替え前後だけ速く・最後は1枚目へつながるループ・字は拍で浮き上がる
import cv2, numpy as np, subprocess, json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D='/tmp/claude-0/-home-user/26a03ff5-4665-5ecb-80de-75bf562d97ce/scratchpad/f4/t/'
OUT=sys.argv[1] if len(sys.argv)>1 else D+'v5.mp4'
FONT='/home/user/usagi-fudosan-media/tools/reel-mv/mincho.ttf'
W,H,FPS=1080,1920,30
B=json.load(open(D+'cuts.json')); END=19.4
ORDER=['07','02','03','06','01','04','05']
TR=['zoom','whipL','blur','zoom','tiltU','whipR']   # 各切り替え
def load(s):
    cap=cv2.VideoCapture(D+f'h{s}.mp4'); fr=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        fr.append(f)
    return fr
CL={s:load(s) for s in ORDER}
def src(s,u):  # u 0..1 → その絵の動き（切り替えの前後は速く・真ん中はゆっくり）
    a=0.35; v=u+a*np.sin(2*np.pi*u)/(2*np.pi)
    fr=CL[s]; x=v*(len(fr)-1); i=int(x); t=x-i; j=min(i+1,len(fr)-1)
    return cv2.addWeighted(fr[i],1-t,fr[j],t,0) if t>0.01 else fr[i]
def scale(img,z,cx=0.5,cy=0.5):
    M=cv2.getRotationMatrix2D((W*cx,H*cy),0,z); return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def zblur(img,z,amt):
    if amt<0.002: return scale(img,z)
    n=18; acc=np.zeros((H,W,3),np.float32)
    for k in range(n): acc+=scale(img,z*(1+amt*k/(n-1))).astype(np.float32)
    return (acc/n).astype(np.uint8)
def shift(img,dx,dy):
    M=np.float32([[1,0,dx],[0,1,dy]]); return cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_CONSTANT)
def strip(a,b,p,horiz,sign,blur):
    # a が出て b が入る（つながった1本の帯を動かす）・動いている向きにだけなめらかにぼかす
    off=p*(W if horiz else H)*sign
    if horiz: img=cv2.add(shift(a,-off,0),shift(b,(W if sign>0 else -W)-off,0))
    else: img=cv2.add(shift(a,0,-off),shift(b,0,(H if sign>0 else -H)-off))
    L=int(blur*(W if horiz else H))
    if L>2:
        k=np.ones((1,L),np.float32)/L if horiz else np.ones((L,1),np.float32)/L
        img=cv2.filter2D(img,-1,k,borderType=cv2.BORDER_REFLECT)
    return img
ease=lambda x:x*x*(3-2*x)
HALF=0.30  # 切り替えの片側の秒
def frame_at(t):
    seg=max(i for i in range(7) if B[i]<=t) if t<END else 6
    st=B[seg]; en=B[seg+1] if seg<6 else END
    # 各場面の中の位置（前後の切り替えも含めた幅で動かす）
    a0=st-(HALF if seg>0 else 0); a1=en+(HALF if seg<6 else 0)
    u=lambda s_,t_,lo,hi:np.clip((t_-lo)/(hi-lo),0,1)
    base=src(ORDER[seg],u(0,t,a0,a1))
    # 1秒目：寄りながら入る（強い動き）
    if seg==0 and t<0.9:
        k=1-(1-t/0.9)**3; base=scale(base,1.14-0.14*k)
    # 切り替えの近く
    for c in (seg,seg+1):
        if 1<=c<=6:
            ct=B[c]; d=t-ct
            if abs(d)<HALF:
                p=(d+HALF)/(2*HALF)    # 0..1
                A=src(ORDER[c-1],1.0); Bf=src(ORDER[c],0.0)
                if c-1==seg: A=base
                else: Bf=base
                kind=TR[c-1]
                if kind=='zoom':
                    if d<0: q=ease(p*2); return zblur(A,1+0.9*q,0.25*q)
                    else: q=1-ease((p-0.5)*2); return zblur(Bf,1+0.35*q,-0.18*q) if q>0.02 else Bf
                if kind=='blur':
                    q=1-abs(p-0.5)*2; img=cv2.addWeighted(A,1-ease(p),Bf,ease(p),0)
                    r=int(1+40*q)|1; return cv2.GaussianBlur(img,(r,r),0) if q>0.05 else img
                pp=ease(p)
                if kind=='whipL': return strip(A,Bf,pp,True,1,0.12*np.sin(np.pi*p))
                if kind=='whipR': return strip(A,Bf,pp,True,-1,0.12*np.sin(np.pi*p))
                if kind=='tiltU': return strip(A,Bf,pp,False,-1,0.12*np.sin(np.pi*p))
    # 最後：1枚目の始まりへ振ってつなぐ（くり返し見てもつながる）
    if t>END-0.3:
        p=(t-(END-0.3))/0.3; return strip(base,src('07',0.0),ease(p)*0.5,True,1,0.22*p)
    return base
# 字
def txt_layer(lines):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); return im
def draw_text(img,t):
    items=[('横浜・赤レンガ倉庫',46,0.068,0.35,2.75),('クリスマスマーケット',70,0.098,0.55,2.75),('12月25日まで',40,0.142,0.75,2.75),
           ('このツリー、本物の木。',62,0.44,B[5]+0.25,B[6]-0.1),
           ('赤レンガ倉庫',72,0.40,B[6]+0.2,END),('クリスマスマーケット',52,0.465,B[6]+0.4,END),('12月25日まで',40,0.52,B[6]+0.6,END)]
    pil=None
    for s,size,y,a,b in items:
        if not (a<=t<=b): continue
        k=min(1,(t-a)/0.45); k=ease(k); out=min(1,(b-t)/0.3) if b<END else 1
        al=k*out
        if pil is None: pil=Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGB)).convert('RGBA')
        f=ImageFont.truetype(FONT,size); lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
        tw=d.textlength(s,font=f); x=(W-tw)/2; yy=H*y+(1-k)*18
        sh=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh); ds.text((x,yy+3),s,font=f,fill=(0,0,0,int(235*al))); sh=sh.filter(ImageFilter.GaussianBlur(7)); sh=Image.alpha_composite(sh,sh)
        d.text((x,yy),s,font=f,fill=(255,255,255,int(255*al)))
        if k<1: lay=lay.filter(ImageFilter.GaussianBlur(4*(1-k)))
        pil=Image.alpha_composite(Image.alpha_composite(pil,sh),lay)
    return img if pil is None else cv2.cvtColor(np.array(pil.convert('RGB')),cv2.COLOR_RGB2BGR)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',D+'v5_noaudio.mp4'],stdin=subprocess.PIPE)
N=int(END*FPS)
for i in range(N):
    t=i/FPS; p.stdin.write(draw_text(frame_at(t),t).tobytes())
p.stdin.close(); p.wait(); print('video ok')
