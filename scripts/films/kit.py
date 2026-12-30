import cairo,math,random,numpy as np,cv2
W,H=1280,720
PAPER=(.941,.910,.839)
def hexc(s):
    if isinstance(s,tuple):return s
    s=s.lstrip('#');return tuple(int(s[i:i+2],16)/255 for i in (0,2,4))
def mix(a,b,t):
    a,b=hexc(a),hexc(b);return tuple(x+(y-x)*t for x,y in zip(a,b))
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def ramp(t,a,b):return ease((t-a)/(b-a))
def lerp(a,b,t):return a+(b-a)*t
class C:
    def __init__(s):
        s.surf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H);s.c=cairo.Context(s.surf);s.c.set_line_cap(1);s.c.set_line_join(1)
    def arr(s):
        s.surf.flush();a=np.frombuffer(s.surf.get_data(),np.uint8).reshape(H,s.surf.get_stride()//4,4)
        return a[...,:3].copy()
    def col(s,c,a=1):s.c.set_source_rgba(*hexc(c),a)
    def bg(s,stops):
        g=cairo.LinearGradient(0,0,0,H)
        for p,c in stops:g.add_color_stop_rgb(p,*hexc(c))
        s.c.set_source(g);s.c.paint()
    def path(s,pts,close=True,smooth=False):
        c=s.c;c.new_path()
        if not smooth:
            c.move_to(*pts[0]);[c.line_to(*p) for p in pts[1:]]
            if close:c.close_path()
            return
        n=len(pts);g=(lambda i:pts[i%n]) if close else (lambda i:pts[max(0,min(n-1,i))])
        c.move_to(*pts[0])
        for i in range(n if close else n-1):
            p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
            c.curve_to(p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6,p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6,*p2)
        if close:c.close_path()
    def poly(s,pts,c,a=1,smooth=False,shade=0,line=0):
        s.path(pts,True,smooth);s.col(c,a)
        if shade or line:
            s.c.fill_preserve()
            if shade:
                xs=[p[0] for p in pts];g=cairo.LinearGradient(min(xs),0,max(xs),0)
                if shade>0:g.add_color_stop_rgba(.25,.1,.08,.12,0);g.add_color_stop_rgba(1,.1,.08,.12,shade)
                else:g.add_color_stop_rgba(0,.1,.08,.12,-shade);g.add_color_stop_rgba(.75,.1,.08,.12,0)
                s.c.set_source(g);s.c.fill_preserve() if line else s.c.fill()
            if line:s.c.set_line_width(line);s.col(mix(c,'#1a1410',.6),.8);s.c.stroke()
        else:s.c.fill()
    def line(s,pts,c,w,a=1,smooth=False):
        s.path(pts,False,smooth);s.col(c,a);s.c.set_line_width(w);s.c.stroke()
    def ell(s,x,y,rx,ry,c,a=1,rot=0):
        k=s.c;k.save();k.translate(x,y);k.rotate(rot);k.scale(max(rx,.01),max(ry,.01));k.new_path();k.arc(0,0,1,0,2*math.pi);k.restore();s.col(c,a);k.fill()
    def glow(s,x,y,r,c,a=1):
        g=cairo.RadialGradient(x,y,0,x,y,r);c=hexc(c);g.add_color_stop_rgba(0,*c,a);g.add_color_stop_rgba(1,*c,0);s.c.set_source(g);s.c.new_path();s.c.rectangle(x-r,y-r,2*r,2*r);s.c.fill()
    def haze(s,y0,y1,c=PAPER,a=1):
        g=cairo.LinearGradient(0,y0,0,y1);c=hexc(c);g.add_color_stop_rgba(0,*c,a);g.add_color_stop_rgba(1,*c,0);s.c.set_source(g);s.c.new_path();s.c.rectangle(0,min(y0,y1),W,abs(y1-y0));s.c.fill()
    # ---- nature
    def hills(s,y,amp,c,seed,dx=0,bot=H,wl=300,a=1):
        r=random.Random(seed);ph=[r.random()*7 for _ in range(4)]
        f=lambda x:y-amp*(.6*math.sin((x+dx)/wl+ph[0])+.3*math.sin((x+dx)/wl*2.3+ph[1])+.12*math.sin((x+dx)/wl*5.1+ph[2]))
        p=[(x,f(x)) for x in range(-20,W+41,20)];s.poly(p+[(W+40,bot),(-20,bot)],c,a);return f
    def dabs(s,x0,x1,y0,y1,cols,n,seed,l=26,w=5,ang=-1.05,a=.7,wind=0,t=0):
        r=random.Random(seed)
        for _ in range(n):
            x,y=r.uniform(x0,x1),r.uniform(y0,y1);k=ang+r.uniform(-.25,.25)+wind*math.sin(t*1.7+x/140);q=l*r.uniform(.5,1.3)
            s.line([(x,y),(x+q*math.cos(k),y+q*math.sin(k))],r.choice(cols),w*r.uniform(.5,1.2),a)
    def tree(s,x,y,h,seed,leaf=None,t=0,wind=.03,bark='#4d4038',dens=1):
        r=random.Random(seed);tips=[]
        def br(px,py,a,l,w,d):
            a2=a+wind*math.sin(t*1.3+d+x*.01)*(5-d)*.5
            qx,qy=px+l*math.cos(a2),py+l*math.sin(a2);s.line([(px,py),(qx,qy)],bark,max(w,1.2))
            if d<=2:tips.append((qx,qy))
            if d>0:
                for k in range(2 if d<4 else 3):br(qx,qy,a+r.uniform(-.6,.6),l*r.uniform(.62,.82),w*.62,d-1)
        br(x,y,-math.pi/2+r.uniform(-.1,.1),h*.3,h*.05,4)
        if leaf:
            for (px,py) in tips:
                for _ in range(int(2*dens)+1):
                    s.ell(px+r.gauss(0,h*.05),py+r.gauss(0,h*.04),h*r.uniform(.03,.06),h*r.uniform(.02,.04),r.choice(leaf),.75,r.uniform(-1,1))
    def poplar(s,x,y,h,c,seed=0,t=0):
        r=random.Random(seed+int(x))
        for i in range(26):
            u=i/26;s.ell(x+math.sin(t*1.2+u*2)*h*.02*u+r.gauss(0,h*.02),y-h*(.1+.9*u),h*.075*(1-u*.75)+2,h*.08,mix(c,r.choice(['#2d3a2c','#a9ab6a']),r.uniform(0,.35)),.8)
    def house(s,x,y,w,h,wall='#cdbd9f',roof='#8a5a48',rh=None,wins=2,seed=0,door=True,lit=False):
        rh=rh or h*.6
        s.poly([(x,y),(x,y-h),(x+w,y-h),(x+w,y)],wall,shade=.35)
        s.poly([(x-w*.07,y-h),(x+w*.12,y-h-rh),(x+w*.88,y-h-rh),(x+w*1.07,y-h)],roof,shade=.3)
        for i in range(wins):
            u=x+w*(i+1)/(wins+1);s.poly([(u-w*.045,y-h*.78),(u+w*.045,y-h*.78),(u+w*.045,y-h*.52),(u-w*.045,y-h*.52)],'#e9b95a' if lit else '#4c4a50')
        if door:s.poly([(x+w*.43,y),(x+w*.43,y-h*.36),(x+w*.57,y-h*.36),(x+w*.57,y)],'#4b3a30')
    def church(s,x,y,k=1,wall='#cfc2a8',roof='#77695f'):
        s.poly([(x,y),(x,y-110*k),(x+190*k,y-110*k),(x+190*k,y)],wall,shade=.3)
        s.poly([(x-8*k,y-108*k),(x+30*k,y-172*k),(x+175*k,y-172*k),(x+200*k,y-108*k)],roof,shade=.3)
        s.poly([(x-52*k,y),(x-52*k,y-215*k),(x+12*k,y-215*k),(x+12*k,y)],mix(wall,'#8f8374',.15),shade=.4)
        s.poly([(x-60*k,y-213*k),(x-20*k,y-315*k),(x+20*k,y-213*k)],roof,shade=.4)
        s.line([(x-20*k,y-315*k),(x-20*k,y-342*k)],'#3b3430',3*k);s.line([(x-28*k,y-332*k),(x-12*k,y-332*k)],'#3b3430',3*k)
        s.poly([(x-32*k,y-160*k),(x-32*k,y-188*k),(x-20*k,y-200*k),(x-8*k,y-188*k),(x-8*k,y-160*k)],'#3f3a3a')
        s.poly([(x-36*k,y),(x-36*k,y-48*k),(x-20*k,y-64*k),(x-4*k,y-48*k),(x-4*k,y)],'#43352c')
        for i in range(3):
            u=x+(50+50*i)*k;s.poly([(u-8*k,y-38*k),(u-8*k,y-74*k),(u,y-86*k),(u+8*k,y-74*k),(u+8*k,y-38*k)],'#565a66')
    def water(s,y0,y1,c1,c2,t,seed=1,n=130):
        g=cairo.LinearGradient(0,y0,0,y1);g.add_color_stop_rgb(0,*hexc(c1));g.add_color_stop_rgb(1,*hexc(c2));s.c.set_source(g);s.c.new_path();s.c.rectangle(0,y0,W,y1-y0);s.c.fill()
        r=random.Random(seed)
        for _ in range(n):
            u=r.random()**1.4;y=y0+u*(y1-y0);x=(r.uniform(-100,W+100)+t*(8+30*u)*r.choice([1,1,-1]))%(W+200)-100;l=(14+80*u)*r.uniform(.5,1.2)
            s.line([(x,y+2*math.sin(t*2+x)),(x+l/2,y-2-3*u),(x+l,y+2*math.sin(t*2+x))],r.choice([mix(c1,'#ffffff',.55),mix(c2,'#1f3345',.3),mix(c1,c2,.5)]),1.5+4*u,.7,True)
    def petals(s,t,n,seed,cols=('#c8505a','#dd8fa0','#7d67a8','#e8c9c9'),v=70):
        r=random.Random(seed)
        for _ in range(n):
            x=(r.uniform(0,W)+t*v*r.uniform(.6,1.4))%(W+60)-30;y=(r.uniform(0,H)+t*v*.35*r.uniform(-.6,1)+18*math.sin(t*2+r.random()*6))%H
            s.ell(x,y,9,5,r.choice(cols),.9,t*2+r.random()*6)
SK='#d9a988'
def ik(ax,ay,tx,ty,l1,l2,bend):
    dx,dy=tx-ax,ty-ay;d=max(1e-3,min(math.hypot(dx,dy),(l1+l2)*.999));b=math.atan2(dy,dx)
    k=math.acos(max(-1,min(1,(l1*l1+d*d-l2*l2)/(2*l1*d))));e=(ax+l1*math.cos(b+bend*k),ay+l1*math.sin(b+bend*k))
    return e,(ax+d*math.cos(b),ay+d*math.sin(b))
def person(s,x,y,h,f=1,dress='coat',c1='#5b6b86',c2='#d8cdb8',c3='#4b4038',hair='#5a4030',hat=None,hatc='#2f2a2a',R=(.16,.5),L=(.10,.48),walk=None,lean=0,sit=False,beard=None,cape=None,nod=0,skin=SK,prop=None,sway=0):
    """f=sens du regard; R/L=cible des mains (unites de hauteur, x vers l'avant)"""
    P=lambda u,v:(x+f*(u+lean*max(0,v-.3))*h,y-v*h)
    lw=lambda k:k*h
    if sit:
        P0=P;P=lambda u,v:(x+f*(u+lean*max(0,v-.05))*h,y-(v-.23)*h) if v>.45 else P0(u,v)
    dk=lambda c,t=.35:mix(c,'#1c1820',t)
    def arm(T,c,w=.058,b=1,front=True):
        a=P(.01 if front else -.015,.80);tt=P(*T);e,hd=ik(a[0],a[1],tt[0],tt[1],.165*h,.17*h,b*f)
        s.line([a,e,hd],c,lw(w));s.line([(e[0]*.15+hd[0]*.85,e[1]*.15+hd[1]*.85),hd],c2 if dress in('coat','ruff','robe') else c,lw(w*.95));s.ell(hd[0],hd[1],.024*h,.021*h,skin);return hd
    if cape:
        w=sway;s.poly([P(-.02,.86),P(-.12,.7),P(-.2-w*.3,.45),P(-.26-w*.6,.3),P(-.12-w*.3,.27),P(.0,.5),P(.06,.84)],cape,smooth=True,shade=-.4*f if f>0 else .4)
    hl=arm(L,dk(c1),b=1,front=False)
    ph=walk if walk is not None else None
    if dress in('coat','ruff','peasant','modern'):
        a=.5*math.sin(ph) if ph is not None else .10
        for sg,cc in ((-1,dk(c3,.3)),(1,c3)):
            aa=a*sg
            if sit:
                hip=P0(0,.27);kn=P0(.23,.27+.01*sg);ft=P0(.21+.05*sg,.02)
            else:
                hip=P(0,.48);kn=P(.24*math.sin(aa)+.012,.25);lift=max(0,math.sin((ph or 0)+(0 if sg>0 else math.pi)+1.2))*.03 if ph is not None else 0
                ft=P(.45*math.sin(aa)*.95,.025+lift)
            stock={'coat':'#d9d2c2','ruff':'#b9a78c'}.get(dress,cc)
            s.line([hip,kn],cc,lw(.085 if dress!='ruff' else .12));s.line([kn,ft],mix(stock,'#1c1820',.0 if sg>0 else .25),lw(.05 if dress in('coat','ruff') else .07))
            s.line([ft,(ft[0]+f*.05*h,ft[1]+.005*h)],'#2b2422',lw(.036))
    if dress=='coat':
        q=.03*math.sin(ph) if ph is not None else 0
        if sit:s.poly([P(-.06,.85),P(-.095,.62),P(-.10,.47),P(.1,.47),P(.09,.65),P(.06,.85)],c1,smooth=True,shade=-.3 if f>0 else .3)
        else:s.poly([P(-.055,.855),P(-.09,.7),P(-.075,.57),P(-.16-q,.30),P(.10-q,.29),P(.075,.56),P(.09,.7),P(.055,.855)],c1,smooth=True,shade=-.35 if f>0 else .35)
        s.poly([P(.035,.84),P(.085,.7),P(.07,.52),P(.085,.42) if not sit else P(.07,.47),P(.045,.5)],mix(c2,c1,.15));s.poly([P(.02,.86),P(.075,.85),P(.07,.76),P(.045,.74)],'#f4efe4')
    elif dress=='ruff':
        s.poly([P(-.07,.85),P(-.09,.7),P(-.07,.54),P(.07,.53),P(.10,.68),P(.065,.85)],c1,smooth=True,shade=-.35 if f>0 else .35)
        s.ell(*P(0,.50),.115*h,.07*h,c3);s.line([P(-.07,.55),P(.075,.54)],'#2b2422',lw(.018))
        s.ell(*P(.012,.862),.085*h,.03*h,'#f6f2e8')
    elif dress=='peasant':
        s.poly([P(-.06,.85),P(-.10,.68),P(-.11,.40),P(.10,.40),P(.095,.68),P(.06,.85)],c1,smooth=True,shade=-.3 if f>0 else .3);s.line([P(-.095,.56),P(.095,.56)],dk(c1,.5),lw(.018))
    elif dress=='modern':
        s.poly([P(-.065,.855),P(-.095,.7),P(-.09,.44),P(.09,.44),P(.095,.7),P(.06,.855)],c1,smooth=True,shade=-.3 if f>0 else .3);s.poly([P(.03,.85),P(.07,.84),P(.075,.7)],'#f2ede2')
    elif dress in('gown','robe'):
        q=.02*math.sin((ph or 0)*1)+sway*.2
        if dress=='robe':pts=[P(-.06,.86),P(-.10,.68),P(-.11,.4),P(-.17-q,.01),P(.13-q,.01),P(.11,.4),P(.10,.68),P(.06,.86)]
        else:pts=[P(-.055,.85),P(-.07,.7),P(-.055,.58),P(-.17,.40),P(-.25-q,.01),P(.21-q,.01),P(.14,.40),P(.055,.58),P(.085,.72),P(.05,.85)]
        if sit:pts=[P(-.06,.86),P(-.09,.66),P(-.09,.47)]+[P0(-.12,.2),P0(-.14,.01),P0(.3,.01),P0(.27,.27)]+[P(.09,.5),P(.09,.68),P(.05,.86)]
        s.poly(pts,c1,smooth=True,shade=-.35 if f>0 else .35)
        if dress=='gown':
            if not sit:s.poly([P(.0,.57),P(.045,.57),P(.17-q,.02),P(-.0-q,.02)],c2,.9)
            s.poly([P(-.01,.855),P(.06,.85),P(.06,.77),P(.03,.75)],mix(skin,'#ffffff',.15))
        else:s.line([P(-.09,.56),P(.09,.56)],c3,lw(.02))
    # tete
    hx,hy=P(.018,.925-nod*.02);hx+=f*nod*.03*h;r=.056*h
    s.line([P(0,.83),(hx-f*.01*h,hy)],skin,lw(.045))
    wig=hair=='wig'
    hc='#e9e4d8' if wig else hair
    if dress in('gown',) or wig:s.ell(hx-f*.5*r,hy+.1*r,r*1.0,r*1.15,hc)
    if wig:s.ell(hx-f*1.3*r,hy+1.0*r,r*.35,r*.75,hc,1,f*.3)
    s.ell(hx,hy,r*.92,r*1.12,skin)
    s.poly([(hx+f*r*.8,hy-r*.3),(hx+f*r*1.22,hy+r*.22),(hx+f*r*.75,hy+r*.35)],skin)
    s.ell(hx-f*r*.35,hy+r*.35,r*.55,r*.6,mix(skin,'#7a4a3a',.4),.45)
    s.ell(hx+f*r*.48,hy-r*.05,r*.13,r*.12,'#2d211d');s.line([(hx+f*r*.25,hy-r*.32),(hx+f*r*.75,hy-r*.30)],mix(hc,'#3a2a22',.5),r*.12);s.line([(hx+f*r*.5,hy+r*.58),(hx+f*r*.82,hy+r*.55)],'#8f4a40',r*.12)
    s.poly([(hx+f*r*.7,hy-r*.75),(hx+f*r*.2,hy-r*1.28),(hx-f*r*.7,hy-r*1.1),(hx-f*r*1.12,hy-r*.1),(hx-f*r*.85,hy+r*.75),(hx-f*r*.45,hy+r*.2),(hx-f*r*.1,hy-r*.55)],hc,smooth=True)
    if beard:s.poly([(hx+f*r*.95,hy+r*.42),(hx+f*r*.75,hy+r*1.45),(hx+f*r*.2,hy+r*1.35),(hx-f*r*.3,hy+r*.5),(hx+f*r*.35,hy+r*.7)],beard,smooth=True)
    if hat=='tricorne':
        s.poly([(hx+f*r*1.7,hy-r*.75),(hx+f*r*.2,hy-r*1.75),(hx-f*r*1.55,hy-r*1.05),(hx-f*r*.9,hy-r*.55),(hx+f*r*.6,hy-r*.6)],hatc,smooth=True)
    elif hat=='broad':
        s.ell(hx,hy-r*.75,r*2.1,r*.36,hatc,1,-f*.1);s.poly([(hx-r*.85,hy-r*.8),(hx-r*.7,hy-r*1.75),(hx+r*.7,hy-r*1.75),(hx+r*.85,hy-r*.8)],hatc)
    elif hat=='plume':
        s.ell(hx,hy-r*.75,r*1.7,r*.32,hatc,1,-f*.12);s.poly([(hx-r*.85,hy-r*.8),(hx-r*.75,hy-r*1.7),(hx+r*.7,hy-r*1.8),(hx+r*.85,hy-r*.8)],hatc)
        s.line([(hx,hy-r*1.1),(hx-f*r*1.1,hy-r*2.2),(hx-f*r*2.3,hy-r*1.7)],'#e7dccb',r*.55,1,True)
    elif hat=='cap':
        s.poly([(hx+f*r*.85,hy-r*.6),(hx+f*r*.3,hy-r*1.35),(hx-f*r*.8,hy-r*1.2),(hx-f*r*1.25,hy-r*.2),(hx-f*r*.9,hy+r*.5),(hx-f*r*.2,hy-r*.45)],hatc,smooth=True)
    elif hat=='veil':
        s.poly([(hx+f*r*.75,hy-r*.8),(hx-f*r*.2,hy-r*1.4),(hx-f*r*1.3,hy-r*.4),(hx-f*r*1.6,hy+r*2.2),(hx-f*r*2.3,hy+r*5.5),(hx-f*r*.6,hy+r*3),(hx-f*r*.4,hy)],hatc,.92,smooth=True)
    elif hat=='beret':s.ell(hx-f*r*.1,hy-r*.85,r*1.35,r*.5,hatc,1,-f*.1)
    hd=arm(R,c1,b=1);return dict(R=hd,L=hl,head=(hx,hy))
def horse(s,x,y,h,f=1,ph=0,c='#6e5140',gal=True):
    P=lambda u,v:(x+f*u*h,y-v*h);d=mix(c,'#1c1410',.45);am=.75 if gal else .35
    bob=.03*math.sin(ph*2)*h;Q=lambda u,v:(P(u,v)[0],P(u,v)[1]-bob)
    for bx,o,cc in ((-.33,.4,d),(.30,.9,d),(-.36,0,c),(.33,.5,c)):
        a=am*math.sin(ph+o*3);a2=a-.7*max(0,math.cos(ph+o*3));p=Q(bx,.52);k=(p[0]+f*.25*h*math.sin(a),p[1]+.25*h*math.cos(a));q=(k[0]+f*.27*h*math.sin(a2),k[1]+.27*h*math.cos(a2))
        s.line([p,k],cc,.10*h);s.line([k,q],cc,.05*h)
    s.line([Q(-.45,.72),Q(-.62,.66+.04*math.sin(ph)),Q(-.72,.45+.06*math.sin(ph))],d,.07*h,1,True)
    s.poly([Q(-.47,.70),Q(-.35,.80),Q(0,.76),Q(.28,.83),Q(.42,.68),Q(.36,.50),Q(0,.45),Q(-.36,.50)],c,smooth=True,shade=-.25*f if f>0 else .25)
    s.poly([Q(.22,.80),Q(.42,1.10),Q(.55,1.13),Q(.54,.98),Q(.42,.62)],c,smooth=True)
    s.poly([Q(.44,1.15),Q(.56,1.13),Q(.76,.93),Q(.72,.86),Q(.54,.95)],c,smooth=True);s.poly([Q(.45,1.13),Q(.47,1.22),Q(.52,1.13)],d)
    s.line([Q(.20,.84),Q(.32,1.02),Q(.46,1.14)],d,.06*h,1,True)
    return Q
def crowd(s,x0,x1,y,h,n,seed,t=0,era='coat',wave=False):
    r=random.Random(seed)
    for i in range(n):
        x=lerp(x0,x1,(i+r.random()*.6)/n);hh=h*r.uniform(.88,1.05);w=r.random()<.45;y1=y+r.uniform(-8,8)
        up=(.12,.98+.04*math.sin(t*5+i)) if wave and r.random()<.5 else (.1,.5)
        person(s,x,y1,hh,r.choice([1,1,-1]),'gown' if w else era,r.choice(['#7c5b52','#5e6b7c','#8a7d5e','#6f5a70','#9b8468','#5f7060']),r.choice(['#e4dcc8','#c9b79a']),'#4b4038',r.choice(['#5a4030','#3a2c24','#8a6a48']),'cap' if w else r.choice({'coat':['tricorne','broad'],'peasant':['broad','cap'],'ruff':['plume','broad'],'modern':['beret',None]}[era]),'#ece5d6' if w else '#3b3230',R=up,L=(.08,.5))
