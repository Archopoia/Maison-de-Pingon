// Le dernier plan : derrière les vivants, tous les autres, rang après rang ; puis le lac, les montagnes et les lieux traversés.
import { T, matiere, traits, hasard, commun } from './moteur.js';
import { Decor } from './decors.js';
import { pingon, cusy, galere } from './scenes.js';
import { GENS, LIENS, COUPLES } from './plan.js';
const PI = Math.PI, borne = (x, a, b) => Math.min(b, Math.max(a, x)), L = (a, b, x) => { const t = borne((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, sin = Math.sin;
export const DUREE = 43, FOND = Math.max(...GENS.map(g => g[1]));
// ---- la caméra : elle recule de génération en génération, puis s'élève. t : secondes ; z : ce qu'elle regarde
const VUES = [[0, .6, 1.6, 8.75, 2.1, 30, 0], [4.5, 1.6, 1.3, 14.5, 6.0, 30, 0], [13, 25, .9, 20, 9.6, 31, -.6], [25, 62, .8, 25, 13.5, 32, -1], [36, 9, 7.5, 97, 41, 41, -.5], [43, 9, 8.5, 102, 42, 41, -.5]];
export function vue(t) { // courbe souple par toutes les vues, sans dépasser
  t = borne(t, 0, DUREE); let i = 0; while (i < VUES.length - 2 && t >= VUES[i + 1][0]) i++; const A = VUES[i], B = VUES[i + 1], h = B[0] - A[0], u = (t - A[0]) / h, u2 = u * u, u3 = u2 * u;
  const p = (k, j) => { if (k === 0 || k === VUES.length - 1) return 0; const a = VUES[k - 1], b = VUES[k], c = VUES[k + 1], d0 = (b[j] - a[j]) / (b[0] - a[0]), d1 = (c[j] - b[j]) / (c[0] - b[0]); return d0 * d1 <= 0 ? 0 : 2 * d0 * d1 / (d0 + d1); };
  return [1, 2, 3, 4, 5, 6].map(j => A[j] * (2 * u3 - 3 * u2 + 1) + p(i, j) * h * (u3 - 2 * u2 + u) + B[j] * (3 * u2 - 2 * u3) + p(i + 1, j) * h * (u3 - u2));
}
// l'année du rang que l'on regarde
const RANGS = [...new Set(GENS.map(g => g[1]))].sort((a, b) => a - b).map(z => { const l = GENS.filter(g => g[1] === z).map(g => g[2]); return [z, Math.min(2026, l.reduce((a, b) => a + b, 0) / l.length + 32)]; });
export function annee(t) { if (t > 25) { const a = annee(25); return Math.round(a + (107 - a) * L(25, 29.5, t)); } const z = vue(t)[0] + 1.5; if (t < 1.5 || z < RANGS[0][0]) return 2026; let i = 0; while (i < RANGS.length - 2 && z > RANGS[i + 1][0]) i++; const [a, b] = [RANGS[i], RANGS[i + 1]], u = borne((z - a[0]) / (b[0] - a[0]), 0, 1); return Math.round(a[1] + (b[1] - a[1]) * u); }
export const TEXTES = [[2.2, 9, ['Derrière eux se tiennent tous les autres.', 'Behind them stand all the others.']], [10.5, 17.5, ['Trait plein : un acte le dit. Pointillé : la maison s’en souvient.', 'Solid line: a deed says so. Dotted line: the house remembers.']], [19, 26, ['Rang après rang, le même nom.', 'Row after row, the same name.']], [31, 99, ['Et voici le monde qu’ils ont traversé.', 'And here is the world they crossed.']]];
export const TITRE = { t: 30, a: ['à 2026', 'to 2026'], l: ['Autour du lac d’Annecy', 'Around Lake Annecy'] };
// ---- les traits de parenté : une largeur de crayon constante à l'écran, sur le sol, derrière les personnes
const LV = `precision highp float;in vec3 position;in vec3 iA;in vec3 iB;in vec4 iC;in vec2 iT;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform vec2 ecran;uniform float pas,front;out vec4 vC;out float vL;out float vY;out float vZ;flat out float vP;
void main(){vec4 a=viewMatrix*modelMatrix*vec4(iA,1.),b=viewMatrix*modelMatrix*vec4(iB,1.);gl_Position=vec4(9.);vC=vec4(0.);vL=vY=vZ=0.;vP=0.;if(a.z>-.6||b.z>-.6)return;vec4 p=projectionMatrix*a,q=projectionMatrix*b;vec2 u=p.xy/p.w*ecran*.5,v=q.xy/q.w*ecran*.5;vec2 d=v-u;float l=max(length(d),.001);d/=l;vec2 n=vec2(-d.y,d.x);float k=position.x+.5;float w=abs(iC.a)*pas;vec2 c=mix(u,v,k)+n*position.y*w+d*(k-.5)*.8*pas;vZ=-a.z;vL=mix(iT.x,iT.y,k);vY=position.y;vP=iC.a<0.?.5*exp2(max(0.,floor(log2(vZ/15.)))):0.;float z=mix(iA.z,iB.z,k);vC=vec4(iC.rgb,smoothstep(0.,2.5,front-z));gl_Position=vec4(c/ecran*2.,0.,1.);}`;
const LF = `precision highp float;in vec4 vC;in float vL,vY,vZ;flat in float vP;out vec4 o;uniform sampler2D geoT,grainT;uniform vec2 ecran;uniform float pas,vie,front;void main(){vec4 g=textureLod(geoT,gl_FragCoord.xy/ecran,0.);if(g.w>0.&&g.w<vZ*.995-.35)discard;float a=vC.a*vie*smoothstep(1.,.35,abs(vY));if(vP>.1)a*=smoothstep(.20,.27,abs(fract(vL/vP)-.5));float n=texture(grainT,gl_FragCoord.xy/(256.*pas)).r;a*=smoothstep(.0,.75,n+a*.55);if(a<.02)discard;o=vec4(vC.rgb,a*.92);}`;
const NV = `precision highp float;in vec3 position;in vec3 iP;in vec2 iU;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform vec2 ecran,cel;uniform float echelle,pas,front;out vec2 vU;out float vA;
void main(){vec4 v=viewMatrix*modelMatrix*vec4(iP,1.);float z=-v.z;gl_Position=vec4(9.);vA=0.;vU=vec2(0.);if(z<1.)return;float h=.62*echelle/z;vA=smoothstep(17.*pas,30.*pas,h)*smoothstep(0.,2.,front-iP.z);if(vA<.01)return;vec4 q=projectionMatrix*v;vA*=smoothstep(-.90,-.60,q.y/q.w);vec2 a=q.xy/q.w+vec2(position.x*2.*h,-(position.y*.5+.5)*h)*2./ecran;vU=iU+vec2(position.x+.5,.5-position.y*.5)*cel;gl_Position=vec4(a,0.,1.);}`;
const NF = `precision highp float;in vec2 vU;in float vA;out vec4 o;uniform sampler2D noms;uniform float vie;void main(){float a=texture(noms,vU).a*vA*vie;vec4 c=texture(noms,vU);if(a<.01)discard;o=vec4(c.rgb/max(c.a,.001),a);}`;
const Q = new Float32Array([-.5, -1, 0, .5, -1, 0, .5, 1, 0, -.5, 1, 0]);
const instances = (at, n, vs, fs, u, ordre) => { const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(Q, 3)); g.setIndex([0, 1, 2, 0, 2, 3]); for (const k in at) g.setAttribute(k, new T.InstancedBufferAttribute(new Float32Array(at[k][0]), at[k][1])); g.instanceCount = n; const m = new T.Mesh(g, new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: vs, fragmentShader: fs, uniforms: u, transparent: true, depthTest: false, depthWrite: false, side: T.DoubleSide })); m.frustumCulled = false; m.layers.set(1); m.renderOrder = ordre; return m; };
// ---- les lieux, chacun sur sa rive : le lac au milieu, l'est à gauche, l'ouest à droite, le sud au fond
function lieux(d) {
  const { R } = d, terre = (x, z, a, b, h, c = 'pre') => { const n = 26, m = 5, P = [], F = []; for (let j = 0; j <= m; j++) for (let i = 0; i < n; i++) { const q = j / m, r = Math.cos(q * PI / 2) * (1 + .10 * sin(i * 1.9) + .07 * sin(i * 3.7 + x)), t = i / n * 2 * PI; P.push([x + Math.cos(t) * a * r, -1 + (h + 1) * sin(q * PI / 2) ** .8, z + sin(t) * b * r]); } for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const k = (i + 1) % n; F.push([j * n + i, (j + 1) * n + i, (j + 1) * n + k], [j * n + i, (j + 1) * n + k, j * n + k]); } d.tri(P, F, d.c0(c), d.tr(z, .9)); };
  const bourg = (x, z, y, n, cm, ct, l = 16, p = 9) => { for (let i = 0; i < n; i++) { const a = (i + .5) / n - .5; d.maison(x + a * l + (R() - .5), z + (i % 3 - 1) * p * .33 + R(), l / n * 1.7, 4.5, 3.4 + R() * 3, 2.4, cm, ct, { y, nb: 2, niv: 1, porte: -1, ry: (R() - .5) * .3 }); } };
  const eglise = (x, z, y, c, ct, h = 13, w = 6) => { d.maison(x, z, w, 13, h * .5, 3.6, c, ct, { y, pignon: 1, nb: 1, niv: 1 }); d.tourC(x + w * .5 + 1, z + 3, 3.4, h, c, { y, toit: h * .45, ct }); };
  // l'est : la Savoie, le Valais, le Piémont
  terre(-47, -2, 21, 15, 3.4); cusy(d, -47, -4, 3); // Cusy
  terre(-84, -22, 26, 17, 5); d.boite(-86, 4, -25, 20, 10, 9, 'pierre'); d.toit(-86, 14, -25, 20, 9, 5, 'ardoise', { croupe: 1 }); d.rangee(-86, 8, -20.4, 18, 6, 1.4, 2.4); d.tourC(-74, -23, 6, 17, 'pierre', { y: 4, toit: 6, ct: 'ardoise' }); d.tourR(-98, -21, 3.4, 15, 'pierre', { y: 4, cone: 7 }); bourg(-85, -12, 3.4, 7, 'chaux', 'ardoise', 24, 5); // Chambéry
  terre(-78, 26, 11, 8, 11); eglise(-79, 25, 10, 'pierre', 'ardoise', 10, 5); terre(-97, 20, 11, 8, 15); d.mur(-104, 24, -91, 24, 3, 'pierre', { y: 14, cren: 1 }); d.tourC(-98, 19, 5, 9, 'pierre', { y: 14, cren: 1 }); // Sion
  terre(-60, -62, 20, 9, 2.2); [[-72, 15], [-68, 22], [-63, 12], [-58, 26], [-53, 17], [-48, 21]].forEach(([x, h]) => d.tourC(x, -63 + R() * 3, 3, h * .68, 'brique', { y: 2, cren: 1 })); bourg(-60, -57, 2, 7, 'brique', 'tuile', 24, 4); // Chieri, Pavie, Turin
  terre(-100, -78, 15, 9, 2); d.tourC(-104, -78, 3.4, 27, 'brique', { y: 2, cren: 1 }); d.tourC(-98, -77, 3.6, 16, 'brique', { y: 2, cren: 1 }); d.arcade(-100, 2, -72, 18, 6, 4.5, 'ocre', { ep: 1 }); d.boite(-100, 6.5, -74, 18, 4, 4, 'ocre'); d.toit(-100, 10.5, -74, 18, 4, 1.8, 'tuile'); // Bologne
  // le sud : la Provence, et la mer de Rhodes et de Malte
  terre(-3, -112, 36, 13, 2.6, 'sable'); d.mur(-32, -101, 26, -101, 5, 'miel', { y: 2, cren: 1 }); for (const x of [-32, -18, -5, 9, 26]) d.tourR(x, -101, 2.4, 9, 'miel', { y: 2 }); bourg(-4, -109, 3, 12, 'miel', 'tuile', 50, 6); d.tourC(4, -113, 5, 17, 'miel', { y: 3 }); d.cyl(4, 20, -113, 2.2, 6, 'miel', { n: 8 }); d.cone(4, 26, -113, 2.4, 5, 'miel', { evase: false }); for (let i = 0; i < 9; i++) d.arbre('cypres', -36 + i * 8 + R() * 3, -98 + R() * 2, 7 + R() * 3, undefined, { y: 1.4 }); // Aix
  terre(48, -98, 15, 7, 2.2, 'sable'); d.mur(37, -93, 59, -93, 5, 'miel', { y: 1.6, cren: 1 }); d.tourC(48, -96, 6, 12, 'miel', { y: 1.6, cren: 1 }); for (const x of [38, 58]) d.tourR(x, -93, 2.4, 8, 'miel', { y: 1.6 }); [[41, 0], [53, 1]].forEach(([x]) => { d.cyl(x, 1.6, -99, 1.9, 8, 'blanc', { n: 12 }); d.cone(x, 9.6, -99, 2.3, 3, 'chaume', { evase: false }); for (let k = 0; k < 4; k++) { const a = k * PI / 2 + .5; d.tronc([x, 9.6, -96.8], [x + Math.cos(a) * 5, 9.6 + sin(a) * 5, -96.6], .12, .1, 'bois'); } }); // Rhodes
  // l'ouest et le nord : Lyon, le Rouergue, la Comté, la Lorraine, Paris, Prague
  terre(52, 0, 21, 15, 4.6); pingon(d, 52, -3, { y: 4 }); // le château de Pingon
  terre(88, -26, 27, 17, 4); terre(98, -36, 15, 9, 15); eglise(98, -36, 14, 'blanc', 'ardoise', 13, 6); bourg(84, -20, 3.6, 10, 'ocre', 'tuile', 36, 7); d.pont(76, -9, 30, 5, 4.4, 'pierre', { y: -1, larg: 3.4 }); // Lyon
  terre(66, -60, 19, 9, 3.4); d.maison(66, -62, 8, 14, 9, 4, 'gris', 'ardoise', { y: 3, pignon: 1, nb: 1 }); for (const x of [60.4, 71.6]) d.tourC(x, -58, 3.6, 15, 'gris', { y: 3, toit: 6, ct: 'ardoise' }); bourg(66, -53, 2.4, 6, 'gris', 'ardoise', 22, 3); // Conques
  terre(100, -78, 19, 10, 3); d.boite(100, 2.5, -80, 9, 12, 15, 'gris'); d.toit(100, 14.5, -80, 15, 9, 6, 'ardoise', { ry: PI / 2 }); for (const x of [96, 104]) d.tourC(x, -72, 4.4, 20, 'gris', { y: 2.5 }); d.cone(100, 20, -82, 1, 14, 'ardoise', { evase: false }); // Paris, Metz
  terre(94, 21, 19, 12, 3.2); d.pont(78, 30, 30, 5, 4.6, 'gris', { y: -1, larg: 3.4 }); eglise(90, 17, 3, 'gris', 'ardoise', 17, 7); d.tourC(103, 19, 5, 17, 'gris', { y: 3, toit: 9, ct: 'ardoise' }); bourg(94, 25, 2.6, 7, 'chaux', 'tuile', 24, 4); // Dole, Prague
  // le nord, près de nous : Aranc à droite, la cour du château d'Annecy à gauche
  for (const [x, z, w, p] of [[36, 24, 8, 0], [45, 20, 9, 1], [54, 25, 8, 0], [42, 32, 9, 0], [55, 35, 8, 1]]) d.maison(x, z, w, 7, 3.6, 4, 'chaux', 'tuile', { pignon: p, chem: 1, nb: 2, niv: 1 }); eglise(34, 35, 0, 'pierre', 'tuile', 10, 5);
  d.boite(-46, -1, 20, 13, 10, 8, 'pierre'); d.toit(-46, 9, 20, 13, 8, 4.5, 'tuile', { croupe: 1 }); d.rangee(-46, 5, 24.1, 12, 5, 1.1, 1.8); d.tourC(-37, 21, 5, 13, 'pierre', { toit: 4.4, ct: 'tuile' }); d.tourC(-55, 22, 4.8, 11.5, 'pierre', { toit: 4.4, ct: 'tuile' }); bourg(-45, 31, 0, 7, 'chaux', 'tuile', 26, 5); // Annecy
  { const x0 = -31, z0 = 44, B = (a, b) => d.tronc(a, b, .09, .09, '#d2603c'); for (let i = 0; i < 9; i++) for (const s of [-.6, .6]) { B([x0 + s, i * 1.5, z0], [x0 + s, i * 1.5 + 1.5, z0]); B([x0 - s, i * 1.5, z0], [x0 + s, i * 1.5 + 1.5, z0]); } B([x0 - 4, 13.5, z0], [x0 + 11, 13.5, z0]); B([x0, 15.5, z0], [x0 + 11, 13.5, z0]); B([x0, 13.5, z0], [x0, 15.5, z0]); B([x0, 15.5, z0], [x0 - 4, 13.5, z0]); d.boite(x0 - 3.6, 12.2, z0, 1.2, 1.3, 1, 'gris'); d.tronc([x0 + 9, 13.5, z0], [x0 + 9, 7, z0], .04, .04, 'sombre'); } // les grues
  // les ouvrages de Pierre-Joseph : barrages, ponts et grues, dans les vallées de Savoie, autour d'Annecy
  const barrage = (x, z, w, h, ry = 0, p = 2.6) => { // barrage-poids : mur de béton trapézoïdal, retenue en amont, contreforts en aval
    const c = Math.cos(ry), s_ = Math.sin(ry), P_ = (a, b, yy) => [x + a * c + b * s_, yy, z - a * s_ + b * c];
    const A = p / 2, B = -p / 2, C = -p / 2 - h * .55, y0 = -1.5;
    const sec = [[A, y0], [A, h], [B, h], [C, y0]];
    const V = []; for (const a of [-w / 2, w / 2]) for (const [b, yy] of sec) V.push(P_(a, b, yy));
    const F = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]];
    d.tri(V, F, d.c0('#cfccc4'), d.tr(z, .9));
    d.boite(...(() => { const q = P_(0, (A + B) / 2, h); return [q[0], q[1], q[2], w + .4, .35, p + .5, '#dcd9d1', { ry }]; })());
    for (let k = -2; k <= 2; k++) { const q = P_(k * w / 6, C + .3, 0); d.boite(q[0], y0, q[2], .7, h - .3 + 1.5, 1.2, '#c2bfb7', { ry }); }
    const u0 = P_(0, A + .3, 0), u1 = P_(0, A + 9, 0);
    d.eau(Math.min(u0[0], u1[0]) - w * .46, Math.max(u0[0], u1[0]) + w * .46, Math.min(u0[2], u1[2]), Math.max(u0[2], u1[2]), h - .6, '#6f9fc4', { k: 1 });
  };
  const grue = (x0, z0, H = 12, L = 13, ry = 0) => { const B = (a, b) => d.tronc(a, b, .11, .11, '#d2603c'), c = Math.cos(ry), s_ = Math.sin(ry), R_ = (a, b, yy) => [x0 + a * c + b * s_, yy, z0 - a * s_ + b * c];
    for (let i = 0; i < Math.round(H / 1.5); i++) { for (const a of [-.6, .6]) for (const b of [-.6, .6]) B(R_(a, b, i * 1.5), R_(a, b, i * 1.5 + 1.5)); for (const b of [-.6, .6]) B(R_(-.6, b, i * 1.5), R_(.6, b, i * 1.5 + 1.5)); for (const a of [-.6, .6]) B(R_(a, -.6, i * 1.5), R_(a, .6, i * 1.5 + 1.5)); }
    B(R_(0, 0, H), R_(L, 0, H)); B(R_(0, 0, H + 2), R_(L, 0, H)); B(R_(0, 0, H), R_(0, 0, H + 2)); B(R_(0, 0, H + 2), R_(-4, 0, H)); B(R_(-4, 0, H), R_(0, 0, H));
    const q = R_(-3.6, 0, H - 1.3); d.boite(q[0], q[1], q[2], 1.2, 1.3, 1, 'gris'); d.tronc(R_(L * .72, 0, H), R_(L * .72, 0, H - 5.5), .04, .04, 'sombre'); };
  barrage(-19, 40, 16, 8, .15); grue(-11, 47, 13, 12, .2); // un barrage et sa grue, à gauche, devant Annecy
  barrage(18, 46, 14, 7, -.2); // un second barrage, à droite, vers Aranc
  d.pont(-16, 27, 18, 4, 4.4, 'pierre', { y: -1, larg: 3.4, ry: PI / 2 + .2 }); // un pont de pierre sur la rivière, à gauche
  d.pont(15, 29, 16, 3, 4, 'gris', { y: -1, larg: 3.2, ry: PI / 2 - .25 }); // un pont moderne, à droite
  grue(22, 37, 11, 10, -.3);
  for (const [x, z] of [[-30, 0], [28, 5], [30, 15], [-29, 9], [-38, 40], [30, 52], [44, 46], [-44, 48], [62, 60], [-62, 54], [70, 42], [-70, 44], [30, -3]]) d.arbre('rond', x, z, 6 + R() * 3, undefined, { y: 0 }); for (const x of [-25, 25]) d.arbre('peuplier', x, 1, 10, undefined, { y: 0 });
}
const bateau = d => { const n = 15; for (let i = 0; i < n; i++) { const u = (i + .5) / n * 2 - 1, w = 1.3 * Math.sqrt(Math.max(.03, 1 - Math.abs(u) ** 5)); d.boite(-11 + (i + .5) * 22 / n, -.2 + Math.abs(u) ** 5 * .5, 0, 22 / n + .04, 1.1, w * 2, 'bois'); } d.cyl(-1, .8, 0, .3, 5.8, 'sombre', { r2: .26 }); d.boite(-1, .9, 0, 2.6, 1, 1.4, 'brique'); d.cyl(-6, .2, 1.7, 1.7, .5, 'bois', { n: 10 }); for (let i = 0; i < 9; i++) d.touffe(-1.6 - i * 1.3, 6.8 + i * .4 + sin(i * 2) * .2, 0, .5 + i * .13, i < 3 ? '#8d8a94' : '#d5d3da', { k: .7, v: .5 }); };
// ---- lecture de la foule
let F = null, att = null;
export function chargeFoule(url) {
  return att ||= (async () => {
    const r = await fetch(url); if (!r.ok) throw new Error(url); const b = await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), n = new DataView(b).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))); let o = 4 + n + (4 - (4 + n) % 4) % 4;
    const P = new Float32Array(J.n * 3); for (let j = 0; j < 3; j++) { const q = new Int16Array(b, o, J.n); o += J.n * 2; let a = 0; for (let i = 0; i < J.n; i++) { a = (a + q[i]) << 16 >> 16; P[i * 3 + j] = a / 1000; } } const C = new Uint16Array(b, o, J.n); o += J.n * 2; const d = new Int16Array(b, o, J.i), I = new Uint32Array(J.i); let k = 0; for (let i = 0; i < J.i; i++) { k = (k + d[i]) & 65535; I[i] = k; } F = { ...J, P, C, I };
  })().catch(e => { console.warn(e); F = { vide: 1 }; });
}
export class Monde {
  constructor(o, m) { this.po = o; this.m = m; this.o = new T.Group(); this.o.visible = false; this.pret = false; this.C = []; this.dv = []; this.g = this.batir(); }
  *batir() {
    const o = this.po; { const d = new Decor(91); d.dc = 122; lieux(d); yield; this.o.add(d.fini(o, 120000)); this.lx = d; yield; }
    { const d = new Decor(90); d.dc = 45; d.sol({ x0: -120, x1: 120, z0: 8.2, z1: 134, c: '#b3c98c', chemin: null, relief: (x, z) => -.03 + sin(x * .4 + z) * .03 * (z > 12 ? 1 : 0) }); d.eau(-160, 160, -150, -4.2, -.32, '#86b2cf', { k: 1 }); yield; this.o.add(d.fini(o, 90000)); this.sl = d; yield; }
    this.mob = []; for (const [f, n, a] of [[bateau, 5000, (g, t) => g.position.set(-24 + (t * .7) % 60, -.5, -30)], [d => galere(d, 0, 0, 20), 4000, (g, t) => g.position.set(40 - (t * .5) % 40, -.6, -74)]]) { const d = new Decor(95 + this.mob.length); d.dc = 130; f(d); const g = new T.Group(); g.add(d.fini(o, n)); this.o.add(g); this.mob.push({ d, g, a }); yield; }
    while (!F) yield 'attend'; // la foule arrive par le réseau
    if (!F.vide) yield* this.foule(o); this.traits(); yield; this.noms(); this.allege(o.hq ?? 1); this.pret = true;
  }
  *foule(o) {
    const { P, C, I, corps, chev, pal } = F, R = hasard(17), ep = new Map(); for (const [a, b] of COUPLES) { ep.set(a, GENS[b][0]); ep.set(b, GENS[a][0]); }
    const U = GENS.map((g, i) => { const [x, z] = g, e = ep.get(i); return { x, z: z + (R() - .5) * .22, r: PI + (e !== undefined ? -Math.sign(e - x) * (.6 + R() * .6) : (R() - .5) * 2), s: .97 + R() * .06, c: corps[i] }; });
    const starts = []; { let a = 0; const suite = [...corps, ...chev.map(c => c.slice(1))]; for (const c of suite) { starts.push(a); a += c[2]; } } chev.forEach((c, k) => { const u = U[c[0]]; U.push({ x: u.x - 1.15, z: u.z + .1, r: PI + .12, s: 1, c: c.slice(1), k: corps.length + k }); }); U.forEach((u, i) => { u.k ??= i; });
    U.sort((a, b) => a.z - b.z); const N = 26; for (let q = 0; q < U.length; q += N) {
      const l = U.slice(q, q + N), nv = l.reduce((a, u) => a + u.c[1], 0), ni = l.reduce((a, u) => a + u.c[2], 0), p = new Float32Array(nv * 3), c = new Float32Array(nv * 4), s = new Float32Array(nv * 4), ix = new Uint32Array(ni); let v = 0, k = 0;
      for (const u of l) { const [v0, n, m] = u.c, a = Math.cos(u.r), b = Math.sin(u.r); for (let i = 0; i < n; i++) { const w = (v0 + i) * 3, x = P[w] * u.s, y = P[w + 1] * u.s, z = P[w + 2] * u.s, j = v + i, t = C[v0 + i], h = pal[t & 1023]; p[j * 3] = u.x + x * a + z * b; p[j * 3 + 1] = y; p[j * 3 + 2] = u.z - x * b + z * a; const peau = t >> 15; c[j * 4] = h[0] / 255; c[j * 4 + 1] = h[1] / 255; c[j * 4 + 2] = h[2] / 255; c[j * 4 + 3] = peau ? .4 : .5 + Math.min(.04, y * .022); s[j * 4] = peau ? .03 : .085; s[j * 4 + 1] = .0048; s[j * 4 + 2] = peau ? 1400 : 2600; } const i0 = starts[u.k]; for (let i = 0; i < m; i++) ix[k++] = I[i0 + i] + v; v += n; }
      const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('color', new T.BufferAttribute(c, 4)); g.setAttribute('trait', new T.BufferAttribute(s, 4)); g.setIndex(new T.BufferAttribute(ix, 1)); g.computeVertexNormals(); yield;
      const m = matiere(false, .62 + (q / N % 5) * .05), me = new T.Mesh(g, m), t = traits(g, { traitU: o.traitU }, 60000, 31 + q); t.matrixAutoUpdate = true; t.geometry.userData.n = t.geometry.instanceCount; this.o.add(me, t); g.computeBoundingSphere(); me.frustumCulled = true; this.C.push({ m, me, t, z: l[0].z, z1: l[l.length - 1].z }); yield;
    }
  }
  traits() {
    const A = [], B = [], K = [], D = [], lien = (p, c, l, dl = 1) => { let d = 0; for (let i = 0; i < p.length - 1; i++) { const a = p[i], b = p[i + 1], e = Math.hypot(b[0] - a[0], b[1] - a[1]); A.push(a[0], .04, a[1]); B.push(b[0], .04, b[1]); K.push(...c, l); D.push(d, d + e); d += e; } };
    const souple = (x0, z0, x1, z1) => { const n = 16, r = []; for (let i = 0; i <= n; i++) { const u = i / n, e = u * u * (3 - 2 * u); r.push([x0 + (x1 - x0) * e, z0 + (z1 - z0) * u]); } return r; };
    // la ligne qui mène aux vivants, plus appuyée
    const pere = new Map(); for (const [ps, c, t] of LIENS) if (t < 2 || !pere.has(c)) pere.set(c, [ps, t]); const fil = new Set(); { let v = GENS.map((g, i) => i).filter(i => GENS[i][1] < 4); while (v.length) { const w = []; for (const i of v) { const p = pere.get(i); if (!p) continue; fil.add(i); const h = p[0].find(k => !GENS[k][3]) ?? p[0][0]; if (!fil.has(h)) w.push(h); } v = w; } }
    for (const [ps, c, t] of LIENS) { const x = ps.reduce((a, i) => a + GENS[i][0], 0) / ps.length, z = GENS[ps[0]][1], g = GENS[c], f = fil.has(c), k = f ? [.16, .30, .60] : t === 2 ? [.72, .47, .16] : [.42, .37, .52]; lien(souple(x, z - (ps.length > 1 ? .05 : .3), g[0], g[1] + .28), k, (f ? 2.5 : 1.5) * (t ? -1 : 1)); }
    for (const [a, b] of COUPLES) { const p = GENS[a], q = GENS[b], x0 = Math.min(p[0], q[0]) + .26, x1 = Math.max(p[0], q[0]) - .26; for (const s of [-.05, .05]) lien([[x0, p[1] + s], [x1, p[1] + s]], [.62, .30, .34], 1.3); }
    // des derniers rangs jusqu'à ceux du bord du lac, sans dire qui est qui
    { const r = GENS.filter(g => g[1] < 4), k = [.16, .30, .60], a = Math.min(...r.map(g => g[0])), b = Math.max(...r.map(g => g[0])); lien([[a, 1.5], [b, 1.5]], k, 2.2); for (const g of r) lien([[g[0], g[1] - .3], [g[0], 1.5]], k, 2.2); lien(souple((a + b) / 2, 1.5, .3, -.6), k, 2.5); }
    const u = { ...this.m.traitU, vie: { value: 1 }, front: { value: 0 } }; this.li = instances({ iA: [A, 3], iB: [B, 3], iC: [K, 4], iT: [D, 2] }, D.length / 2, LV, LF, u, 6); this.o.add(this.li);
  }
  noms() {
    const l = GENS.map((g, i) => [g, i]).filter(([g]) => g[4]), CW = 200, CH = 100, nc = 10, nl = Math.ceil(l.length / nc), cv = document.createElement('canvas'); cv.width = CW * nc; cv.height = CH * nl; const c = cv.getContext('2d'); c.textAlign = 'center'; c.lineJoin = 'round'; const f = s => `italic 600 ${s}px "Source Serif 4", Georgia, serif`; const pos = [], uv = [], en = window.PingonLang?.lang === 'en';
    l.forEach(([g], i) => { const t = en && g[5] || g[4], lg = []; for (const w of t.replace(/-/g, '-\u200b').split(/[\s\u200b]+/)) { const p = lg[lg.length - 1]; if (p !== undefined && (p + w).length < 12) lg[lg.length - 1] = p + (p.endsWith('-') ? '' : ' ') + w; else lg.push(w); } const n = Math.min(3, lg.length); if (lg.length > 3) lg.splice(2, 9, lg.slice(2).join(' ')); const x = (i % nc + .5) * CW, y = Math.floor(i / nc) * CH; let s = 31; c.font = f(s); const m = Math.max(...lg.map(q => c.measureText(q).width)); if (m > CW - 12) { s *= (CW - 12) / m; c.font = f(s); } lg.slice(0, 3).forEach((q, k) => { c.strokeStyle = 'rgba(255,255,255,.95)'; c.lineWidth = 7; c.strokeText(q, x, y + 29 + k * 31); }); lg.slice(0, 3).forEach((q, k) => { c.fillStyle = '#453c55'; c.fillText(q, x, y + 29 + k * 31); }); pos.push(g[0], 0, g[1] + .18); uv.push((i % nc) / nc, 1 - Math.floor(i / nc) / nl - 1 / nl); });
    const t = new T.CanvasTexture(cv); t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = 4; t.premultiplyAlpha = true; this.tex = t; const u = { ...this.m.traitU, noms: { value: t }, cel: { value: new T.Vector2(1 / nc, 1 / nl) }, vie: { value: 1 }, front: { value: 0 } }; this.no = instances({ iP: [pos, 3], iU: [uv, 2] }, l.length, NV, NF, u, 7); this.o.add(this.no);
  }
  allege(k) { this.hq = k; for (const d of [this.lx, this.sl]) { const g = d?.tr2?.geometry; if (g) { g.userData.n ??= g.instanceCount; g.instanceCount = Math.ceil(g.userData.n * k); } } }
  // t : secondes depuis le début du recul ; cam : la caméra
  joue(t, tt, cam) {
    this.o.visible = t > .02; if (!this.o.visible) return; const v = L(.0, 3.5, t), w = L(23, 32, t); this.sl.vie(v); this.lx.vie(w); this.lx.o.visible = w > .01; for (const m of this.mob) { m.d.vie(w); m.g.visible = w > .01; m.a(m.g, tt); }
    if (!this.pret) return; const z = cam.position.z; this.li.material.uniforms.front.value = this.no.material.uniforms.front.value = L(.4, 2.5, t) * (z + 4) - 2; const pi = this.m.traitU.echelle.value || 1500;
    for (const c of this.C) { const d = Math.max(3, z - c.z1), k = L(0, 2.4, t); c.m.uniforms.encre.value = k; c.t.material.uniforms.vie.value = k; c.me.visible = c.z < z; c.t.visible = c.me.visible; const g = c.t.geometry; g.instanceCount = Math.ceil(g.userData.n * borne((26 / d) ** 1.5, .10, 1) * (this.hq || 1)); }
  }
  jette() { this.tex?.dispose(); this.o.traverse(m => { m.geometry?.dispose(); m.material?.dispose?.(); m.material?.ombre?.dispose(); }); this.o.removeFromParent(); }
}
