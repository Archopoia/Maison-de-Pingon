// La petite carte, en haut à droite : au crayon, sans bords, elle suit le marcheur de lieu en lieu.
// LIEUX : largeur montrée en kilomètres, puis un ou deux points [latitude, longitude, nom fr, nom en] ; 'flou' : le lieu exact n'est pas connu, on ne pose pas de point.
const AIX = [43.53, 5.447, 'Aix'], ARANC = [45.931, 5.519, 'Aranc'], CHY = [45.565, 5.918, 'Chambéry'], CUSY = [45.768, 6.027, 'Cusy'], ANNECY = [45.899, 6.129, 'Annecy'], TURIN = [45.07, 7.687, 'Turin'], LYON = [45.764, 4.836, 'Lyon'];
export const LIEUX = {
  'bingium-107': [620, [49.967, 7.895, 'Bingen']], 'pinger-757': [420, [49.967, 7.895, 'Bingen']], 'conques-1095': [900, [48.26, 7.454, 'Sélestat'], [44.599, 2.397, 'Conques']], 'douce-1112': [520, [44.1, 3.078, 'Millau'], [43.29, 5.365, 'Marseille']], 'vabres-1235': [420, [43.946, 2.838, 'Vabres']],
  'sapaudia-443': [260, [46.441, 6.247, 'Begnins']], 'becco-clermont': [420, [45.777, 3.087, 'Clermont']], 'begon-816': [900, [50.2, 5.6], 'flou'], 'ad-pigo-832': [240, [45.937, 4.617, 'Theizé']],
  'grimoardus-conques': [380, [44.599, 2.397, 'Conques']], 'village-begon-1150': [360, [44.09, 2.548, 'La Selve']],
  'henry-1225': [380, AIX], 'contrat-1239': [340, AIX], 'testament-1253': [340, AIX], 'artaude-fleurs': [380, [43.62, 5.5], 'flou'], 'consul-1256': [340, AIX], 'chieri-1275': [380, [45.011, 7.821, 'Chieri']], 'morges-1295': [260, [46.511, 6.498, 'Morges']],
  'bermond-1332': [340, AIX], 'chancelier-1337': [760, [50.087, 14.42, 'Prague'], [44.138, 4.808, 'Orange']], 'nuit-aix-1337': [300, AIX], 'vers-la-savoie': [400, [44.564, 6.495], CHY], 'yolande-1418': [340, AIX],
  'aranc-1424': [210, ARANC], 'noces-1437': [190, ARANC], 'sion-1446': [280, [46.234, 7.36, 'Sion']], 'rhodes-1463': [1300, [36.434, 28.218, 'Rhodes', 'Rhodes']], 'missel-1467': [200, CHY], 'maison-forte-1480': [160, [45.597, 5.877, 'La Motte']], 'chapelle-1521': [190, ARANC], 'naissance-1525': [180, CHY],
  'pavie-1525': [420, [45.26, 6.9], [45.185, 9.155, 'Pavie', 'Pavia']], 'malte-1549': [620, [45.597, 5.877, 'La Motte'], [43.1, 7.1], 'flou'], 'retour-aix-1560': [340, AIX], 'nostradamus-1560': [340, AIX], 'cusy-1563': [420, [45.35, 6.8], 'flou'], 'armes-1566': [320, AIX], 'lettre-1573': [360, TURIN, ANNECY], 'amour-1585': [160, CUSY],
  'bologne-1588': [480, [44.495, 11.343, 'Bologne', 'Bologna']], 'cloche-1598': [190, ANNECY], 'duel-1598': [190, [45.186, 5.757], 'flou'], 'sales-1603': [150, [45.73, 6.05, 'Le Crest']], 'jumeaux-1620': [160, CUSY], 'plume-1635': [190, ARANC], 'clouterie-1637': [170, ANNECY], 'boyeux-1644': [130, [45.978, 5.512, 'Boyeux'], ARANC], 'foire-1651': [160, CUSY],
  'saint-jean-de-luz': [560, [43.388, -1.663, 'Saint-Jean-de-Luz']], 'rhin-1672': [620, [51.86, 6.1], 'flou'], 'etrepigney-1698': [260, [47.157, 5.678, 'Étrepigney']], 'donation-1712': [200, ANNECY], 'danse-1725': [170, [46.086, 5.545, 'Vieu-d’Izenave']], 'metz-1737': [420, [49.119, 6.176, 'Metz']], 'rousseau-1738': [190, CHY], 'voltaire-1761': [170, [46.232, 6.08, 'Feuillasse']],
  'comedie-1765': [150, [46.256, 6.108, 'Ferney']], 'arret-1779': [460, TURIN, [47.092, 5.49, 'Dole']], 'reconnus-1781': [220, LYON], 'pyroscaphe-1783': [260, LYON], 'deux-sous-1786': [190, LYON], 'noces-1789': [190, ARANC], 'roi-1790': [170, LYON], 'noel-1790': [160, [45.688, 5.905, 'Marlioz']], 'communion-1799': [180, [45.775, 4.778, 'Écully']], 'la-force-1799': [480, [48.857, 2.352, 'Paris']],
  'aumone-1805': [170, [45.867, 5.945, 'Rumilly']], 'aranc-1860': [190, ARANC], 'belley-1906': [170, [45.759, 5.689, 'Belley']], 'lyon-1923': [260, LYON], 'grues-1949': [180, ANNECY], 'cables-1958': [240, [45.72, 6.4], 'flou'], 'aujourdhui': [150, [45.865, 6.165]],
};
// repères : latitude, longitude, fr, en, largeur (km) au-delà de laquelle le nom se tait
const VILLES = [[48.857, 2.352, 'Paris', 'Paris', 2600], [45.764, 4.836, 'Lyon', 'Lyon', 1500], [45.07, 7.687, 'Turin', 'Turin', 1300], [43.296, 5.37, 'Marseille', 'Marseille', 1300], [46.204, 6.143, 'Genève', 'Geneva', 900], [41.903, 12.496, 'Rome', 'Rome', 2600], [40.85, 14.268, 'Naples', 'Naples', 2600], [37.98, 23.73, 'Athènes', 'Athens', 2600], [41.01, 28.97, 'Constantinople', 'Constantinople', 2600], [45.44, 12.33, 'Venise', 'Venice', 1500], [45.46, 9.19, 'Milan', 'Milan', 900], [44.41, 8.93, 'Gênes', 'Genoa', 900], [43.6, 1.444, 'Toulouse', 'Toulouse', 1100], [44.838, -.579, 'Bordeaux', 'Bordeaux', 1100], [50.776, 6.084, 'Aix-la-Chapelle', 'Aachen', 1100], [47.322, 5.041, 'Dijon', 'Dijon', 700], [45.188, 5.725, 'Grenoble', 'Grenoble', 420], [43.95, 4.806, 'Avignon', 'Avignon', 420], [45.565, 5.918, 'Chambéry', 'Chambéry', 300], [45.899, 6.129, 'Annecy', 'Annecy', 260], [46.52, 6.633, 'Lausanne', 'Lausanne', 330], [44.933, 4.892, 'Valence', 'Valence', 420], [47.092, 5.49, 'Dole', 'Dole', 330], [48.573, 7.752, 'Strasbourg', 'Strasbourg', 800], [43.703, 7.266, 'Nice', 'Nice', 600], [45.777, 3.087, 'Clermont', 'Clermont', 480], [44.35, 2.575, 'Rodez', 'Rodez', 420], [52.37, 4.9, 'Amsterdam', 'Amsterdam', 800], [50.94, 6.96, 'Cologne', 'Cologne', 760], [45.759, 5.689, 'Belley', 'Belley', 190], [46.205, 5.226, 'Bourg', 'Bourg', 260], [46.153, 5.606, 'Nantua', 'Nantua', 200], [43.837, 4.36, 'Nîmes', 'Nîmes', 330], [44.494, 11.343, 'Bologne', 'Bologna', 700], [43.77, 11.256, 'Florence', 'Florence', 760], [45.866, 5.945, 'Rumilly', 'Rumilly', 170], [48.692, 6.184, 'Nancy', 'Nancy', 480], [46.307, 4.828, 'Mâcon', 'Mâcon', 280]];
const borne = (a, b, x) => Math.min(b, Math.max(a, x)), doux = x => { x = borne(0, 1, x); return x * x * (3 - 2 * x); }, KM = 111.2, h2 = (i, j) => { const s = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return s - Math.floor(s); };
export class Carte {
  constructor(cv, ids, L) { this.cv = cv; this.c = cv.getContext('2d'); this.L = L; this.cle = ''; this.D = ids.map(i => { const [w, ...r] = LIEUX[i], flou = r[r.length - 1] === 'flou', p = flou ? r.slice(0, -1) : r; return { w, p, flou }; }); }
  async charge(url) {
    const b = await (await fetch(url)).arrayBuffer(), n = new DataView(b).getUint32(0, true), t = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))); let o = 4 + n;
    this.G = t.g.map(([x, y, p, nx, ny]) => { const g = { x, y, p, nx, ny, d: new Uint8Array(b, o, nx * ny) }; o += nx * ny; return g; }); o += o % 2; const P = new Int16Array(b.slice(o)); this.T = []; let k = 0;
    for (let i = 0; i < t.l.length; i += 3) { const m = t.l[i + 2], q = new Float32Array(m * 2); let a = 99, c = 99, d = -99, e = -99; for (let j = 0; j < m; j++, k++) { const x = q[j * 2] = P[k * 2] / 500, y = q[j * 2 + 1] = P[k * 2 + 1] / 500; a = Math.min(a, x); d = Math.max(d, x); c = Math.min(c, y); e = Math.max(e, y); } this.T.push({ g: t.l[i], r: t.l[i + 1], q, a, c, d, e, s: Math.hypot(d - a, e - c) }); }
    const g = document.createElement('canvas'); g.width = g.height = 160; const x = g.getContext('2d'), im = x.createImageData(160, 160); for (let i = 0; i < 25600; i++) im.data[i * 4 + 3] = Math.pow(h2(i % 160, i / 160 | 0), 2.2) * 215; x.putImageData(im, 0, 0); this.grain = g; this.taille();
  }
  taille() { const r = this.cv.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1); this.w = r.width; this.h = r.height; this.d = d; this.cv.width = Math.round(r.width * d); this.cv.height = Math.round(r.height * d); this.cle = ''; }
  haut(x, y) { // 0 : mer au large … 21 : rivage … 255 : sommets ; interpolé
    const f = this.G[1], g = x > f.x + .1 && y > f.y + .1 && x < f.x + f.nx * f.p - .1 && y < f.y + f.ny * f.p - .1 ? f : this.G[0], u = borne(0, g.nx - 1.01, (x - g.x) / g.p - .5), v = borne(0, g.ny - 1.01, g.ny - (y - g.y) / g.p - .5), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * g.nx + i, d = g.d;
    return (d[k] * (1 - a) + d[k + 1] * a) * (1 - b) + (d[k + g.nx] * (1 - a) + d[k + g.nx + 1] * a) * b;
  }
  // où est le marcheur : i, j les deux moments, u le chemin entre eux, s l'avancée dans le moment
  ou(i, j, u, s) {
    const A = this.D[i], B = this.D[j], va = (D, s) => { const [p, q] = D.p; if (!q) return [p[1], p[0]]; const e = doux((s - .08) / .75); return [p[1] + (q[1] - p[1]) * e, p[0] + (q[0] - p[0]) * e]; };
    if (i === j) { const m = va(A, s); return { m, w: A.w, fl: A.flou ? 1 : 0 }; }
    const a = va(A, 1), b = va(B, 0), e = doux(u), m = [a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e], d = Math.hypot((b[0] - a[0]) * Math.cos(m[1] / 57.3), b[1] - a[1]) * KM, w = Math.exp(Math.log(A.w) * (1 - e) + Math.log(B.w) * e); return { m, w: w + (Math.max(w, d * 1.25) - w) * Math.sin(Math.PI * e), fl: (A.flou ? 1 : 0) * (1 - e) + (B.flou ? 1 : 0) * e };
  }
  dessine(i, j, u, s, cran) {
    if (!this.T || !this.w) return; s = i === j && this.D[i].p[1] ? s : 1; const cle = [i, j, u.toFixed(3), s.toFixed(3), cran].join(); if (cle === this.cle) return; this.cle = cle;
    const c = this.c, W = this.w, H = this.h, o = this.ou(i, j, u, s), [X0, Y0] = o.m, k = W / (o.w / KM), kx = k * Math.cos(Y0 / 57.3), px = x => W / 2 + (x - X0) * kx, py = y => H / 2 - (y - Y0) * k, dx = W / 2 / kx, dy = H / 2 / k, tr = n => (h2(n, cran % 4) - .5);
    c.setTransform(this.d, 0, 0, this.d, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.clearRect(0, 0, W, H); c.lineCap = 'round'; c.lineJoin = 'round';
    // relief et mer : des hachures ancrées au sol, dont la trame se resserre quand on approche
    const ideal = 6.2 / k, n = Math.floor(Math.log2(ideal / .01)), g = .01 * 2 ** n, f = Math.log2(ideal / .01) - n, gx = g / Math.cos(46 / 57.3), S = [[], [], [], [], [], [], [], []], ref = 21 * (g / .04) ** -.12 * .9;
    for (let a = Math.floor((X0 - dx) / gx); a <= (X0 + dx) / gx; a++) for (let b = Math.floor((Y0 - dy) / g); b <= (Y0 + dy) / g; b++) {
      const fa = (a & 1 || b & 1) ? 1 - f : 1; if (fa < .06) continue; const r1 = h2(a, b) - .5, r2 = h2(b, a + 9) - .5, x = (a + r1 * .8) * gx, y = (b + r2 * .8) * g, z = this.haut(x, y), X = px(x), Y = py(y), q = Math.hypot((X - W / 2) / W, (Y - H / 2) / H) * 2; if (q > 1.02) continue;
      if (z < 20.5) { const l = 4.5 + r1 * 3, al = fa * (.2 + .8 * (z / 20) ** 2); if (al > .12) S[al > .6 ? 0 : 1].push(X - l, Y + r2 + tr(a) * .6, X + l, Y - .9 + r2); continue; }
      const e = g * .7, ax = (this.haut(x + e / .7, y) - this.haut(x - e / .7, y)) / 2, ay = (this.haut(x, y + e) - this.haut(x, y - e)) / 2, p = Math.hypot(ax, ay), om = p ? (ax * -.55 + ay * .83) / p : 0, v = p / ref * (.5 + .75 * Math.max(0, -om) - .25 * Math.max(0, om)) * fa; // la lumière vient du nord-ouest
      if (v > .1) { const l = (3.2 + Math.min(3.4, p / ref * 3)) / p, w = tr(a + b * 3) * .5; S[v > .75 ? 2 : v > .42 ? 3 : v > .22 ? 4 : 5].push(X - ax * l + w, Y + ay * l, X + ax * l, Y - ay * l + w); }
      else if (z < 60 && r1 > -.2) S[6].push(X - 2.6, Y + 3 + r2, X + 2.6, Y - 3 + r2); else if (z > 175) S[7].push(X - 1.5, Y, X + 1.5, Y);
    }
    const ST = [['#5f86b8', .62, 1.15], ['#7d9fc9', .4, 1], ['#4d4160', .72, 1.25], ['#6a5c7c', .58, 1.1], ['#857693', .46, 1], ['#a08f9f', .34, .95], ['#a3ad62', .34, 1.05], ['#9fb2cf', .2, .8]];
    S.forEach((q, m) => { if (!q.length) return; c.strokeStyle = ST[m][0]; c.globalAlpha = ST[m][1]; c.lineWidth = ST[m][2]; c.beginPath(); for (let a = 0; a < q.length; a += 4) { c.moveTo(q[a], q[a + 1]); c.lineTo(q[a + 2], q[a + 3]); } c.stroke(); });
    // l'eau et les rivages : deux passages de crayon
    const suit = (t, ex) => { const q = t.q; let lx = 1e9, ly = 1e9; for (let a = 0; a < q.length; a += 2) { const X = px(q[a]), Y = py(q[a + 1]); if (a && a < q.length - 2 && Math.abs(X - lx) + Math.abs(Y - ly) < 1.6) continue; const w = ex * (h2(q[a] * 50 | 0, ex * 7 + cran % 4) - .5); a ? c.lineTo(X + w, Y + w) : c.moveTo(X + w, Y + w); lx = X; ly = Y; } };
    const vu = this.T.filter(t => t.a < X0 + dx && t.d > X0 - dx && t.c < Y0 + dy && t.e > Y0 - dy), rmax = o.w > 1000 ? 5 : o.w > 600 ? 6 : o.w > 420 ? 8 : o.w > 300 ? 10 : 12;
    for (const t of vu) if (t.g === 2 && t.s * k > 3) { c.beginPath(); suit(t, .4); c.closePath(); c.globalAlpha = .5; c.fillStyle = '#86a9d3'; c.fill(); c.globalAlpha = .8; c.strokeStyle = '#4e6f9f'; c.lineWidth = 1; c.stroke(); }
    c.strokeStyle = '#5b82b5'; for (const t of vu) if (t.g === 1 && t.r <= rmax) { c.globalAlpha = t.r < 7 ? .85 : .5; c.lineWidth = t.r < 7 ? 1.35 : .9; c.beginPath(); suit(t, .7); c.stroke(); }
    c.strokeStyle = '#3f3850'; for (const p of [0, 1]) { c.globalAlpha = p ? .45 : .85; c.lineWidth = p ? .8 : 1.15; c.beginPath(); for (const t of vu) if (t.g === 0 && t.s * k > 2) suit(t, p ? 1.9 : .5); c.stroke(); }
    // le grain du papier, comme dans les scènes
    c.globalAlpha = 1; c.globalCompositeOperation = 'destination-out'; c.fillStyle = c.createPattern(this.grain, 'repeat'); c.fillRect(0, 0, W, H); c.globalCompositeOperation = 'source-over';
    // le chemin déjà fait : les derniers pas seulement, qui s'effacent
    const BL = '#1f3f7d', pt = (m, D) => D[m]; c.strokeStyle = BL; c.setLineDash([1.2, 4.2]); let q = [px(X0), py(Y0)], a = .85; c.lineWidth = 1.7;
    const etapes = []; for (let m = i === j ? i : i; m >= Math.max(0, i - 4); m--) { const p = this.D[m].p; if (m === i && i === j) { if (p[1] && s > .08) etapes.push(p[0]); } else { if (p[1]) etapes.push(p[1]); etapes.push(p[0]); } }
    for (const e of etapes) { const x = px(e[1]), y = py(e[0]), d = Math.hypot(x - q[0], y - q[1]); if (d < 3) continue; c.globalAlpha = a; c.beginPath(); c.moveTo(q[0], q[1]); c.quadraticCurveTo((x + q[0]) / 2 + (y - q[1]) * .13, (y + q[1]) / 2 - (x - q[0]) * .13, x, y); c.stroke(); q = [x, y]; a *= .62; if (a < .15) break; }
    c.setLineDash([]);
    // les noms, puis le marcheur
    const f1 = W < 300 ? 9.5 : 12, pris = [[px(X0) - 6.5, py(Y0) - 6.5, px(X0) + 6.5, py(Y0) + 6.5]]; c.lineWidth = 3; c.strokeStyle = '#fff';
    const nom = (t, x, y, al, gras) => { c.font = `${gras ? '600' : 'italic 400'} ${gras ? f1 + 1 : f1}px "Source Serif 4", Georgia, serif`; const l = c.measureText(t).width; for (const [X, Y] of gras ? [[x + 9, y + 4], [x - 9 - l, y + 4], [x - l / 2, y - 11]] : [[x + 5, y + 3.5], [x - 5 - l, y + 3.5]]) { const b = [X - 2, Y - f1, X + l + 2, Y + 3]; if (X < W * .05 || X + l > W * .95 || pris.some(p => p[0] < b[2] && p[2] > b[0] && p[1] < b[3] && p[3] > b[1])) continue; pris.push(b); c.globalAlpha = al; c.strokeText(t, X, Y); c.fillText(t, X, Y); return true; } };
    const loin = (x, y) => Math.hypot((x - W / 2) / W, (y - H / 2) / H) * 2, dit = new Set();
    const D = this.D[i === j ? i : u < .5 ? i : j], fa = i === j ? 1 : Math.abs(u - .5) * 2; c.fillStyle = BL;
    if (fa > .3) for (const p of D.p) if (p[2]) { const x = px(p[1]), y = py(p[0]); if (loin(x, y) < .85 && nom(p[2 + this.L] || p[2], x, y, fa, 1)) { dit.add(p[2]); c.beginPath(); c.globalAlpha = fa * .8; c.arc(x, y, 2, 0, 7); c.fill(); } }
    c.fillStyle = '#4b4358'; for (const v of VILLES) { if (o.w > v[4] * 1.25 || dit.has(v[2])) continue; const x = px(v[1]), y = py(v[0]), r = loin(x, y); if (r > .8 || Math.hypot(x - px(X0), y - py(Y0)) < 7) continue; const al = .85 * borne(0, 1, (v[4] * 1.25 - o.w) / (v[4] * .2)) * borne(0, 1, (.85 - r) * 5); if (al > .08 && nom(v[2 + this.L], x, y, al)) { c.beginPath(); c.arc(x, y, 1.4, 0, 7); c.fill(); } }
    const x = px(X0), y = py(Y0); c.fillStyle = c.strokeStyle = BL;
    if (o.fl > .02) { c.globalAlpha = o.fl * .55; c.lineWidth = 1.1; for (const e of [0, 1]) { c.beginPath(); c.ellipse(x + tr(e), y + tr(e + 5), W * .085 + e * 1.6, W * .07 - e, .3 + e * .2, .2 * e, 6.1 + e * .3); c.stroke(); } }
    if (o.fl < .98) { c.globalAlpha = 1 - o.fl; c.beginPath(); c.arc(x, y, 3.4, 0, 7); c.fill(); c.globalAlpha *= .7; c.lineWidth = 1.2; c.beginPath(); c.ellipse(x + tr(3) * .8, y + tr(4) * .8, 7.4, 6.8, .4, .3, 6.4); c.stroke(); }
    c.globalAlpha = 1;
  }
}
