// La page du voyage : il avance seul ; la molette, le doigt ou les touches l'explorent dans les deux sens.
import { Voyage } from './voyage.js';
import { Genealogie } from './genealogie.js';
import { Carte } from './carte.js';
import { annee, TEXTES, TITRE } from './monde.js';
const en = window.PingonLang?.lang === 'en', L = en ? 1 : 0, $ = s => document.querySelector(s), corps = document.body;
const cv = $('#toile'), an = $('#an'), lieu = $('#lieu'), ligne = $('#ligne'), BASE = 'assets/voyage/', V = '?v=2';
const calme = matchMedia('(prefers-reduced-motion: reduce)').matches, borne = (a, b, x) => Math.min(b, Math.max(a, x));
const K = 90; // points de molette ou de doigt pour une seconde de voyage
let v, t = 0, but = 0, main = -1e4, dernier = 0, tt = 0, fini = false, vu = false;
// ---- musique : une pièce par époque, en fondu
const EP = [1200, 1345, 1580, 1690, 1850, 9999]; let muet = false, ouvert = false, arret = false, debutArret = 0, redessine = false; const M = []; const son = $('#son'), pause = $('#pause');
let suspendues = new Set(), figees = new Set();
try { muet = localStorage.getItem('pingon:voyage-son') === 'non'; } catch (e) { /* stockage refusé */ }
const piste = i => M[i] ||= Object.assign(new Audio(BASE + 'musique-' + i + '.m4a' + V), { loop: true, volume: 0, preload: 'auto', muted: muet });
function etat() { const l = muet || (!ouvert && !(arret && sonAttendu)); son.classList.toggle('muet', l); son.setAttribute('aria-pressed', String(!l)); const lib = l ? (en ? 'Turn the music on' : 'Mettre la musique') : (en ? 'Turn the music off' : 'Couper la musique'); son.setAttribute('aria-label', lib); son.title = lib; }
let sonAttendu = false;
function controler(a) { a.muted = muet; if (arret || muet || document.hidden) { if (arret && !muet) suspendues.add(a); a.pause(); } }
function jouer(a) { if (arret || muet || document.hidden) return Promise.resolve(); a.muted = false; return a.play().then(() => { controler(a); }); }
function chante() { if (muet || ouvert || arret) return; const a = piste(ep); a.muted = false; a.play().then(() => { ouvert = true; controler(a); etat(); }, () => { /* le navigateur attend un geste */ }); }
let ep = 0; function musique(n, dt, fort = 1) { ep = EP.findIndex(e => n < e); if (!ouvert || arret) return; const joue = !muet && !document.hidden; if (joue) piste(ep); M.forEach((a, i) => { if (!a) return; const c = joue && i === ep ? .62 * fort : 0, x = a.volume + borne(-dt / 2.4, dt / 2.4, c - a.volume); a.volume = borne(0, 1, x); if (c && a.paused) jouer(a).catch(() => {}); else if (!c && x < .004 && !a.paused) a.pause(); }); }
son.onclick = () => {
  if (!ouvert && !arret) { muet = false; chante(); }
  else if (!ouvert && arret) { if (sonAttendu) { sonAttendu = false; muet = true; } else { muet = false; sonAttendu = true; } }
  else muet = !muet;
  if (muet) { suspendues.clear(); sonAttendu = false; M.forEach(a => { if (a) { a.muted = true; a.volume = 0; a.pause(); } }); }
  else M.forEach(a => { if (a) a.muted = false; });
  try { localStorage.setItem('pingon:voyage-son', muet ? 'non' : 'oui'); } catch (e) { /* idem */ } etat();
};
for (const e of ['pointerup', 'keydown', 'touchend']) addEventListener(e, x => { if (!x.target.closest?.('#son,#pause,#maison')) chante(); }, { passive: true });
document.addEventListener('visibilitychange', () => { if (document.hidden) M.forEach(a => a?.pause()); });
// ---- pause : tout le voyage et ses fondus s'arrêtent sur place
function figer() { for (const a of document.getAnimations?.() || []) { const el = a.effect?.target; if (el instanceof Element && el.closest('main') && (a.playState === 'running' || (a.pending && a.playState !== 'paused'))) { a.pause(); figees.add(a); } } }
pause.onclick = () => {
  if (parti || simple()) return;
  arret = !arret;
  if (arret) {
    debutArret = performance.now(); suspendues = new Set(M.filter(a => a && !a.paused)); M.forEach(a => a?.pause()); corps.classList.add('en-pause'); figer();
  } else {
    const n = performance.now(); if (main > -1e4) main += n - debutArret; dernier = n; corps.classList.remove('en-pause');
    for (const a of figees) if (a.playState === 'paused') a.play(); figees.clear();
    if (!muet && !document.hidden) { if (ouvert) { for (const a of suspendues) jouer(a).catch(() => {}); if (!suspendues.size && !corps.classList.contains('fini') && M.some(Boolean)) jouer(piste(ep)).catch(() => {}); } else chante(); }
    suspendues.clear(); sonAttendu = false; etat(); if (hashDiffere) { hashDiffere = false; window.dispatchEvent(new HashChangeEvent('hashchange')); }
  }
  const lib = arret ? (en ? 'Resume the journey' : 'Reprendre le voyage') : (en ? 'Pause the journey' : 'Mettre le voyage en pause');
  pause.classList.toggle('reprendre', arret); pause.setAttribute('aria-label', lib); pause.title = lib;
};
let hashDiffere = false;
// ---- plein écran
// ---- plein écran
const grand = $('#grand'); if (!document.documentElement.requestFullscreen) grand.hidden = true; grand.onclick = () => document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen().catch(() => {});
document.addEventListener('fullscreenchange', () => { const f = !!document.fullscreenElement; grand.classList.toggle('ouvert', f); grand.setAttribute('aria-label', f ? (en ? 'Exit full screen' : 'Quitter le plein écran') : (en ? 'Full screen' : 'Plein écran')); });
// ---- l'année et la ligne : l'année toujours seule en tête, à la même place ; le jour, le mois ou « vers » à sa droite
const jourE = $('#jour'); let jT = '';
const reste = (a, n) => a.replace(new RegExp('\\s*\\b' + n + '\\b'), '').trim();
function date(n, j = '') { n = String(n); if (n !== aT) an.textContent = aT = n; if (j && j !== jT) jourE.textContent = jT = j; jourE.classList.toggle('la', !!j); if (!j) jT = ''; }
let aT = '', lT = null, fondu = 0;
function ecris(t) {
  const tf = t - v.recul; corps.classList.toggle('recul', tf > 1); if (tf > 1) return ecrisFin(tf);
  const i = v.ou(t), r = v.S[i], s = r.s, tl = t - r.a, d = r.b - r.a; let a = '', p = '', n = r.annee;
  if (tl < -1.1 && i > 0) { const q = v.S[i - 1], x0 = q.b + .7, x1 = r.a - 1.1, u = borne(0, 1, (t - x0) / (x1 - x0)), e = u * u * (3 - 2 * u); n = Math.round(q.annee + (n - q.annee) * e); }
  else if (tl > d + .7 && i < v.S.length - 1) { const q = v.S[i + 1], x0 = r.b + .7, x1 = q.a - 1.1, u = borne(0, 1, (t - x0) / (x1 - x0)), e = u * u * (3 - 2 * u); n = Math.round(r.annee + (q.annee - r.annee) * e); }
  else { a = reste(s.a[L], n); p = s.l[L]; }
  date(n, a); if (lieu.textContent !== p && p) lieu.textContent = p; lieu.classList.toggle('la', !!p);
  const D = -2.0, F = d + 1.6, m = s.t.length, k = Math.floor((tl - D) / (F - D) * m), u = ((tl - D) / (F - D) * m) % 1, seg = (F - D) / m, ici = k >= 0 && (k < m || i === v.S.length - 1) ? s.t[Math.min(k, m - 1)][L] : ''; const bout = i === v.S.length - 1 && k >= m - 1; const la = ici && (bout || (u * seg > .12 && (1 - u) * seg > .45));
  if (ici && ici !== lT) { ligne.textContent = lT = ici; } ligne.classList.toggle('la', !!la); return n;
}
// ---- le dernier recul : l'année remonte de rang en rang, puis tout le chemin d'un coup
function ecrisFin(tf) {
  const loin = tf > TITRE.t, p = loin ? TITRE.l[L] : ''; date(annee(tf), loin ? TITRE.a[L] : ''); if (p && lieu.textContent !== p) lieu.textContent = p; lieu.classList.toggle('la', !!p);
  const x = TEXTES.find(q => tf >= q[0] && tf < q[1]); if (x && x[2][L] !== lT) ligne.textContent = lT = x[2][L]; ligne.classList.toggle('la', !!x); return 2026;
}
// ---- l'arbre des proches : il descend pendant la marche d'un moment à l'autre
const arbre = new Genealogie($('#arbre')); let carte = null;
function descend(t) {
  const i = v.ou(t), r = v.S[i], id = k => v.S[k].s.id, cran = Math.floor(tt * 5); let j = i, k = i, u = 0;
  const pas = (a, b) => borne(0, 1, (t - (v.S[a].b + .2)) / Math.max(.5, v.S[b].a - .9 - (v.S[a].b + .2)));
  if (t < r.a && i > 0) { j = i - 1; u = pas(j, i); } else if (t > r.b && i < v.S.length - 1) { k = i + 1; u = pas(i, k); }
  if (u >= 1) { j = k; u = 0; } arbre.dessine(id(j), id(k), u, cran); carte?.dessine(j, k, u, borne(0, 1, (t - r.a) / Math.max(1, r.b - r.a)), Math.floor(tt * 2.5));
}
// ---- la fin : le monde entier s'efface dans le blanc, puis l'histoire s'ouvre
let bout = 0, parti = false, quitte = false;
const blancVers = () => { try { sessionStorage.setItem('pingon:fondu', '1'); } catch (e) { /* stockage refusé */ } location.href = $('#maison').href; };
// « Aller sur le site » : la même sortie par le blanc, plus courte, à tout moment
$('#maison').addEventListener('click', e => { if (e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return; e.preventDefault(); if (parti) return; parti = quitte = true; for (const a of figees) if (a.effect?.target?.id === 'fin') { a.play(); figees.delete(a); } const voileFin = $('#fin');
  if (voileFin && voileFin.style.opacity !== '') {
    const actuel = getComputedStyle(voileFin).opacity;
    voileFin.style.opacity = actuel;
    voileFin.style.transition = 'none';
    void voileFin.offsetWidth;
    voileFin.style.transition = 'opacity .9s ease';
    voileFin.style.opacity = '1';
  }
  corps.classList.add('quitte'); setTimeout(blancVers, calme ? 50 : 950); });
function fin(dt) {
  if (parti) return 1;
  const la = !doigt && tire === null && t > v.duree - .4 && but > v.duree - .4;
  if (!arret && !document.hidden) bout = la ? bout + dt : 0;
  corps.classList.toggle('fini', bout > 1.6);
  const f = calme ? (bout > 1.6 ? 1 : 0) : borne(0, 1, (bout - 1.6) / 3.6);
  const voileFin = $('#fin');
  if (voileFin) {
    if (bout > 1.6) {
      voileFin.style.transition = 'none';
      voileFin.style.opacity = String(f * f * (3 - 2 * f));
    } else if (voileFin.style.opacity !== '') {
      voileFin.style.transition = '';
      voileFin.style.opacity = '';
    }
  }
  if (!arret && !document.hidden && f >= 1) {
    parti = true;
    history.replaceState(null, '', location.pathname + location.search);
    blancVers();
    return 1;
  }
  return f;
}
addEventListener('pageshow', e => { if (!e.persisted || !parti) return; if (!quitte) return location.reload(); parti = quitte = false; corps.classList.remove('quitte'); });
// ---- le fil du temps : un trait à peine visible au bas de l'écran, qui avance avec le voyage et que l'on peut tirer
const fil = $('#fil'); let tire = null, filN = -1;
const file = e => { if (!v) return; t = but = borne(0, 1, e.clientX / innerWidth) * (v.duree - .05); vit = 0; touche(); };
fil.addEventListener('pointerdown', e => { if (arret || e.pointerType === 'mouse' && e.button) return; tire = e.pointerId; try { fil.setPointerCapture(tire); } catch (x) { /* pointeur déjà levé */ } fil.classList.add('tenu'); file(e); });
fil.addEventListener('pointermove', e => { if (e.pointerId === tire) file(e); });
for (const e of ['pointerup', 'pointercancel', 'lostpointercapture']) fil.addEventListener(e, x => { if (x.pointerId !== tire) return; tire = null; fil.classList.remove('tenu'); touche(); });
function avance() { const u = t / v.duree; fil.style.setProperty('--u', u.toFixed(5)); const p = Math.round(u * 100); if (p !== filN) { filN = p; fil.setAttribute('aria-valuenow', p); fil.setAttribute('aria-valuetext', jT ? aT + ', ' + jT : aT); } }
// ---- marche : la page ne défile pas ; la molette, le doigt et les touches déplacent le temps du voyage
let vit = 0, doigt = null, bouge = false; const touche = () => { main = performance.now(); };
const pousse = s => { but = borne(0, v ? v.duree - .05 : 0, but + s); touche(); }, simple = () => corps.classList.contains('sans3d');
addEventListener('wheel', e => { if (simple() || e.ctrlKey) return; e.preventDefault(); if (arret) return; vit = 0; pousse(e.deltaY * (e.deltaMode === 1 ? 18 : e.deltaMode === 2 ? innerHeight : 1) / K); }, { passive: false });
addEventListener('keydown', e => { if (simple() || e.ctrlKey || e.metaKey || e.altKey) return; const p = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1, PageDown: 9, PageUp: -9, ' ': e.shiftKey ? -9 : 9, Home: -1e5, End: 1e5 }[e.key]; if (!p || arret || (e.key === ' ' && e.target.closest?.('button,a'))) return; e.preventDefault(); vit = 0; pousse(p); });
addEventListener('pointerdown', e => { if (arret || simple() || e.target.closest?.('button,a,#fil') || (e.pointerType === 'mouse' && e.button)) return; doigt = { id: e.pointerId, y: e.clientY, n: e.timeStamp }; vit = 0; bouge = false; });
addEventListener('pointermove', e => { if (arret || !doigt || e.pointerId !== doigt.id) return; const d = doigt.y - e.clientY, n = Math.max(1, e.timeStamp - doigt.n); if (!bouge && Math.abs(d) < 6) return; bouge = true; vit = vit * .6 + d / K / n * 1000 * .4; doigt.y = e.clientY; doigt.n = e.timeStamp; pousse(d / K); });
for (const e of ['pointerup', 'pointercancel']) addEventListener(e, x => { if (!doigt || x.pointerId !== doigt.id) return; if (!bouge || x.timeStamp - doigt.n > 90) vit = 0; doigt = null; if (bouge) touche(); });
let hq = 1, px = 1, somme = 0, compte = 0; const PX = 2.0e6;
function taille() { const w = innerWidth, h = cv.clientHeight || innerHeight; const d = Math.min(devicePixelRatio || 1, 2, Math.sqrt(PX * px / (w * h))); v.taille(w, h, d); }
function change() { taille(); arbre.taille(innerWidth, innerHeight); if (carte) carte.taille(); redessine = true; }
function mesure(ms) { somme += Math.min(ms, 220); if (++compte < 45) return; const m = somme / compte; somme = compte = 0; if (lim < 30 && m > 21) { lim = 30; return; } if (m > 44 && (px > .3 || hq > .4)) { if (px > .55) px *= .75; else if (hq > .4) { hq *= .72; v.allege(hq); } else px *= .75; taille(); } }
let av = 0, blanc = 0, lim = 12; // soixante images par seconde si la machine suit, sinon trente bien régulières
function image(n) {
  requestAnimationFrame(image);
  if (arret) {
    dernier = n;
    if (!vu || redessine) { const la = v.prepare(t, 24); ecris(t); descend(t); avance(); if (la) { blanc = 0; cv.classList.remove('blanc'); v.image(t, tt, 0); redessine = false; if (!vu) { vu = true; corps.classList.add('pret'); } } figer(); }
    return;
  }
  const ec = n - dernier; if (ec < lim) return; const dt = Math.min(.25, ec / 1000); dernier = n; if (document.hidden) return; tt += dt;
  if (!doigt && Math.abs(vit) > .15) { pousse(vit * dt); vit *= Math.exp(-dt * 2.6); }
  if ((doigt && bouge) || tire !== null || n - main < 1700 || calme) { av = 0; const e = but - t; if (Math.abs(e) > 40) t = but; else t += e * (1 - Math.exp(-dt * 6)); }
  else { if (av === 0) but = t; av = Math.min(1, av + dt / .8); if (v.pret(t)) t = but = Math.min(v.duree - .05, t + dt * av); }
  const la = v.prepare(t, v.pret(t) ? 6 : 24); const an0 = ecris(t); descend(t); avance(); musique(an0, dt, 1 - fin(Math.min(1, Math.max(0, ec / 1000))));
  if (!la) { blanc = 1; cv.classList.add('blanc'); return; } if (blanc) { blanc = 0; cv.classList.remove('blanc'); }
  const g = performance.now(); v.image(t, tt, 0); if (!vu) { vu = true; corps.classList.add('pret'); } mesure(Math.max(ec, performance.now() - g));
}
function sansTrois() { corps.classList.add('sans3d', 'pret'); import('./recit.js').then(({ RECIT }) => { const o = document.createElement('ol'); o.className = 'recit'; for (const r of Object.values(RECIT)) { const li = document.createElement('li'), b = document.createElement('strong'); b.textContent = r.a[L] + ' · ' + r.l[L]; li.append(b, ' ' + r.t.map(x => x[L]).join(' ')); o.append(li); } $('main').append(o); }); }
(async () => {
  if (en) document.querySelectorAll('[data-en]').forEach(e => { if (e.hasAttribute('aria-label')) e.setAttribute('aria-label', e.dataset.en); else e.textContent = e.dataset.en; });
  if (en) { $('#langue').textContent = 'FR'; $('#langue').lang = $('#langue').hreflang = 'fr'; $('#langue').href = 'voyage.html'; $('#maison').href = 'monographie.html?lang=en'; document.title = 'Journey through the history · Maison de Pingon'; } $('#langue').onclick = e => window.PingonLang.go(e, en ? 'fr' : 'en');
  if (en && !arret) pause.title = 'Pause the journey'; etat(); try { const g = document.createElement('canvas').getContext('webgl2'); if (!g) throw new Error('webgl2'); g.getExtension('WEBGL_lose_context')?.loseContext(); v = new Voyage(cv, BASE); await v.charge(); } catch (e) { console.warn(e); return sansTrois(); }
  window.voyage = v; window.voyageIci = () => v.S[v.ou(t)].s.id; window.voyageVers = x => { t = but = x; touche(); }; change(); addEventListener('resize', change);
  const ca = new Carte($('#carte'), v.S.map(r => r.s.id), L); ca.charge(BASE + 'carte.bin' + V).then(() => { carte = ca; $('#carte').classList.add('la'); }, e => console.warn(e));
  const saut = () => { const h = decodeURIComponent(location.hash.slice(1)); if (!h) return; if (arret && v && window.voyage) { hashDiffere = true; return; } const r = v.S.find(r => r.s.id === h) || (/^\d+$/.test(h) && v.S.find(r => r.annee >= +h)); if (r) { t = but = Math.max(0, r.a - 2.5); vit = 0; } }; saut(); addEventListener('hashchange', saut);
  while (!v.prepare(t, 30)) await new Promise(r => setTimeout(r)); chante(); dernier = performance.now(); requestAnimationFrame(image);
})();
