/* La mosaïque : les films jouent ensemble sur un mur qui défile sans fin (assets/films/apercus/, écrits par
   scripts/films/apercus.py). Un film qui sort du mur retourne au tas ; un autre en sort, à une autre place.
   1. À l'arrivée sur le site, les armes sur fond blanc ; les films chargés, le mur paraît en fondu, reste
      trois secondes et s'efface. Un geste, à tout moment, fait entrer dans le site. Une fois par visite.
   2. En pleine page, d'un clic sur la frise : la molette ou le doigt font avancer le mur, chaque case ouvre son film. */
(function () {
  const V = "?v=5", F = "assets/films/", KEY = "pingon:accueil";
  let en = false, T;
  // Ce fichier passe avant i18n.js : la langue se lit au moment d'ouvrir.
  const langue = () => {
    en = !!(window.PingonLang && window.PingonLang.lang === "en");
    T = en
      ? { all: "All the films", close: "Close", back: "Back to all the films", read: "Read the story" }
      : { all: "Tous les films", close: "Fermer", back: "Revenir à tous les films", read: "Lire le récit" };
  };
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const el = (tag, cls, txt) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (txt != null) e.textContent = txt;
    return e;
  };
  let liste = null;
  const lire = () => liste || (liste = fetch(F + "mosaique.json" + V).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }));
  const VITESSE = 24; // points par seconde

  /* Le mur : des colonnes en quinconce, montées sur une seule couche qui glisse. */
  function wall(films, pick) {
    const el0 = el("div", "mur"), layer = el("div", "mur-couche");
    el0.append(layer);
    const pool = films.slice();
    for (let i = pool.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [pool[i], pool[j]] = [pool[j], pool[i]];
    }
    let cols = [], h = 0, H = 0, y = 0, push = 0, raf = 0, last = 0, tick = 0, on = false, dead = false, first = true, ready;
    const pret = new Promise((ok) => { ready = ok; });

    function fill(t, film) {
      if (t.film) pool.splice(Math.floor(pool.length / 2 + Math.random() * (pool.length / 2 + 1)), 0, t.film);
      t.film = film;
      const [k, fr, eng] = film;
      const v = t.v;
      const n = (t.n = (t.n || 0) + 1);
      v.classList.remove("est-la");
      if (pick) {
        t.box.href = "chapitres.html" + (en ? "?lang=en" : "") + "#film-" + k;
        t.name.textContent = en ? eng : fr;
      }
      t.pret = new Promise((ok) => {
        const la = () => { if (n === t.n) { t.la = true; if (!first) v.classList.add("est-la"); } ok(); };
        const image = () => { // pas de lecture possible : l'image du film
          if (n !== t.n) return ok();
          const i = new Image();
          i.onload = () => { v.poster = i.src; la(); };
          i.onerror = la;
          i.src = F + k + ".jpg?v=5";
        };
        t.la = false;
        v.removeAttribute("poster");
        if (calm.matches) return image();
        v.oncanplaythrough = la;
        v.onerror = image;
        // Au premier mur, chaque film est à un autre moment ; ensuite, il se dessine en arrivant.
        v.onloadedmetadata = first ? () => { v.currentTime = 2.2 + Math.random() * 7; } : null;
        v.src = F + "apercus/" + k + ".mp4" + V;
        t.refus = image;
        v.load();
      });
    }
    function play(t) {
      const p = t.v.play();
      if (p) p.catch((e) => { if (e.name === "NotAllowedError" && t.refus) { const f = t.refus; t.refus = null; f(); } });
    }
    function put(t, top) { t.top = top; t.box.style.transform = "translate(" + t.x + "px," + top + "px)"; }

    function layout() {
      const W = el0.clientWidth;
      H = el0.clientHeight;
      if (!W || !H) return;
      const haut = H > W, nc = haut ? (W < 620 ? 2 : 3) : W < 900 ? 3 : W > 2300 ? 5 : 4;
      const w = W / nc;
      h = Math.round(w * (haut ? 3 / 4 : 9 / 16));
      cols.flat().forEach((t) => { pool.push(t.film); t.v.removeAttribute("src"); t.v.load(); });
      layer.replaceChildren();
      y = push = 0;
      const n = Math.ceil(H / h) + 2;
      cols = Array.from({ length: nc }, (_, c) => Array.from({ length: n }, (_, i) => {
        const box = el(pick ? "a" : "div", "tuile"), v = el("video");
        v.muted = v.loop = v.playsInline = true;
        v.setAttribute("muted", "");
        v.setAttribute("aria-hidden", "true");
        v.preload = "auto";
        v.tabIndex = -1;
        box.style.width = Math.ceil(w) + "px";
        box.style.height = h + "px";
        box.append(v);
        const t = { box, v, x: Math.round(c * w) };
        if (pick) {
          t.name = el("span");
          box.draggable = false;
          box.append(t.name);
          box.classList.toggle("a-gauche", c === 0);
          box.classList.toggle("a-droite", c === nc - 1);
          box.addEventListener("click", (e) => {
            if (e.metaKey || e.ctrlKey || e.shiftKey) return;
            e.preventDefault();
            pick(t.film, box);
          });
        }
        put(t, (i - (c % 2 ? 0.5 : 0)) * h);
        layer.append(box);
        fill(t, pool.shift());
        return t;
      }));
      slide();
      const vus = cols.flat().filter((t) => t.top < H && t.top + h > 0);
      vus.forEach(play);
      Promise.all(vus.map((t) => t.pret)).then(() => {
        if (dead) return;
        first = false;
        cols.flat().forEach((t) => t.la && t.v.classList.add("est-la"));
        ready();
      });
    }
    function slide() {
      layer.style.transform = "translate3d(0," + -y.toFixed(2) + "px,0)";
      for (const col of cols) {
        while (col[col.length - 1].top + h - y < H + 0.6 * h) {
          const t = col.shift();
          put(t, col[col.length - 1].top + h);
          col.push(t);
          fill(t, pool.shift());
        }
        while (col[0].top - y > -0.3 * h) {
          const t = col.pop();
          put(t, col[0].top - h);
          col.unshift(t);
          fill(t, pool.shift());
        }
      }
    }
    function frame(now) {
      raf = on ? requestAnimationFrame(frame) : 0;
      if (!on || !h) return;
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      const still = first || calm.matches || el0.querySelector(":focus-visible");
      const d = push * (1 - Math.exp(-dt * 5));
      push -= d;
      y += d + (still || el0.tenu ? 0 : VITESSE * dt);
      slide();
      if (now - tick > 200) {
        tick = now;
        cols.flat().forEach((t) => {
          const vu = t.top - y < H && t.top - y + h > 0;
          if (vu && t.v.paused && !calm.matches && t.refus !== null) play(t);
          else if (!vu && !t.v.paused) t.v.pause();
        });
      }
    }
    return {
      el: el0, pret, layout,
      pousse(d) { push = Math.max(-6 * h, Math.min(6 * h, push + d)); },
      bouge(d) { y += d; slide(); },
      marche() { if (!on && !dead) { on = true; last = performance.now(); raf = requestAnimationFrame(frame); } },
      arrete() { on = false; cancelAnimationFrame(raf); raf = 0; cols.flat().forEach((t) => t.v.pause()); },
      fin() { this.arrete(); dead = true; cols.flat().forEach((t) => { t.n++; t.v.oncanplaythrough = t.v.onerror = null; t.v.removeAttribute("src"); t.v.load(); }); },
    };
  }

  /* --- 1. L'accueil --- */
  function welcome() {
    let seen = true;
    try { seen = !!sessionStorage.getItem(KEY); sessionStorage.setItem(KEY, "1"); } catch (_) {}
    if (seen || document.visibilityState === "prerender") return;
    const box = el("div", "accueil");
    box.setAttribute("aria-hidden", "true");
    let mur = null;
    const mid = el("div", "accueil-armes");
    const img = el("img");
    img.onload = () => img.classList.add("est-la");
    img.src = "pieces/aesthetics/armes-pingon-accueil.webp";
    img.alt = "";
    img.width = 760;
    img.height = 635;
    mid.append(img, el("p", "accueil-nom", "Maison de Pingon"), el("p", "accueil-devise", "Soli Deo Gloria"));
    box.append(mid);
    document.body.prepend(box);
    let gone = false, timer = 0;
    const acts = ["pointerdown", "wheel", "keydown", "touchstart", "touchmove"];
    const leave = () => {
      if (gone) return;
      gone = true;
      clearTimeout(timer);
      box.classList.add("s-ouvre");
      setTimeout(() => {
        acts.forEach((n) => window.removeEventListener(n, leave, true));
        if (mur) mur.fin();
        box.remove();
      }, 1100);
    };
    acts.forEach((n) => window.addEventListener(n, leave, { capture: true, passive: true }));
    lire().then((l) => {
      if (gone) return;
      mur = wall(l.films);
      box.prepend(mur.el);
      mur.layout();
      mur.marche();
      return mur.pret;
    }).then(() => {
      // Trois secondes à partir du moment où tous les films du mur sont là, après leur fondu.
      if (!gone) { clearTimeout(timer); timer = setTimeout(leave, 1600 + 3000); }
    }).catch(leave);
    // Garde-fou : si le réseau ne répond pas, le site s'ouvre quand même.
    timer = setTimeout(leave, 25000);
  }
  welcome();

  /* --- 2. La pleine page --- */
  let list = null, open = null;
  const script = () => window.PingonFilms ? Promise.resolve() : new Promise((ok, no) => {
    const s = el("script");
    s.src = "assets/films.js?v=20261231f";
    s.onload = ok;
    s.onerror = no;
    document.head.append(s);
  });
  async function show() {
    if (open) return;
    open = true;
    langue();
    const from = document.activeElement;
    try {
      list = await lire();
    } catch (_) { open = null; location.href = "chapitres.html#films"; return; }
    const page = el("dialog", "mosaique");
    page.setAttribute("aria-label", T.all);
    const mur = wall(list.films, ([k, fr, eng], cell) => one(k, en ? eng : fr, cell));
    const x = el("button", "mosaique-fermer");
    x.type = "button";
    x.innerHTML = '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
    x.setAttribute("aria-label", T.close);
    page.append(mur.el, x);
    document.body.append(page);
    page.showModal();
    x.focus({ preventScroll: true });
    mur.layout();
    mur.marche();
    document.documentElement.classList.add("a-mosaique");
    history.pushState({ mosaique: 1 }, "");

    let solo = null;
    async function one(k, title, cell) {
      try { await script(); } catch (_) { location.href = cell.href; return; }
      if (solo || !page.isConnected) return;
      const fig = el("figure", "film mosaique-solo");
      const film = el("video");
      film.playsInline = true;
      film.poster = F + k + ".jpg?v=5";
      const src = el("source");
      src.src = F + k + ".mp4?v=5";
      src.type = "video/mp4";
      const tr = el("track");
      tr.kind = "subtitles";
      tr.srclang = en ? "en" : "fr";
      tr.src = F + k + "." + tr.srclang + ".vtt?v=5";
      film.append(src, tr);
      const cap = el("figcaption");
      const read = el("a", "", T.read);
      read.href = "monographie.html" + (en ? "?lang=en" : "") + "#film-" + k;
      cap.append(el("strong", "", title), " ", read);
      fig.append(film, cap);
      page.append(fig);
      page.classList.add("a-solo");
      x.setAttribute("aria-label", T.back);
      mur.arrete();
      const f = window.PingonFilms.mount(film);
      f.seul = true;
      f.start();
      solo = () => {
        window.PingonFilms.unmount(f);
        fig.remove();
        solo = null;
        page.classList.remove("a-solo");
        x.setAttribute("aria-label", T.close);
        mur.marche();
        x.focus({ preventScroll: true });
      };
      // La même page : le lien ferme la mosaïque et descend au récit.
      read.addEventListener("click", (e) => {
        if (!/monographie\.html$/.test(location.pathname)) return;
        e.preventDefault();
        close();
        setTimeout(() => { location.hash = "film-" + k; }, 60);
      });
    }
    let size = innerWidth, due = 0;
    const turn = () => {
      clearTimeout(due);
      due = setTimeout(() => {
        if (!open || document.fullscreenElement || solo || innerWidth === size) return;
        size = innerWidth;
        mur.layout();
      }, 200);
    };
    /* La molette, les flèches, la souris ou le doigt font avancer le mur ; lâché, il reprend sa marche. */
    page.addEventListener("wheel", (e) => {
      e.preventDefault();
      if (!solo) mur.pousse(e.deltaY * (e.deltaMode ? 30 : 1));
    }, { passive: false });
    page.addEventListener("keydown", (e) => {
      const d = { ArrowDown: 200, ArrowUp: -200, PageDown: innerHeight * 0.8, PageUp: -innerHeight * 0.8 }[e.key];
      if (d && !solo) { e.preventDefault(); mur.pousse(d); }
    });
    let prise = null;
    mur.el.addEventListener("pointerdown", (e) => {
      if (e.button) return;
      prise = { y: e.clientY, py: e.clientY, pt: e.timeStamp, v: 0, bouge: false };
      mur.el.tenu = true;
    });
    const suit = (e) => {
      if (!prise) return;
      if (!prise.bouge && Math.abs(e.clientY - prise.y) < 6) return;
      prise.bouge = true;
      const d = prise.py - e.clientY, dt = Math.max(1, e.timeStamp - prise.pt);
      prise.v = prise.v * 0.6 + (d / dt) * 1000 * 0.4;
      prise.py = e.clientY;
      prise.pt = e.timeStamp;
      mur.bouge(d);
    };
    const lache = (e) => {
      mur.el.tenu = false;
      if (!prise) return;
      const q = prise;
      prise = null;
      if (!q.bouge) return;
      if (e.timeStamp - q.pt < 80) mur.pousse(q.v * 0.35);
      const stop = (ev) => { ev.preventDefault(); ev.stopPropagation(); };
      page.addEventListener("click", stop, { capture: true, once: true });
      setTimeout(() => page.removeEventListener("click", stop, true), 0);
    };
    window.addEventListener("pointermove", suit);
    window.addEventListener("pointerup", lache);
    window.addEventListener("pointercancel", lache);
    const end = () => {
      if (!open) return;
      if (solo) solo();
      window.removeEventListener("popstate", pop);
      window.removeEventListener("resize", turn);
      document.documentElement.classList.remove("a-mosaique");
      window.removeEventListener("pointermove", suit);
      window.removeEventListener("pointerup", lache);
      window.removeEventListener("pointercancel", lache);
      mur.fin();
      page.close();
      page.remove();
      open = null;
      if (from && from.focus) from.focus({ preventScroll: true });
    };
    const pop = () => end(); // le bouton « retour » ferme la mosaïque
    function close() { if (history.state && history.state.mosaique) history.back(); else end(); }
    window.addEventListener("popstate", pop);
    window.addEventListener("resize", turn);
    x.addEventListener("click", () => (solo ? solo() : close()));
    page.addEventListener("cancel", (e) => { e.preventDefault(); solo ? solo() : close(); });
    page.addEventListener("click", (e) => {
      if (e.target.closest("a, button, figure")) return;
      solo ? solo() : close();
    });
  }
  window.PingonMosaique = { ouvrir: show };
})();
