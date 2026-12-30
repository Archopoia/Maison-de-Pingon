from kit import *
G1=['#8f8a55','#c9b676','#6f7a4e','#d8cfa8'];G2=['#6f8a4c','#a9b56a','#d6cf8a','#587043'];LF=['#7f8a4c','#a6a55e','#5f6f45'];AU=['#b8763a','#d0a04a','#9a5a34']
def meadow(s,y,cols,seed=2,n=420,t=0,base='#b7ab7c',dx=0,amp=16):
    s.hills(y,amp,base,seed,dx);s.dabs(-20,W,y+18,H,cols,n,seed,wind=.18,t=t)
def alps(s,y,k=1,c='#a9b4c4',seed=3,dx=0):
    r=random.Random(seed);p=[(-40+dx,H)];q=[]
    x=-60
    while x<W+100:
        h=r.uniform(60,190)*k;p.append((x+dx,y-h));q.append((x+dx,y-h));x+=r.uniform(50,110);p.append((x+dx,y-h*r.uniform(.35,.6)));x+=r.uniform(40,80)
    p+=[(W+140,H)];c=mix(c,PAPER,.24);s.poly(p,c,shade=.10)
    for a,b in q:s.poly([(a,b),(a-26*k,b+44*k),(a-6,b+32*k),(a+10,b+48*k),(a+30*k,b+42*k)],'#f3f1ea',.9)
def clouds(s,t,seed=1,n=5,c='#fbf7ec',y=(60,210),a=.6):
    r=random.Random(seed)
    for _ in range(n):
        x=(r.uniform(-100,W)+t*9)%(W+300)-150;yy=r.uniform(*y)
        for k in range(6):s.ell(x+r.uniform(-90,90),yy+r.uniform(-14,14),r.uniform(40,85),r.uniform(12,26),c,a*.6)
def birds(s,t,x,y,n=7,seed=1,c='#4a4644',k=1):
    r=random.Random(seed)
    for i in range(n):
        a=x+r.uniform(-150,150)+t*32;b=y+r.uniform(-60,60)-t*5;w=.6*math.sin(t*7+i*1.7);z=13*k*r.uniform(.7,1.2)
        s.line([(a-z,b-z*w),(a,b),(a+z,b-z*w)],c,3*k)
def room(s,wall='#cdbf9f',floor='#a48c6a',y=520,dark=0):
    s.bg([(0,mix(wall,'#3a3038',.25+dark*.4)),(y/H-.001,mix(wall,'#3a3038',dark*.5)),(y/H,mix(floor,'#2a2228',dark*.5)),(1,mix(floor,'#2a2228',.15+dark*.4))])
    for i in range(-3,12):s.line([(640+(i-4.5)*120,y),(640+(i-4.5)*250,H)],mix(floor,'#3a2c24',.4),3,.5)
def window(s,x,y,w,h,out,frame='#6b5745',bars=2):
    c=s.c;c.save();c.new_path();c.rectangle(x,y,w,h);c.clip();out();c.restore()
    s.line([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)],frame,12)
    for i in range(1,bars):s.line([(x+w*i/bars,y),(x+w*i/bars,y+h)],frame,6)
    for i in range(1,3):s.line([(x,y+h*i/3),(x+w,y+h*i/3)],frame,5)
def table(s,x0,x1,y,h=150,c='#7a5a40'):
    for x in (x0+26,x1-26):s.line([(x,y),(x,y+h)],mix(c,'#221814',.3),16)
    s.poly([(x0,y-9),(x1,y-9),(x1+8,y+13),(x0-8,y+13)],c,shade=.3)
def chair(s,x,y,h,f=1,c='#5a4032'):
    for u in (-.13,.14):s.line([(x+f*u*h,y),(x+f*u*h,y-.24*h)],c,9)
    s.line([(x-f*.15*h,y-.235*h),(x+f*.16*h,y-.235*h)],c,13);s.line([(x-f*.14*h,y-.24*h),(x-f*.18*h,y-.72*h)],c,11)
def candle(s,x,y,t,k=1,g=1):
    s.glow(x,y-52*k,(230+12*math.sin(t*9))*k,'#f6cf7a',.55*g);s.line([(x,y),(x,y-34*k)],'#f0e8d0',10*k)
    f=math.sin(t*11)*2;s.ell(x+f*.5,y-48*k,5*k,13*k,'#f2a83c');s.ell(x,y-45*k,3*k,7*k,'#fff3c4')
def quill(s,p,k=1,f=1,c='#f2ead8'):
    x,y=p;s.poly([(x,y),(x+f*10*k,y-24*k),(x+f*42*k,y-78*k),(x+f*30*k,y-24*k),(x+f*8*k,y-8*k)],c,smooth=True,line=1.2)
def sheet(s,x,y,w=54,h=68,r=0,n=6,wr=1,seed=0):
    c=s.c;c.save();c.translate(x,y);c.rotate(r);s.poly([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],'#f3ead2',line=1.5)
    rr=random.Random(seed)
    for i in range(int(n*wr)):
        yy=-h/2+h*(i+1)/(n+1);s.line([(-w*.38,yy),(-w*.38+w*.76*rr.uniform(.7,1),yy)],'#5a4a44',2.2,.75)
    c.restore()
def castle(s,x,y,k=1,c='#b9ab91',r='#7a5a50'):
    s.poly([(x,y),(x,y-90*k),(x+150*k,y-90*k),(x+150*k,y)],c,shade=.3);s.poly([(x-6*k,y-88*k),(x+30*k,y-135*k),(x+120*k,y-135*k),(x+156*k,y-88*k)],r,shade=.3)
    for u in (-18,140):s.poly([(x+u*k,y+6*k),(x+u*k,y-125*k),(x+(u+34)*k,y-125*k),(x+(u+34)*k,y+6*k)],mix(c,'#8a7c68',.2),shade=.4);s.poly([(x+(u-6)*k,y-123*k),(x+(u+17)*k,y-180*k),(x+(u+40)*k,y-123*k)],r,shade=.4)
    for i in range(4):s.poly([(x+(34+26*i)*k,y-66*k),(x+(44+26*i)*k,y-66*k),(x+(44+26*i)*k,y-46*k),(x+(34+26*i)*k,y-46*k)],'#4c4a50')
def manor(s,x,y,k=1,c='#d9ccb0',r='#75798a',lit=False):
    s.poly([(x,y),(x,y-130*k),(x+300*k,y-130*k),(x+300*k,y)],c,shade=.25);s.poly([(x-8*k,y-128*k),(x+34*k,y-190*k),(x+266*k,y-190*k),(x+308*k,y-128*k)],r,shade=.3)
    s.poly([(x+110*k,y-128*k),(x+150*k,y-165*k),(x+190*k,y-128*k)],mix(c,'#ffffff',.2))
    for j in range(2):
        for i in range(7):
            u=x+(22+40*i)*k;v=y-(112-58*j)*k
            if j==1 and i==3:s.poly([(u,y),(u,v),(u+20*k,v),(u+20*k,y)],'#5a4638')
            else:s.poly([(u,v+34*k),(u,v),(u+17*k,v),(u+17*k,v+34*k)],'#efc05e' if lit else '#5c6270')
def smoke(s,x,y,t,n=22,c='#8b868a',k=1,wind=-1,a=.5):
    for i in range(n):
        u=((i/n)+t*.12)%1;r=random.Random(i);s.ell(x+wind*u*300*k+r.gauss(0,16)*u,y-u*150*k-r.random()*30*u,(12+60*u)*k,(10+38*u)*k,mix(c,'#efe8d8',u*.8),a*(1-u))
def bees(s,t,cx,cy,rad,n=26,seed=1,k=1):
    r=random.Random(seed)
    for i in range(n):
        a=r.random()*6.3;q=r.uniform(.6,1.8)*r.choice([1,-1]);R=rad*r.uniform(.25,1)
        x=cx+R*math.cos(a+t*q)+14*math.sin(t*5+i);y=cy+R*.55*math.sin(a*1.3+t*q*1.2)+9*math.cos(t*6+i)
        z=k*r.uniform(.8,1.3);s.ell(x-3*z,y-6*z,7*z,4*z,'#f7f4ea',.85,.5);s.ell(x+4*z,y-6*z,7*z,4*z,'#f7f4ea',.85,-.5)
        s.ell(x,y,8.5*z,5.5*z,'#d99a2b');s.line([(x-1*z,y-4*z),(x-1*z,y+4*z)],'#3a2818',2.6*z);s.line([(x+4*z,y-3*z),(x+4*z,y+3*z)],'#3a2818',2.4*z)
def hive(s,x,y,k=1):
    for i in range(7):s.ell(x,y-i*13*k,(44-i*i*.95)*k,12*k,mix('#c99a4e','#8a6230',(i%2)*.4))
    s.ell(x,y-9*k,8*k,7*k,'#3a2818')
def ship(s,x,y,k,t,c='#6a4a38'):
    b=4*math.sin(t*1.1+x);y+=b;s.poly([(x-90*k,y-28*k),(x+90*k,y-34*k),(x+66*k,y+10*k),(x-70*k,y+10*k)],c,shade=.3)
    for u,h in ((-45,150),(5,185),(52,140)):
        s.line([(x+u*k,y-28*k),(x+u*k,y-h*k)],'#4a3a30',5*k)
        for a,z in ((.42,30),(.72,22)):
            v=y-h*a*k;s.poly([(x+(u-z)*k,v-24*k),(x+(u+z)*k,v-24*k),(x+(u+z+8)*k,v+18*k),(x+(u-z+7)*k,v+18*k)],'#efe6d2',smooth=False,shade=.2)
def rider(s,x,y,h,f,t,coat='#4e648c',horsec='#6e5140',hat='tricorne',cape=None,gal=True,dress='coat',hair='#5a4030',beard=None,sp=9):
    Q=horse(s,x,y,h,f,t*sp,horsec,gal);p=Q(-.02,.80);ph=h*1.12
    # cavalier: corps assis, jambe devant le flanc
    person(s,p[0],p[1]+.47*ph,ph,f,dress,coat,c3='#4b4038',hat=hat,cape=cape,hair=hair,beard=beard,R=(.20,.62),L=(.18,.60),sit=False,sway=.5+.3*math.sin(t*sp),lean=.12)
    horse_f=Q(-.45,.70)
    s.poly([Q(-.47,.70),Q(-.35,.80),Q(-.1,.77),Q(.1,.78),Q(.28,.83),Q(.42,.68),Q(.36,.50),Q(0,.45),Q(-.36,.50)],horsec,smooth=True,shade=-.25*f if f>0 else .25)
    s.line([Q(0,.80),Q(.10,.58),Q(.06,.36)],mix(coat,'#3b3028',.6),.075*h);s.line([Q(.06,.36),Q(.13,.35)],'#2b2422',.05*h)
    s.line([Q(.17,.95),Q(.45,.98),Q(.70,.92)],'#3a2c24',2.5)
