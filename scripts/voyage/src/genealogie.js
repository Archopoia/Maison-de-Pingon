// L'arbre vivant, sous l'année : les proches du marcheur. Il descend avec le temps ; ce qui est au-dessus s'efface.
import { ARBRE, NOMS } from './arbre.js';
const X = 'http://www.w3.org/2000/svg', borne = (a, b, x) => Math.min(b, Math.max(a, x)), doux = x => { x = borne(0, 1, x); return x * x * (3 - 2 * x); };
const el = (n, a = {}) => { const e = document.createElementNS(X, n); for (const k in a) e.setAttribute(k, a[k]); return e; };
const hache = s => { let h = 7; for (const c of s) h = (h * 31 + c.charCodeAt(0)) | 0; return (h >>> 0) % 997 / 997; };
const COULEUR = ['#6b6277', '#3f3850', '#1f3f7d'];
export class Genealogie {
  constructor(svg) {
    this.s = svg; this.gl = el('g', { fill: 'none', stroke: '#7d7389', 'stroke-width': 1.25, 'stroke-linecap': 'round' }); this.gn = el('g', { 'text-anchor': 'middle' }); svg.append(this.gl, this.gn);
    this.noms = new Map(); this.traits = new Map(); this.cle = ''; this.A = new Map(Object.entries(ARBRE).map(([k, o]) => [k, { ...o, m: new Map(o.p.map(p => [p[0], p])) }])); this.taille(innerWidth, innerHeight);
  }
  taille(w, h) {
    const etroit = w < 620; this.col = etroit ? Math.min(74, (w - 34) / 5) : borne(78, 98, w * .068); this.rang = etroit ? 53 : 60; this.f = etroit ? 10.8 : 13;
    const k = Math.min(1, h * (etroit ? .36 : .5) / (this.rang * 4.4)); this.col *= Math.max(k, .8); this.rang *= Math.max(k, .62); this.f *= Math.max(k, .82);
    this.s.style.width = this.col * 5 + 24 + 'px'; this.s.style.height = this.rang * 5.4 + 'px'; for (const g of this.noms.values()) g.remove(); this.noms.clear(); this.cle = '';
  }
  nom(i) {
    let g = this.noms.get(i); if (g) return g; g = el('g'); const [a, b] = NOMS[i], f = this.f, L = this.col / f * 1.6;
    if (!a) g.append(el('circle', { r: f * .24, cy: -f * .3, fill: '#6b6277' }));
    else { let l = [a]; if (a.length > L) { const k = a.search(/[- ]/); if (k > 0) l = [a.slice(0, k + (a[k] === '-' ? 1 : 0)), a.slice(k + 1)]; } if (b) l.push(b);
      l.forEach((t, k) => { const fam = b && k === l.length - 1, e = el('text', { y: k * f * 1.02, 'font-size': fam ? f * .84 : f }); if (fam) e.setAttribute('font-style', 'italic'); e.textContent = t; g.append(e); }); g.n = l.length; }
    this.gn.append(g); g.w = a ? Math.max(...[...g.children].map((e, k) => k ? 0 : e.getComputedTextLength() / 2)) : 4; this.noms.set(i, g); return g;
  }
  trait(k) { let e = this.traits.get(k); if (!e) { e = el('path'); this.gl.append(e); this.traits.set(k, e); } return e; }
  // ia → ib : deux moments ; u : le chemin fait de l'un à l'autre ; cran : le tremblé du crayon
  dessine(ia, ib, u, cran) {
    const cle = ia + ib + u.toFixed(3) + (u ? '' : cran); if (cle === this.cle) return; this.cle = cle;
    const A = this.A.get(ia), B = this.A.get(ib), P = new Map(), e = doux(u); let dx = 0, dy = 0, n = 0;
    for (const [i, p] of A.m) { const q = B.m.get(i); if (q) { dx += q[1] - p[1]; dy += q[2] - p[2]; n++; } } if (n) { dx /= n; dy /= n; } else { dx = 0; dy = -2.2; }
    if (!n && !A.p.length) dy = -1; const pale = p => p[3] === 2 ? 1 : (p[4] ? .46 : .9);
    for (const [i, p] of A.m) { const q = B.m.get(i); P.set(i, q ? [p[1] + (q[1] - p[1]) * e, p[2] + (q[2] - p[2]) * e, pale(p) + (pale(q) - pale(p)) * e, u < .5 ? p[3] : q[3]] : [p[1] + dx * e, p[2] + dy * e, pale(p) * (1 - doux(u / .55)), p[3]]); }
    for (const [i, q] of B.m) if (!P.has(i)) P.set(i, [q[1] - dx * (1 - e), q[2] - dy * (1 - e), pale(q) * doux((u - .4) / .6), q[3]]);
    const c = this.col, h = this.rang, f = this.f, x = p => 12 + (p[0] + .5) * c, y = p => f * 1.5 + p[1] * h, haut = p => borne(0, 1, 1 + p[1] * 1.6);
    for (const [i, p] of P) { const g = this.nom(i), a = p[2] * haut(p); g.setAttribute('transform', `translate(${x(p).toFixed(1)} ${y(p).toFixed(1)})`); g.setAttribute('opacity', a.toFixed(2)); g.setAttribute('fill', COULEUR[p[3]]); g.setAttribute('font-weight', p[3] === 2 ? 600 : 400); }
    for (const [i, g] of this.noms) if (!P.has(i)) g.setAttribute('opacity', 0);
    const vus = new Set(), tr = (k, s) => (hache(k + s + cran % 3) - .5) * 1.5;
    const lignes = (O, poids) => {
      const uni = new Map(); // couple → milieu
      for (const [a, b] of O.c) { const k = 'c' + [a, b].sort(), p = P.get(a), q = P.get(b); if (!p || !q) continue; const g = p[0] < q[0] ? p : q, d = g === p ? q : p, yy = (y(g) + y(d)) / 2 - f * .34, wg = this.nom(g === p ? a : b).w, wd = this.nom(g === p ? b : a).w, m = (x(g) + wg + x(d) - wd) / 2, s = borne(2.5, 7, (x(d) - wd - x(g) - wg) / 2 - 3); uni.set(a + '|' + b, [m, yy]); uni.set(b + '|' + a, [m, yy]); if (vus.has(k)) continue; vus.add(k);
        const t = this.trait(k), w = tr(k, 1) * .5, Y = Math.max(p[1], q[1]) > -9 ? yy + f * .1 : yy; t.setAttribute('d', `M${m - s} ${Y - 1.6 + w}L${m + s} ${Y - 1.6 - w}M${m - s} ${Y + 1.8 - w}L${m + s} ${Y + 1.8 + w}`); t.setAttribute('opacity', (Math.min(p[2], q[2]) * Math.min(haut(p), haut(q)) * .8).toFixed(2)); }
      for (const [ps, i, dots] of O.d) { const k = 'd' + i; if (vus.has(k)) continue; const q = P.get(i), p = P.get(ps[0]), p2 = ps[1] && P.get(ps[1]); if (!p || !q) continue; vus.add(k);
        const m = p2 && uni.get(ps[0] + '|' + ps[1]), x0 = m ? m[0] : x(p), y0 = m ? m[1] + f * .55 : y(p) + (this.nom(ps[0]).n - 1 || 0) * f * 1.02 + f * .42, x1 = x(q), y1 = y(q) - f * 1.0, my = Math.max(y1 - h * .2, y0 + 2), a = tr(k, 1), b = tr(k, 2);
        const t = this.trait(k); t.setAttribute('d', Math.abs(x1 - x0) < 2 ? `M${x0.toFixed(1)} ${y0.toFixed(1)}Q${(x0 + a).toFixed(1)} ${((y0 + y1) / 2).toFixed(1)} ${x1.toFixed(1)} ${y1.toFixed(1)}` : `M${x0.toFixed(1)} ${y0.toFixed(1)}C${(x0 + a).toFixed(1)} ${(my + b).toFixed(1)} ${(x1 - b).toFixed(1)} ${(y0 + (y1 - y0) * .35 + a).toFixed(1)} ${x1.toFixed(1)} ${y1.toFixed(1)}`);
        t.setAttribute('stroke-dasharray', dots ? '1.4 3.6' : 'none'); t.setAttribute('opacity', (Math.min(1, Math.max(p[2], .55)) * Math.min(1, q[2] + .25) * Math.min(haut(p), haut(q)) * (p[2] < .02 || q[2] < .02 ? 0 : 1) * Math.min(1, Math.min(p[2], q[2]) * 4)).toFixed(2)); }
    };
    if (u < .5) { lignes(A); if (u) lignes(B); } else { lignes(B); lignes(A); }
    for (const [k, t] of this.traits) if (!vus.has(k)) t.setAttribute('opacity', 0);
    this.s.style.setProperty('--la', Math.min(1, Math.max(A.p.length ? 1 - u : 0, B.p.length ? u : 0) * 1.6));
  }
}
