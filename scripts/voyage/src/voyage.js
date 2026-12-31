// Le voyage : une seule marche, du Léman des Burgondes à aujourd'hui. Tout dépend du temps, donc on peut avancer et reculer.
import { Moteur, T, commun, matiere, traits, hasard } from './moteur.js';
import * as P from './personnages.js';
import { Decor, C } from './decors.js';
import { SCENES, HABITS, AMBIANCES } from './scenes.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), PI = Math.PI, L = P.lisse, mixn = (a, b, t) => a + (b - a) * t;
const AX = V(1, 0, 0), AY = V(0, 1, 0), SELLE = 1.46;
const PAS = { marche: [[2, 34], 0] }; // boucle de marche
// ---- gestes : k poids, t temps local, p paramètre (point dans le repère de la scène, déjà ramené au personnage)
const G = {
  main: (h, k, t, p) => h.bras('R', p, k), mainG: (h, k, t, p) => h.bras('L', p, k),
  deux: (h, k, t, p) => { h.bras('R', p.clone().add(V(-.09, 0, -.02)), k); h.bras('L', p.clone().add(V(.09, 0, -.02)), k); },
  benit: (h, k, t) => h.bras('R', V(-.16 + .05 * Math.sin(t * 2.2), 1.56 + .07 * Math.sin(t * 2.2 + 1.2), .44).multiplyScalar(h.k), k),
  leve: (h, k, t) => h.bras('R', V(-.30, 2.02 + .03 * Math.sin(t * 3), .18).multiplyScalar(h.k), k), leveG: (h, k, t) => h.bras('L', V(.30, 2.0, .2).multiplyScalar(h.k), k),
  montre: (h, k, t, p) => { const a = h.P[P.OS.armR], d = p.clone().sub(a).normalize(); h.bras('R', a.clone().addScaledVector(d, .62 * h.k), k); },
  penche: (h, k, t, p) => { h.tourne(1, new T.Quaternion().setFromAxisAngle(AX, (p?.x ?? .35) * k)); },
  baisse: (h, k) => h.leve(-.42 * k), regarde: (h, k) => h.leve(.3 * k),
  ecrit: (h, k, t, p) => { h.tourne(1, new T.Quaternion().setFromAxisAngle(AX, .3 * k)); h.leve(-.3 * k); h.bras('R', p.clone().add(V(Math.sin(t * 5) * .02 + ((t * .12) % .2) - .1, .05, Math.sin(t * 7) * .008)), k); h.bras('L', p.clone().add(V(.3, .03, -.02)), k); },
  lit: (h, k, t) => { h.bras('R', V(-.13, 1.17, .36).multiplyScalar(h.k), k); h.bras('L', V(.13, 1.17, .36).multiplyScalar(h.k), k); h.leve(-.4 * k); },
  berce: (h, k, t) => { const s = Math.sin(t * 1.3) * .02; h.bras('L', V(-.02 + s, 1.13, .28).multiplyScalar(h.k), k, V(1, -.8, -.2)); h.bras('R', V(.04 + s, 1.02, .29).multiplyScalar(h.k), k, V(-1, -.8, -.2)); h.leve(-.32 * k); },
  priere: (h, k) => { h.bras('R', V(-.02, 1.25, .28).multiplyScalar(h.k), k, V(-1, -.7, 0)); h.bras('L', V(.02, 1.25, .28).multiplyScalar(h.k), k, V(1, -.7, 0)); h.leve(-.35 * k); },
  hanches: (h, k) => { h.bras('R', V(-.22, 1.0, .06).multiplyScalar(h.k), k, V(-1, 0, -.4)); h.bras('L', V(.22, 1.0, .06).multiplyScalar(h.k), k, V(1, 0, -.4)); },
  baton: (h, k, t) => h.bras('R', V(-.33, 1.12 + .02 * Math.sin(t * 2), .34).multiplyScalar(h.k), k),
  tire: (h, k, t) => { const s = Math.sin(t * 2.6); h.bras('R', V(-.06, 1.5 + .3 * s, .4).multiplyScalar(h.k), k); h.bras('L', V(.06, 1.5 - .3 * s, .4).multiplyScalar(h.k), k); h.tourne(1, new T.Quaternion().setFromAxisAngle(AX, (-.1 + .12 * s) * k)); },
  frappe: (h, k, t) => { const s = Math.max(0, Math.sin(t * 5)); h.bras('R', V(-.2, 1.2 + .7 * s, .42 - .1 * s).multiplyScalar(h.k), k); },
  etreint: (h, k, t, p) => { h.bras('R', V(.14, 1.40, .42).multiplyScalar(h.k), k, V(-1, -.3, 0)); h.bras('L', V(-.12, 1.26, .44).multiplyScalar(h.k), k, V(1, -.3, 0)); h.tourne(1, new T.Quaternion().setFromAxisAngle(AX, .10 * k)); },
  chapeau: (h, k, t) => h.bras('R', V(-.10, 1.72, .22).multiplyScalar(h.k), k),
  duel: (h, k, t, p) => { const s = p?.x || 0, a = Math.sin(t * 2.7 + s), b = Math.sin(t * 4.1 + s * 2); h.bras('R', V(-.18 + .08 * b, 1.28 + .10 * b, .48 + .12 * a).multiplyScalar(h.k), k); h.bras('L', V(.42, 1.45, -.18).multiplyScalar(h.k), k); h.od = new T.Quaternion().setFromUnitVectors(AY, V(.10 + .22 * b, .25 + .25 * a, 1).normalize()); },
};
// gestes du bas du corps : hauteur du bassin et pieds
const BAS = {
  genou: h => ({ y: .50, l: [V(.10, .09, .34), V(.1, .3, 1)], r: [V(-.12, .11, -.42), V(-.1, -1, .55)] }),
  genoux: h => ({ y: .52, l: [V(.10, .10, -.42), V(.1, -1, .6)], r: [V(-.10, .10, -.42), V(-.1, -1, .6)] }),
  assis: (h, p) => ({ y: p?.y ?? .50, z: 0, l: [V(.12, .09, .46), V(.1, .6, 1)], r: [V(-.12, .09, .42), V(-.1, .6, 1)], ab: 1 }),
  lit2: h => ({ y: .78, l: [V(.10, .74, .86), V(0, 1, .2)], r: [V(-.10, .74, .86), V(0, 1, .2)], ab: 1 }),
};
function objet(t, o, c) { // petits objets qui passent de main en main
  const d = new Decor(7); d.dc = 10; const K = { k: 5 };
  ({ charte: () => { d.boite(0, -.14, 0, .24, .30, .008, '#f3ead2', K); d.cyl(0, -.175, .01, .03, .012, 'rouge', K); }, lettre: () => { d.boite(0, -.06, 0, .20, .13, .012, '#f7f1e0', K); d.cyl(0, -.02, .012, .02, .01, 'rouge', K); }, cle: () => { d.cyl(0, -.12, 0, .012, .2, 'fer', K); d.cyl(0, .08, 0, .035, .015, 'fer', K); d.boite(.03, -.12, 0, .05, .05, .012, 'fer', K); }, ecu: () => { d.ecu(0, -.1, 0, .72, c || {}); }, pain: () => d.touffe(0, 0, 0, .13, '#d9a860', { sy: .6, v: 0 }), livre: () => d.boite(0, -.12, 0, .26, .34, .07, '#7a3f34', K), calice: () => { d.cyl(0, -.12, 0, .06, .02, 'gris', K); d.cyl(0, -.1, 0, .012, .1, 'gris', K); d.cyl(0, 0, 0, .02, .09, 'gris', { r2: .055, ...K }); }, plume: () => { d.tri([[-.02, -.09, 0], [.02, -.02, 0], [.012, .12, 0], [-.012, .12, 0]], [[0, 1, 2], [0, 2, 3]], [.97, .97, 1], [.05, .004, 4000, 0]); }, sceau: () => { d.cyl(0, -.04, 0, .05, .03, 'or', K); }, bebe: () => { d.touffe(0, 0, 0, .115, 'blanc', { sy: .95, v: 0, k: 3 }); d.touffe(.13, 0, 0, .12, 'blanc', { sy: .9, v: 0, k: 3 }); d.touffe(-.16, .03, .03, .075, '#eebfa0', { v: 0, k: 4 }); }, cep: () => { d.tronc([0, -.2, 0], [.05, .2, 0], .015, .01); d.touffe(.05, .2, 0, .08, 'vert'); }, manteau: () => d.boite(0, -.35, 0, .4, .5, .1, c || 'sombre', K), fusil: () => { d.tronc([0, -.7, 0], [0, .7, 0], .02, .012, 'bois'); }, bouquet: () => { for (let i = 0; i < 6; i++) d.touffe((i % 3 - 1) * .05, .06 + (i % 2) * .05, .02 * i - .05, .04, ['#d8677a', '#f2d16b', '#9b8fd0'][i % 3], { k: 4 }); }, casque: () => d.cyl(0, -.08, 0, .11, .2, '#a4aab2', { r2: .04, seg: 3, ...K }), feuille: () => d.boite(0, -.1, 0, .3, .38, .006, 'blanc', K), chapeau: () => { d.cyl(0, 0, 0, .19, .02, c || 'sombre', K); d.cyl(0, 0, 0, .085, .11, c || 'sombre', K); } }[t] || (() => d.boite(0, 0, 0, .1, .1, .1, 'bois')))();
  const g = d.fini(o, 700); g.children[0].material.uniforms.ident.value = .7; return { g, d };
}
class Acteur {
  constructor(s, sc, o, id) { this.s = s; this.sc = sc; const h = { ...s.h }; this.h = new P.Humain(h, { ...o, id: id % 12, n: s.loin ? 4500 : s.n || 12000 }); this.S = {}; this.S2 = {}; this.S3 = {}; this.r = 0; this.pos = V(); this.id = id; this.ph0 = id * 2.7; if (s.mont) { this.c = new P.Cheval({ ...o, ...(typeof s.mont === 'object' ? s.mont : {}) }); sc.o.add(this.c.o); } sc.o.add(this.h.o); }
  vie(k) { this.h.vie(k); this.c?.vie(k); }
  ou(t) { // position et distance parcourue
    const w = this.s.va; if (!w) return { x: this.s.x || 0, z: this.s.z || 0, d: 0, v: 0, r: this.s.r ?? 0 };
    let d = 0, i = 0; const seg = (a, b) => Math.hypot(b[1] - a[1], b[2] - a[2]); while (i < w.length - 1 && t >= w[i + 1][0]) { d += seg(w[i], w[i + 1]); i++; }
    const a = w[i], b = w[i + 1]; if (!b || t < w[0][0]) { const r = a[3] ?? this.s.r ?? 0; return { x: a[1], z: a[2], d, v: 0, r }; }
    const u = Math.max(0, (t - a[0]) / (b[0] - a[0])), l = seg(a, b); if (l < .02) return { x: b[1], z: b[2], d, v: 0, r: mixn(a[3] ?? this.s.r ?? 0, b[3] ?? this.s.r ?? 0, L(0, 1, u)) };
    const v = l / (b[0] - a[0]), e = Math.min(.9, (b[0] - a[0]) / 2), dt = t - a[0], rt = b[0] - t; const arr = !w[i + 2] || seg(b, w[i + 2]) < .02, dep = i === 0 || seg(w[i - 1], a) < .02; const pv = Math.min(dep ? L(0, e, dt) : 1, arr ? L(0, e, rt) : 1);
    const dir = Math.atan2(b[1] - a[1], b[2] - a[2]); let r = dir; const r0 = a[3] ?? dir, r1 = b[3] ?? dir; const ec = (p, q) => p + ((q - p + PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI; if (a[3] !== undefined && a[3] !== null) r = mixn(ec(dir, r0), dir, L(0, .7, dt)); if (b[3] !== undefined && b[3] !== null) r = mixn(r, ec(r, r1), L(.6, 0, rt)); return { x: mixn(a[1], b[1], u), z: mixn(a[2], b[2], u), d: d + l * u, v, pv, r };
  }
  joue(t, tt) {
    const s = this.s, h = this.h, w = this.ou(t), k0 = h.k * (s.h.taille || 1); let mt = this.c ? 1 : 0; if (this.c && s.descend) { const [a, b] = s.descend; mt = 1 - L(a, a + 1.3, t) * (1 - L(b - 1.3, b, t)); }
    const marche = w.v > .02 ? w.pv ?? 1 : 0; const f = tt * .55 + this.ph0;
    P.clip(s.base || 'attend', s.base && s.bt !== undefined ? s.bt + Math.max(0, t) : f % 13, s.base ? s.boucle : [4, 200], this.S);
    if (marche > .01 && mt < .99) { const V0 = 1.33 * k0; const cl = w.v > 2.4 ? 'course' : 'marche', bk = cl === 'course' ? [1, 11] : PAS.marche[0]; P.clip(cl, w.d / (cl === 'course' ? 3.2 * k0 : V0) + this.ph0, bk, this.S2); P.mele(this.S, this.S2, marche); }
    const J = s.jeu || [], W = (a, b, e = .55) => L(a - e, a + .02, t) * (1 - L(b, b + e, t));
    for (const [a, b, n, p] of J) if (n[0] === '=') { const k = W(a, b); if (k > .01) { P.clip(n.slice(1), Math.max(0, t - a) * (p?.v ?? 1) + (p?.t0 || 0), p?.boucle, this.S3); P.mele(this.S, this.S3, k); } }
    h.pose(this.S); let y = h.P[0].y;
    // bas du corps
    for (const [a, b, n, p] of J) if (BAS[n]) { const k = W(a, b, .8); if (k < .01) continue; const B = BAS[n](h, p), q = h.k; if (B.ab) { } const dy = (B.y * (p?.abs ? 1 : q) - h.P[0].y) * k; h.P[0].y += dy; h.enfants(0); h.jambe('L', B.l[0].clone().multiplyScalar(q), k, B.l[1]); h.jambe('R', B.r[0].clone().multiplyScalar(q), k, B.r[1]); if (n === 'assis' || n === 'lit2') { h.bras('L', V(.12, B.y + .16, .30).multiplyScalar(q), k * .8); h.bras('R', V(-.12, B.y + .16, .28).multiplyScalar(q), k * .8); } }
    let bob = 0; if (this.c) { const al = s.allure ?? (w.v > 4.6 ? 3 : w.v > 2.2 ? 2 : 1), pas = al >= 3 ? 3.4 : al >= 2 ? 2.4 : 1.75; this.c.allure(w.d / pas, al * marche, tt); this.c.o.position.set(w.x, 0, w.z); this.c.o.rotation.y = w.r; if (marche > .3) this.rc = w.r; bob = this.c.haut; }
    if (mt > 0) { const k = mt, q = 1; h.P[0].y = mixn(h.P[0].y, SELLE + .04 + bob, k) + Math.sin(k * PI) * .25; h.enfants(0); const e = V(.42, .66 + bob, .22), g = V(-.42, .66 + bob, .22); h.jambe('L', e, k, V(.6, .1, 1)); h.jambe('R', g, k, V(-.6, .1, 1)); if (!s.mainsLibres) { h.bras('L', V(.09, SELLE + .16 + bob, .42), k * (s.lache ?? 1)); h.bras('R', V(-.09, SELLE + .16 + bob, .42), k); } }
    h.leve(s.tete ?? .34);
    const ro = w.r, dx = this.c ? .78 * (1 - mt) : 0, ox = Math.cos(ro) * dx * (s.cote || 1), oz = -Math.sin(ro) * dx * (s.cote || 1); h.o.position.set(w.x + ox - Math.sin(ro) * .06 * mt, 0, w.z + oz - Math.cos(ro) * .06 * mt); let rr = ro; if (this.c && s.rp !== undefined) rr = mixn(ro, s.rp, 1 - mt); h.o.rotation.y = rr; this.r = rr; this.pos.copy(h.o.position);
    const inv = q => (q && q.isVector3 ? q.clone() : V(...(q || [0, 0, 0]))).sub(h.o.position).applyAxisAngle(AY, -rr).divideScalar(s.h.taille || 1); const od = h.od; h.od = undefined;
    if (s.objetDir) h.objet(V(...s.objetDir), s.objetMain); else if (s.h.tient?.some(x => x.t === 'epee')) h.objet(V(.1, .5, 1));
    if (s.h.tient?.some(x => ['baton', 'lance', 'banniere', 'beche', 'lanterne', 'panier'].includes(x.t))) { const g = s.h.tient[0].main === 'L'; h.om = g ? 'L' : 'R'; const bk = s.h.tient[0].t === 'panier' ? V(.28, .98, .2) : V(.32, 1.14 + (marche ? .03 * Math.sin(w.d * 4) : 0), .30); if (!s.libre) h.bras(g ? 'L' : 'R', V(bk.x * (g ? 1 : -1), bk.y * h.k + (mt ? mt * .72 : 0), bk.z), 1); }
    for (const [a, b, n, p] of J) if (G[n]) { const k = W(a, b); if (k > .01) G[n](h, k, t - a, Array.isArray(p) ? inv(p) : p); }
    h.fin();
  }
  main(s = 'R', out = V()) { const i = P.OS['hand' + s]; return out.copy(this.h.B['hand' + s]).sub(this.h.R[i]).applyQuaternion(this.h.G[i]).add(this.h.P[i]).multiplyScalar(this.s.h.taille || 1).applyAxisAngle(AY, this.r).add(this.pos); }
}
export const hab = (n, o = {}) => ({ ...(typeof HABITS[n] === 'function' ? HABITS[n](o) : HABITS[n]), ...o });
class Scene {
  constructor(i, s, o) { this.i = i; this.s = s; this.po = o; this.o = new T.Group(); this.A = {}; this.ob = []; this.fait = 0; this.pret = false; }
  *batir() {
    const s = this.s, o = this.po; const d = this.d = new Decor(this.i + 2); d.dc = s.dist || 14; d.pre = this.pv; d.sui = this.nx; s.decor(d); yield; this.o.add(d.fini(o, s.traits || 62000)); yield;
    let id = this.i * 3; for (const [n, a] of Object.entries({ moi: s.moi, ...s.gens })) { this.A[n] = new Acteur(a, this, o, id++); yield; }
    for (const q of s.objets || []) { const { g, d } = objet(q.t, o, q.c); this.o.add(g); this.ob.push({ ...q, g, d }); } this.mob = []; for (const m of s.mob || []) { const e = new Decor(this.i * 7 + this.mob.length); e.dc = 22; m.f(e); const g = new T.Group(); g.add(e.fini(o, 5000)); this.o.add(g); this.mob.push({ e, g, a: m.a }); yield; } this.o.position.x = this.X; this.allege(o.hq); this.pret = true;
  }
  allege(k) { this.o.traverse(o => { const g = o.geometry; if (g?.isInstancedBufferGeometry) { g.userData.n ??= g.instanceCount; g.instanceCount = Math.ceil(g.userData.n * k); } }); }
  joue(t, tt, k, km) {
    this.d.vie(k); for (const n in this.A) { const a = this.A[n], q = n === 'moi' ? km * (this.s.disparait ? 1 - L(this.s.disparait[0], this.s.disparait[1], t) : 1) : k * (a.s.vu ? L(a.s.vu[0] - .8, a.s.vu[0], t) * (1 - L(a.s.vu[1], a.s.vu[1] + .8, t)) : 1); a.vie(q); if (this.s.disparait && n === 'moi') a.c?.vie(km); if (q > .01 || (a.c && km > .01)) a.joue(t, tt); if (a.s.monte) { const u = ((t - a.s.monte + 40) % 14) / 14, x = 5 + 22 * u, z = -4 - 34 * u; a.h.o.position.set(x + 1, this.d.h(x, z) + .1, z); a.h.o.rotation.y = 2.55; } }
    for (const q of this.ob) { const lieu = w => Array.isArray(w) ? V(...w) : this.A[w.replace(/[<+]$/, '')].main(w.endsWith('<') ? 'L' : 'R').add(V(0, w.endsWith('+') ? .06 : 0, 0)); const w = q.de; let p = lieu(w[0]); for (let j = 1; j < w.length; j += 2) p.lerp(lieu(w[j + 1]), L(w[j] - .5, w[j] + .5, t)); const o = q.g; if (q.vole) { const u = L(q.vole[0], q.vole[1], t); p.y += u * 1.6 + Math.sin(u * 9) * .2 * u; p.x += u * 3; } o.position.copy(p).add(V(0, q.dy || 0, q.dz || 0)); o.rotation.set(q.rx || 0, q.r ?? 0, 0); if (q.s) o.scale.setScalar(q.s); const v = k * (q.vu ? L(q.vu[0] - .4, q.vu[0], t) * (1 - L(q.vu[1], q.vu[1] + .4, t)) : 1); q.d.vie(v); }
    for (const m of this.mob) { m.e.vie(k); m.g.visible = k > .005; m.a(m.g, t, tt); }
  }
  jette() { this.o.traverse(m => { m.geometry?.dispose(); m.material?.dispose?.(); m.material?.ombre?.dispose(); }); this.o.removeFromParent(); }
}
// ---- neige, pluie, pétales, feuilles, étincelles
const PVS = `precision highp float;in vec3 position;in vec4 iR;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 centre,vit,boite,teinte;uniform float temps,taille,force,cran,pas,etire;uniform vec2 ecran;uniform sampler2D geoT;out vec2 vU;out vec4 vCo;out float vG;
void main(){gl_Position=vec4(9.);vU=vec2(0.);vCo=vec4(0.);vG=0.;float t=floor(temps*12.)/12.;vec3 b=iR.xyz*boite+vit*t*(.7+.6*iR.w);b+=vec3(sin(t*1.3+iR.w*40.),0.,cos(t*.9+iR.w*70.))*.35;vec3 p=mod(b-centre+boite*.5,boite)-boite*.5+centre;if(p.y<0.)return;vec4 v=viewMatrix*vec4(p,1.);if(v.z>-2.)return;vec4 q=projectionMatrix*v;vec2 a=q.xy/q.w;vec4 g=textureLod(geoT,a*.5+.5,0.);if(g.w>0.&&g.w<-v.z)return;
 float s=taille*(14./-v.z)*pas*(.6+.8*iR.w);float an=etire>1.5?-1.35:iR.w*6.28+t*2.*(iR.x-.5);vec2 d=vec2(cos(an),sin(an));vec2 o=d*position.x*s*etire+vec2(-d.y,d.x)*position.y*s*.42;vU=vec2(position.x+.5,position.y);vG=iR.w;vCo=vec4(teinte*(.88+.2*iR.x),.85*force);gl_Position=vec4(a+o*2./ecran,0.,1.);}`;
const PFS = `precision highp float;in vec2 vU;in vec4 vCo;in float vG;out vec4 o;uniform sampler2D grainT;uniform float pas;void main(){float e=smoothstep(1.,.3,abs(vU.y))*smoothstep(0.,.2,vU.x)*smoothstep(1.,.75,vU.x);float g=texture(grainT,gl_FragCoord.xy/(256.*pas)).r;o=vec4(vCo.rgb,vCo.a*e*smoothstep(.1,.6,g+.25));}`;
const TYPES = { neige: { n: 700, vit: [.5, -1.0, .1], teinte: '#b9c6e4', taille: 7, long: 1 }, pluie: { n: 500, vit: [1.2, -9, 0], teinte: '#8fa0bd', taille: 4, long: 5 }, petales: { n: 170, vit: [1.1, -.6, .2], teinte: '#efb3c2', taille: 7, long: 1.2 }, feuilles: { n: 120, vit: [1.6, -.8, .1], teinte: '#d08a3f', taille: 9, long: 1.3 }, etincelles: { n: 120, vit: [.3, 1.4, 0], teinte: '#f0923a', taille: 4, long: 1, bo: [5, 4, 4] }, poussiere: { n: 160, vit: [.1, .06, 0], teinte: '#e3c56c', taille: 3.5, long: 1, bo: [12, 4, 6] }, papiers: { n: 40, vit: [.6, -.3, .1], teinte: '#cfc4a8', taille: 14, long: 1.3 }, fumee: { n: 160, vit: [1.6, .5, 0], teinte: '#a9a6b0', taille: 26, long: 1.2 }, mouettes: { n: 26, vit: [1.4, .0, .2], teinte: '#8c93a6', taille: 10, long: 1.8, bo: [40, 14, 30] } };
class Poudre {
  constructor(n, o) { const c = TYPES[n], g = new T.InstancedBufferGeometry(), R = hasard(n.length * 31), a = new Float32Array(c.n * 4).map(() => R()); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-.5, -1, 0, .5, -1, 0, .5, 1, 0, -.5, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('iR', new T.InstancedBufferAttribute(a, 4)); g.instanceCount = c.n; this.u = { ...o.traitU, temps: commun.temps, centre: { value: V() }, vit: { value: V(...c.vit) }, boite: { value: V(...(c.bo || [30, 13, 24])) }, teinte: { value: new T.Color(...P.col(c.teinte)) }, taille: { value: c.taille }, force: { value: 0 }, etire: { value: c.long } }; this.m = new T.Mesh(g, new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: PVS, fragmentShader: PFS, uniforms: this.u, transparent: true, depthTest: false, depthWrite: false })); this.m.frustumCulled = false; this.m.layers.set(1); this.m.visible = false; this.m.renderOrder = 9; }
}
// ---- Le film
export class Voyage {
  constructor(cv, base) {
    this.m = new Moteur(cv); this.base = base; this.o = { traitU: this.m.traitU, hq: 1 }; this.sc = new Map(); this.p = {}; this.t = 0;
    let T0 = 0, X = 0; this.S = SCENES.map((s, i) => { const din = s.din ?? (s.moi.mont ? 13 : 5.6), dout = s.dout ?? (s.moi.mont ? 11 : 5.2), v = s.moi.mont ? (s.v || 3.0) : 1.36; X += din; const r = { s, i, T0, X, din, dout, a: T0 + din / v, b: T0 + din / v + (s.dur || 9), v }; T0 = r.fin = r.b + dout / v; X += dout; r.annee = s.n;
      const w = s.moi, mk = s.marque || [0, 0], act = s.dur || 9; w.va = [[-din / v, -din, 0], [0, mk[0], mk[1], w.r ?? 0], ...(w.route || [[act, mk[0], mk[1], w.r ?? 0]]), [act + dout / v, dout, 0]]; return r; });
    this.duree = T0; for (const n in TYPES) { this.p[n] = new Poudre(n, this.o); this.m.scene.add(this.p[n].m); }
    this.file = []; this.A = null; this.cam = { c: V(), l: V() }; this.hq = 1;
  }
  async charge() { await P.charge(this.base); }
  taille(w, h, d) { this.m.taille(w, h, d); this.portrait = h > w; }
  scene(i, tout) { if (i < 0 || i >= this.S.length) return null; let q = this.sc.get(i); if (!q) { q = new Scene(i, this.S[i].s, this.o); q.X = this.S[i].X; q.g = q.batir(); this.sc.set(i, q); q.o.visible = false; this.m.scene.add(q.o); } if (tout) while (!q.pret) q.g.next(); return q; }
  ou(t) { let i = 0; while (i < this.S.length - 1 && t >= this.S[i].fin) i++; return i; }
  // une image
  image(t, tt, ms = 7) {
    t = Math.max(0, Math.min(this.duree - .01, t)); const i = this.ou(t), r = this.S[i], tl = t - r.a; const cur = this.scene(i, true); const D = 1.25;
    const e = Math.min(1, (t - r.T0) / D), f = Math.min(1, (r.fin - t) / D); const vois = t - r.T0 < D && i > 0 ? i - 1 : r.fin - t < D * 1.0 && i < this.S.length - 1 ? i + 1 : null;
    for (const [j, q] of this.sc) { if (Math.abs(j - i) > 1) { q.jette(); this.sc.delete(j); } else if (j !== i && j !== vois) q.o.visible = false; }
    const u = .5 + .5 * e, w = .5 + .5 * f; const k = i > 0 ? L(.0, 1, u) : L(0, 1, (t - r.T0) / 2.5), kb = Math.min(k, i < this.S.length - 1 ? L(0, 1, w) : 1); const amb = this.lum(r.s); let A = amb;
    const kmix = Math.min(i > 0 ? u : 1, i < this.S.length - 1 ? w : 1); const T12 = Math.floor(tt * 12) / 12;
    const tq = Math.floor(tl * 15) / 15; // les personnages sont dessinés image par image
    cur.o.visible = true; cur.joue(tl, T12, kb, kb);
    if (vois !== null) { const q = this.scene(vois, true), rv = this.S[vois]; q.o.visible = true; q.joue(t - rv.a, T12, 1 - kb, 1 - kb); A = this.melL(amb, this.lum(rv.s), 1 - kmix); }
    this.pose(A, kmix, vois === null ? null : this.S[vois].s, r.s);
    // préparer la suite
    const n0 = performance.now(); for (const j of [i + 1, i - 1]) { const q = this.scene(j); while (q && !q.pret && performance.now() - n0 < ms) q.g.next(); }
    // caméra
    const cz = (rr, tl) => { const s = rr.s, c = s.cam || {}, a = L(-1.6, 1.4, tl) * (1 - L(s.dur || 9, (s.dur || 9) + 1.8, tl)), an = this.scene(rr.i, true).A.moi, xm = an.ou(tl), sens = rr.i % 2 ? 1 : -1; const g = (n, d0, d1) => mixn(s.int ? (c[n + '0'] ?? (n === 'd' ? 8.6 : d0)) : (c[n + '0'] ?? d0), c[n] ?? d1, a); const mont = s.moi.mont ? 1 : 0; const act = s.dur || 9, q = Math.max(0, Math.min(1, tl / act)); return { x: mixn(rr.X + xm.x + .9, rr.X + (c.x ?? (s.marque?.[0] || 0) + .6), a), z: mixn(0, c.z ?? 0, a), d: g('d', 12.5 + mont * 2.5, s.int ? 6.6 : 8.4) * (1 - .07 * q), h: g('h', 2.0 + mont * .3, s.int ? 1.75 : 1.8), y: g('y', s.int ? 1.35 : 1.75 + mont * .45, 1.3), a: g('a', .10 * sens, .20 * sens) + sens * .07 * (q - .5), f: g('f', 30, 30) }; };
    let c = cz(r, tl); if (vois !== null) { const d = cz(this.S[vois], t - this.S[vois].a), q = L(0, 1, 1 - kmix); for (const n in c) c[n] = mixn(c[n], d[n], q); }
    if (this.portrait) { c.d *= 1.2; c.f = 40; c.y -= .55; c.h -= .1; }
    const K = this.m.cam; K.fov = c.f; const fl = Math.sin(tt * .21) * .06; K.position.set(c.x + Math.sin(c.a) * c.d + fl, c.h + Math.sin(tt * .17) * .03, c.z + Math.cos(c.a) * c.d); K.lookAt(c.x, c.y, c.z); K.updateProjectionMatrix(); K.updateMatrixWorld();
    this.m.dessine(tt, V(c.x, 0, c.z)); return { i, tl, r, kmix, vois };
  }
  lum(s) { const a = { ...AMBIANCES.jour, ...AMBIANCES[s.lum || 'jour'], ...(s.L || {}) }; const c = n => P.col(a[n]); return { papier: c('papier'), ciel: c('ciel'), jour: a.jour, ombre: a.ombre, soleil: a.soleil, brume: a.brume, vent: [a.vent ?? 1], sat: [s.sat] }; }
  melL(a, b, k) { const o = {}; for (const n in a) o[n] = a[n].map((v, i) => mixn(v, b[n][i], k)); return o; }
  pose(A, k, sv, s) { commun.papier.value.setRGB(...A.papier); this.m.mFond.uniforms.ciel.value.setRGB(...A.ciel); commun.jour.value.setRGB(...A.jour); commun.ombreC.value.setRGB(...A.ombre); commun.soleil.value.set(...A.soleil).normalize(); commun.brume.value.set(A.brume[0], A.brume[1], 1); commun.vent.value = A.vent[0]; commun.sat.value = A.sat[0]; for (const n in this.p) { const q = this.p[n], f = (s.air?.includes(n) ? k : 0) + (sv?.air?.includes(n) ? 1 - k : 0); q.m.visible = f > .01; q.u.force.value = f; q.u.centre.value.copy(this.m.cam.position).add(V(0, 3 - this.m.cam.position.y, -11)); } }
  // qualité selon la machine
allege(k) { this.o.hq = k; for (const q of this.sc.values()) if (q.pret) q.allege(k); }
  pret(t) { const i = this.ou(t), r = this.S[i], q = this.sc.get(i), D = 1.25; if (!q?.pret) return false; const v = t - r.T0 < D && i > 0 ? i - 1 : r.fin - t < D && i < this.S.length - 1 ? i + 1 : i; return !!this.sc.get(v)?.pret; }
  // construire peu à peu les scènes autour d'un moment ; vrai quand tout ce qu'il faut est là
  prepare(t, ms) { const i = this.ou(t), n0 = performance.now(); for (const j of [i, i + 1, i - 1]) { const q = this.scene(j); while (q && !q.pret && performance.now() - n0 < ms) q.g.next(); } for (const [j, q] of this.sc) if (Math.abs(j - i) > 1) { q.jette(); this.sc.delete(j); } return this.pret(t); }
}
export { SCENES };
