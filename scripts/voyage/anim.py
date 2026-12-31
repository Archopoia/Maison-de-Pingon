import numpy as np,json,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
C='''marche 07_01
marche2 08_01
lent 16_34
boite 17_05
course 09_06
mainA 18_01
mainB 19_01
parleA 18_08
parleB 19_08
querelleA 18_10
querelleB 19_10
donneA 22_13
donneB 23_13
epauleA 22_04
epauleB 23_04
consoleA 22_03
consoleB 23_03
releveA 22_01
releveB 23_01
protegeA 22_10
protegeB 23_10
brasA 20_02
brasB 21_02
lienA 22_08
lienB 23_08
pasA 20_06
pasB 21_06
epee 02_08
epee2 02_07
creuse 79_04
coud 79_05
bois 79_01
scie 62_03
marteau 62_07
corde 62_21
assis 13_01
menton 14_30
debout 77_02
attend 40_10
regarde 77_01
ramasse 69_70
montre 13_26
mange 79_12
echelle 13_33
tour 69_16'''.split('\n')
def dl(l):
    n,f=l.split();p=f'bvh/{f}.bvh'
    if not os.path.exists(p):subprocess.run(['curl','-s','-f','-m','60','-o',p,f'https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/{int(f[:2]):03d}/{f}.bvh'])
    return n,p,os.path.exists(p)
with ThreadPoolExecutor(6) as ex:L=list(ex.map(dl,C))
print('manquent',[x for x in L if not x[2]])
def euler(ch,a):
    R=np.tile(np.eye(3),(len(a),1,1))
    for k,c in enumerate(ch):
        t=np.radians(a[:,k]);co,s=np.cos(t),np.sin(t);M=np.zeros((len(a),3,3));i='XYZ'.index(c[0]);j,l=(i+1)%3,(i+2)%3
        M[:,i,i]=1;M[:,j,j]=co;M[:,l,l]=co;M[:,l,j]=s;M[:,j,l]=-s;R=R@M
    return R
def load(p):
    N=[];st=[];off={};ch={};par={};L=open(p).read().split('\n');k=0;cur=None
    for k,l in enumerate(L):
        a=l.split()
        if not a:continue
        if a[0] in('ROOT','JOINT'):cur=a[1];par[cur]=st[-1] if st else None;N.append(cur)
        elif a[0]=='End':cur='E'+st[-1];par[cur]=st[-1];
        elif a[0]=='{':st.append(cur)
        elif a[0]=='}':st.pop()
        elif a[0]=='OFFSET':off[cur]=np.array([float(x) for x in a[1:4]])
        elif a[0]=='CHANNELS':ch[cur]=a[2:]
        elif a[0]=='Frame':break
    D=np.array([[float(x) for x in l.split()] for l in L[k+1:] if l.strip()])[1::8] # 120->15 i/s
    G={};c=0;pos=None
    for n in N:
        w=ch[n]
        if len(w)==6:pos=D[:,c:c+3];a=D[:,c+3:c+6];w=w[3:];c+=6
        else:a=D[:,c:c+3];c+=3
        R=euler(w,a);G[n]=R if par[n] is None else G[par[n]]@R
    return G,off,pos
J=json.load(open('w/corps.json'));b=J['bones'];nm=[x[0] for x in b];H=J['shapes']['homme'];jp=np.array(H['j'])
S={'hips':'Hips','spine':'Spine','chest':'Spine1','neck':'Neck1','head':'Head'}
for a,A in(('L','Left'),('R','Right')):S.update({'clav'+a:A+'Shoulder','arm'+a:A+'Arm','fore'+a:A+'ForeArm','hand'+a:A+'Hand','thigh'+a:A+'UpLeg','shin'+a:A+'Leg','foot'+a:A+'Foot'})
nxt={}
for a,A in(('L','Left'),('R','Right')):nxt.update({'arm'+a:('fore'+a,A+'ForeArm'),'fore'+a:('hand'+a,A+'Hand'),'hand'+a:('*hand'+a,A+'HandIndex1'),'thigh'+a:('shin'+a,A+'Leg'),'shin'+a:('foot'+a,A+'Foot'),'foot'+a:('*foot'+a,A+'ToeBase')})
def arc(u,v):
    u=u/np.linalg.norm(u);v=v/np.linalg.norm(v);w=np.cross(u,v);c=u@v;K=np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]);return np.eye(3)+K+K@K/(1+c)
def quat(R):
    n=len(R);q=np.zeros((n,4));t=np.stack([1+R[:,0,0]-R[:,1,1]-R[:,2,2],1-R[:,0,0]+R[:,1,1]-R[:,2,2],1-R[:,0,0]-R[:,1,1]+R[:,2,2],1+R[:,0,0]+R[:,1,1]+R[:,2,2]],1);m=t.argmax(1)
    for i in range(n):
        r=R[i];k=m[i]
        if k==3:v=[r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1],t[i,3]]
        elif k==0:v=[t[i,0],r[0,1]+r[1,0],r[0,2]+r[2,0],r[2,1]-r[1,2]]
        elif k==1:v=[r[0,1]+r[1,0],t[i,1],r[1,2]+r[2,1],r[0,2]-r[2,0]]
        else:v=[r[0,2]+r[2,0],r[1,2]+r[2,1],t[i,2],r[1,0]-r[0,1]]
        q[i]=np.array(v)/np.linalg.norm(v)
        if i and q[i]@q[i-1]<0:q[i]=-q[i]
    return q
legT=np.linalg.norm(jp[nm.index('shinL')]-jp[nm.index('thighL')])+np.linalg.norm(jp[nm.index('footL')]-jp[nm.index('shinL')])
U=0.0254/0.45
out=bytearray();idx={}
for n,p,ok in L:
    if not ok:continue
    G,off,pos=load(p);F=len(pos)
    if F>220:G={k:v[:220] for k,v in G.items()};pos=pos[:220];F=220
    T=[]
    for i,(k,pa) in enumerate(b):
        c=np.eye(3)
        if k in nxt:
            e,se=nxt[k];end=np.array(H['e'][e[1:]] if e[0]=='*' else jp[nm.index(e)]);c=arc(end-jp[i],off[se] if np.linalg.norm(off[se])>0 else off['Left'+'HandIndex1'])
        T.append(G[S[k]]@c)
    Q=np.stack([quat(T[i] if pa<0 else np.swapaxes(T[pa],1,2)@T[i]) for i,(k,pa) in enumerate(b)],1)
    legS=np.linalg.norm(off['LeftLeg'])+np.linalg.norm(off['LeftFoot'])
    r=np.stack([pos[:,0]*U,pos[:,1]*legT/legS,pos[:,2]*U],1)
    idx[n]={'o':len(out),'f':F};out+=np.round(Q*32767).astype(np.int16).tobytes()+np.round(r*2000).clip(-32767,32767).astype(np.int16).tobytes()
json.dump(idx,open('w/anim.json','w'));open('w/anim.bin','wb').write(out);print(len(out),{k:v['f'] for k,v in idx.items()})
