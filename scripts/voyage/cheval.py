import sys;sys.path.insert(0,'pl')
import numpy as np,json
from skimage.measure import marching_cubes
h=.028
X,Y,Z=np.mgrid[-.46:.46:h,-.02:2.12:h,-1.25:1.72:h];P=np.stack([X,Y,Z],-1)
def cap(a,b,ra,rb,sx=1.):
    a=np.array(a,float);b=np.array(b,float);Q=P.copy();d=b-a;t=np.clip(((Q-a)@d)/(d@d),0,1);c=a+t[...,None]*d;v=Q-c;v[...,0]/=sx
    return np.sqrt((v**2).sum(-1))-(ra+(rb-ra)*t)
def su(a,b,k):
    x=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*x-k*x*(1-x)
B=[('corps',-1,(0,1.2,0)),('cou',0,(0,1.30,.56)),('tete',1,(0,1.74,1.03)),('queue',0,(0,1.38,-.80))]
S=[('corps',[((0,1.17,.42),(0,1.15,0),.335,.335,.86),((0,1.15,0),(0,1.22,-.46),.335,.325,.88),((0,1.30,.38),(0,1.36,.2),.19,.13,.8),((0,1.36,-.4),(0,1.38,-.6),.19,.15,.9),((0,1.06,.62),(0,1.2,.66),.19,.18,.95)]),
('cou',[((0,1.25,.56),(0,1.50,.82),.255,.185,.62),((0,1.50,.82),(0,1.72,1.0),.185,.125,.66)]),
('tete',[((0,1.74,1.04),(0,1.53,1.25),.112,.092,.74),((0,1.53,1.25),(0,1.36,1.40),.088,.068,.78),((0,1.62,1.06),(0,1.55,1.14),.118,.095,.62),((0,1.355,1.40),(0,1.335,1.42),.072,.066,.85),((.05,1.82,1.01),(.066,1.95,1.04),.034,.008,1),((-.05,1.82,1.01),(-.066,1.95,1.04),.034,.008,1)])]
for s,x in(('G',1),('D',-1)):
    B+=[('av1'+s,0,(x*.14,1.12,.50)),('av2'+s,'av1'+s,(x*.15,.86,.42)),('av3'+s,'av2'+s,(x*.15,.50,.46)),('ar1'+s,0,(x*.12,1.24,-.50)),('ar2'+s,'ar1'+s,(x*.16,.90,-.40)),('ar3'+s,'ar2'+s,(x*.15,.58,-.70))]
    S+=[('av1'+s,[((x*.13,1.2,.52),(x*.155,.88,.43),.15,.088,.8)]),('av2'+s,[((x*.155,.88,.43),(x*.15,.52,.46),.082,.05,1)]),('av3'+s,[((x*.15,.52,.465),(x*.15,.2,.455),.049,.034,1),((x*.15,.2,.455),(x*.15,.1,.50),.042,.045,1),((x*.15,.075,.505),(x*.15,.035,.52),.055,.066,1)]),
    ('ar1'+s,[((x*.12,1.22,-.50),(x*.165,.93,-.42),.215,.125,.72)]),('ar2'+s,[((x*.165,.93,-.42),(x*.15,.60,-.68),.12,.056,.85)]),('ar3'+s,[((x*.15,.60,-.69),(x*.15,.22,-.665),.054,.036,1),((x*.15,.22,-.665),(x*.15,.1,-.62),.043,.046,1),((x*.15,.075,-.61),(x*.15,.035,-.595),.056,.066,1)])]
nm=[b[0] for b in B];D={}
for b,l in S:
    d=None
    for a,c,r1,r2,sx in l:
        e=cap(a,c,r1,r2,sx);d=e if d is None else su(e,d,.06)
    D[b]=d
f=D['corps']
f=su(D['cou'],f,.14);f=su(D['tete'],f,.07)
for s in 'GD':
    a=su(su(D['av1'+s],D['av2'+s],.05),D['av3'+s],.03);r=su(su(D['ar1'+s],D['ar2'+s],.06),D['ar3'+s],.03);f=su(a,f,.08);f=su(r,f,.09)
crin=np.minimum(cap((0,1.47,.52),(0,1.82,.93),.085,.06,.42),cap((0,1.85,1.0),(0,1.69,1.19),.038,.022,.7))
crin=np.maximum(crin,-0*crin)
queue=su(su(cap((0,1.38,-.78),(0,1.24,-.94),.045,.07),cap((0,1.24,-.94),(0,.82,-1.0),.075,.085),.05),cap((0,.82,-1.0),(0,.5,-.97),.085,.02),.05)
def mesh(f,part):
    v,t,n,_=marching_cubes(f,0,spacing=(h,)*3);v+=[-.46,-.02,-1.25];return v,t,n
out=[];off=0;V=[];F=[];C=[];W=[]
from scipy.ndimage import map_coordinates as mc
def samp(d,v):return mc(d,((v-[-.46,-.02,-1.25])/h).T,order=1,mode='nearest')
for part,g in((0,f),(1,crin),(2,queue)):
    v,t,n=mesh(g,part);F.append(t+off);off+=len(v);V.append(v);C+=[part]*len(v)
    w=np.zeros((len(v),len(nm)))
    if part==1:
        k=np.clip((v[:,1]-1.70)/.12,0,1);w[:,1]=1-k;w[:,2]=k
    elif part==2:w[:,3]=1
    else:
        for i,b in enumerate(nm):
            if b in D:w[:,i]=np.exp(-np.maximum(samp(D[b],v),-.02)/.028)
        side=v[:,0];
        for i,b in enumerate(nm):
            if b.endswith('G'):w[:,i]*=(side>-.01)
            if b.endswith('D'):w[:,i]*=(side<.01)
    W.append(w)
V=np.concatenate(V);F=np.concatenate(F);W=np.concatenate(W);o=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,o,1);w/=w.sum(1,keepdims=True)+1e-9;wi=np.round(w*255);wi[:,0]+=255-wi.sum(1)
b=bytearray();ix={}
for k,a in(('v',np.round(V*10000).astype(np.int16)),('f',F.astype(np.uint16)),('p',np.array(C,np.uint8)),('si',o.astype(np.uint8)),('sw',wi.astype(np.uint8))):
    while len(b)%4:b.append(0)
    ix[k]={'o':len(b),'n':int(a.size),'t':str(a.dtype)};b+=a.tobytes()
json.dump({'bones':[[x[0],(nm.index(x[1]) if isinstance(x[1],str) else x[1]),x[2]] for x in B],'buf':ix},open('site/voyage/cheval.json','w'));open('site/voyage/cheval.bin','wb').write(b);print(len(V),len(F),len(b))
