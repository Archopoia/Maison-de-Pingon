// Le voyage : une seule marche, du Léman des Burgondes à aujourd'hui. Tout dépend du temps, donc on peut avancer et reculer.
import { Monde, chargeFoule, vue, DUREE } from './monde.js';
import { Moteur, T, commun, matiere, traits, hasard } from './moteur.js';
import * as P from './personnages.js';
import { Decor, C } from './decors.js';
import { SCENES, HABITS, AMBIANCES } from './scenes.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), PI = Math.PI, L = P.lisse, mixn = (a, b, t) => a + (b - a) * t;
const AX = V(1, 0, 0), AY = V(0, 1, 0), AZ = V(0, 0, 1), SELLE = 1.46, qx = (ax, a) => new T.Quaternion().setFromAxisAngle(ax, a);
const PAS = { marche: [[2, 34], 0] }; // boucle de marche
const REPOS = [['lent', 2.8], ['debout', 0], ['lent', 2.67], ['debout', 1.1]]; // façons tranquilles de se tenir debout
const borne = (v, a, b) => Math.max(a, Math.min(b, v)), tourA = (a, b) => ((b - a + PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI;
// la main (et non le poignet) vise le point ; jamais plus loin que le bras, jamais derrière le dos
function vise(h, s, p, k, pole) {
  const e = h.P[P.OS['arm' + s]], d = p.clone().sub(e), l = d.length(), R = .60 * h.k; k *= L(1.35, .85, l) * L(-.25, .02, p.z); if (k < .01) return;
  h.bras(s, e.clone().addScaledVector(d.normalize(), Math.min(R * .97, Math.max(.16, l - .10 * h.k))), k, pole);
}
// ---- gestes : k poids, t temps local, p paramètre (point déjà ramené au personnage), s main libre
const G = {
  main: (h, k, t, p) => vise(h, 'R', p, k), mainG: (h, k, t, p) => vise(h, 'L', p, k),
  deux: (h, k, t, p) => { vise(h, 'R', p.clone().add(V(-.08, 0, 0)), k); vise(h, 'L', p.clone().add(V(.08, 0, 0)), k); },
  benit: (h, k, t) => h.bras('R', V(-.15 + .05 * Math.sin(t * 1.7), 1.50 + .06 * Math.sin(t * 1.7 + 1.2), .42).multiplyScalar(h.k), k),
  leve: (h, k, t, p, s) => { const x = s === 'L' ? 1 : -1; h.bras(s, V(x * (.36 + .05 * Math.sin(t * 4.2)), 1.66, .26).multiplyScalar(h.k).add(V(0, h.dy, 0)), k, V(x, -.7, -.1)); },
  montre: (h, k, t, p, s) => { const a = h.P[P.OS['arm' + s]].clone(), d = p.clone().sub(a).normalize(); h.tourne(1, qx(AY, borne(Math.atan2(d.x, d.z), -.45, .45) * k * .7)); const e = h.P[P.OS['arm' + s]]; h.bras(s, e.clone().addScaledVector(d, .54 * h.k), k); },
  penche: (h, k, t, p) => { h.tourne(1, qx(AX, (p?.x ?? .3) * k)); },
  baisse: (h, k) => h.leve(-.42 * k), regarde: (h, k) => h.leve(.3 * k),
  ecrit: (h, k, t, p) => { h.tourne(1, qx(AX, .22 * k)); h.leve(-.3 * k); vise(h, 'R', p.clone().add(V(Math.sin(t * 5) * .014 + ((t * .10) % .16) - .1, .04, Math.sin(t * 7) * .006)), k); vise(h, 'L', p.clone().add(V(.24, .02, .0)), k); },
  lit: (h, k) => { h.leve(-.35 * k); },
  berce: (h, k) => { h.leve(-.30 * k); },
  priere: (h, k) => { h.bras('R', V(-.03, 1.20, .27).multiplyScalar(h.k).add(V(0, h.dy, 0)), k, V(-1, -.9, 0)); h.bras('L', V(.03, 1.20, .27).multiplyScalar(h.k).add(V(0, h.dy, 0)), k, V(1, -.9, 0)); h.leve(-.35 * k); },
  hanches: (h, k) => { h.bras('R', V(-.21, 1.0, .06).multiplyScalar(h.k), k, V(-1, 0, -.4)); h.bras('L', V(.21, 1.0, .06).multiplyScalar(h.k), k, V(1, 0, -.4)); },
  baton: (h, k, t) => h.bras('R', V(-.33, 1.12 + .02 * Math.sin(t * 2), .34).multiplyScalar(h.k), k),
  tire: (h, k, t) => { const s = Math.sin(t * 2.0); h.bras('R', V(-.08, 1.42 + .24 * s, .36).multiplyScalar(h.k), k); h.bras('L', V(.08, 1.42 - .24 * s, .36).multiplyScalar(h.k), k); h.tourne(1, qx(AX, (-.04 + .08 * s) * k)); },
  frappe: (h, k, t) => { const s = Math.max(0, Math.sin(t * 5)); h.bras('R', V(-.2, 1.24 + .42 * s, .42 - .1 * s).multiplyScalar(h.k), k); },
  etreint: (h, k) => { h.tourne(1, qx(AX, .10 * k)); h.bras('R', V(-.20, 1.40, .46).multiplyScalar(h.k), k, V(-1, -.5, 0)); h.bras('L', V(.21, 1.17, .42).multiplyScalar(h.k), k, V(1, -.4, 0)); h.tourne(4, qx(AZ, .16 * k)); },
  violon: (h, k, t) => { h.bras('L', V(.26, 1.34, .40).multiplyScalar(h.k), k, V(.6, -1, 0)); h.bras('R', V(-.06 - .12 * Math.sin(t * 5), 1.26 + .03 * Math.sin(t * 5), .34).multiplyScalar(h.k), k, V(-1, -.4, 0)); h.tourne(4, qx(AZ, -.22 * k)); },
  duel: (h, k, t, p) => { const s = p?.x || 0, a = Math.sin(t * 2.7 + s), b = Math.sin(t * 4.1 + s * 2); h.bras('R', V(-.18 + .06 * b, 1.24 + .08 * b, .44 + .10 * a).multiplyScalar(h.k), k); h.bras('L', V(.34, 1.36, -.14).multiplyScalar(h.k), k); h.od = new T.Quaternion().setFromUnitVectors(AY, V(.06 + .12 * b, .22 + .16 * a, 1).normalize()); },
};
G.leveG = G.leve;
const ATTENTIF = new Set(['baisse', 'ecrit', 'lit', 'berce', 'priere', 'regarde', 'montre', '=montre']), FIXES = new Set(['main', 'mainG', 'deux']);
// gestes du bas du corps : hauteur du bassin et pieds
const BAS = {
  genou: h => ({ y: .50, l: [V(.10, .09, .34), V(.1, .3, 1)], r: [V(-.12, .11, -.42), V(-.1, -1, .55)] }),
  genoux: h => ({ y: .52, l: [V(.10, .10, -.42), V(.1, -1, .6)], r: [V(-.10, .10, -.42), V(-.1, -1, .6)] }),
  assis: (h, p) => ({ y: p?.y ?? .50, z: 0, l: [V(.12, .09, .46), V(.1, .6, 1)], r: [V(-.12, .09, .42), V(-.1, .6, 1)], ab: 1 }),
  lit2: h => ({ y: .78, l: [V(.10, .74, .86), V(0, 1, .2)], r: [V(-.10, .74, .86), V(0, 1, .2)], ab: 1 }),
};
// ---- objets : m mains, o place devant le corps (depuis le bassin), w demi-écart des mains, l part du corps suivie, i inclinaison
const TENUE = {
  charte: { m: 2, o: [0, .22, .37], w: .11, i: -.2 }, feuille: { m: 2, o: [0, .20, .38], w: .13, i: -.2 }, lettre: { m: 1, o: [.13, .20, .35], i: -.2 }, cle: { m: 1, o: [.15, .16, .34] }, ecu: { m: 2, o: [0, .08, .30], w: .21 }, pain: { m: 2, o: [0, .10, .30], w: .10 },
  livre: { m: 2, o: [0, .20, .27], w: .10, i: -.25 }, calice: { m: 2, o: [0, .24, .33], w: .035 }, plume: { m: 1, o: [.13, .20, .34] }, sceau: { m: 1, o: [.12, .18, .34], i: 1.2 }, bebe: { m: 2, o: [0, .22, .22], w: .06, l: .62, dy: -.09, dz: .05 }, cep: { m: 1, o: [.18, .16, .32] },
  manteau: { m: 1, o: [.18, .12, .26], l: .7 }, fusil: { m: 1, o: [.20, .12, .24] }, bouquet: { m: 1, o: [.12, .16, .32] }, casque: { m: 2, o: [0, .10, .32], w: .11 }, chapeau: { m: 1, o: [.17, .06, .24], i: 1.1 }, bougie: { m: 1, o: [.14, .20, .32] }, bourse: { m: 1, o: [.14, .12, .32] }, violon: { m: 1, o: [.17, .47, .22], l: .75, i: .9, a: -.2, w: 0, dy: -.02 },
};
function objet(t, o, c) { // petits objets, à leur taille vraie
  const d = new Decor(7); d.dc = 10; const K = { k: 5 };
  // volume tourné : rayons le long d'un axe, aplati au besoin
  const tourne = (R, cc, axe = 'y', plat = 1, x = 0, y = 0, z = 0, n = 12) => { const Q = [], F = []; R.forEach(([h, r]) => { for (let i = 0; i <= n; i++) { const a = i / n * 2 * PI, u = Math.sin(a) * r, v = Math.cos(a) * r * plat; Q.push(axe === 'y' ? [x + u, y + h, z + v] : [x + h, y + u, z - v]); } }); for (let k = 0; k < R.length - 1; k++) for (let i = 0; i < n; i++) { const q = k * (n + 1) + i; F.push([q, q + 1, q + n + 2], [q, q + n + 2, q + n + 1]); } d.tri(Q, F, d.c0(cc), [.05, .004, 5200, 0]); };
  const boule = (r, cc, x, y, z) => tourne([0, 1, 2, 3, 4, 5, 6].map(i => [-Math.cos(i / 6 * PI) * r, Math.max(.002, Math.sin(i / 6 * PI) * r)]), cc, 'y', 1, x, y, z, 10);
  ({ charte: () => { d.boite(0, -.13, 0, .23, .28, .006, '#f3ead2', K); for (let i = 0; i < 6; i++) d.boite(-.01, .09 - i * .03, .004, .16, .006, .002, '#a08f7c', K); d.cyl(0, -.165, .008, .022, .010, 'rouge', K); },
    lettre: () => { d.boite(0, -.05, 0, .16, .11, .008, '#f7f1e0', K); d.cyl(0, -.005, .008, .014, .006, 'rouge', K); },
    cle: () => { d.cyl(0, -.09, 0, .008, .15, 'fer', K); tourne([[-.008, .034], [.008, .034]], 'fer', 'x', 1, 0, .085, 0); d.boite(.022, -.09, 0, .036, .04, .008, 'fer', K); },
    ecu: () => { d.ecu(0, 0, 0, .52, c || {}); }, pain: () => tourne([[-.13, .01], [-.09, .055], [0, .07], [.09, .055], [.13, .01]], '#d9a860', 'x', .9), livre: () => { d.boite(0, -.14, 0, .20, .27, .045, c || '#7a3f34', K); d.boite(.012, -.13, 0, .18, .25, .05, '#f3ead2', K); },
    calice: () => { tourne([[-.10, .045], [-.09, .04], [-.075, .010], [-.03, .012], [-.02, .02], [.01, .042], [.06, .046]], 'or'); }, plume: () => { d.tri([[-.004, -.10, 0], [.004, -.10, 0], [.022, .02, 0], [.012, .14, 0], [-.010, .10, 0], [-.012, .0, 0]], [[0, 1, 2], [0, 2, 5], [5, 2, 4], [4, 2, 3]], [.99, .99, 1], [.04, .003, 6000, 0]); }, sceau: () => { d.cyl(0, -.012, 0, .045, .024, 'or', K); d.cyl(0, .012, 0, .030, .010, 'rouge', K); },
    bebe: () => { tourne([[-.15, .055], [-.10, .080], [0, .092], [.12, .078], [.22, .045], [.25, .01]], '#f6f1e6', 'x'); boule(.066, '#f0c6a8', -.19, .015, 0); tourne([[-.262, .012], [-.245, .05], [-.205, .072], [-.185, .073]], '#fbf8f0', 'x', 1, 0, .015, 0); for (const x of [-.05, .06, .15]) tourne([[x, .089 - Math.max(0, x) * .12], [x + .012, .089 - Math.max(0, x) * .12]], '#d9cdb8', 'x', 1.02); },
    cep: () => { d.tronc([0, -.16, 0], [.03, .16, 0], .012, .009); for (const [x, y] of [[-.03, .14], [.07, .19], [.02, .23]]) d.touffe(x, y, 0, .045, 'vert', { v: .05 }); },
    manteau: () => { tourne([[-.46, .13], [-.40, .135], [-.2, .115], [-.02, .10], [.03, .085], [.055, .02]], c || 'sombre', 'y', .42); }, fusil: () => { d.tronc([0, -.75, 0], [0, -.40, .03], .035, .022, 'bois'); d.tronc([0, -.42, .03], [0, .30, .03], .020, .014, 'bois'); d.tronc([0, -.3, .045], [0, .72, .045], .009, .008, 'fer'); },
    bouquet: () => { d.tronc([0, -.12, 0], [0, .05, 0], .012, .02, 'vert'); for (let i = 0; i < 7; i++) d.touffe((i % 3 - 1) * .045, .06 + (i % 2) * .045, .02 * i - .06, .032, ['#d8677a', '#f2d16b', '#9b8fd0'][i % 3], { k: 4 }); }, casque: () => { tourne([[-.10, .125], [-.085, .125], [-.08, .105], [.0, .102], [.06, .080], [.10, .045], [.12, .004]], '#a4aab2'); },
    feuille: () => { d.boite(0, -.19, 0, .28, .37, .004, 'blanc', K); for (let i = 0; i < 9; i++) d.boite(0, .13 - i * .03, .004, .21, .007, .002, '#a39a94', K); }, bougie: () => { d.cyl(0, -.09, 0, .011, .20, 'blanc', K); d.touffe(0, .145, 0, .026, '#f7c65a', { sy: 1.8, k: 8 }); }, bourse: () => { tourne([[-.07, .01], [-.05, .045], [0, .05], [.03, .02], [.05, .03]], 'bois'); },
    violon: () => { tourne([[-.17, .02], [-.14, .085], [-.09, .098], [-.02, .062], [.05, .080], [.12, .072], [.15, .02]], '#a4623a', 'x', .28); d.boite(.23, -.012, 0, .22, .022, .022, 'sombre', K); },
    chapeau: () => { tourne([[0, .165], [.008, .165], [.012, .082], [.08, .074], [.095, .05], [.098, .004]], c || 'sombre'); } }[t] || (() => d.boite(0, 0, 0, .1, .1, .1, 'bois')))();
  const g = d.fini(o, 700); g.children[0].material.uniforms.ident.value = .7; g.rotation.order = 'YXZ'; return { g, d };
}
class Acteur {
  constructor(s, sc, o, id) { this.s = s; this.sc = sc; const h = { ...s.h, loin: s.loin }; this.h = new P.Humain(h, { ...o, id: id % 12, n: s.loin ? 4500 : s.n || 12000 }); this.S = {}; this.S2 = {}; this.S3 = {}; this.r = 0; this.pos = V(); this.id = id; this.ph0 = id * 2.7; if (s.mont) { this.c = new P.Cheval({ ...o, ...(typeof s.mont === 'object' ? s.mont : {}) }); sc.o.add(this.c.o); } sc.o.add(this.h.o);
    const t0 = s.h.tient?.[0]; this.outil = t0 ? (t0.main === 'L' ? 'L' : 'R') : null; this.prises = []; this.chemin(); }
  vie(k) { this.h.vie(k); this.c?.vie(k); }
  chemin() { const w = this.s.va; if (!w) return; let d = 0; this.D = w.map((p, i) => { if (i) d += Math.hypot(p[1] - w[i - 1][1], p[2] - w[i - 1][2]); return d; }); this.V = []; let i = 0; while (i < w.length - 1) { let j = i, v = 0; const l = k => this.D[k + 1] - this.D[k]; if (l(i) < .02) { this.V[i] = 0; i++; continue; } while (j < w.length - 1 && l(j) >= .02) { v = Math.max(v, l(j) / (w[j + 1][0] - w[j][0])); j++; } while (i < j) this.V[i++] = v; } }
  // le tracé brut : segments droits à vitesse égale
  brut(t) {
    const w = this.s.va, n = w.length, rd = this.s.r ?? 0; let i = 0; while (i < n - 1 && t >= w[i + 1][0]) i++;
    const arret = k => { for (let q = k; q >= 0; q--) { if (w[q][3] !== undefined && w[q][3] !== null) return w[q][3]; if (q && this.V[q - 1]) return Math.atan2(w[q][1] - w[q - 1][1], w[q][2] - w[q - 1][2]); } return rd; };
    if (t < w[0][0] || i === n - 1) { const f = t < w[0][0], a = f ? w[0] : w[n - 1], b = f ? w[1] : w[n - 2], v = this.V[f ? 0 : n - 2]; if (this.s.libreBout && v) { const q = (t - a[0]) * (f ? 1 : -1) / (b[0] - a[0]) * (f ? 1 : -1), dx = b[1] - a[1], dz = b[2] - a[2]; return { x: a[1] + dx * q, z: a[2] + dz * q, d: this.D[f ? 0 : n - 1] + (f ? 1 : -1) * Math.hypot(dx, dz) * q, r: f ? Math.atan2(dx, dz) : Math.atan2(-dx, -dz), v }; } return { x: a[1], z: a[2], d: this.D[f ? 0 : n - 1], r: f ? a[3] ?? (v ? Math.atan2(b[1] - a[1], b[2] - a[2]) : rd) : arret(n - 1), v: 0 }; }
    const a = w[i], b = w[i + 1], u = (t - a[0]) / (b[0] - a[0]), v = this.V[i]; const x = mixn(a[1], b[1], u), z = mixn(a[2], b[2], u);
    if (!v) { const r0 = arret(i), r1 = b[3] ?? r0; return { x, z, d: this.D[i], v: 0, r: r0 + tourA(r0, r1) * L(0, 1, u) }; }
    return { x, z, d: mixn(this.D[i], this.D[i + 1], u), v, r: Math.atan2(b[1] - a[1], b[2] - a[2]) };
  }
  // le tracé vécu : départs, arrêts et virages adoucis
  ou(t) {
    if (!this.s.va) return { x: this.s.x || 0, z: this.s.z || 0, d: 0, v: 0, vn: 0, r: this.s.r ?? 0, tr: 0 };
    const H = this.c ? .85 : .5, n = 10; let x = 0, z = 0, d = 0, vn = 0, ra = 0, d0, d1, r0, r1; for (let i = 0; i <= n; i++) { const b = this.brut(t + (i / n * 2 - 1) * H), k = i === 0 || i === n ? .5 : 1; x += b.x * k; z += b.z * k; d += b.d * k; vn = Math.max(vn, b.v); if (!i) { d0 = b.d; r0 = r1 = b.r; } else r1 += tourA(r1, b.r); ra += r1 * k; if (i === n) d1 = b.d; }
    const fx = this.s.fixe; if (fx !== undefined) { ra = fx * n; r1 = r0; d = (x * Math.sin(fx) + z * Math.cos(fx)); }
    return { x: x / n, z: z / n, d: d / n, v: (d1 - d0) / (2 * H), vn, r: tourA(0, ra / n), tr: Math.abs(r1 - r0) / (2 * H) };
  }
  W(a, b, e = .7) { return t => L(a - e, a + .05, t) * (1 - L(b - .05, b + e, t)); }
  // pieds plantés : on parcourt une fois toute la marche et l'on retient de combien chaque pied glisserait
  appuis() {
    if (!this.s.va || this.c) return; const n = 30, t0 = -9, t1 = (this.s.dur || this.sc.s.dur || 9) + 9, F = Math.ceil((t1 - t0) * n) + 1, A = new Float32Array(F * 6), E = [0, 1].map(() => ({ l: null, c: V(), p: null })); this.ap = null;
    for (let f = 0; f < F; f++) { const t = t0 + f / n; this.pas(t, t); for (let j = 0; j < 2; j++) { const e = E[j], q = this.h.P[P.OS[j ? 'footR' : 'footL']], y = q.y, m = q.clone().multiplyScalar(this.s.h.taille || 1).applyAxisAngle(AY, this.w.r).add(V(this.w.x, 0, this.w.z)).setY(0), vx = e.p ? m.distanceTo(e.p) * n : 9; e.p = m; const bas = y < .125 * this.h.k;
        if (bas && (e.l || vx < 1.1)) { if (!e.l) e.l = m.clone().add(e.c); e.c.copy(e.l).sub(m); if (e.c.length() > .20) e.l = null; } else e.l = null; if (!e.l) e.c.multiplyScalar(.80); A[f * 6 + j * 3] = e.c.x; A[f * 6 + j * 3 + 1] = e.l ? 1 : 0; A[f * 6 + j * 3 + 2] = e.c.z; } }
    for (let j = 0; j < 6; j++) { const c = Float32Array.from({ length: F }, (_, f) => A[f * 6 + j]); for (let f = 0; f < F; f++) { let q = 0, w = 0; for (let d = -2; d <= 2; d++) { const k = [6, 4, 1][Math.abs(d)]; q += c[borne(f + d, 0, F - 1)] * k; w += k; } A[f * 6 + j] = q / w; } } this.ap = { A, F, t0, n };
  }
  prepare() { if (this.c) { if (!this.c.Q) this.c.marche(t => this.ou(t), -9, (this.s.dur || this.sc.s.dur || 9) + 9, this.id); } else if (this.s.va && !this.ap) this.appuis(); }
  // la marche seule : mouvement relevé, repos vivant, pieds posés
  pas(t, tt) {
    const s = this.s, h = this.h, w = this.w = this.ou(t), k0 = h.k * (s.h.taille || 1), J = s.jeu || [], p = this.p ?? 1;
    const m = this.m = w.vn ? L(.05, .85, w.v / Math.min(1.2, w.vn)) : 0, sol = this.c ? (p > .97 ? 1 : 0) : 1, mm = m * sol, [rn, rt] = REPOS[this.id % 4];
    P.clip(rn, rt, undefined, this.S); let calme = 1 - mm;
    if (mm > .01) { const kc = L(1.9, 2.8, w.v); P.clip('marche', w.d / (1.33 * k0) + this.ph0, PAS.marche[0], this.S2); if (kc > .01) { P.clip('course', w.d / (3.2 * k0) + this.ph0, [1, 11], this.S3); P.mele(this.S2, this.S3, kc); } P.mele(this.S, this.S2, mm); }
    const pt = L(.35, 1.4, w.tr) * (1 - mm) * sol * .5; if (pt > .01) { P.clip('marche', t * .8 + this.ph0, PAS.marche[0], this.S2); P.mele(this.S, this.S2, pt); calme *= 1 - pt; }
    for (const [a, b, n, q] of J) if (n[0] === '=') { const k = this.W(a, b)(t) * (1 - mm); if (k > .01) { P.clip(n.slice(1), Math.max(0, t - a) * (q?.v ?? 1) + (q?.t0 || 0), q?.boucle, this.S3); P.mele(this.S, this.S3, k); calme *= 1 - k; } }
    h.pose(this.S); const y0 = h.P[0].y;
    if (calme > .01) { // debout : les pieds restent posés, le poids passe doucement d'une jambe à l'autre, on respire
      const f = tt + this.ph0 * 3, q = h.k, av = (this.id % 2 ? .045 : -.035), zh = h.P[0].z, cible = (g, x, z) => h.P[P.OS[g]].clone().lerp(V(x * q, .088 * q, zh + z * q), calme), fl = cible('footL', .105, .078 + av), fr = cible('footR', -.105, .078 - av); h.P[0].y = mixn(h.P[0].y, .9455 * q, calme); h.P[0].x += .016 * Math.sin(f * .45) * calme; h.P[0].y -= (.003 + .002 * Math.sin(f * .9)) * calme; h.enfants(0); h.jambe('L', fl); h.jambe('R', fr);
      h.tourne(1, qx(AX, (-.03 + .008 * Math.sin(f * 1.5)) * calme)); h.tourne(2, qx(AZ, -.018 * Math.sin(f * .45) * calme)); h.tourne(1, qx(AY, .05 * Math.sin(f * .31) * calme)); for (const [o, a, d] of [['armL', .045, 0], ['armR', .045, 1.9], ['foreL', .07, .8], ['foreR', .07, 2.6], ['handL', .10, 1.3], ['handR', .10, 3.4]]) h.tourne(P.OS[o], qx(AX, a * (Math.sin(f * .53 + d) + .5 * Math.sin(f * 1.17 + d * 2)) * calme)); h.tourne(4, qx(AY, .05 * Math.sin(f * .43 + 1) * calme)); }
    if (this.ap) { const a = this.ap, f = borne((t - a.t0) * a.n, 0, a.F - 1.001), i = Math.floor(f), u = f - i, g = j => a.A[i * 6 + j] + (a.A[i * 6 + 6 + j] - a.A[i * 6 + j]) * u, T_ = s.h.taille || 1; for (let j = 0; j < 2; j++) { const d = V(g(j * 3), 0, g(j * 3 + 2)); if (d.lengthSq() < 1e-6) continue; d.applyAxisAngle(AY, -w.r).divideScalar(T_); const S = j ? 'R' : 'L', q = h.G[P.OS['foot' + S]].clone(); h.jambe(S, h.P[P.OS['foot' + S]].clone().add(d), 1, V(0, .1, 1).applyQuaternion(h.G[P.OS['thigh' + S]]).setY(.1)); h.G[P.OS['foot' + S]].copy(q); } }
    return y0;
  }
  corps(t, tt) {
    this.prepare(); const s = this.s, h = this.h, w = this.w = this.ou(t); this.t = t; const J = s.jeu || [];
    let p = 1; if (this.c) { p = 0; if (s.descend) { const [a, b] = s.descend, D = 1.9; p = Math.min(borne((t - a) / D, 0, 1), borne((b - t) / D, 0, 1)); } } this.p = p; // 0 en selle, 1 à terre
    const y0 = this.pas(t, tt);
    // bas du corps
    for (const [a, b, n, q0] of J) if (BAS[n]) { const k = this.W(a, b, 1)(t); if (k < .01) continue; const B = BAS[n](h, q0), q = h.k; const dy = (B.y * (q0?.abs ? 1 : q) - h.P[0].y) * k; h.P[0].y += dy; h.enfants(0); h.tourne(1, qx(AX, .35 * Math.sin(k * PI) * .6)); h.jambe('L', B.l[0].clone().multiplyScalar(q), k, B.l[1]); h.jambe('R', B.r[0].clone().multiplyScalar(q), k, B.r[1]); if (n === 'assis' || n === 'lit2') { h.bras('L', V(.11, B.y + .13, .28).multiplyScalar(q), k * .85); h.bras('R', V(-.11, B.y + .13, .26).multiplyScalar(q), k * .85); } }
    let bob = 0; if (this.c) { this.c.joue(t); this.c.o.position.set(w.x, 0, w.z); this.c.o.rotation.y = w.r; bob = this.c.haut; }
    const co = s.cote || 1, dx = this.c ? .78 * L(.30, .86, p) : 0;
    if (p < 1) { // en selle, monter, descendre
      const pl = [h.P[P.OS.footL].clone(), h.P[P.OS.footR].clone()], near = co > 0 ? 'L' : 'R', loin = co > 0 ? 'R' : 'L', cx = -co * dx, py = h.P[0].y; h.P[0].y = mixn(SELLE + .04 + bob, py, L(.42, .98, p)) + .16 * Math.sin(borne(p / .7, 0, 1) * PI); h.P[0].z -= .0; h.enfants(0); h.tourne(1, qx(AX, .06 + .34 * Math.sin(p * PI)));
      const et = x => V(cx + x * .40, .66 + bob, .20), a = et(-co), r = V(cx, 1.78, -.62), g = pl[loin === 'L' ? 0 : 1], f = p < .4 ? a.lerp(r, L(0, .4, p)) : r.lerp(g, L(.4, .88, p)); h.jambe(loin, f, 1, V(-co * .6, .15, 1)); h.jambe(near, et(co).lerp(pl[near === 'L' ? 0 : 1], L(.70, 1, p)), 1, V(co * .6, .1, 1));
      if (!s.mainsLibres) { const k = 1 - L(.72, 1, p), y = SELLE + .17 + bob; h.bras('L', V(cx + .07, y, .40), k); h.bras('R', V(cx - .07, y, .40), k); } }
    h.dy = h.P[0].y - .933 * h.k; h.leve(s.tete ?? .2); this.assise = y0;
    const ro = w.r, ox = Math.cos(ro) * dx * co, oz = -Math.sin(ro) * dx * co, re = this.c ? .06 * (1 - L(.4, .9, p)) : 0; h.o.position.set(w.x + ox - Math.sin(ro) * re, 0, w.z + oz - Math.cos(ro) * re); let rr = ro; if (this.c && s.rp !== undefined) rr = ro + tourA(ro, s.rp) * L(.6, 1, p); h.o.rotation.y = rr; this.r = rr; this.pos.copy(h.o.position); this.prises.length = 0;
  }
  local(q) { return q.clone().sub(this.pos).applyAxisAngle(AY, -this.r).divideScalar(this.s.h.taille || 1); }
  monde(q) { return q.clone().multiplyScalar(this.s.h.taille || 1).applyAxisAngle(AY, this.r).add(this.pos); }
  tete() { return this.monde(this.h.P[4]); }
  // place d'un objet porté, devant le corps ; plus bas et plus près en marchant
  ancre(T_, g, e) { const h = this.h, o = T_.o, m = Math.max(this.m, this.p < 1 ? 0 : 0) * (T_.l ? .2 : 1), x = T_.m === 1 ? (g ? 1 : -1) * o[0] : 0; return this.monde(V((x + (e?.[0] || 0)) * h.k, h.P[0].y + (o[1] + (e?.[1] || 0) - .05 * m) * h.k + .008 * Math.sin(this.w.d * 9) * m, (o[2] + (e?.[2] || 0) - .05 * m) * h.k + (this.p < .5 ? .05 : 0))); }
  regard(cible) { // tourner la tête vers quelqu'un
    if (!cible) return; const q = this.local(cible).sub(this.h.P[4]), l = Math.hypot(q.x, q.z); let y = Math.atan2(q.x, q.z); let k = (1 - .7 * this.m) * (Math.abs(y) > 2 ? 0 : L(2, 1.5, Math.abs(y))) * L(7, 4.5, l); for (const [a, b, n] of this.s.jeu || []) if (ATTENTIF.has(n)) k *= 1 - this.W(a, b)(this.t); if (k < .02) return;
    y = borne(y, -.85, .85) * k; const p = -borne(Math.atan2(q.y, l), -.4, .4) * k * .7, c = V(Math.cos(y), 0, -Math.sin(y)); this.h.tourne(3, qx(AY, y * .4)); this.h.tourne(4, qx(AY, y * .5)); this.h.tourne(4, qx(c, p));
  }
  occupe(g, a, b) { return this.outil === g && !this.s.libre || this.tient?.(g, a) || this.tient?.(g, b); }
  mains(t, tt) {
    const s = this.s, h = this.h, w = this.w, inv = q => this.local(V(...(q || [0, 0, 0])));
    h.od = undefined; if (s.objetDir) h.objet(V(...s.objetDir), s.objetMain); else if (s.h.tient?.some(x => x.t === 'epee')) h.objet(V(.06, -.55, .8));
    if (this.outil) { const o = s.h.tient[0].t, g = this.outil, x = g === 'L' ? 1 : -1; h.om = g; const B = s.h.tient[0].cote ? (o === 'plan' ? [.30, 1.00, .08] : [.31, .88, .02]) : ['livre', 'feuille'].includes(o) ? [.17, 1.10, .26] : ['panier', 'lanterne'].includes(o) ? [.29, .98, .17] : o === 'epee' ? [.27, .96, .16] : [.30, 1.10 + (this.m ? .02 * Math.sin(w.d * 4) : 0), .27]; if (!s.libre) h.bras(g, V(x * B[0], B[1], B[2]).multiplyScalar(h.k).add(V(0, h.dy, 0)), 1, o === 'livre' || o === 'feuille' ? V(x, -1, -.2) : undefined); }
    for (const [a, b, n, p] of s.jeu || []) if (G[n]) { if (FIXES.has(n) && this.tient && !p?.garde) continue; let k = this.W(a, b)(t); if (FIXES.has(n) || n === 'ecrit') k *= 1 - this.m; if (k < .01) continue; let g = 'R'; if (n === 'leve' || n === 'leveG' || n === 'montre') { g = n === 'leveG' ? 'L' : 'R'; const q = g === 'R' ? 'L' : 'R'; if (this.occupe(g, a, b)) { if (this.occupe(q, a, b)) continue; g = q; } } G[n](h, k, t - a, Array.isArray(p) ? inv(p) : p, g); }
    for (const { g, q, k, pole } of this.prises) { const e = h.P[P.OS['arm' + g]], c = this.local(q), d = c.clone().sub(e), l = d.length(), R = .60 * h.k; h.bras(g, e.clone().addScaledVector(d.normalize(), Math.min(R * .985, Math.max(.12, l - .085 * h.k))), k, pole); }
    h.fin();
  }
}
export const hab = (n, o = {}) => ({ ...(typeof HABITS[n] === 'function' ? HABITS[n](o) : HABITS[n]), ...o });
class Scene {
  constructor(i, s, o) { this.i = i; this.s = s; this.po = o; this.o = new T.Group(); this.A = {}; this.ob = []; this.fait = 0; this.pret = false; }
  *batir() {
    const s = this.s, o = this.po; const d = this.d = new Decor(this.i + 2); d.dc = s.dist || 14; d.pre = this.pv; d.sui = this.nx; s.decor(d); this.contourne(d.obs); yield; this.o.add(d.fini(o, s.traits || 62000)); yield;
    let id = this.i * 3; for (const [n, a] of Object.entries({ moi: s.moi, ...s.gens })) { this.A[n] = new Acteur(a, this, o, id++); yield; this.A[n].prepare(); yield; }
    for (const q of s.objets || []) { const { g, d } = objet(q.t, o, q.c); this.o.add(g); this.ob.push({ ...q, g, d }); } this.liens(); this.mob = []; for (const m of s.mob || []) { const e = new Decor(this.i * 7 + this.mob.length); e.dc = 22; m.f(e); const g = new T.Group(); g.add(e.fini(o, 5000)); this.o.add(g); this.mob.push({ e, g, a: m.a }); yield; } this.o.position.x = this.X; this.allege(o.hq); this.pret = true;
  }
  // le chemin de celui qu'on suit passe devant (ou derrière) les gens et les meubles, jamais au travers
  contourne(obs) {
    const s = this.s, w = s.moi.va, ch = s.moi.mont ? 1 : 0; s.moi.libreBout = 1; if ((s.dout ?? 9) < 1 || w.trace || s.moi.droit) return; w.trace = 1; const N = w.length;
    const gens = Object.values(s.gens || {}).filter(g => !g.monte), pos = (g, t) => { if (!g.va) return [g.x || 0, g.z || 0]; const v = g.va; let i = 0; while (i < v.length - 1 && t >= v[i + 1][0]) i++; const a = v[i], b = v[i + 1]; if (!b || t < a[0]) return [a[1], a[2]]; const u = (t - a[0]) / (b[0] - a[0]); return [mixn(a[1], b[1], u), mixn(a[2], b[2], u)]; };
    const trace = (a, b, sens) => { // a : l'arrêt, b : le bord ; renvoie des points de a vers b
      const X = b[1] - a[1], n = Math.max(8, Math.round(Math.abs(X) / .25)), Z = [], ref = ch ? .2 : .3;
      for (let i = 0; i <= n; i++) { const u = i / n, x = mixn(a[1], b[1], u), z = mixn(a[2], b[2], u), t = mixn(a[0], b[0], u); let lo = -99, hi = 99, tout = -99; const O = [];
        for (const g of gens) { if (g.vu && (t < g.vu[0] - .5 || t > g.vu[1] + .5)) continue; const [gx, gz] = pos(g, t), M = ch ? .98 : .66, Mx = ch ? 1.2 : .5; if (Math.abs(gx - x) < Mx) O.push([gz, gz + M, gz - M]); } if (!ch) for (const o of obs) if (Math.abs(o.x - x) < o.a + .34) O.push([o.z, o.z + o.b + .40, o.z - o.b - .40]);
        for (const [c, f, d] of O) if (z < f && z > d) { tout = Math.max(tout, f); if (c <= ref) lo = Math.max(lo, f); else hi = Math.min(hi, d); } let q = z; if (tout > -99) { q = lo > -99 && hi < 99 ? (lo <= hi ? (lo + hi) / 2 : tout) : lo > -99 ? lo : hi; for (const [c, f, d] of O) if (q < f - .01 && q > d + .01) q = Math.max(q, Math.max(...O.map(e => e[1]))); } Z.push(q - z); }
      const E = Z.map((_, i) => { let m = 0; for (let j = Math.max(0, i - 1); j <= Math.min(n, i + 1); j++) if (Math.abs(Z[j]) > Math.abs(m)) m = Z[j]; return m; }), F = E.map((_, i) => { let q = 0, p = 0; for (let j = -3; j <= 3; j++) { const k = Math.exp(-j * j / 4), e = E[Math.max(0, Math.min(n, i + j))]; q += e * k; p += k; } return q / p; });
      const P_ = []; for (let i = 0; i <= n; i++) { const u = i / n, l = Math.abs(X) * u; P_.push([mixn(a[1], b[1], u), mixn(a[2], b[2], u) + F[i] * L(0, .6, l) * L(0, 1.2, Math.abs(X) - l)]); } return P_; };
    const pose = (Q, t0, t1) => { const D = [0]; for (let i = 1; i < Q.length; i++) D.push(D[i - 1] + Math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1])); return Q.map((q, i) => [t0 + (t1 - t0) * D[i] / D[Q.length - 1], q[0], q[1]]); };
    const ar = pose(trace(w[1], w[0]).reverse(), w[0][0], w[1][0]), de = pose(trace(w[N - 2], w[N - 1]), w[N - 2][0], w[N - 1][0]); ar.pop(); de.shift(); const mil = w.slice(1, N - 1); w.length = 0; w.push(...ar, ...mil, ...de); w.trace = 1; if (this.A.moi) this.A.moi.chemin();
  }
  // qui porte quoi, et quand
  liens() {
    const nom = w => w.replace(/[<+]+$/, ''); for (const q of this.ob) { const T_ = q.T = { ...(TENUE[q.t] || TENUE.lettre), ...q.tenue }, w = q.de; q.E = w.filter((_, i) => i % 2 === 0).map((x, i) => Array.isArray(x) ? { p: V(...x) } : { a: this.A[nom(x)], g: x.includes('<'), t0: i ? w[i * 2 - 1] : -1e9, t1: w[i * 2 + 1] ?? 1e9 }); if (q.vole) q.E[q.E.length - 1].t1 = q.vole[0]; if (q.range) { q.E[q.E.length - 1].t1 = q.range; q.vu = [q.vu?.[0] ?? -99, q.range]; }
      for (const e of q.E) if (e.a) (e.a.port ||= []).push({ ...e, m: T_.m }); }
    for (const n in this.A) { const a = this.A[n]; if (a.port) a.tient = (g, t) => a.port.some(e => t > e.t0 - .5 && t < e.t1 + .3 && (e.m === 2 || (e.g ? 'L' : 'R') === g)); }
  }
  objets(t, k) {
    const pl = e => e.a.la;
    for (const q of this.ob) { const T_ = q.T, E = q.E; let i = 0; const w = q.de; while (i < E.length - 1 && t >= w[i * 2 + 1]) i++;
      const anc = e => e.a ? e.a.ancre(T_, e.g, q.o) : e.p.clone(), cap = e => e.a ? borne(tourA(0, e.a.r), -2, 2) * (T_.l ?? .42) + (T_.a || 0) : q.r || 0; if (E.some(e => e.a && !e.a.la)) { q.d.vie(0); continue; }
      const mi = j => { const A = E[j], B = E[j + 1]; return !A.a ? A.p.clone() : !B.a ? B.p.clone() : anc(A).lerp(anc(B), .5).add(V(0, .03, 0)); }; let p, r; const A = E[i], T0 = i ? w[i * 2 - 1] : null, T1 = w[i * 2 + 1];
      p = anc(A); r = cap(A); if (A.a || !E[i - 1]?.p) { if (T0 != null) { const u = L(T0, T0 + .9, t); p = mi(i - 1).lerp(p, u); r = mixn((cap(E[i - 1]) + cap(A)) / 2, r, u); } if (T1 !== undefined && A.a) { const u = L(T1 - .9, T1, t); p.lerp(mi(i), u); r = mixn(r, (cap(A) + cap(E[i + 1])) / 2, u); } } else if (T0 != null) p = E[i - 1].p.clone().lerp(p, L(T0 - .1, T0 + .8, t));
      if (q.vole) { const u = L(q.vole[0], q.vole[1], t); p.y += u * 1.6 + Math.sin(u * 9) * .2 * u; p.x += u * 3; }
      const o = q.g; o.position.copy(p); o.rotation.set((q.rx ?? T_.i ?? 0), r, 0); o.scale.setScalar(q.s || 1);
      for (let j = 0; j < E.length; j++) { const e = E[j]; if (!e.a) continue; const K = (j ? L(e.t0 - .75, e.t0 - .05, t) : 1) * (1 - L(e.t1 + .08, e.t1 + .6, t)); if (K < .01) continue; const ax = V(Math.cos(r), 0, -Math.sin(r)), ga = V(Math.cos(e.a.r), 0, -Math.sin(e.a.r)), pa = borne(ax.dot(ga) * 2.5, -1, 1), ec = ax.clone().multiplyScalar(pa).addScaledVector(ga, (1 - Math.abs(pa)) * .7), vers = e.a.pos.clone().sub(p).setY(0).normalize().multiplyScalar(.03), W2 = (T_.w || 0) * (q.s || 1);
        if (T_.m === 2) for (const g of ['L', 'R']) e.a.prises.push({ g, k: K, q: p.clone().addScaledVector(ec, (g === 'L' ? 1 : -1) * W2).add(vers).add(V(0, T_.dy || 0, 0)), pole: V(g === 'L' ? .8 : -.8, -1, -.1) }); else e.a.prises.push({ g: e.g ? 'L' : 'R', k: K, q: p.clone().add(vers) }); }
      q.d.vie(k * (q.vu ? L(q.vu[0] - .4, q.vu[0], t) * (1 - L(q.vu[1], q.vu[1] + .4, t)) : 1)); }
  }
  // chacun regarde qui lui fait face
  regards(t) {
    const A = this.A, T_ = {}; for (const n in A) if (A[n].la && !A[n].s.monte) T_[n] = A[n].tete();
    for (const n in T_) { const a = A[n], v = a.s.voit; if (v === 0) continue; if (Array.isArray(v)) { a.regard(V(...v)); continue; } let c = v && T_[v]; if (!c) { if (n !== 'moi' && T_.moi) c = T_.moi; else { let m = 9; for (const o in T_) if (o !== n && !A[o].s.loin) { const q = a.local(T_[o]); const l = Math.hypot(q.x, q.z) + (q.z < 0 ? 5 : 0) + Math.abs(q.x) * .5; if (l < m) { m = l; c = T_[o]; } } if (m > 3.2) c = null; } } a.regard(c); }
  }
  allege(k) { this.o.traverse(o => { const g = o.geometry; if (g?.isInstancedBufferGeometry) { g.userData.n ??= g.instanceCount; g.instanceCount = Math.ceil(g.userData.n * k); } }); }
  joue(t, tt, k, km) {
    this.d.vie(k); for (const n in this.A) { const a = this.A[n], q = n === 'moi' ? km * (this.s.disparait ? 1 - L(this.s.disparait[0], this.s.disparait[1], t) : 1) : k * (a.s.vu ? L(a.s.vu[0] - .8, a.s.vu[0], t) * (1 - L(a.s.vu[1], a.s.vu[1] + .8, t)) : 1); a.vie(q); if (this.s.disparait && n === 'moi') a.c?.vie(km); a.la = q > .01 || (a.c && km > .01); if (a.la) a.corps(t, tt); if (a.s.monte) { this.montes = 1; const u = ((t - a.s.monte + 40) % 14) / 14, x = 5 + 22 * u, z = -4 - 34 * u; a.h.o.position.set(x + 1, this.d.h(x, z) + .1, z); a.h.o.rotation.y = 2.55; } }
    this.regards(t); this.objets(t, k); for (const n in this.A) if (this.A[n].la) this.A[n].mains(t, tt);
    for (const m of this.mob) { m.e.vie(k); m.g.visible = k > .005; m.a(m.g, t, tt); }
  }
  jette() { this.o.traverse(m => { m.geometry?.dispose(); m.material?.dispose?.(); m.material?.ombre?.dispose(); }); this.o.removeFromParent(); }
}
// ---- neige, pluie, pétales, feuilles, étincelles
const PVS = `precision highp float;in vec3 position;in vec4 iR;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 centre,vit,boite,teinte;uniform float temps,taille,force,cran,pas,etire,genre;uniform vec2 ecran;uniform sampler2D geoT;out vec2 vU;out vec4 vCo;out float vG;
void main(){gl_Position=vec4(9.);vU=vec2(0.);vCo=vec4(0.);vG=0.;float t=temps;vec3 b=iR.xyz*boite+vit*t*(.7+.6*iR.w);b+=vec3(sin(t*1.3+iR.w*40.),0.,cos(t*.9+iR.w*70.))*(genre==4.?.06:.35);vec3 p=mod(b-centre+boite*.5,boite)-boite*.5+centre;if(p.y<0.)return;vec4 v=viewMatrix*vec4(p,1.);float z=-v.z;if(z<4.)return;vec4 q=projectionMatrix*v;vec2 a=q.xy/q.w;vec4 g=textureLod(geoT,a*.5+.5,0.);if(g.w>0.&&g.w<z)return;
 vec3 bo=abs(p-centre)/(boite*.5);float bord=smoothstep(1.,.7,max(bo.x,bo.z))*smoothstep(4.,7.,z);if(genre==4.)bord=smoothstep(1.,.0,length((p-centre+vec3(0.,boite.y*.35,0.))/(boite*vec3(.5,.85,.5))));
 float s=taille*min(14./z,1.7)*pas*(.6+.8*iR.w);float an=genre==1.?0.:genre==2.?.15*sin(t+iR.w*9.):genre==4.?1.57+iR.x-.5:iR.w*6.28+t*1.6*(iR.x-.5);float ra=genre==3.?.35+.3*abs(sin(t*2.+iR.w*30.)):genre==4.?.25:genre==2.?.5+.35*sin(t*6.+iR.w*20.):.85;vec2 d=vec2(cos(an),sin(an));vec2 o=d*position.x*s*etire+vec2(-d.y,d.x)*position.y*.5*s*ra;vU=vec2(position.x*2.,position.y);vG=iR.w;vCo=vec4(teinte*(.88+.2*iR.x),(genre==1.?.16:.8)*force*bord);gl_Position=vec4(a+o*2./ecran,0.,1.);}`;
const PFS = `precision highp float;in vec2 vU;in vec4 vCo;in float vG;out vec4 o;uniform sampler2D grainT;uniform float pas,genre;void main(){float r=length(vU),e=genre==1.?smoothstep(1.,.05,r):genre==2.?smoothstep(.30,.05,abs(vU.y-.55+1.5*pow(abs(abs(vU.x)-.42),1.4)*1.6))*smoothstep(1.,.75,abs(vU.x)):smoothstep(1.,.55,r);float g=texture(grainT,gl_FragCoord.xy/(256.*pas)).r;float a=vCo.a*e*smoothstep(.05,.6,g+.25);if(a<.01)discard;o=vec4(vCo.rgb,a);}`;
// genre : 0 flocon, 1 fumée, 2 oiseau, 3 pétale ou feuille, 4 étincelle (autour d'un feu)
const TYPES = { neige: { n: 620, vit: [.4, -.8, .1], teinte: '#b9c6e4', taille: 5, long: 1 }, pluie: { n: 500, vit: [1.2, -9, 0], teinte: '#8fa0bd', taille: 4, long: 5 }, petales: { n: 130, vit: [.8, -.45, .2], teinte: '#efb3c2', taille: 7, long: 1, genre: 3 }, feuilles: { n: 60, vit: [1.1, -.6, .1], teinte: '#d08a3f', taille: 9, long: 1, genre: 3 }, etincelles: { n: 46, vit: [.15, .9, 0], teinte: '#f0923a', taille: 5, long: 1, genre: 4, bo: [1.1, 1.3, .8] }, poussiere: { n: 90, vit: [.1, .06, 0], teinte: '#e3c56c', taille: 3, long: 1, bo: [12, 4, 6] }, papiers: { n: 40, vit: [.6, -.3, .1], teinte: '#cfc4a8', taille: 14, long: 1.3, genre: 3 }, fumee: { n: 46, vit: [.9, .22, 0], teinte: '#a9a6b0', taille: 120, long: 1.5, genre: 1, bo: [34, 7, 24] }, mouettes: { n: 16, vit: [1.2, .0, .2], teinte: '#7f86a0', taille: 17, long: 1, genre: 2, bo: [46, 14, 30] } };
class Poudre {
  constructor(n, o) { const c = TYPES[n], g = new T.InstancedBufferGeometry(), R = hasard(n.length * 31), a = new Float32Array(c.n * 4).map(() => R()); this.feu = c.genre === 4; g.setAttribute('position', new T.BufferAttribute(new Float32Array([-.5, -1, 0, .5, -1, 0, .5, 1, 0, -.5, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('iR', new T.InstancedBufferAttribute(a, 4)); g.instanceCount = c.n; this.u = { ...o.traitU, temps: commun.temps, centre: { value: V() }, vit: { value: V(...c.vit) }, boite: { value: V(...(c.bo || [30, 13, 24])) }, teinte: { value: new T.Color(...P.col(c.teinte)) }, taille: { value: c.taille }, force: { value: 0 }, etire: { value: c.long }, genre: { value: c.genre || 0 } }; this.m = new T.Mesh(g, new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: PVS, fragmentShader: PFS, uniforms: this.u, transparent: true, depthTest: false, depthWrite: false })); this.m.frustumCulled = false; this.m.layers.set(1); this.m.visible = false; this.m.renderOrder = 9; }
}
// ---- Le film
export class Voyage {
  constructor(cv, base) {
    this.m = new Moteur(cv); this.base = base; this.o = { traitU: this.m.traitU, hq: 1 }; this.sc = new Map(); this.p = {}; this.t = 0;
    let T0 = 0, X = 0; this.S = SCENES.map((s, i) => { const din = s.din ?? (s.moi.mont ? 13 : 5.6), dout = s.dout ?? (s.moi.mont ? 11 : 5.2), v = s.moi.mont ? (s.v || 3.0) : 1.36; X += din; const r = { s, i, T0, X, din, dout, a: T0 + din / v, b: T0 + din / v + (s.dur || 9), v }; T0 = r.fin = r.b + dout / v; X += dout; r.annee = s.n;
      const w = s.moi, mk = s.marque || [0, 0], act = s.dur || 9; w.va = [[-din / v, -din, 0], [0, mk[0], mk[1], w.r ?? 0], ...(w.route || [[act, mk[0], mk[1], w.r ?? 0]]), dout < 1 ? [act + 3, mk[0], mk[1], w.r ?? 0] : [act + dout / v, dout, 0]]; return r; });
    this.recul = T0 - .01; this.duree = T0 + DUREE; for (const n in TYPES) { this.p[n] = new Poudre(n, this.o); this.m.scene.add(this.p[n].m); }
    this.file = []; this.A = null; this.cam = { c: V(), l: V() }; this.hq = 1;
  }
  async charge() { await P.charge(this.base); }
  taille(w, h, d) { this.m.taille(w, h, d); this.portrait = h > w; }
  scene(i, tout) { if (i < 0 || i >= this.S.length) return null; let q = this.sc.get(i); if (!q) { q = new Scene(i, this.S[i].s, this.o); q.X = this.S[i].X; q.g = q.batir(); this.sc.set(i, q); q.o.visible = false; this.m.scene.add(q.o); } if (tout) while (!q.pret) q.g.next(); return q; }
  ou(t) { let i = 0; while (i < this.S.length - 1 && t >= this.S[i].fin) i++; return i; }
  // une image
  image(t, tt, ms = 7) {
    t = Math.max(0, Math.min(this.duree - .01, t)); const i = this.ou(t), r = this.S[i], tl = t - r.a; const cur = this.scene(i, true); const D = 1.25;
    const e = Math.min(1, (t - r.T0) / D), f = i === this.S.length - 1 ? 1 : Math.min(1, (r.fin - t) / D), tf = t - this.recul; const vois = t - r.T0 < D && i > 0 ? i - 1 : r.fin - t < D * 1.0 && i < this.S.length - 1 ? i + 1 : null;
    for (const [j, q] of this.sc) { if (Math.abs(j - i) > 1) { q.jette(); this.sc.delete(j); } else if (j !== i && j !== vois) q.o.visible = false; }
    const u = .5 + .5 * e, w = .5 + .5 * f; const k = i > 0 ? L(.0, 1, u) : L(0, 1, (t - r.T0) / 2.5), kb = Math.min(k, i < this.S.length - 1 ? L(0, 1, w) : 1); const amb = this.lum(r.s); let A = amb;
    const kmix = Math.min(i > 0 ? u : 1, i < this.S.length - 1 ? w : 1);
    cur.o.visible = true; cur.joue(tl, tt, kb, kb);
    if (vois !== null) { const q = this.scene(vois, true), rv = this.S[vois]; q.o.visible = true; q.joue(t - rv.a, tt, 1 - kb, 1 - kb); A = this.melL(amb, this.lum(rv.s), 1 - kmix); }
    this.pose(A, kmix, vois === null ? null : this.S[vois].s, r.s); { const f = r.s.feu ? r : vois !== null && this.S[vois].s.feu ? this.S[vois] : null; if (f) this.p.etincelles.u.centre.value.set(f.X + f.s.feu[0], f.s.feu[1] + .55, f.s.feu[2]); }
    // préparer la suite
    const n0 = performance.now(); for (const j of [i + 1, i - 1]) { const q = this.scene(j); while (q && !q.pret && performance.now() - n0 < ms) q.g.next(); }
    // caméra
    const cz = (rr, tl) => { const s = rr.s, c = s.cam || {}, a = L(-1.6, 1.4, tl) * (1 - L(s.dur || 9, (s.dur || 9) + 1.8, tl)), an = this.scene(rr.i, true).A.moi, xm = an.ou(tl), sens = rr.i % 2 ? 1 : -1; const g = (n, d0, d1) => mixn(s.int ? (c[n + '0'] ?? (n === 'd' ? 8.6 : d0)) : (c[n + '0'] ?? d0), c[n] ?? d1, a); const mont = s.moi.mont ? 1 : 0; const act = s.dur || 9, q = Math.max(0, Math.min(1, tl / act)); return { x: mixn(rr.X + xm.x + .9, rr.X + (c.x ?? (s.marque?.[0] || 0) + .6), a), z: mixn(0, c.z ?? 0, a), d: g('d', 12.5 + mont * 2.5, s.int ? 6.6 : 8.4) * (1 - .07 * q), h: g('h', 2.0 + mont * .3, s.int ? 1.75 : 1.8), y: g('y', s.int ? 1.35 : 1.75 + mont * .45, 1.3), a: g('a', .10 * sens, .20 * sens) + sens * .07 * (q - .5), f: g('f', 30, 30) }; };
    let c = cz(r, Math.min(tl, this.recul - r.a)); if (vois !== null) { const d = cz(this.S[vois], t - this.S[vois].a), q = L(0, 1, 1 - kmix); for (const n in c) c[n] = mixn(c[n], d[n], q); }
    if (this.portrait) { c.d *= 1.2; c.f = 40; c.y -= .55; c.h -= .1; }
    if (this.portrait && r.s.cam?.dp) c.d = r.s.cam.dp; // portrait : recul propre à la scène (les vivants, tous visibles)
    const K = this.m.cam; K.fov = c.f; const fl = Math.sin(tt * .21) * .06; K.position.set(c.x + Math.sin(c.a) * c.d + fl, c.h + Math.sin(tt * .17) * .03, c.z + Math.cos(c.a) * c.d); K.lookAt(c.x, c.y, c.z); K.updateProjectionMatrix(); K.updateMatrixWorld();
    if (tf > 0) return this.fin(tf, tt, r, c, A); if (this.mo) this.mo.o.visible = false; commun.loin.value = 1; this.m.dessine(tt, V(c.x, 0, c.z)); return { i, tl, r, kmix, vois };
  }
  // le monde entier, derrière les vivants
  monde(ms = 5) { const m = this.mo ||= new Monde(this.o, this.m); if (!m.o.parent) { m.o.position.x = this.S[this.S.length - 1].X; this.m.scene.add(m.o); } const n0 = performance.now(); while (!m.pret && performance.now() - n0 < ms) if (m.g.next().value === 'attend') break; return m; }
  fin(tf, tt, r, c, A) {
    const m = this.monde(0), K = this.m.cam, a = vue(0), b = vue(tf), k = L(0, 4.5, tf), u = L(22, 35, tf), po = this.portrait ? 1 : 0, X = r.X; const o = [c.z, c.y, c.d, c.h, c.f, c.x - X], q = b.map((v, i) => mixn(o[i] + v - a[i], v, k)); if (po) { q[2] *= 1 + .55 * u; q[3] *= 1 + .5 * u; q[4] += 6 * k * (1 - u); }
    const an = c.a * (1 - k) + .05 * Math.sin(tf * .16) * k * (1 - u); K.fov = q[4]; K.position.set(X + q[5] + Math.sin(an) * q[2] + Math.sin(tt * .21) * .06, q[3], q[0] + Math.cos(an) * q[2]); K.lookAt(X + q[5], q[1], q[0]); K.updateProjectionMatrix(); K.updateMatrixWorld();
    m.joue(tf, tt, K); commun.soleil.value.set(mixn(A.soleil[0], -.62, k), mixn(A.soleil[1], .82, k), mixn(A.soleil[2], .55, k)).normalize(); const e = q[2] / 9; commun.loin.value = Math.max(1, e * 1.05); commun.brume.value.set(mixn(A.brume[0], 170, k * .4 + u * .6), mixn(A.brume[1], 620, k * .4 + u * .6), 1); this.m.dessine(tt, V(X, 0, q[0] - 4 * u), 26 + 60 * u + 8 * k); return { i: r.i, tl: 0, r, kmix: 1, vois: null };
  }
  lum(s) { const a = { ...AMBIANCES.jour, ...AMBIANCES[s.lum || 'jour'], ...(s.L || {}) }; const c = n => P.col(a[n]); return { papier: c('papier'), ciel: c('ciel'), jour: a.jour, ombre: a.ombre, soleil: a.soleil, brume: a.brume, vent: [a.vent ?? 1], sat: [s.sat] }; }
  melL(a, b, k) { const o = {}; for (const n in a) o[n] = a[n].map((v, i) => mixn(v, b[n][i], k)); return o; }
  pose(A, k, sv, s) { commun.papier.value.setRGB(...A.papier); this.m.mFond.uniforms.ciel.value.setRGB(...A.ciel); commun.jour.value.setRGB(...A.jour); commun.ombreC.value.setRGB(...A.ombre); commun.soleil.value.set(...A.soleil).normalize(); commun.brume.value.set(A.brume[0], A.brume[1], 1); commun.vent.value = A.vent[0]; commun.sat.value = A.sat[0]; for (const n in this.p) { const q = this.p[n], f = (s.air?.includes(n) ? k : 0) + (sv?.air?.includes(n) ? 1 - k : 0); q.m.visible = f > .01; q.u.force.value = f; if (!q.feu) q.u.centre.value.copy(this.m.cam.position).add(V(0, 3 - this.m.cam.position.y, -11)); } }
  // qualité selon la machine
allege(k) { this.o.hq = k; this.mo?.allege(k); for (const q of this.sc.values()) if (q.pret) q.allege(k); }
  pret(t) { const i = this.ou(t), r = this.S[i], q = this.sc.get(i), D = 1.25; if (!q?.pret || (t > this.recul + 1 && !this.mo?.pret)) return false; const v = t - r.T0 < D && i > 0 ? i - 1 : r.fin - t < D && i < this.S.length - 1 ? i + 1 : i; return !!this.sc.get(v)?.pret; }
  // construire peu à peu les scènes autour d'un moment ; vrai quand tout ce qu'il faut est là
  prepare(t, ms) { const i = this.ou(t), n0 = performance.now(), N = this.S.length; if (i >= N - 4) chargeFoule(this.base + 'foule.bin?v=6'); if (i >= N - 2 && this.sc.get(i)?.pret) this.monde(t > this.recul ? ms : Math.min(ms, 5)); if (this.mo && i < N - 3) { this.mo.jette(); this.mo = null; } for (const j of [i, i + 1, i - 1]) { const q = this.scene(j); while (q && !q.pret && performance.now() - n0 < ms) q.g.next(); } for (const [j, q] of this.sc) if (Math.abs(j - i) > 1) { q.jette(); this.sc.delete(j); } return this.pret(t); }
}
export { SCENES, Acteur };
