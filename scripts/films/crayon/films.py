from eng import *
def F_abeilles():
    toward=lambda t,a:(.42+.33*st(1.8,5.5,t),.28-.15*st(1.8,5.5,t),1-.72*st(1.8,5.8,t))
    return[Scene(Pose('abA0','abA1',keys=((2.9,1),)),7.4,over=bees(lambda t,a:(.17+.3*st(1,5,t),(.26-.17*st(1,3.4,t)),1),7,.02),at=(.62,.43,.2)),
     Scene(Pose('abA2','abA3','wipe',((1.6,1),),2.8,dir=(.25,1)),7,'Z',over=bees(lambda t,a:(.55-.2*a[0],.12+.2*st(2.5,5,t),1),5,.042,.05),cam=((.5,.33,1.),(.52,.35,1.12)),mist=.12),
     Scene(Pose('abB0','abB1',keys=((2.6,1),)),7.4,'R',mist=.12,cam=((.46,.33,1.),(.58,.33,1.2))),
     Scene(Pose('abB2','abB3',keys=((1.7,1),)),7.6,'D',over=bees(toward,24,.024,.07),cam=((.46,.35,1.02),(.55,.31,1.12)))]
def F_foire():
    burst=lambda t,a:None if t+a[0]*2.6<2.45+a[5]*.4 or t>7 else (lambda u:(.78+(a[1]-.5)*.35*u+.03*u,.2-.16*math.sin(min(u,1.6)*1.2)*(.5+a[4])+.055*u*u,1))(t+a[0]*2.6-2.45-a[5]*.4)
    fall=lambda t,a:(lambda u:(.12+a[1]*.76+math.sin(u*2+a[2]*6)*.03,-.02+u*.42,1))(((t*.32+a[4]*1.0)%1.0))
    return[Scene(Pose('foA0','foA1','fade',keys=((2.6,1),),dur=1.1),7,cam=((.44,.33,1.),(.54,.35,1.14)),fx=(wind(.13,.15,.08,1.5),)),
     Scene(Pose('foA2','foA3','fade',keys=((2.1,1),),dur=1.0),7.4,'R',over=sheets(16,burst,.05),fx=(wind(.12,.36,.09,2),),cam=((.48,.335,1.),(.52,.33,1.14))),
     Scene(Pose('foB0','foB1',keys=((2.6,1),)),7,'R',fx=(wind(.3,.4,.1,1.5),)),
     Scene(Pose('foB2','foB3','wipe',((1.3,1),),4.2,dir=(0,-1)),8,'D',over=sheets(26,fall,.05),fx=(glow(.1,.2,.12,.08,1.5),),mist=.1,cam=((.5,.36,1.),(.5,.31,1.14)))]
def F_rousseau():
    sail=lambda put,t,c:put('galley',.12+t*.092,.335+math.sin(t*1.5)*.006,.42,ang=math.sin(t*1.5+.6)*.022)
    return[Scene(Pose('roA0','roA1',keys=((2.8,1),)),7.4,at=(.66,.395,.2)),
     Scene(Pose('roA2','roA3','wipe',((1.9,1),),2.6,dir=(-1,.15)),6.6,'Z',mist=.1,at=(.72,.2,.3),cam=((.48,.335,1.),(.56,.31,1.18))),
     Scene(Pose('roB0'),7.8,'Z',fx=(water(.30,.55,3),),over=sail,cam=((.42,.335,1.),(.58,.335,1.06))),
     Scene(Pose('roB2','roB3',keys=((2.4,1),)),7.4,'R',fx=(water(.27,.45,1.6,.42),),cam=((.5,.335,1.),(.45,.33,1.15)))]
def F_voltaire():
    ride=lambda put,t,c:put('rider',-.12+t*.235,.41+.012*math.sin(t*13),.33,frame=t*8.5,al=1)
    return[Scene(Pose('voA0','voA1',keys=((2.7,1),)),6.6,at=(.5,.42,.2)),
     Scene(Pose('voA2','voA3',keys=((1.9,1),)),5.6,'Z',fx=(glow(.13,.18,.12,.2),),mist=.08,cam=((.48,.335,1.),(.42,.34,1.14))),
     Scene(Pose('voB0'),5.6,'R',over=ride,cam=((.44,.335,1.0),(.56,.335,1.05))),
     Scene(Pose('voB1'),4.6,'R',fx=(wind(.25,.42,.09,2),),cam=((.5,.335,1.),(.42,.36,1.3))),
     Scene(Pose('voB2','voB3',keys=((2.3,1),)),7.0,'D',cam=((.5,.335,1.),(.48,.31,1.16)))]
def F_philibert():
    out=lambda t,a:(lambda u:None if u<0 else (.62+u*.16+math.sin(u*2+a[1]*6)*.03,.36-u*.09+a[2]*.05,1-.12*u))(t+a[0]*2.6-2.6-a[4]*2.8)
    fly=lambda t,a:(-.05+(t*.13+a[5]*1.1)%1.15,.10+a[2]*.2+math.sin(t*1.2+a[1]*6)*.03,.8)
    return[Scene(Pose('phA0','phA1',keys=((2.6,1),)),7.2,over=petals(34),fx=(wind(.1,.1,.08,1.6),)),
     Scene(Pose('phA2','phA3',keys=((2.4,1),)),7.6,'D',over=many(snow(46,box=(.72,.06,.86,.33)),sheets(9,out,.05)),fx=(glow(.115,.36,.13,.2),),mist=.08,at=(.8,.18,.26),cam=((.47,.335,1.),(.55,.32,1.12))),
     Scene(Pose('tu0','tu1','fade',((2.6,1),),2.8),8,'Z',over=sheets(16,fly,.045,4),cam=((.46,.33,1.),(.55,.33,1.1))),
     Scene(Pose('phB2','phB3',keys=((2.0,1),),mode='fade',dur=1.2),6.8,'R',fx=(glow(.13,.15,.12,.2),),mist=.08,cam=((.48,.335,1.),(.55,.34,1.18)))]
def F_duel():
    ride=lambda put,t,c:put('duo',.02+t*.125,.475-abs(math.sin(t*6.3))*.006,.44,ang=math.sin(t*6.3)*.012)
    return[Scene(Pose('duA0'),6.8,over=ride,mist=.6,cam=((.44,.35,1.),(.56,.36,1.08))),
     Scene(Pose('duA2','duA3',keys=((2.4,1),(3.6,.72),(4.1,1),(4.8,.72),(5.2,1)),dur=.5,thr=11,grow=21),7,'R',over=leaves(24),mist=.2),
     Scene(Pose('duA1'),4.4,'R',fx=(wind(.72,.33,.12,4,2.6),),over=leaves(18),cam=((.5,.335,1.),(.42,.27,1.35))),
     Scene(Pose('duB0','duB1','fade',((1.9,1),),.5),5.8,'D',over=leaves(44),mist=.7,cam=((.5,.335,1.),(.46,.32,1.22))),
     Scene(Pose('duB2','duB3','walk',((1.8,1),),4.0,gc=1,box=((345,212,394,340),(470,222,600,346))),6.6,'R',over=leaves(20),mist=.6,cam=((.46,.335,1.02),(.58,.335,1.08)))]
def F_plume():
    def fe(x0,x1,y,w=.13):return lambda put,t,c:put('feather',x0+(x1-x0)*t/5+math.sin(t*1.6)*.05,y+math.sin(t*1.15)*.045,w,ang=.5*math.sin(t*1.6+.8)-.1,sx=.75+.25*math.cos(t*1.3))
    land=lambda put,t,c:put('feather',.5-.17*st(0,2.6,t)+math.sin(t*1.7)*.03*(1-st(1.8,2.8,t)),.05+.2*st(0,2.7,t),.13-.07*st(0,2.6,t),ang=.4*math.sin(t*1.7),al=1-st(2.4,2.9,t))
    k=dict(mist=.4)
    return[Scene(Pose('plA0','plA1',keys=((2.5,1),)),7.2,fx=(glow(.76,.26,.1,.22),),at=(.09,.2,.25),mist=.12),
     Scene(Pose('plB0','plB1','wipe',((3.4,1),),2.2,dir=(1,.25)),6.4,'Z',over=many(lambda p,t,c:snow(80)(p,t,(c[0],c[1],c[2]*(1-st(3.2,4.6,t)))),lambda p,t,c:petals(26)(p,t,(c[0],c[1],c[2]*st(4.2,5.4,t))),fe(.12,.75,.2)),cam=((.46,.335,1.),(.55,.35,1.12)),**k),
     Scene(Pose('plB2','plB3','wipe',((2.4,1),),2.2,dir=(1,.25)),6.4,'R',over=many(lambda p,t,c:leaves(36)(p,t,(c[0],c[1],c[2]*st(3.2,4.4,t))),fe(.15,.8,.17)),cam=((.46,.335,1.),(.55,.35,1.12)),**k),
     Scene(Pose('plA2','plA3',keys=((3.2,1),)),8,'D',over=land,mist=.12,cam=((.48,.335,1.),(.46,.33,1.16)))]
def smoke(x,y,s):
    def f(put,t,c):
        scr,M,k=c;q=M[0,0]*pw;ov=scr.copy()
        for i in range(16):
            u=(t*.42+i/16)%1;X,Y=x(t)-u*.16*s+math.sin(i*2.1+t)*.008*s,y(t)-u*.11*s
            cv2.circle(ov,(int(X*q+M[0,2]),int(Y*q+M[1,2])),max(1,int((.006+.026*u)*s*q)),(205,210,214),-1,cv2.LINE_AA)
        b=cv2.GaussianBlur(ov,(0,0),max(1,.009*s*q));m=np.clip(np.abs(b-scr).max(2)/60,0,1)[...,None];scr+=(b-scr)*m*.75*k
    return f
def F_pyroscaphe():
    bx=lambda t:.08+t*.095;boat=lambda put,t,c:put('boat',bx(t),.262+math.sin(t*1.6)*.002,.36,frame=t*9,ang=math.sin(t*1.6)*.006)
    fx=lambda t:.80+t*.012;far=lambda put,t,c:put('boat',fx(t),.268,.1,frame=t*8,al=.8)
    return[Scene(Pose('pyA0','pyA1',keys=((2.5,1),)),7.2,over=petals(50),fx=(wind(.12,.1,.1,1.8),)),
     Scene(Pose('pyA2','pyA3',keys=((2.5,1),)),7.2,'D',fx=(glow(.7,.3,.14,.18),),mist=.08,cam=((.5,.335,1.),(.48,.37,1.15))),
     Scene(Pose('py20','py21',keys=((2.2,1),(3.3,.35),(4.2,1),(5.2,.35),(6.1,1)),dur=.7),8.2,'R',fx=(water(.21,.35,2.2),),over=many(smoke(lambda t:bx(t)-.012,lambda t:.16,1),boat),cam=((.44,.335,1.),(.56,.33,1.06))),
     Scene(Pose('py22','py23',keys=((2.8,1),),mode='fade',dur=1.1),7.4,'R',fx=(water(.24,.4,1.8),),over=many(smoke(lambda t:fx(t)-.004,lambda t:.247,.3),far),cam=((.5,.335,1.),(.5,.33,1.12)))]
def F_communion():
    return[Scene(Pose('coA0','coA1','walk',((.9,1),),5.2,box=((60,275,170,350),(390,270,515,378))),7.6,mist=.4,fx=(glow(.7,.19,.05,.1,3),),cam=((.4,.335,1.),(.6,.34,1.12)),at=(.72,.24,.2)),
     Scene(Pose('coA2','coA3','fade',((2.6,1),),1.1),7,'Z',fx=(glow(.46,.24,.13,.18),),mist=.05),
     Scene(Pose('coB0','coB1',keys=((2.6,1),)),7.4,'R',fx=(glow(.42,.25,.12,.16),glow(.6,.25,.12,.16,7)),mist=.05,cam=((.5,.335,1.),(.5,.3,1.2))),
     Scene(Pose('coB2','coB3','fade',((1.4,1),),3.0),7.8,'D',mist=.5,cam=((.5,.31,1.),(.54,.36,1.1)))]
def F_aranc():
    d=tuple((1.6+i*.95,(i+1)%2) for i in range(6))
    return[Scene(Pose('arA0','arA1','fade',((2.7,1),),1.0),7.4,over=petals(22),cam=((.5,.335,1.),(.5,.33,1.16)),at=None),
     Scene(Pose('arA2','arA3',mode='fade',keys=((2.4,1),),dur=1.1),7,'D',mist=.08,cam=((.5,.335,1.),(.42,.36,1.2))),
     Scene(Pose('arB0','arB1',keys=d,dur=.8),7.6,'R',mist=.4,cam=((.44,.335,1.),(.55,.34,1.14))),
     Scene(Pose('arB2','arB3','fade',((2.4,1),),2.4),8,'R',fx=(glow(.2,.1,.13,.14,4),),mist=.35,cam=((.5,.335,1.),(.53,.35,1.12)))]
def F_grues():
    return[Scene(Pose('grA0','grA1','fade',((2.6,1),),1.3),7.4,mist=.1,cam=((.5,.335,1.),(.58,.36,1.16))),
     Scene(Pose('grA2','grA3','wipe',((1.7,1),),3.2,dir=(0,-1)),7.6,'R',cam=((.5,.345,.97),(.52,.3,.99))),
     Scene(Pose('grB0','grB1','fade',((2.6,1),),2.2),7.2,'U',mist=.7,cam=((.56,.33,1.),(.48,.33,1.12))),
     Scene(Pose('grB2','grB3','walk',((.9,1),),5.6,gc=1,box=((174,252,248,430),(386,320,413,374))),7.8,'D',mist=.3,cam=((.46,.35,1.),(.52,.33,1.1)))]
# --- films de l'Histoire : cases de vues.py ; T = une tête qui s'incline, B = un bras ou un objet qui bouge
T=lambda x,y,deg,a=1.8,b=4.4,r=.075:geste(x,y,r,deg*.8,((a,1),(b,0)),r*1.15)
B=lambda x,y,deg,keys=((1.4,1),(2.3,0),(3.2,1),(4.1,0)),r=.07,dy=.1:geste(x,y,r,deg,keys,dy,.8)
C=lambda x0,y0,z0,x1,y1,z1:((x0,y0,z0),(x1,y1,z1))
N={  # cases des planches du 1er janvier 2027 : nom -> (pose, effets, feuilles ou neige, caméra, brume)
'he0':lambda d:Scene(Pose('he0','he1',keys=((2.6,1),)),d,fx=(glow(.735,.215,.12,.1,1.5),wind(.05,.3,.08,1.4)),mist=.5,cam=C(.52,.335,1,.46,.31,1.14)),
'he2':lambda d:Scene(Pose('he2','he3',keys=((2.6,1),)),d,fx=(glow(.075,.27,.06,.2),glow(.51,.18,.1,.08,1.3)),mist=.06,cam=C(.5,.335,1,.47,.33,1.16)),
'heB0':lambda d:Scene(Pose('heB0','heB1','fade',((2.4,1),),1.1),d,fx=(wind(.15,.12,.12,1.6),),over=petals(26,((190,150,175),(215,175,200))),cam=C(.46,.335,1,.56,.32,1.12)),
'heB2':lambda d:Scene(Pose('heB2','heB3','fade',((2.4,1),),1.2),d,fx=(glow(.07,.23,.1,.2),glow(.215,.335,.1,.2,7)),mist=.06,cam=C(.45,.335,1,.56,.31,1.14)),
'chA0':lambda d:Scene(Pose('chA0','chA1','fade',((2.4,1),),1.1),d,fx=(wind(.15,.1,.12,1.6),T(.79,.2,5,3.4,5.4,.05)),over=leaves(14),cam=C(.52,.335,1,.42,.32,1.15)),
'chA2':lambda d:Scene(Pose('chA2','chA3','fade',((2.4,1),),1.1),d,mist=.45,cam=C(.55,.335,1,.44,.32,1.13)),
'chB0':lambda d:Scene(Pose('chB0','chB1','fade',((2.3,1),),2.4),d,fx=(wind(.27,.42,.08,1.6),),over=snow(110),mist=.55,cam=C(.44,.345,1,.58,.3,1.12)),
'chB2':lambda d:Scene(Pose('chB2','chB3','fade',((2.3,1),),1.2),d,fx=(wind(.4,.35,.1,1.3),),over=snow(36),mist=.35,cam=C(.45,.335,1,.56,.32,1.13)),
'teA0':lambda d:Scene(Pose('teA0','teA1','fade',((2.5,1),),1.0),d,fx=(T(.12,.2,5,4.2,5.6,.06),),mist=.08,cam=C(.42,.335,1,.56,.32,1.15)),
'teA2':lambda d:Scene(Pose('teA2','teA3','fade',((2.3,1),),1.3),d,fx=(glow(.3,.33,.1,.14),),over=leaves(26),mist=.55,cam=C(.55,.335,1,.44,.34,1.14)),
'teB0':lambda d:Scene(Pose('teB0','teB1',keys=((2.4,1),)),d,fx=(wind(.12,.13,.06,1.5),),mist=.1,cam=C(.5,.335,1,.44,.32,1.14)),
'teB2':lambda d:Scene(Pose('teB2','teB3','wipe',((1.9,1),),3.0,dir=(.15,-1)),d,over=petals(24),mist=.3,cam=C(.46,.335,1,.56,.31,1.1)),
'rhA0':lambda d:Scene(Pose('rhA0','rhA1','fade',((2.4,1),),.9),d,fx=(water(.34,.5,2,.25,.95),glow(.42,.2,.12,.08,1.4),wind(.06,.16,.08,2)),mist=.2,cam=C(.45,.335,1,.57,.31,1.13)),
'rhA2':lambda d:Scene(Pose('rhA2','rhA3','fade',((2.3,1),),1.1),d,fx=(wind(.33,.12,.05,2.2),),over=leaves(30),cam=C(.55,.335,1,.45,.31,1.15)),
'rhB0':lambda d:Scene(Pose('rhB0','rhB1','fade',((2.4,1),),1.2),d,fx=(glow(.07,.2,.12,.2),),mist=.08,cam=C(.52,.335,1,.44,.31,1.15)),
'rhB2':lambda d:Scene(Pose('rhB2','rhB3','fade',((2.3,1),),1.1),d,fx=(water(.24,.5,1.8,.48,.95),wind(.06,.07,.06,4,5)),mist=.15,cam=C(.45,.335,1,.56,.31,1.13)),
'auA0':lambda d:Scene(Pose('auA0','auA1','fade',((2.0,1),),1.4),d,fx=(wind(.5,.25,.16,1.4),glow(.17,.14,.14,.1,1.2)),over=petals(14),mist=.3,cam=C(.47,.335,1.1,.52,.33,1)),
'csA0':lambda d:Scene(Pose('csA0','csA1','fade',((2.3,1),),.9),d,mist=.3,cam=C(.5,.335,1,.46,.31,1.16)),
'csA2':lambda d:Scene(Pose('csA2','csA3','fade',((2.4,1),),1.0),d,fx=(glow(.52,.2,.08,.18),),mist=.08,cam=C(.44,.335,1,.56,.31,1.13)),
'csB0':lambda d:Scene(Pose('csB0','csB1','fade',((1.9,1),),.8),d,over=petals(18),mist=.15,cam=C(.5,.35,1.08,.5,.3,1)),
'csB2':lambda d:Scene(Pose('csB2','csB3','fade',((2.3,1),),1.0),d,mist=.2,cam=C(.44,.335,1,.57,.32,1.13)),
'guA0':lambda d:Scene(Pose('guA0','guA1','fade',((2.3,1),),.9),d,fx=(wind(.1,.15,.06,1.8),B(.27,.3,5,r=.05)),over=petals(20),cam=C(.44,.335,1,.56,.31,1.13)),
'guA2':lambda d:Scene(Pose('guA2','guA3','walk',((.9,1),),d-2.2,gc=1,box=((28,212,105,292),(262,212,336,292)),thr=20),d,fx=(water(.44,.58,1.6,.2,.9),),over=snow(130),mist=.5,cam=C(.42,.34,1,.56,.32,1.14)),
'guB0':lambda d:Scene(Pose('guB0','guB1','fade',((2.3,1),),1.0),d,fx=(glow(.9,.27,.1,.25),),mist=.06,cam=C(.5,.335,1,.44,.31,1.15)),
'guB2':lambda d:Scene(Pose('guB2','guB3','fade',((2.2,1),),1.1),d,fx=(glow(.09,.1,.14,.2),),mist=.05,cam=C(.5,.335,1,.53,.37,1.18)),
'mfB0':lambda d:Scene(Pose('mfB0','mfB1','fade',((2.3,1),),1.1),d,fx=(glow(.87,.3,.16,.24),),mist=.05,cam=C(.52,.335,1,.44,.31,1.15)),
'mfB2':lambda d:Scene(Pose('mfB2','mfB3','fade',((2.3,1),),1.2),d,mist=.25,cam=C(.47,.31,1,.54,.275,1.06)),
'paB0':lambda d:Scene(Pose('paB0','paB1','fade',((2.2,1),),.8),d,fx=(wind(.27,.14,.05,2.4),),mist=.8,cam=C(.55,.335,1,.46,.32,1.13)),
'paB2':lambda d:Scene(Pose('paB2','paB3','wipe',((1.9,1),),2.2,dir=(1,.25)),d,over=many(lambda p,t,c:snow(80)(p,t,(c[0],c[1],c[2]*(1-st(2,3.4,t)))),lambda p,t,c:petals(24)(p,t,(c[0],c[1],c[2]*st(3.2,4.4,t)))),mist=.3,cam=C(.45,.335,1,.56,.33,1.12)),
'gaA0':lambda d:Scene(Pose('gaA0','gaA1',keys=((2.3,1),)),d,fx=(glow(.62,.24,.13,.2),),mist=.05,cam=C(.5,.335,1,.52,.32,1.16)),
'gaA2':lambda d:Scene(Pose('gaA2','gaA3','fade',((2.0,1),),1.8),d,fx=(water(.4,.52,1.4,.1,.8),glow(.1,.32,.05,.15)),over=snow(130),mist=.5,cam=C(.4,.34,1,.6,.33,1.13)),
'gaB0':lambda d:Scene(Pose('gaB0','gaB1','fade',((2.3,1),),1.2),d,fx=(glow(.87,.13,.16,.08,1.3),),mist=.45,cam=C(.45,.335,1,.57,.32,1.12)),
'gaB2':lambda d:Scene(Pose('gaB2','gaB3','fade',((2.2,1),),1.8),d,mist=.06,cam=C(.45,.335,1,.57,.32,1.13)),
'beA0':lambda d:Scene(Pose('beA0','beA1','fade',((2.2,1),),1.1),d,fx=(wind(.12,.18,.12,1.8),B(.79,.33,4,r=.05)),over=petals(44),mist=.2,cam=C(.44,.335,1,.56,.32,1.13)),
'beA2':lambda d:Scene(Pose('beA2','beA3','fade',((2.2,1),),1.3),d,fx=(glow(.15,.14,.16,.08,1.1),),mist=.06,cam=C(.52,.335,1,.47,.33,1.16)),
'beB0':lambda d:Scene(Pose('beB0','beB1','fade',((2.3,1),),.9),d,mist=.06,cam=C(.45,.335,1,.57,.31,1.12)),
'beB2':lambda d:Scene(Pose('beB2','beB3','fade',((2.3,1),),1.0),d,mist=.06,cam=C(.52,.335,1,.45,.33,1.14)),
'jnA0':lambda d:Scene(Pose('jnA0'),d,fx=(B(.43,.69,7,((1.2,1),(1.8,0),(2.4,1),(3,0),(3.6,1),(4.2,0)),.05,.06),T(.55,.24,4,2,4.4,.05)),mist=.2,cam=C(.52,.37,1,.47,.38,1.06)),
'jnA1':lambda d:Scene(Pose('jnA0','jnA1','fade',((.9,1),),1.2),d,mist=.15,cam=C(.48,.37,1,.52,.38,1.07)),
'jnA2':lambda d:Scene(Pose('jnA2'),d,fx=(wind(.16,.24,.1,1.8),B(.38,.62,5,((1.2,1),(2.2,0),(3.2,1)),.05,.06)),mist=.3,cam=C(.5,.48,1,.44,.48,1.13)),
'jnA3':lambda d:Scene(Pose('jnA2','jnA3','fade',((.9,1),),1.3),d,fx=(wind(.16,.24,.1,1.8),),mist=.2,cam=C(.46,.48,1,.52,.48,1.14)),
'jaA0':lambda d:Scene(Pose('jaA0'),d,fx=(wind(.14,.13,.12,1.9),T(.29,.16,6,1.8,4.4,.05)),over=petals(40),mist=.3,cam=C(.45,.335,1,.55,.33,1.12)),
'jaA1':lambda d:Scene(Pose('jaA0','jaA1','fade',((.9,1),),1.2),d,fx=(wind(.14,.13,.12,1.9),),over=petals(40),mist=.2,cam=C(.55,.335,1,.48,.33,1.16)),
'jaA2':lambda d:Scene(Pose('jaA2'),d,fx=(T(.45,.2,5,1.4,3.6,.06),B(.5,.36,6,((1,1),(1.7,0),(2.4,1),(3.1,0),(3.8,1),(4.5,0)),.05,.06),T(.8,.19,-5,2.4,4.8,.05)),over=petals(24),mist=.15,cam=C(.45,.335,1,.55,.34,1.15)),
'jaA3':lambda d:Scene(Pose('jaA3'),d,fx=(B(.52,.32,6,((1,1),(1.9,0),(2.8,1),(3.7,0),(4.6,1)),.06,.06),T(.26,.13,-5,1.6,4.2,.045),wind(.66,.2,.07,1.8)),over=petals(18),mist=.35,cam=C(.55,.335,1,.45,.32,1.13)),
'soA0':lambda d:Scene(Pose('soA0','soA1','fade',((2.3,1),),1.2),d,fx=(wind(.14,.16,.08,1.6),),mist=.15,cam=C(.46,.335,1,.54,.32,1.13)),
'soA1':lambda d:Scene(Pose('soA1'),d,fx=(wind(.14,.16,.08,1.6),),mist=.15,cam=C(.54,.335,1,.46,.32,1.13)),
'soA2':lambda d:Scene(Pose('soA2','soA3','fade',((2.2,1),),1.2),d,fx=(water(.36,.55,2.2,.25,.95),wind(.12,.18,.1,2.0)),mist=.25,cam=C(.45,.335,1,.56,.31,1.14)),
'lyA0':lambda d:Scene(Pose('lyA0','lyA1','fade',((2.3,1),),1.1),d,fx=(glow(.65,.28,.12,.2),),mist=.06,cam=C(.48,.335,1,.53,.32,1.15)),
'lyA2':lambda d:Scene(Pose('lyA2','lyA3','fade',((2.3,1),),1.2),d,fx=(glow(.82,.28,.12,.18),),over=snow(65),mist=.25,cam=C(.45,.335,1,.55,.32,1.13)),
'glA0':lambda d:Scene(Pose('glA0','glA1','fade',((2.3,1),),1.1),d,mist=.08,cam=C(.48,.335,1,.54,.32,1.14)),
'glA2':lambda d:Scene(Pose('glA2','glA3','fade',((2.3,1),),1.1),d,fx=(wind(.14,.16,.08,1.6),),mist=.18,cam=C(.46,.335,1,.55,.32,1.13)),
'brA0':lambda d:Scene(Pose('brA0','brA1','fade',((2.3,1),),1.2),d,fx=(wind(.14,.15,.08,1.5),),over=leaves(16),mist=.25,cam=C(.45,.335,1,.55,.32,1.13)),
'brA2':lambda d:Scene(Pose('brA2','brA3','fade',((2.3,1),),1.2),d,fx=(glow(.15,.22,.12,.1),),mist=.1,cam=C(.46,.335,1,.54,.32,1.14)),
'pjA0':lambda d:Scene(Pose('pjA0','pjA1','fade',((2.3,1),),1.2),d,mist=.12,cam=C(.46,.335,1,.55,.32,1.14)),
'pjA2':lambda d:Scene(Pose('pjA2','pjA3','fade',((2.3,1),),1.2),d,fx=(wind(.15,.14,.08,1.5),),mist=.15,cam=C(.45,.335,1,.55,.31,1.14)),
'jeA0':lambda d:Scene(Pose('jeA0','jeA1','fade',((2.3,1),),1.2),d,fx=(glow(.5,.2,.14,.16),),mist=.1,cam=C(.46,.335,1,.54,.32,1.14)),
'jeA1':lambda d:Scene(Pose('jeA1'),d,fx=(glow(.5,.2,.14,.16),),mist=.1,cam=C(.54,.335,1,.46,.32,1.13)),
'jeA2':lambda d:Scene(Pose('jeA2','jeA3','fade',((2.3,1),),1.2),d,fx=(glow(.5,.22,.14,.16),),mist=.1,cam=C(.46,.335,1,.54,.32,1.14)),
'jeA3':lambda d:Scene(Pose('jeA3'),d,fx=(glow(.5,.22,.14,.16),),mist=.1,cam=C(.54,.335,1,.46,.32,1.13)),
}
def V(nom,dur,go='R'):
    s=N[nom](dur);s.go=go;return s
def F_siecles():
    return[V('he0',5.6),V('teA0',5.2),
     Scene(Pose('phA2','phA3',keys=((2.0,1),)),5.2,'D',over=snow(46,box=(.72,.06,.86,.33)),fx=(glow(.115,.36,.13,.2),),mist=.08,cam=C(.47,.335,1,.55,.32,1.12)),
     Scene(Pose('voB2','voB3',keys=((2.0,1),)),5.2,'R',cam=C(.5,.335,1,.48,.31,1.14)),
     Scene(Pose('arB0','arB1',keys=tuple((1.3+i*.95,(i+1)%2) for i in range(4)),dur=.8),5.2,'U',over=petals(40),mist=.35,cam=C(.45,.335,1,.55,.34,1.12)),
     V('auA0',6.4)]
def F_henry():return[V('he0',6.8),V('he2',6.8,'D'),V('heB0',6.8),V('heB2',6.8,'D'),
     Scene(Pose('hn3'),7.2,'R',fx=(T(.148,0.169,-5),T(.726,0.169,5,3,5.4),T(.376,0.169,5,1.4,4),B(.452,0.323,4)),over=leaves(20),cam=C(.5,.335,1,.42,.31,1.17))]
def F_chemin():return[V('chA0',6.8),V('chA2',6.8),V('guA2',6.8,'D'),V('chB0',6.8,'U'),V('chB2',7.2)]
def F_testament():return[V('teA0',7.4),V('teA2',7.2),V('teB0',7.2,'D'),V('teB2',7.8)]
def F_chevaliers():return[V('rhA0',7.4),V('rhA2',7.2),V('rhB0',7.4,'D'),V('rhB2',7.8)]
if __name__=='__main__':
    n=sys.argv[1];s=globals()['F_'+n]()
    if sys.argv[2:]==['c']:
        T=sum(x.dur for x in s);ts=np.linspace(.9,T+.4,24);f=[cv2.resize(x,(480,270),interpolation=cv2.INTER_AREA) for x in film(n,s,ts)];cv2.imwrite(f'c_{n}.jpg',np.vstack([np.hstack(f[i:i+4]) for i in range(0,24,4)]))
    else:print(n,film(n,s))
