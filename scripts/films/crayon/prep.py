import cv2,numpy as np,os
os.makedirs('p',exist_ok=True);P=np.array([178,197,215],np.float32)
im=cv2.imread('planches/foA.jpg')[:,:,:3];m=np.zeros(im.shape[:2],np.uint8)
for x0,y0,x1,y1 in[(650,182,690,262),(1410,182,1452,262),(82,565,130,655),(342,605,390,705),(852,565,900,655),(1110,605,1160,705)]:m[y0:y1,x0:x1]=1

hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int)
sel=((lab[...,2]<122)&(lab[...,0]<130)).astype(np.uint8)*m;sel=cv2.dilate(cv2.morphologyEx(sel,cv2.MORPH_CLOSE,np.ones((13,13))),np.ones((9,9)))*m
im=cv2.inpaint(im,sel,5,cv2.INPAINT_TELEA);
for x,y in((103,608),(362,643),(871,608),(1132,643)):
    a=im[y-34:y+34,x-20:x+20];b=cv2.GaussianBlur(cv2.medianBlur(a,25),(0,0),6);w=np.zeros(a.shape[:2],np.float32);w[7:-7,5:-5]=1;w=cv2.GaussianBlur(w,(0,0),3)[...,None];im[y-34:y+34,x-20:x+20]=(a*(1-w)+b*w).astype(np.uint8)
cv2.imwrite('foA_fix.png',im)
def norm(p):
    # papier local -> papier commun
    h,w=p.shape[:2];f=p.astype(np.float32);c=[cv2.GaussianBlur(f,(0,0),9)[y,x] for y,x in((8,8),(8,w-9),(h-9,8),(h-9,w-9))]
    X,Y=np.meshgrid(np.linspace(0,1,w,dtype=np.float32),np.linspace(0,1,h,dtype=np.float32));X=X[...,None];Y=Y[...,None]
    b=(c[0]*(1-X)+c[1]*X)*(1-Y)+(c[2]*(1-X)+c[3]*X)*Y;return np.clip(f/b*P,0,255)
def align(b,a):
    o=cv2.ORB_create(3000);g=lambda x:cv2.cvtColor(x.astype(np.uint8),cv2.COLOR_BGR2GRAY);ka,da=o.detectAndCompute(g(b),None);kb,db=o.detectAndCompute(g(a),None)
    ms=sorted(cv2.BFMatcher(cv2.NORM_HAMMING,True).match(da,db),key=lambda m:m.distance)[:700]
    M,i=cv2.estimateAffinePartial2D(np.float32([ka[m.queryIdx].pt for m in ms]),np.float32([kb[m.trainIdx].pt for m in ms]),ransacReprojThreshold=2.5)
    s=np.hypot(M[0,0],M[1,0]);n=int(i.sum())
    if n<28 or abs(s-1)>.05 or np.abs(M[:,2]).max()>45:return b,(n,round(float(s),3),M[:,2].round(1).tolist(),'NON')
    return cv2.warpAffine(b,M,(b.shape[1],b.shape[0]),flags=cv2.INTER_CUBIC,borderValue=P.tolist()),(n,round(float(s),3),M[:,2].round(1).tolist())
for n in'abA abB foA foB roA roB voA voB pyB phA phB duA duB plA plB pyA py2 coA coB arA arB grA grB tu heB chA chB teA teB rhA rhB auA jaA csA csB guA guB mfB paB gaA gaB beA beB jnA'.split():
    s=cv2.imread('foA_fix.png' if n=='foA' else f'planches/{n}.jpg')[:,:,:3];q=[norm(s[y:y+512,x:x+768]) for y in(0,512) for x in(0,768)]
    for a,b in((0,1),(2,3)):
        if n in('roB','voB','duA','pyB') and a==0 or n=='tu' and a==2:continue
        q[b],i=align(q[b],q[a]);print(n,a,i)
    if n=='plB':
        for b in(2,3):q[b],i=align(q[b],q[1]);print(n,b,i)
    for i in range(4):cv2.imwrite(f'p/{n}{i}.png',q[i])

i=cv2.imread('p/voA2.png');a=i[338:376,585:623];w=np.zeros((38,38),np.float32);cv2.circle(w,(19,19),13,1,-1);w=cv2.GaussianBlur(w,(0,0),1.5)[...,None];b=cv2.GaussianBlur(a,(0,0),5);i[338:376,585:623]=(a*(1-w)+b*w).astype(np.uint8);cv2.imwrite('p/voA2.png',i)
