"""La petite carte du voyage : relief, côtes, fleuves et lacs, en un seul fichier assets/voyage/carte.bin.
python3 scripts/voyage/carte.py DOSSIER_DE_TRAVAIL   (télécharge ce qui manque dans le dossier)
Sources : Natural Earth 1:10 000 000 (domaine public) ; altitudes « Terrain Tiles » (Mapzen, registre AWS Open Data).
Format : longueur de l'en-tête (uint32), en-tête JSON, deux grilles d'octets, points int16 (degrés × 500)."""
import io, json, math, pathlib, struct, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = pathlib.Path(__file__).resolve().parents[2]; T = pathlib.Path(sys.argv[1]); T.mkdir(parents=True, exist_ok=True)
NE = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/'
def prend(nom, url):
    f = T / nom
    if not f.exists(): f.write_bytes(urllib.request.urlopen(url, timeout=60).read())
    return f
geo = lambda n: json.loads(prend(n + '.geojson', NE + n + '.geojson').read_text(encoding='utf8'))['features']
L0, L1, B0, B1 = -6, 36, 34.5, 54
GR = [(-6, 34.5, .1, 420, 195, 5), (1.8, 42.6, .03, 267, 180, 7)]     # ouest, sud, pas, colonnes, rangs, niveau des tuiles
def tuile(a):
    z, x, y = a; return a, np.asarray(Image.open(io.BytesIO(prend(f'{z}-{x}-{y}.png', f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png').read_bytes())).convert('RGB')).astype(float)
def grille(o, s, p, nx, ny, z):
    n = 2 ** z * 256; X = lambda l: (l + 180) / 360 * n; Y = lambda b: (1 - math.asinh(math.tan(math.radians(b))) / math.pi) / 2 * n
    x0, x1, y0, y1 = int(X(o) // 256), int(X(o + p * nx) // 256), int(Y(s + p * ny) // 256), int(Y(s) // 256)
    with ThreadPoolExecutor(8) as e: t = dict(e.map(tuile, [(z, x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]))
    A = np.vstack([np.hstack([t[z, x, y] for x in range(x0, x1 + 1)]) for y in range(y0, y1 + 1)]); H = np.maximum(A[..., 0] * 256 + A[..., 1] + A[..., 2] / 256 - 32768, 0)
    r = max(1, int(p / 360 * n / 2)); k = 2 * r + 1; C = np.pad(H, ((r + 1, r), (r + 1, r)), 'edge').cumsum(0).cumsum(1); H = (C[k:, k:] - C[:-k, k:] - C[k:, :-k] + C[:-k, :-k]) / k / k
    q = 3; im = Image.new('L', (nx * q, ny * q)); d = ImageDraw.Draw(im)
    for f in geo('ne_10m_land'):
        g = f['geometry']
        for po in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
            for i, an in enumerate(po): d.polygon([((a - o) / p * q, (s + ny * p - b) / p * q) for a, b, *_ in an], fill=0 if i else 255)
    terre = np.asarray(im.resize((nx, ny), Image.BOX)) > 127; dist = np.where(terre, 0, 99); v = terre
    for k in range(1, 20):
        v = np.asarray(Image.fromarray(v.astype('uint8') * 255).filter(ImageFilter.MaxFilter(3))) > 0; dist = np.where((dist == 99) & v, k, dist)
    ii = [min(H.shape[1] - 1, int(X(o + (i + .5) * p) - x0 * 256)) for i in range(nx)]; jj = [min(H.shape[0] - 1, int(Y(s + (ny - j - .5) * p) - y0 * 256)) for j in range(ny)]
    h = H[np.ix_(jj, ii)]; return np.where(terre, 21 + np.minimum(h, 4600) / 4600 * 234, np.maximum(0, 21 - dist)).astype('uint8')
def simple(P, tol):
    if len(P) < 3: return P
    a, b = np.array(P[0]), np.array(P[-1]); Q = np.array(P); d = b - a; n = np.hypot(*d); e = np.abs(d[0] * (Q[:, 1] - a[1]) - d[1] * (Q[:, 0] - a[0])) / n if n > 1e-9 else np.hypot(*(Q - a).T); i = int(e.argmax())
    return simple(P[:i + 1], tol)[:-1] + simple(P[i:], tol) if e[i] > tol else [P[0], P[-1]]
dedans = lambda p: L0 < p[0] < L1 and B0 < p[1] < B1
fin = lambda P: any(1.5 < a < 10 and 42.4 < b < 48.2 for a, b in P)
def suites(f):
    g = f['geometry']
    if not g or not g['coordinates']: return
    c = g['coordinates']
    for l in {'LineString': [c], 'MultiLineString': c, 'Polygon': c[:1], 'MultiPolygon': [p[0] for p in c] if g['type'] == 'MultiPolygon' else []}.get(g['type'], []):
        cour = []
        for p in l:
            p = (p[0], p[1])
            if dedans(p): cour.append(p)
            elif cour: yield cour; cour = []
        if cour: yield cour
O, pts = [], []
def ajoute(genre, P, rang):
    P = simple(P, .004 if fin(P) else .02)
    if len(P) < 2 or (not fin(P) and math.dist(P[0], P[-1]) < .04 and len(P) < 6): return
    O.append([genre, rang, len(P)]); pts.extend(P)
for f in geo('ne_10m_coastline'):
    for P in suites(f): ajoute(0, P, 0)
for n in ('ne_10m_rivers_lake_centerlines', 'ne_10m_rivers_europe'):
    for f in geo(n):
        for P in suites(f): ajoute(1, P, min(12, int(f['properties'].get('scalerank') or 9)))
for n in ('ne_10m_lakes', 'ne_10m_lakes_europe'):
    for f in geo(n):
        for P in suites(f): ajoute(2, P, min(12, int(f['properties'].get('scalerank') or 9)))
G = [grille(*g) for g in GR]
tete = json.dumps({'g': [list(g[:5]) for g in GR], 'l': [x for o in O for x in o]}, separators=(',', ':')).encode(); tete += b' ' * (-len(tete) % 4)
o = struct.pack('<I', len(tete)) + tete + b''.join(g.tobytes() for g in G); o += b'\0' * (len(o) % 2) + np.round(np.array(pts) * 500).astype('<i2').tobytes()
(R / 'assets/voyage/carte.bin').write_bytes(o); print(len(O), 'lignes', len(pts), 'points', len(o) // 1024, 'Ko')
