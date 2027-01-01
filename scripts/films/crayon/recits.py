"""Dessine les films écrits dans recits_a.py, recits_b.py et recits_c.py.
python3 recits.py CLE c  planche de contrôle ; python3 recits.py CLE  film o/CLE.mp4 ; python3 recits.py musique [CLE...] ; python3 recits.py textes DOSSIER  sous-titres.
Vue « scène:1,3@700 » : personnes 1 et 3 d'une scène de la frise, 700 de large (sur 1280) ; « scène:0 » : toute la scène. « P:nom » : case animée des premiers films."""
import sys,pathlib,random,re
ICI=pathlib.Path(__file__).resolve().parent;R=ICI
while not (R/'assets/frise').exists() and R!=R.parent:R=R.parent
if not (R/'assets/frise').exists():R=pathlib.Path('/home/user/maison-de-pingon')
sys.path.insert(0,str(R/'scripts/films/crayon'))
from recits_a import A
from recits_b import B as B_
from recits_c import D
FILMS={f[0]:f for f in A+B_+D}
durees=lambda n:[7.4]*n if n==4 else [6.1]*n
def temps(f):
    t=0;o=[]
    for d in durees(len(f[8])):o.append((round(t+(.7 if t else 1.0),2),round(t+d-.15,2)));t+=d
    return o
def textes(dossier):
    h=lambda s:f'{int(s//60):02d}:{s%60:06.3f}'
    for k,f in FILMS.items():
        for i,l in((1,'fr'),(2,'en')):
            pathlib.Path(dossier,f'{k}.{l}.vtt').write_text('WEBVTT\n\n'+'\n'.join(f'{h(a)} --> {h(b)}\n{s[i]}\n' for (a,b),s in zip(temps(f),f[8])),encoding='utf-8')
def musique(cles):
    import music
    from multiprocessing import Pool
    TON={'tendre':((48,50,52,53),('maj','dor'),(60,72)),'danse':((50,53,55),('mix','maj','dor'),(88,112)),'elan':((48,50,53),('maj','dor'),(74,90)),'priere':((45,48,50),('dor','min'),(50,60)),'drame':((45,47,48),('min',),(76,90))}
    AMB={'tendre':(['oiseaux'],['vent','oiseaux2'],['vent2','oiseaux']),'danse':(['oiseaux'],['foule','oiseaux2'],['cloche','oiseaux']),'elan':(['vent2'],['vent','oiseaux2'],['cloche','vent2']),'priere':(['cloche'],['vent','aube'],['cloche','aube']),'drame':(['vent'],)}
    PRO=([0,3,4,0,5,3,4,0],[0,5,3,4,0,3,4,0],[0,4,5,3,0,3,4,0],[0,3,6,4,0,5,4,0],[0,5,6,4,3,5,4,0],[0,3,0,4,5,3,4,0],[0,4,3,5,1,4,3,0])
    for k in cles:
        r=random.Random('m'+k);c=FILMS[k][1];t,m,b=TON[c];music.S[k]=(r.choice(t),r.choice(m),r.randint(*b),r.choice(PRO),c,r.choice(AMB[c]))
    with Pool(4) as p:p.map(music.g,[(k,33) for k in cles])
if __name__=='__main__' and sys.argv[1]=='textes':textes(sys.argv[2]);sys.exit()
if __name__=='__main__' and sys.argv[1]=='musique':musique(sys.argv[2:] or list(FILMS));sys.exit()
from eng import *
import eng,films as FF
TETES={l.split()[0]:[tuple(float(v)/100 for v in p.split(',')) for p in l.split()[1:]] for l in (R/'scripts/frise/tetes.txt').read_text().splitlines() if l.strip()}
CM=FF.C;eng.eng_crf='29'
def bruit(s,g):
    n=cv2.GaussianBlur(np.random.RandomState(s).normal(0,1,(512,768)).astype(np.float32),(0,0),g);return n/n.std()
def vue(v,i):
    """Recadre la scène autour des personnes ; rend le nom de la case, les têtes et leur taille dans la case."""
    sc,q=v.split(':');q,_,w=q.partition('@');n=[int(x) for x in q.split(',')];T=TETES[sc];im=cv2.imread(f'../fr/{sc}.png').astype(np.float32);z=im.shape[1]/1280
    if sc!='aix-1566':  # le papier de la scène ramené à la couleur du papier des films
        c=im[:int(im.shape[0]*.16)].reshape(-1,3);im=np.minimum(im*(P/np.percentile(c,38,axis=0)),255)
    if n==[0]:w,x0,y0=1400,-60,-60-(1400*2/3-840)/2;n=[]
    else:
        xs=[T[k-1][0]*1280 for k in n];ys=[T[k-1][1]*720 for k in n];w=float(w) if w else 500 if len(n)==1 else max(600,max(xs)-min(xs)+340)
        x0=(min(xs)+max(xs))/2-w*(.5+(.05 if i%2 else -.05)*(len(n)==1));x0=min(max(x0,-40),1320-w) if w<1360 else (1280-w)/2
        y0=min([min(ys)-w*.19]+[b*720-w*.12 for a,b in T if x0+.1*w<a*1280<x0+.9*w and min(ys)-b*720<.3*w]);y0=min(max(y0,-60),750-w*2/3) if w<1100 else (min(ys)-w*.24)
    h=w*2/3;M=np.float32([[768/w/z,0,-x0*768/w],[0,768/w/z,-y0*768/w]])
    src=cv2.GaussianBlur(im,(0,0),max(.01,(w*z/768-1)*.5)) if w*z>820 else im
    p=cv2.warpAffine(src,M,(768,512),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=tuple(float(x) for x in P))
    s=sum(map(ord,v));X,Y=np.meshgrid(np.arange(768,dtype=np.float32),np.arange(512,dtype=np.float32))
    d=np.minimum(np.minimum(X,767-X)*.62,np.minimum(Y,511-Y))+bruit(s,18)*7+bruit(s+1,1)*1.2;u=np.clip((d-8)/52,0,1);u=(u*u*(3-2*u))[...,None]
    eng._c[v]=np.clip(P+(p-P)*u,0,255);t=[((a*1280-x0)/w,(b*720-y0)/w,k+1 in n) for k,(a,b) in enumerate(T)]
    return v,[c for c in t if .06<c[0]<.94 and .05<c[1]<.6],w
# couleurs de saison de chaque scène
NEIGE={'plume-1635'};FLEURS={'pingon-1616','noces-1789','ursulines','enfants-1644','aix-1225','la-motte-1549','bologne-1588','yolande-1418','dole-1700'};FEUILLES={'aix-1566','aranc-1757','chapelle-1709','aranc-1661','germi-1337','aranc-1795','prangin-1674'}
EAU={'chancelier':(.55,.78,0,.17),'annecy-1637':(.6,.8,.1,.98),'dole-1779':(.45,.66,.02,.98),'annecy-1950':(.55,.74,.05,.95),'annecy-1990':(.55,.74,.02,.98),'voltaire-1761':(.42,.55,.1,.9),'rhodes-1463':(.42,.6,0,.18)}
def dessin(v,i,dur,go):
    r=random.Random(v+str(i));sc=v.split(':')[0];nom,tetes,w=vue(v,i);fx=[]
    if sc in EAU and w>=1300:
        a,b,c,d=EAU[sc];y=lambda q:((q*720)+60+(w*2/3-840)/2)/w
        fx.append(water(y(a),y(b),1.3,(c*1280+60)/w,(d*1280+60)/w))
    for j,(x,y,sujet) in enumerate(tetes):
        g=min([math.hypot(x-a,y-b) for a,b,_ in tetes if (a,b)!=(x,y)] or [9]);rr=min(54/w,g/2.3,.1)
        if rr<.026:continue
        s=1 if (i+j)%2 else -1;t0=1.4+r.random()*.8 if sujet else 2.2+r.random()*1.4
        fx.append(geste(x,y,rr,s*(5 if sujet else 3.4),((t0,1),(t0+1.9,0),(t0+3.4,.7)),rr*1.2))
    ov=snow(70) if sc in NEIGE else petals(26) if sc in FLEURS else leaves(20) if sc in FEUILLES else None
    if sujets:=[c for c in tetes if c[2]]:cx=sum(c[0] for c in sujets)/len(sujets);cy=sujets[0][1]
    else:cx,cy=.5,.33
    e=(cx-.5)*.5+(.045 if i%2 else -.045);z=1.13 if tetes else 1.1
    return Scene(Pose(nom),dur,go,fx=tuple(fx),over=ov,mist=.22,cam=CM(.5-e*.4,.335,1,.5+e,.31,z) if i%3 else CM(.5+e,.31,z,.5-e*.3,.335,1))
def anime(n,dur,go):
    if n in FF.N:return FF.V(n,dur,go)
    F=lambda a,b,m,k,d,**o:Scene(Pose(a,b,m,k,d),dur,go,**o)
    ride=lambda put,t,c:put('rider',-.12+t*1.7/dur,.41+.012*math.sin(t*13),.33,frame=t*8.5)
    duo=lambda put,t,c:put('duo',.02+t*.125,.475-abs(math.sin(t*6.3))*.006,.44,ang=math.sin(t*6.3)*.012)
    sail=lambda put,t,c:put('galley',.12+t*.092,.335+math.sin(t*1.5)*.006,.42,ang=math.sin(t*1.5+.6)*.022)
    cam=dict(cam=CM(.47,.335,1,.54,.33,1.12));k=((2.5,1),)
    return {
    'aix':lambda:F('he0','he1','flow',k,.95,mist=.5,cam=CM(.52,.335,1,.46,.31,1.12)),
    'hiver':lambda:F('plB0','plB1','wipe',((3.4,1),),2.2,mist=.4,over=many(lambda p,t,c:snow(80)(p,t,(c[0],c[1],c[2]*(1-st(3.2,4.6,t)))),lambda p,t,c:petals(26)(p,t,(c[0],c[1],c[2]*st(4.2,5.4,t)))),**cam),
    'automne-village':lambda:F('plB2','plB3','wipe',((2.4,1),),2.2,mist=.4,over=lambda p,t,c:leaves(36)(p,t,(c[0],c[1],c[2]*st(3.2,4.4,t))),**cam),
    'ete-village':lambda:F('plB1','plB2','wipe',k,2.2,mist=.35,over=petals(24),**cam),
    'montagne':lambda:Scene(Pose('duA0'),dur,go,mist=.65,over=leaves(16),cam=CM(.56,.36,1.12,.46,.34,1)),
    'turin':lambda:F('tu0','tu1','fade',((2.2,1),),2.6,**cam),
    'turin-nuit':lambda:Scene(Pose('tu0'),dur,go,mist=.45,fx=(glow(.3,.32,.2,.16,3),glow(.7,.33,.2,.16,4)),**cam),
    'brume':lambda:Scene(Pose('duB0','duB1','fade',((2.2,1),),.6),dur,go,mist=.8,over=leaves(34),cam=CM(.5,.335,1,.46,.32,1.18)),
    'chateau':lambda:F('abB2','abB3','flow',((1.9,1),),.95,mist=.3,cam=CM(.46,.35,1.02,.55,.31,1.12)),
    'cavalier':lambda:Scene(Pose('voB0'),dur,go,over=ride,cam=CM(.44,.335,1,.56,.335,1.05)),
    'cavaliers':lambda:Scene(Pose('duA0'),dur,go,over=duo,mist=.6,cam=CM(.44,.35,1,.56,.36,1.08)),
    'lac':lambda:Scene(Pose('voB0'),dur,go,mist=.6,over=leaves(22),cam=CM(.42,.335,1,.6,.32,1.14)),
    'danse':lambda:F('arB0','arB1','flow',tuple((1.4+i*.95,(i+1)%2) for i in range(5)),.8,mist=.35,over=petals(20),**cam),
    'ecrire-ep':lambda:F('phA2','phA3','flow',k,.95,mist=.08,over=snow(46,box=(.72,.06,.86,.33)),fx=(glow(.115,.36,.13,.2),),cam=CM(.47,.335,1,.55,.32,1.12)),
    'foule-lyon':lambda:F('py20','py21','flow',((1.8,1),(2.9,.35),(3.8,1),(4.8,.35)),.7,fx=(water(.21,.35,2),),**cam),
    'galere':lambda:Scene(Pose('roB0'),dur,go,fx=(water(.30,.55,3),),over=sail,cam=CM(.42,.335,1,.58,.335,1.06)),
    'grues-soir':lambda:FF.F_grues()[3].__class__(Pose('grB2','grB3','walk',((.9,1),),5.6,gc=1,box=((174,252,248,430),(386,320,413,374))),dur,go,mist=.3,cam=CM(.46,.35,1,.52,.33,1.1)),
    'nuages':lambda:F('grB0','grB1','fade',k,2.2,mist=.7,cam=CM(.56,.33,1,.48,.33,1.12)),
    'lecture':lambda:F('voB2','voB3','flow',((2.2,1),),.95,cam=CM(.5,.335,1,.48,.31,1.14)),
    'livre':lambda:F('phB2','phB3','fade',((2,1),),1.2,fx=(glow(.13,.15,.12,.2),),mist=.08,cam=CM(.48,.335,1,.55,.34,1.16)),
    'noce16':lambda:F('phA0','phA1','flow',k,.95,over=petals(34),fx=(wind(.1,.1,.08,1.6),),**cam),
    'noce18':lambda:F('pyA0','pyA1','flow',k,.95,over=petals(46),fx=(wind(.12,.1,.1,1.8),),**cam),
    'nuit':lambda:Scene(Pose('coA0','coA1','walk',((.9,1),),5.0,box=((60,275,170,350),(390,270,515,378))),dur,go,mist=.4,fx=(glow(.7,.19,.05,.1,3),),cam=CM(.4,.335,1,.6,.34,1.12)),
    'porte':lambda:F('coA2','coA3','fade',k,1.1,fx=(glow(.46,.24,.13,.18),),mist=.05,**cam),
    'registre':lambda:F('arA2','arA3','fade',((2.2,1),),1.1,mist=.08,cam=CM(.5,.335,1,.42,.36,1.18)),
    'senat':lambda:F('foB2','foB3','wipe',((1.3,1),),4,mist=.1,cam=CM(.5,.36,1,.5,.31,1.12)),
    'bureau':lambda:F('grA0','grA1','fade',k,1.3,mist=.1,cam=CM(.5,.335,1,.57,.35,1.14)),
    'cachet':lambda:F('voA2','voA3','flow',((1.9,1),),.95,fx=(glow(.13,.18,.12,.2),),mist=.08,cam=CM(.48,.335,1,.42,.34,1.13)),
    }[n]()
def scenes(k):
    v=FILMS[k][8];r=random.Random(k);G=['R','D','R','U','R'] if r.random()<.5 else ['R','U','R','D','R']
    return[(anime(s[0][2:],d,g) if s[0].startswith('P:') else dessin(s[0],i,d,g)) for i,(s,d,g) in enumerate(zip(v,durees(len(v)),G))]
if __name__=='__main__':
    k=sys.argv[1];s=scenes(k)
    if sys.argv[2:]==['c']:
        ts=[];t=0
        for x in s:ts+=[t+x.dur*.62];t+=x.dur
        cv2.imwrite(f'c/{k}.jpg',np.hstack([cv2.resize(x,(400,225),interpolation=cv2.INTER_AREA) for x in film(k,s,ts)]+[np.full((225,400,3),255,np.uint8)]*(5-len(s))))
    else:print(k,film(k,s),flush=True)
