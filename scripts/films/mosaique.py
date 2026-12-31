"""La mosaïque de tous les films : une seule vidéo où ils jouent ensemble, en paysage et en portrait.
python3 scripts/films/mosaique.py   (après integrate_films.py, qui écrit la liste assets/films/mosaique.json)
Chaque film y tourne en boucle, une fois et demie plus vite, décalé de ses voisins ; la dernière case reste blanche."""
import json,pathlib,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
import cv2,numpy as np
F=pathlib.Path(__file__).resolve().parents[2]/'assets/films'
L=json.loads((F/'mosaique.json').read_text());K=[x[0] for x in L['films']]
FPS,DUREE,VITE=15,20,1.5;N=FPS*DUREE
cv2.setNumThreads(1)
def lire(a):
    i,k=a;c=cv2.VideoCapture(str(F/f'{k}.mp4'));f=c.get(5);out=np.empty((N,108,192,3),'uint8');j=n=0
    while j<N:
        if not c.grab():break
        while j<N and n>=round(j*VITE*f/FPS):
            ok,m=c.retrieve();out[j]=cv2.resize(m,(192,108),interpolation=cv2.INTER_AREA);j+=1
        n+=1
    assert j>N*.9,k
    out[j:]=out[j-1]
    # la fin du film se fond dans son début, pour une boucle sans saut
    for q in range(8):out[N-8+q]=cv2.addWeighted(out[N-8+q],1-(q+1)/9,np.full_like(out[0],255),(q+1)/9,0)
    return np.roll(out,-(37*i*FPS//10)%N-0,axis=0)
with ThreadPoolExecutor(4) as p:V=list(p.map(lire,enumerate(K)))
def ecrire(a):
    nom,(cols,rows),(w,h),crf=a
    W,H=cols*w,rows*h;o=F/f'mosaique-{nom}.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','slow','-tune','animation','-crf',crf,'-g','60','-pix_fmt','yuv420p','-movflags','+faststart',str(o)],stdin=subprocess.PIPE)
    for t in range(N):
        g=np.full((H,W,3),255,'uint8')
        for i,v in enumerate(V):
            y,x=divmod(i,cols);g[y*h:y*h+h,x*w:x*w+w]=v[t] if w==192 else cv2.resize(v[t],(w,h),interpolation=cv2.INTER_AREA)
        if t==0:cv2.imwrite(str(F/f'mosaique-{nom}.jpg'),g,[1,74,cv2.IMWRITE_JPEG_PROGRESSIVE,1])
        p.stdin.write(g.tobytes())
    p.stdin.close();assert p.wait()==0;print(o.name,W,H,round(o.stat().st_size/1e6,1),'Mo')
PLANS=(('paysage',L['paysage'],(192,108),'31'),('portrait',L['portrait'],(160,90),'31'))
with ThreadPoolExecutor(2) as p:list(p.map(ecrire,PLANS))
