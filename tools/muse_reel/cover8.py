# 新品の魔導書の表紙：金のメダルにロゴを打ち出し、金の札に題名を彫る。usage: cover8.py in out mx my LS px py title fs
import numpy as np, cv2, sys
from PIL import Image, ImageDraw, ImageFont
D='tools/muse_reel'; F='tools/reel-mv/mincho.ttf'
a_=sys.argv; im=np.asarray(Image.open(a_[1]).convert('RGB')).astype(np.float32)/255; H,W=im.shape[:2]
mx,my,LS,px,py=map(int,a_[3:8]); title=a_[8]; fs=int(a_[9])
def relief(mask,light=(-1,-1),b=1.0):
    m=cv2.GaussianBlur(mask,(0,0),b); gx=cv2.Sobel(m,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(m,cv2.CV_32F,0,1,ksize=3)
    sh=gx*light[0]+gy*light[1]; return m, sh/(np.abs(sh).max()+1e-6)
lg=Image.open(a_[10] if len(a_)>10 else D+'/a/logo_k.png').convert('RGBA').resize((LS,LS),Image.LANCZOS)
a=np.zeros((H,W),np.float32); a[my-LS//2:my-LS//2+LS, mx-LS//2:mx-LS//2+LS]=np.asarray(lg)[...,3]/255.
m,sh=relief(a,b=0.9)
out=im*(1-0.22*m[...,None]); out=out+(np.clip(sh,0,1)*0.5)[...,None]*np.array([1.0,0.9,0.62])-(np.clip(-sh,0,1)*0.42)[...,None]
L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L); d.text((px,py),title,font=ImageFont.truetype(F,fs),fill=255,anchor='mm')
t=np.asarray(L).astype(np.float32)/255; m2,sh2=relief(t,light=(1,1),b=0.8)
out=out*(1-0.55*m2[...,None])+(np.clip(sh2,0,1)*0.3)[...,None]*np.array([1.0,0.9,0.65])-(np.clip(-sh2,0,1)*0.15)[...,None]
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save(a_[2])
