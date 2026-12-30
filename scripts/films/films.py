from props import *
import sys,crayon,subprocess
from multiprocessing import Pool
FPS=12
KP=dict(dress='coat')
# ---------- Emmanuel-Philibert
PH=dict(dress='ruff',c1='#3b4560',c3='#54405a',beard='#5a4232',hair='#4a362a',hat='broad',hatc='#262226')
def ph1(s,t,u):
    s.bg([(0,'#dfe3df'),(.5,'#f0e6cc'),(1,'#cfc8a0')]);clouds(s,t);s.hills(330,70,'#a9b7bd',11,t*4);s.hills(400,40,'#8fa08a',12,t*8);s.water(430,520,'#c4d2d4','#8ba6b0',t,3,60);meadow(s,510,G2,5,380,t)
    s.church(860,560,1.25);s.tree(150,580,380,7,['#e7c9c9','#f0dcd6','#a9b56a'],t);s.tree(1210,600,330,17,LF,t)
    crowd(s,930,1200,640,215,5,4,t,'ruff')
    x=760-t*22;w=t*3.4
    person(s,x+92,662,292,-1,**PH,cape='#7b2f35',walk=w,R=(.17,.56),sway=.3)
    person(s,x,664,276,-1,'gown','#e9dfc6','#d3b56a',hair='#8a5a36',hat='cap',hatc='#d3b56a',R=(.13,.62),L=(-.2,.55),walk=w)
    crowd(s,130,330,690,235,3,9,t,'ruff',True);s.petals(t,44,3)
def ph2(s,t,u):
    room(s,'#b8a684','#8a6e50',540,.55)
    def out():s.bg([(0,'#3d4a68'),(.45,'#8a88a0'),(1,'#d8a878')]);alps(s,330,.7,'#66708c',5)
    window(s,860,110,220,270,out)
    for j in range(4):
        s.line([(90,150+j*88),(420,150+j*88)],'#5a4232',12);r=random.Random(j)
        for i in range(13):
            hh=r.uniform(44,68);s.poly([(98+i*24,146+j*88),(98+i*24,146+j*88-hh),(118+i*24,146+j*88-hh),(118+i*24,146+j*88)],r.choice(['#8a4a3a','#c9b28a','#5a6a5a','#7a6248','#3f4a60']))
    chair(s,560,680,360,1);person(s,560,680,360,1,**{**PH,'hat':'beret'},sit=True,R=(.33+.02*math.sin(t*5),.66+.006*math.sin(t*13)),L=(.26,.655),nod=.5,lean=.12)
    table(s,625,1030,535,145);s.poly([(645,527),(790,527),(768,511),(662,511)],'#f3ead2',line=1.5)
    quill(s,(560+.35*360+12+7*math.sin(t*5),520+3*math.sin(t*13)),.95);candle(s,960,525,t,1.2)
    for i in range(5):sheet(s,850+i*9,512-i*5,64,14,.03*i,1,1,i)
    r=random.Random(4)
    for i in range(12):
        k=ramp(t,4+i*.35,8.5+i*.3)
        if k>0:sheet(s,860+r.uniform(-30,30)+k*r.uniform(-500,230),490-k*r.uniform(250,560)+20*math.sin(t*2+i),62,78,k*r.uniform(-1.5,1.5)+.2*math.sin(t*3+i),6,1,i)
def turin(s,t,g):
    s.bg([(0,mix('#7d8aa6','#c8d4dc',g)),(.5,mix('#e0a878','#f6e4b8',g)),(1,'#cdbb94')]);s.glow(980,300,320,'#fbd58a',.7*g+.2);alps(s,360,1.0,mix('#7f8aa8','#b4bccb',g),5);s.haze(300,430,'#efe0c0',.0)
    s.hills(430,16,'#a8a888',4)
    r=random.Random(8)
    for i in range(24):s.house(20+i*54,500+r.uniform(-14,10),r.uniform(44,62),r.uniform(48,92),r.choice(['#d2b48c','#c89c78','#dcc8a4','#b98a6c']),'#94543f',18,2,door=False)
    for x,h in((250,190),(470,240),(900,215)):
        s.poly([(x,500),(x,500-h),(x+38,500-h),(x+38,500)],'#b0805e',shade=.4);s.poly([(x-5,502-h),(x+19,448-h),(x+43,502-h)],'#7a4838')
    s.poly([(620,470),(620,380),(760,380),(760,470)],'#d8c6a6',shade=.3);s.ell(690,378,62,56,'#a8705a');s.line([(690,324),(690,292)],'#4a3a34',6)
    s.water(540,H,'#cfc6a6','#8495a0',t,5,120)
def ph3(s,t,u):
    turin(s,t,ramp(u,0,.8));r=random.Random(6)
    for i in range(24):
        x=r.uniform(-300,W)+t*r.uniform(30,70);y=r.uniform(60,430)+24*math.sin(t*1.4+i)-t*4;sheet(s,x%(W+100)-50,y,r.uniform(30,62),r.uniform(38,74),.5*math.sin(t*1.8+i),5,1,i)
    birds(s,t,300,150,9,3)
# ---------- duel 1598
CR=dict(dress='ruff',c1='#8a7a52',c3='#5e4c38',beard='#8a6a3a',hair='#8a6238',hat='plume',hatc='#4a3a30')
DP=dict(dress='ruff',c1='#6a3038',c3='#3e2a30',beard='#2e2420',hair='#2a2020',hat='plume',hatc='#262024')
CE=dict(dress='ruff',c1='#3f5f8c',c3='#38425a',beard='#5a4030',hair='#4a3428',hat='plume',hatc='#2a2a34',cape='#4a6a98')
def isere(s,t,g=0,dx=0):
    s.bg([(0,'#c6cfd6'),(.5,'#ece3cc'),(1,'#c6bb90')]);alps(s,330,1.5,'#96a3b4',9,dx*.3);s.haze(230,420,'#e9e2d2',0);s.hills(410,46,'#8c9a8e',21,dx);s.water(440,496,'#cdd5d2','#93a9b0',t,8,50)
def du1(s,t,u):
    isere(s,t,0,t*16);meadow(s,500,AU+['#b7a565','#8d8450'],14,420,t,'#b09f68',t*60)
    for i in range(6):s.poplar((i*290+80-t*70)%1700-150,512,190,'#8d8a48',i,t)
    birds(s,t,200,130,8,2)
    rider(s,-100+t*82,640,185,1,t,'#6a3038','#3f3230','plume','#3a2028',dress='ruff',beard='#2e2420',hair='#2a2020')
    rider(s,-330+t*84,668,200,1,t+.4,'#3f5f8c','#8a6a4c','plume','#4a6a98',dress='ruff',beard='#5a4030')
def du2(s,t,u):
    isere(s,t);meadow(s,470,AU+['#b7a565','#8d8450','#d8c890'],14,460,t,'#b09f68');s.tree(1120,530,360,6,AU,t,.05)
    k=math.sin(t*3.1);c=math.sin(t*6.2);x1,x2=560+36*k,760+44*k
    person(s,220,640,262,1,**CE,R=(.10,.56),L=(-.03,.5),sway=.5+.4*math.sin(t*1.3));person(s,1060,640,258,-1,'ruff','#6d6a5a','#d8cdb8','#4a4438','#6a4a34',hat='broad',cape='#5a5048',R=(.1,.55),sway=.4)
    a=person(s,x1,662,300,1,**DP,walk=.95+.35*k,lean=.16+.1*max(0,k),R=(.30+.05*c,.76+.06*c),L=(-.24,.82))
    b=person(s,x2+30,662,300,-1,**CR,walk=.95-.3*k,lean=.10-.12*max(0,k),R=(.29-.05*c,.74+.07*c),L=(-.24,.84))
    m=(a['R'][0]+b['R'][0])/2;y=a['R'][1]
    s.line([a['R'],(m+62,y-52-26*c)],'#50586a',6);s.line([a['R'],(m+62,y-52-26*c)],'#e9ecf0',2.5);s.line([b['R'],(m-62,y-48+26*c)],'#50586a',6);s.line([b['R'],(m-62,y-48+26*c)],'#e9ecf0',2.5)
    if abs(c)>.9:s.glow(m,y-42,46,'#fff0b0',.9)
    r=random.Random(3)
    for i in range(26):
        x=(r.uniform(0,W)+t*95)%(W+40);yy=(r.uniform(0,H)+t*42)%H;s.ell(x,yy,8,4,r.choice(AU),.9,t*3+i)
def du3(s,t,u):
    s.bg([(0,'#8f96ac'),(.45,'#e8b98a'),(1,'#a8946a')]);s.glow(880,340,340,'#fbd08a',.8);alps(s,360,1.5,'#7c84a0',9);s.hills(440,40,'#77766a',21);meadow(s,520,['#8d7a48','#b7955a','#6a6040'],14,380,t,'#94824f');s.tree(1010,590,440,6,AU,t,.07)
    person(s,560-t*8,664,330,-1,**CE,R=(.12,.55),walk=t*2.4,sway=.8+.5*math.sin(t*1.6),nod=.2);birds(s,t,700,190,9,5)
# ---------- foire de Cusy 1651
def cusy(s,t):
    s.bg([(0,'#cdd9dd'),(.45,'#f0e7cd'),(1,'#cbbb90')]);clouds(s,t,4);alps(s,320,1.1,'#a4b2be',13);s.hills(390,60,'#8a9e7c',31);s.castle=castle;castle(s,930,335,1.0);s.hills(480,20,'#b2ab74',32)
def stall(s,x,y,c,goods,seed):
    for u in(0,150):s.line([(x+u,y),(x+u,y-165)],'#6a5040',8)
    for i in range(6):s.poly([(x-14+i*30,y-160),(x+16+i*30,y-160),(x+12+i*28,y-205),(x-6+i*28,y-205)],c if i%2 else '#efe5cd')
    table(s,x-8,x+160,y-68,68);r=random.Random(seed)
    for i in range(15):s.ell(x+8+i*10,y-82-r.random()*10,10,9,r.choice(goods))
def fo1(s,t,u):
    cusy(s,t);meadow(s,520,['#c4b27c','#a69563','#d8c99c'],7,240,t,'#c2b080',amp=6)
    stall(s,110,585,'#a8483c',['#c8593c','#d9a03c','#8a9a4a'],1);stall(s,420,570,'#4f6a8a',['#d8c08a','#b98a4a'],2);stall(s,760,580,'#7a8a4c',['#8a5a78','#c8a04a','#a84a3a'],3)
    crowd(s,60,1230,625,190,10,12,t,'ruff');x=1120-t*20
    s.ell(300+t*14,668,42,25,'#d9ccb0');s.ell(340+t*14,655,15,13,'#c9b898');[s.line([(275+t*14+q*17,680),(275+t*14+q*17+5*math.sin(t*8+q),702)],'#6a5a4a',6) for q in range(4)]
    person(s,250+t*13,704,235,1,'peasant','#8d7a58',c3='#5a4c40',hat='broad',hatc='#8a7550',walk=t*4,R=(.2,.55))
    person(s,x,700,265,-1,'ruff','#5a3a3c','#d8cdb8','#3a3034','#3e2e28',hat='plume',cape='#8a2f35',beard='#3e2e28',R=(.10,.55),walk=t*3,sway=.4)
def fo2(s,t,u):
    cusy(s,t);meadow(s,520,['#c4b27c','#a69563','#d8c99c'],7,240,t,'#c2b080',amp=6);stall(s,60,580,'#a8483c',['#c8593c','#d9a03c'],1);stall(s,1040,575,'#4f6a8a',['#d8c08a','#b98a4a'],2);crowd(s,190,560,600,185,4,22,t,'ruff',True);crowd(s,800,1060,600,185,3,25,t,'ruff',True)
    go=ramp(t,3.2,9.5)*330;hit=math.sin(t*6.5) if t>2.3 else -.6
    x=500+go;p=person(s,x,678,292,1,'ruff','#5a3a3c','#d8cdb8','#3a3034','#3e2e28',hat='plume',cape='#8a2f35',beard='#3e2e28',R=(.17+.09*max(0,-hit),.99-.13*max(0,-hit)),L=(.2,.66),walk=t*7 if t>3.2 else .6,lean=.12,sway=.7)
    a=-2.2+1.35*max(0,-hit) if t>2.3 else -1.7;e=(p['R'][0]+125*math.cos(a+.9),p['R'][1]+125*math.sin(a+.9));s.line([p['R'],e],'#5a3a24',12)
    x2=660+go*1.12;person(s,x2,682,284,1 if t>3 else -1,'robe','#2c2830',c3='#4a4450',hair='#8a8078',hat='broad',hatc='#22202a',R=(.12,1.02+.02*hit) if t>2.3 else (.2,.62),L=(.02,1.03) if t>2.3 else (.18,.7),lean=.22 if t>3 else 0,walk=t*8)
    s.ell(x2-8,650+3*hit,9,5,'#22202a')
    r=random.Random(5)
    for i in range(16):
        k=t-2.6-i*.32
        if k>0:sheet(s,x2-20*k+r.uniform(-50,50)-k*r.uniform(10,60),560-r.uniform(90,170)*math.sin(min(k,2.4)*1.2)+max(0,k-2)*24,40,50,k*r.uniform(-2,2),4,1,i)
def fo3(s,t,u):
    room(s,'#a8957a','#7a5e48',500,.3)
    for x in(150,440,730,1020):s.poly([(x,430),(x,190),(x+55,120),(x+110,190),(x+110,430)],'#dcd4bc',.8);s.line([(x+55,125),(x+55,430)],'#6a5a48',5)
    s.poly([(90,560),(90,400),(1190,400),(1190,560)],'#6a4432',shade=.2)
    for i in range(7):person(s,190+i*150,590,300+(20 if i==3 else 0),1 if i<3 else -1,'robe','#9a3034' if i%2==1 or i==3 else '#5a2a34','#f0e8d8','#2a2024','#8a8078' if i%2 else 'wig',hat='beret',hatc='#2a2226',R=(.16+.03*math.sin(t*2+i),.62+.05*math.sin(t*1.5+i*2)),nod=.3*math.sin(t+i))
    s.poly([(70,600),(70,478),(1210,478),(1210,600)],'#7a5038',shade=.25)
    n=int(3+ramp(u,0,.85)*46)
    for i in range(n):sheet(s,640+((i*37)%300-150)*(1-i/80),478-i*4.6,86,15,((i*7)%5-2)*.05,1,1,i)
    person(s,330,712,290,1,'ruff','#5a3a3c','#d8cdb8','#3a3034','#3e2e28',cape='#8a2f35',beard='#3e2e28',R=(.22,.66+.03*math.sin(t*3)));person(s,960,712,284,-1,'robe','#2c2830',c3='#4a4450',hair='#8a8078',R=(.24,.72+.05*math.sin(t*4)))
# ---------- chevalier des Abeilles
CL=dict(dress='coat',c1='#7a5a3c',c2='#e8dcc0',c3='#4a3c34',hair='#6a4a34')
def ab1(s,t,u):
    s.bg([(0,'#cfdcdc'),(.5,'#f6ebc8'),(1,'#c0bd82')]);s.glow(300,170,360,'#fbe3a0',.6);alps(s,310,1.0,'#a9b6c2',13);s.hills(390,50,'#93a578',31);castle(s,150,400,.9);s.hills(470,18,'#a9ae6c',34);meadow(s,520,G2+['#c8829a','#e0b84a','#a890b8'],35,520,t,'#a6ad6a');s.tree(1130,560,410,19,['#e9d3cf','#f2e4da','#9aac62'],t)
    for i,x in enumerate((820,940,1060)):s.line([(x-50,612+i%2*18),(x+50,612+i%2*18)],'#6a5040',9);hive(s,x,600+i%2*18,1.0)
    chair(s,430,676,330,1);person(s,430,676,330,1,**CL,sit=True,R=(.33+.02*math.sin(t*4),.66),L=(.27,.65),nod=.4+.2*math.sin(t*.7),lean=.08)
    table(s,495,690,543,130);sheet(s,585,529,110,20,0,1);quill(s,(430+.35*330+8*math.sin(t*4),530),.9);bees(s,t,900,430,210,34,2,1.1);bees(s,t*.8,600,330,150,10,5,1.1)
def ab2(s,t,u):
    s.bg([(0,'#b9cddb'),(.42,'#f3e6c6'),(1,'#d2c39a')]);clouds(s,t,6);s.water(300,520,'#a9c4cc','#5f8a9c',t,12,170);ship(s,240,380,.8,t);ship(s,520,350,.5,t+1);ship(s,1120,390,.85,t+2);s.poly([(0,H),(0,540),(1280,510),(1280,H)],'#d3c49c');s.dabs(0,W,540,H,['#c2b084','#e4d8b4','#b0a078'],260,3)
    for x in(560,860):s.line([(x,640),(x,330)],'#8a6a3a',9)
    w=6*math.sin(t*2);s.poly([(535,335+w),(885,335-w),(850,268),(570,268)],'#2f4d86',shade=.25);[s.ell(590+i*48,304,6,9,'#e2b84c') for i in range(6)];s.poly([(535,335+w),(885,335-w),(885,358-w),(535,358+w)],'#d3a53c')
    person(s,662,650,272,1,'coat','#d9b050','#f3ead2','#b89040','#5a3a26',hat='plume',hatc='#8a3034',R=(.17,.60));person(s,782,650,256,-1,'gown','#e6e2dc','#c8b8d0',hair='#d8b468',R=(.17,.63))
    s.ell(724,650-.605*264,12,9,SK);crowd(s,930,1240,655,235,5,31,t,'coat');crowd(s,300,520,655,235,3,33,t,'coat')
    person(s,150,694,300,1,**CL,hat='broad',hatc='#3a3028',cape='#6a4a30',R=(.16,.72+.02*math.sin(t*2)),sway=.5+.2*math.sin(t*2));s.petals(t,34,12,('#e0b84a','#f0e0b0','#c86a6a'))
def ab3(s,t,u):
    g=ramp(u,0,.7);s.bg([(0,mix('#7a86a4','#c4d2d8',g)),(.5,mix('#d8a88a','#f7e6b4',g)),(1,'#b9b478')]);s.glow(1000,250,380,'#fbdc90',.7);alps(s,330,1.1,'#9aa8ba',13);s.hills(420,60,'#8a9e78',31,t*6);castle(s,860,410,1.1);meadow(s,560,G2+['#c8829a','#e0b84a','#a890b8'],36,520,t,'#a6ad6a')
    c=s.c;c.save();c.translate(300,560);c.rotate(-.08);s.poly([(-210,-70),(170,-90),(215,95),(-170,115)],'#f5ecd4',line=2)
    r=random.Random(2)
    for i in range(6):
        k=1-ramp(t,1+i*.7,3+i*.7)
        if k>0:
            x=-160;y=-50+i*25
            while x<-160+300*r.uniform(.8,1):
                q=r.uniform(14,40);s.line([(x,y),(x+q*.3,y-6),(x+q*.6,y+4),(x+q,y)],'#5a4634',3.5,k,True);x+=q+10
    c.restore()
    for i in range(46):
        r=random.Random(i+50);t0=1+(i%6)*.7+r.random();k=t-t0
        if k>0:
            x=180+r.uniform(0,240)+k*r.uniform(50,120);y=500+(i%6)*20-k*r.uniform(22,62)+20*math.sin(k*3+i);z=1.3;a=.3*math.sin(t*20+i)
            s.ell(x-3*z,y-7*z,8*z,4*z,'#f7f4ea',.9,.6+a);s.ell(x+5*z,y-7*z,8*z,4*z,'#f7f4ea',.9,-.6-a);s.ell(x,y,9*z,6*z,'#d99a2b');s.line([(x-1,y-5),(x-1,y+5)],'#3a2818',3.4);s.line([(x+5,y-4),(x+5,y+4)],'#3a2818',3)
# ---------- Rousseau
def ro1(s,t,u):
    room(s,'#d3c4a2','#a08460',545,.05)
    def out():s.bg([(0,'#bcd0da'),(.5,'#f4ead0'),(1,'#a8b080')]);alps(s,300,.9,'#a2b2c2',23);s.hills(330,20,'#8fa278',4);s.tree(430,420,200,5,LF,t)
    window(s,300,110,300,300,out);s.poly([(300,416),(600,416),(860,720),(420,720)],'#f8e9bc',.45)
    for i in range(8):s.poly([(960+i*26,300),(960+i*26,240-i%3*8),(982+i*26,240-i%3*8),(982+i*26,300)],['#8a4a3a','#5a6a5a','#c9a86a','#3f4a60'][i%4])
    s.line([(940,304),(1190,304)],'#6a4e3a',12)
    chair(s,520,690,310,1);person(s,520,690,310,1,'coat','#5f7ba0','#efe6d0','#4a5268','#7a5636',sit=True,R=(.32,.655),L=(.27,.66+.02*math.sin(t*2)),nod=.5-.5*ramp(t,5,6.5),lean=.06)
    table(s,575,860,566,120);s.poly([(630,559),(700,547),(700,527),(626,541)],'#f5ecd4',line=1.5);s.poly([(700,547),(776,557),(780,539),(700,527)],'#efe4c6',line=1.5);s.ell(820,551,16,10,'#4a5a70')
    a=math.sin(t*1.1);person(s,935,700,385,-1,'coat','#8a6a4a','#e8dcc0','#4f4238','#4a3426',R=(.24+.05*a,.60+.13*max(0,a)),L=(.17,.56),lean=.05,nod=.35-.3*max(0,a))
    if t>5.5:
        r=random.Random(1)
        for i in range(12):
            k=(t-5.5)-i*.35
            if k>0:s.ell(700+k*r.uniform(-60,26),525-k*r.uniform(26,60),7,4,r.choice(['#7f9a5c','#c86a7a','#d9b04a']),max(0,1-k/6),k*3)
def galley(s,x,y,k,t):
    b=5*math.sin(t*1.5);y+=b
    for m,h in((-60,230),(90,190)):
        s.line([(x+m*k,y-20*k),(x+m*k,y-h*k)],'#5a4434',7*k);q=10*math.sin(t*1.2);s.path([(x+(m-90)*k,y-(h*.35)*k),(x+(m+95)*k,y-(h*1.12)*k),(x+(m+62+q)*k,y-(h*.52)*k),(x+(m+5)*k,y-34*k)],True);s.col('#f1e8d4');s.c.fill()
    s.poly([(x-60*k,y-232*k),(x-60*k,y-262*k),(x-125*k+6*math.sin(t*4),y-250*k),(x-60*k,y-240*k)],'#a83238');s.line([(x-104*k,y-248*k),(x-66*k,y-247*k)],'#f4efe4',4*k)
    for i in range(17):
        a=.5*math.sin(t*2.6+i*.06);ox=x+(-170+i*22)*k;s.line([(ox,y-12*k),(ox-(18+50*a)*k,y+(46-10*math.cos(t*2.6))*k)],'#7a5c40',4.5*k)
    s.poly([(x-240*k,y-58*k),(x-205*k,y-24*k),(x+220*k,y-22*k),(x+330*k,y-38*k),(x+210*k,y+12*k),(x-190*k,y+12*k)],'#7a3e34',shade=.25);s.line([(x-225*k,y-28*k),(x+300*k,y-32*k)],'#d8a848',5*k)
    s.poly([(x-245*k,y-60*k),(x-238*k,y-100*k),(x-165*k,y-96*k),(x-170*k,y-36*k)],'#a83238',shade=.3)
def ro2(s,t,u):
    s.bg([(0,'#a9c2d2'),(.45,'#f0e4c4'),(.5,'#d8d4c0'),(1,'#5a8298')]);clouds(s,t,14,7);s.glow(1040,250,300,'#fbe3a4',.7);s.hills(355,26,'#b3b4aa',44,0,380);s.water(360,H,'#a9c4c8','#4a7890',t,15,230);galley(s,440+t*17,530,1.15,t);birds(s,t,500,170,6,7,'#f7f4ea');birds(s,t,700,140,5,9,'#6a6a70')
    s.water(640,H,'#5d8a9c','#466f86',t*1.5,19,60)
def ro3(s,t,u):
    s.bg([(0,'#8a94ae'),(.5,'#f0c08c'),(1,'#a99a68')]);s.glow(300,330,380,'#fbd490',.85);s.hills(400,30,'#8a8a7c',51);s.water(470,560,'#e0c090','#8a8a94',t,16,80);meadow(s,560,['#8d8450','#b7a565','#6f6a44'],52,360,t,'#9a8c58')
    s.house(900,585,190,115,'#d2bf9a','#8a5442',70,3);s.tree(1160,600,360,8,LF,t);s.poplar(830,585,240,'#6f7a4e',3,t)
    chair(s,560,676,330,-1);p=person(s,560,676,330,-1,'coat','#a83238','#efe6d0','#3a3034','wig',sit=True,R=(.24,.64+.01*math.sin(t)),L=(.22,.62),nod=.4)
    s.line([(560-6,676-.62*330-76+20),(560-6,676-.62*330-76+48)],'#f8f4ea',7);s.line([(545,676-.62*330-42),(563,676-.62*330-42)],'#f8f4ea',7)
    s.poly([(p['R'][0]-34,p['R'][1]+2),(p['R'][0]+2,p['R'][1]-10),(p['R'][0]+30,p['R'][1]+4),(p['R'][0]+2,p['R'][1]+10)],'#f5ecd4',line=2);birds(s,t,250,200,8,6)
# ---------- Voltaire
def leman(s,t,dx=0):
    s.bg([(0,'#bfd0da'),(.45,'#f4e9cd'),(1,'#b7b27c')]);clouds(s,t,3);alps(s,330,1.35,'#a6b3c6',29,dx*.2);s.hills(372,18,'#93a39c',28,dx*.5);s.water(385,452,'#c8d8da','#86a9b6',t,18,70);s.hills(462,16,'#a5ad76',27,dx)
def vo1(s,t,u):
    room(s,'#c9b48e','#94785a',545,.12)
    def out():leman(s,t)
    window(s,820,100,280,290,out)
    s.poly([(790,86),(830,86),(816,430),(770,440)],'#a04a42',.9);s.poly([(1090,86),(1135,86),(1155,440),(1108,430)],'#a04a42',.9)
    for j in range(4):
        r=random.Random(j+3);s.line([(110,170+j*88),(400,170+j*88)],'#5a4232',11)
        for i in range(12):hh=r.uniform(42,66);s.poly([(116+i*23,166+j*88),(116+i*23,166+j*88-hh),(136+i*23,166+j*88-hh),(136+i*23,166+j*88)],r.choice(['#8a4a3a','#c9b28a','#5a6a5a','#7a6248','#3f4a60']))
    chair(s,540,690,380,1);a=math.sin(t*4.5)
    pause=ramp(t,4.6,5.2)*(1-ramp(t,6.6,7.2))
    p=person(s,540,690,380,1,'coat','#8f5a6a','#f3ead6','#4a3a40','wig',sit=True,R=(.33+.02*a*(1-pause)-.1*pause,.665+.17*pause),L=(.27,.655),nod=.7-.8*pause,lean=.14-.08*pause,skin='#dcb294')
    table(s,610,1010,540,145);s.poly([(640,533),(800,533),(780,515),(655,515)],'#f5ecd4',line=1.5);quill(s,p['R'],1.05);candle(s,960,530,t,.9,.5);sheet(s,890,524,90,16,.03,1)
def vo2(s,t,u):
    leman(s,t,t*26)
    r=random.Random(4)
    for i in range(12):s.house(760+i*17+(i%3)*4,456-(i%3)*5,20,r.uniform(16,34),'#d8c8a8','#8a5a48',10,1,door=False)
    s.poly([(842,450),(842,396),(858,396),(858,450)],'#b8a88c');s.poly([(838,398),(850,366),(862,398)],'#6a6a76')
    meadow(s,500,G2+['#d8b85a'],27,430,t,'#aeb06e',t*80);s.poly([(0,652),(W,640),(W,690),(0,704)],'#d8c8a0',.9)
    for i in range(7):s.poplar((i*250+60-t*110)%1750-200,560,250,'#7f8a4c',i,t)
    rider(s,250+t*38,672,215,1,t,'#8a5a3c','#5a4234','tricorne','#5a4a44',hair='#5a4030',sp=10)
    for i in range(9):
        k=(t*1.4+i/9)%1;s.ell(150+t*38-k*130,668-k*28,14+30*k,8+14*k,'#e4d8b8',.6*(1-k))
def vo3(s,t,u):
    leman(s,t);manor(s,740,560,1.35,'#ddcfb2');meadow(s,565,G2,41,300,t,'#a9ae70',amp=6);s.tree(140,600,440,12,LF,t);s.poplar(690,565,260,'#6f7a4e',5,t)
    g=ramp(t,0,2);person(s,lerp(980,880,g),672,250,-1,'coat','#8a5a3c','#d8cdb8','#4a3c34',hat='tricorne',cape='#5a4a44',R=(.24,.62+.03*math.sin(t*1.3)),walk=t*4 if t<2 else None)
    k=ramp(t,3.2,4.2);p=person(s,470,690,350,1,'coat','#3f5f7c','#f0e4c4','#4a4650','wig',hat='tricorne' if t<99 else None,R=(.21-.02*k,.62+.10*k),L=(.14,.60+.1*k),nod=.5*k)
    c=s.c;x,y=p['R'];sheet(s,x+8,y-22,62,74,-.18+.03*math.sin(t*2),7,1,3)
    s.ell(x-4,y+12,8,8,'#a83238');birds(s,t,700,140,7,4)
# ---------- Jouffroy
JO=dict(dress='coat',c1='#3f5a78',c2='#f0e4c4',c3='#d0c4a8',hair='wig');FM=dict(dress='gown',c1='#e6dccc',c2='#d8a8a4',hair='#7a5236')
def jo1(s,t,u):
    s.bg([(0,'#c2d4da'),(.5,'#f7ebcd'),(1,'#bcb67e')]);clouds(s,t,8);s.hills(360,50,'#a3b2a0',61);s.hills(440,30,'#9cab78',62);s.church(420,560,1.55,'#d8c8a4','#8a5a48');s.house(1010,545,170,110);meadow(s,560,G2+['#e8c8c8'],63,340,t,'#b2b478',amp=6);s.poly([(330,570),(440,570),(780,720),(240,720)],'#dccba4',.9)
    s.tree(120,600,420,31,['#f0dada','#e8c4c4','#a9b56a'],t);s.tree(1190,620,400,32,['#f0dada','#e8c4c4','#a9b56a'],t)
    crowd(s,90,330,650,220,4,42,t,'coat',True);crowd(s,800,1130,660,225,5,43,t,'coat',True);w=t*3;x=470+t*13;y=650+t*3;z=250+t*7
    person(s,x+z*.33,y,z,1,**FM,hat='veil',hatc='#f8f4ea',R=(.10,.62),L=(-.12,.56),walk=w,sway=.3);person(s,x,y,z*1.05,1,**JO,R=(.2,.56),walk=w)
    s.ell(x+z*.44,y-z*.62,17,14,'#d8707a');s.ell(x+z*.40,y-z*.64,12,11,'#f0dcd0');s.petals(t,60,21,('#f0dada','#e8b4b8','#ffffff','#d8707a'))
def pyros(s,x,y,k,t):
    y+=3*math.sin(t*1.6);smoke(s,x+10*k,y-205*k,t,26,'#75707a',k*1.1,-1,.62)
    s.line([(x+10*k,y-30*k),(x+10*k,y-200*k)],'#3a3436',24*k);s.line([(x-6*k,y-200*k),(x+26*k,y-200*k)],'#3a3436',12*k)
    s.poly([(x-270*k,y-52*k),(x+250*k,y-52*k),(x+320*k,y-74*k),(x+260*k,y+18*k),(x-250*k,y+18*k)],'#8a6242',shade=.25);s.line([(x-268*k,y-46*k),(x+300*k,y-60*k)],'#d8b878',6*k)
    s.poly([(x-60*k,y-52*k),(x-60*k,y-100*k),(x+80*k,y-100*k),(x+80*k,y-52*k)],'#6a4a38',shade=.3)
    cx,cy,R=x-130*k,y-18*k,66*k
    for i in range(10):a=t*3+i*math.pi/5;s.line([(cx,cy),(cx+R*math.cos(a),cy+R*math.sin(a))],'#5a4030',6*k);s.line([(cx+R*math.cos(a-.12),cy+R*math.sin(a-.12)),(cx+R*math.cos(a+.12),cy+R*math.sin(a+.12))],'#4a3428',12*k)
    s.path([(cx+R*math.cos(a*.1),cy+R*math.sin(a*.1)) for a in range(63)]);s.col('#5a4030');s.c.set_line_width(5*k);s.c.stroke()
    for i in range(9):r=random.Random(i);q=(t*2+i/9)%1;s.ell(cx-60*k-q*70*k,cy+36*k-30*math.sin(q*3.1)*k,9,6,'#f4f2ea',.9)
    s.line([(x+215*k,y-56*k),(x+215*k,y-170*k)],'#5a4434',5*k);s.poly([(x+215*k,y-168*k),(x+150*k+5*math.sin(t*5),y-160*k),(x+152*k,y-128*k+4*math.sin(t*4)),(x+215*k,y-132*k)],'#f0e8d6')
def jo2(s,t,u):
    s.bg([(0,'#bcd0dc'),(.45,'#f6ead0'),(1,'#8aa4ac')]);clouds(s,t,18);s.hills(300,70,'#a3b09c',71)
    r=random.Random(12)
    for i in range(22):s.house(-10+i*60,408+r.uniform(-6,6)-(40 if i%4==1 else 0),r.uniform(50,64),r.uniform(60,120),r.choice(['#dcc8a4','#d2b48c','#e2d4b4','#c8a888']),r.choice(['#94543f','#8a6250']),20,3,door=False)
    s.church(560,404,.62);s.line([(0,416),(W,416)],'#a89878',20)
    for i in range(46):x=i*28+6;q=random.Random(i);yy=412-(7*abs(math.sin(t*6+i)) if i%3==0 else 0);s.line([(x,yy),(x,yy-22)],q.choice(['#7c5b52','#5e6b7c','#8a7d5e','#a84a4a','#5f7060']),11);s.ell(x,yy-30,5.5,6.5,SK);i%3==0 and s.line([(x,yy-18),(x+7,yy-44-4*math.sin(t*8+i))],'#6a5a50',4)
    s.water(428,H,'#c2d2d0','#6a93a2',t,25,220);pyros(s,170+t*52,560,.95,t)
    s.poly([(0,H),(0,690),(1280,676),(1280,H)],'#8a8a5a')
    birds(s,t,850,130,7,3)
def jo3(s,t,u):
    s.bg([(0,'#8c98b4'),(.48,'#f6c890'),(1,'#7a8a96')]);s.glow(820,330,420,'#fcd894',.9);s.hills(360,34,'#8f8c8c',81);s.water(390,600,'#f0cc98','#7a8c9c',t,26,150);pyros(s,900+t*20,450,.38,t);meadow(s,590,['#8d8450','#b7a565','#6f6a44'],82,260,t,'#8f8654',amp=8);s.tree(100,640,520,33,LF,t)
    person(s,520,700,380,1,**JO,hat='tricorne',R=(.24,.80+.02*math.sin(t*2)),L=(-.1,.5));person(s,410,702,356,1,**FM,hat='cap',hatc='#f3ecdc',R=(.22,.62),L=(.1,.5),sway=.3+.2*math.sin(t));s.petals(t,12,22)
# ---------- communion secrete
def nuit(s,t,y=0):
    s.bg([(0,'#39435f'),(.55,'#6d7690'),(1,'#4a5266')]);r=random.Random(3)
    for i in range(40):s.ell(r.uniform(0,W),r.uniform(0,330),2.6,2.6,'#f4ecd0',.5+.4*math.sin(t*2+i))
    s.glow(1010,130,170,'#f3ecd0',.6);s.ell(1010,130,34,34,'#f6f0da')
def co1(s,t,u):
    nuit(s,t);s.hills(400,50,'#4c566c',91);s.hills(480,24,'#48525f',92);manor(s,830,560,1.15,'#7f7f86','#454c60',True);s.glow(960,500,260,'#f0bc60',.35);s.hills(570,12,'#4d5852',93);s.dabs(0,W,580,H,['#5f6b60','#424c4c','#75806c'],380,94,wind=.15,t=t);s.poly([(0,690),(780,575),(840,580),(200,720),(0,720)],'#7c7a70',.8);s.tree(180,600,460,14,None,t,.04,'#2c2c36')
    for i,(h,c,c2,d) in enumerate(((235,'#5a4a50','#8a8078','gown'),(150,'#6a6054','#9a9080','peasant'),(140,'#7a5a54','#a89a90','gown'),(156,'#4e5a66','#9a9080','peasant'))):
        x=520-i*105+t*19;y=652+i*13-t*3.0
        p=person(s,x,y,h,1,d,c,c2,'#3a3634','#4a382c',hat='cap',hatc='#cfc8b8' if d=='gown' else '#4a4640',R=(.2,.55) if i==0 else (.12,.5),walk=t*(3.5+i*.4))
        if i==0:s.glow(p['R'][0],p['R'][1]+18,120+6*math.sin(t*8),'#fbca6a',.8);s.poly([(p['R'][0]-9,p['R'][1]+8),(p['R'][0]+9,p['R'][1]+8),(p['R'][0]+9,p['R'][1]+34),(p['R'][0]-9,p['R'][1]+34)],'#fbe09a',line=2)
def co2(s,t,u):
    room(s,'#8f7c66','#5f4a3c',540,.6);s.poly([(120,560),(120,170),(280,170),(280,560)],'#4a382e');s.poly([(560,180),(740,180),(740,370),(560,370)],'#4a3c3a');[s.line([(560,190+i*20),(740,190+i*20)],'#5f4c44',9) for i in range(10)]
    table(s,830,1110,490,160,'#6a4c38');s.poly([(822,482),(1118,482),(1126,560),(814,560)],'#ece2cc',shade=.3);candle(s,860,482,t,1.1);candle(s,1080,482,t+1,1.1);s.line([(970,480),(970,392)],'#c8a048',8);s.line([(945,418),(995,418)],'#c8a048',8)
    k=.5+.5*math.sin(t*.9);person(s,790,672,350,-1,'robe','#ece4d2','#ece4d2','#c89a3c','#8a8078',R=(.20+.05*k,.70-.05*k),L=(.16,.66),nod=.5,lean=.05)
    for i in range(4):
        x=560-i*108;c=['#5e6b7c','#e9e2d2','#7a6450','#e4dcca'][i];g=i%2
        s.poly([(x-34,690),(x-30,600),(x+8,560),(x+30,600),(x+26,650),(x-40,692)],c,smooth=True,shade=-.3);s.line([(x-30,682),(x-78,690)],mix(c,'#2a2228',.3),30);p=(x+44,600);s.line([(x+4,588),(x+20,616),p],mix(c,'#2a2228',.15),18);s.ell(p[0]+3,p[1]-6,9,12,SK)
        s.ell(x+10,540+3*math.sin(t+i),23,27,SK);s.poly([(x+18,518),(x-6,508),(x-20,532),(x-14,566),(x-2,545)],'#f0e8d8' if g else ['#6a4a34','','#4a3428',''][i],smooth=True);s.ell(x+22,540+3*math.sin(t+i),3,3,'#2d211d')
    person(s,205,650,330,-1,'gown','#4f5a72','#b8a898',hair='#8a7060',hat='cap',hatc='#e9e0cc',R=(.16,.66),L=(.02,.5),nod=.1*math.sin(t));s.glow(970,430,520,'#f6cf7a',.22)
def co3(s,t,u):
    g=ramp(u,0,.8);s.bg([(0,mix('#5a6688','#b9cbd8',g)),(.5,mix('#c8a094','#fbe4b0',g)),(1,mix('#5f6a62','#b4b67c',g))]);s.glow(420,360,60+400*g,'#fde0a0',.9);s.hills(390,50,mix('#5a6478','#a0ae9c',g),91);s.hills(470,24,mix('#56605e','#a0aa74',g),92);manor(s,830,560,1.15,mix('#8f8c8c','#e0d2b4',g),'#75798a',g<.5);meadow(s,565,G2 if g>.4 else ['#6f7a64','#56604e','#8a9070'],93,420,t,mix('#5a6656','#aab070',g),amp=8);s.tree(150,610,470,14,['#f0dada','#a9b56a','#c8d088'],t,.04)
    for i in range(4):person(s,760-i*92-t*26,664+i*8,[156,142,150,138][i],-1,['peasant','gown'][i%2],['#6a6054','#efe6d6','#4e5a66','#e9dccb'][i],'#d8cdb8','#4a4640','#5a4030',hat='cap' if i%2 else None,hatc='#f6f0e2',R=(.12,.5+.2*max(0,math.sin(t*3+i))),walk=t*5+i)
    birds(s,t,400,180,9,3)
# ---------- Aranc 1789
AU2=dict(dress='coat',c1='#54687c',c2='#efe4ca',c3='#6a5a48',hair='#5a3e2a');AG=dict(dress='gown',c1='#b8545a',c2='#f0e6d2',hair='#6a4630')
def aranc(s,t):
    s.bg([(0,'#bfd2da'),(.48,'#f6ebcc'),(1,'#b9b578')]);clouds(s,t,28);s.hills(300,70,'#a0b0a8',101);s.hills(380,50,'#86a07c',102)
    r=random.Random(2)
    for x in range(-20,1300,34):s.poly([(x,410),(x+17,410-r.uniform(50,95)),(x+34,410)],r.choice(['#6d8468','#7c9070','#5f7860']),.8)
    s.hills(450,16,'#a8b072',103)
def ar1(s,t,u):
    aranc(s,t);s.house(80,560,190,120,'#cbb894','#8a6250',72,3);s.house(300,545,140,95,'#d6c6a2','#7f5a4c',58,2);s.church(900,560,1.35,'#d2c4a4','#80604f');s.house(1130,556,150,100,'#cdbb98','#8a6250',60,2);meadow(s,560,G2,104,330,t,'#b0b274',amp=6);s.poly([(860,566),(910,566),(560,720),(120,720)],'#dccca4',.9)
    q=.5*math.sin(t*4);s.ell(873+10*q,322,12,14,'#c89a3c')
    w=t*3.5;x=700-t*20;f=person(s,x-150,690,245,-1,'peasant','#8d7a58',c3='#5a4c40',hat='broad',hatc='#6a5a44',R=(.13,.80+.02*math.sin(t*9)),L=(.2,.80),walk=w)
    h=f['head'];s.ell(h[0]-22,h[1]+26,20,11,'#a0602f',1,.3);s.line([(h[0]-40,h[1]+20),(h[0]-68,h[1]+8)],'#5a3420',6);z=16*math.sin(t*9);s.line([(h[0]-46+z,h[1]-22),(h[0]-8+z*.4,h[1]+44)],'#3a2a20',3.5)
    person(s,x+88,686,262,-1,**AU2,hat='tricorne',R=(.16,.58),walk=w+.5);person(s,x,688,250,-1,**AG,hat='cap',hatc='#f8f2e4',R=(.14,.60),L=(-.15,.57),walk=w)
    s.ell(x-36,688-.60*250,14,12,'#e8c4c4')
    for i in range(6):person(s,x+185+i*62,680-i*9,236-i*8,-1,'gown' if i%2 else 'coat',['#6a5a50','#8a7a9a','#7a6a48','#5f7060','#8a5a4a','#a89060'][i],'#e4dcc8','#4b4038','#6a5040',hat='cap' if i%2 else 'tricorne',hatc='#ece5d6' if i%2 else '#3b3230',R=(.12,.52+(.45*max(0,math.sin(t*2+i)) if i%3==0 else 0)),walk=w+i)
    s.petals(t,24,31)
def ar2(s,t,u):
    s.bg([(0,'#8a6e52'),(1,'#5f4838')]);c=s.c;c.save();c.translate(600,380);c.rotate(-.05)
    s.poly([(-470,-280),(0,-262),(0,300),(-480,285)],'#efe4c6',shade=.25);s.poly([(0,-262),(470,-285),(485,280),(0,300)],'#f5ecd2',shade=-.2);s.line([(0,-262),(0,300)],'#8a7456',5)
    r=random.Random(8)
    def word(x,y,q,a=1,w=3.6):s.line([(x+q*i/8,y+(-1)**i*r.uniform(3,8)-(10 if r.random()<.2 else 0)) for i in range(9)],'#54402f',w,a,True)
    for i in range(14):
        x=-430
        while x<-80:q=r.uniform(26,66);word(x,-225+i*35,q,.8,3);x+=q+12
    tot=ramp(t,.4,7.4)*11.6;pen=(60,-200)
    for i in range(9):
        x=50;yy=-215+i*42
        k=tot-i if i<6 else (tot-6-(i-6)*1.7)/1.5
        if i<6:
            while x<420:
                q=r.uniform(26,66)
                if (x-50)/370<k:word(x,yy,q);pen=(x+q,yy)
                x+=q+12
        else:
            x0=[70,250,140][i-6];y0=[90,100,190][i-6];pts=[(x0+j*7,y0+26*math.sin(j*1.15+i)*math.exp(-j*.03)-(j%6==0)*14) for j in range(20)]+[(x0+165,y0+34),(x0+20,y0+36)]
            n=int(max(0,min(1,k))*len(pts))
            if n>1:s.line(pts[:n],'#3f2c22',5,1,True);pen=pts[n-1]
    c.restore();ca,sa=math.cos(-.05),math.sin(-.05);px=600+pen[0]*ca-pen[1]*sa;py=380+pen[0]*sa+pen[1]*ca
    s.line([(px+540,py+810),(px+105,py+90)],'#54687c',92);s.line([(px+140,py+148),(px+108,py+92)],'#efe6d2',88);s.ell(px+72,py+48,52,38,SK,1,.8);s.line([(px+66,py+22),(px+26,py-4),(px+14,py-6)],SK,24,1,True);s.line([(px+58,py+48),(px+26,py+18)],mix(SK,'#a8705a',.3),22);quill(s,(px,py),3.0,1)
def ar3(s,t,u):
    aranc(s,t);s.church(160,520,.9,'#d2c4a4','#80604f');s.house(1060,530,130,86);meadow(s,520,G2+['#e8c04a','#c86a7a'],105,460,t,'#aeb270',amp=8);s.tree(1010,570,400,41,LF,t)
    for i in range(10):
        a=i*2*math.pi/10+t*.55;x=600+330*math.cos(a);y=622+62*math.sin(a);z=205+34*math.sin(a);f=1 if math.sin(a)<0 else -1
        if math.sin(a)<0:_d(s,i,x,y,z,f,t)
    k=math.sin(t*2.2);person(s,555,652,262,1,**AU2,R=(.22,.86),L=(-.1,.56),walk=.6+.3*k,sway=k);person(s,672,654,250,-1,**AG,hat='cap',hatc='#f8f2e4',R=(.24,.90),L=(-.16,.5),sway=k,walk=t*3)
    for i in range(10):
        a=i*2*math.pi/10+t*.55;x=600+330*math.cos(a);y=622+62*math.sin(a);z=205+34*math.sin(a);f=1 if math.sin(a)<0 else -1
        if math.sin(a)>=0:_d(s,i,x,y,z,f,t)
    s.petals(t,30,33);birds(s,t,300,150,8,5)
def _d(s,i,x,y,z,f,t):person(s,x,y-7*abs(math.sin(t*4+i)),z,f,'gown' if i%2 else 'coat',['#6a5a50','#8a7a9a','#7a6a48','#c8905a','#8a5a4a','#5f7a84','#5e6b7c','#a8607a','#6a7a50','#d0a860'][i],'#efe6d2','#4b4038','#6a5040',hat='cap' if i%2 else 'broad',hatc='#f3ecdc' if i%2 else '#6a5a44',R=(.24,.74),L=(-.22,.72),walk=t*5+i)
# ---------- la plume 1635 / 1767
def fea(s,x,y,a,k=1):
    c=s.c;c.save();c.translate(x,y);c.rotate(a);s.poly([(-70*k,2),(-20*k,-15*k),(48*k,-11*k),(74*k,0),(44*k,11*k),(-24*k,13*k)],'#f8f3e6',smooth=True,line=2);s.line([(-92*k,4),(70*k,0)],'#8a7a66',3);[s.line([(q*k,0),((q+14)*k,-10*k)],'#b8aa94',1.6) for q in range(-30,50,14)];c.restore()
def pl1(s,t,u):
    room(s,'#b7a27e','#80664a',540,.35)
    def out():s.bg([(0,'#c4d2da'),(1,'#e8e4d8')]);s.hills(300,40,'#d8dce0',3)
    window(s,150,150,170,200,out);s.poly([(980,560),(980,230),(1210,230),(1210,560)],'#5a4a42');s.glow(1095,520,230+10*math.sin(t*8),'#f3a04a',.75);[s.ell(1060+i*17,530-16*abs(math.sin(t*7+i)),12,26+10*math.sin(t*9+i*2),'#ee9a3c') for i in range(5)]
    person(s,330,650,300,1,'peasant','#8a7a5c',c3='#5a4c40',hair='#8a6a48',beard='#8a6a48',R=(lerp(.10,.30,ramp(t,2.5,4.5)),lerp(.52,.72,ramp(t,2.5,4.5))),lean=.05)
    g=ramp(t,4.8,6.2);b=person(s,760,652,325,-1,'ruff','#40506e','#d8cdb8','#4a3a3a','#4a3428',cape='#54688a',beard='#4a3428',R=(lerp(.12,.36,ramp(t,3.8,5.2))-.12*g,.68+.08*g))
    chair(s,560,690,290,1);person(s,545,640,250,1,'robe','#2f2b33','#efe6d2','#4a4450','#8a8078',hat='beret',hatc='#22202a',sit=True,R=(.30,.66),nod=.5);table(s,480,690,544,120);sheet(s,600,530,100,18,0,1)
    a0=(330+.30*300,650-.72*300);fx=lerp(a0[0]+30,b['R'][0]-20,g);fy=lerp(a0[1]-10,b['R'][1]-14,g)-26*math.sin(g*math.pi)
    if t>2.6:fea(s,fx,fy,-.5+.1*math.sin(t*2),.9)
def pl2(s,t,u):
    aranc(s,t);s.church(780,540,1.1,'#d2c4a4','#80604f');s.house(1020,545,150,95,'#cbb894','#8a6250',58,2);s.house(560,535,120,80,'#d6c6a2','#7f5a4c',50,2)
    k=t;cols=[['#e6e6e2','#c8d0d4','#f4f2ea'],G2+['#e0b84a'],AU+['#b7a565'],G2+['#c86a7a','#e8c04a']];z=min(3.999,u*4);i=int(z);meadow(s,545,cols[i],110,520,t,mix(['#dcdcd4','#a8b06c','#b49a5a','#a8b06c'][i],['#a8b06c','#b49a5a','#a8b06c','#a8b06c'][i],ramp(z-i,.6,1)),amp=8)
    s.tree(190,600,420,51,[None,['#f0dada','#a9b56a'],AU,LF][i] ,t);fea(s,180+t*92,330+80*math.sin(t*1.1)-t*3,.35*math.sin(t*1.5),1.5);birds(s,t,500,150,6,8)
def pl3(s,t,u):
    room(s,'#d2c09a','#9a7c5a',530,.08)
    def out():aranc(s,t);s.church(300,400,.6)
    window(s,250,120,290,260,out);s.poly([(850,140),(1130,140),(1130,340),(850,340)],'#46504a',line=6);r=random.Random(3)
    for i in range(4):
        x=880
        while x<1090:q=r.uniform(20,54);s.line([(x+q*j/6,180+i*42+(-1)**j*7) for j in range(7)],'#ece8da',4,ramp(t,1+i,1.8+i),True);x+=q+14
    person(s,1010,640,340,-1,'robe','#2f2b30','#efe6d2','#4a4450','#8a8078',R=(.10+.08*math.sin(t*1.3),.84),L=(.1,.55))
    fx=lerp(330,560,ramp(t,.5,5));fy=lerp(260,545,ramp(t,.5,5))+18*math.sin(t*2)*(1-ramp(t,4,5))
    for i,x in enumerate((160,400,640)):
        person(s,x,700,235,1,['peasant','gown','peasant'][i],['#7a6a50','#a85a5a','#5e6b7c'][i],'#efe6d2','#4a4038',['#6a4a34','#8a5a36','#3a2c24'][i],hat='cap' if i==1 else None,hatc='#f3ecdc',sit=True,R=(.30+(.02*math.sin(t*5+i)),.665 if not(i==1 and t>5) else .76),nod=.4-.5*(i==1)*ramp(t,3,4.5));table(s,x+38,x+165,602,100);sheet(s,x+100,590,74,14,0,1);i!=1 and quill(s,(x+75+5*math.sin(t*5+i),589),.6)
    fea(s,fx-20*ramp(t,5,6)-38*ramp(t,5,6),fy+8,.2*math.sin(t*2)-.9*ramp(t,5,6),1.05)
# ---------- les grues
def crane(s,x,y,h,reach,t,c='#d8a23c',build=1,sw=1,load=None,k=1):
    d=mix(c,'#4a3420',.45);n=int(h/34);m=int(n*min(1,build*1.7));w=13*k
    for i in range(m):
        a=y-i*h/n;b=y-(i+1)*h/n;s.line([(x-w,a),(x-w,b)],c,5*k);s.line([(x+w,a),(x+w,b)],c,5*k);s.line([(x-w,a),(x+w,b)],d,3*k);s.line([(x+w,a),(x-w,b)],d,3*k)
    q=max(0,min(1,(build-.55)/.45))
    if q>0:
        top=y-h;L=reach*q;s.line([(x,top),(x,top-60*k)],c,7*k);s.line([(x-w,top),(x-w-L*.28,top)],c,8*k);s.line([(x+sw*w,top),(x+sw*L,top)],c,5.5*k);s.line([(x,top-26*k),(x+sw*L*.97,top-15*k)],c,4.5*k);nn=int(L/30)
        for i in range(nn):a=x+sw*i*L/nn;b=x+sw*(i+1)*L/nn;s.line([(a,top),((a+b)/2,top-22*k),(b,top)],d,3*k)
        s.line([(x,top-60*k),(x+sw*L*.7,top-18*k)],d,2.5*k);s.line([(x,top-60*k),(x-sw*L*.27,top)],d,2.5*k);s.poly([(x-sw*L*.2,top-2),(x-sw*L*.29,top-2),(x-sw*L*.29,top+36*k),(x-sw*L*.2,top+36*k)],'#7a756c')
        s.poly([(x+sw*w,top+4),(x+sw*(w+30*k),top+4),(x+sw*(w+26*k),top+36*k),(x+sw*w,top+36*k)],'#5a6a78')
        if q>=1 and load is not None:
            lx=x+sw*L*(.55+.28*math.sin(t*.5));ly=lerp(y-20,top+90*k,load);s.line([(lx,top),(lx,ly)],'#4a4644',2.5);s.poly([(lx-34*k,ly),(lx+34*k,ly),(lx+34*k,ly+16*k),(lx-34*k,ly+16*k)],'#a8705a')
def gr1(s,t,u):
    room(s,'#d0c4a8','#94785a',560,.05)
    def out():s.bg([(0,'#b8ccd8'),(.5,'#f4ead0'),(1,'#7fa2ae')]);alps(s,290,1.1,'#94a6b8',37);s.water(300,420,'#b8d0d4','#6f9aac',t,31,60)
    window(s,120,110,420,300,out,'#8a7a64',3)
    c=s.c;s.poly([(640,560),(610,250),(1130,190),(1170,520)],'#f7f0dc',line=5,shade=.1)
    for i in range(7):s.line([(625+i*78,262-i*9),(652+i*76,556-i*5)],'#c8d4d8',2,.7);s.line([(616+i*4,290+i*42),(1134+i*5,232+i*44)],'#c8d4d8',2,.7)
    k=ramp(t,.6,8.4);segs=[((720,520),(720,300)),((744,518),(744,298))]
    for i in range(6):segs+=[((720,520-i*36),(744,484-i*36))]
    segs+=[((690,300),(1100,262)),((732,300),(732,252)),((732,274),(1090,248))]
    for i in range(9):a=750+i*38;segs+=[((a,295-i*3.6),(a+19,271-i*2.6)),((a+19,271-i*2.6),(a+38,292-i*3.6))]
    n=k*len(segs);pen=segs[0][0]
    for i,(a,b) in enumerate(segs):
        q=max(0,min(1,n-i))
        if q>0:pen=(lerp(a[0],b[0],q),lerp(a[1],b[1],q));s.line([a,pen],'#33507a',4.5)
    px,py=pen;s.line([(px+6,py+4),(px+44,py-34)],'#c8883c',8)
    s.line([(620,730),(lerp(620,px,.5)-10,lerp(730,py,.5)+70),(px+26,py+26)],'#5a6474',46,1,True);s.line([(px-4,py+58),(px+20,py+24)],'#f0e8d8',36);s.ell(px+20,py+14,24,18,SK)
    s.poly([(330,740),(350,560),(420,500),(560,505),(640,580),(670,740)],'#5a6474',smooth=True,shade=.3);s.line([(490,520),(500,470)],SK,44);s.ell(505,425,50,60,SK);s.poly([(545,392),(500,356),(448,384),(446,450),(478,470),(490,420)],'#4a382c',smooth=True);s.ell(530,440,16,20,SK)
def gr2(s,t,u):
    s.bg([(0,'#b4c9d6'),(.55,'#f6e8c8'),(1,'#c4b48c')]);clouds(s,t,38,7);alps(s,420,1.1,'#a6b4c4',39);s.hills(480,26,'#98a684',40);s.hills(570,8,'#c0ae84',41);s.dabs(0,W,590,H,['#b09a70','#d4c498','#98845e'],220,42)
    fl=int(1+ramp(t,4.5,10.5)*5)
    for f in range(fl):
        y=600-f*52;s.line([(690,y),(1090,y)],'#cfc4ae',13);[s.line([(704+i*93,y),(704+i*93,y-46)],'#b4a890',10) for i in range(5)]
    crane(s,420,622,440,620,t,build=ramp(t,.2,4.2),load=.5+.45*math.sin(t*.9-1))
    for i in range(6):person(s,[120,210,330,560,1150,1210][i],[684,700,690,694,680,698][i],[150,158,150,160,150,156][i],[1,1,1,1,-1,-1][i],'modern',['#5a6a80','#7a6a50','#4f6078','#8a7a5a','#5a6a80','#6a5a50'][i],c3='#3f4450',hat='beret',hatc=['#3a3a44','#d8b04a'][i%2],R=(.2,.6+.3*max(0,math.sin(t*2+i))) if i%2 else (.12,.5),walk=t*3 if i in(1,3) else None)
    birds(s,t,700,120,6,5)
def gr3(s,t,u):
    s.bg([(0,'#7c86a4'),(.5,'#f3b478'),(1,'#8a7a78')]);s.glow(660,420,460,'#fcd48c',.9);birds(s,t,250,200,9,8);r=random.Random(6)
    for i in range(20):h=r.uniform(50,190);x=i*68-20;s.poly([(x,600),(x,600-h),(x+56,600-h),(x+56,600)],mix('#8a7c88','#b09088',r.random()),.95)
    for x,z,c in((300,1.0,'#5f8a7a'),(372,1.35,'#b85a4a'),(446,.95,'#d0a040')):s.poly([(x-20*z,600),(x-20*z,600-130*z),(x+20*z,600-130*z),(x+20*z,600)],'#d8b89a',shade=.4);s.poly([(x-25*z,600-128*z),(x-28*z,600-156*z),(x,600-204*z),(x+28*z,600-156*z),(x+25*z,600-128*z)],c,smooth=True,shade=.3)
    for i,(x,h,R,sw,k) in enumerate(((150,330,300,1,.75),(560,430,360,1,.95),(860,300,280,-1,.7),(1010,480,420,-1,1.05),(1180,350,260,-1,.8))):crane(s,x,612,h,R*(.72+.28*math.cos(t*.35+i)),t,'#c89038',build=ramp(t,i*.6,i*.6+2.6),sw=sw,load=.6,k=k)
    s.hills(620,8,'#6f6460',43);person(s,640,704,250,1,'modern','#4a5468',c3='#34343e',hair='#4a382c',R=(.1,.5),L=(-.05,.5))
F={'philibert':[(ph1,10),(ph2,11),(ph3,9)],'duel':[(du1,9),(du2,13),(du3,8)],'foire':[(fo1,9),(fo2,11),(fo3,10)],'abeilles':[(ab1,11),(ab2,10),(ab3,9)],'rousseau':[(ro1,12),(ro2,10),(ro3,8)],'voltaire':[(vo1,10),(vo2,10),(vo3,10)],'pyroscaphe':[(jo1,10),(jo2,13),(jo3,7)],'communion':[(co1,11),(co2,12),(co3,7)],'aranc':[(ar1,12),(ar2,8),(ar3,10)],'plume':[(pl1,10),(pl2,11),(pl3,9)],'grues':[(gr1,10),(gr2,11),(gr3,9)]}
N1=crayon.noise(71,60)*.6+crayon.noise(72,18)*.4;N1=(N1-N1.min())/(N1.max()-N1.min())
PB=np.array([214,232,240],np.float32)
def draw(name,i):
    T=i/FPS;t0=0
    for fn,d in F[name]:
        if T<t0+d or fn is F[name][-1][0]:break
        t0+=d
    t=T-t0;s=C();random.seed(1);fn(s,t,t/d);a=s.arr()
    f0=1.9 if t0==0 else 1.0;f1=2.2 if fn is F[name][-1][0] else 1.0
    k=min(ramp(t,-.15,f0),1-ramp(t,d-f1,d+.05))
    if k<1:
        m=np.clip((k*1.35-N1)/.35,0,1)[...,None];a=(PB*(1-m)+a*m).astype(np.uint8)
    return a
def job(a):return crayon.frame((draw(*a),a[1])).tobytes()
if __name__=='__main__':
    n=sys.argv[1]
    if n=='sheet':
        # planche de controle: 3 instants par film
        fs=[(k,int(FPS*(sum(x[1] for x in F[k][:j])+F[k][j][1]*q))) for k in sys.argv[2:] for j,q in((0,.6),(1,.55),(2,.6))]
        with Pool(4) as p:im=[np.frombuffer(b,np.uint8).reshape(H,W,3) for b in p.map(job,fs)]
        im=[cv2.resize(x,(640,360),interpolation=cv2.INTER_AREA) for x in im];cv2.imwrite('sheet.jpg',np.vstack([np.hstack(im[i:i+3]) for i in range(0,len(im),3)]),[1,90]);sys.exit()
    tot=int(FPS*sum(x[1] for x in F[n]));o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','12','-preset','veryfast','-pix_fmt','yuv420p',f'{n}.mkv'],stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(job,[(n,i) for i in range(tot)],chunksize=4):o.stdin.write(b)
    o.stdin.close();o.wait();print(n,tot)
