import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
W,H=1344,768
def gc(im,rect,it=4):
    s=im[::2,::2];m=np.zeros(s.shape[:2],np.uint8);x0,y0,x1,y1=[v//2 for v in rect]
    cv2.grabCut(s.copy(),m,(x0,y0,x1-x0,y1-y0),np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_RECT)
    f=((m==1)|(m==3)).astype(np.uint8);f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((15,15)))
    return cv2.resize(f,(W,H),interpolation=cv2.INTER_LINEAR).astype(np.float32)
# (fond haut, fond bas), [(rect, profondeur)], [(rect souple, force)]
S={1:((.25,.75),[((570,160,790,680),.6),((160,450,1210,745),.85)],[]),
   2:((.05,.8),[((520,330,720,600),.75),((70,170,340,480),.6)],[((525,380,640,560),1),((90,170,330,400),.5)]),
   3:((.2,.7),[((70,110,640,745),.85),((610,110,1190,745),.75)],[((60,350,330,740),.7),((1140,540,1230,740),.8)]),
   4:((.1,.5),[((300,60,630,768),.8),((640,110,1040,768),.85)],[((860,300,1040,768),.4)]),
   5:((.3,.7),[((150,200,1200,420),.8)],[((300,400,1050,768),.4)]),
   6:((.25,.5),[((130,60,1200,768),.85)],[((130,60,1200,640),1)])}
def one(k):
    im=cv2.imread(f's{k}.png');(a,b),figs,soft=S[k];d=np.tile(np.linspace(a,b,H,dtype=np.float32)[:,None],(1,W))
    for r,v in figs:
        m=np.clip(cv2.GaussianBlur(cv2.dilate(gc(im,r),np.ones((19,19))),(0,0),13),0,1);d=d*(1-m)+v*m
    if k==1:
        p=np.zeros((H,W),np.float32);cv2.fillPoly(p,[np.array([(672,170),(735,205),(790,330),(795,450),(585,450),(590,330),(630,205)])],1);p=cv2.GaussianBlur(p,(0,0),7);d=np.maximum(d,d*(1-p)+.62*p)
    w=np.zeros((H,W),np.float32)
    for (x0,y0,x1,y1),v in soft:
        w=np.maximum(w,v*np.pad(np.ones((y1-y0,x1-x0),np.float32),((y0,H-y1),(x0,W-x1))))
    w=cv2.GaussianBlur(w,(0,0),28);d=cv2.GaussianBlur(d,(0,0),6)
    o=np.dstack([np.zeros_like(d),w,d])*255;cv2.imwrite(f'd{k}.jpg',cv2.resize(o.astype(np.uint8),(672,384)),[1,88])
    cv2.imwrite(f's{k}.jpg',im,[1,84]);return im[4:40,4:40].reshape(-1,3).mean(0)[::-1].round()
with ThreadPoolExecutor(4) as e:print(list(e.map(one,S)))
