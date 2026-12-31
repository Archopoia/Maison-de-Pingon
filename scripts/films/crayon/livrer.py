"""Porte les films finis dans assets/films : python3 livrer.py DOSSIER_DES_MP4 [CLE...]. Film, affiche et sous-titres."""
import sys,pathlib,shutil,subprocess
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from recits_a import A
from recits_b import B
from recits_c import D
R=pathlib.Path(__file__).resolve().parents[3]/'assets/films';O=pathlib.Path(sys.argv[1]);F={f[0]:f for f in A+B+D}
def duree(p):
    r=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)],capture_output=True,text=True).stdout.strip();return float(r) if r else 0
for p in sorted(O.glob('*.mp4')):
    k=p.stem
    if (sys.argv[2:] and k not in sys.argv[2:]) or duree(p)<28 or (R/p.name).exists() and (R/p.name).read_bytes()==p.read_bytes():continue
    t=5.4
    if k in F:
        v=F[k][8];d=7.4 if len(v)==4 else 6.1;i=next((i for i,s in enumerate(v) if not s[0].startswith('P:') and ':0' not in s[0]),0);t=i*d+.72*d
    shutil.copy(p,R/p.name);subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.2f}','-i',str(p),'-frames:v','1','-vf','scale=960:-1','-q:v','5',str(R/f'{k}.jpg')],check=True);print(k,end=' ',flush=True)
