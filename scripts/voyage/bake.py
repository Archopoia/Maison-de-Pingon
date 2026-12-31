import json,re,numpy as np,collections
P='mh/'
vs=[];gr=collections.OrderedDict();g=None
for l in open(P+'base.obj'):
    if l[:2]=='v ':vs.append([float(x) for x in l.split()[1:4]])
    elif l[:2]=='g ':g=l[2:].strip()
    elif l[:2]=='f ':gr.setdefault(g,[]).append([int(x.split('/')[0])-1 for x in l.split()[1:]])
B=np.array(vs)
def T(n):
    o=np.zeros_like(B)
    for l in open(P+n+'.target'):
        if l[0]=='#' or not l.strip():continue
        a=l.split();o[int(a[0])]=[float(x) for x in a[1:4]]
    return o
def S(sx,ag):return B+T(f'caucasian-{sx}-{ag}')+T(f'universal-{sx}-{ag}-averagemuscle-averageweight')
shapes={'homme':S('male','young'),'femme':S('female','young'),'vieux':S('male','old'),'vieille':S('female','old'),'garcon':S('male','child'),'fille':S('female','child')}
sk=json.load(open(P+'default.mhskel'));W=json.load(open(P+'weights.mhw'))['weights']
J=sk['joints'];bones=sk['bones']
M=[('hips',None,'root'),('spine','hips','spine04'),('chest','spine','spine02'),('neck','chest','neck01'),('head','neck','head')]
for s in 'LR':M+=[('clav'+s,'chest','clavicle.'+s),('arm'+s,'clav'+s,'upperarm01.'+s),('fore'+s,'arm'+s,'lowerarm01.'+s),('hand'+s,'fore'+s,'wrist.'+s),('thigh'+s,'hips','upperleg01.'+s),('shin'+s,'thigh'+s,'lowerleg01.'+s),('foot'+s,'shin'+s,'foot.'+s)]
names=[m[0] for m in M];src={m[2]:i for i,m in enumerate(M)}
def tgt(b):
    while b not in src:
        b=bones[b]['parent']
        if b is None:return 0
    return src[b]
wm=np.zeros((len(B),len(M)))
for b,l in W.items():
    if b not in bones:continue
    t=tgt(b)
    for v,w in l:wm[v,t]+=w
joint=lambda sh,n:sh[J[n]].mean(0)
print({k:(len(v),len({i for f in v for i in f})) for k,v in gr.items() if not k.startswith('joint')})
for n,sh in shapes.items():print(n,'h',np.ptp(sh[sorted({i for f in gr['body'] for i in f})][:,1]))
print(names)
use=['body','helper-l-eye','helper-r-eye','helper-tights','helper-skirt','helper-hair']
keep=sorted({i for g in use for f in gr[g] for i in f});ix={o:n for n,o in enumerate(keep)};K=np.array(keep)
out=bytearray();idx={}
def put(k,a):
    while len(out)%4:out.append(0)
    idx[k]={'o':len(out),'n':int(a.size),'t':str(a.dtype)};out.extend(a.tobytes())
scale=0.1 # dm -> m
foot=min(shapes['homme'][K][:,1])
jn={}
for n,sh in shapes.items():
    y0=sh[K][:,1].min();p=(sh[K]-[0,y0,0])*scale
    put('v_'+n,np.round(p*10000).astype(np.int16))
    j=[((joint(sh,bones[m[2]]['head'])-[0,y0,0])*scale).round(4).tolist() for m in M]
    e={'handL':'finger3-1.L','handR':'finger3-1.R','footL':'toe2-1.L','footR':'toe2-1.R'}
    ends={k:((joint(sh,bones[b]['head'])-[0,y0,0])*scale).round(4).tolist() for k,b in e.items()}
    ends['head']=((joint(sh,bones['head']['tail'])-[0,y0,0])*scale).round(4).tolist()
    jn[n]={'j':j,'e':ends}
w=wm[K];o=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,o,1);z=ww.sum(1);print('sans poids',(z==0).sum());o[z==0]=0;ww[z==0]=[1,0,0,0];ww/=ww.sum(1,keepdims=True)
wi=np.round(ww*255);wi[:,0]+=255-wi.sum(1)
put('si',o.astype(np.uint8));put('sw',wi.astype(np.uint8))
for g in use:
    t=[]
    for f in gr[g]:
        t+=[[f[0],f[1],f[2]]]+([[f[0],f[2],f[3]]] if len(f)==4 else [])
    put('f_'+g,np.array([[ix[i] for i in x] for x in t],np.uint16))
json.dump({'bones':[[m[0],names.index(m[1]) if m[1] else -1] for m in M],'shapes':jn,'nv':len(K),'buf':idx},open('w/corps.json','w'))
open('w/corps.bin','wb').write(out);print(len(out),jn['homme'])
