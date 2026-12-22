(() => {
  const btn = document.getElementById("btn-lineage-tour");
  const app = document.querySelector(".tree-app");
  const viewport = document.getElementById("tree-viewport");
  if (!btn || !app || !viewport) return;

  const AUTO_MS = 11000;
  const PAN_MS = 1100;
  const TRACE_MS = 900;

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
  let panel = null;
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
    if (tourData) return tourData;
    const res = await fetch("data/lineage-tour.json", { cache: "no-store" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    tourData = await res.json();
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
    });
    document.querySelectorAll(".hz-node.is-tour-focus").forEach((el) => el.classList.remove("is-tour-focus"));
  }

  function updateVignette(id) {
    const t = tree();
    if (!vignette || !t) return;
    const center = t.cardScreenCenter(id);
    if (!center) {
      vignette.style.setProperty("--tour-x", "50%");
      vignette.style.setProperty("--tour-y", "42%");
      vignette.style.setProperty("--tour-r", "120px");
      return;
    }
    const r = Math.max(72, Math.max(center.w, center.h) * 0.95 + 36);
    vignette.style.setProperty("--tour-x", `${center.x}px`);
    vignette.style.setProperty("--tour-y", `${center.y}px`);
    vignette.style.setProperty("--tour-r", `${r}px`);
  }

  function highlightCard(id) {
    document.querySelectorAll(".hz-node.is-tour-focus").forEach((el) => el.classList.remove("is-tour-focus"));
    const card = document.querySelector(`.person-card[data-id="${CSS.escape(id)}"], .bridge-card[data-id="${CSS.escape(id)}"]`);
    card?.closest(".hz-node")?.classList.add("is-tour-focus");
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
    return new Promise((resolve) => {
      const done = () => {
        path.style.strokeDashoffset = "0";
        resolve();
      };
      requestAnimationFrame(() => {
        path.style.transition = `stroke-dashoffset ${TRACE_MS}ms ease-in-out`;
        path.style.strokeDashoffset = "0";
        setTimeout(done, TRACE_MS + 40);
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

  function focusBias() {
    const narrow = window.matchMedia("(max-width: 720px)").matches;
    // Keep the card in the upper band so the bottom panel does not cover it.
    return { biasX: 0.5, biasY: narrow ? 0.28 : 0.32 };
  }

  function ensureTreeInView() {
    const target = document.querySelector(".tree-app") || viewport;
    if (!target) return;
    const rect = target.getBoundingClientRect();
    const topGap = 12;
    if (rect.top < topGap || rect.bottom > window.innerHeight) {
      const y = window.scrollY + rect.top - topGap;
      window.scrollTo({ top: Math.max(0, y), behavior: "smooth" });
    }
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
    const prevId = i > 0 ? steps[i - 1].id : null;
    fillStep(step, i, steps.length);
    t.select(step.id);
    highlightCard(step.id);
    ensureTreeInView();

    const narrow = window.matchMedia("(max-width: 720px)").matches;
    const scale = narrow ? 1.12 : 1.22;
    const bias = focusBias();
    if (animateFrom && prevId) {
      await t.animatePanTo(step.id, scale, PAN_MS, bias);
      if (token !== stepToken) return;
      updateVignette(step.id);
      await traceEdge(prevId, step.id);
    } else {
      await t.animatePanTo(step.id, scale, Math.min(PAN_MS, 700), bias);
    }
    if (token !== stepToken) return;
    updateVignette(step.id);
    highlightCard(step.id);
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
      await loadTour();
      const t = await waitTree();
      if (!t) return;
      savedView = t.getView();
      savedLineMode = false;
      t.setSpineLineMode(true);
      // Let the tree reflow spine cards before camera work.
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      ensureTreeInView();
      await new Promise((r) => setTimeout(r, 280));
      active = true;
      paused = false;
      setPaused(false);
      index = 0;
      overlay.hidden = false;
      document.body.classList.add("is-lineage-tour");
      app.classList.add("is-lineage-tour");
      btn.setAttribute("aria-pressed", "true");
      await showStep(0, { animateFrom: false });
    } catch (err) {
      console.error(err);
      stop();
    }
  }

  function stop() {
    stepToken += 1;
    clearAuto();
    clearTrace();
    active = false;
    paused = false;
    if (overlay) overlay.hidden = true;
    document.body.classList.remove("is-lineage-tour");
    app.classList.remove("is-lineage-tour");
    btn.setAttribute("aria-pressed", "false");
    const t = tree();
    if (t) {
      t.cancelPanAnim();
      t.setSpineLineMode(false);
      if (savedView) t.setView(savedView);
      else t.fit();
    }
  }

  function onKey(ev) {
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
      ev.preventDefault();
      go(1);
      return;
    }
    if (ev.key === "p" || ev.key === "P") {
      ev.preventDefault();
      togglePause();
    }
  }

  btn.addEventListener("click", () => {
    if (active) stop();
    else start();
  });
  window.addEventListener("keydown", onKey);
  window.addEventListener("resize", () => {
    if (active && tourData?.steps[index]) updateVignette(tourData.steps[index].id);
  });
})();
