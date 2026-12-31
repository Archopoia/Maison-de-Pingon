/* Interactive name tree: inline SVG + side drawer + pan/zoom (arbre.html pattern). */
(function () {
  const host = document.getElementById("name-tree-host");
  const drawer = document.getElementById("name-tree-drawer");
  const viewport = document.getElementById("name-tree-viewport");
  const stage = document.getElementById("name-tree-stage");
  if (!host || !drawer || !viewport || !stage) return;

  const srcFr = host.getAttribute("data-src-fr") || "pieces/name-tree/arbre-du-nom.svg";
  const srcEn = host.getAttribute("data-src-en") || "pieces/name-tree/arbre-du-nom.en.svg";
  const noticesUrl = "pieces/name-tree/notices.json";

  const MIN_SCALE = 0.12;
  // Point de départ : Henry, la chaîne d’Aix et les bandes qui la précèdent, à une taille lisible.
  const START = { id: "henry-1225", x: 960, y: 655 };
  const MAX_SCALE = 3.2;

  let view = { x: 0, y: 0, scale: 1 };
  let dragging = false;
  let dragOrigin = null;
  let panMoved = false;
  let engaged = false;
  let panFromEmpty = false;
  /** @type {{ x: number, y: number }|null} */
  let panStart = null;
  /** @type {Map<number, { x: number, y: number }>} */
  const activePointers = new Map();
  /** @type {{ lastDist: number, lastMidX: number, lastMidY: number } | null} */
  let pinchState = null;

  function lang() {
    if (window.PingonLang && PingonLang.lang) return PingonLang.lang;
    if (window.PingonI18n && PingonI18n.lang) return PingonI18n.lang;
    const q = new URLSearchParams(location.search);
    return q.get("lang") === "en" ? "en" : "fr";
  }

  function tr(fr, en) {
    return lang() === "en" ? en || fr : fr;
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  let notices = {};
  let svgRoot = null;
  let activeId = null;
  let contentW = 2100;
  let contentH = 1440;

  function applyView() {
    stage.style.transform = `translate(${view.x}px, ${view.y}px) scale(${view.scale})`;
    const label = document.getElementById("name-tree-zoom-label");
    if (label) label.textContent = `${Math.round(view.scale * 100)} %`;
  }

  function clampScale(scale) {
    return Math.min(MAX_SCALE, Math.max(MIN_SCALE, scale));
  }

  function localPoint(clientX, clientY) {
    const rect = viewport.getBoundingClientRect();
    return { x: clientX - rect.left, y: clientY - rect.top };
  }

  function setScaleAt(px, py, nextScale) {
    const next = clampScale(nextScale);
    const wx = (px - view.x) / view.scale;
    const wy = (py - view.y) / view.scale;
    view.scale = next;
    view.x = px - wx * view.scale;
    view.y = py - wy * view.scale;
    applyView();
  }

  function zoomBy(factor, cx, cy) {
    const rect = viewport.getBoundingClientRect();
    const px = cx == null ? rect.width / 2 : cx - rect.left;
    const py = cy == null ? rect.height / 2 : cy - rect.top;
    setScaleAt(px, py, view.scale * factor);
  }

  function fitView() {
    const rect = viewport.getBoundingClientRect();
    const pad = 24;
    const availW = Math.max(40, rect.width - pad * 2);
    const availH = Math.max(40, rect.height - pad * 2);
    const scale = clampScale(Math.min(availW / contentW, availH / contentH, 1));
    view.scale = scale;
    view.x = (rect.width - contentW * scale) / 2;
    view.y = pad;
    applyView();
  }

  function resetView() {
    const rect = viewport.getBoundingClientRect();
    const wide = rect.width > 900;
    const scale = wide ? Math.max(0.8, Math.min(1, rect.width / 1400)) : 0.72;
    view.scale = scale;
    view.x = wide ? 0 : rect.width / 2 - START.x * scale;
    view.y = Math.min(0, rect.height * (wide ? 0.72 : 0.6) - START.y * scale);
    applyView();
  }

  function centerOn(id) {
    const box = svgRoot && svgRoot.querySelector(`.nt-node[data-id="${CSS.escape(id)}"]`);
    if (!box) return;
    const b = box.getBBox();
    const rect = viewport.getBoundingClientRect();
    view.x = rect.width / 2 - (b.x + b.width / 2) * view.scale;
    view.y = rect.height / 2 - (b.y + b.height / 2) * view.scale;
    applyView();
  }

  function setFull(on) {
    const app = document.getElementById("name-tree-app");
    const btn = document.getElementById("name-tree-full");
    const figure = document.getElementById("arbre-du-nom-visuel");
    if (!app || !btn || !figure) return;
    figure.classList.toggle("is-full", on);
    document.documentElement.classList.toggle("name-tree-full", on);
    btn.setAttribute("aria-pressed", String(on));
    btn.textContent = on ? tr("Fermer", "Close") : tr("Plein écran", "Full screen");
    resetView();
    if (!on) figure.scrollIntoView({ behavior: "instant" });
  }

  function pinchMetrics() {
    if (activePointers.size < 2) return null;
    const pts = Array.from(activePointers.values());
    const a = pts[0];
    const b = pts[1];
    return {
      midX: (a.x + b.x) / 2,
      midY: (a.y + b.y) / 2,
      dist: Math.hypot(a.x - b.x, a.y - b.y) || 1,
    };
  }

  function beginPinch() {
    dragging = false;
    dragOrigin = null;
    viewport.classList.remove("is-panning");
    const metrics = pinchMetrics();
    if (!metrics) {
      pinchState = null;
      viewport.classList.remove("is-pinching");
      return;
    }
    pinchState = {
      lastDist: metrics.dist,
      lastMidX: metrics.midX,
      lastMidY: metrics.midY,
    };
    viewport.classList.add("is-pinching");
  }

  function updatePinch() {
    if (!pinchState) return;
    const metrics = pinchMetrics();
    if (!metrics) return;
    view.x += metrics.midX - pinchState.lastMidX;
    view.y += metrics.midY - pinchState.lastMidY;
    setScaleAt(metrics.midX, metrics.midY, view.scale * (metrics.dist / pinchState.lastDist));
    pinchState.lastDist = metrics.dist;
    pinchState.lastMidX = metrics.midX;
    pinchState.lastMidY = metrics.midY;
  }

  function endPinch(resumePanFromPointer) {
    pinchState = null;
    viewport.classList.remove("is-pinching");
    if (!resumePanFromPointer || activePointers.size !== 1) return;
    const remaining = activePointers.values().next().value;
    if (!remaining) return;
    dragging = true;
    dragOrigin = { x: remaining.x - view.x, y: remaining.y - view.y };
    viewport.classList.add("is-panning");
  }

  function kindLabel(kind) {
    const map = {
      person: tr("Graphie / personne", "Spelling / person"),
      place: tr("Lieu / seigneurie", "Place / lordship"),
      both: tr("Nom et lieu", "Name and place"),
      branch: tr("Branche", "Branch"),
    };
    return map[kind] || kind;
  }

  function clearHighlight() {
    if (!svgRoot) return;
    svgRoot.classList.remove("is-focused");
    svgRoot.querySelectorAll(".is-active, .is-linked").forEach((el) => {
      el.classList.remove("is-active", "is-linked");
    });
  }

  function highlight(id) {
    if (!svgRoot) return;
    clearHighlight();
    const node = svgRoot.querySelector(`.nt-node[data-id="${CSS.escape(id)}"]`);
    if (!node) return;
    svgRoot.classList.add("is-focused");
    node.classList.add("is-active");
    svgRoot.querySelectorAll(`.nt-edge[data-from="${CSS.escape(id)}"], .nt-edge[data-to="${CSS.escape(id)}"]`).forEach((edge) => {
      edge.classList.add("is-linked");
      const other = edge.getAttribute("data-from") === id ? edge.getAttribute("data-to") : edge.getAttribute("data-from");
      const otherNode = svgRoot.querySelector(`.nt-node[data-id="${CSS.escape(other)}"]`);
      if (otherNode) otherNode.classList.add("is-linked");
    });
  }

  function emptyDrawer() {
    activeId = null;
    clearHighlight();
    drawer.innerHTML = `<p class="empty">${escapeHtml(
      tr(
        "Cliquez un nom, un lieu, une seigneurie ou une branche pour en lire la notice.",
        "Click a name, place, lordship or branch to read its notice."
      )
    )}</p>`;
    drawer.classList.remove("is-open");
  }

  function openNotice(id) {
    const n = notices[id];
    if (!n) {
      drawer.innerHTML = `<p class="empty">${escapeHtml(
        tr("Notice introuvable pour cet élément.", "No notice found for this element.")
      )}</p>`;
      return;
    }
    activeId = id;
    highlight(id);
    const L = lang();
    const title = (n.title && (n.title[L] || n.title.fr)) || id;
    const summary = (n.summary && (n.summary[L] || n.summary.fr)) || "";
    const href = n.href || "chapitres.html#arbre-du-nom";
    const paras = summary
      .trim()
      .split(/\n\s*\n/)
      .map((p) => `<p class="summary">${escapeHtml(p.trim())}</p>`)
      .join("");
    drawer.innerHTML = `
      <button type="button" class="name-tree-drawer-close" id="name-tree-drawer-close" aria-label="${escapeHtml(
        tr("Fermer", "Close")
      )}">×</button>
      <h2>${escapeHtml(title)}</h2>
      <p class="section-title">${escapeHtml(tr("Dans l’arbre du nom", "On the name tree"))}</p>
      ${paras}
      <div class="btn-row">
        <a class="btn" href="${escapeHtml(href)}">${escapeHtml(tr("Voir le contexte", "See the context"))}</a>
        <a class="btn btn-ghost" href="arbre.html?view=map#nom-${escapeHtml(id)}">${escapeHtml(
          tr("Voir sur la carte", "See on the map")
        )}</a>
        <button type="button" class="btn btn-ghost" id="name-tree-drawer-clear">${escapeHtml(
          tr("Fermer", "Close")
        )}</button>
      </div>
      <div class="pill-list">
        <span class="pill">${escapeHtml(kindLabel(n.kind))}</span>
      </div>`;
    drawer.classList.add("is-open");
    drawer.scrollTop = 0;
    const close = () => emptyDrawer();
    const btnClose = document.getElementById("name-tree-drawer-close");
    const btnClear = document.getElementById("name-tree-drawer-clear");
    if (btnClose) btnClose.addEventListener("click", close);
    if (btnClear) btnClear.addEventListener("click", close);
    drawer.focus({ preventScroll: true });
  }

  function onActivate(ev) {
    if (panMoved) return;
    const g = ev.target.closest && ev.target.closest(".nt-node");
    if (!g || !svgRoot || !svgRoot.contains(g)) return;
    ev.preventDefault();
    const id = g.getAttribute("data-id");
    if (!id) return;
    if (activeId === id) {
      emptyDrawer();
      return;
    }
    openNotice(id);
    if (location.hash.replace(/^#/, "") !== `nom-${id}`) {
      history.replaceState(null, "", `${location.pathname}${location.search}#nom-${id}`);
    }
  }

  function bindSvg(svg) {
    svgRoot = svg;
    svg.style.cursor = "default";
    const vb = svg.viewBox && svg.viewBox.baseVal;
    if (vb && vb.width && vb.height) {
      contentW = vb.width;
      contentH = vb.height;
    } else {
      contentW = Number(svg.getAttribute("width")) || 2040;
      contentH = Number(svg.getAttribute("height")) || 1440;
    }
    svg.style.width = `${contentW}px`;
    svg.style.height = `${contentH}px`;
    svg.style.maxWidth = "none";
    svg.addEventListener("click", onActivate);
    svg.addEventListener("keydown", (ev) => {
      if (ev.key !== "Enter" && ev.key !== " ") return;
      onActivate(ev);
    });
    emptyDrawer();
    resetView();
    const raw = (location.hash || "").replace(/^#/, "");
    const noticeId = raw.startsWith("nom-") ? raw.slice(4) : raw;
    if (raw.startsWith("nom-") && notices[noticeId]) {
      openNotice(noticeId);
      centerOn(noticeId);
    }
  }

  function bindViewport() {
    viewport.addEventListener(
      "wheel",
      (ev) => {
        // La page défile tant qu’on n’a pas pris l’arbre en main.
        if (!engaged && !ev.ctrlKey && !ev.metaKey) return;
        ev.preventDefault();
        zoomBy(ev.deltaY < 0 ? 1.1 : 1 / 1.1, ev.clientX, ev.clientY);
      },
      { passive: false }
    );
    ["gesturestart", "gesturechange", "gestureend"].forEach((type) => {
      viewport.addEventListener(type, (ev) => ev.preventDefault(), { passive: false });
    });
    viewport.addEventListener("pointerleave", () => {
      if (!activePointers.size) engaged = false;
    });
    viewport.addEventListener("pointerdown", (ev) => {
      engaged = true;
      if (ev.pointerType !== "touch" && ev.button !== 0) return;
      const point = localPoint(ev.clientX, ev.clientY);
      const onNode = !!(ev.target.closest && ev.target.closest(".nt-node, button, a, input"));
      activePointers.set(ev.pointerId, point);
      panMoved = false;
      panFromEmpty = !onNode;
      panStart = point;
      if (activePointers.size >= 2) {
        ev.preventDefault();
        window.getSelection()?.removeAllRanges();
        activePointers.forEach((_, pointerId) => {
          try {
            viewport.setPointerCapture(pointerId);
          } catch (_) {}
        });
        beginPinch();
        return;
      }
      if (onNode) return;
      ev.preventDefault();
      dragging = true;
      dragOrigin = { x: point.x - view.x, y: point.y - view.y };
      viewport.classList.add("is-panning");
      window.getSelection()?.removeAllRanges();
      try {
        viewport.setPointerCapture(ev.pointerId);
      } catch (_) {}
    });
    viewport.addEventListener("pointermove", (ev) => {
      if (!activePointers.has(ev.pointerId)) return;
      const point = localPoint(ev.clientX, ev.clientY);
      if (panStart && Math.hypot(point.x - panStart.x, point.y - panStart.y) > 5) panMoved = true;
      activePointers.set(ev.pointerId, point);
      if (activePointers.size >= 2) {
        ev.preventDefault();
        if (!pinchState) beginPinch();
        else updatePinch();
        return;
      }
      if (!dragging || !dragOrigin) return;
      ev.preventDefault();
      view.x = point.x - dragOrigin.x;
      view.y = point.y - dragOrigin.y;
      applyView();
    });
    const endPointer = (ev) => {
      if (!activePointers.has(ev.pointerId)) return;
      activePointers.delete(ev.pointerId);
      try {
        viewport.releasePointerCapture(ev.pointerId);
      } catch (_) {}
      if (pinchState && activePointers.size < 2) {
        endPinch(true);
      }
      if (activePointers.size === 0) {
        dragging = false;
        dragOrigin = null;
        pinchState = null;
        panFromEmpty = false;
        panStart = null;
        viewport.classList.remove("is-panning", "is-pinching");
      }
    };
    window.addEventListener("pointerup", endPointer);
    window.addEventListener("pointercancel", endPointer);

    document.getElementById("name-tree-zoom-in")?.addEventListener("click", () => zoomBy(1.18));
    document.getElementById("name-tree-zoom-out")?.addEventListener("click", () => zoomBy(1 / 1.18));
    document.getElementById("name-tree-zoom-fit")?.addEventListener("click", () => fitView());
    document.getElementById("name-tree-zoom-reset")?.addEventListener("click", () => resetView());
    document.getElementById("name-tree-full")?.addEventListener("click", () => {
      setFull(!document.getElementById("arbre-du-nom-visuel").classList.contains("is-full"));
    });
    // « Voir le contexte » mène au texte : on quitte le plein écran.
    drawer.addEventListener("click", (ev) => {
      if (ev.target.closest("a[href]") && document.documentElement.classList.contains("name-tree-full")) setFull(false);
    });
    document.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape" && document.documentElement.classList.contains("name-tree-full")) setFull(false);
    });
  }

  async function load() {
    const svgUrl = lang() === "en" ? srcEn : srcFr;
    try {
      const [svgRes, noticeRes] = await Promise.all([fetch(svgUrl), fetch(noticesUrl)]);
      if (!svgRes.ok) throw new Error("SVG " + svgRes.status);
      if (!noticeRes.ok) throw new Error("notices " + noticeRes.status);
      const svgText = await svgRes.text();
      notices = await noticeRes.json();
      host.innerHTML = svgText;
      const svg = host.querySelector("svg.name-tree-svg");
      if (!svg) throw new Error("no svg root");
      bindSvg(svg);
    } catch (err) {
      host.innerHTML = "";
      const img = document.createElement("img");
      img.className = "name-tree-img";
      img.src = svgUrl;
      img.alt = tr(
        "Arbre taxonomique des graphies du nom Pingon à travers les siècles",
        "Taxonomic tree of the spellings of the name Pingon through the centuries"
      );
      img.width = 2100;
      img.height = 1440;
      host.appendChild(img);
      contentW = 2100;
      contentH = 1440;
      fitView();
      drawer.innerHTML = `<p class="empty">${escapeHtml(
        tr(
          "L’arbre est affiché en image. Le panneau interactif n’a pas pu se charger.",
          "The tree is shown as an image. The interactive panel could not load."
        )
      )} (${escapeHtml(err.message)}).</p>`;
      drawer.classList.add("is-open");
    }
  }

  bindViewport();
  // L’arbre se mesure à l’écran : on l’ajuste quand son chapitre s’ouvre la première fois.
  document.addEventListener("pingon:chapitre", function fit() {
    if (!viewport.closest("[hidden]") && svgRoot) {
      resetView();
      if (activeId) centerOn(activeId);
      document.removeEventListener("pingon:chapitre", fit);
    }
  });
  const boot = window.PingonI18n && PingonI18n.ready ? PingonI18n.ready : Promise.resolve();
  boot.then(load);
  window.PingonNameTree = {
    select: (id) => {
      if (!id || !notices[id]) return false;
      openNotice(id);
      return true;
    },
    selected: () => activeId,
  };
  // Sur téléphone, la barre d’adresse change la hauteur seule : on ne bouge que si la largeur change.
  let lastWidth = window.innerWidth;
  window.addEventListener("resize", () => {
    if (!svgRoot || window.innerWidth === lastWidth) return;
    lastWidth = window.innerWidth;
    resetView();
  });
})();
