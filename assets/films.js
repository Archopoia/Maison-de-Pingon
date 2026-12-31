/* Films au crayon : ils jouent seuls, sans son, quand ils sont à l'écran.
   La ligne de texte vient des fichiers .vtt, dans la langue de la page.
   Dans l'image : la musique en bas à gauche, le plein écran en haut à droite. */
(function () {
  const en = window.PingonLang && window.PingonLang.lang === "en";
  const T = en
    ? { on: "Turn the music on", off: "Turn the music off", full: "Full screen", all: "Watch all the films in a row", end: "Close" }
    : { on: "Mettre la musique", off: "Couper la musique", full: "Plein écran", all: "Regarder tous les films à la suite", end: "Fermer" };
  const I = {
    off: '<path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M16 9l5 6M21 9l-5 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    on: '<path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M16 9a4 4 0 010 6M18.5 6.5a8 8 0 010 11" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    full: '<path d="M5 10V5h5M14 5h5v5M19 14v5h-5M10 19H5v-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  };
  const svg = (k) => '<svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true">' + I[k] + "</svg>";
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const films = [];
  let prefer = null; // le film que l'on vient de choisir d'un clic

  function button(name, act) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "film-btn";
    b.addEventListener("click", act);
    b.set = (icon, label) => {
      b.innerHTML = svg(icon);
      b.setAttribute("aria-label", label);
      b.title = label;
    };
    b.set(name, T[name]);
    return b;
  }

  // Les sous-titres : seule la piste de la langue de la page parle.
  const want = en ? "en" : "fr";
  function listen(video, line, mots) {
    [...video.textTracks].forEach((t) => {
      if (t.pris) return;
      t.pris = true;
      t.mode = t.language === want ? "hidden" : "disabled";
      if (t.language !== want) return;
      t.addEventListener("cuechange", () => {
        const c = t.activeCues && t.activeCues[0];
        if (c) mots.textContent = c.text;
        line.classList.toggle("on", !!c);
      });
    });
  }

  function mount(video) {
    const stage = document.createElement("div");
    stage.className = "film-stage";
    video.replaceWith(stage);
    const line = document.createElement("p");
    line.className = "film-line";
    const mots = line.appendChild(document.createElement("span"));
    video.controls = false;
    video.muted = true;
    video.loop = true;
    const film = { video, stopped: still, seen: false };
    films.push(film);

    const start = () => {
      const p = video.play();
      if (p) p.catch(() => {});
    };
    const toggle = () => {
      film.stopped = !video.paused;
      if (video.paused) {
        films.forEach((f) => f !== film && f.video.pause());
        prefer = film;
        start();
      } else video.pause();
    };
    const sound = button("off", () => {
      video.muted = !video.muted;
      if (!video.muted) {
        films.forEach((f) => f !== film && (f.video.muted = true));
        film.stopped = false;
        films.forEach((f) => f !== film && f.video.pause());
        prefer = film;
        start();
      }
    });
    sound.set("off", T.on);
    film.icon = () => sound.set(video.muted ? "off" : "on", video.muted ? T.on : T.off);
    video.addEventListener("volumechange", film.icon);
    video.addEventListener("click", toggle);
    video.tabIndex = 0;
    video.addEventListener("keydown", (e) => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); toggle(); } });

    sound.classList.add("film-son");
    stage.append(video, line, sound);
    if (stage.requestFullscreen && document.fullscreenEnabled) {
      const full = button("full", () => (document.fullscreenElement ? document.exitFullscreen() : stage.requestFullscreen()));
      full.classList.add("film-plein");
      stage.append(full);
    } else if (video.webkitEnterFullscreen) {
      const full = button("full", () => { start(); video.webkitEnterFullscreen(); });
      full.classList.add("film-plein");
      stage.append(full);
    }

    listen(video, line, mots);
    film.line = line;
    film.mots = mots;
    film.stage = stage;
    film.start = start;
    return film;
  }
  document.querySelectorAll("figure.film video").forEach(mount);
  // La mosaïque (mosaique.js) ouvre un film à la fois avec le même lecteur.
  window.PingonFilms = {
    mount(video) {
      films.forEach((f) => f.video.pause());
      return mount(video);
    },
    unmount(film) {
      if (document.fullscreenElement) document.exitFullscreen();
      film.video.pause();
      films.splice(films.indexOf(film), 1);
    },
  };

  // « Tous les films à la suite » : un seul lecteur qui passe d'un film au suivant, avec la musique.
  const plan = document.querySelector('[aria-labelledby="films"] .chapitre-plan');
  if (plan) {
    const go = document.createElement("button");
    go.type = "button";
    go.className = "films-suite";
    go.textContent = T.all;
    plan.before(go);
    let fig = null;
    go.addEventListener("click", () => {
      if (fig) return fig.fermer();
      const list = [...document.querySelectorAll("#contenu .films-rang figure.film[id]")];
      fig = document.createElement("figure");
      fig.className = "film film-long";
      const video = document.createElement("video");
      video.playsInline = true;
      const title = document.createElement("figcaption");
      fig.append(video, title);
      go.after(fig);
      go.textContent = T.end;
      const film = mount(video);
      video.loop = false;
      video.muted = false;
      film.icon();
      film.seul = true;
      let n = 0;
      const load = () => {
        const from = list[n];
        const v = from.querySelector("video");
        film.line.classList.remove("on");
        video.replaceChildren(...[...v.querySelectorAll("source, track")].map((x) => x.cloneNode()));
        video.poster = v.dataset.poster || v.poster;
        title.replaceChildren(from.querySelector("figcaption strong").cloneNode(true), " " + (n + 1) + " / " + list.length);
        video.load();
        listen(video, film.line, film.mots);
        const p = video.play();
        if (p) p.catch(() => { video.muted = true; film.start(); });
      };
      video.addEventListener("ended", () => { n = (n + 1) % list.length; load(); });
      fig.fermer = () => {
        if (document.fullscreenElement) document.exitFullscreen();
        video.pause();
        films.splice(films.indexOf(film), 1);
        fig.remove();
        fig = null;
        go.textContent = T.all;
      };
      load();
      if (film.stage.requestFullscreen && document.fullscreenEnabled) film.stage.requestFullscreen().catch(() => {});
    });
  }

  if (!("IntersectionObserver" in window)) {
    films.forEach((f) => f.video.dataset.poster && (f.video.poster = f.video.dataset.poster));
    return;
  }
  // Un seul film joue à la fois : celui qui est le plus près du milieu de l'écran.
  const seen = new Set();
  let wait = 0;
  function pick() {
    wait = 0;
    if (document.fullscreenElement || films.some((f) => f.seul && !f.video.paused) || document.documentElement.classList.contains("a-mosaique")) return;
    const mid = window.innerHeight / 2;
    let best = null;
    let near = Infinity;
    if (prefer && !seen.has(prefer)) prefer = null;
    seen.forEach((f) => {
      const r = f.video.getBoundingClientRect();
      const d = f === prefer ? -1 : Math.abs((r.top + r.bottom) / 2 - mid);
      if (d < near) [best, near] = [f, d];
    });
    films.forEach((f) => {
      if (f !== best) f.video.pause();
      else if (!f.stopped && f.video.paused) f.start();
    });
  }
  const soon = () => wait || (wait = setTimeout(pick, 120));
  const watch = new IntersectionObserver(
    (list) => {
      list.forEach((e) => {
        const film = films.find((f) => f.video === e.target);
        if (e.intersectionRatio >= 0.5) seen.add(film);
        else seen.delete(film);
      });
      soon();
    },
    { threshold: [0, 0.5] }
  );
  films.forEach((f) => watch.observe(f.video));
  // L'affiche se charge quand le film approche de l'écran.
  const near = new IntersectionObserver(
    (list) => list.forEach((e) => {
      if (!e.isIntersecting) return;
      e.target.poster = e.target.dataset.poster;
      near.unobserve(e.target);
    }),
    { rootMargin: "900px" }
  );
  films.forEach((f) => f.video.dataset.poster && near.observe(f.video));
  window.addEventListener("scroll", () => seen.size > 1 && soon(), { passive: true });
})();
