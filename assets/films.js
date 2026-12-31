/* Films au crayon : ils jouent seuls, sans son, quand ils sont à l'écran.
   La ligne de texte sous l'image vient des fichiers .vtt, dans la langue de la page. */
(function () {
  const en = window.PingonLang && window.PingonLang.lang === "en";
  const T = en
    ? { play: "Play", pause: "Pause", on: "Turn the music on", off: "Turn the music off", full: "Full screen" }
    : { play: "Lire", pause: "Pause", on: "Mettre la musique", off: "Couper la musique", full: "Plein écran" };
  const I = {
    play: '<path d="M8 5l11 7-11 7z"/>',
    pause: '<path d="M7 5h4v14H7zM13 5h4v14h-4z"/>',
    off: '<path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M16 9l5 6M21 9l-5 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    on: '<path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M16 9a4 4 0 010 6M18.5 6.5a8 8 0 010 11" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    full: '<path d="M5 10V5h5M14 5h5v5M19 14v5h-5M10 19H5v-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  };
  const svg = (k) => '<svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true">' + I[k] + "</svg>";
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const films = [];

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

  document.querySelectorAll("figure.film video").forEach((video) => {
    const stage = document.createElement("div");
    stage.className = "film-stage";
    video.replaceWith(stage);
    const bar = document.createElement("div");
    bar.className = "film-bar";
    const line = document.createElement("p");
    line.className = "film-line";
    video.controls = false;
    video.muted = true;
    video.loop = true;
    const film = { video, stopped: still, seen: false };
    films.push(film);

    const start = () => {
      const p = video.play();
      if (p) p.catch(() => play.set("play", T.play));
    };
    const toggle = () => {
      film.stopped = !video.paused;
      if (video.paused) start();
      else video.pause();
    };
    const play = button("play", toggle);
    const sound = button("off", () => {
      video.muted = !video.muted;
      if (!video.muted) {
        films.forEach((f) => f !== film && (f.video.muted = true));
        film.stopped = false;
        start();
      }
    });
    sound.set("off", T.on);
    video.addEventListener("volumechange", () => sound.set(video.muted ? "off" : "on", video.muted ? T.on : T.off));
    video.addEventListener("play", () => play.set("pause", T.pause));
    video.addEventListener("pause", () => play.set("play", T.play));
    video.addEventListener("click", toggle);

    const right = document.createElement("div");
    right.className = "film-right";
    right.append(sound);
    if (stage.requestFullscreen && document.fullscreenEnabled) {
      right.append(button("full", () => (document.fullscreenElement ? document.exitFullscreen() : stage.requestFullscreen())));
    }
    bar.append(play, line, right);
    stage.append(video, bar);

    const want = en ? "en" : "fr";
    [...video.textTracks].forEach((t) => {
      t.mode = t.language === want ? "hidden" : "disabled";
      if (t.language !== want) return;
      t.addEventListener("cuechange", () => {
        const c = t.activeCues && t.activeCues[0];
        if (c) line.textContent = c.text;
        line.classList.toggle("on", !!c);
      });
    });
    film.start = start;
  });

  if (!("IntersectionObserver" in window)) return;
  // Un seul film joue à la fois : celui qui est le plus près du milieu de l'écran.
  const seen = new Set();
  let wait = 0;
  function pick() {
    wait = 0;
    if (document.fullscreenElement) return;
    const mid = window.innerHeight / 2;
    let best = null;
    let near = Infinity;
    seen.forEach((f) => {
      const r = f.video.getBoundingClientRect();
      const d = Math.abs((r.top + r.bottom) / 2 - mid);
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
  window.addEventListener("scroll", () => seen.size > 1 && soon(), { passive: true });
})();
