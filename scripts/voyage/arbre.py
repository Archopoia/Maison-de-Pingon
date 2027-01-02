"""L'arbre vivant du voyage : pour chaque moment, le marcheur et ses proches du temps, d'après data/family.json.
python3 scripts/voyage/arbre.py [voir]   écrit scripts/voyage/src/arbre.js ; « voir » affiche chaque arbre.
Trait plein : acte ou arrêt ; pointillé : mémoire de la maison ou lien colligé, comme sur la page Arbre."""
import json, re, sys, pathlib, collections, copy
R = pathlib.Path(__file__).resolve().parents[2]
D = {p['id']: p for p in json.load(open(R / 'data/family.json'))['people']}
S = json.load(open(R / 'scripts/voyage/scenario.json'))
REC = (R / 'scripts/voyage/src/recit.js').read_text(encoding='utf8')
N = {m[0]: int(m[1]) for m in re.findall(r'"([^"]+)": \{"n": (-?\d+)', REC)}
LARGE, AGE = 5, {'enfant': 7, 'jeune': 21, 'adulte': 38, 'mûr': 45, 'vieux': 64}
SEULS = {'agathe-pingon', 'alaface-veuve-bermond'}            # époux d'une même maison : la parenté reste dans leurs notices
HORS = {'lucia-sensia', 'louis-naturel-ep', 'lucrece-naturelle-ep'}
RETIRE = {'lyon-1923': {'maurice'}}
SANS_ENFANT = {'contrat-1239', 'noces-1437', 'sales-1603', 'boyeux-1644', 'danse-1725', 'metz-1737', 'noces-1789'}  # le jour des noces
AINE = {'naissance-1525'}                                    # seul l'enfant du jour est né
MORTS = {'antoine-pavie': 1525}
CENTRE = {'consul-1256': 'henry-aix-1225'}
an = lambda s: int(m.group()) if (m := re.search(r'\d{4}', s or '')) else None
bon = lambda i: i in D and i not in HORS and not re.match(r'^(N\.|N$|\?|inconnu)', D[i].get('given') or 'N')
par = lambda i: [] if i in SEULS else [p for p in D[i].get('parents', []) if bon(p)]
enf = lambda i: [c for c in D[i].get('children', []) if bon(c) and c not in SEULS and i in D[c].get('parents', [])]
epo = lambda i: [s for s in D[i].get('spouses', []) if bon(s)]
# naissances estimées : la date écrite, sinon l'âge dans une scène, sinon la génération voisine
NE = {i: an(p.get('birth')) for i, p in D.items() if an(p.get('birth'))}; NE['maurice'] = 1932
MARIE, VU = {}, set()
for s in S:
    for q in [s['walker']] + s['others']:
        i = q.get('id')
        if i in D: VU.add(i); NE.setdefault(i, N[s['id']] - AGE.get(q.get('age'), 35)); MARIE.setdefault(i, N[s['id']])
f = collections.deque(NE)
while f:
    i = f.popleft()
    for l, d in ((D[i].get('parents', []), -30), (D[i].get('children', []), 30), (D[i].get('spouses', []), 0)):
        for j in l:
            if j in D and j not in NE: NE[j] = NE[i] + d; f.append(j)
MORT = lambda i: MORTS.get(i) or an(D[i].get('death'))
VIVANT = lambda i: not MORT(i) and NE.get(i, 0) >= 1926 and i != 'maurice'
def monte(i, k=4):
    o, v = {i: [i]}, [i]
    for _ in range(k):
        v2 = []
        for x in v:
            for p in par(x):
                if p not in o: o[p] = o[x] + [p]; v2.append(p)
        v = v2
    return o
def lien(a, b, k=3):
    A, B = monte(a, k), monte(b, k); c = [x for x in A if x in B]
    if not c: return None
    c = min(c, key=lambda x: (len(A[x]) + len(B[x]), D[x].get('sex') != 'M')); return A[c], B[c]
def arbre(s, avant):
    n, w0 = N[s['id']], s['walker'].get('id'); w = CENTRE.get(s['id'], w0)
    dits = [q['id'] for q in s['others'] if q.get('id') in D and bon(q['id'])]; dits = [i for i in dits if i not in RETIRE.get(s['id'], ())]
    if w not in D: return None
    P, G = {}, {}                                             # priorité, génération
    def met(i, g, p, lie=False):
        if i in RETIRE.get(s['id'], ()) or (g > 0 and s['id'] in SANS_ENFANT and i not in dits) or (g > 0 and s['id'] in AINE and i not in dits): return
        if NE.get(i, 0) > n + 1 and i not in dits and i != w: return
        if not lie and MORT(i) and g >= 0 and MORT(i) < n - 6 and i not in dits and i != w: return
        G.setdefault(i, g); P[i] = max(P.get(i, 0), p)
    def chemin(j, p):
        l = lien(w, j)
        if not l: return False
        a, b = l; top = 1 - len(a)
        for k, i in enumerate(a): met(i, -k, p, True)
        for k, i in enumerate(reversed(b)): met(i, top + k, p, k < len(b) - 1)
        return True
    met(w, 0, 100)
    if w0 != w and w0 in D: dits.append(w0)
    for k, i in enumerate(par(w)): met(i, -1, 80 - k)
    seuls = []
    for j in dits:
        if j in epo(w): met(j, 0, 95)
        elif not chemin(j, 90):
            if any(j in par(e) for e in epo(w)): met(j, -1, 88)
            else: seuls.append(j)
    for e in sorted(epo(w), key=lambda e: e not in dits)[:1]:
        if e in dits or n - NE.get(w, n) >= 27 or MARIE.get(e, 9999) <= n: met(e, 0, 70)
    ancetre = lambda i: i in VU or any(c in VU for c in enf(i))
    for k, c in enumerate(sorted(enf(w), key=lambda c: (not ancetre(c), NE.get(c, 0)))): met(c, 1, (60 if ancetre(c) else 40) - k)
    if par(w):
        fr = [c for c in enf(par(w)[0]) if c != w]
        for k, c in enumerate(sorted(fr, key=lambda c: (not ancetre(c), NE.get(c, 0)))[:4]): met(c, 0, (55 if ancetre(c) else 35) - k)
    if avant and avant != w and avant in D and n - N[avant_id[0]] < 75: chemin(avant, 50)
    while True:                                               # un mort sans suite dans l'image n'y reste pas
        z = [i for i in G if i != w and i not in dits and not any(c in G for c in enf(i)) and G[i] <= 0 and MORT(i) and MORT(i) < n - 6 and not any(e in G and any(c in G for c in enf(e)) for e in epo(i))]
        if not z: break
        for i in z: del G[i]; del P[i]
    # la disposition : un arbre par racine, du plus vieux au plus jeune
    def dispose():
        X, fait = {}, set()
        def noeud(i, x):
            fait.add(i); ep = [e for e in epo(i) if e in G and G[e] == G[i] and e not in fait and not any(q in G for q in par(e) if q not in (i,) and i != w)][:1]
            fait.update(ep); ks = [c for c in G if c not in fait and G[c] == G[i] + 1 and (i in par(c) or any(e in par(c) for e in ep))]
            ks.sort(key=lambda c: (NE.get(c, 0), c)); fait.update(ks); x0 = x
            for c in ks: x = noeud(c, x)
            l = 1 + len(ep); lk = x - x0; L = max(l, lk); d = (L - lk) / 2
            if d and ks:
                def dec(c):
                    X[c] += d
                    for e in [e for e in epo(c) if e in X and e not in vus]: vus.add(e); X[e] += d
                    for z in [z for z in X if c in par(z) and z not in vus]: vus.add(z); dec(z)
                vus = set(ks)
                for c in ks: dec(c)
            m = x0 + (sum((X[ks[0]], X[ks[-1]])) / 2 + .5 - x0 if ks else L / 2); m = min(max(m, x0 + l / 2), x0 + L - l / 2)
            for k, q in enumerate([i] + ep): X[q] = m - l / 2 + k
            return x0 + L
        x = 0
        for i in sorted(G, key=lambda i: (G[i], D[i].get('sex') != 'M', -P[i])):
            if i in fait or (any(p in G for p in par(i))): continue
            beau = [e for e in epo(w) if i in par(e) and e in X]
            if beau: X[i] = X[beau[0]]; fait.add(i); continue
            x = noeud(i, x)
        for i in G:
            if i not in X: X[i] = x; x += 1
        for i in seuls: X[i] = x; x += 1
        return X, x
    while True:
        X, x = dispose()
        if x <= LARGE: break
        fe = [i for i in G if P[i] < 85 and i != w and not any(c in G for c in enf(i))] or [i for i in G if P[i] < 90 and i != w]
        if not fe: print('trop large', s['id'], x); break
        i = min(fe, key=lambda i: P[i]); del G[i]; del P[i]
    for i in seuls: G[i] = 0
    haut = min(G.values()); return w0, dits, {i: (round(X[i], 2), G[i] - haut) for i in G}, n
def nom(i):
    p = D[i]
    if i == 'anne-morrier': return ['Anne', 'Morrier']
    if VIVANT(i): return [p['given'].split()[0], '' if 'pingon' in (p.get('family') or '').lower() else (p.get('family') or '').strip()]  # les vivants : le prénom d'usage (demande du propriétaire, 31 XII 2026)
    g = re.sub(r'\s*\(.*?\)', '', p['given']).split(',')[0].strip(); g = '-'.join(g.split('-')[:2]); g = ' '.join(g.split()[:2])
    fa = p.get('family') or ''
    if 'pingon' in fa.lower() or 'pigon' in fa.lower(): return [g, '']
    q = p.get('particle') or ''; fa = re.sub(r'\s*\(.*?\)', '', q + ('' if q.endswith('’') or not q else ' ') + fa).split(' / ')[0].strip()
    if len(fa) > 18: fa = re.split(r'(?<=\w{4})\s+(?=d[eu]?[ ’])', fa)[0]
    if fa and g.endswith(' ' + fa.split()[-1]): g = g[:-len(fa.split()[-1]) - 1]
    return [g, fa]
def aujourdhui():
    """Pierre-Joseph, sa sœur, son frère ; puis leurs enfants et petits-enfants, sur trois lignes pour que les prénoms ne se touchent pas."""
    pl, pas, x = {}, .5, 0
    for a in ('maurice', 'pierre-joseph', 'colette-marie'):
        xa = []
        for b in enf(a):
            k = [c for c in enf(b)]; xb = []
            for c in k or [None]:
                if c: pl[c] = (x, 2 + .47 * (sum(1 for z in pl.values() if z[1] >= 2) % 3))
                xb.append(x); x += pas if c else pas * 1.7
            pl[b] = (sum(xb) / len(xb), 1); xa.append(pl[b][0])
        pl[a] = (sum(xa) / len(xa) if xa else x, 0); x += pas if a != 'colette-marie' else 0
    return None, [], {i: (round(a * .605, 2), b) for i, (a, b) in pl.items()}, 2026
def filtrer_pingon(O):
    """Garde les Pingon, leurs conjoints et les ancêtres nécessaires à la continuité."""
    def est_pingon(i):
        return i in D and bool(re.search(r'pingon|pigon|picon|pico\b|dep[iy]ng', D[i].get('family') or '', re.I))

    def parents(i):
        return [p for p in D[i].get('parents', []) if p in D] if i in D else []

    def conjoints(i):
        return [p for p in D[i].get('spouses', []) if p in D] if i in D else []

    def ancetres(i):
        vus, pile = set(), list(parents(i))
        while pile:
            q = pile.pop()
            if q not in vus:
                vus.add(q); pile.extend(parents(q))
        return vus

    def mariee_dehors(i):
        if not est_pingon(i) or D[i].get('sex') != 'F': return False
        ep = conjoints(i)
        if any(est_pingon(e) for e in ep): return False
        enfants = [c for c in D[i].get('children', []) if c in D]
        return bool(ep) or any(D[c].get('family') and not est_pingon(c) for c in enfants)

    # Les ancêtres de la lignée actuelle restent, même si le nom a changé avant l'époque moderne.
    lignee = set()
    for i in ('hugues', 'anne-pierre', 'julia-pierre', 'pierre-1992'):
        if i in D: lignee.update(ancetres(i)); lignee.add(i)

    output = {}
    for sid, original in O.items():
        o = copy.deepcopy(original)
        ids = [q[0] for q in o['p']]
        if not ids:
            output[sid] = o; continue
        # Les premières scènes retracent les origines avant la fixation du nom.
        if N.get(sid, 2026) < 1225:
            output[sid] = o; continue

        garder = {i for i in ids if est_pingon(i) and not mariee_dehors(i)}
        # Une fille qui est le personnage principal de son moment reste pertinente dans cette scène.
        garder.update(q[0] for q in o['p'] if q[3] == 2 and est_pingon(q[0]))

        necessaires = set()
        for i in garder:
            necessaires.update(ancetres(i))
        garder.update(i for i in ids if i in necessaires and (est_pingon(i) or i in lignee or any(
            j in garder and i in parents(j) for j in ids)))

        # Conjoints montrés des membres conservés ; pas les maris des filles mariées hors de la Maison,
        # sauf si cette fille est elle-même le sujet du moment.
        membres = set(garder)
        for i in ids:
            if i in garder: continue
            for e in conjoints(i):
                if e in membres and est_pingon(e):
                    if not mariee_dehors(e) or any(q[0] == e and q[3] == 2 for q in o['p']):
                        garder.add(i)
        # Scènes dont le personnage central appartient à une branche alliée ancêtre de la Maison.
        for q in o['p']:
            if q[3] == 2 and q[0] in lignee:
                garder.add(q[0])

        if len(garder) == len(ids):
            output[sid] = o; continue
        # Les parents d'une épouse venue d'une autre famille ne font pas partie de la lignée.
        for i in list(garder):
            if i not in lignee and not est_pingon(i) and i in D:
                epoux = any(e in garder and est_pingon(e) for e in conjoints(i))
                if not epoux:
                    garder.remove(i)

        if not garder:
            # Une scène ancienne consacrée à la recherche des origines garde son personnage.
            if not any(est_pingon(i) for i in ids):
                output[sid] = original; continue

        o['p'] = [q for q in o['p'] if q[0] in garder]
        o['c'] = [c for c in o['c'] if c[0] in garder and c[1] in garder]
        liens = []
        for ps, i, dots in o['d']:
            remaining = [q for q in ps if q in garder]
            if i in garder and remaining: liens.append([remaining, i, dots])
        o['d'] = liens

        if sid == 'aujourdhui' and o['p']:
            # Maurice et Pascal à gauche ; Pierre-Joseph et ses descendants à droite.
            positions = {
                'maurice': (.10, 0), 'pierre-joseph': (2.60, 0),
                'pascal': (.10, 1), 'claude-pj': (1.05, 1),
                'pierre-1952': (2.00, 1), 'jean-1952': (3.40, 1),
                'pierre-1992': (.10, 2),
                'anne-pierre': (1.80, 2), 'julia-pierre': (2.20, 2.94),
                'laureline': (2.85, 2), 'louis-jean': (3.23, 2.47),
                'charles-jean': (3.61, 2.94), 'hugues': (4.00, 2),
            }
            for q in o['p']:
                if q[0] in positions: q[1], q[2] = positions[q[0]]
        elif o['p']:
            gauche = min(q[1] for q in o['p'])
            if gauche > 0:
                for q in o['p']: q[1] = round(q[1] - gauche, 2)
        output[sid] = o
    return output

O, noms, avant, avant_id = {}, {}, None, [None]
for s in S:
    a = aujourdhui() if s['id'] == 'aujourdhui' else arbre(s, avant)
    if s['walker'].get('id') in D: avant, avant_id[0] = s['walker']['id'], s['id']
    if not a: O[s['id']] = {'p': [], 'c': [], 'd': []}; continue
    w, dits, pl, n = a; c, d = [], []
    for i in pl:
        for e in epo(i):
            if e in pl and [e, i] not in c and pl[e][1] == pl[i][1] and abs(pl[e][0] - pl[i][0]) < 1.6: c.append([i, e])
    for i in pl:
        ps = [q for q in par(i) if q in pl]
        if ps:
            st = {l['id']: l.get('status') for l in D[i].get('parentLinks', []) if isinstance(l, dict)}
            d.append([ps, i, 0 if st.get(ps[0]) in ('acte', 'arret') else 1])
    for i in pl: noms[i] = nom(i)
    O[s['id']] = {'p': [[i, x, y, 2 if i == w and s['id'] != 'aujourdhui' else 1 if i in dits else 0, 0 if VIVANT(i) or i == 'maurice' else 1 if (MORT(i) or NE.get(i, n) + 72) < n else 0] for i, (x, y) in pl.items()], 'c': c, 'd': d}
O = filtrer_pingon(O)
noms = {i: v for i, v in noms.items() if any(q[0] == i for o in O.values() for q in o['p'])}
j = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
(R / 'scripts/voyage/src/arbre.js').write_text('// Écrit par scripts/voyage/arbre.py. p : personne, colonne, rang, 2 marcheur 1 présent, 1 mort ; c : couples ; d : parents, enfant, 1 pointillé.\nexport const NOMS = {\n' + ',\n'.join(j(k) + ':' + j(v) for k, v in sorted(noms.items())) + '\n};\nexport const ARBRE = {\n' + ',\n'.join(j(k) + ':' + j(v) for k, v in O.items()) + '\n};\n', encoding='utf8')
if 'voir' in sys.argv:
    for k, o in O.items():
        print('==', k)
        for r in sorted({p[2] for p in o['p']}): print('  ', '  '.join(f"{p[1]:g}:{noms[p[0]][0] or '·'}{' ' + noms[p[0]][1] if noms[p[0]][1] else ''}{'*' * p[3]}{'†' if p[4] else ''}" for p in sorted(o['p'], key=lambda p: p[1]) if p[2] == r))
        xs = collections.Counter((p[1], p[2]) for p in o['p']); [print('   !! superposés', z) for z, m in xs.items() if m > 1]
