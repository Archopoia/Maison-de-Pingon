"""Le dernier plan du voyage : tous les personnages rangés par génération derrière les vivants, leurs liens, leurs habits.
python3 scripts/voyage/monde.py   écrit scripts/voyage/src/plan.js (à refaire après arbre.py quand data/family.json change)
Les personnes : celles des soixante-quatorze moments, leurs conjoints et tous leurs ascendants. Trait plein : acte ou arrêt ; pointillé : mémoire de la maison ou lien colligé."""
import json, re, pathlib, collections, unicodedata, sys
ICI = pathlib.Path(__file__).resolve().parent
src = (ICI / 'arbre.py').read_text(encoding='utf8').split('O, noms, avant')[0].replace('__file__', repr(str(ICI / 'arbre.py')))
exec(src)
PAS, ECART, COUPLE = 1.95, 1.75, 1.05                          # mètres : entre deux rangs, entre voisins, entre époux
JOUR = {p['id'] for p in D.values() if VIVANT(p['id'])}
G = set(VU)
def ascend(i):
    for p in par(i):
        if p not in G: G.add(p); ascend(p)
for i in list(VU): ascend(i)
for b in ('maurice', 'pierre-joseph', 'colette-marie'): G.update(enf(b))  # la génération d'avant celle du lac
G = [i for i in G if bon(i)]
# Dernier plan du Voyage : les Pingon, leurs conjoints et les figures des origines.
ORIGINES_MONDE = {'bego-jordani-vergna', 'guillaume-alaman-begon-1150', 'deusde-de-begoin-1150',
                  'willelmus-grimoardi-1074', 'arnaldus-grimoardi-1074', 'begon-iii-conques',
                  'grimoardus-de-pigon-1076', 'begon-paris-816', 'elpheid-alpaide', 'becco-clermont-vie'}
def garder_monde(ids):
    def pingon_(i):
        return i in D and bool(re.search(r'pingon|pigon|picon|pico\b|dep[iy]ng', D[i].get('family') or '', re.I))
    def sp(i):
        return [e for e in D[i].get('spouses', []) if e in D]
    def gardee(i):
        if not pingon_(i): return False
        if D[i].get('sex') == 'F':
            ep = sp(i)
            if any(pingon_(e) for e in ep): return True
            enfants = [c for c in D[i].get('children', []) if c in D]
            if ep or any(D[c].get('family') and not pingon_(c) for c in enfants): return False
        return True
    membres = {i for i in ids if gardee(i)}
    garder = membres | {i for i in ids if i in ORIGINES_MONDE}
    for i in ids:
        if any(e in membres for e in sp(i)) or any(i in sp(e) for e in membres):
            garder.add(i)
    return garder

garder_ = garder_monde(G)
G = [i for i in G if i in garder_]; S_ = set(G)
P_ = {i: [p for p in par(i) if p in S_] for i in G}; E_ = {i: [e for e in epo(i) if e in S_ and not (i in SEULS and e in SEULS)] for i in G}
E_.update({i: epo(i) for i in SEULS if i in S_})
E_ = {i: [e for e in v if e in S_] for i, v in E_.items()}
C_ = collections.defaultdict(list)
for i in G:
    for p in P_[i]: C_[p].append(i)
AN = lambda i: 1960 if i in JOUR else NE.get(i, 1500)
r = {i: max(0, round((1960 - AN(i)) / 30)) for i in G}
for _ in range(400):                                          # un parent toujours derrière son enfant, les époux sur le même rang
    ch = False
    for i in G:
        for p in P_[i]:
            if r[p] < r[i] + 1: r[p] = r[i] + 1; ch = True
        for e in E_[i]:
            m = max(r[i], r[e])
            if r[i] != m or r[e] != m: r[i] = r[e] = m; ch = True
    if not ch: break
rangs = sorted(set(r.values())); r = {i: rangs.index(k) for i, k in r.items()}
R_ = collections.defaultdict(list)
for i in G: R_[r[i]].append(i)
# la suite de la maison, comme sur la page Arbre, là où aucune filiation ne relie déjà les deux
def mene(a, c, v=()): return a == c or any(mene(k, c) for k in C_[a])
PONTS = []
for b in json.load(open(R / 'data/family.json'))['bridges']:
    a, c = b.get('from'), b.get('to')
    if b['kind'] in ('suite', 'claimant', 'continuite') and a in S_ and c in S_ and r[a] > r[c] and not mene(a, c): PONTS.append((a, c))
V_ = collections.defaultdict(list)
for a, c in PONTS: V_[a].append(c); V_[c].append(a)
# les familles voisines : un premier x par parcours depuis les vivants
X, k = {}, [0]
def place(i):
    if i in X: return
    X[i] = k[0]; k[0] += 1
    for e in E_[i]: place(e)
    for p in P_[i]: place(p)
    for c in C_[i] + V_[i]: place(c)
for i in sorted(G, key=lambda i: (r[i], i)): place(i)
for i in G: X[i] = (X[i] / k[0] - .5) * 24
def groupes(l):
    v, o = set(), []
    for i in sorted(l, key=lambda i: X[i]):
        if i in v: continue
        g = [i]; v.add(i)
        for e in sorted(E_[i], key=lambda e: X[e]):
            if e not in v and r[e] == r[i]: g.append(e); v.add(e)
        if len(g) > 2: g = [g[1], g[0]] + g[2:]
        elif len(g) == 2 and D[g[0]].get('sex') == 'F': g.reverse()
        o.append(g)
    return o
def centre(g):
    s = n = 0
    for i in g:
        for j in P_[i] + C_[i]: w = 1.6 if j in C_[i] and D[i].get('sex') == 'M' else 1; s += X[j] * w; n += w
        for j in V_[i]: s += X[j]; n += 1
    return s / n * .95 if n else sum(X[i] for i in g) / len(g)
def range_(g_):
    """place les groupes d'un rang au plus près de leur vœu, sans se toucher (régression isotone)"""
    L = [(len(g) - 1) * COUPLE for g in g_]; dec = [0]
    for a, b in zip(L, L[1:]): dec.append(dec[-1] + a / 2 + b / 2 + ECART)
    v = [centre(g) - d for g, d in zip(g_, dec)]; B = []
    for q in v:
        B.append([q, 1])
        while len(B) > 1 and B[-2][0] > B[-1][0]: b = B.pop(); a = B[-1]; a[0] = (a[0] * a[1] + b[0] * b[1]) / (a[1] + b[1]); a[1] += b[1]
    y = [q for q, n in B for _ in range(n)]
    for g, a, d, l in zip(g_, y, dec, L):
        for m, i in enumerate(g): X[i] = a + d - l / 2 + m * COUPLE
for t in range(300):
    for q in (range(len(rangs)) if t % 2 else reversed(range(len(rangs)))):
        g_ = groupes(R_[q]); g_.sort(key=centre) if t < 220 else None; range_(g_)
for q in range(len(rangs)):                                   # les tout premiers, sans suite écrite : dans l'axe
    if q > max(r[a] for a, c in PONTS if c == 'guillaume-alaman-begon-1150' or a == 'grimoardus-de-pigon-1076'):
        m = sum(X[i] for i in R_[q]) / len(R_[q])
        for i in R_[q]: X[i] -= m
# ceux qu'ils ont croisés : à droite de leur rang, sans trait
AMIS = {('begon-816', 'louis'): ('Louis le Pieux', 'Louis the Pious'), ('consul-1256', 'charles'): ('Charles d’Anjou', 'Charles of Anjou'), ('consul-1256', 'beatrix'): ('Béatrix de Provence', 'Beatrice of Provence'), ('morges-1295', 'louis'): ('Louis de Savoie', 'Louis of Savoy'), ('chancelier-1337', 'roi'): ('Jean de Bohême', 'John of Bohemia'), ('vers-la-savoie', 'amedee'): ('Amédée de Savoie', 'Amadeus of Savoy'), ('yolande-1418', 'reine'): ('la reine Yolande', 'Queen Yolande'), ('nostradamus-1560', 'michel'): ('Nostradamus', 'Nostradamus'), ('cusy-1563', 'duc'): ('Emmanuel-Philibert de Savoie', 'Emmanuel Philibert of Savoy'), ('sales-1603', 'francois'): ('François de Sales', 'Francis de Sales'), ('saint-jean-de-luz', 'louis'): ('Louis XIV', 'Louis XIV'), ('saint-jean-de-luz', 'infante'): ('Marie-Thérèse d’Espagne', 'Maria Theresa of Spain'), ('rousseau-1738', 'rousseau'): ('Jean-Jacques Rousseau', 'Jean-Jacques Rousseau'), ('voltaire-1761', 'voltaire'): ('Voltaire', 'Voltaire'), ('communion-1799', 'vianney'): ('Jean-Marie Vianney', 'Jean-Marie Vianney'), ('la-force-1799', 'guil'): ('Guillotin', 'Guillotin')}
# habits : la scène où on les a vus ; sinon l'usage de leur siècle
CLE = {'elpheid-alpaide': ('begon-816', 'alpaide'), 'deusde-de-begoin-1150': ('village-begon-1150', 'pretre'), 'francoise-chabeu': ('naissance-1525', 'francoise'), 'edouard-pingon': ('pavie-1525', 'pere'), 'francoise-pingon-aix-bologne': ('armes-1566', 'soeur'), 'emmanuel-philibert': ('retour-aix-1560', 'moi'), 'francoise-magdeleine-dole': ('reconnus-1781', 'fm'), 'anne-philippe-augustine-dole': ('reconnus-1781', 'apa'), 'henriette-brunet': ('aranc-1860', 'henr'), 'jean-aime': None, 'jean-baptiste-cf': None, 'pierre-joseph': ('grues-1949', 'moi'), 'catherine-pigono-1434': None, 'colette-marie': None, 'philibert-jumeau-1620': None, 'innocent-jumeau-1620': None, 'claude-antoine-1698': None, 'jouffroy-abbans': None, 'nicol-malte-tradition': ('rhodes-1463', 'nicod'), 'augustin-charles-dole': ('arret-1779', 'moi'), 'guillaume-oraison': ('contrat-1239', 'pere'), 'francoise-leschenard': ('etrepigney-1698', 'fran'), 'berard': ('amour-1585', 'moi'), 'jeanne-reine-pingon': ('noel-1790', 'reine'), 'marie-jeanne-deloble': ('lyon-1923', 'marie'), 'willelmus-grimoardi-1074': ('grimoardus-conques', 'will'), 'henry-aix-1225': ('henry-1225', 'moi'), 'louis-religieux-henry': ('testament-1253', 'louis'), 'alexandre-fils-henry': ('testament-1253', 'alex'), 'jacques-pingon-chieri-1275': ('chieri-1275', 'moi'), 'antoine-fils-francois': ('noces-1437', 'moi'), 'aime-vincent': ('la-force-1799', 'moi')}
sc = (ICI / 'src/scenes.js').read_text(encoding='utf8'); LIGNE = {m[1]: m[2] for m in re.finditer(r"\n  '?([\w-]+)'?: \{(.*)", sc)}
plat = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalpha())
def habit(i):
    if i in CLE: return CLE[i]
    for s in S:
        if s['walker'].get('id') == i: return (s['id'], 'moi')
    for s in S:
        for q in s['others']:
            if q.get('id') == i:
                for k_ in re.findall(r"[{ ,]'?(\w+)'?: (?:face\(H|\{ (?:base: 'debout', )?h:|face\()", LIGNE[s['id']][LIGNE[s['id']].find('gens:'):]):
                    if len(k_) > 3 and plat(D[i]['given']).startswith(plat(k_)[:5]): return (s['id'], k_)
    return None
MONTE = {'henry-aix-1225': 'henry-1225', 'guillaume-alaman-begon-1150': 'village-begon-1150', 'bermond-aix-1332': 'bermond-1332', 'jean-1295': 'morges-1295', 'berard': 'amour-1585', 'jacques-rhin-1672': 'rhin-1672', 'pierre-damoiseau': 'vers-la-savoie'}
z = lambda k: round(3.2 + k * PAS, 2)
gens, idx = [], {}
for q in range(len(rangs)):
    for i in sorted(R_[q], key=lambda i: X[i]):
        idx[i] = len(gens); h = habit(i); n = nom(i)
        gens.append([round(X[i], 2), z(q), AN(i), 1 if D[i].get('sex') == 'F' else 0, ' '.join(n).strip(), 0, ':'.join(h) if h else 0, MONTE.get(i, 0)])
an_s = {s['id']: N[s['id']] for s in S}; cote = collections.Counter()
for (s, k_), (fr, en) in AMIS.items():
    a = an_s[s] - 40; q = min(range(len(rangs)), key=lambda q: abs(sum(AN(i) for i in R_[q]) / len(R_[q]) - a)); x = max(X[i] for i in R_[q]) + 4.2 + cote[q] * 1.5; cote[q] += 1
    gens.append([round(x, 2), z(q), a, 0, fr, en if en != fr else 0, s + ':' + k_, 0])
liens = []
for i in G:
    if P_[i]:
        st = {l['id']: l.get('status') for l in D[i].get('parentLinks', []) if isinstance(l, dict)}
        liens.append([[idx[p] for p in P_[i]], idx[i], 0 if st.get(P_[i][0]) in ('acte', 'arret', 'preuve') else 1])
for a, c in PONTS: liens.append([[idx[a]], idx[c], 2])
couples = sorted({tuple(sorted((idx[i], idx[e]))) for i in G for e in E_[i] if abs(X[i] - X[e]) < 1.4})
j = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
(ICI / 'src/plan.js').write_text('// Écrit par scripts/voyage/monde.py. gens : x, z, naissance (estimée), femme, nom, nom anglais, habit (scène:rôle), cheval ; liens : parents, enfant, 1 pointillé.\nexport const GENS = [\n' + ',\n'.join(map(j, gens)) + '\n], LIENS = ' + j(liens) + ', COUPLES = ' + j(couples) + ';\n', encoding='utf8')
print(len(gens), 'personnes,', len(liens), 'filiations,', len(couples), 'couples,', len(rangs), 'rangs ; fond', z(len(rangs) - 1), '; x', min(g[0] for g in gens), max(g[0] for g in gens))
if 'voir' in sys.argv:
    for q in range(len(rangs)): print(q, round(sum(AN(i) for i in R_[q]) / len(R_[q])), ' '.join(f"{X[i]:.1f}:{nom(i)[0]}{'*' if habit(i) else ''}" for i in sorted(R_[q], key=lambda i: X[i])))
    for i in VU:
        if i in S_ and not habit(i): print('habit du siècle :', i)
