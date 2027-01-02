"""Construit la frise des ancêtres (assets/frise/).

Entrées : scenes.txt (clé|lieu et date|phrase|anglais|anglais|personnes de gauche à droite), tetes.txt (haut de chaque tête, en % du dessin)
et un dossier de dessins 1536 x 864 nommés CLÉ.png. Usage : python3 scripts/frise/construire.py DOSSIER
(seules les scènes présentes dans le dossier sont refaites ; sans dossier, seul frise.json est réécrit).
"""
import json,re,sys,pathlib,cv2,numpy as np,os,subprocess
ICI=pathlib.Path(__file__).resolve().parent;R=str(ICI.parents[1])+'/';SRC=sys.argv[1] if len(sys.argv)>1 else None;O=R+'assets/frise/';os.makedirs(O,exist_ok=True)
TMP=f'/tmp/frise-{os.getpid()}.png'
P={p['id']:p for p in json.load(open(R+'data/family.json'))['people']};pos={l.split()[0]:[tuple(map(float,a.split(','))) for a in l.split()[1:]] for l in open(ICI/'tetes.txt') if l.strip()}
T=np.array([255,255,255],np.float32)*1.012 # papier blanc, comme les films
yr=lambda s:(re.fullmatch(r'(\d{4})(?:-\d\d(?:-\d\d)?)?',s or '') or [None,None])[1]
living={'jean-1952','pierre-1952','pascal','pierre-1992','hugues','julia-pierre','anne-pierre','laureline','louis-jean','charles-jean','claude-pj','yannick-micheline'}
def date(p):
    if p['id'] in living:return ''
    b,d=yr(p.get('birth')),yr(p.get('death'))
    if b and d:return b if b==d else f'{b} – {d}'
    m=re.search(r'\b1[2-9]\d\d\b',p['id']) or re.search(r'\((1[2-9]\d\d)\b',p.get('occupation') or '')
    if d:return f'† {d}'
    return b or (m and (m[1] if m.lastindex else m[0])) or ''
fix={'etienne-pingon':'Étienne','pingon-pretre-aranc-1705':'N., prêtre','pingon-saint-claude-1791':'N., recteur','hugues':'Hugues','clement':'Clément-César'}
en={'louis-ier':'Louis I','pingon-pretre-aranc-1705':'N., priest','pingon-saint-claude-1791':'N., rector'}
S=[]
for l in open(ICI/'scenes.txt'):
    if not l.strip():continue
    k,tf,cf,te,ce,ids=l.strip().split('|');ids=ids.split();cf=re.sub(' ([;:?!»])','\u00a0\\1',cf).replace('« ','«\u00a0');assert len(ids)==len(pos[k]),k
    if SRC and pathlib.Path(f'{SRC}/{k}.png').exists():
        im=cv2.imread(f'{SRC}/{k}.png').astype(np.float32);h,w=im.shape[:2]
        # même papier partout : on ramène le papier de chaque dessin au ton commun
        g=cv2.GaussianBlur(im,(0,0),12);c=[np.median(g[y0:y1,x0:x1].reshape(-1,3),0) for y0,y1,x0,x1 in((4,90,4,300),(4,90,w-300,w-4),(h-26,h-3,4,300),(h-26,h-3,w-300,w-4))]
        X,Y=np.meshgrid(np.linspace(0,1,w,dtype=np.float32),np.linspace(0,1,h,dtype=np.float32));X=X[...,None];Y=Y[...,None]
        o=im/((c[0]*(1-X)+c[1]*X)*(1-Y)+(c[2]*(1-X)+c[3]*X)*Y)
        e=np.minimum(X,1-X)/.045;a=np.clip(e,0,1);a=a*a*(3-2*a);v=np.clip(np.minimum(Y,1-Y)/.035,0,1);a=a*v;o=1+(o-1)*1.22*a
        o=np.clip(o*T,0,255).astype(np.uint8)
        cv2.imwrite(TMP,o)
        for W,q in((1280,80),(720,76)):subprocess.run(['ffmpeg','-v','error','-y','-i',TMP,'-vf',f'scale={W}:-2:flags=area','-c:v','libwebp','-quality',str(q),f'{O}{k}-{W}.webp'],check=True)
    g=[]
    for i,(x,y) in zip(ids,pos[k]):
        n=fix.get(i,P[i]['given']);q=[i,n,date(P[i]),x,y]
        if i in en:q.append(en[i])
        g.append(q)
    S.append(dict(k=k,fr=[tf,cf],en=[te,ce],p=g))
json.dump(S,open(O+'frise.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(S),'scènes,',sum(len(s['p']) for s in S),'personnes')
