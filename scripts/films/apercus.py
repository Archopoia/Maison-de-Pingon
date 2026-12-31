"""Les petits films de la mosaïque : python3 scripts/films/apercus.py   (après livrer.py ; refait seulement ce qui manque)
Chaque film de assets/films y passe une fois et demie plus vite, en 480 x 270, sans son, et finit en blanc : la boucle ne saute pas."""
import pathlib,subprocess
from concurrent.futures import ThreadPoolExecutor
F=pathlib.Path(__file__).resolve().parents[2]/'assets/films';O=F/'apercus';O.mkdir(exist_ok=True);D=14
def faire(p):
    o=O/p.name
    if o.exists() and o.stat().st_mtime>=p.stat().st_mtime:return
    subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-t',str(D*1.5),'-i',str(p),'-an','-vf',f'setpts=PTS/1.5,fps=15,scale=480:270:flags=area,fade=t=out:st={D-.8:.1f}:d=0.7:color=white','-c:v','libx264','-preset','slow','-tune','animation','-crf','31','-g','45','-pix_fmt','yuv420p','-movflags','+faststart',str(o)],check=True)
with ThreadPoolExecutor(4) as x:list(x.map(faire,sorted(F.glob('*.mp4'))))
t=[p.stat().st_size for p in O.glob('*.mp4')];print(len(t),'aperçus,',sum(t)//10**6,'Mo, le plus lourd',max(t)//1000,'ko')
