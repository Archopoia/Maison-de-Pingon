import base64,cv2
from cut import *
def e(p):return base64.b64encode(p).decode()
I=[]
for n in 'h0 h1 h2 ph pg g3 g4 g5 g6 g2 pc c3 c4 c5 c2 sl sm sw'.split():I.append((n,'webp',cv2.imencode('.webp',cv2.imread(f'k/{n}.png',-1),[cv2.IMWRITE_WEBP_QUALITY,82])[1].tobytes()))
for n in 's5 s6 d1 d3 d4 d5 d6'.split():I.append((n,'jpeg',open(n+'.jpg','rb').read()))
s=open('film.html').read().replace('@@M','data:audio/mpeg;base64,'+e(open('m.mp3','rb').read())).replace('@@I',','.join(f'{n}:"data:image/{m};base64,{e(b)}"' for n,m,b in I))
open('index2.html','w').write(s);print(len(s)//1024,'KB')
