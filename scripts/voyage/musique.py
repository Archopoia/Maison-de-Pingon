"""Musique du voyage : six pièces, une par époque, avec les instruments des films (scripts/films/music.py).
python3 scripts/voyage/musique.py DOSSIER_DE_TRAVAIL   écrit assets/voyage/musique-0.m4a … musique-5.m4a"""
import sys, os, pathlib, subprocess
import numpy as np
from multiprocessing import Pool
from scipy.io import wavfile
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / 'scripts/films'))
import music
a, b, c, d, e = [0,3,6,4,0,3,4,0], [0,5,3,4,0,3,4,0], [0,3,4,0,5,3,4,0], [0,4,5,3,0,3,4,0], [0,5,6,4,3,5,4,0]
EPOQUES = [
 (45, 'dor', [(52,a,'priere',['vent']), (60,b,'tendre',['vent2']), (54,e,'priere',['vent','cloche']), (66,c,'elan',['vent2'])]),
 (50, 'dor', [(68,c,'tendre',['oiseaux']), (84,e,'elan',['vent2']), (92,a,'danse',['oiseaux2']), (62,b,'tendre',['vent2']), (56,a,'priere',['cloche'])]),
 (48, 'dor', [(76,e,'elan',['vent']), (64,b,'tendre',['oiseaux']), (54,a,'priere',['cloche']), (96,c,'danse',['oiseaux2']), (72,d,'elan',['vent2'])]),
 (53, 'mix', [(70,b,'tendre',['oiseaux2']), (104,c,'danse',['foule']), (62,e,'tendre',['vent']), (80,d,'elan',['vent2']), (56,a,'priere',['cloche'])]),
 (50, 'maj', [(72,d,'tendre',['oiseaux']), (108,c,'danse',['oiseaux2']), (84,b,'elan',['cloche']), (58,a,'priere',['vent']), (68,e,'tendre',['oiseaux'])]),
 (48, 'maj', [(64,d,'tendre',['vent2']), (88,b,'elan',['vent2']), (72,c,'tendre',['oiseaux']), (80,d,'elan',['oiseaux2']), (56,a,'priere',['aube'])]),
]
L, X = 33, 2.6
def une(k):
    root, mode, parts = EPOQUES[k]; out = None
    for i, (bpm, prog, ch, amb) in enumerate(parts):
        n = f'voyage{k}{i}'; music.S[n] = (root, mode, bpm, prog, ch, amb); music.make(n, L); sr, y = wavfile.read(n + '.wav'); y = y.astype(np.float32) / 32768
        if out is None: out = y; continue
        x = int(X * sr); u = np.linspace(0, 1, x)[:, None]; out = np.concatenate([out[:-x], out[-x:] * np.sqrt(1 - u) + y[:x] * np.sqrt(u), y[x:]])
    wavfile.write(f'v{k}.wav', sr, (np.clip(out, -1, 1) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'v{k}.wav', '-c:a', 'aac', '-b:a', '88k', '-movflags', '+faststart', str(R / f'assets/voyage/musique-{k}.m4a')], check=True)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); os.chdir(sys.argv[1])
    with Pool(3) as p: p.map(une, range(6))
