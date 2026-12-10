import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]);p=None;ds=[]
while True:
  ok,f=c.read()
  if not ok:break
  g=cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(270,480)).astype(np.float32)
  if p is not None: ds.append(np.abs(g-p).mean())
  p=g
ds=np.array(ds);print(sys.argv[1],'median %.2f cv %.2f'%(np.median(ds),ds.std()/ds.mean()), np.round(ds[:24],1))
