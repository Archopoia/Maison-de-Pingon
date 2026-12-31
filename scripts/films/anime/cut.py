import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
W,H=1344,768
def fr(v,t):
    c=cv2.VideoCapture(f'../v/artaude{v}.mp4');c.set(cv2.CAP_PROP_POS_FRAMES,round(t*24));return c.read()[1]
def align(im,ref,mask=None):
    o=cv2.ORB_create(4000);g=lambda x:cv2.cvtColor(x,cv2.COLOR_BGR2GRAY)
    a,da=o.detectAndCompute(g(im),mask);b,db=o.detectAndCompute(g(ref),mask);m=sorted(cv2.BFMatcher(cv2.NORM_HAMMING,True).match(da,db),key=lambda x:x.distance)[:900]
    M,i=cv2.estimateAffinePartial2D(np.float32([a[x.queryIdx].pt for x in m]),np.float32([b[x.trainIdx].pt for x in m]),ransacReprojThreshold=2.5)
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def gc(im,rect,it=6):
    x0,y0,x1,y1=rect;m=np.zeros((H,W),np.uint8);cv2.grabCut(im.copy(),m,(x0,y0,x1-x0,y1-y0),np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_RECT)
    f=((m==1)|(m==3)).astype(np.uint8);f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((9,9)));n,l,s,_=cv2.connectedComponentsWithStats(f)
    f=(l==1+s[1:,4].argmax()).astype(np.uint8);h=cv2.floodFill(np.pad(f,1),None,(0,0),2)[1][1:-1,1:-1];return np.where(h==2,0,1).astype(np.uint8)
def spr(n,im,f,box):
    x0,y0,x1,y1=box;a=cv2.GaussianBlur(cv2.erode(f,np.ones((3,3))).astype(np.float32),(0,0),1.2);cv2.imwrite(f'k/{n}.png',np.dstack([im,(a*255).astype(np.uint8)])[y0:y1,x0:x1])
if __name__=='__main__':
    r1=fr('A',3.9);[cv2.imwrite(f'k/h{i}.png',align(fr('A',t),r1)) for i,t in enumerate((1.4,2.4))];cv2.imwrite('k/h2.png',r1)
    r2=fr('A',7);cv2.imwrite('k/hill.png',r2)
    for i in range(8):cv2.imwrite(f'k/w{i}.png',align(fr('A',5.6+i*.17),r2)[330:610,500:740])
    r3=fr('A',13.2);cv2.imwrite('k/g2.png',r3)
    for i,t in enumerate((9.4,10.6,11.8,12.6)):cv2.imwrite(f'k/g{i+3}.png',align(fr('A',t),r3))
    r4=fr('1',8.6);cv2.imwrite('k/c2.png',r4)
    for i,t in enumerate((5.4,6.4,7.4)):cv2.imwrite(f'k/c{i+3}.png',align(fr('1',t),r4))
