"""Musique originale, synthese: luth/harpe (cordes pincees), violoncelle (archet), flute; vent, cloches, abeilles, oiseaux."""
import numpy as np,sys,random
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
from scipy.io import wavfile
SR=44100
hz=lambda m:440*2**((m-69)/12)
def pluck(m,d,v,rng,br=.5):
    n=int(SR*d);p=SR/hz(m);N=int(p);x=rng.uniform(-1,1,N);x=np.convolve(x,np.ones(5)/5,'same')
    e=np.zeros(n);e[:N]=x;a=np.zeros(N+2);a[0]=1;g=.9965 if m<60 else .993;a[N]=-g*br;a[N+1]=-g*(1-br)
    y=lfilter([1],a,e);y*=np.exp(-np.arange(n)/SR*1.1);f=min(n,900);y[-f:]*=np.linspace(1,0,f);return y*v
def bow(m,d,v,rng):
    n=int(SR*(d+.35));t=np.arange(n)/SR;vib=1+.0045*np.sin(2*np.pi*5.1*t+rng.random()*6)*np.clip(t/.6,0,1);ph=2*np.pi*np.cumsum(hz(m)*vib)/SR
    y=sum(np.sin(k*ph+k)*(1/k**1.25)*(1.25 if k in(2,3) else 1) for k in range(1,15) if k*hz(m)<7000)
    nz=sosfilt(butter(2,[900,3200],'band',fs=SR,output='sos'),rng.normal(0,1,n))*.05;y=sosfilt(butter(2,2300,fs=SR,output='sos'),y)+nz
    e=np.clip(t/.22,0,1)*np.clip((d+.35-t)/.42,0,1);return y*e**1.3*v*.33*(1+.08*np.sin(t*2.1))
def flute(m,d,v,rng):
    n=int(SR*(d+.2));t=np.arange(n)/SR;ph=2*np.pi*np.cumsum(hz(m)*(1+.005*np.sin(2*np.pi*5*t)*np.clip(t/.4,0,1)))/SR
    y=np.sin(ph)+.28*np.sin(2*ph)+.1*np.sin(3*ph)+sosfilt(butter(2,[1200,5000],'band',fs=SR,output='sos'),rng.normal(0,1,n))*.06
    return y*np.clip(t/.09,0,1)*np.clip((d+.2-t)/.22,0,1)*v*.5
def bell(m,d,v,rng):
    t=np.arange(int(SR*d))/SR;return sum(a*np.sin(2*np.pi*hz(m)*r*t)*np.exp(-t*k) for r,a,k in((.5,.5,.6),(1,1,.9),(1.19,.6,1.2),(1.5,.4,1.6),(2,.6,1.9),(2.74,.3,3),(4.1,.15,5)))*v*.3
def noiseb(n,lo,hi,rng):return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),rng.normal(0,1,n))
MODE={'dor':[0,2,3,5,7,9,10],'maj':[0,2,4,5,7,9,11],'min':[0,2,3,5,7,8,10],'mix':[0,2,4,5,7,9,10]}
# (tonique, mode, bpm, progression, caractere, ambiances)
S={'artaude':(50,'dor',60,[0,5,3,4,0,3,4,0],'tendre',['vent','oiseaux2']),'philibert':(53,'dor',76,[0,3,6,4,0,5,4,0],'danse',['oiseaux']),
'duel':(45,'min',92,[0,0,5,4,0,6,4,0],'drame',['vent','fer']),'foire':(55,'mix',116,[0,6,3,0,4,3,6,0],'danse',['foule']),
'abeilles':(48,'maj',66,[0,4,5,3,0,3,4,0],'tendre',['abeilles','oiseaux']),'rousseau':(50,'maj',70,[0,3,4,5,3,1,4,0],'tendre',['mer']),
'voltaire':(55,'maj',104,[0,4,5,3,1,4,3,0],'danse',['oiseaux2']),'pyroscaphe':(53,'maj',84,[0,3,4,0,5,3,4,0],'elan',['cloche','vapeur']),
'communion':(45,'dor',52,[0,3,6,4,0,3,4,0],'priere',['vent','aube']),'aranc':(50,'mix',108,[0,3,4,0,3,6,4,0],'danse',['cloche','foule']),
'siecles':(50,'maj',80,[0,4,5,3,0,3,4,0],'elan',['vent2','oiseaux']),'henry':(50,'dor',68,[0,3,4,0,5,3,4,0],'tendre',['vent','cloche']),
'chemin':(45,'dor',72,[0,6,3,4,0,5,4,0],'elan',['vent']),'testament':(55,'dor',84,[0,3,0,4,5,3,4,0],'danse',['oiseaux2']),'chevaliers':(48,'dor',76,[0,5,6,4,3,5,4,0],'elan',['vent']),
'plume':(52,'dor',62,[0,5,3,6,0,3,4,0],'tendre',['vent']),'grues':(48,'maj',88,[0,5,3,4,0,1,4,0],'elan',['vent2'])}
def make(name,D):
    root,mode,bpm,prog,ch,amb=S[name];rng=np.random.default_rng(sum(map(ord,name)));R=random.Random(name);sc=MODE[mode];n=int(SR*(D+3));L=np.zeros(n);Rr=np.zeros(n);beat=60/bpm
    deg=lambda k,o=0:root+12*(o+k//7)+sc[k%7]
    def put(y,t,pan=0):
        i=int(t*SR);
        if i>=n:return
        y=y[:n-i];L[i:i+len(y)]+=y*(1-max(0,pan));Rr[i:i+len(y)]+=y*(1+min(0,pan))
    bars=len(prog);bl=(D-3.2)/bars;q=max(3,round(bl/beat));sub=bl/q;mel=7+R.choice([2,4])
    motif=[R.choice([-1,1,2,-2,1]) for _ in range(6)]
    for b,c in enumerate(prog):
        t0=.5+b*bl;last=b==bars-1;arc=.55+.45*np.sin(np.pi*min(1,(b+1)/bars*1.05))
        # basse / violoncelle
        put(bow(deg(c,0) if deg(c)<root+9 else deg(c,-1),bl*(1.5 if last else 1.0),.30*arc+.08,rng),t0,-.25)
        if ch in('priere','drame','elan') or b%2:put(bow(deg(c+4),bl,.13*arc,rng),t0+.05,.2)
        pat={'tendre':[0,4,7,9,7,4],'danse':[0,7,4,7,9,7],'elan':[0,4,7,9,11,9],'priere':[0,4,7],'drame':[0,7,0,4,7,4]}[ch];ns=q*(1 if ch=='priere' else 2)
        for i in range(1 if last else ns):
            put(pluck(deg(c+pat[i%len(pat)],1),2.6,(.30 if i%2==0 else .20)*arc+.05,rng),t0+i*bl/ns+R.uniform(-.012,.012),.35-.12*(i%5))
        if last:
            for i,k in enumerate((0,4,7,9,14)):put(pluck(deg(k,1),3.6,.28,rng),t0+i*.11,.2)
        # melodie
        if b>=1 and not last:
            rh={'danse':[1,.5,.5,1],'elan':[1.5,.5,1],'tendre':[2,1],'priere':[3],'drame':[1.5,.5,1]}[ch];tt=t0;i=0
            while tt<t0+bl-.05:
                dd=min(rh[i%len(rh)]*sub,t0+bl-tt);strong=i==0
                if strong:mel=min((c+k for k in(7,9,11,14)),key=lambda z:abs(z-mel))
                else:mel=max(5,min(15,mel+motif[(b*2+i)%6]))
                m=deg(mel,1);fn=flute if ch in('danse','tendre') and b%4<2 and m>60 else bow
                put(fn(m if fn is flute else m-(12 if ch in('priere','drame') else 0),dd*.95,(.17 if fn is flute else .21)*arc,rng),tt,.1);tt+=dd;i+=1
        elif last:put(bow(deg(7,1)-(12 if ch in('priere','drame') else 0),2.2,.15,rng),t0,.1)
        if ch in('drame','danse') :
            for i in range(q):
                if i==0 or(ch=='danse' and i%2==0):
                    t=np.arange(int(.35*SR))/SR;put(np.sin(2*np.pi*(72*t+5*np.exp(-t*30)))*np.exp(-t*13)*(.34 if ch=='drame' else .17)*arc,t0+i*sub,0)
    # ambiances
    t=np.arange(n)/SR;ad=np.zeros(n)
    for a in amb:
        if a in('vent','vent2'):ad+=noiseb(n,180,900,rng)*(.035+.03*np.sin(t*.7+1)*np.sin(t*.23))*(1 if a=='vent' else .6)
        if a=='mer':ad+=noiseb(n,200,1800,rng)*(.045*(.5+.5*np.sin(t*1.1))**2)*np.clip((t-11)/2,0,1)*np.clip((23-t)/2,0,1)
        if a=='foule':ad+=noiseb(n,300,1300,rng)*.022*(1+.6*np.sin(t*5.3)*np.sin(t*3.1))
        if a=='abeilles':ad+=sum(np.sin(2*np.pi*np.cumsum(f*(1+.03*np.sin(t*w+f)))/SR*k)/k for f in(196,221,238) for k,w in((1,1.3),(2,1.7),(3,.9)))*.009*(.6+.4*np.sin(t*.9))*np.where((t<11)|(t>21),1,.15)
        if a=='vapeur':ad+=noiseb(n,300,2500,rng)*.075*np.clip(np.sin(2*np.pi*1.9*t),0,1)**3*np.clip((t-10.5)/2,0,1)*np.clip((25-t)/3,0,1)
        if a.startswith('oiseaux') or a=='aube':
            for _ in range(9):
                t0=rng.uniform(1,D-3) if a=='oiseaux' else rng.uniform(D*.62,D-2);
                for j in range(rng.integers(2,5)):
                    q=np.arange(int(.09*SR))/SR;f=rng.uniform(2700,3800);put(np.sin(2*np.pi*(f*q+rng.uniform(-6000,9000)*q*q))*np.hanning(len(q))*.022,t0+j*.14,rng.uniform(-.7,.7))
        if a=='cloche':
            for i in range(6):put(bell(62+(i%2)*3,4,.15*(1-i*.1),rng),.8+i*1.5,-.4)
        if a=='fer':
            for i in range(20):
                t0=9.6+i*.507
                if rng.random()<.72:q=np.arange(int(.5*SR))/SR;put(sum(np.sin(2*np.pi*f*q) for f in(2310,3170,4480,5230))*np.exp(-q*16)*.022,t0,rng.uniform(-.3,.3))
    ir_n=int(2.1*SR);ir=lambda s:np.random.default_rng(s).normal(0,1,ir_n)*np.exp(-np.arange(ir_n)/SR*2.9);out=[]
    for x,s in((L,1),(Rr,2)):
        x=x+ad;w=sosfilt(butter(1,4200,fs=SR,output='sos'),fftconvolve(x,ir(s))[:n]);out.append(x+w*.028)
    y=np.stack(out,1)[:int(D*SR)];f=int(1.8*SR);y[-f:]*=np.linspace(1,0,f)[:,None]**1.4;y[:2000]*=np.linspace(0,1,2000)[:,None];y=np.tanh(y/np.abs(y).max()*1.25)*.72
    wavfile.write(name+'.wav',SR,(y*32767).astype(np.int16))
from multiprocessing import Pool
def g(a):make(*a)
if __name__=='__main__':
    with Pool(2) as p:p.map(g,[(k,36 if k=='artaude' else 34) for k in (sys.argv[1:] or S)])
