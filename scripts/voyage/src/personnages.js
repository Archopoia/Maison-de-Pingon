// Personnages : corps (MakeHuman, domaine public), mouvements relevés sur de vraies personnes (Carnegie Mellon), habits taillés ici.
import { T, matiere, traits, hasard } from './moteur.js';
import { allures } from './allures.js';
const V3 = T.Vector3, Q4 = T.Quaternion, M4 = T.Matrix4;
let C, CB, A, AB, H, HB; const cache = {};
const TY = { int8: Int8Array, int16: Int16Array, uint8: Uint8Array, uint16: Uint16Array };
const lire = (J, B, k) => cache[k + J.nv] ||= new TY[J.buf[k].t](B, J.buf[k].o, J.buf[k].n);
export async function charge(b) {
  const j = f => fetch(b + f).then(r => r.json()), a = f => fetch(b + f).then(r => r.arrayBuffer());
  [C, CB, A, AB, H, HB] = await Promise.all([j('corps.json'), a('corps.bin'), j('anim.json'), a('anim.bin'), j('cheval.json?v=2'), a('cheval.bin?v=2')]); H.nv = 'h';
}
export const col = h => { const c = new T.Color(); c.setStyle(h, T.LinearSRGBColorSpace); return [c.r, c.g, c.b]; };
const I = {}; 'hips spine chest neck head clavL armL foreL handL thighL shinL footL clavR armR foreR handR thighR shinR footR'.split(' ').forEach((n, i) => I[n] = i);
export { I as OS };
// ---- assemblage
class Amas {
  constructor() { this.p = []; this.n = []; this.c = []; this.t = []; this.si = []; this.sw = []; this.i = []; }
  piece(P, F, c, tr, os, vent = 0) { // P [[x,y,z]], F [[a,b,c]], os(i)->[[b,w]..]
    const o = this.p.length / 3, N = P.map(() => [0, 0, 0]);
    for (const [a, b, d] of F) {
      const u = [0, 1, 2].map(k => P[b][k] - P[a][k]), v = [0, 1, 2].map(k => P[d][k] - P[a][k]);
      const x = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
      for (const q of [a, b, d]) for (let k = 0; k < 3; k++) N[q][k] += x[k]; this.i.push(o + a, o + b, o + d);
    }
    P.forEach((p, i) => {
      const n = N[i], l = Math.hypot(...n) || 1; this.p.push(...p); this.n.push(n[0] / l, n[1] / l, n[2] / l);
      const k = typeof c === 'function' ? c(p, i) : c, w = typeof vent === 'function' ? vent(p, i) : vent; this.c.push(k[0], k[1], k[2], .5 + w); this.t.push(...tr);
      const b = os(i, p), s = b.reduce((x, y) => x + y[1], 0) || 1; for (let k = 0; k < 4; k++) { this.si.push(b[k] ? b[k][0] : 0); this.sw.push(b[k] ? Math.round(b[k][1] / s * 255) : 0); }
    });
  }
  geo() {
    const g = new T.BufferGeometry(), F = (k, a, s) => g.setAttribute(k, new T.BufferAttribute(new Float32Array(a), s));
    F('position', this.p, 3); F('normal', this.n, 3); F('color', this.c, 4); F('trait', this.t, 4);
    g.setAttribute('skinIndex', new T.BufferAttribute(new Uint8Array(this.si), 4)); g.setAttribute('skinWeight', new T.BufferAttribute(new Uint8Array(this.sw), 4, true));
    g.setIndex(new T.BufferAttribute(new Uint32Array(this.i), 1)); return g;
  }
}
const lisse = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const TR = { peau: [.020, .0026, 13000, 0], tissu: [.085, .0052, 4200, 0], poil: [.045, .0032, 9000, 0], objet: [.06, .005, 2500, 0] };
// idéalisation de la maison : peau claire, cheveux plus clairs (blonds, châtains clairs), yeux bleus ou clairs, avec de la variété
const CLAIR = { '#5b4030': ['#a67c4e', '#b98d52', '#8f6a42'], '#3a2f2c': ['#7a5637', '#9c7448', '#6b4c34'], '#7a5637': ['#b98d52', '#c9a463', '#a67c4e'] };
const YEUX = ['#4f7fb0', '#5d8fbd', '#6b9a8a', '#4a739e', '#7a8fa8'];
function idealise(ha, o) {
  if (ha.loin) return ha;
  const k = (o.id || 0) % 3, q = (o.id || 0) % 5, h = { ...ha, famille: 1 };
  if (!h.peau) h.peau = ['#f4d2b8', '#f1cdb2', '#f6d8c0'][k];
  if (h.cheveux && h.cheveux.c && CLAIR[h.cheveux.c.toLowerCase()] && !h.cheveuxFixe) h.cheveux = { ...h.cheveux, c: CLAIR[h.cheveux.c.toLowerCase()][k] };
  h.yeux ||= YEUX[q];
  if (!h.tailleFixe) h.taille = (h.taille || 1) * (h.corps === 'garcon' || h.corps === 'fille' ? 1.04 : 1.06);
  return h;
}
function mise(ha) {
  const sh = ha.corps || 'homme', J = C.shapes[sh], v = lire(C, CB, 'v_' + sh).slice(), vh = lire(C, CB, 'v_homme'), SI = lire(C, CB, 'si'), SW = lire(C, CB, 'sw'), am = new Amas();
  const e = [], y = i => vh[i * 3 + 1] / 1e4, z = i => vh[i * 3 + 2] / 1e4, x = i => vh[i * 3] / 1e4;
  const os = i => [0, 1, 2, 3].map(k => [SI[i * 4 + k], SW[i * 4 + k]]);
  const peau = col(ha.peau || '#eec3a2'), jh = J.j[4], ht = J.e.head[1], ech = (ht - jh[1]) / .1539; // taille de la tête
  // mains au repos : doigts réunis, doucement repliés vers la paume (sauf le bout des os, qui sert aux objets)
  for (const s of ['L', 'R']) { const h = J.j[I['hand' + s]], e = J.e['hand' + s], x = s === 'L' ? 1 : -1, d = new V3(...e).sub(new V3(...h)), lm = d.length(); d.normalize(); const pn = new V3(-.80 * x, -.55, .1); pn.addScaledVector(d, -pn.dot(d)).normalize(); const la = d.clone().cross(pn).normalize(), id = I['hand' + s];
    for (let i = 0; i < SI.length / 4; i++) { if (SI[i * 4] !== id) continue; const p = new V3(v[i * 3] / 1e4 - h[0], v[i * 3 + 1] / 1e4 - h[1], v[i * 3 + 2] / 1e4 - h[2]); let a = p.dot(d), b = p.dot(pn), c = p.dot(la); const u = a - lm * .92; if (u <= 0) continue; const an = Math.min(1.25, u * 11), r = 1 / 11; const cx = u < 1.25 / 11 ? Math.sin(an) * r : Math.sin(1.25) * r + (u - 1.25 / 11) * Math.cos(1.25), cy = u < 1.25 / 11 ? (1 - Math.cos(an)) * r : (1 - Math.cos(1.25)) * r + (u - 1.25 / 11) * Math.sin(1.25); a = lm * .92 + cx - b * Math.sin(an); b = cy + b * Math.cos(an); c *= 1 - .28 * lisse(0, .05, u);
      p.set(0, 0, 0).addScaledVector(d, a).addScaledVector(pn, b).addScaledVector(la, c); v[i * 3] = (p.x + h[0]) * 1e4; v[i * 3 + 1] = (p.y + h[1]) * 1e4; v[i * 3 + 2] = (p.z + h[2]) * 1e4; } }
  // la maison : des corps plus grands, plus forts, mieux bâtis ; les foules du fond (loin) restent comme avant
  if (ha.famille) {
    const kh0 = J.j[0][1] / .9335, cs = J.j[2], yc = cs[1], zc = cs[2], enf = sh === 'garcon' || sh === 'fille', fem = sh === 'femme' || sh === 'vieille';
    const ep = enf ? .045 : fem ? .065 : .085, lg = enf ? .03 : fem ? .045 : .06; // carrure, épaisseur du buste
    for (let i = 0; i < v.length / 3; i++) {
      const X = v[i * 3] / 1e4, Y = v[i * 3 + 1] / 1e4, Z = v[i * 3 + 2] / 1e4, d = SI[i * 4];
      if (d === 4) continue; // la tête garde ses proportions
      const haut = lisse(yc - .22 * kh0, yc + .16 * kh0, Y), bas = 1 - lisse(.25, .75, Y) * .55;
      const kx = 1 + ep * (.55 + .45 * haut) * (1 - .35 * bas), kz = 1 + lg * (.5 + .5 * haut);
      v[i * 3] = X * kx * 1e4; v[i * 3 + 2] = (zc + (Z - zc) * kz) * 1e4;
    }
  }
  // normales du corps pour gonfler
  const tire = (g, garde, ep, c, tr, vent) => {
    const f = lire(C, CB, 'f_' + g), m = new Map(), P = [], O = [], F = [], N = [];
    for (let k = 0; k < f.length; k += 3) if (garde(f[k]) && garde(f[k + 1]) && garde(f[k + 2])) { const q = []; for (let j = 0; j < 3; j++) { const i = f[k + j]; if (!m.has(i)) { m.set(i, P.length); P.push([v[i * 3] / 1e4, v[i * 3 + 1] / 1e4, v[i * 3 + 2] / 1e4]); O.push(i); N.push([0, 0, 0]); } q.push(m.get(i)); } F.push(q); }
    if (!F.length) return;
    for (const [a, b, d] of F) { const u = [0, 1, 2].map(k => P[b][k] - P[a][k]), w = [0, 1, 2].map(k => P[d][k] - P[a][k]), n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; for (const q of [a, b, d]) for (let k = 0; k < 3; k++) N[q][k] += n[k]; }
    P.forEach((p, i) => { const n = N[i], l = Math.hypot(...n) || 1, h = typeof ep === 'function' ? ep(O[i]) : ep; const d = Array.isArray(h) ? h : [n[0] / l * h, n[1] / l * h, n[2] / l * h]; for (let k = 0; k < 3; k++) p[k] += d[k]; });
    am.piece(P, F, typeof c === 'function' ? (p, i) => c(O[i]) : c, tr, i => os(O[i]), vent);
  };
  const dom = i => SI[i * 4], bras = i => [6, 7, 13, 14].includes(dom(i)), main = i => dom(i) === 8 || dom(i) === 15, jambe = i => [9, 10, 16, 17].includes(dom(i)), pied = i => dom(i) === 11 || dom(i) === 18, tete = i => dom(i) === 4;
  // peau : visage, cou, mains
  const joue = col('#df8f78'), levre = col('#b8604f'), oeil = col(ha.yeux || '#3a2c28');
  const mel = (a, b, t) => a.map((q, i) => q + (b[i] - q) * t);
  tire('body', i => tete(i) || dom(i) === 3 || main(i) || (ha.brasNus && bras(i)) || (dom(i) === 2 && y(i) > (ha.decollete || 1.43)), 0, i => {
    if (!tete(i)) return peau; const a = Math.abs(x(i)), Y = y(i), Z = z(i); let c = peau;
    c = mel(c, joue, .55 * Math.exp(-((a - .045) ** 2 + (Y - 1.605) ** 2) / .0005) * (Z > .06 ? 1 : 0)); c = mel(c, joue, .4 * Math.exp(-((a) ** 2 + (Y - 1.605) ** 2) / .00018) * (Z > .15 ? 1 : 0));
    if (Z > .118 && a < .026 && Math.abs(Y - 1.5665) < .0075) c = mel(c, levre, .75);
    if (Z > .10 && a > .016 && a < .052 && Math.abs(Y - 1.648) < .009) c = mel(c, oeil, .45);
    if (Z > .10 && a > .012 && a < .056 && Math.abs(Y - 1.668 + (a - .03) ** 2 * 4) < .0055) c = mel(c, col(ha.cheveux?.c || '#5b4333'), .8);
    return c; }, TR.peau, -.1);
  for (const g of ['helper-l-eye', 'helper-r-eye']) { let zm = -9; for (const i of lire(C, CB, 'f_' + g)) zm = Math.max(zm, z(i)); tire(g, () => true, 0, i => z(i) > zm - .0035 ? oeil : [.93, .89, .86], TR.peau); }
  // chausses, souliers, bottes
  const sj = [jambe]; const hb = ha.bottes;
  if (ha.bas) tire('helper-tights', i => jambe(i) || dom(i) === 0, i => ha.basEp ?? .004, i => hb && y(i) < (hb.h || .45) ? col(hb.c) : (ha.basBas && y(i) < .52 ? col(ha.basBas) : col(ha.bas)), TR.tissu);
  tire('body', i => pied(i) || (dom(i) === 10 || dom(i) === 17) && y(i) < .13, i => .008, col(hb?.c || ha.souliers || '#4a3a30'), TR.tissu);
  // haut
  const haut = col(ha.haut || '#8a6a4a'), manche = ha.manches || {}, cm = manche.c ? col(manche.c) : haut;
  tire('helper-tights', i => !jambe(i) && !pied(i) && !(manche.courtes && [7, 14].includes(dom(i))), i => { const d = dom(i); if (d === 6 || d === 13) return (ha.hautEp ?? .012) + (manche.haut || 0); if (d === 7 || d === 14) return (ha.hautEp ?? .012) + (manche.bas || 0); return (ha.hautEp ?? .012) + (ha.ventre && z(i) > .02 && y(i) < 1.25 && y(i) > .95 ? ha.ventre * Math.exp(-((y(i) - 1.08) ** 2) / .012) : 0); }, i => bras(i) ? cm : ha.gilet && z(i) > .08 && Math.abs(x(i)) < .055 + (1.4 - y(i)) * .06 ? col(ha.gilet) : haut, TR.tissu);
  const L = (yy, ref) => yy; // hauteurs en proportion
  const kh = J.j[0][1] / .9335, taille = J.j[1][1] + .02 * kh;
  const loft = (R, n, t0, t1, c, tr, osf, vent) => { const P = [], F = [], W = []; R.forEach((r, k) => { for (let a = 0; a <= n; a++) { const t = t0 + (t1 - t0) * a / n, pl = 1 + (r.pli || 0) * Math.sin(t * (r.np || 13) + k * .15); P.push([(r.cx || 0) + Math.sin(t) * r.rx * pl, r.y, (r.cz || 0) + Math.cos(t) * r.rz * pl]); W.push(k); } }); const s = n + 1; for (let k = 0; k < R.length - 1; k++) for (let a = 0; a < n; a++) { const q = k * s + a; F.push([q, q + s, q + 1], [q + 1, q + s, q + s + 1]); } am.piece(P, F, c, tr, (i, p) => osf(R[W[i]], p, W[i]), vent); };
  for (const j of [ha.jupe, ha.surjupe].filter(Boolean)) {
    const c = col(j.c || ha.haut), bas = Math.max(.03, taille * (1 - (j.len ?? 1))), n = 9, R = [];
    for (let k = 0; k <= n; k++) { const t = k / n; const ev = j.evase ?? .16; R.push({ y: taille + (bas - taille) * t, rx: (.150 + .035 * lisse(0, .22, t) + ev * t ** .8 + (j.bouffant || 0) * Math.sin(Math.min(1, t * 1.6) * Math.PI / 1) * .6 + (j.panier || 0) * lisse(0, .2, t)) * kh, rz: (.118 + .03 * lisse(0, .22, t) + ev * .85 * t ** .8 + (j.bouffant || 0) * Math.sin(Math.min(1, t * 1.6) * Math.PI) * .5) * kh, cz: .012 - (j.traine || 0) * t * t, t, pli: .05 * lisse(.15, 1, t) * (j.plis ?? 1), np: j.np || 14 }); }
    const o = j.ouvert || 0;
    loft(R, 40, o, Math.PI * 2 - o, j.motif ? p => mel(c, col(j.motif), .5 + .5 * Math.sin(p[1] * 60)) : c, TR.tissu, (r, p) => { const w = lisse(-.09, .09, p[0] / kh), q = r.t * .82 * (j.raide ? .6 : 1), sh2 = lisse(.55, 1, r.t) * .3 * (j.raide ? .3 : 1); return [[0, 1 - q], [9, q * w * (1 - sh2) + 1e-4], [16, q * (1 - w) * (1 - sh2) + 1e-4], [w > .5 ? 10 : 17, q * sh2 * Math.abs(w - .5) * 2]].sort((a, b) => b[1] - a[1]); }, p => .1 * lisse(taille, bas, p[1]));
  }
  if (ha.ceinture) loft([{ y: taille + .025, rx: .162 * kh, rz: .128 * kh, cz: .012 }, { y: taille - .025, rx: .168 * kh, rz: .134 * kh, cz: .012 }], 24, 0, 6.2832, col(ha.ceinture), TR.objet, () => [[0, .6], [1, .4]]);
  const ep = J.j[6], cou = J.j[3];
  if (ha.cape) {
    const k = ha.cape, c = col(k.c), hem = Math.max(.05, cou[1] * (1 - (k.len ?? .85))), R = [], n = 11, o = k.ouvert ?? .95;
    for (let q = 0; q <= n; q++) { const t = q / n, yy = cou[1] + .015 + (hem - cou[1]) * t, m = lisse(0, .13, t); R.push({ y: yy, rx: (.075 + .165 * m + (k.evase ?? .10) * t) * (ep[0] / .188), rz: (.080 + .075 * m + (k.evase ?? .10) * .8 * t), cz: .0 - .05 * t, t, pli: .06 * lisse(.2, 1, t), np: 11 }); }
    loft(R, 34, o, Math.PI * 2 - o, k.doublure ? c : c, TR.tissu, (r, p) => { const s = p[0] > 0 ? 6 : 13, e = Math.abs(p[0]) > .15 ? .22 * (1 - r.t) : 0; return [[2, (1 - lisse(.25, .7, r.t)) * (1 - e) + .001], [0, lisse(.25, .7, r.t)], [s, e]]; }, p => .55 * lisse(cou[1] - .3, hem, p[1]));
  }
  const tour = (r, c, tr = TR.tissu, o = [3, 1]) => loft(r, 22, 0, 6.2832, c, tr, () => [o]);
  const cz = cou[2] - .005, cy = cou[1];
  if (ha.col === 'fraise') { const P = []; for (let k = 0; k < 7; k++) { const t = k / 6 * Math.PI; P.push({ y: cy + .035 + Math.cos(t) * .022, rx: .062 + Math.sin(t) * .075, rz: .062 + Math.sin(t) * .075, cz: cz + .02, pli: .10 * Math.sin(t), np: 18 }); } tour(P, col('#f7f4ec'), TR.peau); }
  if (ha.col === 'rabat') loft([{ y: cy + .02, rx: .066, rz: .066, cz: cz + .012 }, { y: cy - .03, rx: .13, rz: .10, cz: cz + .012 }, { y: cy - .10, rx: .155, rz: .125, cz: cz + .012 }], 20, -1.15, 1.15, col('#f6f3ea'), TR.peau, () => [[2, 1]]);
  if (ha.rabatGrand) loft([{ y: cy + .04, rx: .08, rz: .09, cz: cz + .06 }, { y: cy - .05, rx: .14, rz: .13, cz: cz + .10 }, { y: cy - .24, rx: .17, rz: .14, cz: cz + .12 }, { y: cy - .40, rx: .13, rz: .11, cz: cz + .11 }], 18, -1.15, 1.15, col('#fffdf8'), TR.peau, () => [[2, 1]]);
  if (ha.col === 'cravate' || ha.col === 'jabot') { tour([{ y: cy + .045, rx: .058, rz: .06, cz: cz + .02 }, { y: cy - .005, rx: .068, rz: .07, cz: cz + .014 }], col(ha.colC || '#f6f3ea'), TR.peau); loft([{ y: cy + .01, rx: .022, rz: .03, cz: cz + .075 }, { y: cy - .07, rx: .035, rz: .03, cz: cz + .11 }, { y: cy - .16, rx: .022, rz: .02, cz: cz + .13 }], 8, -1.6, 1.6, col(ha.colC || '#f6f3ea'), TR.peau, () => [[2, 1]]); }
  if (ha.col === 'fourrure') tour([{ y: cy + .02, rx: .075, rz: .08, cz: cz + .01 }, { y: cy - .03, rx: .15, rz: .12, cz: cz + .01 }, { y: cy - .09, rx: .20, rz: .15, cz: cz + .01 }, { y: cy - .11, rx: .19, rz: .14, cz: cz + .01 }], col(ha.colC || '#7a6552'), TR.poil, [2, 1]);
  if (ha.col === 'mailles') tour([{ y: cy + .09, rx: .078, rz: .085, cz: cz + .02 }, { y: cy + .02, rx: .085, rz: .09, cz }, { y: cy - .07, rx: .18, rz: .135, cz }], col('#9aa0a8'), TR.objet, [2, 1]);
  // cheveux et barbe
  const hc = ha.cheveux; const tz = J.j[4][2], ty = ht, dy = (yh) => ht - (1.7599 - yh) * ech; // repère tête
  const calotte = (c, g, bas = 1.60) => tire('body', i => tete(i) && ((y(i) > 1.704 - lisse(.09, .15, z(i)) * -.006 && z(i) < .16) || (z(i) < .062 && y(i) > bas) || (z(i) < .085 && y(i) > 1.665)), i => g * (y(i) > 1.70 ? 1 : .8), col(c), TR.poil);
  if (hc && hc.t !== 'chauve') { calotte(hc.c, hc.g || .014, hc.t === 'court' ? 1.60 : 1.57); }
  if (hc && ['mi', 'long', 'boucles', 'perruque'].includes(hc.t)) { const b = { mi: 1.50, long: 1.32, boucles: 1.40, perruque: 1.30 }[hc.t], g = hc.t === 'perruque' ? .028 : .012, o = hc.t === 'perruque' ? .85 : 1.15; loft([{ y: dy(1.715), rx: .072 + g, rz: .078 + g, cz: tz + .0 }, { y: dy(1.66), rx: .086 + g, rz: .092 + g, cz: tz - .002 }, { y: dy(1.60), rx: .088 + g * 1.3, rz: .092 + g, cz: tz - .012, pli: .05 }, { y: dy((1.6 + b) / 2), rx: .086 + g * 1.8, rz: .085 + g, cz: tz - .018, pli: .07 }, { y: dy(b), rx: .080 + g * 1.5, rz: .07 + g, cz: tz - .03, pli: .09 }], 26, o, Math.PI * 2 - o, col(hc.c), TR.poil, (r, p) => p[1] > dy(1.52) ? [[4, 1]] : [[2, .6], [4, .4]], p => .06 * lisse(dy(1.6), dy(1.3), p[1])); }
  const boule = (c, x0, y0, z0, r, sy = 1, sz = 1, tr = TR.poil, b = 4) => { const P = [], F = [], n = 10, m = 6; for (let i = 0; i <= m; i++) for (let j = 0; j <= n; j++) { const a = i / m * Math.PI, t = j / n * Math.PI * 2; P.push([x0 + r * Math.sin(a) * Math.sin(t), y0 + r * sy * Math.cos(a), z0 + r * sz * Math.sin(a) * Math.cos(t)]); } for (let i = 0; i < m; i++) for (let j = 0; j < n; j++) { const q = i * (n + 1) + j; F.push([q, q + n + 1, q + 1], [q + 1, q + n + 1, q + n + 2]); } am.piece(P, F, c, tr, () => [[b, 1]]); };
  if (hc?.t === 'chignon') boule(col(hc.c), 0, dy(1.665), tz - .085, .042);
  if (hc?.t === 'tresses') for (const s of [-1, 1]) loft([1.6, 1.5, 1.4, 1.28].map((q, k) => ({ y: dy(q), rx: .02, rz: .02, cx: s * (.082 + k * .012), cz: tz + .02 + k * .022 })), 8, 0, 6.2832, col(hc.c), TR.poil, (r, p) => p[1] > dy(1.52) ? [[4, 1]] : [[2, 1]]);
  if (hc?.t === 'catogan') { calotte(hc.c, .02, 1.58); loft([{ y: dy(1.60), rx: .02, rz: .02, cz: tz - .095 }, { y: dy(1.5), rx: .026, rz: .022, cz: tz - .10 }, { y: dy(1.40), rx: .012, rz: .012, cz: tz - .105 }], 8, 0, 6.2832, col(hc.c), TR.poil, () => [[4, .6], [2, .4]]); for (const s of [-1, 1]) boule(col(hc.c), s * .088, dy(1.628), tz + .0, .022, .8, 1.6); }
  const ba = ha.barbe, bc = col(ha.barbeC || hc?.c || '#5b4333');
  if (ba === 'pleine' || ba === 'longue') tire('body', i => tete(i) && y(i) < 1.598 && z(i) > .055 && !(Math.abs(x(i)) < .024 && y(i) > 1.556 && y(i) < 1.575) && y(i) > 1.515, i => { const l = ba === 'longue' ? .085 : .02, m = Math.exp(-(x(i) ** 2) / .0016) * lisse(1.575, 1.53, y(i)); return [x(i) * .16, -l * m - .004, .010 + .012 * m]; }, bc, TR.poil);
  if (ba === 'bouc') tire('body', i => tete(i) && Math.abs(x(i)) < .022 && y(i) < 1.557 && y(i) > 1.515 && z(i) > .09, i => [0, -.028 * lisse(1.55, 1.52, y(i)), .012], bc, TR.poil);
  if (ba === 'bouc' || ba === 'moustache' || ba === 'pleine' || ba === 'longue') tire('body', i => tete(i) && z(i) > .115 && Math.abs(x(i)) < (ba === 'moustache' ? .038 : .03) && y(i) > 1.571 && y(i) < 1.592, i => [x(i) * .25, -.006 - Math.abs(x(i)) * .3, .009], bc, TR.poil);
  // coiffures
  const co = ha.coiffe, cc = co && col(co.c || '#4a3a30'), y0 = dy(1.70);
  const ch = (r, c = cc, tr = TR.tissu, o = {}) => loft(r.map(([rr, yy, dz = 0, sx = 1]) => ({ y: y0 + yy * ech, rx: rr * sx * ech, rz: rr * 1.1 * ech, cz: tz + .003 + dz, pli: o.pli || 0, np: o.np || 9 })), 26, 0, 6.2832, c, tr, () => [[4, 1]]);
  switch (co?.t) {
    case 'bonnet': ch([[.092, -.02], [.100, .02], [.090, .06], [.055, .085], [.002, .092]]); break;
    case 'beret': ch([[.085, .005], [.135, .02, -.01], [.14, .04, -.012], [.09, .062, -.01], [.002, .066]]); break;
    case 'chaperon': ch([[.092, -.01], [.118, .005], [.125, .035], [.105, .06], [.05, .07], [.002, .07]], cc, TR.tissu, { pli: .04 }); loft([{ y: y0 + .04, rx: .03, rz: .04, cx: .10, cz: tz }, { y: y0 - .12, rx: .035, rz: .03, cx: .115, cz: tz - .01 }, { y: y0 - .30, rx: .04, rz: .02, cx: .12, cz: tz - .01 }], 8, 0, 6.28, cc, TR.tissu, () => [[4, .6], [2, .4]]); break;
    case 'chapeau': ch([[.086, 0], [.17, .002], [.175, .006], [.088, .014], [.082, .075], [.066, .09], [.002, .092]]); break;
    case 'feutre': ch([[.086, 0], [.21, .012], [.215, .018], [.09, .016], [.08, .085], [.06, .1], [.002, .098]]); loft([{ y: y0 + .03, rx: .016, rz: .05, cx: -.10, cz: tz - .03 }, { y: y0 + .10, rx: .022, rz: .07, cx: -.12, cz: tz - .12 }, { y: y0 + .06, rx: .01, rz: .03, cx: -.13, cz: tz - .24 }], 8, 0, 6.28, col(co.plume || '#efe6d8'), TR.poil, () => [[4, 1]]); break;
    case 'tricorne': loft([0, 1, 2, 3, 4].map(k => ({ y: 0, k })).map(({ k }) => ({ y: y0 + [.0, .006, .075, .07, .078][k] * 1, rx: [.086, .13, .155, .085, .002][k], rz: [.095, .15, .17, .095, .002][k], cz: tz + [.003, .01, .015, .003, .003][k], pli: k === 2 ? .16 : k === 1 ? .1 : 0, np: 3 })), 36, 0, 6.2832, cc, TR.tissu, () => [[4, 1]]); break;
    case 'haut': ch([[.086, 0], [.128, .004, 0, .9], [.13, .010, 0, .9], [.088, .014], [.084, .10], [.092, .185], [.090, .19], [.002, .19]]); break;
    case 'melon': ch([[.086, 0], [.12, .006], [.12, .012], [.088, .014], [.086, .055], [.06, .088], [.002, .096]]); break;
    case 'casquette': ch([[.09, 0], [.115, .03], [.11, .045], [.05, .055], [.002, .056]]); loft([{ y: y0 + .006, rx: .085, rz: .092, cz: tz }, { y: y0 - .008, rx: .085, rz: .145, cz: tz + .01 }], 12, -1.1, 1.1, cc, TR.tissu, () => [[4, 1]]); break;
    case 'kepi': ch([[.09, -.005], [.088, .06, .004], [.08, .078, .008], [.002, .08]]); loft([{ y: y0 + .0, rx: .085, rz: .092, cz: tz }, { y: y0 - .015, rx: .08, rz: .145, cz: tz + .01 }], 12, -1.1, 1.1, col('#2a2422'), TR.tissu, () => [[4, 1]]); break;
    case 'couronne': ch([[.088, .0], [.092, .05]], col('#dcb04a'), TR.objet, { pli: .02 }); break;
    case 'mitre': ch([[.088, 0], [.094, .08], [.07, .19], [.004, .27]], cc); break;
    case 'barrette': ch([[.088, 0], [.094, .075], [.10, .08], [.002, .085]], cc, TR.tissu, { pli: .05, np: 4 }); break;
    case 'casque': ch([[.096, -.03], [.102, .01], [.09, .06], [.05, .095], [.002, .115]], col('#a4aab2'), TR.objet); break;
    case 'touret': ch([[.09, -.005], [.094, .045]], cc); /* + voile */
    case 'voile': { const o = 1.0; loft([{ y: dy(1.763), rx: .012, rz: .014, cz: tz }, { y: dy(1.75), rx: .06, rz: .066, cz: tz }, { y: dy(1.70), rx: .092, rz: .098, cz: tz - .002 }, { y: dy(1.6), rx: .104, rz: .10, cz: tz - .012, pli: .03 }, { y: dy(1.5), rx: .115, rz: .10, cz: tz - .025, pli: .05 }, { y: dy(1.32), rx: .155, rz: .12, cz: tz - .045, pli: .07 }], 30, o, Math.PI * 2 - o, col(co.voile || co.c || '#f3efe6'), TR.tissu, (r, p) => p[1] > dy(1.55) ? [[4, 1]] : [[4, .35], [2, .65]], p => .12 * lisse(dy(1.6), dy(1.32), p[1])); break; }
    case 'attifet': loft([{ y: y0 + .05, rx: .03, rz: .05, cz: tz }, { y: y0 + .03, rx: .085, rz: .085, cz: tz - .005 }, { y: y0 - .06, rx: .10, rz: .09, cz: tz - .015 }, { y: y0 - .1, rx: .085, rz: .08, cz: tz - .03 }], 24, .95, Math.PI * 2 - .95, cc, TR.tissu, () => [[4, 1]]); break;
    case 'coiffe': ch([[.094, -.045, -.012], [.100, .0, -.006], [.092, .05, -.004], [.05, .078], [.002, .084]], cc, TR.tissu, { pli: .02 }); break;
    case 'capeline': ch([[.086, 0], [.20, .0], [.205, .006], [.092, .014], [.088, .05], [.06, .075], [.002, .08]], cc, TR.tissu, { pli: .03, np: 5 }); break;
    case 'capuche': loft([{ y: dy(1.79), rx: .02, rz: .03, cz: tz - .03 }, { y: dy(1.765), rx: .07, rz: .09, cz: tz - .01 }, { y: dy(1.68), rx: .105, rz: .118, cz: tz - .004 }, { y: dy(1.57), rx: .108, rz: .11, cz: tz - .01 }, { y: dy(1.49), rx: .13, rz: .115, cz: tz - .02 }, { y: dy(1.42), rx: .20, rz: .15, cz: tz - .03 }], 28, .78, Math.PI * 2 - .78, cc, TR.tissu, (r, p) => p[1] > dy(1.55) ? [[4, 1]] : [[2, .7], [4, .3]]); break;
  }
  // tenu à la main (l'os 19 porte l'objet)
  for (const t of ha.tient || []) tenir(am, J, t);
  if (ha.epee) { const y1 = taille - .04, P = [], F = []; const a = [.17 * kh, y1 + .06, .10], b = [.24 * kh, y1 - .48, -.34]; baton(am, a, b, .012, col('#5a4638'), () => [[0, .8], [9, .2]]); baton(am, [.17 * kh, y1 + .06, .10], [.155 * kh, y1 + .16, .19], .011, col('#c9a24a'), () => [[0, 1]]); }
  return { geo: am.geo(), J };
}
export function baton(am, a, b, r, c, os, r2 = r, n = 7, tr = TR.objet) {
  const A0 = new V3(...a), d = new V3(...b).sub(A0), u = new V3(0, 1, 0).cross(d); if (u.length() < 1e-4) u.set(1, 0, 0); u.normalize(); const w = d.clone().normalize().cross(u), P = [], F = [];
  for (let k = 0; k < 2; k++) for (let i = 0; i <= n; i++) { const t = i / n * 6.2832, R = k ? r2 : r, p = A0.clone().addScaledVector(d, k).addScaledVector(u, Math.cos(t) * R).addScaledVector(w, Math.sin(t) * R); P.push(p.toArray()); }
  for (let i = 0; i < n; i++) F.push([i, i + 1, i + n + 1], [i + 1, i + n + 2, i + n + 1]); am.piece(P, F, c, tr, os);
}
function tenir(am, J, t) {
  const s = t.main === 'L' ? 'L' : 'R', h = new V3(...J.j[I['hand' + s]]), e = new V3(...J.e['hand' + s]), d = e.clone().sub(h).normalize(), x = s === 'L' ? 1 : -1, pn = new V3(-.80 * x, -.55, .1).normalize(); pn.addScaledVector(d, -pn.dot(d)).normalize();
  const libre = !['feuille', 'livre', 'plan'].includes(t.t), ax = libre ? new V3(0, 1, 0) : d.clone().cross(pn).normalize(); if (libre) { d.set(0, 0, 1); pn.set(1, 0, 0); } else if (ax.x < 0) ax.multiplyScalar(-1);
  const c0 = libre ? new V3() : h.clone().lerp(e, .92).addScaledVector(pn, .03), os = () => [[libre ? 19 : I['hand' + s], 1]], pt = (k, l = 0, m = 0) => c0.clone().addScaledVector(ax, k).addScaledVector(d, l).addScaledVector(pn, m).toArray();
  const c = col(t.c || '#8a6a45');
  if (t.t === 'baton') baton(am, pt(-1.05), pt(.45), .014, c, os);
  if (t.t === 'epee') { baton(am, pt(.05), pt(.88), .017, col('#b9c0c8'), os, .006, 4); baton(am, pt(-.09), pt(.05), .013, c, os); baton(am, pt(.05, -.1), pt(.05, .1), .011, col('#c9a24a'), os); }
  if (t.t === 'rouleau') baton(am, pt(-.12), pt(.14), .02, col('#efe3c4'), os, .02, 9, TR.peau);
  if (t.cote && (t.t === 'plan' || t.t === 'livre')) {
    // objets portés naturellement sur le côté
    const ob = () => [[19, 1]];
    const tube = (A, B, R, couleur, bout) => {
      A = new V3(...A); B = new V3(...B);
      baton(am, A.toArray(), B.toArray(), R, col(couleur), ob, R, 14, TR.peau);
      const d = B.clone().sub(A).normalize(), u = new V3(0, 1, 0).cross(d).normalize(), w = d.clone().cross(u);
      for (const [C, sens] of [[A, -1], [B, 1]]) for (const [rad, couleur2, dec] of [[R, couleur, 0], [R * .62, bout, .002]]) {
        const c = C.clone().addScaledVector(d, sens * dec), P = [c.toArray()], F = [];
        for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; P.push(c.clone().addScaledVector(u, Math.cos(a) * rad).addScaledVector(w, Math.sin(a) * rad).toArray()); }
        for (let i = 0; i < 14; i++) { const j = (i + 1) % 14; F.push([0, i + 1, j + 1], [0, j + 1, i + 1]); }
        am.piece(P, F, col(couleur2), TR.peau, ob);
      }
    };
    if (t.t === 'plan') {
      // deux plans roulés, tenus sous le bras et dépassant vers l'arrière
      const A = new V3(x * -.02, .43, .18), B = new V3(x * .19, -.34, -.30);
      const at = k => A.clone().lerp(B, k);
      for (const [dx, dz, R, k0, k1] of [[0, 0, .052, 0, 1], [.065, .025, .040, .10, .91]]) {
        const o = new V3(x * dx, 0, dz);
        tube(at(k0).add(o).toArray(), at(k1).add(o).toArray(), R, t.c || '#f4ecd6', '#8d8068');
        tube(at(.43).add(o).toArray(), at(.49).add(o).toArray(), R + .006, '#9b7954', '#9b7954');
      }
    } else {
      // livre fermé, tenu dans la main baissée le long du corps
      // le livre est légèrement tourné pour montrer sa couverture et ses pages
      const boite = (a0,b0,a1,b1,z0,z1,c) => {
        const P=[],F=[[0,1,2],[0,2,3],[4,6,5],[4,7,6],[0,4,5],[0,5,1],[1,5,6],[1,6,2],[2,6,7],[2,7,3],[3,7,4],[3,4,0]];
        const tr = (a,b,z) => [x * ((a + .01) * .80 - (z) * .60 + .02), b, (a + .01) * .60 + z * .80 - .06];
        for(const z of [z0,z1]) for(const [a,b] of [[a0,b0],[a1,b0],[a1,b1],[a0,b1]]) P.push(tr(a,b,z));
        if(x<0) for(const f of F) f.reverse();
        am.piece(P,F,col(c),TR.peau,ob);
      };
      boite(-.02,-.31,.24,.01,-.035,-.020,t.c || '#7a4a32');
      boite(.00,-.295,.225,-.005,-.020,.020,'#f4ecd6');
      boite(-.02,-.31,.24,.01,.020,.035,t.c || '#7a4a32');
      boite(-.025,-.31,.005,.01,-.035,.035,'#603a29');
    }
    return;
  }
  if (t.t === 'plan') { const q = .006, w = .34, l = .62, P = [], F = []; for (const m of [-q, q]) for (const [a, b] of [[-w, -.10], [w, -.10], [w, l - .10], [-w, l - .10]]) P.push(pt(a, b, .04 + m)); F.push([0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 4, 0]); am.piece(P, F, col(t.c || '#f7f1de'), TR.peau, os); }
  if (t.t === 'feuille' || t.t === 'livre') { const q = t.t === 'livre' ? (t.grand ? .02 : .012) : .001, w = t.grand ? .16 : .10, l = t.grand ? .34 : .24, P = [], F = []; for (const m of [-q, q]) for (const [a, b] of [[-w, -.04], [w, -.04], [w, l - .04], [-w, l - .04]]) P.push(pt(a, b, .015 + m)); F.push([0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 4, 0]); am.piece(P, F, col(t.c || (t.t === 'livre' ? '#7a3f34' : '#f6efdc')), TR.peau, os); }
  if (t.t === 'plume') baton(am, pt(-.03), pt(t.grand ? .34 : .17, t.grand ? -.08 : -.05), t.grand ? .008 : .004, col('#f4f0e6'), os, t.grand ? .028 : .014, 5, TR.peau);
  if (t.t === 'beche') { baton(am, pt(-.75), pt(.35), .014, c, os); const P = [pt(-.75, -.09), pt(-.75, .09), pt(-1.02, .07), pt(-1.02, -.07)]; am.piece(P, [[0, 1, 2], [0, 2, 3]], col('#8b8f94'), TR.objet, os); }
  if (t.t === 'lance') baton(am, pt(-1.0), pt(1.9), .016, c, os);
  if (t.t === 'banniere') { baton(am, pt(-1.0), pt(2.0), .016, c, os); const P = [], F = [], n = 8, m = 5; for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { const q = pt(1.95 - j / m * .7, 0, 0); q[0] += 0; q[2] -= i / n * 1.0; q[1] += Math.sin(i * .9) * .02; P.push(q); } for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = i * (m + 1) + j; F.push([a, a + m + 1, a + 1], [a + 1, a + m + 1, a + m + 2]); } const z = col('#3a62ad'), o = col('#d9ae45'); am.piece(P, F, (p, i) => (i % (m + 1)) === 2 || (i % (m + 1)) === 3 ? o : z, TR.tissu, os, (p, i) => .5 * Math.floor(i / (m + 1)) / n); }
  if (t.t === 'coupe') baton(am, pt(.0), pt(.09), .012, col('#c9a24a'), os, .035, 9);
  if (t.t === 'lanterne') { baton(am, pt(0, 0, 0), pt(-.12), .004, c, os); baton(am, pt(-.12), pt(-.30), .05, col('#f6cf6a'), os, .05, 6); }
  if (t.t === 'panier') { baton(am, pt(-.10), pt(-.28), .13, col('#b08a55'), os, .09, 9); }
}
// ---- Animation
const N = 19, par = () => C.bones.map(b => b[1]);
let PA; const q1 = new Q4(), q2 = new Q4(), v1 = new V3(), v2 = new V3(), v3 = new V3(), m1 = new M4();
export const duree = n => A[n].f / 15;
export function clip(n, t, boucle, S = {}) { // t secondes
  const a = A[n], F = a.f, qb = cache['q' + n] ||= new Int16Array(AB, a.o, F * N * 4), rb = cache['r' + n] ||= new Int16Array(AB, a.o + F * N * 8, F * 3);
  let f = t * 15; const [d, e] = boucle || [0, F - 1], L = e - d; f = boucle ? d + ((f % L) + L) % L : Math.max(0, Math.min(F - 1.001, f)); const i = Math.floor(f), k = f - i, j = Math.min(i + 1, F - 1);
  S.q ||= Array.from({ length: N }, () => new Q4()); S.r ||= new V3();
  // courbe souple par quatre images voisines (et non d'une image à l'autre), pour un mouvement sans à-coups
  const h = Math.max(0, i - 1), l = Math.min(i + 2, F - 1), k2 = k * k, k3 = k2 * k, w0 = (-k3 + 2 * k2 - k) / 2, w1 = (3 * k3 - 5 * k2 + 2) / 2, w2 = (-3 * k3 + 4 * k2 + k) / 2, w3 = (k3 - k2) / 2;
  for (let b = 0; b < N; b++) { const A0 = (h * N + b) * 4, B0 = (i * N + b) * 4, C0 = (j * N + b) * 4, D0 = (l * N + b) * 4, sg = o => qb[o] * qb[B0] + qb[o + 1] * qb[B0 + 1] + qb[o + 2] * qb[B0 + 2] + qb[o + 3] * qb[B0 + 3] < 0 ? -1 : 1, a0 = w0 * sg(A0), c0 = w2 * sg(C0), d0 = w3 * sg(D0), v = m => qb[A0 + m] * a0 + qb[B0 + m] * w1 + qb[C0 + m] * c0 + qb[D0 + m] * d0; S.q[b].set(v(0), v(1), v(2), v(3)).normalize(); }
  // raccord de boucle
  if (boucle) { const u = (f - (e - 5)) / 5; if (u > 0) { const g = d - (e - f), gi = Math.max(0, Math.floor(g)); for (let b = 0; b < N; b++) { q1.fromArray(qb, (gi * N + b) * 4).normalize(); S.q[b].slerp(q1, u); } } }
  const rr = m => (rb[h * 3 + m] * w0 + rb[i * 3 + m] * w1 + rb[j * 3 + m] * w2 + rb[l * 3 + m] * w3) / 2000; S.r.set(rr(0), rr(1), rr(2));
  if (boucle) { const u = (f - (e - 5)) / 5; if (u > 0) { const g = Math.max(0, Math.floor(d - (e - f))); S.r.y += (rb[g * 3 + 1] / 2000 - S.r.y) * u; } }
  { v1.set(0, 0, 1).applyQuaternion(S.q[0]); const y = Math.atan2(v1.x, v1.z) * .92; S.q[0].premultiply(q1.setFromAxisAngle(v2.set(0, 1, 0), -y)); } return S;
}
export function mele(a, b, k) { for (let i = 0; i < N; i++) a.q[i].slerp(b.q[i], k); a.r.lerp(b.r, k); return a; }
export class Humain {
  constructor(ha, o = {}) {
    ha = idealise(ha, o);
    const { geo, J } = mise(ha); this.J = J; this.R = J.j.map(p => new V3(...p)); this.B = {}; for (const k in J.e) this.B[k] = new V3(...J.e[k]);
    this.k = J.j[0][1] / .9335; this.o = new T.Group(); this.m = matiere(true, .6 + (o.id || 0) * .03); this.mesh = new T.Mesh(geo, this.m); this.mesh.frustumCulled = false; this.o.add(this.mesh);
    this.o.scale.setScalar(ha.taille || 1); this.ha = ha;
    this.tr = traits(geo, { traitU: o.traitU }, o.n || 14000, 3 + (o.id || 0), true); this.tr.material.uniforms.os = this.m.uniforms.os; this.tr.matrixAutoUpdate = true; this.o.add(this.tr);
    this.G = Array.from({ length: N }, () => new Q4()); this.P = Array.from({ length: N }, () => new V3()); PA ||= par();
  }
  vie(k) { this.tr.material.uniforms.vie.value = k; this.m.uniforms.encre.value = k; this.o.visible = k > .01; }
  chaine(i) { const p = PA[i]; this.P[i].copy(this.R[i]).sub(this.R[p]).applyQuaternion(this.G[p]).add(this.P[p]); }
  pose(S, racine) { // racine : garder le déplacement x,z du mouvement
    for (let i = 0; i < N; i++) { if (PA[i] < 0) { this.G[i].copy(S.q[i]); this.P[i].set(racine ? S.r.x : 0, S.r.y * this.k, racine ? S.r.z : 0); } else { this.G[i].copy(this.G[PA[i]]).multiply(S.q[i]); this.chaine(i); } }
    return this;
  }
  enfants(i) { for (let j = i + 1; j < N; j++) if (this.desc(j, i)) this.chaine(j); }
  desc(j, i) { while (j > i) { j = PA[j]; if (j === i) return true; } return false; }
  tourne(i, q) { for (let j = i; j < N; j++) if (j === i || this.desc(j, i)) this.G[j].premultiply(q); this.enfants(i); }
  // deux os vers une cible (repère du personnage)
  vers(a, cible, pole, k = 1) {
    const b = a + 1, c = a + 2, p = this.P[a], l1 = this.R[b].distanceTo(this.R[a]), l2 = this.R[c].distanceTo(this.R[b]);
    const t = v1.copy(this.P[c]).lerp(cible, k).sub(p); let d = Math.min(t.length(), (l1 + l2) * .995); const u = t.clone().normalize(), w = pole.clone().addScaledVector(u, -pole.dot(u)).normalize();
    const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), co = p.clone().addScaledVector(u, x).addScaledVector(w, h), ci = p.clone().addScaledVector(u, d);
    const o1 = this.P[b].clone().sub(p).normalize(); this.tourne(a, new Q4().setFromUnitVectors(o1, co.clone().sub(p).normalize())); this.P[b].copy(co); this.enfants(b);
    const o2 = this.P[c].clone().sub(co).normalize(); this.tourne(b, new Q4().setFromUnitVectors(o2, ci.sub(co).normalize()));
  }
  bras(s, c, k = 1, pole) { this.vers(I['arm' + s], c, pole || new V3(s === 'L' ? .5 : -.5, -1, -.35), k); }
  jambe(s, c, k = 1, pole) { this.vers(I['thigh' + s], c, pole || new V3(s === 'L' ? .15 : -.15, .1, 1), k); }
  leve(a) { if (!a) return; const x = new V3(1, 0, 0).applyQuaternion(this.G[2]); this.tourne(3, new Q4().setFromAxisAngle(x, -a * .5)); this.tourne(4, new Q4().setFromAxisAngle(x, -a * .5)); }
  // direction de l'objet tenu (repère du personnage)
  objet(dir, main = 'R') { this.od = (this.od || new Q4()).setFromUnitVectors(new V3(0, 1, 0), dir.clone().normalize()); this.om = main; }
  fin() { const u = this.m.uniforms.os.value; { const s = this.om || 'R', i = I['hand' + s]; u[19].makeRotationFromQuaternion(this.od || new Q4()); u[19].setPosition(v2.copy(this.B['hand' + s]).lerp(this.R[i], .15).sub(this.R[i]).applyQuaternion(this.G[i]).add(this.P[i])); } for (let i = 0; i < N; i++) { u[i].makeRotationFromQuaternion(this.G[i]); u[i].setPosition(v2.copy(this.R[i]).applyQuaternion(this.G[i]).negate().add(this.P[i])); } }
}
// ---- Cheval : la marche est calculée une fois le long de son chemin (sabots plantés, crins qui traînent), puis relue à n'importe quel instant
const EC = .94, AVANT = -.15, IPS = 30; // taille, place de la selle sous le cavalier, images calculées par seconde
export class Cheval {
  constructor(o = {}) {
    const L = k => lire(H, HB, k), v = L('v'), nn = L('n'), p = L('p'), oc = L('o'), ma = L('m'), ve = L('w'), n = p.length, g = new T.BufferGeometry(), P = new Float32Array(n * 3), M = new Float32Array(n * 3), K = new Float32Array(n * 4), S = new Float32Array(n * 4);
    const r = col(o.robe || '#8a5a3c'), cr = col(o.crin || '#3a2a24'), cl = r[0] + r[1] + r[2] > 2.1, pt = cl ? r.map(q => q * .72) : cr, sel = col(o.selle || '#7a3b34'), cu = [.40, .25, .17], C = [r, cr, sel, cu, [.84, .68, .32], [.10, .08, .09], cl ? [.55, .50, .46] : [.24, .20, .19]];
    for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) { P[i * 3 + k] = v[i * 3 + k] / 1e4; M[i * 3 + k] = nn[i * 3 + k] / 127; } const q = p[i], d = oc[i] / 255, e = q === 0 ? ma[i] / 255 * (cl ? .8 : .85) : 0; for (let k = 0; k < 3; k++) { const b = C[q][k], c = b + (pt[k] - b) * e; K[i * 4 + k] = c * (q === 0 ? .52 + .52 * d : q === 1 ? .45 + .65 * d : 1); } K[i * 4 + 3] = .5 + ve[i] / 255 * .55; S.set(q === 1 ? [.15, .0042, 5200, 0] : q === 0 ? [P[i * 3 + 1] < .75 || P[i * 3] > 1.1 ? .045 : .075, .0044, 5200, 0] : [.05, .0045, 3200, 0], i * 4); }
    const nu = o.selle === null ? H.nu : H.buf.f.n; g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(M, 3)); g.setIndex(new T.BufferAttribute(new Uint32Array(L('f').subarray(0, nu)), 1)); g.setAttribute('color', new T.BufferAttribute(K, 4)); g.setAttribute('trait', new T.BufferAttribute(S, 4));
    g.setAttribute('skinIndex', new T.BufferAttribute(L('si'), 4)); g.setAttribute('skinWeight', new T.BufferAttribute(L('sw'), 4, true));
    const N = this.N = H.bones.length; this.o = new T.Group(); const c = new T.Group(); c.rotation.y = -Math.PI / 2; c.position.z = AVANT; c.scale.setScalar(EC); this.o.add(c); this.m = matiere(N, .55); this.mesh = new T.Mesh(g, this.m); this.mesh.frustumCulled = false; c.add(this.mesh);
    this.tr = traits(g, { traitU: o.traitU }, o.n || 22000, 9, true); this.tr.material.defines.PEAU = N; this.tr.material.uniforms.os = this.m.uniforms.os; this.tr.matrixAutoUpdate = true; c.add(this.tr); this.haut = 0; this.avance = 0; this.tang = 0;
    this.R = H.bones.map(b => new V3(...b[2])); this.G = this.R.map(() => new Q4()); this.P = this.R.map(() => new V3());
  }
  vie(k) { this.tr.material.uniforms.vie.value = k; this.m.uniforms.encre.value = k; this.o.visible = k > .01; }
  // ou(t) -> {x, z, r} dans la scène ; calcule toute la marche entre t0 et t1
  marche(ou, t0, t1, decal = 0) {
    const N = this.N, n = Math.ceil((t1 - t0) * IPS) + 1, B = H.bones.map(b => { const x = new T.Object3D(); x.name = b[0]; return x; }), by = {}; H.bones.forEach(([nm, pa, at], i) => { by[nm] = B[i]; B[i].position.set(...at); if (pa >= 0) { B[i].position.sub(this.R[pa]); B[pa].add(B[i]); } });
    const gr = new T.Group(); gr.add(B[0]); const M = allures(T, H, { bones: by }, gr), mem = new Map(), pl = t => { const u = ou(t); return { x: (u.x + Math.sin(u.r) * AVANT) / EC, z: (u.z + Math.cos(u.r) * AVANT) / EC, h: u.r - Math.PI / 2 }; };
    const pt = i => { let q = mem.get(i); if (!q) mem.set(i, q = pl(t0 + i / IPS)); return q; }, ch = t => { const f = Math.max(-IPS, (t - t0) * IPS), i = Math.floor(f), k = f - i, a = pt(i), b = pt(i + 1); let d = b.h - a.h; d -= 6.283185 * Math.round(d / 6.283185); return { x: a.x + (b.x - a.x) * k, z: a.z + (b.z - a.z) * k, h: a.h + d * k, v: Math.hypot(b.x - a.x, b.z - a.z) * IPS }; };
    this.t0 = t0; this.nf = n; const Q = this.Q = new Float32Array(n * N * 4), W = this.W = new Float32Array(n * 3); M.depart(ch, t0); M.phase = (decal * .37) % 1; for (let i = 0; i < 90; i++) { M.time = t0; M.update(0); }
    // crins de la queue : une chaîne de points que l'air freine et que le poids rappelle
    const K = ['tail5', 'crin1', 'crin2', 'crin3'].map(k => B.indexOf(by[k])), bout = new V3(-.890, .40, 0), RL = K.map((k, i) => (i < 3 ? this.R[K[i + 1]] : bout).clone().sub(this.R[k])), lg = RL.map(x => x.length()), X = RL.map(() => new V3()), Y = RL.map(() => new V3()), D = [new V3(-.05, -1, 0)], q = new Q4(), a = new V3(), b = new V3(), c = new V3(), PW = by.pelvis; let pret = 0; const h = 1 / IPS / 2;
    for (let f = 0; f < n; f++) {
      for (let s = 0; s < 2; s++) { M.update(h); by.tail5.getWorldPosition(a); by.tail4.getWorldPosition(b); const dr = c.copy(a).sub(b).normalize().clone();
        if (!pret) { let p = a; X.forEach((x, i) => { x.copy(p).add(b.set(0, -lg[i], 0)); Y[i].copy(x); p = x; }); pret = 1; }
        X.forEach((x, i) => { b.copy(x).sub(Y[i]).multiplyScalar(.965 - .010 * i); Y[i].copy(x); x.add(b); x.y -= 9.8 * h * h; x.z += Math.sin(M.time * 1.3 + i * .8) * .00025; });
        for (let it = 0; it < 4; it++) { let p = a; X.forEach((x, i) => { b.copy(x).sub(p); if (i === 0) b.normalize().lerp(dr, .25); b.setLength(lg[i]); x.copy(p).add(b); p = x; }); PW.getWorldPosition(b); const ca = Math.cos(M.heading), sa = -Math.sin(M.heading); for (const x of X) { const d = (x.x - b.x) * ca + (x.z - b.z) * sa, lim = -.46; if (d > lim) { x.x -= (d - lim) * ca; x.z -= (d - lim) * sa; } } } }
      const hq = new Q4().setFromAxisAngle(new V3(0, 1, 0), -M.heading), pw = a.clone(); // directions de la queue dans le repère du cheval
      B.forEach((o, i) => { const pa = H.bones[i][1]; if (pa < 0) q.copy(o.quaternion); else q.copy(this.G[pa]).multiply(o.quaternion); const k = K.indexOf(i); if (k >= 0) { b.copy(X[k]).sub(k ? X[k - 1] : pw).applyQuaternion(hq).normalize(); q.setFromUnitVectors(c.copy(RL[k]).normalize(), b); } this.G[i].copy(q); if (f) { const z = ((f - 1) * N + i) * 4; if (q.x * Q[z] + q.y * Q[z + 1] + q.z * Q[z + 2] + q.w * Q[z + 3] < 0) q.set(-q.x, -q.y, -q.z, -q.w); } q.toArray(Q, (f * N + i) * 4); });
      B[0].position.toArray(W, f * 3);
    }
  }
  joue(t) {
    const N = this.N, u = this.m.uniforms.os.value, Q = this.Q, W = this.W, f = Math.max(0, Math.min(this.nf - 1.001, (t - this.t0) * IPS)), i = Math.floor(f), k = f - i, G = this.G, P = this.P;
    for (let b = 0; b < N; b++) { const x = (i * N + b) * 4, y = x + N * 4, q = G[b].set(Q[x] + (Q[y] - Q[x]) * k, Q[x + 1] + (Q[y + 1] - Q[x + 1]) * k, Q[x + 2] + (Q[y + 2] - Q[x + 2]) * k, Q[x + 3] + (Q[y + 3] - Q[x + 3]) * k).normalize(), pa = H.bones[b][1];
      if (pa < 0) P[b].set(W[i * 3] + (W[i * 3 + 3] - W[i * 3]) * k, W[i * 3 + 1] + (W[i * 3 + 4] - W[i * 3 + 1]) * k, W[i * 3 + 2] + (W[i * 3 + 5] - W[i * 3 + 2]) * k); else P[b].copy(this.R[b]).sub(this.R[pa]).applyQuaternion(G[pa]).add(P[pa]);
      u[b].makeRotationFromQuaternion(q); u[b].setPosition(v2.copy(this.R[b]).applyQuaternion(q).negate().add(P[b])); }
    v1.set(.10, 1.6, 0); v2.copy(v1).applyMatrix4(u[0]).sub(v1).multiplyScalar(EC); this.haut = v2.y; this.avance = v2.x; this.cote = v2.z; this.tang = 2 * Math.asin(Math.max(-1, Math.min(1, G[0].z)));
  }
}
export { V3, Q4, lisse, Amas };
