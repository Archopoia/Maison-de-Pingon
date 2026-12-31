import cv2,numpy as np,subprocess,sys,math
cv2.setNumThreads(1)
W,H,FPS=1280,720,24;pw,ph=768,512
P=np.array([178,197,215],np.float32)
eng_crf='27'
BL=255/P*1.012
cl=lambda x,a=0.,b=1.:min(b,max(a,x))
def st(a,b,x):x=cl((x-a)/(b-a));return x*x*(3-2*x)
rs=np.random.RandomState(7)
def blurn(h,w,s,seed):
    n=np.random.RandomState(seed).randn(h,w).astype(np.float32);e=int(s*3)+1;n=cv2.GaussianBlur(np.pad(n,e,mode='wrap'),(0,0),s)[e:-e,e:-e].copy();n-=n.min();return n/n.max()
def lin(h,w,L,seed):
    n=np.random.RandomState(seed).randn(h,w).astype(np.float32);k=np.zeros((L,L),np.float32);cv2.line(k,(1,L-2),(L-2,1),1,1,cv2.LINE_AA);n=cv2.filter2D(n,-1,k/k.sum());return n/n.std()
F4=lambda a:np.asarray(a,np.float32)
RM=lambda i,x,y,f,**k:cv2.remap(F4(i),F4(x),F4(y),f,**k)
YY,XX=np.mgrid[0:ph,0:pw].astype(np.float32)
Z=np.clip(.5+.17*lin(ph,pw,31,1)*.8,0,1)*.45+blurn(ph,pw,60,2)*.55;Z=(Z-Z.min())/(Z.max()-Z.min())
EDGE=np.clip(np.minimum(np.minimum(XX,pw-1-XX),np.minimum(YY,ph-1-YY))/22-.15,0,1)[...,None]
GR=lin(1024,1536,13,3)*.5+np.random.RandomState(4).randn(1024,1536).astype(np.float32)*.35
MIST=[blurn(ph,pw,s,q) for s,q in((55,5),(28,6))]
B1,B2=[(blurn(ph,pw,9,q)-.5)*2 for q in(11,12)]
smooth=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
_c={}
def panel(n):
    if n not in _c:_c[n]=cv2.imread(f'p/{n}.png').astype(np.float32)
    return _c[n]
def paperalpha(im):
    d=np.abs(cv2.GaussianBlur(im,(0,0),.7)-P).max(2);m=(d>13).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5)))
    n,l,s,_=cv2.connectedComponentsWithStats(m);k=np.isin(l,[i for i in range(1,n) if s[i,4]>400]).astype(np.uint8)
    return cv2.GaussianBlur(k.astype(np.float32),(0,0),.8)
def crop(rgba):
    y,x=np.where(rgba[...,3]>.1);return rgba[y.min():y.max()+1,x.min():x.max()+1]
def sprites():
    if 's' in _c:return _c['s']
    S={};s=cv2.imread('sp.png',-1).astype(np.float32);s[...,3]/=255
    for n,(y,x) in dict(galley=(0,0),feather=(0,768),sheet=(512,0),bee=(512,768)).items():
        S[n]=[crop(s[y:y+512,x:x+768])]
    w=cv2.imread('wk.png',-1);m=(w[512:,:,3]>60).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5)));n,l,q,c=cv2.connectedComponentsWithStats(m)
    ids=sorted(sorted(range(1,n),key=lambda i:-q[i,4])[:4],key=lambda i:c[i,0]);R=[]
    for i in ids:
        f=w[512:].astype(np.float32).copy();f[...,3]=f[...,3]/255*cv2.dilate((l==i).astype(np.uint8),np.ones((3,3)));cx,cy=q[i,0]+q[i,2]/2,q[i,1]+q[i,3]/2
        # cadre commun, calé sur le chapeau
        T=np.float32([[1,0,230-cx],[0,1,20-q[i,1]]]);R.append(cv2.warpAffine(f,T,(460,360)))
    S['rider']=R
    t=panel('tu2');S['duo']=[crop(np.dstack([t,paperalpha(t)]))]
    b=panel('pyB1');b=np.dstack([b,paperalpha(b)]);b[395:,:,3]=0
    F=[]
    for a in range(6):
        c=b.copy();cx,cy,r=315.,340.,43;M=cv2.getRotationMatrix2D((cx,cy),-a*7.5,1);q=cv2.warpAffine(b,M,(pw,ph));k=((XX-cx)**2+(YY-cy)**2<r*r);c[k]=q[k];F.append(c)
    y,x=np.where(b[...,3]>.1);S['boat']=[c[y.min():y.max()+1,x.min():x.max()+1] for c in F]
    # versions réduites pour un tracé net à petite taille
    _c['s']={k:[v]+[[cv2.resize(i,None,fx=.5**j,fy=.5**j,interpolation=cv2.INTER_AREA) for i in v] for j in(1,2,3,4)] for k,v in S.items()};return _c['s']
def put(scr,spr,x,y,w,ang=0,al=1,sx=1,frame=0,anchor=(.5,.5)):
    """x,y en pixels écran, w largeur écran"""
    L=sprites()[spr];f=L[0][int(frame)%len(L[0])];j=0;k=w/f.shape[1]
    while j<4 and k<.6:j+=1;k*=2
    f=L[j][int(frame)%len(L[0])];h0,w0=f.shape[:2];k=w/w0;c,s=math.cos(ang)*k,math.sin(ang)*k
    A=np.float32([[c*sx,-s,0],[s*sx,c,0]]);A[:,2]=[x,y]-A[:,:2]@[w0*anchor[0],h0*anchor[1]]
    q=(A[:,:2]@np.array([[0,w0,w0,0],[0,0,h0,h0]])).T+A[:,2];x0,y0=np.floor(q.min(0)).astype(int)-1;x1,y1=np.ceil(q.max(0)).astype(int)+2
    x0,y0,x1,y1=max(x0,0),max(y0,0),min(x1,W),min(y1,H)
    if x1<=x0 or y1<=y0 or al<=0:return
    A[:,2]-=[x0,y0];g=f.copy();g[...,:3]*=g[...,3:];g=cv2.warpAffine(g,A,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);r=scr[y0:y1,x0:x1];r*=1-g[...,3:]*al;r+=g[...,:3]*al
def flow(a,b):
    g=lambda x:cv2.GaussianBlur(cv2.cvtColor(x.astype(np.uint8),cv2.COLOR_BGR2GRAY),(0,0),1.5)
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);d.setFinestScale(1)
    f=d.calc(g(a),g(b),None);return cv2.GaussianBlur(f,(0,0),5)
def diffmask(a,b,thr=26,grow=9):
    d=cv2.GaussianBlur(np.abs(a-b).max(2),(0,0),2.5);m=(d>thr).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5)));m=cv2.dilate(m,np.ones((grow,grow)));return cv2.GaussianBlur(m.astype(np.float32),(0,0),6)
class Pose:
    def __init__(s,a,b=None,mode='flow',keys=((3,1),),dur=.95,box=None,dir=(0,1),thr=26,grow=9,gc=0):
        s.a=panel(a);s.b=panel(b) if b else None;s.mode=mode;s.keys=keys;s.dur=dur;s.dir=dir
        if b and mode=='flow':
            s.m=diffmask(s.a,s.b,thr,grow);s.fa,s.fb=flow(s.a,s.b)*s.m[...,None],flow(s.b,s.a)*s.m[...,None];s.B=s.a*(1-s.m[...,None])+s.b*s.m[...,None]
        elif mode=='walk':
            fig=[]
            for im,o,(x0,y0,x1,y1) in((s.a,s.b,box[0]),(s.b,s.a,box[1])):
                d=cv2.GaussianBlur(np.abs(im-o).max(2),(0,0),1.2);m=np.zeros((ph,pw),np.uint8);m[y0:y1,x0:x1]=d[y0:y1,x0:x1]>thr
                if gc:
                    e=14;c=cv2.convertScaleAbs(im)[y0-e:y1+e,x0-e:x1+e];z=3;c=cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC);g=np.zeros(c.shape[:2],np.uint8)
                    cv2.grabCut(c,g,(e*z,e*z,(x1-x0)*z,(y1-y0)*z),np.zeros((1,65)),np.zeros((1,65)),7,cv2.GC_INIT_WITH_RECT);g=((g==1)|(g==3)).astype(np.uint8)*255
                    m[:]=0;m[y0-e:y1+e,x0-e:x1+e]=cv2.resize(g,None,fx=1/z,fy=1/z,interpolation=cv2.INTER_AREA)>110
                m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3) if gc else (19,19)));n,l,q,_=cv2.connectedComponentsWithStats(m);m=np.isin(l,[i for i in range(1,n) if q[i,4]>.12*max(q[1:,4])]).astype(np.uint8)
                yy,xx=np.where(m);fig.append((m,(xx.min(),yy.min(),xx.max()+1,yy.max()+1)))
            soft=lambda m,g:cv2.GaussianBlur(cv2.dilate(m,np.ones((g,g))).astype(np.float32),(0,0),4)[...,None]
            ka,kb=soft(fig[0][0],25),soft(fig[1][0],25);s.pa=s.a*(1-ka)+s.b*ka;s.pb=s.b*(1-kb)+s.a*kb
            s.fig=[(np.dstack([i,cv2.GaussianBlur(m.astype(np.float32),(0,0),1.1 if gc else 3)]),b) for i,(m,b) in zip((s.a,s.b),fig)]
    def q(s,t):
        v=0.
        for a,b in s.keys:v=v+(b-v)*st(a,a+s.dur,t)
        return v
    def at(s,t):
        t12=math.floor(t*12)/12;q=s.q(t12 if s.mode=='flow' else t)
        if s.b is None or (q<=0 and s.mode!='walk'):return s.a
        if s.mode=='flow':
            if q>=1:return s.B
            r=lambda i,f,k:RM(i,XX-f[...,0]*k,YY-f[...,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);w=st(.25,.75,q)
            return r(s.a,s.fa,q)*(1-w)+r(s.B,s.fb,1-q)*w
        if s.mode=='fade':
            w=np.clip(q*2.2-Z*1.2,0,1)[...,None];return s.a*(1-w)+s.b*w
        if s.mode=='wipe':
            g=(XX/pw*s.dir[0]+YY/ph*s.dir[1]);g=(g-g.min())/(g.max()-g.min())*.8+Z*.2;w=smooth(q*1.24-g,0,.22)[...,None];return s.a*(1-w)+s.b*w
        if s.mode=='walk':
            o=s.pa*(1-q)+s.pb*q;(A,a),(B,b)=s.fig;hk=lambda c:c[3]-c[1]
            cx=((a[0]+a[2])*(1-q)+(b[0]+b[2])*q)/2;by=a[3]*(1-q)+b[3]*q;h=math.exp(math.log(hk(a))*(1-q)+math.log(hk(b))*q)
            mv=0<q<1;bob=abs(math.sin(t*6.5))*h*.022*mv
            f0,f1=(.88,.97) if hk(b)<.6*hk(a) else (.42,.58)
            for F,c,w in((A,a,1-st(f0,f1,q)),(B,b,st(f0,f1,q))):
                if w<=0:continue
                k=h/hk(c);M=np.float32([[k,math.sin(t*6.5)*.02*mv,cx-k*(c[0]+c[2])/2],[0,k,by-bob-k*c[3]]]);f=F.copy();f[...,:3]*=f[...,3:]
                g=cv2.warpAffine(f,M,(pw,ph),flags=cv2.INTER_LINEAR);o=o*(1-g[...,3:]*w)+g[...,:3]*w
            return o
class Scene:
    def __init__(s,pose,dur=7,go='R',fx=(),over=None,cam=((.5,.335,1.0),(.5,.33,1.13)),mist=.3,at=None):
        s.pose=pose;s.dur=dur;s.go=go;s.fx=fx;s.over=over;s.cam=cam;s.mist=mist;s.pt=at
def film(name,scenes,check=None,out=None):
    TR=1.8;t0=0;o=(0,0,1.)
    for i,s in enumerate(scenes):
        s.t0=t0;s.t1=t0+s.dur;t0=s.t1
        if i:
            p=scenes[i-1];ox,oy,k=p.w
            s.w={'R':(ox+.96*k,oy+(.10 if i%2 else -.10)*k,k),'D':(ox+.12*k,oy+.66*k,k),'U':(ox+.12*k,oy-.66*k,k)}.get(s.go)
            if s.go=='Z':x,y,z=p.pt;s.w=(ox+(x-.5*z)*k,oy+(y-.335*z)*k,k*z)
        else:s.w=o
    T=t0+1.2;n=int(T*FPS)
    def drift(s,t):
        u=(t-s.t0)/s.dur;u=cl(u,-.3,1.3);(x0,y0,z0),(x1,y1,z1)=s.cam;z=math.exp(math.log(z0)*(1-u)+math.log(z1)*u)*1.06/s.w[2];return s.w[0]+(x0+(x1-x0)*u)*s.w[2],s.w[1]+(y0+(y1-y0)*u)*s.w[2],z
    def cam(t):
        i=next((i for i,s in enumerate(scenes) if t<s.t1+TR/2),len(scenes)-1);c=drift(scenes[i],t)
        if i+1<len(scenes) and t>scenes[i].t1-TR/2:
            d=drift(scenes[i+1],t);w=(t-scenes[i].t1+TR/2)/TR;w=w*w*w*(w*(6*w-15)+10);z=math.exp(math.log(c[2])*(1-w)+math.log(d[2])*w)
            k=(1/c[2]-1/z)/(1/c[2]-1/d[2]) if abs(math.log(d[2]/c[2]))>.3 else w;return c[0]+(d[0]-c[0])*k,c[1]+(d[1]-c[1])*k,z
        return c
    def frame(t):
        x,y,z=cam(t);scr=np.ones((H,W,3),np.float32);scr=scr;sc=W*z;tb=math.floor(t*8)
        x+=math.sin(t*.7)*.0016/z;y+=math.cos(t*.9)*.0016/z
        for i,s in enumerate(scenes):
            din=(s.t0-.75,s.t0+1.7) if i else (.1,2.7);k=st(*din,t);nx=scenes[i+1] if i+1<len(scenes) else None;op=1.
            if nx and nx.go=='Z':op=1-st(s.t1-.55,s.t1+.35,t)
            elif nx:k*=1-st(s.t1-.1,s.t1+1.0,t)
            if s.go=='Z':op*=st(s.t0-.5,s.t0+.3,t);k=st(s.t0-1.6,s.t0+.9,t)
            if op<=0:continue
            if k<=0:continue
            lt=t-s.t0;im=s.pose.at(lt)
            for f in s.fx:im=f(im,lt)
            im=P+(im-P)*EDGE
            j=np.random.RandomState(tb%6);bx,by=np.roll(B1,j.randint(0,200,2),(0,1)),np.roll(B2,j.randint(0,200,2),(0,1))
            sy=np.sin(t*1.3+YY*.018)*.55;im=RM(im,XX+bx*.75+sy,YY+by*.75,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            if s.mist:
                m=np.roll(MIST[0],int(t*9),1)*.6+np.roll(MIST[1],-int(t*6),1)*.4;m=smooth(m,.5,.78)*s.mist;im=im+((P+14)-im)*m[...,None]
            r=im/P
            if k<.999:
                l=r.mean(2);lo,hi=np.percentile(l[60:450,60:700],(2,70));g=smooth(k*2.15-Z,-.12,.12);b=smooth(k*2.15-.8-Z,-.2,.2);e=smooth(-l,-min(hi,.93),-lo)*.52*g
                r=(1-e[...,None]*np.array([.92,.97,1.],np.float32))*(1-b[...,None])+r*b[...,None]
            if op<1:r=1+(r-1)*op
            q=sc*s.w[2]/pw;M=np.float32([[q,0,(s.w[0]-x)*sc+W/2],[0,q,(s.w[1]-y)*sc+H/2]])
            if M[0,2]>W or M[0,2]+q*pw<0:continue
            lay=cv2.warpAffine(F4(r),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(1,1,1))
            s.ks=st(.55,1,k);s.M=M;scr*=lay
        b=cv2.GaussianBlur(scr,(0,0),1.6);scr=np.clip(scr+(scr-b)*.55,0,1.35)
        # grain de crayon posé sur le dessin, plus discret sur le papier nu
        q=sc/pw*scenes[0].w[2];gx,gy=int((x*900)%1536),int((y*900)%1024);j=np.random.RandomState(tb%4+50).randint(0,60,2)
        g=np.roll(GR,(-(gy+j[0])%1024,-(gx+j[1])%1536),(0,1))[:H,:W];ink=np.clip(1-scr.mean(2),0,.5);scr=F4(scr*(1+g*(.012+.075*ink))[...,None]*P)
        for s in scenes:
            if s.over and getattr(s,'M',None) is not None:
                k=st(s.t0-.5,s.t0+1.4,t)*(1-st(s.t1-.5,s.t1+.4,t)) if s is not scenes[-1] else st(s.t0-.5,s.t0+1.4,t)
                if k>0 and s.t0-1<t<s.t1+1:
                    M=s.M;s.over(lambda sp,X,Y,w,**a:put(scr,sp,M[0,0]*X*pw+M[0,2],M[0,0]*Y*pw+M[1,2],w*pw*M[0,0],**{**a,'al':a.get('al',1)*k}),t-s.t0,(scr,M,k))
        f=st(T-1.7,T-.15,t);
        if f>0:scr+= (P-scr)*f
        return np.clip(scr*BL,0,255).astype(np.uint8)  # papier rendu blanc : la page le teinte (mix-blend-mode)
    if check is not None:return [frame(t) for t in check]
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'../w/{name}.wav','-t',f'{n/FPS:.3f}','-af',f'afade=t=out:st={T-2:.2f}:d=2','-c:v','libx264','-threads','1','-preset','medium','-crf',eng_crf,'-tune','animation','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart',out or f'o/{name}.mp4'],stdin=subprocess.PIPE)
    for i in range(n):ff.stdin.write(frame(i/FPS).tobytes())
    ff.stdin.close();ff.wait();return T
# --- effets dans le dessin
def glow(x,y,r,a=.16,sp=9):
    g=np.exp(-(((XX/pw-x)**2+(YY/pw-y)**2)/(2*r*r)))[...,None]
    return lambda im,t:np.clip(im*(1+g*(a*.4+a*(math.sin(t*sp)*.5+math.sin(t*sp*1.7+1)*.35+math.sin(t*2.3)*.3))*np.array([.75,.95,1.1],np.float32)),0,255)
def water(y0,y1,a=2.4,x0=0,x1=1):
    m=np.clip((YY/pw-y0)*30,0,1)*np.clip((y1-YY/pw)*30,0,1)*np.clip((XX/pw-x0)*20,0,1)*np.clip((x1-XX/pw)*20,0,1)*(.4+(YY/pw-y0)/(y1-y0))
    return lambda im,t:RM(im,(XX+m*a*np.sin(YY*.33+t*2.6+np.sin(XX*.02)*2)).astype(np.float32),(YY+m*a*.45*np.sin(XX*.05+t*1.9)).astype(np.float32),cv2.INTER_LINEAR)
def wind(x,y,r,a=2.5,sp=3.2):
    g=np.exp(-(((XX/pw-x)**2+(YY/pw-y)**2)/(2*r*r)))
    return lambda im,t:RM(im,(XX+g*a*np.sin(t*sp+YY*.05+XX*.03)).astype(np.float32),(YY+g*a*.6*np.sin(t*sp*.9+XX*.06)).astype(np.float32),cv2.INTER_LINEAR)
def geste(x,y,r,deg=4,keys=((2,1),(4.2,0)),dy=.12,dur=.9):
    """Un geste : la zone ronde (x,y,r) tourne un peu autour d'un point placé dy plus bas (la nuque, le coude)."""
    d=np.sqrt((XX/pw-x)**2+(YY/pw-y)**2)/r;g=1-smooth(d,.95,1.9);cx,cy=x*pw,(y+dy)*pw
    def f(im,t):
        t=math.floor(t*12)/12;v=0.
        for a,b in keys:v=v+(b-v)*st(a,a+dur,t)
        if abs(v)<.01:return im
        a=-math.radians(deg*v)*g;c,s=np.cos(a),np.sin(a);X,Y=XX-cx,YY-cy
        return RM(im,cx+c*X-s*Y,cy+s*X+c*Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return f
def dots(scr,M,k,t,n,col,size,vx,vy,seed,box=(.05,.05,.95,.6),al=.8,ell=1.,sway=.02):
    r=np.random.RandomState(seed);X=r.rand(n,6);x0,y0,x1,y1=box;s=M[0,0]*pw
    ov=scr.copy()
    for a in X:
        z=.5+a[2];x=(a[0]+vx*t*z+math.sin(t*1.1*z+a[3]*6)*sway)%1;y=(a[1]+vy*t*z)%1;e=min(1,min(x,1-x,y,1-y)*7)
        if e<.25:continue
        px,py=(x0+x*(x1-x0))*s+M[0,2],(y0+y*(y1-y0))*s+M[1,2];rr=max(1,size*z*s)*(.6+.4*e);c=col[int(a[4]*len(col))]
        cv2.ellipse(ov,((px,py),(2*rr,2*rr*ell*(abs(math.sin(t*2*z+a[5]*6))*.7+.3 if ell<1 else 1)),(a[5]*360+t*60*z)%360),c,-1,cv2.LINE_AA)
    cv2.addWeighted(ov,al*k,scr,1-al*k,0,scr)
snow=lambda n=90,**o:lambda put,t,c:dots(*c,t,n,[(240,246,250),(186,186,176)],.0028,-.02,.09,3,**o)
petals=lambda n=40,col=((205,205,240),(225,225,250),(185,170,228)),**o:lambda put,t,c:dots(*c,t,n,list(col),.0058,.02,.07,5,ell=.6,**o)
leaves=lambda n=34,**o:petals(n,((60,120,205),(70,150,215),(55,85,170)),**o)
def bees(path,n=9,size=.034,r=.05,flap=True):
    X=np.random.RandomState(9).rand(n,5)
    def f(put,t,c):
        for i,a in enumerate(X):
            u=t*(.7+a[0]*.5)+a[1]*20;px,py,sz=path(t-a[4]*.9,a);x=px+math.sin(u*1.3)*r*(.5+a[2])+math.sin(u*3.1)*r*.18;y=py+math.cos(u*1.7)*r*.6*(.5+a[3])
            d=math.cos(u*1.3);put('bee',x,y,size*(.7+.6*a[2])*sz,ang=math.sin(u*2)*.25,sx=(1 if d>0 else -1)*1.,al=.95)
    return f
def many(*F):
    def f(p,t,c):
        for g in F:g(p,t,c)
    return f
def sheets(n,path,size=.06,seed=2):
    X=np.random.RandomState(seed).rand(n,6)
    def f(put,t,c):
        for a in X:
            p=path(t-a[0]*2.6,a)
            if p is None:continue
            x,y,z=p;put('sheet',x,y,size*(.6+.7*a[1])*z,ang=a[2]*6+t*(a[3]-.5)*2.4,sx=.35+.65*abs(math.sin(t*1.7*(.6+a[4])+a[5]*6)))
    return f
