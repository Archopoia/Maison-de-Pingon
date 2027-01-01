"""Retouche des planches de l'Histoire du 1er janvier 2027 : ôte les fleurs de lis et les bâtiments plus récents que la scène.
Lancé une fois sur les planches telles que dessinées ; les planches du dépôt sont déjà retouchées. python3 corrige.py SOURCES DESTINATION"""
import cv2,numpy as np,sys,pathlib
S,D=map(pathlib.Path,sys.argv[1:3]);I={}
def im(n):
    if n not in I:I[n]=cv2.imread(str(S/f'{n}.png')).astype(np.float32)
    return I[n]
def jaune(n,poly,t0,t1,d=5,f=2,sig=9):
    """Dans le contour, l'or passe à la couleur de l'étoffe voisine (moyenne locale des bleus), avec un grain de crayon."""
    p=np.array(poly);x0,y0=p.min(0)-12;x1,y1=p.max(0)+12;x0,y0=max(x0,0),max(y0,0);a=im(n)[y0:y1,x0:x1]
    b=cv2.GaussianBlur(cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_BGR2LAB),(0,0),.9)[...,2].astype(np.float32)
    z=np.zeros(b.shape,np.uint8);cv2.fillPoly(z,[p-[x0,y0]],1);z=cv2.GaussianBlur(z.astype(np.float32),(0,0),f)
    m=cv2.dilate(np.clip((b-t0)/(t1-t0),0,1),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d)))
    bleu=((1-m)*(b<t0)*(z>.2)+1e-4)[...,None].astype(np.float32);fl=lambda v:cv2.GaussianBlur(v,(0,0),sig).reshape(v.shape);low=fl(a*bleu)/fl(bleu)
    sd=float((a-cv2.GaussianBlur(a,(0,0),3)).mean(2).std())*.8;g=np.random.RandomState(3).normal(0,1,b.shape).astype(np.float32);k=np.zeros((5,5),np.float32);np.fill_diagonal(k[::-1],1/5)
    g=cv2.filter2D(g,-1,k);g=(g/g.std()*sd)[...,None];w=(cv2.GaussianBlur(m,(0,0),1)*z)[...,None]
    im(n)[y0:y1,x0:x1]=np.clip(a*(1-w)+(low+g)*w,0,255)
# fleurs de lis : bannières de Savoie et d'Aix, tenture de Bohême, habit de Bermond
R=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
jaune('chB',R(634,548,681,632),118,126);jaune('chB',R(1407,548,1454,632),118,126)
jaune('csA',R(572,552,647,660),138,144,5,3,6);jaune('csA',R(1338,552,1414,660),138,144,5,3,6)
jaune('chA',[(228,214),(246,214),(254,232),(257,268),(228,268)],120,128,7);jaune('chA',[(992,214),(1014,214),(1021,232),(1025,268),(992,268)],120,128,7)
jaune('guB',R(62,80,152,300),142,148,5,9,6);jaune('guB',R(830,80,920,300),142,148,5,9,6)
def lave(n,x0,y0,x1,y1,f=3):
    a=im(n)[y0:y1,x0:x1];z=np.zeros(a.shape[:2],np.float32);z[2*f:,f:-f]=1;z=cv2.GaussianBlur(z,(0,0),f)[...,None];low=cv2.GaussianBlur(a,(0,0),13);h=(a-cv2.GaussianBlur(a,(0,0),1.2))*.9
    im(n)[y0:y1,x0:x1]=np.clip(a*(1-z)+(low+h)*z,0,255)
lave('csA',430,545,478,656);lave('csA',1198,545,1232,640);lave('csA',1230,545,1258,690)
def copie(n,x0,y0,x1,y1,dx,dy=0,f=3):
    a=im(n);p=a[y0+dy:y1+dy,x0+dx:x1+dx].copy();w=np.zeros(p.shape[:2],np.float32);w[f:-f,f:-f]=1;w=cv2.GaussianBlur(w,(0,0),f*.6)[...,None];a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-w)+p*w
# Turin en 1774 : la haute coupole du XIXe siècle
copie('gaB',330,600,385,712,-87);copie('gaB',1086,600,1136,726,-86)
# Lyon en 1790 : la basilique du XIXe siècle
for x,y0,y1 in((540,586,664),(1308,586,664)):
    a=im('gaA');w=112;p=a[y0:y1,x:x+w].copy();q=a[y0-14:y1-14,x-118:x-118+w];bas=lambda v:cv2.GaussianBlur(v,(0,0),9)
    m=np.zeros(p.shape[:2],np.uint8);m[3:-3,3:-3]=1;low=cv2.inpaint(cv2.GaussianBlur(p,(0,0),2).astype(np.uint8),m,9,cv2.INPAINT_TELEA).astype(np.float32)
    f=cv2.GaussianBlur(m.astype(np.float32),(0,0),3)[...,None];a[y0:y1,x:x+w]=np.clip(p*(1-f)+(bas(low)+(q-bas(q))*.8)*f,0,255)
for n,a in I.items():cv2.imwrite(str(D/f'{n}.jpg'),a.astype(np.uint8),[1,90])
