(() => {
  const TOURS = [
    { btn: document.getElementById("btn-lineage-tour"), url: "data/lineage-tour.json", name: "Parcours de la lignée", mode: "line" },
    { btn: document.getElementById("btn-transmission-tour"), url: "data/transmission-tour.json", name: "Parcours de la transmission", mode: "transmission" },
  ].filter((tour) => tour.btn);
  let current = TOURS[0];
  const app = document.querySelector(".tree-app");
  const viewport = document.getElementById("tree-viewport");
  if (!current || !app || !viewport) return;

  const AUTO_MS = 11000;
  const CAM_MS = 780;
  const TRACE_MS = 900;
  /* Zoom out as far as the tree allows when the cluster is wide; only cap zoom-in. */
  const TOUR_MIN_SCALE = 0.08;
  const TOUR_MAX_SCALE = 1.28;
  const TOUR_MIN_SCALE_NARROW = 0.08;
  const TOUR_MAX_SCALE_NARROW = 1.15;
  const FIT_PAD_DESKTOP = 28;
  const FIT_PAD_NARROW = 18;
  /* Focus card enlargement: aim for readable on-screen width when zoomed out. */
  const FOCUS_TARGET_W_DESKTOP = 150;
  const FOCUS_TARGET_W_NARROW = 120;
  const FOCUS_SCALE_CAP = 4.5;
  const FOCUS_CLEAR_GAP_PX = 12;

  let tourData = null;
  let active = false;
  let index = 0;
  let paused = false;
  let autoTimer = null;
  let stepToken = 0;
  let savedView = null;
  let savedLineMode = false;
  let overlay = null;
  let vignette = null;
  /** @type {{x:number,y:number,r:number}|null} currently painted vignette (px) */
  let vignetteDisplay = null;
  /** @type {{x:number,y:number,r:number}|null} blend origin for the active step transition */
  let vignetteBlendFrom = null;
  /** @type {Map<string, number>} painted focus scales by person/node id */
  let focusScaleById = new Map();
  /** @type {Map<string, number>|null} scale blend origins for the active step transition */
  let focusScaleBlendFrom = null;
  /** @type {string[]} person ids that should receive the enlarged focus */
  let focusScaleFocusIds = [];
  let panel = null;
  let panelShell = null;
  let progressEl = null;
  let titleEl = null;
  let bodyEl = null;
  let linkEl = null;
  let pauseBtn = null;
  let prevBtn = null;
  let nextBtn = null;

  function tr(s) {
    return window.PingonI18n ? PingonI18n.tr(s) : s;
  }

  function lang() {
    return window.PingonLang && PingonLang.lang === "en" ? "en" : "fr";
  }

  function pick(obj) {
    if (!obj) return "";
    if (typeof obj === "string") return obj;
    return obj[lang()] || obj.fr || "";
  }

  function tree() {
    return window.PingonTree || null;
  }

  function prefersReduced() {
    return typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;
  }

  function waitTree() {
    if (tree()) return Promise.resolve(tree());
    return new Promise((resolve) => {
      const done = () => {
        window.removeEventListener("pingon-tree-ready", done);
        resolve(tree());
      };
      window.addEventListener("pingon-tree-ready", done);
    });
  }

  async function loadTour() {
    if (current.data) {
      tourData = current.data;
      return tourData;
    }
    const res = await fetch(current.url, { cache: "no-store" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    current.data = await res.json();
    tourData = current.data;
    return tourData;
  }

  function clearAuto() {
    if (autoTimer != null) {
      clearTimeout(autoTimer);
      autoTimer = null;
    }
  }

  function scheduleAuto() {
    clearAuto();
    if (!active || paused) return;
    const steps = tourData?.steps || [];
    if (index >= steps.length - 1) return;
    autoTimer = setTimeout(() => {
      go(1);
    }, AUTO_MS);
  }

  function buildUi() {
    if (overlay) return;
    overlay = document.createElement("div");
    overlay.id = "lineage-tour";
    overlay.className = "lineage-tour";
    overlay.setAttribute("role", "dialog");
    overlay.setAttribute("aria-modal", "true");
    overlay.setAttribute("aria-label", tr("Parcours de la lignée"));
    overlay.hidden = true;
    overlay.innerHTML = `
      <div class="lineage-tour-vignette" aria-hidden="true"></div>
      <div class="lineage-tour-panel">
        <div class="lineage-tour-top">
          <p class="lineage-tour-kicker">${tr("Parcours de la lignée")}</p>
          <p class="lineage-tour-progress" id="tour-progress"></p>
          <button type="button" class="lineage-tour-close" id="tour-close" title="${tr("Fermer")} (Esc)" aria-label="${tr("Fermer")}">×</button>
        </div>
        <div class="lineage-tour-scroll" id="tour-scroll">
          <h2 class="lineage-tour-title" id="tour-title"></h2>
          <p class="lineage-tour-body" id="tour-body"></p>
          <p class="lineage-tour-link" id="tour-link"></p>
        </div>
        <div class="lineage-tour-foot">
          <div class="lineage-tour-controls" role="group" aria-label="${tr("Contrôles du parcours")}">
            <button type="button" class="btn btn-ghost" id="tour-prev">${tr("Précédent")}</button>
            <button type="button" class="btn btn-ghost" id="tour-pause">${tr("Pause")}</button>
            <button type="button" class="btn" id="tour-next">${tr("Suivant")}</button>
          </div>
          <p class="lineage-tour-hint">${tr("← → pour avancer · Espace pour passer · Esc pour quitter")}</p>
        </div>
      </div>
    `;
    document.body.appendChild(overlay);
    vignette = overlay.querySelector(".lineage-tour-vignette");
    panelShell = overlay.querySelector(".lineage-tour-panel");
    panel = overlay.querySelector("#tour-scroll");
    progressEl = overlay.querySelector("#tour-progress");
    titleEl = overlay.querySelector("#tour-title");
    bodyEl = overlay.querySelector("#tour-body");
    linkEl = overlay.querySelector("#tour-link");
    pauseBtn = overlay.querySelector("#tour-pause");
    prevBtn = overlay.querySelector("#tour-prev");
    nextBtn = overlay.querySelector("#tour-next");
    overlay.querySelector("#tour-close").addEventListener("click", stop);
    prevBtn.addEventListener("click", () => go(-1));
    nextBtn.addEventListener("click", () => go(1));
    pauseBtn.addEventListener("click", togglePause);
  }

  function setPaused(next) {
    paused = next;
    if (pauseBtn) pauseBtn.textContent = paused ? tr("Reprendre") : tr("Pause");
    if (paused) clearAuto();
    else scheduleAuto();
  }

  function togglePause() {
    setPaused(!paused);
  }

  function clearTrace() {
    document.querySelectorAll(".edge-tour-trace, .edge-tour-active").forEach((el) => {
      el.classList.remove("edge-tour-trace", "edge-tour-active");
      el.style.removeProperty("stroke-dasharray");
      el.style.removeProperty("stroke-dashoffset");
      el.style.removeProperty("transition");
    });
    document.querySelectorAll(".hz-node.is-tour-focus, .hz-node.is-tour-near").forEach((el) => {
      el.classList.remove("is-tour-focus", "is-tour-near");
    });
  }

  function findTourNode(id) {
    if (!id) return null;
    const card = document.querySelector(
      `.person-card[data-id="${CSS.escape(id)}"], .bridge-card[data-id="${CSS.escape(id)}"]`
    );
    return card?.closest(".hz-node") || document.querySelector(`.hz-node[data-id="${CSS.escape(id)}"]`);
  }

  function resolveNodePersonId(id) {
    const node = findTourNode(id);
    return node?.dataset?.id || id;
  }

  function applyFocusScale(id, scale) {
    const node = findTourNode(id);
    const key = resolveNodePersonId(id);
    if (!node) {
      if (scale <= 1.001) focusScaleById.delete(key);
      else focusScaleById.set(key, scale);
      return;
    }
    if (!Number.isFinite(scale) || scale <= 1.001) {
      node.style.removeProperty("--tour-focus-scale");
      node.classList.remove("is-tour-scaled");
      focusScaleById.delete(key);
      return;
    }
    node.style.setProperty("--tour-focus-scale", String(scale));
    node.classList.add("is-tour-scaled");
    focusScaleById.set(key, scale);
  }

  function clearFocusScales() {
    const keys = [...focusScaleById.keys()];
    keys.forEach((id) => applyFocusScale(id, 1));
    focusScaleById.clear();
    focusScaleBlendFrom = null;
    focusScaleFocusIds = [];
    document.querySelectorAll(".hz-node.is-tour-scaled").forEach((node) => {
      node.style.removeProperty("--tour-focus-scale");
      node.classList.remove("is-tour-scaled");
    });
  }

  function normalizeFocusIds(focusIds) {
    const list = Array.isArray(focusIds) ? focusIds : focusIds ? [focusIds] : [];
    return [...new Set(list.filter(Boolean).map((id) => resolveNodePersonId(id)))];
  }

  /**
   * Ideal local scale for the focused card at the current camera zoom.
   * Grows when zoomed out so on-screen width stays readable; capped by neighbours.
   */
  function computeIdealFocusScale(focusId, neighbourIds) {
    const t = tree();
    if (!t || !focusId) return 1;
    const box = t.cardScreenBox && t.cardScreenBox(focusId);
    if (!box || box.w < 1) return 1;
    const narrow = window.matchMedia("(max-width: 720px)").matches;
    const targetW = narrow ? FOCUS_TARGET_W_NARROW : FOCUS_TARGET_W_DESKTOP;
    let scale = Math.max(1, targetW / box.w);
    scale = Math.min(FOCUS_SCALE_CAP, scale);

    const focusCx = (box.left + box.right) / 2;
    const focusCy = (box.top + box.bottom) / 2;
    const focusR = Math.hypot(box.w / 2, box.h / 2);
    const others = (neighbourIds || []).filter((id) => id && id !== focusId);
    others.forEach((nid) => {
      const nb = t.cardScreenBox(nid);
      if (!nb) return;
      const nx = (nb.left + nb.right) / 2;
      const ny = (nb.top + nb.bottom) / 2;
      const dist = Math.hypot(nx - focusCx, ny - focusCy);
      if (dist < 1) {
        scale = 1;
        return;
      }
      const nearR = Math.hypot(nb.w / 2, nb.h / 2);
      const maxS = (dist - nearR - FOCUS_CLEAR_GAP_PX) / Math.max(1, focusR);
      if (Number.isFinite(maxS)) scale = Math.min(scale, Math.max(1, maxS));
    });
    return scale;
  }

  function beginFocusScaleBlend(focusIds) {
    focusScaleFocusIds = normalizeFocusIds(focusIds);
    if (prefersReduced() || !focusScaleFocusIds.length) {
      focusScaleBlendFrom = null;
      return;
    }
    const from = new Map(focusScaleById);
    focusScaleFocusIds.forEach((key) => {
      if (!from.has(key)) from.set(key, focusScaleById.get(key) || 1);
    });
    focusScaleBlendFrom = from;
  }

  /**
   * @param {string|string[]} focusIds
   * @param {string[]} neighbourIds
   * @param {number} [progress] eased 0…1; omit to snap
   */
  function updateFocusScale(focusIds, neighbourIds, progress) {
    const keys = normalizeFocusIds(focusIds);
    if (!keys.length) {
      clearFocusScales();
      return;
    }
    focusScaleFocusIds = keys;
    const keep = new Set(keys);
    const snap =
      progress == null ||
      prefersReduced() ||
      !focusScaleBlendFrom ||
      !Number.isFinite(progress) ||
      progress >= 1;

    if (snap) {
      [...focusScaleById.keys()].forEach((id) => {
        if (!keep.has(id)) applyFocusScale(id, 1);
      });
      keys.forEach((id) => {
        /* Other focus cards count as clearance neighbours too. */
        const others = [...new Set([...(neighbourIds || []), ...keys])].filter((x) => x !== id);
        applyFocusScale(id, computeIdealFocusScale(id, others));
      });
      if (progress == null || progress >= 1) focusScaleBlendFrom = null;
      return;
    }

    const e = Math.min(1, Math.max(0, progress));
    const ids = new Set([...focusScaleBlendFrom.keys(), ...keys]);
    ids.forEach((id) => {
      const from = focusScaleBlendFrom.get(id) || 1;
      let to = 1;
      if (keep.has(id)) {
        const others = [...new Set([...(neighbourIds || []), ...keys])].filter((x) => x !== id);
        to = computeIdealFocusScale(id, others);
      }
      applyFocusScale(id, from + (to - from) * e);
    });
  }

  function resolveDrawnIds(rawIds) {
    const t = tree();
    if (!t) return [];
    const geom = t.geom() || {};
    const drawn = new Set();
    (rawIds || []).forEach((id) => {
      if (!id) return;
      if (geom[id]) {
        drawn.add(id);
        return;
      }
      /* Spouse/kin chip without its own geom → frame the host card. */
      const el = document.querySelector(
        `.person-card[data-id="${CSS.escape(id)}"], .bridge-card[data-id="${CSS.escape(id)}"], [data-id="${CSS.escape(id)}"]`
      );
      const hostId = el?.closest(".hz-node")?.dataset?.id;
      if (hostId && geom[hostId]) drawn.add(hostId);
    });
    return [...drawn];
  }

  function clusterIds(focusId) {
    const t = tree();
    if (!t || !focusId) return [];
    const raw =
      typeof t.kinshipClusterIds === "function"
        ? [...t.kinshipClusterIds(focusId)]
        : typeof t.directNeighbourIds === "function"
          ? [...t.directNeighbourIds(focusId)]
          : [focusId];
    if (!raw.includes(focusId)) raw.push(focusId);
    const drawn = resolveDrawnIds(raw);
    const geom = t.geom() || {};
    if (!drawn.length && geom[focusId]) return [focusId];
    return drawn;
  }

  /** Explicit step.ids: frame and highlight exactly that set (all as focus). */
  function stepFocusIds(step) {
    if (Array.isArray(step?.ids) && step.ids.length) {
      const drawn = resolveDrawnIds(step.ids);
      return drawn.length ? drawn : [...step.ids];
    }
    return clusterIds(step?.id);
  }

  function paintVignette(x, y, r) {
    if (!vignette) return;
    vignetteDisplay = { x, y, r };
    vignette.style.setProperty("--tour-x", `${x}px`);
    vignette.style.setProperty("--tour-y", `${y}px`);
    vignette.style.setProperty("--tour-r", `${r}px`);
  }

  /** Expand a screen box around its centre by a local CSS scale factor. */
  function expandBoxByScale(box, scale) {
    if (!box || !(scale > 1.001)) return box;
    const cx = (box.left + box.right) / 2;
    const cy = (box.top + box.bottom) / 2;
    const halfW = ((box.right - box.left) / 2) * scale;
    const halfH = ((box.bottom - box.top) / 2) * scale;
    return {
      left: cx - halfW,
      top: cy - halfH,
      right: cx + halfW,
      bottom: cy + halfH,
      w: halfW * 2,
      h: halfH * 2,
    };
  }

  /** Screen-space target for the current cluster (moves as the camera pans). */
  function computeVignetteTarget(ids) {
    const t = tree();
    if (!t) return null;
    const list = Array.isArray(ids) ? ids : ids ? [ids] : [];
    const boxes = list
      .map((id) => {
        const raw = t.cardScreenBox && t.cardScreenBox(id);
        if (!raw) return null;
        const key = resolveNodePersonId(id);
        const s = focusScaleById.get(key) || focusScaleById.get(id) || 1;
        return expandBoxByScale(raw, s);
      })
      .filter(Boolean);
    if (!boxes.length) {
      const center = list[0] && t.cardScreenCenter(list[0]);
      if (!center) return { x: null, y: null, r: 120, fallback: true };
      const key = resolveNodePersonId(list[0]);
      const s = focusScaleById.get(key) || 1;
      const w = center.w * s;
      const h = center.h * s;
      return {
        x: center.x,
        y: center.y,
        r: Math.max(72, Math.max(w, h) * 0.95 + 36),
      };
    }
    let left = Infinity;
    let top = Infinity;
    let right = -Infinity;
    let bottom = -Infinity;
    boxes.forEach((box) => {
      left = Math.min(left, box.left);
      top = Math.min(top, box.top);
      right = Math.max(right, box.right);
      bottom = Math.max(bottom, box.bottom);
    });
    const cx = (left + right) / 2;
    const cy = (top + bottom) / 2;
    const halfW = (right - left) / 2;
    const halfH = (bottom - top) / 2;
    return {
      x: cx,
      y: cy,
      r: Math.max(88, Math.hypot(halfW, halfH) + 52),
    };
  }

  function applyVignetteFallback() {
    if (!vignette) return;
    vignetteDisplay = null;
    vignette.style.setProperty("--tour-x", "50%");
    vignette.style.setProperty("--tour-y", "42%");
    vignette.style.setProperty("--tour-r", "120px");
  }

  /**
   * Paint the vignette for `ids`.
   * @param {string[]|string} ids
   * @param {number} [progress] eased 0…1 from the camera tick; omit to snap to target
   */
  function updateVignette(ids, progress) {
    if (!vignette) return;
    const target = computeVignetteTarget(ids);
    if (!target) return;
    if (target.fallback) {
      applyVignetteFallback();
      return;
    }

    const snap =
      progress == null ||
      prefersReduced() ||
      !vignetteBlendFrom ||
      !Number.isFinite(progress) ||
      progress >= 1;

    if (snap) {
      paintVignette(target.x, target.y, target.r);
      if (progress == null || progress >= 1) vignetteBlendFrom = null;
      return;
    }

    const e = Math.min(1, Math.max(0, progress));
    const from = vignetteBlendFrom;
    paintVignette(
      from.x + (target.x - from.x) * e,
      from.y + (target.y - from.y) * e,
      from.r + (target.r - from.r) * e
    );
  }

  /** Capture the painted vignette so the next camera move eases from here. */
  function beginVignetteBlend() {
    if (vignetteDisplay && !prefersReduced()) {
      vignetteBlendFrom = { ...vignetteDisplay };
    } else {
      vignetteBlendFrom = null;
    }
  }

  function highlightCluster(focusIds, ids, { allFocus = false } = {}) {
    document.querySelectorAll(".hz-node.is-tour-focus, .hz-node.is-tour-near").forEach((el) => {
      el.classList.remove("is-tour-focus", "is-tour-near");
    });
    const focuses = new Set(
      Array.isArray(focusIds) ? focusIds.filter(Boolean) : focusIds ? [focusIds] : []
    );
    const mark = (id, focus) => {
      const card = document.querySelector(
        `.person-card[data-id="${CSS.escape(id)}"], .bridge-card[data-id="${CSS.escape(id)}"]`
      );
      const node = card?.closest(".hz-node") || document.querySelector(`.hz-node[data-id="${CSS.escape(id)}"]`);
      if (!node) return;
      if (focus) {
        node.classList.add("is-tour-focus");
        node.classList.remove("is-tour-near");
      } else if (!node.classList.contains("is-tour-focus")) {
        node.classList.add("is-tour-near");
      }
    };
    (ids || []).forEach((id) => {
      if (allFocus || focuses.has(id)) mark(id, true);
      else mark(id, false);
    });
    focuses.forEach((id) => mark(id, true));
  }

  function highlightCard(id) {
    highlightCluster(id, [id]);
  }

  /**
   * Free band inside the tree viewport, in viewport-local pixels: below the sticky
   * header, left of the person drawer, above the tour panel, with a little margin.
   */
  function panelInset() {
    const vp = viewport.getBoundingClientRect();
    const narrow = window.matchMedia("(max-width: 720px)").matches;
    const margin = narrow ? 10 : 14;

    let freeTop = vp.top;
    let freeBottom = vp.bottom;
    let freeLeft = vp.left;
    let freeRight = vp.right;

    const header = document.querySelector(".site-header");
    if (header) {
      const hr = header.getBoundingClientRect();
      freeTop = Math.max(freeTop, hr.bottom);
    }

    const chrome = document.querySelector(".tree-toolbar");
    if (chrome) {
      const cr = chrome.getBoundingClientRect();
      if (cr.bottom > freeTop && cr.top < vp.bottom) {
        freeTop = Math.max(freeTop, cr.bottom);
      }
    }

    if (panelShell && !panelShell.closest("[hidden]")) {
      const pr = panelShell.getBoundingClientRect();
      if (pr.width > 0 && pr.height > 0 && pr.top < freeBottom && pr.bottom > freeTop) {
        freeBottom = Math.min(freeBottom, pr.top);
      }
    }

    const drawer = document.querySelector(".tree-drawer");
    if (drawer) {
      const dr = drawer.getBoundingClientRect();
      const sideBySide = dr.left >= vp.left + vp.width * 0.4 && dr.top < vp.bottom - 40;
      if (sideBySide && dr.width > 40) {
        freeRight = Math.min(freeRight, dr.left);
      } else if (narrow && drawer.classList.contains("is-open") && dr.top < freeBottom && dr.bottom > freeTop && dr.height > 40) {
        freeBottom = Math.min(freeBottom, dr.top);
      }
    }

    freeTop += margin;
    freeBottom -= margin;
    freeLeft += margin;
    freeRight -= margin;

    if (freeBottom - freeTop < 120) {
      freeBottom = freeTop + 120;
    }
    if (freeRight - freeLeft < 120) {
      freeRight = freeLeft + 120;
    }

    return {
      top: Math.max(0, Math.round(freeTop - vp.top)),
      left: Math.max(0, Math.round(freeLeft - vp.left)),
      right: Math.max(0, Math.round(vp.right - freeRight)),
      bottom: Math.max(0, Math.round(vp.bottom - freeBottom)),
    };
  }

  function freeRectScreen() {
    const inset = panelInset();
    const vp = viewport.getBoundingClientRect();
    return {
      left: vp.left + inset.left,
      top: vp.top + inset.top,
      right: vp.right - inset.right,
      bottom: vp.bottom - inset.bottom,
    };
  }

  function camDuration(base) {
    if (prefersReduced()) return 0;
    return base;
  }

  function traceEdge(fromId, toId) {
    const t = tree();
    if (!t || !fromId || !toId) return Promise.resolve();
    const path = t.findSpineEdge(fromId, toId);
    if (!path) return Promise.resolve();
    path.classList.add("edge-tour-active", "edge-tour-trace");
    const len = path.getTotalLength ? path.getTotalLength() : 400;
    path.style.strokeDasharray = String(len);
    path.style.strokeDashoffset = String(len);
    path.getBoundingClientRect();
    const ms = camDuration(TRACE_MS);
    return new Promise((resolve) => {
      const done = () => {
        path.style.strokeDashoffset = "0";
        resolve();
      };
      if (ms === 0) {
        done();
        return;
      }
      requestAnimationFrame(() => {
        path.style.transition = `stroke-dashoffset ${ms}ms ease-in-out`;
        path.style.strokeDashoffset = "0";
        setTimeout(done, ms + 40);
      });
    });
  }

  function fillStep(step, i, total) {
    progressEl.textContent = tr("Étape {n} sur {total}")
      .replace("{n}", String(i + 1))
      .replace("{total}", String(total));
    titleEl.textContent = pick(step.title);
    bodyEl.textContent = pick(step.body);
    const linkText = pick(step.link);
    linkEl.textContent = linkText;
    linkEl.hidden = !linkText;
    prevBtn.disabled = i <= 0;
    nextBtn.textContent = i >= total - 1 ? tr("Terminer") : tr("Suivant");
    if (panel) panel.scrollTop = 0;
  }

  function ensureTreeInView() {
    const target = document.querySelector(".tree-app") || viewport;
    if (!target) return Promise.resolve();
    const header = document.querySelector(".site-header");
    const headerH = header ? header.getBoundingClientRect().height : 0;
    const topGap = Math.max(12, Math.round(headerH + 8));
    const rect = target.getBoundingClientRect();
    if (rect.top < topGap || rect.bottom > window.innerHeight) {
      const y = window.scrollY + rect.top - topGap;
      /* Instant scroll so the free-rect measurement matches the settled page. */
      window.scrollTo({ top: Math.max(0, y), behavior: "auto" });
    }
    return new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  }

  async function showStep(i, { animateFrom } = {}) {
    const t = tree();
    const steps = tourData.steps;
    if (!t || !steps[i]) return;
    const token = ++stepToken;
    clearAuto();
    clearTrace();
    index = i;
    const step = steps[i];
    const prevStep = i > 0 ? steps[i - 1] : null;
    const prevId = prevStep?.id || null;
    const explicitIds = Array.isArray(step.ids) && step.ids.length;
    const selectId = explicitIds ? step.ids[0] : step.id;
    fillStep(step, i, steps.length);
    /* Neighbour dimming would hide multi-focus cards (e.g. Jean + Pierre). */
    if (typeof t.clearTreeFocus === "function") t.clearTreeFocus();
    if (selectId) t.select(selectId);
    if (typeof t.clearTreeFocus === "function") t.clearTreeFocus();
    const ids = stepFocusIds(step);
    const scaleFocusIds = explicitIds ? ids : [step.id];
    highlightCluster(explicitIds ? ids : step.id, ids, { allFocus: !!explicitIds });
    await ensureTreeInView();
    if (token !== stepToken) return;

    const narrow = window.matchMedia("(max-width: 720px)").matches;
    /* Camera always eases, including Précédent / left arrow. */
    const duration = camDuration(CAM_MS);
    /* Ease vignette + focus scale with the camera when a prior step left painted state. */
    beginVignetteBlend();
    beginFocusScaleBlend(scaleFocusIds);
    const onCamTick = (eased) => {
      /* Focus scale eases whenever we captured a blend origin (incl. first step from 1). */
      updateFocusScale(scaleFocusIds, ids, focusScaleBlendFrom ? eased : undefined);
      updateVignette(ids, vignetteBlendFrom ? eased : undefined);
    };
    const fitOpts = {
      inset: panelInset(),
      pad: narrow ? FIT_PAD_NARROW : FIT_PAD_DESKTOP,
      minScale: narrow ? TOUR_MIN_SCALE_NARROW : TOUR_MIN_SCALE,
      maxScale: narrow ? TOUR_MAX_SCALE_NARROW : TOUR_MAX_SCALE,
      onTick: onCamTick,
    };

    if (typeof t.animateFitIds === "function" && ids.length) {
      await t.animateFitIds(ids, duration, fitOpts);
    } else {
      await t.animatePanTo(selectId, narrow ? 1.05 : 1.15, duration, {
        biasX: 0.5,
        biasY: narrow ? 0.3 : 0.34,
        onTick: onCamTick,
      });
    }
    if (token !== stepToken) return;
    updateFocusScale(scaleFocusIds, ids);
    updateVignette(ids);
    highlightCluster(explicitIds ? ids : step.id, ids, { allFocus: !!explicitIds });

    if (animateFrom && prevId && selectId && !explicitIds) {
      await traceEdge(prevId, selectId);
      if (token !== stepToken) return;
    }
    scheduleAuto();
  }

  function go(delta) {
    if (!active || !tourData) return;
    const steps = tourData.steps;
    const next = index + delta;
    if (next < 0) return;
    if (next >= steps.length) {
      stop();
      return;
    }
    showStep(next, { animateFrom: delta > 0 });
  }

  async function start() {
    try {
      buildUi();
      overlay.setAttribute("aria-label", tr(current.name));
      overlay.querySelector(".lineage-tour-kicker").textContent = tr(current.name);
      await loadTour();
      const t = await waitTree();
      if (!t) return;
      savedView = t.getView();
      savedLineMode = false;
      t.setSpineLineMode(current.mode);
      // Let the tree reflow spine cards before camera work.
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      await ensureTreeInView();
      await new Promise((r) => setTimeout(r, 120));
      active = true;
      paused = false;
      setPaused(false);
      index = 0;
      overlay.hidden = false;
      document.body.classList.add("is-lineage-tour");
      app.classList.add("is-lineage-tour");
      current.btn.setAttribute("aria-pressed", "true");
      await showStep(0, { animateFrom: false });
    } catch (err) {
      console.error(err);
      stop();
    }
  }

  /** Test/debug: free rect + highlighted card boxes (screen coordinates). */
  window.PingonLineageTour = {
    freeRect: () => freeRectScreen(),
    clusterIds,
    stepFocusIds,
    index: () => index,
    active: () => active,
    vignetteDisplay: () => (vignetteDisplay ? { ...vignetteDisplay } : null),
    focusScale: () => {
      if (!focusScaleFocusIds.length) return 1;
      return focusScaleById.get(focusScaleFocusIds[0]) || 1;
    },
    focusScaleById: () => Object.fromEntries(focusScaleById),
  };

  function stop() {
    stepToken += 1;
    clearAuto();
    clearTrace();
    clearFocusScales();
    active = false;
    paused = false;
    vignetteDisplay = null;
    vignetteBlendFrom = null;
    if (overlay) overlay.hidden = true;
    document.body.classList.remove("is-lineage-tour");
    app.classList.remove("is-lineage-tour");
    current.btn.setAttribute("aria-pressed", "false");
    const t = tree();
    if (t) {
      t.cancelPanAnim();
      t.setSpineLineMode(false);
      if (savedView) t.setView(savedView);
      else t.fit();
    }
  }

  function onKeyDown(ev) {
    if (!active) return;
    if (ev.key === "Escape") {
      ev.preventDefault();
      stop();
      return;
    }
    if (ev.key === "ArrowRight" || ev.key === "ArrowDown") {
      ev.preventDefault();
      go(1);
      return;
    }
    if (ev.key === "ArrowLeft" || ev.key === "ArrowUp") {
      ev.preventDefault();
      go(-1);
      return;
    }
    if (ev.key === " " || ev.code === "Space") {
      /* Capture: always advance, never also activate a focused tour control. */
      ev.preventDefault();
      ev.stopPropagation();
      go(1);
      return;
    }
    if (ev.key === "p" || ev.key === "P") {
      ev.preventDefault();
      togglePause();
    }
  }

  function onKeyUp(ev) {
    if (!active) return;
    if (ev.key === " " || ev.code === "Space") {
      ev.preventDefault();
      ev.stopPropagation();
    }
  }

  TOURS.forEach((tour) => {
    tour.btn.addEventListener("click", () => {
      const same = tour === current;
      if (active) {
        stop();
        if (same) return;
      }
      current = tour;
      start();
    });
  });
  /* Space in capture so it wins over focused buttons; other keys bubble. */
  window.addEventListener("keydown", onKeyDown, true);
  window.addEventListener("keyup", onKeyUp, true);
  window.addEventListener("resize", () => {
    if (!active || !tourData?.steps[index]) return;
    const step = tourData.steps[index];
    const explicitIds = Array.isArray(step.ids) && step.ids.length;
    const ids = stepFocusIds(step);
    updateFocusScale(explicitIds ? ids : [step.id], ids);
    updateVignette(ids);
  });
})();
