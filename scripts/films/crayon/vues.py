"""Cases tirées des scènes de la frise (assets/frise/*-1280.webp) et de la planche heA, pour les films de l'Histoire.
Une vue = scène, bord gauche, largeur, haut (en pixels du dessin 1280 x 720), écrite dans p/NOM.png."""
import cv2,numpy as np,pathlib,subprocess,tempfile
ICI=pathlib.Path(__file__).resolve().parent;R=ICI
while not (R/'assets/frise').exists() and R!=R.parent:R=R.parent
if not (R/'assets/frise').exists():R=pathlib.Path('/home/user/maison-de-pingon')
P=np.array([178,197,215],np.float32)
VUES={ # nom:(scène,x0,largeur,y0)
'si1':('aranc-1424',500,780,140),'si2':('turin-1577',0,700,140),'si3':('voltaire-1761',210,720,115),'si4':('noces-1789',215,720,105),'si5':('aujourdhui',-60,1400,-60),
'hn1':('aix-1225',0,700,160),'hn2':('aix-1225',790,490,190),'hn3':('chieri-1295',60,720,100),
'cm0':('germi-1337',0,720,90),'cm1':('germi-1337',400,720,100),'cm2':('chancelier',0,700,105),'cm3':('aranc-1424',0,720,120),
'te1':('aranc-1437',0,720,165),'te2':('aranc-1437',640,640,195),'te3':('chambery-1467',0,720,150),'te4':('chambery-1467',560,720,145),
'rh0':('rhodes-1463',60,720,100),'rh1':('pavie-1525',700,580,140),'rh2':('la-motte-1549',0,720,150),'rh3':('voltaire-1761',0,700,110)}
def lire(k):
    q=pathlib.Path(tempfile.gettempdir())/f'vue_{k}.png'
    if not q.exists():subprocess.run(['ffmpeg','-v','error','-y','-i',str(R/f'assets/frise/{k}-1280.webp'),str(q)],check=True)
    return cv2.imread(str(q)).astype(np.float32)
def bruit(s,g):
    n=cv2.GaussianBlur(np.random.RandomState(s).normal(0,1,(512,768)).astype(np.float32),(0,0),g);return n/n.std()
def vue(n,k,x0,w,y0):
    im=lire(k);h=round(w*2/3);c=np.full((h,w,3),P,np.float32);o,e=max(0,-y0),max(0,-x0);a=im[max(0,y0):y0+h,max(0,x0):x0+w];c[o:o+a.shape[0],e:e+a.shape[1]]=a
    p=cv2.resize(c,(768,512),interpolation=cv2.INTER_CUBIC if w<768 else cv2.INTER_AREA)
    X,Y=np.meshgrid(np.arange(768,dtype=np.float32),np.arange(512,dtype=np.float32));s=sum(map(ord,n))
    d=np.minimum(np.minimum(X,767-X)*.62,np.minimum(Y,511-Y))+bruit(s,18)*7+bruit(s+1,1)*1.2  # bord irrégulier, comme un crayon qui s'arrête
    u=np.clip((d-8)/52,0,1);u=(u*u*(3-2*u))[...,None];return P+(p-P)*u
pathlib.Path('p').mkdir(exist_ok=True)
for n,v in VUES.items():cv2.imwrite(f'p/{n}.png',np.clip(vue(n,*v),0,255).astype(np.uint8))
# planche heA : la bannière reçoit la fasce d'or de la maison
src=(ICI/'prep.py').read_text();exec(src[src.index('def norm'):src.index('for n in')])
s=cv2.imread(str(ICI/'planches/heA.jpg')).astype(np.float32)
for ox in(0,762):
    x0,x1,y0,y1=652+ox,704+ox,588,742;a=s[y0:y1,x0:x1];lab=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_BGR2LAB).astype(int)
    m=(lab[...,2]>118).astype(np.uint8);m[:,:7]=0;m[:,-7:]=0;m=cv2.dilate(m,np.ones((5,5)));t=np.broadcast_to(np.array([98,72,58],np.float32),a.shape)
    g=np.random.RandomState(4).normal(0,1,m.shape).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),.9);g=(g/g.std()*5)[...,None];w=cv2.GaussianBlur(m.astype(np.float32),(0,0),1)[...,None];b=a*(1-w)+(t+g)*w
    f=np.zeros(m.shape,np.float32);cv2.fillPoly(f,[np.array([[4,52],[x1-x0-5,58],[x1-x0-5,82],[4,76]],np.int32)],1);f=cv2.GaussianBlur(f,(0,0),1)[...,None]*.85
    s[y0:y1,x0:x1]=np.clip(b*(1-f)+(np.array([78,140,172],np.float32)+g*1.3)*f,0,255)
s=s.astype(np.uint8);q=[norm(s[y:y+512,x:x+768]) for y in(0,512) for x in(0,768)]
for a,b in((0,1),(2,3)):q[b],i=align(q[b],q[a]);print(b,i)
for i in range(4):cv2.imwrite(f'p/he{i}.png',q[i])
