/* Frise des ancêtres, sous la navigation : elle avance seule, se prend à la souris ou au doigt,
   s'efface au bout et reprend à Henry. Données et dessins : assets/frise/, écrits par scripts/frise/construire.py. */
(function () {
  const box = document.querySelector("[data-frise]");
  if (!box) return;
  const en = !!(window.PingonLang && window.PingonLang.lang === "en");
  const T = en
    ? { region: "Frieze of the de Pingon family, from 1225 to today", prev: "Previous scene", next: "Next scene", pause: "Pause the frieze", play: "Play the frieze", note: "Imagined drawings, based on the records, the costumes and the places. Click a name to open the tree." }
    : { region: "Frise des Pingon, de 1225 à nos jours", prev: "Scène précédente", next: "Scène suivante", pause: "Arrêter la frise", play: "Lancer la frise", note: "Dessins d’imagination, d’après les actes, les costumes et les lieux. Un nom mène à l’arbre." };
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const SPEED = 42, HOLD = 4500, FADE = 1500, KEY = "pingon:frise";
  const el = (tag, cls, txt) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (txt != null) e.textContent = txt;
    return e;
  };
  const base = new URL("assets/frise/", document.baseURI).href;

  fetch(base + "frise.json?v=" + (box.dataset.frise || "1"))
    .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(build)
    .catch(() => { box.hidden = true; });

  function build(scenes) {
    box.setAttribute("role", "region");
    box.setAttribute("aria-label", T.region);
    const view = el("div", "frise-vue");
    view.tabIndex = 0;
    view.setAttribute("role", "group");
    view.setAttribute("aria-label", T.region);
    const row = el("div", "frise-rang");
    view.append(row);
    const items = scenes.map((s) => {
      const [when, text] = en ? s.en : s.fr;
      const fig = el("figure", "frise-scene");
      fig.dataset.scene = s.k;
      const img = el("img");
      img.alt = "";
      img.width = 1280;
      img.height = 720;
      img.decoding = "async";
      img.draggable = false;
      const names = el("ul", "frise-noms");
      const people = s.p.map(([id, fr, date, x, y, english]) => {
        const li = el("li");
        const a = el("a");
        a.href = "arbre.html" + (en ? "?lang=en" : "") + "#" + id;
        a.draggable = false;
        const name = (en && english) || fr;
        /* Un long prénom composé se met sur deux lignes, coupé au trait d’union du milieu. */
        const cut = name.length > 16 ? [...name.matchAll(/-/g)].map((m) => m.index + 1).sort((u, v) => Math.abs(u - name.length / 2) - Math.abs(v - name.length / 2))[0] : 0;
        const span = el("span", "", cut ? name.slice(0, cut) : name);
        if (cut) span.append(el("br"), document.createTextNode(name.slice(cut)));
        a.append(span);
        if (date) a.append(document.createTextNode(" "), el("small", "", date));
        const line = el("i");
        line.setAttribute("aria-hidden", "true");
        li.append(a, line);
        names.append(li);
        return { a, line, x, y };
      });
      const cap = el("figcaption");
      cap.append(el("b", "", when), document.createTextNode(" "), el("span", "", text));
      fig.append(img, names, cap);
      row.append(fig);
      return { s, fig, img, people };
    });

    const bar = el("div", "frise-barre");
    const note = el("p", "frise-note", T.note);
    const track = el("div", "frise-fil");
    const done = el("i");
    track.append(done);
    const btn = (cls, label, d) => {
      const b = el("button", cls);
      b.type = "button";
      b.setAttribute("aria-label", label);
      b.innerHTML = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="' + d + '"/></svg>';
      return b;
    };
    const PAUSE = "M7 5h3.5v14H7zM13.5 5H17v14h-3.5z", PLAY = "M8 5l11 7-11 7z";
    const prev = btn("", T.prev, "M15.5 4.5 8 12l7.5 7.5 1.6-1.6L11.2 12l5.9-5.9z");
    const toggle = btn("", T.pause, PAUSE);
    const next = btn("", T.next, "M8.5 4.5 16 12l-7.5 7.5-1.6-1.6L12.8 12 6.9 6.1z");
    const keys = el("div", "frise-touches");
    keys.append(prev, toggle, next);
    bar.append(note, keys);
    box.replaceChildren(view, track, bar);

    /* --- Noms : au-dessus de chaque tête, étagés pour ne jamais se couvrir --- */
    function place(it) {
      const W = it.fig.clientWidth, top = it.img.offsetTop, H = it.img.clientHeight;
      if (!W || !H) return;
      const p = it.people.map((q) => ({ q, w: q.a.offsetWidth, h: q.a.offsetHeight, x: (q.x / 100) * W, y: top + (q.y / 100) * H - 5 }));
      const n = p.length, G = 5;
      const R = 0.028 * W;
      let best = null, seed = 7;
      const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
      for (let k = 0; k < 400; k++) {
        const order = p.map((_, i) => [k === 0 ? p[i].y : k === 1 ? -p[i].y : rnd(), i]).sort((a, b) => a[0] - b[0]).map((o) => o[1]);
        const put = [];
        let cost = 0;
        for (const i of order) {
          const o = p[i];
          let hit = null;
          search: for (let y = o.y - o.h; y >= 0; y -= 3)
            for (const dx of [0, -0.16, 0.16, -0.32, 0.32, -0.44, 0.44]) {
              const x = Math.max(1, Math.min(W - o.w - 1, o.x - o.w / 2 + dx * o.w));
              if (o.x < x + 3 || o.x > x + o.w - 3) continue;
              const b = { i, x, y, r: x + o.w, b: y + o.h, lx: o.x, ly: o.y, sur: 0 };
              const near = p.filter((h, j) => j !== i && h.x > b.x - R && h.x < b.r + R && b.b > h.y);
              if (near.some((h) => b.y < h.y + 0.14 * H) || (near.length && o.y - b.b > 9)) continue;
              if (put.some((c) =>
                (b.x < c.r + G && c.x < b.r + G && b.y < c.b + 2 && c.y < b.b + 2) ||
                (c.lx > b.x - 3 && c.lx < b.r + 3 && c.b < b.b && c.ly > b.y) ||
                (b.lx > c.x - 3 && b.lx < c.r + 3 && b.b < c.b && b.ly > c.y))) continue;
              hit = b;
              b.sur = near.length;
              cost += o.y - b.b + Math.abs(dx) * 14 + near.length * 12;
              if (o.y - b.b > 9 && p.some((h, j) => j !== i && Math.abs(h.x - o.x) < R && h.y > b.b && h.y < o.y - 8)) cost += 60;
              break search;
            }
          if (!hit) { cost += 5000; hit = { i, x: Math.max(1, Math.min(W - o.w - 1, o.x - o.w / 2)), y: 0, r: 0, b: 0, lx: o.x, ly: o.y, bad: 1 }; hit.r = hit.x + o.w; hit.b = o.h; }
          put.push(hit);
          if (best && cost >= best.cost) break;
        }
        if (put.length === n && (!best || cost < best.cost)) best = { cost, put };
      }
      best.put.forEach((b) => {
        const { a, line } = p[b.i].q;
        a.style.transform = "translate(" + b.x.toFixed(1) + "px," + b.y.toFixed(1) + "px)";
        a.classList.toggle("sur-dessin", !!b.sur || p[b.i].q.y > 90);
        const len = b.ly - b.b;
        line.style.cssText = len > 6 ? "left:" + b.lx.toFixed(1) + "px;top:" + (b.b + 1).toFixed(1) + "px;height:" + len.toFixed(1) + "px" : "display:none";
      });
      it.fig.classList.add("est-place");
    }

    /* --- Dessins et noms : préparés à l'approche --- */
    const show = (it) => {
      if (!it.img.src) {
        it.img.sizes = Math.round(it.img.clientWidth || 533) + "px";
        it.img.srcset = base + it.s.k + "-720.webp 720w, " + base + it.s.k + "-1280.webp 1280w";
        it.img.src = base + it.s.k + "-1280.webp";
      }
      if (!it.fig.classList.contains("est-place")) place(it);
    };
    function near() {
      const a = view.scrollLeft - 900, b = view.scrollLeft + view.clientWidth + 1100;
      for (const it of items) if (it.fig.offsetLeft < b && it.fig.offsetLeft + it.fig.offsetWidth > a) show(it);
    }

    /* --- Marche --- */
    let pos = 0, last = 0, seen = false, on = !calm.matches, holdUntil = 0, drag = null, glide = 0, moving = 0, endAt = 0, fading = false, mine = -1, tick = 0;
    const max = () => row.scrollWidth - view.clientWidth;
    const set = (v) => { pos = Math.max(0, Math.min(max(), v)); view.scrollLeft = pos; mine = view.scrollLeft; };
    const hold = (ms) => { holdUntil = Math.max(holdUntil, performance.now() + ms); };
    const label = () => {
      toggle.setAttribute("aria-label", on ? T.pause : T.play);
      toggle.querySelector("path").setAttribute("d", on ? PAUSE : PLAY);
    };
    const wait = (ms) => new Promise((r) => setTimeout(r, ms));
    async function restart() {
      fading = true;
      box.classList.add("s-efface");
      await wait(calm.matches ? 0 : FADE);
      set(0);
      near();
      endAt = 0;
      box.classList.remove("s-efface");
      await wait(calm.matches ? 0 : FADE);
      hold(1200);
      fading = false;
    }
    function frame(now) {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      if (!seen || document.hidden) { raf = 0; return; }
      raf = requestAnimationFrame(frame);
      if (Math.abs(view.scrollLeft - mine) > 1.5) pos = mine = view.scrollLeft;
      if (!drag && Math.abs(glide) > 12) { set(pos + glide * dt); glide *= Math.pow(0.03, dt); hold(1200); }
      else if (!drag) glide = 0;
      const free = on && !drag && !finger && !fading && now > holdUntil && !view.querySelector(":focus-visible");
      if (free && now > moving) {
        if (pos >= max() - 1) { if (!endAt) endAt = now + HOLD; else if (now > endAt) restart(); }
        else { endAt = 0; set(pos + SPEED * dt); }
      }
      if (now - tick > 150) {
        tick = now;
        near();
        done.style.width = (100 * pos) / Math.max(1, max()) + "%";
        try { sessionStorage.setItem(KEY, String(pos / Math.max(1, max()))); } catch (_) {}
      }
    }
    let raf = 0;
    const wake = () => { if (!raf && seen && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(frame); } };

    function step(dir) {
      if (fading) return;
      const c = view.scrollLeft + view.clientWidth / 2;
      let i = items.findIndex((it) => it.fig.offsetLeft + it.fig.offsetWidth > c);
      if (i < 0) i = items.length - 1;
      if (dir > 0 && view.scrollLeft >= max() - 2) { restart(); return; }
      const mid = (j) => Math.max(0, Math.min(max(), items[j].fig.offsetLeft + items[j].fig.offsetWidth / 2 - view.clientWidth / 2));
      let j = i;
      do j += dir; while (items[j] && Math.abs(mid(j) - view.scrollLeft) < 40);
      if (!items[j]) j = dir > 0 ? items.length - 1 : 0;
      const to = mid(j), from = view.scrollLeft, t0 = performance.now(), D = calm.matches ? 1 : 650;
      hold(D + 3500);
      moving = t0 + D;
      endAt = 0;
      const my = (step.n = (step.n || 0) + 1);
      (function go() {
        if (my !== step.n || drag) return;
        const u = Math.min(1, (performance.now() - t0) / D);
        set(from + (to - from) * (1 - Math.pow(1 - u, 3)));
        near();
        if (u < 1) requestAnimationFrame(go);
      })();
    }
    prev.addEventListener("click", () => step(-1));
    next.addEventListener("click", () => step(1));
    toggle.addEventListener("click", () => { on = !on; holdUntil = 0; label(); wake(); });
    view.addEventListener("keydown", (e) => {
      if (e.target !== view) return;
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") { e.preventDefault(); step(e.key === "ArrowRight" ? 1 : -1); }
    });
    view.addEventListener("focusin", (e) => {
      if (!e.target.matches("a:focus-visible")) return;
      const r = e.target.getBoundingClientRect(), v = view.getBoundingClientRect();
      if (r.left < v.left + 20 || r.right > v.right - 20) set(view.scrollLeft + r.left - v.left - v.width / 2);
      near();
    });

    /* La souris prend la frise ; le doigt utilise le défilement du navigateur. */
    view.addEventListener("pointerdown", (e) => {
      if (fading) return;
      glide = 0;
      step.n = (step.n || 0) + 1;
      if (e.pointerType !== "mouse") return;
      if (e.button) return;
      drag = { x: e.clientX, from: view.scrollLeft, moved: false, px: e.clientX, pt: e.timeStamp, v: 0 };
    });
    window.addEventListener("pointermove", (e) => {
      if (!drag) return;
      const dx = e.clientX - drag.x;
      if (!drag.moved && Math.abs(dx) > 5) { drag.moved = true; view.classList.add("est-prise"); }
      if (!drag.moved) return;
      const dt = Math.max(1, e.timeStamp - drag.pt);
      drag.v = drag.v * 0.6 + ((drag.px - e.clientX) / dt) * 1000 * 0.4;
      drag.px = e.clientX;
      drag.pt = e.timeStamp;
      endAt = 0;
      set(drag.from - dx);
    });
    const drop = (e) => {
      if (!drag) return;
      const d = drag;
      drag = null;
      view.classList.remove("est-prise");
      if (!d.moved) return;
      if (!calm.matches && e.timeStamp - d.pt < 80) glide = Math.max(-2600, Math.min(2600, d.v));
      hold(2500);
      const stop = (ev) => { ev.preventDefault(); ev.stopPropagation(); };
      view.addEventListener("click", stop, { capture: true, once: true });
      setTimeout(() => view.removeEventListener("click", stop, true), 0);
    };
    window.addEventListener("pointerup", drop);
    window.addEventListener("pointercancel", drop);
    window.addEventListener("blur", () => { drag = null; view.classList.remove("est-prise"); });
    let finger = false;
    view.addEventListener("touchstart", () => { finger = true; }, { passive: true });
    ["touchend", "touchcancel"].forEach((n) => view.addEventListener(n, () => { finger = false; hold(2500); }, { passive: true }));
    view.addEventListener("wheel", (e) => { if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { step.n = (step.n || 0) + 1; hold(2000); } }, { passive: true });
    /* Une souris qui bouge sur la frise la retient, le temps de viser un nom. */
    view.addEventListener("mousemove", (e) => { if (e.movementX || e.movementY) hold(1600); });

    let due = 0;
    view.addEventListener("scroll", () => { if (Math.abs(view.scrollLeft - mine) > 1.5) hold(1500); if (!due) due = setTimeout(() => { due = 0; near(); }, 60); }, { passive: true });

    const relayout = () => { items.forEach((it) => it.fig.classList.remove("est-place")); near(); };
    let W = 0;
    new ResizeObserver(() => {
      const w = view.clientWidth;
      if (w === W) return;
      const f = W ? pos / Math.max(1, max()) : null;
      W = w;
      if (f !== null) set(f * max());
      relayout();
    }).observe(view);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(relayout);

    let kept = 0;
    try { kept = parseFloat(sessionStorage.getItem(KEY)) || 0; } catch (_) {}
    if (kept > 0 && kept < 0.995) set(kept * max());
    label();
    near();
    hold(1500);
    new IntersectionObserver((e) => { seen = e[e.length - 1].isIntersecting; wake(); }).observe(view);
    document.addEventListener("visibilitychange", wake);
    calm.addEventListener("change", () => { on = !calm.matches; label(); });
  }
})();
