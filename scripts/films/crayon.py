"""Finition au crayon : trait hachuré suivant les formes, grain, tremblé d'un dessin à l'autre, bords laissés en papier.
usage: crayon.py in.mp4 out.mp4 [--still t out.png]"""
import sys,subprocess,numpy as np,cv2
from multiprocessing import Pool
W,H,FPS=1280,720,12
cv2.setNumThreads(1)
PAPER=np.array([214,232,240],np.float32)/255  # BGR
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def noise(seed,s,sh=None):
    r=np.random.default_rng(seed); n=r.random((int(H/s)+2,int(W/s)+2),dtype=np.float32)
    return cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC)
K=6
SG,WB=5,4
GR=[noise(100+i,1.7) for i in range(K)]
LO=[(noise(200+i,70)-.5,noise(300+i,70)-.5) for i in range(K)]
HU=[noise(400+i,5) for i in range(K)]
ANG=(noise(7,260)-.5)*1.3
VN=noise(9,45)*.6+noise(10,14)*.4
def lic(img,vx,vy,n,step):
    acc=img.copy();c=1
    for s in (1,-1):
        px,py=xx.copy(),yy.copy()
        for k in range(n):
            ix=np.clip(px,0,W-1).astype(np.int32);iy=np.clip(py,0,H-1).astype(np.int32)
            px=px+s*step*vx[iy,ix];py=py+s*step*vy[iy,ix]
            acc+=cv2.remap(img,px,py,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);c+=1
    return acc/c
def norm(t):
    m=cv2.blur(t,(61,61));s=np.sqrt(cv2.blur((t-m)**2,(61,61)))+1e-4
    return np.clip((t-m)/s,-2.5,2.5)
def frame(a,soft=True):
    f,i=a
    b=i//2%K
    dx,dy=LO[b]
    im=cv2.remap(f,xx+dx*WB,yy+dy*WB,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)/255
    g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(0,0),1.6)
    gx=cv2.Sobel(g,5,1,0);gy=cv2.Sobel(g,5,0,1)
    a11=cv2.GaussianBlur(gx*gx,(0,0),SG);a22=cv2.GaussianBlur(gy*gy,(0,0),SG);a12=cv2.GaussianBlur(gx*gy,(0,0),SG)
    co=np.sqrt((a11-a22)**2+4*a12**2)
    th=.5*np.arctan2(2*a12,a11-a22)+np.pi/2
    # champ: suit la forme si elle est nette, sinon hachure oblique
    w=np.clip(co/(np.percentile(co,85)+1e-6),0,1)
    base=-1.05+ANG
    c2=w*np.cos(2*th)+(1-w)*np.cos(2*base);s2=w*np.sin(2*th)+(1-w)*np.sin(2*base)
    c2=cv2.GaussianBlur(c2,(0,0),3);s2=cv2.GaussianBlur(s2,(0,0),3)
    t=.5*np.arctan2(s2,c2);vx,vy=np.cos(t),np.sin(t)
    col=.62*lic(im,vx,vy,4,1.3)+.38*im
    n1=norm(lic(GR[b],vx,vy,11,1.5))
    v2=np.cos(t+.55),np.sin(t+.55)
    n2=norm(lic(GR[(b+3)%K],v2[0],v2[1],8,1.5))
    hu=norm(lic(HU[b],vx,vy,9,1.6))
    L=cv2.cvtColor(col,cv2.COLOR_BGR2GRAY)
    # couleur rompue: chaque trait penche vers le chaud ou le froid
    sat=1.0
    col=L[...,None]+(col-L[...,None])*sat
    col=col+hu[...,None]*np.array([-.030,.002,.032],np.float32)
    dark=1-L
    cov=np.clip(.30+dark*.95+n1*(.21)+n2*.10*np.clip(dark*1.6,0,1),0,1)
    ink=np.clip(col*(.86)-.02+n1[...,None]*-.035,0,1)
    out=PAPER*(1-cov[...,None])+ink*cov[...,None]
    # brume
    out=out*.87+PAPER*.13
    # bords inachevés
    d=np.minimum(np.minimum(xx,W-xx)/W*1.25,np.minimum(yy,H-yy)/H)
    m=np.clip((d-.012-(VN-.5)*.16)/.10+n1*.16,0,1);m=m*m*(3-2*m)
    out=PAPER*(1-m[...,None])+out*m[...,None]
    out+=(GR[(b+1)%K][...,None]-.5)*.035
    return (np.clip(out,0,1)*255).astype(np.uint8)
def read(p,ss=None,n=None):
    c=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss is not None else [])+['-i',p,'-vf',f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}']+(['-frames:v',str(n)] if n else [])+['-f','rawvideo','-pix_fmt','bgr24','-']
    q=subprocess.Popen(c,stdout=subprocess.PIPE);i=0
    while True:
        r=q.stdout.read(W*H*3)
        if len(r)<W*H*3:break
        yield np.frombuffer(r,np.uint8).reshape(H,W,3),i;i+=1
if __name__=='__main__':
    if '--still' in sys.argv:
        cv2.imwrite(sys.argv[4],frame(next(read(sys.argv[1],float(sys.argv[3]),1))));sys.exit()
    o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
    with Pool(4) as p:
        for r in p.imap(frame,read(sys.argv[1]),chunksize=2):o.stdin.write(r.tobytes())
    o.stdin.close();o.wait()
