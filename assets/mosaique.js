/* La mosaïque : tous les films jouent ensemble (assets/films/mosaique-*.mp4, écrits par scripts/films/mosaique.py).
   1. À l'arrivée sur le site, les armes sur fond blanc ; les films chargés, la mosaïque paraît en fondu, reste
      trois secondes et s'efface. Un geste, à tout moment, fait entrer dans le site. Une fois par visite.
   2. En pleine page, d'un clic sur la frise : chaque case ouvre son film. */
(function () {
  const V = "?v=2", F = "assets/films/", KEY = "pingon:accueil";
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
  const upright = () => innerHeight > innerWidth;
  function wall() {
    const nom = F + "mosaique-" + (upright() ? "portrait" : "paysage");
    const v = el("video", "mosaique-film");
    v.muted = v.loop = v.playsInline = true;
    v.setAttribute("muted", "");
    v.setAttribute("aria-hidden", "true");
    v.tabIndex = -1;
    v.preload = "auto";
    // « v.pret » : la vidéo est assez chargée pour jouer sans s'arrêter ; elle sort alors du blanc.
    v.pret = new Promise((ok) => {
      const la = () => { v.classList.add("est-la"); ok(); };
      const image = () => {
        v.poster = nom + ".jpg" + V;
        const i = new Image();
        i.onload = i.onerror = la;
        i.src = v.poster;
      };
      if (calm.matches) return image();
      v.addEventListener("canplaythrough", () => { v.play().then(la, image); }, { once: true });
      v.addEventListener("error", image, { once: true });
      v.src = nom + ".mp4" + V;
      // Certains téléphones ne chargent rien avant la demande de lecture, ou la refusent (économie d'énergie).
      v.play().catch((e) => { if (e.name === "NotAllowedError") image(); });
    });
    return v;
  }
  const drop = (v) => { v.pause(); v.removeAttribute("src"); v.load(); };

  /* --- 1. L'accueil --- */
  function welcome() {
    let seen = true;
    try { seen = !!sessionStorage.getItem(KEY); sessionStorage.setItem(KEY, "1"); } catch (_) {}
    if (seen || document.visibilityState === "prerender") return;
    const box = el("div", "accueil");
    box.setAttribute("aria-hidden", "true");
    const v = wall();
    const mid = el("div", "accueil-armes");
    const img = el("img");
    img.onload = () => img.classList.add("est-la");
    img.src = "pieces/aesthetics/armes-pingon-accueil.webp";
    img.alt = "";
    img.width = 760;
    img.height = 635;
    mid.append(img, el("p", "accueil-nom", "Maison de Pingon"), el("p", "accueil-devise", "Soli Deo Gloria"));
    box.append(v, mid);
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
        drop(v);
        box.remove();
      }, 1100);
    };
    acts.forEach((n) => window.addEventListener(n, leave, { capture: true, passive: true }));
    // Trois secondes à partir du moment où tous les films sont là (le fondu compris dans l'attente, en plus).
    v.pret.then(() => { if (!gone) { clearTimeout(timer); timer = setTimeout(leave, 1600 + 3000); } });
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
      list = list || (await (await fetch(F + "mosaique.json" + V)).json());
    } catch (_) { open = null; location.href = "chapitres.html#films"; return; }
    const page = el("dialog", "mosaique");
    page.setAttribute("aria-label", T.all);
    const grid = el("div", "mosaique-grille");
    let v, way;
    const build = () => {
      way = upright();
      const [cols, rows] = way ? list.portrait : list.paysage;
      if (v) drop(v);
      v = wall();
      grid.style.setProperty("--cols", cols);
      grid.style.setProperty("--rows", rows);
      const cells = el("div", "mosaique-cases");
      list.films.forEach(([k, fr, eng], i) => {
        const c = i % cols;
        const a = el("a", (i < cols ? "en-haut" : "") + (c < cols / 3 ? " a-gauche" : c >= (cols * 2) / 3 ? " a-droite" : ""));
        a.href = "chapitres.html" + (en ? "?lang=en" : "") + "#film-" + k;
        a.append(el("span", "", en ? eng : fr));
        a.addEventListener("click", (e) => {
          if (e.metaKey || e.ctrlKey || e.shiftKey) return;
          e.preventDefault();
          one(k, en ? eng : fr, a);
        });
        cells.append(a);
      });
      grid.replaceChildren(v, cells);
    };
    build();
    const x = el("button", "mosaique-fermer");
    x.type = "button";
    x.innerHTML = '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
    x.setAttribute("aria-label", T.close);
    page.append(grid, x);
    document.body.append(page);
    page.showModal();
    x.focus({ preventScroll: true });
    document.documentElement.classList.add("a-mosaique");
    history.pushState({ mosaique: 1 }, "");

    let solo = null;
    async function one(k, title, cell) {
      try { await script(); } catch (_) { location.href = cell.href; return; }
      if (solo || !page.isConnected) return;
      const fig = el("figure", "film mosaique-solo");
      const film = el("video");
      film.playsInline = true;
      film.poster = F + k + ".jpg?v=3";
      const src = el("source");
      src.src = F + k + ".mp4?v=3";
      src.type = "video/mp4";
      const tr = el("track");
      tr.kind = "subtitles";
      tr.srclang = en ? "en" : "fr";
      tr.src = F + k + "." + tr.srclang + ".vtt?v=3";
      film.append(src, tr);
      const cap = el("figcaption");
      const read = el("a", "", T.read);
      read.href = "monographie.html" + (en ? "?lang=en" : "") + "#film-" + k;
      cap.append(el("strong", "", title), " ", read);
      fig.append(film, cap);
      page.append(fig);
      page.classList.add("a-solo");
      x.setAttribute("aria-label", T.back);
      v.pause();
      const f = window.PingonFilms.mount(film);
      f.seul = true;
      f.start();
      solo = () => {
        window.PingonFilms.unmount(f);
        fig.remove();
        solo = null;
        page.classList.remove("a-solo");
        x.setAttribute("aria-label", T.close);
        if (!calm.matches) v.play().catch(() => {});
        cell.focus({ preventScroll: true });
      };
      // La même page : le lien ferme la mosaïque et descend au récit.
      read.addEventListener("click", (e) => {
        if (!/monographie\.html$/.test(location.pathname)) return;
        e.preventDefault();
        close();
        setTimeout(() => { location.hash = "film-" + k; }, 60);
      });
    }
    const turn = () => { if (upright() !== way && !document.fullscreenElement) build(); };
    const end = () => {
      if (!open) return;
      if (solo) solo();
      window.removeEventListener("popstate", pop);
      window.removeEventListener("resize", turn);
      document.documentElement.classList.remove("a-mosaique");
      drop(v);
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
