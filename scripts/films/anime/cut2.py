from cut import *
rd=lambda n:cv2.imread(f'k/{n}.png')
def plate(im,f,grow=17,rad=9):
    m=cv2.dilate(f,np.ones((grow,grow)));s=cv2.resize(im,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);ms=(cv2.resize(m,(W//2,H//2))>0).astype(np.uint8)
    p=cv2.resize(cv2.inpaint(s,ms,rad,cv2.INPAINT_TELEA),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    # grain de crayon en diagonale
    r=np.random.RandomState(4).randn(H,W).astype(np.float32);k=np.zeros((25,25),np.float32);cv2.line(k,(2,22),(22,2),1,1);n=cv2.filter2D(r,-1,k/k.sum());p+=n[...,None]*26
    a=cv2.GaussianBlur(m.astype(np.float32),(0,0),5)[...,None];return np.clip(im*(1-a)+p*a,0,255).astype(np.uint8)
g=rd('g3');fl=gc(g,(60,110,570,745));cv2.fillPoly(fl,[np.array([(442,140),(478,160),(492,205),(478,258),(470,312),(524,318),(532,365),(516,460),(550,698),(530,718),(440,735),(430,300)])],1);cv2.imwrite('k/pg.png',plate(g,fl));spr('sl',g,fl,(50,110,580,750))
c=rd('c3');fm=gc(c,(225,110,540,768));cv2.imwrite('k/pc.png',plate(c,fm));spr('sm',c,fm,(220,110,545,768))
h=rd('hill');fw=np.zeros((H,W),np.uint8);T=[]
for i in range(8):
    w=rd(f'w{i}');m=np.full((H,W),0,np.uint8);b=cv2.resize(w,None,fx=2,fy=2);mm=np.zeros(b.shape[:2],np.uint8);cv2.grabCut(b,mm,(4,60,430,476),np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_RECT)
    f=((mm==1)|(mm==3)).astype(np.uint8);f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((9,9)));n,l,s,_=cv2.connectedComponentsWithStats(f);f=(l==1+s[1:,4].argmax()).astype(np.float32)
    a=cv2.GaussianBlur(cv2.resize(f,(240,280),interpolation=cv2.INTER_AREA),(0,0),.8);fw[330:610,500:740]|=(a>.1).astype(np.uint8);T.append(np.dstack([w,(a*255).astype(np.uint8)]))
cv2.imwrite('k/sw.png',np.hstack(T));cv2.imwrite('k/ph.png',plate(h,fw,21,7))
