(() => {
  const D = window.PingonDates;
  const stage = document.getElementById("tree-canvas");
  const drawer = document.getElementById("tree-drawer");
  const searchInput = document.getElementById("tree-search");
  const branchChips = document.getElementById("branch-chips");
  const statusEl = document.getElementById("tree-status");
  const conflictBox = document.getElementById("date-conflicts");
  const viewport = document.getElementById("tree-viewport");

  if (!stage || !drawer || !D) return;

  const CARD_W = 168;
  const CARD_H = 50;
  const BRIDGE_H = 76;
  const SPOUSE_H = 28;
  const MARRIAGE_LINK_H = 14;
  // Timeline layout: wider centuries so nearby years sit side by side.
  // PX is live — the timeline slider changes it and reflows without leaving dates.
  // Vertical order is swimlanes by kind, then reserved rows by lineage.
  // A missing person in a year leaves that row empty; later cards do not pack upward.
  // Related Picon / Pignone cards stay in one compact band, not distant family clusters.
  const ROW = 74;
  const PX_MIN = 6;
  const PX_MAX = 28;
  const PX_DEFAULT = 16;
  let PX = PX_DEFAULT;
  // Timeline origin before the earliest onomastic cards (Bino / Becco, Ve–VIe s.).
  const YEAR0 = 430;
  const MIN_DX = 328;
  const PAD_X = 36;
  const PAD_Y = 40;
  // Soft gaps for edge routing only. Vertical packing uses hard box tests so nearby
  // years can share a row instead of cascading into deep columns.
  const CARD_GAP_X = 8;
  const CARD_GAP_Y = 42;
  const PACK_STEP = 92;
  const STACK_GAP = 42;
  const PACK_GAP_X = 2;
  /** Air between swimlane bands (Begnins, Bégon, Picon, maison, Pignone). */
  const LANE_BAND_GAP = 52;
  const LANE_LABEL_H = 18;

  const STATUS_DRAW = {
    acte: { dash: "", color: "#1e3d6e", width: 3.2, label: "" },
    "arret": { dash: "", color: "#8f7328", width: 3.1, label: "" },
    tradition: { dash: "1.2 3.4", color: "#1e3d6e", width: 1.8, label: "" },
    "collige": { dash: "1.2 3.4", color: "#1e3d6e", width: 1.8, label: "" },
    /* Filiation proposed by a historian from the witnesses of the deeds. */
    historien: { dash: "1.2 3.4", color: "#1e3d6e", width: 1.8, label: "" },
    /* Same name or same office, no kinship stated. */
    rapprochement: { dash: "1.2 3.4", color: "#7a6a3a", width: 1.8, label: "" },
    // Non-filiation ties (distinct width / colour / dash from filiation & marriage).
    /* A branch hands its arms or lands to another branch of the house. */
    transmission: { dash: "", color: "#b0302a", width: 4.4, label: "" },
    reconnaissance: { dash: "2 5", color: "#b0302a", width: 2.8, label: "" },
    donation: { dash: "", color: "#4f6b3c", width: 2.55, label: "" },
    legs: { dash: "5 3", color: "#6a7a3e", width: 2.15, label: "" },
    kinship: { dash: "3 2.6", color: "#7a4558", width: 1.65, label: "" },
    office: { dash: "2.2 2.4", color: "#2f6a7a", width: 2.05, label: "" },
    chapel: { dash: "6 2 1.4 2", color: "#8a5a28", width: 1.85, label: "" },
    patronage: { dash: "1.4 2.4 4 2.4", color: "#5c6d86", width: 1.75, label: "" },
    "acte-nomme": { dash: "7 2.8", color: "#2a5a5a", width: 1.95, label: "" },
    /* Pingon ↔ Pignone house links: a lighter blue, distinct from filiation navy. */
    "liaison-pignone": { dash: "2.6 2.4", color: "#3d9fd6", width: 3.6, label: "" },
  };

  const STATUS_LABEL = {
    acte: "Acte",
    "arret": "Arrêt de 1779",
    tradition: "Tradition familiale",
    "collige": "Sources familiales",
    historien: "Reconstitué par un historien",
    rapprochement: "Rapprochement",
    transmission: "Transmission",
    reconnaissance: "Reconnaissance",
    donation: "Donation",
    legs: "Legs / testament",
    kinship: "Parenté nommée",
    office: "Office / succession",
    chapel: "Chapelle",
    patronage: "Appui",
    "acte-nomme": "Acte nommé",
    "liaison-pignone": "Lien Pingon et Pignone",
  };

  const TIE_KINDS = new Set(["transmission", "reconnaissance", "donation", "legs", "kinship", "office", "chapel", "patronage", "acte", "acte-nomme"]);

  /* Dark-blue line: agnatic ancestors who transmit the house to living Pingons,
     plus those living Pingons. pont-1437-1644 stays so the dotted continuity
     card and its edges remain on that track across the 1437–1644 gap. */
  const SPINE = [
    "henry-aix-1225",
    "nicolas-aix",
    "bermond-aix-1332",
    "pierre-damoiseau",
    "francois-1424",
    "antoine-fils-francois",
    "pont-1437-1644",
    "jean-aranc-1644",
    "jean-antoine-pingon",
    "etienne-pingon",
    "claude-alexis-pere",
    "joseph-mollie",
    "claude-francois",
    "augustin-1761",
    "jean-marie",
    "jean-louis",
    "jean-aime",
    "clement",
    "pierre-joseph",
    "claude-pj",
    "pierre-1952",
    "jean-1952",
    "anne-pierre",
    "julia-pierre",
    "laureline",
    "louis-jean",
    "charles-jean",
    "hugues",
    "maurice",
    "yannick-micheline",
    "pascal",
    "pierre-1992",
  ];

  /** Filter chips: one short label per group of branch ids (person pills keep full branch labels). */
  /**
   * Swimlane bands, left-to-right reading stays the timeline.
   * Connected kinds sit next to each other: Picon beside Aix, Pignone beside the house.
   * The house stays one band so the spine keeps a single row when the branch name changes.
   */
  const SWIM_BANDS = [
    { id: "begnins", label: "Begnins", color: "#4a6741", branches: ["binningi-begnins"] },
    {
      id: "begon",
      label: "Bégon",
      color: "#6b4c2a",
      branches: ["begon-paris", "forstemann-attestations", "begon-asti", "begon-cluny-savigny", "begon-blois"],
    },
    {
      id: "picon",
      label: "Picon",
      color: "#5c4a6a",
      branches: [
        "seigneurs-picon",
        "dauphine-piconis",
        "aix-picono-witnesses",
        "picon-savone",
        "picco-houses",
        "piemont-pinzonus",
      ],
    },
    { id: "bingen", label: "Bingen", color: "#7a6a3a", branches: ["bingen-pinguia"] },
    {
      id: "maison",
      label: "Maison de Pingon",
      color: "#1e3d6e",
      branches: ["savoy-tradition", "aranc-medieval", "savoy", "dole", "aranc", "collateral"],
    },
    { id: "pignone", label: "Pignone", color: "#2f6f5e", branches: ["pignone-del-carretto"] },
  ];

  const FILTER_GROUPS = [
    { id: "begnins", label: "Begnins", branches: ["binningi-begnins"] },
    { id: "bingen", label: "Bingen", branches: ["bingen-pinguia"] },
    {
      id: "begon",
      label: "Bégon",
      branches: [
        "begon-paris",
        "forstemann-attestations",
        "begon-asti",
        "begon-cluny-savigny",
        "begon-blois",
      ],
    },
    {
      id: "picon",
      label: "Picon",
      branches: [
        "seigneurs-picon",
        "dauphine-piconis",
        "aix-picono-witnesses",
        "picon-savone",
        "picco-houses",
        "piemont-pinzonus",
      ],
    },
    { id: "aix", label: "Aix", branches: ["savoy-tradition"] },
    { id: "savoie", label: "Savoie", branches: ["savoy"] },
    { id: "cusy", label: "Cusy", branches: [], cusy: true },
    { id: "aranc", label: "Aranc", branches: ["aranc-medieval", "aranc", "collateral"] },
    { id: "dole", label: "Dôle", branches: ["dole"] },
    { id: "pignone", label: "Pignone", branches: ["pignone-del-carretto"] },
  ];

  /** Name parallels start dimmed; the house chips start lit. */
  const DEFAULT_OFF_GROUPS = new Set(["begnins", "bingen", "begon", "picon"]);

  /** Cadet branch written on the Cusy memoir, folios 183r and 183v. */
  const CUSY_MEMOIR_IDS = [
    "pierre-chambellan-1488",
    "aymee-mestral",
    "edouard-pingon",
    "marie-motte-curtilles",
    "pierre-fils-edouard",
    "jeannette-pingon-chabert",
    "charles-chabert",
    "n-bonivard",
    "jean-fils-edouard",
    "antoine-pavie",
    "augustin-mestral-1537",
    "perrine-galoise",
    "anthoine-milliaret",
    "janus-milliaret",
  ];

  const MERGED = {
    "pierre-ayeul-malte": "pierre-secretaire",
    "antoine-francois-annecy-clouterie": "antoine-francois-annecy",
    "claude-agathe-pere": "claude-fils-alexis",
    "jean-pigoz": "jean-aranc-1644",
    "felix-pigoz": "felix-pingon",
    "symond-pingonis-1465": "symond-pingon-1465",
  };

  /** @type {any} */
  let data = null;
  let passages = {};
  /** @type {Record<string, any>} */
  let byId = {};
  /** @type {Record<string, any>} */
  let bridgeById = {};
  /** @type {Set<string>} */
  let activeBranches = new Set();
  let cusyOn = true;
  /** @type {Set<string>} */
  let cusyMembers = new Set();
  /** @type {Set<string>} */
  let focusSet = new Set();
  let selectedId = null;
  /** false, "line" (direct line) or "transmission" (how the house passes between branches). */
  let lineMode = false;
  let transmissionSet = new Set();
  /** First paint streams cards left→right; later re-renders paint at once. */
  let treePaintDone = false;
  /** @type {number|null} */
  let treePaintRaf = null;
  /** After the first card click, quiet non-neighbours on selection. */
  let neighbourFocusActive = false;
  let selectionCleared = false;
  let syncingFromMap = false;
  /** @type {Record<string, any>} */
  let geom = {};
  let layoutModel = null;
  /** @type {{ id: string, label: string, color: string, top: number, bottom: number }[]} */
  let layoutLanes = [];

  const MIN_SCALE = 0.08;
  const MAX_SCALE = 3.2;

  let view = { x: 24, y: 16, scale: 0.82 };
  let dragging = false;
  let dragOrigin = null;
  let panMoved = false;
  let panFromEmpty = false;
  /** @type {{ x: number, y: number }|null} */
  let panStart = null;
  /** @type {Map<number, { x: number, y: number }>} */
  const activePointers = new Map();
  /** @type {{ lastDist: number, lastMidX: number, lastMidY: number } | null} */
  let pinchState = null;

  function applyView() {
    stage.style.transform = `translate(${view.x}px, ${view.y}px) scale(${view.scale})`;
    stage.style.setProperty("--tree-scale", String(view.scale));
    const label = document.getElementById("zoom-label");
    if (label) label.textContent = `${Math.round(view.scale * 100)} %`;
    paintLaneLabels();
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
    if (!viewport) return;
    const rect = viewport.getBoundingClientRect();
    const px = cx == null ? rect.width / 2 : cx - rect.left;
    const py = cy == null ? rect.height / 2 : cy - rect.top;
    setScaleAt(px, py, view.scale * factor);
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

  function boundsOf(ids) {
    let minX = Infinity;
    let minY = Infinity;
    let maxX = 0;
    let maxY = 0;
    const list = ids || Object.keys(geom);
    list.forEach((id) => {
      const g = geom[id];
      if (!g) return;
      minX = Math.min(minX, g.x);
      minY = Math.min(minY, g.y);
      maxX = Math.max(maxX, g.x + g.w);
      maxY = Math.max(maxY, g.y + g.h);
    });
    if (!Number.isFinite(minX)) return { minX: 0, minY: 0, maxX: 800, maxY: 600 };
    return { minX, minY, maxX, maxY };
  }

  function fitIds(ids, maxScale) {
    if (!viewport) return;
    const next = computeFitView(ids, {
      pad: 36,
      minScale: MIN_SCALE,
      maxScale: maxScale || 1,
      inset: { top: 0, right: 0, bottom: 0, left: 0 },
      alignY: "top",
    });
    view.x = next.x;
    view.y = next.y;
    view.scale = next.scale;
    applyView();
  }

  function chipBoxFromModel(id) {
    if (!layoutModel || !id) return null;
    const hostIds = Object.keys(geom);
    for (let i = 0; i < hostIds.length; i += 1) {
      const hostId = hostIds[i];
      const host = geom[hostId];
      if (!host || bridgeById[hostId]) continue;
      const chips = chipsFor(hostId, layoutModel);
      let y = host.y + CARD_H;
      for (let c = 0; c < chips.length; c += 1) {
        const chip = chips[c];
        if (chip.role === "spouse") y += MARRIAGE_LINK_H;
        if (chip.id === id) return { x: host.x, y, w: CARD_W, h: SPOUSE_H, main: host.main };
        y += SPOUSE_H;
      }
    }
    return null;
  }

  function boxFromDom(id) {
    if (!stage || !id) return null;
    const card = stage.querySelector(`.person-card[data-id="${CSS.escape(id)}"], .bridge-card[data-id="${CSS.escape(id)}"]`);
    if (!card) return null;
    const stageRect = stage.getBoundingClientRect();
    const cardRect = card.getBoundingClientRect();
    const scale = view.scale || 1;
    return {
      x: (cardRect.left - stageRect.left) / scale,
      y: (cardRect.top - stageRect.top) / scale,
      w: cardRect.width / scale,
      h: cardRect.height / scale,
    };
  }

  function nodeBox(id) {
    if (geom[id]) return geom[id];
    return boxFromDom(id) || chipBoxFromModel(id);
  }

  function panTo(id, scale) {
    const g = nodeBox(id);
    if (!g || !viewport) return;
    if (scale) view.scale = scale;
    const rect = viewport.getBoundingClientRect();
    view.x = rect.width / 2 - (g.x + g.w / 2) * view.scale;
    view.y = rect.height / 2 - (g.y + g.h / 2) * view.scale;
    applyView();
  }

  /** @type {number|null} */
  let panAnimRaf = null;

  function cancelPanAnim() {
    if (panAnimRaf != null) {
      cancelAnimationFrame(panAnimRaf);
      panAnimRaf = null;
    }
  }

  function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }

  /**
   * Fit a set of cards into the viewport, honouring insets (e.g. tour panel).
   * Scale goes as low as MIN_SCALE when needed so the whole cluster fits;
   * maxScale only caps zoom-in for tiny clusters.
   */
  function computeFitView(ids, opts) {
    const o = opts || {};
    const b = boundsOf(ids);
    const pad = o.pad != null ? o.pad : 48;
    const minScale = o.minScale != null ? o.minScale : MIN_SCALE;
    const maxScale = o.maxScale != null ? o.maxScale : 1.28;
    const inset = o.inset || {};
    const left = inset.left || 0;
    const top = inset.top || 0;
    const right = inset.right || 0;
    const bottom = inset.bottom || 0;
    const vpW = viewport ? viewport.clientWidth : 800;
    const vpH = viewport ? viewport.clientHeight : 600;
    const freeW = Math.max(64, vpW - left - right);
    const freeH = Math.max(64, vpH - top - bottom);
    const sw = Math.max(1, b.maxX - b.minX);
    const sh = Math.max(1, b.maxY - b.minY);
    const usableW = Math.max(48, freeW - pad * 2);
    const usableH = Math.max(48, freeH - pad * 2);
    const ideal = Math.min(usableW / sw, usableH / sh);
    const floor = Math.max(MIN_SCALE, minScale);
    const scale = clampScale(Math.min(maxScale, Math.max(floor, ideal)));
    const contentW = sw * scale;
    const contentH = sh * scale;
    const x = left + (freeW - contentW) / 2 - b.minX * scale;
    let y;
    if (o.alignY === "top") {
      y = top + pad - b.minY * scale;
    } else {
      // Centre in the free band; if content is taller than freeH (should be rare
      // after scale-to-fit), pin to the top of the free band so the header wins.
      if (contentH + pad * 2 <= freeH) {
        y = top + (freeH - contentH) / 2 - b.minY * scale;
      } else {
        y = top + pad - b.minY * scale;
      }
    }
    return { x, y, scale, bounds: b, freeW, freeH };
  }

  function animateViewTo(end, durationMs, onTick) {
    cancelPanAnim();
    if (!viewport || !end) return Promise.resolve();
    const start = { x: view.x, y: view.y, scale: view.scale };
    const endView = {
      x: end.x,
      y: end.y,
      scale: clampScale(end.scale),
    };
    const reduced = prefersReducedMotion();
    const duration = reduced ? 0 : Math.max(200, durationMs || 780);
    if (duration === 0) {
      view.x = endView.x;
      view.y = endView.y;
      view.scale = endView.scale;
      applyView();
      if (typeof onTick === "function") onTick(1);
      return Promise.resolve();
    }
    const t0 = performance.now();
    return new Promise((resolve) => {
      const tick = (now) => {
        const t = Math.min(1, (now - t0) / duration);
        const e = easeInOutCubic(t);
        view.x = start.x + (endView.x - start.x) * e;
        view.y = start.y + (endView.y - start.y) * e;
        view.scale = start.scale + (endView.scale - start.scale) * e;
        applyView();
        if (typeof onTick === "function") onTick(e);
        if (t < 1) {
          panAnimRaf = requestAnimationFrame(tick);
        } else {
          panAnimRaf = null;
          resolve();
        }
      };
      panAnimRaf = requestAnimationFrame(tick);
    });
  }

  function animateFitIds(ids, durationMs, opts) {
    const end = computeFitView(ids, opts);
    return animateViewTo(end, durationMs, opts && opts.onTick);
  }

  function animatePanTo(id, scale, durationMs, opts) {
    const g = nodeBox(id);
    if (!g || !viewport) return Promise.resolve();
    const rect = viewport.getBoundingClientRect();
    const endScale = scale != null ? clampScale(scale) : view.scale;
    const biasX = opts && opts.biasX != null ? opts.biasX : 0.5;
    const biasY = opts && opts.biasY != null ? opts.biasY : 0.5;
    const end = {
      scale: endScale,
      x: rect.width * biasX - (g.x + g.w / 2) * endScale,
      y: rect.height * biasY - (g.y + g.h / 2) * endScale,
    };
    return animateViewTo(end, durationMs, opts && opts.onTick);
  }

  function cardScreenCenter(id) {
    const g = nodeBox(id);
    if (!g || !viewport) return null;
    const rect = viewport.getBoundingClientRect();
    return {
      x: rect.left + view.x + (g.x + g.w / 2) * view.scale,
      y: rect.top + view.y + (g.y + g.h / 2) * view.scale,
      w: g.w * view.scale,
      h: g.h * view.scale,
    };
  }

  function cardScreenBox(id) {
    const g = nodeBox(id);
    if (!g || !viewport) return null;
    const rect = viewport.getBoundingClientRect();
    return {
      left: rect.left + view.x + g.x * view.scale,
      top: rect.top + view.y + g.y * view.scale,
      right: rect.left + view.x + (g.x + g.w) * view.scale,
      bottom: rect.top + view.y + (g.y + g.h) * view.scale,
      w: g.w * view.scale,
      h: g.h * view.scale,
    };
  }

  function findSpineEdge(fromId, toId) {
    if (!fromId || !toId) return null;
    const paths = [...stage.querySelectorAll("path.edge-spine, path.edge-bridge")];
    return (
      paths.find(
        (path) =>
          (path.dataset.edgeFrom === fromId && path.dataset.edgeTo === toId) ||
          (path.dataset.edgeFrom === toId && path.dataset.edgeTo === fromId)
      ) || null
    );
  }

  /* Last holder of each branch: with their fathers they draw every path of the house. */
  const TRANSMISSION_ENDS = [
    "magdeleine-aix-1566",
    "victor-amedee-pingon",
    "francois-duines",
    "gaspard-chanoine-lyon",
    "aime-vincent",
    "augustin-charles-dole",
  ];

  function buildTransmissionSet() {
    transmissionSet = new Set([...SPINE, "pont-dole"]);
    TRANSMISSION_ENDS.forEach((start) => {
      let person = byId[start];
      while (person && !transmissionSet.has(person.id)) {
        transmissionSet.add(person.id);
        person = byId[agnaticParentId(person)];
      }
    });
  }

  function setSpineLineMode(on) {
    lineMode = on ? (on === "transmission" ? "transmission" : "line") : false;
    applyAllFilters();
    renderChips();
    renderTree();
    window.dispatchEvent(new CustomEvent("pingon-tree-filter"));
  }

  function audit() {
    return data.dateAudit || {};
  }

  function inEnglish() {
    return window.PingonI18n && PingonI18n.lang === "en";
  }

  function tr(s) {
    return window.PingonI18n ? PingonI18n.tr(s) : s;
  }

  function readableLabel(s) {
    return tr(D.speakSource(s));
  }

  function escapeHtml(s) {
    return String(s ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function leadCap(text) {
    return String(text || "").replace(/^(\p{Ll})/u, (ch) => ch.toLocaleUpperCase("fr"));
  }

  function linkedText(raw, personId) {
    const text = String(raw || "").trim();
    if (!text) return "";
    const label = escapeHtml(leadCap(readableLabel(text)));
    let hit = window.PingonCite.resolve(text);
if (!hit || !hit.href) return label;
    const attrs = hit.external ? ` target="_blank" rel="noopener noreferrer"` : "";
    return `<a href="${escapeHtml(hit.href)}"${attrs}>${label}</a>`;
  }

  function displayName(p) {
    if (!p) return "";
    let given = String(p.given || "").trim();
    if (inEnglish() && p.id && window.PingonI18n) {
      const givenEn = PingonI18n.person(p.id, "given");
      if (givenEn) given = givenEn;
    }
    const family = String(p.family || "").trim();
    const part = p.particle ? `${p.particle} ` : "";
    const already = family && given.toLocaleLowerCase("fr").endsWith(family.toLocaleLowerCase("fr"));
    const name = already ? given : `${given} ${part}${family}`;
    return name.replace(/\s+/g, " ").trim();
  }

  function branchOf(id) {
    if (inEnglish()) {
      const text = PingonI18n.branch(id, "label");
      if (text) return text;
    }
    return (data.branches.find((b) => b.id === id) || {}).label || id;
  }

  function branchMeta(id) {
    return data.branches.find((b) => b.id === id) || { id, label: id, color: "#5a675f" };
  }

  /** Everyone stays on the canvas; branch chips only dim the rest. */
  function visible(p) {
    return !!p;
  }

  function allBranchesActive() {
    return !!(data && cusyOn && activeBranches.size >= (data.branches || []).length);
  }

  function personLit(person) {
    if (!person) return false;
    if (cusyMembers.has(person.id)) return cusyOn;
    return activeBranches.has(person.branch);
  }

  function defaultOffBranchIds() {
    const off = new Set();
    FILTER_GROUPS.forEach((group) => {
      if (!DEFAULT_OFF_GROUPS.has(group.id)) return;
      group.branches.forEach((id) => off.add(id));
    });
    return off;
  }

  function applyDefaultFilters() {
    const off = defaultOffBranchIds();
    activeBranches = new Set((data.branches || []).map((b) => b.id).filter((id) => !off.has(id)));
    cusyOn = true;
  }

  function applyAllFilters() {
    activeBranches = new Set((data.branches || []).map((b) => b.id));
    cusyOn = true;
  }

  function filtersAreDefault() {
    if (!data || !cusyOn || lineMode) return false;
    const off = defaultOffBranchIds();
    const branches = data.branches || [];
    if (activeBranches.size !== branches.length - [...off].filter((id) => branches.some((b) => b.id === id)).length) {
      return false;
    }
    return branches.every((b) => (off.has(b.id) ? !activeBranches.has(b.id) : activeBranches.has(b.id)));
  }

  function cusyText(person) {
    return `${person.place || ""} ${person.occupation || ""}`;
  }

  function buildCusyMembers() {
    const members = new Set();
    const add = (id) => {
      if (id && byId[id]) members.add(id);
    };
    (data.people || []).forEach((person) => {
      if (person.branch === "savoy" && /Cusy/.test(cusyText(person))) add(person.id);
    });
    add("emmanuel-philibert");
    CUSY_MEMOIR_IDS.forEach(add);
    const descend = ["emmanuel-philibert"];
    while (descend.length) {
      const id = descend.pop();
      const person = byId[id];
      if (!person) continue;
      (person.children || []).forEach((childId) => {
        if (members.has(childId)) return;
        add(childId);
        descend.push(childId);
      });
    }
    [...members].forEach((id) => {
      (byId[id].spouses || []).forEach(add);
    });
    cusyMembers = members;
  }

  function branchOfPerson(id) {
    const person = byId[id];
    return person ? person.branch : null;
  }

  /** True when a family-line filter is on and this id is outside the selection. */
  function branchDimmed(id) {
    if (!data || allBranchesActive()) return false;
    const person = byId[id];
    if (person) return !personLit(person);
    const bridge = bridgeById[id];
    if (!bridge) return false;
    const fromOk = personLit(byId[bridge.from]);
    const toOk = personLit(byId[bridge.to]);
    return !fromOk && !toOk;
  }

  function edgeBranchDimmed(fromId, toId) {
    if (!data || allBranchesActive()) return false;
    return branchDimmed(fromId) || branchDimmed(toId);
  }

  function raiseSelectedNode() {
    if (!stage) return;
    stage.querySelectorAll(".hz-node").forEach((node) => {
      const ids = [
        node.dataset.id,
        ...[...node.querySelectorAll("[data-id]")].map((el) => el.dataset.id),
      ].filter(Boolean);
      node.classList.toggle("is-raised", !!(selectedId && ids.includes(selectedId)));
    });
  }

  function setStatus(msg) {
    if (statusEl) statusEl.textContent = msg;
  }

  function isPingon(person) {
    /* Pingon house and the Pignone / Pignone del Carretto stem both count as the house line. */
    return /pingon|pignone/i.test(String((person && person.family) || ""));
  }

  function isAlly(person) {
    return !!person && !isPingon(person);
  }

  function armsCatalog() {
    return (data && data.armsCatalog) || {};
  }

  function armsEntries(person) {
    const ids = (person && person.arms) || [];
    if (!ids.length) return [];
    const cat = armsCatalog();
    return ids
      .map((id) => {
        const row = cat[id];
        if (!row || !row.src) return null;
        return { id, ...row };
      })
      .filter(Boolean);
  }

  function armsCaption(entry) {
    if (!entry) return "";
    const label = inEnglish() ? entry.labelEn || entry.label || "" : entry.label || "";
    const blazon = inEnglish() ? entry.blazonEn || entry.blazon || "" : entry.blazon || "";
    return [label, blazon].filter(Boolean).join(" · ");
  }

  function armsCardHtml(person) {
    const entries = armsEntries(person);
    if (!entries.length) return "";
    const imgs = entries
      .slice(0, 2)
      .map((entry) => {
        const alt = escapeHtml(armsCaption(entry) || entry.label || tr("Armoiries"));
        return `<img class="card-arms-img" src="${escapeHtml(entry.src)}" alt="${alt}" title="${alt}" width="18" height="20" loading="lazy" decoding="async" draggable="false" />`;
      })
      .join("");
    return `<span class="card-arms" aria-hidden="true">${imgs}</span>`;
  }

  function armsDrawerHtml(person) {
    const entries = armsEntries(person);
    if (!entries.length) return "";
    const figs = entries
      .map((entry) => {
        const label = inEnglish() ? entry.labelEn || entry.label || "" : entry.label || "";
        const blazon = inEnglish() ? entry.blazonEn || entry.blazon || "" : entry.blazon || "";
        const note = entry.note ? `<span class="arms-note">${escapeHtml(tr(entry.note))}</span>` : "";
        const alt = escapeHtml(label || tr("Armoiries"));
        return `<figure class="drawer-arms-fig">
          <img src="${escapeHtml(entry.src)}" alt="${alt}" loading="lazy" decoding="async" />
          <figcaption>
            <strong>${escapeHtml(label)}</strong>
            ${blazon ? `<span class="arms-blazon">${escapeHtml(blazon)}</span>` : ""}
            ${note}
          </figcaption>
        </figure>`;
      })
      .join("");
    return `<p class="section-title">${escapeHtml(tr("Armoiries"))}</p><div class="drawer-arms">${figs}</div>`;
  }

  function marriagesOf(p) {
    const out = [];
    for (const union of audit().unions || []) {
      if (!union.partners.includes(p.id)) continue;
      const otherId = union.partners.find((id) => id !== p.id);
      out.push({
        ...union,
        otherId,
        otherName: otherId && byId[otherId] ? displayName(byId[otherId]) : "",
      });
    }
    for (const item of (audit().marriages || {})[p.id] || []) {
      out.push({
        date: item.date,
        place: item.place || "",
        otherName: item.spouse,
        otherId: null,
        source: item.source,
        note: item.note || "",
        certainty: item.certainty || "",
        mentionedChildren: item.mentionedChildren || [],
      });
    }
    return out;
  }

  function spouseIds(p) {
    const ids = new Set(p.spouses || []);
    for (const union of marriagesOf(p)) {
      if (union.otherId) ids.add(union.otherId);
    }
    for (const other of data.people) {
      if ((other.spouses || []).includes(p.id)) ids.add(other.id);
    }
    return [...ids].filter((id) => byId[id]);
  }

  function evidenceLink(child, parentId) {
    const found = (child.parentLinks || []).find((link) => link.id === parentId);
    if (found) return found;
    return {
      id: parentId,
      status: "tradition",
      source: "Lien de la fiche.",
    };
  }

  function statusDraw(status) {
    return STATUS_DRAW[status] || STATUS_DRAW.tradition;
  }

  function lineCaption(label) {
    return String(label || "").trim();
  }

  function yearOfRaw(raw) {
    const key = D.birthKey(raw);
    return key ? key.y : null;
  }

  function floruitOf(p) {
    const years = [];
    [p.birth, p.death].forEach((raw) => {
      const y = yearOfRaw(raw);
      if (y) years.push(y);
    });
    marriagesOf(p).forEach((union) => {
      const y = yearOfRaw(union.date);
      if (y) years.push(y);
    });
    ((audit().cardEvents || {})[p.id] || []).forEach((item) => {
      const y = yearOfRaw(item.date);
      if (y) years.push(y);
    });
    if (!years.length && p.layoutYear) {
      const y = Number(p.layoutYear);
      if (y) years.push(y);
    }
    return years.length ? Math.min(...years) : null;
  }

  function lockedBirth(p) {
    /* Birth still orders siblings; omitCardBirth softens the timeline lock so
       layoutYear can place the card with undated siblings of the same generation. */
    if (p.omitCardBirth) return null;
    const key = D.birthKey(p.birth);
    if (!key || key.prec === "bound") return null;
    return key.y;
  }

  /**
   * Year that anchors a card on the horizontal timeline. Prefer a real birth,
   * then layoutYear (explicit placement for undated people). Marriage / death /
   * dateDisplay stay on the card flag via yearFlag — a marriage in the child's
   * birth year must not pin an undated parent on the same column.
   */
  function timelineYearOf(id) {
    const bridge = bridgeById[id];
    if (bridge) {
      const y = Number(bridge.layoutYear);
      return y || null;
    }
    const person = byId[id];
    if (!person) return null;
    if (!person.omitCardBirth) {
      const birth = D.birthKey(person.birth);
      if (birth && birth.prec === "republic") return birth.y;
      if (birth && birth.prec === "range") return birth.y;
      if (birth && birth.prec === "approx") return birth.y;
      if (birth && birth.prec !== "bound") return birth.y;
    }
    const layout = Number(person.layoutYear);
    if (layout) return layout;
    const marriageKey = marriagesOf(person)
      .map((union) => D.birthKey(union.date))
      .find((key) => key && key.prec !== "bound");
    if (marriageKey) return marriageKey.y;
    const death = D.birthKey(person.death);
    if (death) return death.y;
    if (person.dateDisplay) {
      const match = String(person.dateDisplay).match(/(\d{4})/);
      if (match) return +match[1];
    }
    return floruitOf(person);
  }

  /** About one generation: undated parents sit this many years before their earliest child. */
  const GENERATION_GAP = 20;

  function conflictFor(id) {
    return (audit().conflicts || []).filter((item) => item.personId === id);
  }

  function placesOf(p) {
    return (audit().places || {})[p.id] || {};
  }

  function deathText(p) {
    const refined = (audit().refine || {})[p.id];
    if (refined && refined.death) return D.formatDate(refined.death);
    return D.formatDate(p.death);
  }

  function birthText(p) {
    const recorded = D.formatDate(p.birth);
    const cal = (audit().calendar || {})[p.id];
    let text = recorded;
    if (cal && recorded && cal.gregorian) text = `${recorded}, ${tr("soit")} ${D.whenPhrase(cal.gregorian)}`;
    const extras = [];
    for (const item of conflictFor(p.id)) {
      if (!/naissance/i.test(item.question)) continue;
      for (const variant of item.variants) {
        const shown = D.formatDate(variant.value);
        if (!variant.value || shown === recorded || variant.value === p.birth || variant.value === recorded) continue;
        if (!extras.includes(shown)) extras.push(shown);
      }
    }
    if (extras.length) text = `${text || "—"} · ${tr("aussi")} ${extras.join(" · ")}`;
    return text;
  }

  function agnaticParentId(person) {
    const ids = (person.parents || []).filter((id) => byId[id] && visible(byId[id]));
    if (!ids.length) return null;
    const male = ids.find((id) => {
      const q = byId[id];
      return q.sex === "M" && /pingon|pignone/i.test(q.family || "");
    });
    return male || ids[0];
  }

  function knownBranchIds(ids) {
    const have = new Set((data.branches || []).map((b) => b.id));
    return ids.filter((id) => have.has(id));
  }

  function groupIsOn(group) {
    if (group.cusy) return cusyOn;
    const ids = knownBranchIds(group.branches);
    return ids.length > 0 && ids.every((id) => activeBranches.has(id));
  }

  function otherGroupOn(exceptId) {
    return FILTER_GROUPS.some((g) => g.id !== exceptId && groupIsOn(g));
  }

  /** Re-enable every branch in the filter group that owns this branch id. */
  function enableBranchGroup(branchId, personId) {
    if (!data) return;
    if (personId && cusyMembers.has(personId)) {
      cusyOn = true;
      return;
    }
    if (!branchId) return;
    const group = FILTER_GROUPS.find((g) => g.branches.includes(branchId));
    if (group) knownBranchIds(group.branches).forEach((id) => activeBranches.add(id));
    else activeBranches.add(branchId);
  }

  function revealPersonFilter(person) {
    if (!person) return;
    if (personLit(person)) return;
    enableBranchGroup(person.branch, person.id);
  }

  function syncActionChips() {
    const allBtn = document.getElementById("btn-all");
    const lineBtn = document.getElementById("btn-line");
    if (allBtn) allBtn.setAttribute("aria-pressed", String(filtersAreDefault()));
    if (lineBtn) lineBtn.setAttribute("aria-pressed", String(lineMode === "line"));
    const passBtn = document.getElementById("btn-transmission");
    if (passBtn) passBtn.setAttribute("aria-pressed", String(lineMode === "transmission"));
  }

  function renderChips() {
    if (!branchChips || !data) return;
    branchChips.querySelectorAll("[data-filter-group]").forEach((el) => el.remove());
    const frag = document.createDocumentFragment();
    FILTER_GROUPS.forEach((group) => {
      const ids = knownBranchIds(group.branches);
      if (!group.cusy && !ids.length) return;
      const on = groupIsOn(group);
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip";
      btn.dataset.filterGroup = group.id;
      btn.textContent = tr(group.label);
      btn.setAttribute("aria-pressed", String(on));
      btn.addEventListener("click", () => {
        if (on) {
          if (!otherGroupOn(group.id)) return;
          if (group.cusy) cusyOn = false;
          else ids.forEach((id) => activeBranches.delete(id));
        } else if (group.cusy) {
          cusyOn = true;
        } else {
          ids.forEach((id) => activeBranches.add(id));
        }
        renderChips();
        renderTree();
      });
      frag.appendChild(btn);
    });
    const before = document.getElementById("btn-all");
    if (before) branchChips.insertBefore(frag, before);
    else branchChips.appendChild(frag);
    syncActionChips();
    window.dispatchEvent(new CustomEvent("pingon-tree-filter"));
  }

  function bridgeVisible(bridge) {
    if (bridge.float) return false;
    const from = byId[bridge.from];
    const to = byId[bridge.to];
    return !!(from && to && visible(from) && visible(to));
  }

  function buildModel() {
    const all = (data.bridges || []).filter(bridgeVisible);
    const cards = all.filter((bridge) => !bridge.edge && !bridge.float);
    const extraEdges = all.filter((bridge) => bridge.edge);
    const floats = all.filter((bridge) => bridge.float);
    const bridges = [...cards, ...floats];
    const bridgeIds = new Set(bridges.map((bridge) => bridge.id));
    // Keep every bridge selectable by hash / line click, including edge-only ones (no card).
    bridgeById = Object.fromEntries((data.bridges || []).map((bridge) => [bridge.id, bridge]));

    /** @type {Record<string, string|null>} */
    const layoutParent = {};
    const people = data.people.filter(visible);

    people.forEach((person) => {
      const inserted = bridges.find((bridge) => bridge.insert && bridge.to === person.id);
      if (inserted) {
        layoutParent[person.id] = inserted.id;
        return;
      }
      /* Recorded parent always wins layout. A tradition / kinship bridge never replaces a father or mother. */
      const father = agnaticParentId(person);
      if (father) {
        layoutParent[person.id] = father;
        return;
      }
      const claim = cards.find((bridge) => !bridge.insert && !bridge.reach && bridge.to === person.id);
      layoutParent[person.id] = claim ? claim.id : null;
    });
    cards.forEach((bridge) => {
      layoutParent[bridge.id] = bridge.from;
    });
    floats.forEach((bridge) => {
      layoutParent[bridge.id] = null;
    });
    /** Orphans attached only by a thematic / continuity edge (not filiation). */
    const edgeLayoutChild = new Set();
    extraEdges.forEach((bridge) => {
      if (layoutParent[bridge.to]) return;
      // Thematic / onomastic reaches (e.g. Begnins → Henry) must draw a line
      // without adopting the target into the source’s layout column.
      if (bridge.reach) return;
      const fromY = timelineYearOf(bridge.from);
      const toY = timelineYearOf(bridge.to);
      // Continuity edges may run backward in time (e.g. Bourgogne: Jean-Baptiste
      // fl. 1698 → Nicolas prévôt de Mâcon ~1500). Never make an earlier person a
      // layout child of a later one — that pulls the later card back on the axis.
      if (fromY != null && toY != null && toY < fromY) return;
      layoutParent[bridge.to] = bridge.from;
      edgeLayoutChild.add(bridge.to);
    });

    const kids = {};
    const addKid = (parentId, childId) => {
      if (!parentId) return;
      if (!kids[parentId]) kids[parentId] = [];
      kids[parentId].push(childId);
    };
    Object.entries(layoutParent).forEach(([id, parentId]) => addKid(parentId, id));

    const full = new Set([...people.map((p) => p.id), ...bridgeIds]);
    const hasOwnParents = (person) => (person.parents || []).some((id) => byId[id]);
    const hasOwnChildren = (person) => people.some((other) => (other.parents || []).includes(person.id));
    const isHostCard = (person) => {
      if (!person) return false;
      if (isPingon(person)) return true;
      if (hasOwnParents(person) || hasOwnChildren(person)) return true;
      return false;
    };
    // Chip a spouse only when a partner is actually drawn as a host card.
    // Mutual orphan couples (both without parents/children) stay full cards,
    // otherwise both vanish and the marriage link disappears with them.
    const spouseOnly = new Set(
      people
        .filter((person) => {
          if (hasOwnParents(person) || hasOwnChildren(person)) return false;
          if (isPingon(person)) return false;
          const sps = spouseIds(person);
          if (!sps.length) return false;
          return sps.some((sid) => isHostCard(byId[sid]));
        })
        .map((person) => person.id)
    );
    // A spouse from an allied family stays a chip beside the Pingon partner,
    // even when the spouse's own parents or children are recorded.
    people.forEach((person) => {
      if (isPingon(person) || spouseOnly.has(person.id)) return;
      if (spouseIds(person).some((sid) => isPingon(byId[sid]))) spouseOnly.add(person.id);
    });
    spouseOnly.forEach((id) => full.delete(id));

    const sideOf = {};
    people.forEach((person) => {
      if (!full.has(person.id)) return;
      if (layoutParent[person.id]) return;
      const childIds = people
        .filter((child) => (child.parents || []).includes(person.id) && full.has(child.id))
        .map((child) => child.id);
      if (!childIds.length) return;
      const hosts = childIds.map((id) => layoutParent[id]).filter((host) => host && host !== person.id);
      if (!hosts.length) return;
      const host = hosts[0];
      const hostIsSpouse = spouseIds(person).includes(host) || spouseIds(byId[host] || { spouses: [] }).includes(person.id);
      if (hostIsSpouse && byId[host]) {
        /* A Pingon mother with no parents of her own stays a card. Collapsing her
           onto a husband who is already a spouse chip would hide the whole cluster. */
        if (!isPingon(person)) {
          spouseOnly.add(person.id);
          full.delete(person.id);
        }
        return;
      }
      sideOf[person.id] = childIds[0];
    });

    // Allied relatives (parents of a spouse, children of a Pingon woman and her husband)
    // are drawn as small cards under that spouse, never as separate branches.
    const kinOf = {};
    const kinHost = {};
    const attachKin = (hostId, kinId) => {
      if (!hostId || !kinId || hostId === kinId || kinHost[kinId]) return;
      if (isPingon(byId[kinId])) return;
      kinHost[kinId] = hostId;
      (kinOf[hostId] = kinOf[hostId] || []).push(kinId);
    };
    people.forEach((person) => {
      if (isPingon(person)) return;
      const marriedIn = spouseIds(person).some((sid) => isPingon(byId[sid]));
      if (marriedIn) {
        // parents of a spouse, then their own parents (grandparents), generation by generation
        const addAncestors = (id, depth) => {
          (byId[id].parents || []).forEach((pid) => {
            if (!byId[pid] || isPingon(byId[pid])) return;
            attachKin(person.id, pid);
            if (depth < 2 && kinHost[pid] === person.id) addAncestors(pid, depth + 1);
          });
        };
        addAncestors(person.id, 1);
      }
      // children of a Pingon woman and her husband who carry the husband's name
      const pingonParent = (person.parents || []).find((pid) => byId[pid] && isPingon(byId[pid]));
      const allyParent = (person.parents || []).find((pid) => byId[pid] && !isPingon(byId[pid]));
      if (!marriedIn && pingonParent && allyParent) attachKin(allyParent, person.id);
    });
    const kinIds = new Set(Object.keys(kinHost));
    kinIds.forEach((id) => {
      full.delete(id);
      spouseOnly.delete(id);
      delete sideOf[id];
    });
    // A spouse chip is drawn only under a host card, or under a kin chip of that host.
    // Otherwise the spouse would vanish with the partner.
    const kinHasHostCard = (id) => {
      const host = kinHost[id];
      if (!host || !byId[host]) return false;
      if (full.has(host) && !spouseOnly.has(host)) return true;
      return spouseIds(byId[host]).some((sid) => full.has(sid) && !spouseOnly.has(sid));
    };
    [...spouseOnly].forEach((id) => {
      const partners = spouseIds(byId[id] || { spouses: [] });
      const hosted = partners.some(
        (sid) => (full.has(sid) && !spouseOnly.has(sid)) || kinHasHostCard(sid)
      );
      if (!hosted) {
        spouseOnly.delete(id);
        full.add(id);
      }
    });

    const nodeIds = [...full].filter((id) => !sideOf[id] || full.has(id));
    const placed = new Set(nodeIds.filter((id) => !sideOf[id]));
    Object.keys(sideOf).forEach((id) => placed.add(id));
    people.forEach((person) => {
      if (!placed.has(person.id) && !spouseOnly.has(person.id) && !kinIds.has(person.id)) placed.add(person.id);
    });

    return { bridges, extraEdges, layoutParent, kids, sideOf, placed, spouseOnly, kinOf, kinIds, edgeLayoutChild };
  }

  function kinChips(id, model) {
    return ((model.kinOf || {})[id] || []).filter((kid) => visible(byId[kid]));
  }

  function chipsFor(id, model) {
    // Ordered list of chips under a card: each spouse (with its marriage link), then that spouse's relatives.
    const person = byId[id];
    if (!person) return [];
    const out = [];
    spouseIds(person)
      .filter((sid) => model.spouseOnly.has(sid) && visible(byId[sid]))
      .forEach((sid) => {
        out.push({ id: sid, role: "spouse" });
        kinChips(sid, model).forEach((kid) => {
          out.push({ id: kid, role: "kin" });
          spouseIds(byId[kid] || { spouses: [] })
            .filter((mate) => model.spouseOnly.has(mate) && visible(byId[mate]))
            .forEach((mate) => out.push({ id: mate, role: "spouse" }));
        });
      });
    kinChips(id, model).forEach((kid) => out.push({ id: kid, role: "kin" }));
    return out;
  }

  function nodeHeight(id, spouseOnly, model) {
    if (bridgeById[id]) return BRIDGE_H;
    const person = byId[id];
    if (!person) return CARD_H;
    if (!model) {
      const chips = spouseIds(person).filter((sid) => spouseOnly.has(sid) && visible(byId[sid]));
      return CARD_H + chips.length * (SPOUSE_H + MARRIAGE_LINK_H);
    }
    return CARD_H + chipsFor(id, model).reduce((sum, chip) => sum + SPOUSE_H + (chip.role === "spouse" ? MARRIAGE_LINK_H : 0), 0);
  }

  function assignYears(model) {
    const ids = [...model.placed];
    const nodes = {};
    ids.forEach((id) => {
      const bridge = bridgeById[id];
      const person = byId[id];
      // Only a real birth year is hard-locked. Related dates (marriage, death,
      // dateDisplay) and layoutYear are soft hints so undated parents can be
      // nudged a generation before their children.
      const birthLock = person ? lockedBirth(person) : null;
      const bridgeLock = bridge ? Number(bridge.layoutYear) || null : null;
      const locked = birthLock != null ? birthLock : bridgeLock;
      const hint = timelineYearOf(id);
      const year = hint != null ? hint : locked;
      nodes[id] = {
        id,
        locked,
        floruit: person ? floruitOf(person) : bridge ? bridge.layoutYear : null,
        year,
        /** Solo timeline year before sibling-column averaging (for stack order). */
        soloYear: year,
      };
    });
    const edgeKid = (id) => !!(model.edgeLayoutChild && model.edgeLayoutChild.has(id));
    /** Filiation / claim / insert kids only — thematic edge orphans must not drag years. */
    const kidsOf = (id) => (model.kids[id] || []).filter((kid) => nodes[kid] && !edgeKid(kid));
    /** Layout kids plus every recorded child — mothers who are not the layout parent still need the generation gap. */
    const recordedKidsOf = (id) => {
      const out = new Set(kidsOf(id));
      const person = byId[id];
      if (person) {
        (person.children || []).forEach((kid) => {
          if (nodes[kid]) out.add(kid);
        });
        data.people.forEach((child) => {
          if ((child.parents || []).includes(id) && nodes[child.id]) out.add(child.id);
        });
      }
      return [...out];
    };
    /** Move every member of a sibling column together (layout x only; card dates stay). */
    const setSiblingColumn = (group, column) => {
      group.forEach((id) => {
        if (nodes[id]) nodes[id].year = column;
      });
    };
    const siblingGroupOf = (id) => {
      const person = byId[id];
      if (!person) return [id];
      const parents = (person.parents || []).filter((pid) => byId[pid]).slice().sort();
      if (parents.length < 1) return [id];
      const key = parents.join("\0");
      const group = [];
      ids.forEach((other) => {
        const q = byId[other];
        if (!q) return;
        const op = (q.parents || []).filter((pid) => byId[pid]).slice().sort();
        if (op.length && op.join("\0") === key) group.push(other);
      });
      return group.length ? group : [id];
    };
    for (let pass = 0; pass < 40; pass += 1) {
      let changed = false;
      ids.forEach((id) => {
        const node = nodes[id];
        if (node.locked != null) {
          if (node.year !== node.locked) {
            node.year = node.locked;
            node.soloYear = node.locked;
            changed = true;
          }
          return;
        }
        const parentId = model.layoutParent[id];
        const parentYear = parentId && nodes[parentId] ? nodes[parentId].year : null;
        const childYears = kidsOf(id)
          .map((kid) => nodes[kid].year)
          .filter((year) => year != null);
        let next = node.year;
        if (parentYear != null && childYears.length) {
          const earliestChild = Math.min(...childYears);
          if (node.floruit != null && earliestChild < node.floruit) next = Math.round((parentYear + earliestChild) / 2);
          else if (node.floruit != null && node.floruit > parentYear && node.floruit < earliestChild) next = node.floruit;
          else next = Math.max(parentYear + 26, earliestChild - GENERATION_GAP);
        } else if (parentYear != null) {
          next = node.floruit != null && node.floruit > parentYear + 8 ? node.floruit : parentYear + 32;
        } else if (childYears.length) {
          const earliestChild = Math.min(...childYears);
          next = node.floruit != null && node.floruit < earliestChild - GENERATION_GAP
            ? node.floruit
            : earliestChild - GENERATION_GAP;
        } else if (node.floruit != null) next = node.floruit;
        if (next !== node.year) {
          node.year = next;
          node.soloYear = next;
          changed = true;
        }
      });
      if (!changed) break;
    }
    // Prefer an explicit layoutYear when it already leaves a generation before
    // the children (e.g. Clément 1888 before Pierre-Joseph 1922).
    ids.forEach((id) => {
      const node = nodes[id];
      if (node.locked != null) return;
      const person = byId[id];
      const layoutY = person ? Number(person.layoutYear) || null : null;
      if (layoutY == null) return;
      const childYears = recordedKidsOf(id)
        .map((kid) => nodes[kid].year)
        .filter((year) => year != null);
      if (!childYears.length) {
        node.year = layoutY;
        node.soloYear = layoutY;
        return;
      }
      const earliestChild = Math.min(...childYears);
      if (layoutY <= earliestChild - GENERATION_GAP) {
        node.year = layoutY;
        node.soloYear = layoutY;
      }
    });
    // Undated parents (no birth lock) must sit about a generation before their
    // children — never on the same timeline column as a child.
    for (let pass = 0; pass < 40; pass += 1) {
      let changed = false;
      ids.forEach((id) => {
        const node = nodes[id];
        if (node.locked != null) return;
        if (!byId[id]) return;
        const childYears = recordedKidsOf(id)
          .map((kid) => nodes[kid].year)
          .filter((year) => year != null);
        if (!childYears.length) return;
        const earliestChild = Math.min(...childYears);
        const target = earliestChild - GENERATION_GAP;
        if (node.year == null || node.year > target) {
          node.year = target;
          node.soloYear = target;
          changed = true;
        }
      });
      if (!changed) break;
    }
    // Snapshot solo years, then put every full-sibling group on one column
    // (Hugues, 22 XII 2026). Average only siblings with a known birth date;
    // undated siblings still join that column. If none have a birth date,
    // average the solo positions the undated-person rules already gave them.
    // Card flags keep their own dates; only layout x changes.
    ids.forEach((id) => {
      if (nodes[id] && nodes[id].year != null) nodes[id].soloYear = nodes[id].year;
    });
    const siblingGroups = new Map();
    ids.forEach((id) => {
      const person = byId[id];
      if (!person) return;
      const parents = (person.parents || []).filter((pid) => byId[pid]).slice().sort();
      if (parents.length < 1) return;
      const key = parents.join("\0");
      if (!siblingGroups.has(key)) siblingGroups.set(key, []);
      siblingGroups.get(key).push(id);
    });
    siblingGroups.forEach((group) => {
      if (group.length < 2) return;
      // Known birth = a real birth year in the data (omitCardBirth only hides the
      // flag; the date still counts). Bounds like « avant 1644 » stay out.
      const datedYears = group
        .map((id) => {
          const person = byId[id];
          if (!person || !person.birth) return null;
          const key = D.birthKey(person.birth);
          if (!key || key.prec === "bound") return null;
          return key.y;
        })
        .filter((year) => year != null);
      const soloYears = group.map((id) => nodes[id].soloYear).filter((year) => year != null);
      const years = datedYears.length ? datedYears : soloYears;
      if (!years.length) return;
      let column = Math.round(years.reduce((sum, year) => sum + year, 0) / years.length);
      const parentIds = (byId[group[0]].parents || []).filter((pid) => byId[pid] && nodes[pid]);
      const parentYears = parentIds.map((pid) => nodes[pid].year).filter((year) => year != null);
      if (parentYears.length) {
        const latestParent = Math.max(...parentYears);
        // Same column as a parent (or earlier) is forbidden — push the whole
        // sibling column one generation after the latest parent.
        if (column <= latestParent) column = latestParent + GENERATION_GAP;
      }
      setSiblingColumn(group, column);
    });
    // After averaging, re-assert undated parents stay a generation before the
    // (now shared) child column; birth-locked parents stay put and push kids.
    for (let pass = 0; pass < 40; pass += 1) {
      let changed = false;
      ids.forEach((id) => {
        const node = nodes[id];
        if (!byId[id]) return;
        const childIds = recordedKidsOf(id);
        const childYears = childIds.map((kid) => nodes[kid].year).filter((year) => year != null);
        if (!childYears.length) return;
        const childColumn = Math.min(...childYears);
        if (node.locked == null) {
          const target = childColumn - GENERATION_GAP;
          if (node.year == null || node.year > target) {
            node.year = target;
            changed = true;
          }
          return;
        }
        // Birth-locked parent on or after the child column → move the sibling
        // column forward together.
        if (node.year != null && childColumn <= node.year) {
          const next = node.year + GENERATION_GAP;
          childIds.forEach((kid) => {
            const group = siblingGroupOf(kid);
            setSiblingColumn(group, Math.max(next, ...group.map((gid) => nodes[gid].year).filter((y) => y != null)));
          });
          changed = true;
        }
      });
      if (!changed) break;
    }
    return nodes;
  }

  function xOfYear(year) {
    const y = year == null ? 1500 : year;
    return PAD_X + (y - YEAR0) * PX;
  }

  function overlaps(a, b, gapX = CARD_GAP_X, gapY = CARD_GAP_Y) {
    return a.x < b.x + b.w + gapX && a.x + a.w + gapX > b.x && a.y < b.y + b.h + gapY && a.y + a.h + gapY > b.y;
  }

  function midPersonY(card) {
    return card.y + Math.min(CARD_H, card.h) / 2;
  }

  /**
   * Single geometric path for every non-union edge. Category never changes the shape.
   *   vertical  — same column → bottom of upper → top of lower, cubic
   *   forward   — target center rightward → leave right, enter left, cubic
   *   backward  — otherwise → leave left, enter right, mirrored cubic
   */
  function routeBetween(a, b2) {
    const cx1 = a.x + a.w / 2;
    const cx2 = b2.x + b2.w / 2;
    const y1m = midPersonY(a);
    const y2m = midPersonY(b2);
    if (Math.abs(cx2 - cx1) < CARD_W * 0.85) {
      const upper = a.y <= b2.y ? a : b2;
      const lower = a.y <= b2.y ? b2 : a;
      const x1 = upper.x + upper.w / 2;
      const y1 = upper.y + upper.h;
      const x2 = lower.x + lower.w / 2;
      const y2 = lower.y;
      const mid = (y1 + y2) / 2;
      return {
        mode: "vertical",
        x1,
        y1,
        x2,
        y2,
        cx1,
        cx2,
        p0: { x: x1, y: y1 },
        p1: { x: x1, y: mid },
        p2: { x: x2, y: mid },
        p3: { x: x2, y: y2 },
        d: `M ${x1} ${y1} C ${x1} ${mid}, ${x2} ${mid}, ${x2} ${y2}`,
        labelAt: { x: Math.max(x1, x2) + 18, y: mid + 4 },
      };
    }
    if (cx2 >= cx1) {
      const x1 = a.x + a.w;
      const y1 = y1m;
      const x2 = b2.x;
      const y2 = y2m;
      const dx = Math.max(28, (x2 - x1) / 2);
      return {
        mode: "forward",
        x1,
        y1,
        x2,
        y2,
        cx1,
        cx2,
        p0: { x: x1, y: y1 },
        p1: { x: x1 + dx, y: y1 },
        p2: { x: x2 - dx, y: y2 },
        p3: { x: x2, y: y2 },
        d: `M ${x1} ${y1} C ${x1 + dx} ${y1}, ${x2 - dx} ${y2}, ${x2} ${y2}`,
        labelAt: { x: (cx1 + cx2) / 2, y: (y1 + y2) / 2 - 12 },
      };
    }
    const x1 = a.x;
    const y1 = y1m;
    const x2 = b2.x + b2.w;
    const y2 = y2m;
    const dx = Math.max(28, (x1 - x2) / 2);
    return {
      mode: "backward",
      x1,
      y1,
      x2,
      y2,
      cx1,
      cx2,
      p0: { x: x1, y: y1 },
      p1: { x: x1 - dx, y: y1 },
      p2: { x: x2 + dx, y: y2 },
      p3: { x: x2, y: y2 },
      d: `M ${x1} ${y1} C ${x1 - dx} ${y1}, ${x2 + dx} ${y2}, ${x2} ${y2}`,
      labelAt: { x: (cx1 + cx2) / 2, y: (y1 + y2) / 2 - 12 },
    };
  }

  function cubicPoint(p0, p1, p2, p3, t) {
    const u = 1 - t;
    return {
      x: u * u * u * p0.x + 3 * u * u * t * p1.x + 3 * u * t * t * p2.x + t * t * t * p3.x,
      y: u * u * u * p0.y + 3 * u * u * t * p1.y + 3 * u * t * t * p2.y + t * t * t * p3.y,
    };
  }

  function sampleRoute(route, n = 48) {
    const out = [];
    for (let i = 0; i <= n; i += 1) {
      out.push(cubicPoint(route.p0, route.p1, route.p2, route.p3, i / n));
    }
    return out;
  }

  function pointHitsCard(p, card, pad = 4) {
    return p.x >= card.x - pad && p.x <= card.x + card.w + pad && p.y >= card.y - pad && p.y <= card.y + card.h + pad;
  }

  function routeHitsCard(route, card, pad = 4) {
    const samples = sampleRoute(route, 40);
    // Skip tips so endpoint cards never count as hits.
    for (let i = 3; i < samples.length - 3; i += 1) {
      if (pointHitsCard(samples[i], card, pad)) return { hit: true, at: samples[i], i, samples };
    }
    return { hit: false };
  }

  function componentRoots(model) {
    return [...model.placed].filter((id) => {
      if (model.sideOf[id] || model.spouseOnly.has(id)) return false;
      const parentId = model.layoutParent[id];
      return !parentId || !model.placed.has(parentId);
    });
  }

  function branchIdOfNode(id) {
    const person = byId[id];
    if (person) return person.branch || null;
    const bridge = bridgeById[id];
    if (!bridge) return null;
    return branchIdOfNode(bridge.from) || branchIdOfNode(bridge.to);
  }

  function swimBandOf(id) {
    const branch = branchIdOfNode(id);
    const band = SWIM_BANDS.find((item) => item.branches.includes(branch));
    return band ? band.id : "maison";
  }

  function sameBandParent(id, model) {
    const parentId = model.layoutParent[id];
    if (!parentId || !model.placed.has(parentId)) return null;
    if (swimBandOf(parentId) !== swimBandOf(id)) return null;
    return parentId;
  }

  function paintLaneLabels() {
    if (!viewport) return;
    let overlay = document.getElementById("tree-lane-labels");
    if (!overlay) {
      overlay = document.createElement("div");
      overlay.id = "tree-lane-labels";
      overlay.className = "tree-lane-labels";
      overlay.setAttribute("aria-hidden", "true");
      viewport.appendChild(overlay);
    }
    overlay.innerHTML = "";
    if (!layoutLanes.length) return;
    const height = viewport.clientHeight || 0;
    layoutLanes.forEach((lane) => {
      const top = view.y + lane.top * view.scale;
      const bottom = view.y + lane.bottom * view.scale;
      if (bottom < 8 || top > height - 8) return;
      const tag = document.createElement("span");
      tag.className = "tree-lane-label";
      tag.style.top = `${Math.max(6, top + 4)}px`;
      tag.style.borderLeftColor = lane.color;
      tag.textContent = tr(lane.label);
      overlay.appendChild(tag);
    });
  }

  function layoutPositions(model, years) {
    const positions = {};
    const xOf = (id) => Math.max(PAD_X, xOfYear(years[id] && years[id].year));
    const xOverlap = (ax, bx) => Math.abs(ax - bx) < CARD_W + PACK_GAP_X;
    const spineRank = (id) => {
      const idx = SPINE.indexOf(id);
      return idx >= 0 ? idx : 1000;
    };
    const yearOf = (id) => years[id]?.soloYear ?? years[id]?.year ?? 9999;

    const bandMembers = {};
    SWIM_BANDS.forEach((band) => {
      bandMembers[band.id] = [];
    });
    [...model.placed].forEach((id) => {
      if (model.spouseOnly.has(id)) return;
      const hostId = model.sideOf[id];
      const bandId = hostId ? swimBandOf(hostId) : swimBandOf(id);
      if (!bandMembers[bandId]) bandMembers[bandId] = [];
      bandMembers[bandId].push(id);
    });

    const rowOf = {};
    const bandRowCount = {};
    const mainSeen = new Set();

    SWIM_BANDS.forEach((band) => {
      const members = bandMembers[band.id] || [];
      const memberSet = new Set(members);
      const busy = [];
      const rowFree = (row, x) => row >= 0 && !busy.some((slot) => slot.row === row && xOverlap(slot.x, x));
      const claim = (id, row) => {
        rowOf[id] = row;
        busy.push({ id, row, x: xOf(id) });
        bandRowCount[band.id] = Math.max(bandRowCount[band.id] || 0, row + 1);
      };
      const findRow = (prefer, x, minRow = 0) => {
        const floor = Math.max(0, minRow);
        const start = Math.max(floor, prefer);
        if (rowFree(start, x)) return start;
        for (let delta = 1; delta < 480; delta += 1) {
          if (rowFree(start + delta, x)) return start + delta;
          if (start - delta >= floor && rowFree(start - delta, x)) return start - delta;
        }
        return Math.max(floor, (bandRowCount[band.id] || 0) + 1);
      };
      const maisonFloor = (id) => (band.id === "maison" && !SPINE.includes(id) ? 1 : 0);

      const kidsOf = (id) =>
        (model.kids[id] || []).filter(
          (kid) => memberSet.has(kid) && !model.sideOf[kid] && sameBandParent(kid, model) === id
        );

      const treeSize = (rootId) => {
        const seen = new Set();
        const walk = (id) => {
          if (!id || seen.has(id) || !memberSet.has(id) || model.sideOf[id]) return;
          seen.add(id);
          kidsOf(id).forEach(walk);
        };
        walk(rootId);
        return seen.size;
      };

      const roots = members
        .filter((id) => !model.sideOf[id] && !sameBandParent(id, model))
        .sort((a, b) => {
          if (a === "henry-aix-1225") return -1;
          if (b === "henry-aix-1225") return 1;
          return (
            spineRank(a) - spineRank(b) ||
            treeSize(b) - treeSize(a) ||
            yearOf(a) - yearOf(b) ||
            a.localeCompare(b, "fr")
          );
        });

      // Maison spine keeps row 0 across branch-name changes, so the living line
      // stays one horizontal track. Place earlier years first so a later collateral
      // cannot push the heir off that track. Cadets take the rows immediately below.
      if (band.id === "maison") {
        SPINE.filter((id) => memberSet.has(id) && !model.sideOf[id])
          .slice()
          .sort((a, b) => yearOf(a) - yearOf(b) || spineRank(a) - spineRank(b))
          .forEach((id) => {
            if (rowOf[id] != null) return;
            claim(id, findRow(0, xOf(id)));
          });
      }

      const placeTree = (rootId) => {
        const order = [];
        const seen = new Set();
        const walk = (id) => {
          if (!id || seen.has(id) || !memberSet.has(id) || model.sideOf[id]) return;
          seen.add(id);
          order.push(id);
          const kids = kidsOf(id).slice().sort(
            (a, b) => spineRank(a) - spineRank(b) || yearOf(a) - yearOf(b) || a.localeCompare(b, "fr")
          );
          kids.forEach(walk);
        };
        walk(rootId);
        order.forEach((id) => {
          if (rowOf[id] != null) return;
          const parentId = sameBandParent(id, model);
          const x = xOf(id);
          if (!parentId || rowOf[parentId] == null) {
            const prefer = band.id === "maison" ? 1 : 0;
            claim(id, findRow(prefer, x, maisonFloor(id)));
            return;
          }
          const parentRow = rowOf[parentId];
          const prefer = band.id === "maison" && parentRow === 0 && !SPINE.includes(id) ? 1 : parentRow;
          // Keep the parent row whenever that year is free. Siblings only step
          // aside when their cards would overlap; a later year does not inherit
          // a permanent offset from an earlier brother's row.
          claim(id, findRow(prefer, x, maisonFloor(id)));
        });
        return seen;
      };

      roots.forEach((rootId) => {
        const seen = placeTree(rootId);
        if (band.id === "maison") seen.forEach((id) => mainSeen.add(id));
      });

      members.forEach((id) => {
        if (rowOf[id] != null || model.sideOf[id]) return;
        const prefer = band.id === "maison" && !SPINE.includes(id) ? 1 : 0;
        claim(id, findRow(prefer, xOf(id), maisonFloor(id)));
      });

      Object.entries(model.sideOf).forEach(([id, childId]) => {
        if (!memberSet.has(id)) return;
        if (rowOf[id] != null) return;
        const childRow = rowOf[childId];
        const prefer = childRow == null ? 0 : childRow;
        claim(id, findRow(prefer, xOf(id)));
      });

      // Straighten parent → child onto one row when that row is free at the child's year.
      const straighten = () => {
        const ordered = members
          .filter((id) => rowOf[id] != null)
          .sort((a, b) => yearOf(a) - yearOf(b) || a.localeCompare(b, "fr"));
        let moved = false;
        ordered.forEach((id) => {
          const parentId = sameBandParent(id, model);
          if (!parentId || rowOf[parentId] == null) return;
          if (rowOf[id] === rowOf[parentId]) return;
          if (band.id === "maison" && SPINE.includes(id)) return;
          if (band.id === "maison" && rowOf[parentId] === 0 && !SPINE.includes(id)) return;
          const x = xOf(id);
          const target = rowOf[parentId];
          if (band.id === "maison" && target === 0 && !SPINE.includes(id)) return;
          const taken = busy.some((slot) => slot.id !== id && slot.row === target && xOverlap(slot.x, x));
          if (taken) return;
          const slot = busy.find((item) => item.id === id);
          if (slot) slot.row = target;
          rowOf[id] = target;
          moved = true;
        });
        return moved;
      };
      for (let round = 0; round < 8; round += 1) {
        if (!straighten()) break;
      }
    });

    const lanes = [];
    let cursorY = PAD_Y;
    SWIM_BANDS.forEach((band) => {
      const members = (bandMembers[band.id] || []).filter((id) => rowOf[id] != null);
      if (!members.length) return;
      const rowCount = Math.max(1, bandRowCount[band.id] || 1);
      const rowHeights = Array.from({ length: rowCount }, () => CARD_H);
      members.forEach((id) => {
        const row = rowOf[id];
        if (row == null || row < 0 || row >= rowHeights.length) return;
        rowHeights[row] = Math.max(rowHeights[row], nodeHeight(id, model.spouseOnly, model));
      });
      const rowY = [];
      let y = cursorY + LANE_LABEL_H;
      rowHeights.forEach((h, row) => {
        rowY[row] = y;
        y += h + STACK_GAP;
      });
      const top = cursorY;
      members.forEach((id) => {
        const row = rowOf[id] || 0;
        const h = nodeHeight(id, model.spouseOnly, model);
        positions[id] = {
          x: xOf(id),
          y: rowY[row] != null ? rowY[row] : y,
          w: CARD_W,
          h,
          main: band.id === "maison",
          row,
          band: band.id,
        };
      });
      const bottom = Math.max(
        y,
        ...members.map((id) => positions[id].y + positions[id].h)
      );
      lanes.push({
        id: band.id,
        label: band.label,
        color: band.color,
        top,
        bottom: bottom + 8,
      });
      cursorY = bottom + LANE_BAND_GAP;
    });

    // Pixel safety only: never pull a card up into another lineage's empty row.
    const resolveCardGaps = () => {
      for (let round = 0; round < 32; round += 1) {
        let moved = false;
        const ids = Object.keys(positions);
        for (let i = 0; i < ids.length; i += 1) {
          for (let j = i + 1; j < ids.length; j += 1) {
            const a = positions[ids[i]];
            const b = positions[ids[j]];
            if (!overlaps(a, b, PACK_GAP_X, STACK_GAP)) continue;
            const aMid = a.y + a.h / 2;
            const bMid = b.y + b.h / 2;
            const upper = aMid <= bMid ? a : b;
            const lower = aMid <= bMid ? b : a;
            const need = upper.y + upper.h + STACK_GAP;
            if (lower.y < need) {
              lower.y = need;
              moved = true;
            }
          }
        }
        if (!moved) break;
      }
    };
    resolveCardGaps();

    Object.keys(positions).forEach((id) => {
      const year = years[id] && years[id].year;
      if (year == null) return;
      positions[id].x = Math.max(PAD_X, xOfYear(year));
    });
    resolveCardGaps();

    layoutLanes = lanes;
    return { positions, inMain: mainSeen, lanes };
  }

  function edgeList(model, boxes = geom) {
    const edges = [];
    const push = (from, to, status, source, kind, edgeLabel, bridgeId) => {
      if (!boxes[from] || !boxes[to]) return;
      const key = `${from}|${to}|${kind}`;
      if (edges.some((edge) => `${edge.from}|${edge.to}|${edge.kind}` === key)) return;
      edges.push({
        from,
        to,
        status,
        source,
        kind,
        edgeLabel: edgeLabel || "",
        bridgeId: bridgeId || "",
      });
    };
    const extraOf = (from, to) =>
      (data.bridges || []).find((bridge) => bridge.edge && bridge.from === from && bridge.to === to);
    Object.entries(model.layoutParent).forEach(([id, parentId]) => {
      if (!parentId || !boxes[id] || !boxes[parentId]) return;
      // Card jalons only (edge-only bridges live in data.bridges but have no geom node).
      if (model.bridges.some((bridge) => bridge.id === id)) {
        const bridge = bridgeById[id];
        push(parentId, id, bridge.status, bridge.source, "bridge", bridge.edgeLabel, bridge.id);
        return;
      }
      if (model.bridges.some((bridge) => bridge.id === parentId)) {
        const bridge = bridgeById[parentId];
        push(parentId, id, bridge.status, bridge.source, "bridge", bridge.edgeLabel, bridge.id);
        return;
      }
      const hinted = extraOf(parentId, id);
      if (hinted) {
        push(parentId, id, hinted.status, hinted.source, "ligne", hinted.edgeLabel, hinted.id);
        return;
      }
      const person = byId[id];
      const link = evidenceLink(person, parentId);
      push(parentId, id, link.status, link.source, "parent", link.edgeLabel);
    });
    Object.entries(model.sideOf).forEach(([id, childId]) => {
      const child = byId[childId];
      if (!child) return;
      const link = evidenceLink(child, id);
      push(id, childId, link.status, link.source, "side", link.edgeLabel);
    });
    (data.bridges || []).forEach((bridge) => {
      if (bridge.edge) {
        push(bridge.from, bridge.to, bridge.status, bridge.source, "ligne", bridge.edgeLabel, bridge.id);
        return;
      }
      /* Card bridge already owning the child is drawn via layoutParent. Otherwise keep the extra link. */
      const ownsChild = model.layoutParent[bridge.to] === bridge.id;
      if (!ownsChild && boxes[bridge.id] && boxes[bridge.to]) {
        push(bridge.id, bridge.to, bridge.status, bridge.source, "ligne", bridge.edgeLabel, bridge.id);
      }
    });
    /* Every recorded parent–child pair with both cards placed gets a line. */
    data.people.filter(visible).forEach((person) => {
      (person.parents || []).forEach((pid) => {
        if (!byId[pid] || !visible(byId[pid])) return;
        if (!boxes[person.id] || !boxes[pid]) return;
        const link = evidenceLink(person, pid);
        push(pid, person.id, link.status, link.source, "parent", link.edgeLabel);
      });
    });
    const seenUnion = new Set();
    data.people.filter(visible).forEach((person) => {
      spouseIds(person).forEach((sid) => {
        if (!boxes[person.id] || !boxes[sid]) return;
        const key = [person.id, sid].sort().join("|");
        if (seenUnion.has(key)) return;
        seenUnion.add(key);
        edges.push({ from: person.id, to: sid, status: "union", source: "", kind: "union" });
      });
    });
    return edges;
  }

  /**
   * Nudge cards off cubic crossings. Timeline x stays fixed. Light mode only
   * tries a short vertical hop so the tree stays compact.
   */
  function clearPathCrossings(positions, model, resolveCardGaps, opts = {}) {
    const light = !!opts.light;
    const PATH_PAD = light ? 4 : 8;
    const buildRoutes = () => {
      const routes = [];
      edgeList(model, positions)
        .filter((edge) => edge.kind !== "union")
        .forEach((edge) => {
          const a = positions[edge.from];
          const b = positions[edge.to];
          if (!a || !b) return;
          routes.push({ from: edge.from, to: edge.to, route: routeBetween(a, b) });
        });
      return routes;
    };
    const hitCount = (id, card, routes) => {
      let n = 0;
      for (let i = 0; i < routes.length; i += 1) {
        const item = routes[i];
        if (id === item.from || id === item.to) continue;
        if (routeHitsCard(item.route, card, PATH_PAD).hit) n += 1;
      }
      return n;
    };
    const hardOverlapFix = () => {
      let moved = false;
      const ids = Object.keys(positions);
      for (let i = 0; i < ids.length; i += 1) {
        for (let j = i + 1; j < ids.length; j += 1) {
          const a = positions[ids[i]];
          const b = positions[ids[j]];
          if (!overlaps(a, b, 0, 0)) continue;
          const aMid = a.y + a.h / 2;
          const bMid = b.y + b.h / 2;
          const lower = aMid <= bMid ? b : a;
          const upper = aMid <= bMid ? a : b;
          lower.y = upper.y + upper.h + STACK_GAP;
          moved = true;
        }
      }
      return moved;
    };
    const spiralClear = (maxRing, maxTravel) => {
      let moved = false;
      const routes = buildRoutes();
      Object.entries(positions).forEach(([id, card]) => {
        const before = hitCount(id, card, routes);
        if (!before) return;
        const originX = card.x;
        const originY = card.y;
        let best = null;
        let bestHits = before;
        let bestCost = Infinity;
        const stepY = Math.max(PACK_STEP / 2, CARD_GAP_Y + 4);
        for (let ring = 1; ring <= maxRing; ring += 1) {
          const coords = [
            { x: originX, y: originY - ring * stepY },
            { x: originX, y: originY + ring * stepY },
          ];
          for (let c = 0; c < coords.length; c += 1) {
            const xx = originX;
            const yy = Math.max(36, coords[c].y);
            if (Math.abs(yy - originY) > maxTravel) continue;
            const hits = hitCount(id, { x: xx, y: yy, w: card.w, h: card.h }, routes);
            if (hits > bestHits) continue;
            if (hits === bestHits && hits === before) continue;
            const cost = Math.abs(yy - originY);
            if (hits < bestHits || (hits === bestHits && cost < bestCost)) {
              bestHits = hits;
              bestCost = cost;
              best = { x: xx, y: yy };
              if (hits === 0) break;
            }
          }
          if (best && bestHits === 0) break;
        }
        if (best && bestHits < before) {
          card.x = best.x;
          card.y = best.y;
          moved = true;
        }
      });
      if (hardOverlapFix()) moved = true;
      return moved;
    };

    if (light) {
      for (let round = 0; round < 6; round += 1) {
        if (!spiralClear(4, PACK_STEP * 3)) break;
      }
      if (typeof resolveCardGaps === "function") resolveCardGaps();
      hardOverlapFix();
      return;
    }

    for (let round = 0; round < 48; round += 1) {
      if (!spiralClear(28, MIN_DX * 3.5)) break;
    }
    if (typeof resolveCardGaps === "function") resolveCardGaps();
    for (let round = 0; round < 24; round += 1) {
      if (!spiralClear(42, MIN_DX * 3.5)) break;
    }
    hardOverlapFix();
  }


  function dimmed(id, query) {
    if (query) {
      const person = byId[id];
      const bridge = bridgeById[id];
      const hay = person
        ? `${displayName(person)} ${person.summary || ""} ${person.birth || ""} ${person.death || ""} ${person.dateDisplay || ""}`.toLowerCase()
        : `${bridge.label} ${bridge.source}`.toLowerCase();
      return !hay.includes(query);
    }
    if (lineMode === "transmission") return !transmissionSet.has(id);
    if (lineMode) return !SPINE.includes(id);
    return false;
  }

  function cardTint(person) {
    if (!person) return "other";
    if (cusyMembers.has(person.id)) return "cusy";
    const branch = person.branch || "";
    if (branch === "savoy-tradition") return "aix";
    if (branch === "savoy") return "savoie";
    if (branch === "aranc-medieval") return "aranc-medieval";
    if (branch === "aranc") return "aranc";
    if (branch === "collateral") return "collateral";
    if (branch === "dole") return "dole";
    if (branch === "binningi-begnins") return "begnins";
    if (branch === "bingen-pinguia") return "bingen";
    if (branch.indexOf("begon") === 0 || branch === "forstemann-attestations") return "begon";
    if (branch === "pignone-del-carretto") return "pignone";
    if (
      branch === "seigneurs-picon" ||
      branch === "dauphine-piconis" ||
      branch === "aix-picono-witnesses" ||
      branch === "picon-savone" ||
      branch === "picco-houses" ||
      branch === "piemont-pinzonus"
    ) return "picon";
    return "other";
  }

  function cardButton(person, role) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = role === "spouse" ? "person-card is-compact is-mini is-spouse" : role === "kin" ? "person-card is-compact is-mini is-kin" : "person-card is-compact";
    if (isAlly(person)) btn.classList.add("is-ally");
    if (person.allieNotable) btn.classList.add("is-ally-notable");
    /* Full house line (Ligne directe / SPINE): invert fill and text. Spouses and kin stay normal. */
    if (role === "primary" && SPINE.includes(person.id)) btn.classList.add("is-spine");
    if (((person.arms || []).length) > 1) btn.classList.add("has-dual-arms");
    btn.dataset.id = person.id;
    btn.dataset.role = role;
    btn.dataset.branch = person.branch;
    btn.dataset.tint = cardTint(person);
    btn.setAttribute("aria-selected", String(selectedId === person.id));
    btn.style.borderLeftColor = isAlly(person) ? "#c3c0b8" : (branchMeta(person.branch).color || "#2f5a96");
    const marks = person.marks || [];
    const links = person.parentLinks || [];
    if (links.some((link) => link.status === "acte")) btn.classList.add("is-acte");
    if (marks.includes("arret") || marks.includes("arret-nomme")) btn.classList.add("is-arret");
    if (marks.includes("preuve")) btn.classList.add("is-preuve");
    const flag = D.yearFlag(person, marriagesOf(person));
    const bits = [];
    if (marks.includes("arret")) bits.push(`<span class="seal" title="${escapeHtml(tr("Filiation reconnue par l’arrêt de 1779"))}">1779</span>`);
    else if (marks.includes("arret-nomme")) bits.push(`<span class="seal" title="${escapeHtml(tr("Nommé dans l’arrêt de 1779"))}">1779</span>`);
    if (marks.includes("preuve")) bits.push(`<span class="seal seal-preuve" title="${escapeHtml(tr("Preuve de noblesse"))}">${escapeHtml(tr("preuve"))}</span>`);
    const seal = bits.join("");
    btn.innerHTML = `${armsCardHtml(person)}<span class="year-flag">${seal}${escapeHtml(tr(flag))}</span><span class="name">${escapeHtml(displayName(person))}</span>`;
    btn.addEventListener("click", (ev) => {
      ev.stopPropagation();
      selectPerson(person.id, true);
    });
    return btn;
  }

  function bridgeButton(bridge) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "bridge-card";
    if (SPINE.includes(bridge.id)) btn.classList.add("is-spine");
    btn.dataset.id = bridge.id;
    btn.dataset.status = bridge.status;
    btn.dataset.kind = bridge.kind;
    btn.setAttribute("aria-selected", String(selectedId === bridge.id));
    const kicker = bridge.status === "arret" || bridge.status === "acte"
      ? "Filiation"
      : "Continuité de la lignée";
    btn.innerHTML = `<span class="bridge-kicker">${escapeHtml(tr(kicker))}</span><span class="name">${escapeHtml(tr(bridge.label))}</span>`;
    btn.addEventListener("click", (ev) => {
      ev.stopPropagation();
      selectPerson(bridge.id, true);
    });
    return btn;
  }

  function prefersReducedMotion() {
    return typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;
  }

  function makeNodeWrap(id, model, query) {
    const g = geom[id];
    if (!g) return null;
    const wrap = document.createElement("div");
    wrap.className = "hz-node";
    wrap.dataset.id = id;
    wrap.style.left = `${g.x}px`;
    wrap.style.top = `${g.y}px`;
    wrap.style.width = `${CARD_W}px`;
    if (dimmed(id, query)) wrap.classList.add("is-dim");
    if (branchDimmed(id)) wrap.classList.add("is-branch-dim");
    if (focusSet.has(id)) wrap.classList.add("is-focus");
    if (selectedId === id) wrap.classList.add("is-raised");
    if (bridgeById[id]) wrap.appendChild(bridgeButton(bridgeById[id]));
    else {
      const person = byId[id];
      wrap.appendChild(cardButton(person, "primary"));
      chipsFor(person.id, model).forEach((chip) => {
        if (chip.role === "spouse") {
          const link = document.createElement("span");
          link.className = "marriage-link";
          link.setAttribute("aria-hidden", "true");
          link.title = tr("Mariage");
          wrap.appendChild(link);
        }
        wrap.appendChild(cardButton(byId[chip.id], chip.role));
      });
    }
    return wrap;
  }

  function renderCanvas(model, query) {
    if (treePaintRaf) {
      cancelAnimationFrame(treePaintRaf);
      treePaintRaf = null;
    }
    stage.innerHTML = "";
    stage.classList.add("hz-tree");
    stage.classList.remove("is-painting");
    const b = boundsOf();
    const width = Math.max(900, b.maxX + 80);
    const height = Math.max(640, b.maxY + 72);
    stage.style.width = `${width}px`;
    stage.style.height = `${height}px`;

    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("class", "tree-svg");
    svg.setAttribute("width", String(width));
    svg.setAttribute("height", String(height));
    svg.setAttribute("aria-hidden", "true");

    layoutLanes.forEach((lane, index) => {
      const band = document.createElementNS("http://www.w3.org/2000/svg", "rect");
      band.setAttribute("x", "0");
      band.setAttribute("y", String(lane.top));
      band.setAttribute("width", String(width));
      band.setAttribute("height", String(Math.max(24, lane.bottom - lane.top)));
      band.setAttribute("class", index % 2 ? "lane-band lane-band-alt" : "lane-band");
      band.setAttribute("fill", lane.color);
      svg.appendChild(band);
      const rule = document.createElementNS("http://www.w3.org/2000/svg", "line");
      rule.setAttribute("x1", "0");
      rule.setAttribute("x2", String(width));
      rule.setAttribute("y1", String(lane.top));
      rule.setAttribute("y2", String(lane.top));
      rule.setAttribute("class", "lane-guide");
      svg.appendChild(rule);
    });

    const axisStart = Math.ceil(YEAR0 / 50) * 50;
    for (let year = axisStart; year <= 2020; year += 50) {
      const x = xOfYear(year);
      const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
      line.setAttribute("x1", String(x));
      line.setAttribute("x2", String(x));
      line.setAttribute("y1", "22");
      line.setAttribute("y2", String(height));
      line.setAttribute("class", "axis-grid");
      svg.appendChild(line);
      const text = document.createElementNS("http://www.w3.org/2000/svg", "text");
      text.setAttribute("x", String(x + 4));
      text.setAttribute("y", "16");
      text.setAttribute("class", "axis-label");
      text.textContent = String(year);
      svg.appendChild(text);
    }
    const defs = document.createElementNS("http://www.w3.org/2000/svg", "defs");
    defs.innerHTML = '<marker id="arrow-transmission" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4" markerHeight="4" markerUnits="strokeWidth" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="#b0302a"/></marker>';
    svg.appendChild(defs);
    stage.appendChild(svg);

    const orderedIds = Object.keys(geom).sort((a, b) => {
      const ga = geom[a];
      const gb = geom[b];
      if (ga.x !== gb.x) return ga.x - gb.x;
      return ga.y - gb.y || a.localeCompare(b, "fr");
    });
    const pendingEdges = edgeList(model).slice();
    const painted = new Set();
    const labelBoxes = [];

    const bindBridgeEdge = (el, bridgeId) => {
      if (!bridgeId || !bridgeById[bridgeId]) return;
      el.dataset.bridgeId = bridgeId;
      el.setAttribute("tabindex", "0");
      el.setAttribute("role", "button");
      el.setAttribute("aria-label", tr(bridgeById[bridgeId].label || bridgeId));
      const open = (ev) => {
        ev.preventDefault();
        ev.stopPropagation();
        selectPerson(bridgeId, true);
      };
      el.addEventListener("pointerdown", (ev) => ev.stopPropagation());
      el.addEventListener("click", open);
      el.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") open(ev);
      });
    };
    const tagEdgeEnds = (el, fromId, toId) => {
      el.dataset.edgeFrom = fromId;
      el.dataset.edgeTo = toId;
    };

    const drawEdge = (edge) => {
      const a = geom[edge.from];
      const b2 = geom[edge.to];
      if (!a || !b2) return;
      const route = routeBetween(a, b2);
      const { x1, y1, x2, y2, cx1, cx2, d, labelAt } = route;
      const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      path.setAttribute("d", d);
      path.setAttribute("fill", "none");
      tagEdgeEnds(path, edge.from, edge.to);
      if (edge.kind === "union") {
        path.setAttribute("stroke", "#b8922f");
        path.setAttribute("stroke-width", "7");
        path.setAttribute("class", "edge-marriage");
        const inner = document.createElementNS("http://www.w3.org/2000/svg", "path");
        inner.setAttribute("d", d);
        inner.setAttribute("fill", "none");
        inner.setAttribute("stroke", "#f7f5f0");
        inner.setAttribute("stroke-width", "2");
        inner.setAttribute("class", "edge-marriage-inner");
        tagEdgeEnds(inner, edge.from, edge.to);
        if (dimmed(edge.from, query) && dimmed(edge.to, query)) {
          path.setAttribute("opacity", "0.18");
          path.dataset.revealOpacity = "0.18";
          inner.setAttribute("opacity", "0.18");
          inner.dataset.revealOpacity = "0.18";
        } else if (edgeBranchDimmed(edge.from, edge.to)) {
          path.setAttribute("class", "edge-marriage edge-branch-dim");
          path.setAttribute("stroke", "#a89f90");
          path.setAttribute("opacity", "0.28");
          path.dataset.revealOpacity = "0.28";
          inner.setAttribute("opacity", "0.22");
          inner.dataset.revealOpacity = "0.22";
        }
        svg.appendChild(path);
        svg.appendChild(inner);
        return;
      }
      const bridgeForDraw = edge.bridgeId ? bridgeById[edge.bridgeId] : null;
      const tieEdge = !!(bridgeForDraw && (TIE_KINDS.has(bridgeForDraw.kind) || TIE_KINDS.has(bridgeForDraw.status)));
      const passes = !!bridgeForDraw && (bridgeForDraw.kind === "transmission" || bridgeForDraw.kind === "reconnaissance");
      const drawStatus = edge.status === "liaison-pignone" ? edge.status : tieEdge
        ? passes ? bridgeForDraw.kind : (bridgeForDraw.kind === "acte" || bridgeForDraw.status === "acte" ? "acte-nomme" : (bridgeForDraw.kind || bridgeForDraw.status))
        : edge.status;
      const style = statusDraw(drawStatus);
      path.setAttribute("stroke", style.color);
      path.setAttribute("stroke-width", String(style.width));
      if (style.dash) path.setAttribute("stroke-dasharray", style.dash);
      if (passes) {
        path.setAttribute("class", `edge-passes edge-${drawStatus}`);
        if (drawStatus === "transmission") {
          /* Drawn from giver to receiver, with a vertex halfway to carry the arrow. */
          let pts = [route.p0, route.p1, route.p2, route.p3];
          if (route.mode === "vertical" && a.y > b2.y) pts = pts.reverse();
          const mid = (p, q) => ({ x: (p.x + q.x) / 2, y: (p.y + q.y) / 2 });
          const [q0, q1, q2] = [mid(pts[0], pts[1]), mid(pts[1], pts[2]), mid(pts[2], pts[3])];
          const [r0, r1] = [mid(q0, q1), mid(q1, q2)];
          const xy = (p) => `${p.x} ${p.y}`;
          path.setAttribute("d", `M ${xy(pts[0])} C ${xy(q0)}, ${xy(r0)}, ${xy(mid(r0, r1))} C ${xy(r1)}, ${xy(q2)}, ${xy(pts[3])}`);
          path.setAttribute("marker-mid", "url(#arrow-transmission)");
          path.setAttribute("marker-end", "url(#arrow-transmission)");
        }
      }
      /* In the transmission view, a line leaving the paths of the house steps back too. */
      const fade = lineMode === "transmission" && !query
        ? dimmed(edge.from, query) || dimmed(edge.to, query)
          || (tieEdge && !["transmission", "reconnaissance", "legs"].includes(drawStatus))
        : dimmed(edge.from, query) && dimmed(edge.to, query);
      const branchFade = edgeBranchDimmed(edge.from, edge.to);
      if (fade) {
        path.setAttribute("opacity", "0.18");
        path.dataset.revealOpacity = "0.18";
      } else if (branchFade) {
        path.setAttribute("class", `${path.getAttribute("class") || ""} edge-branch-dim`.trim());
        path.setAttribute("stroke", "#a89f90");
        path.setAttribute("opacity", "0.28");
        path.dataset.revealOpacity = "0.28";
      }
      const onSpine = !tieEdge && SPINE.includes(edge.from) && SPINE.includes(edge.to);
      if (onSpine && !branchFade) {
        path.setAttribute("class", `${path.getAttribute("class") || ""} edge-spine`.trim());
        path.setAttribute("stroke", "#1c3568");
        path.setAttribute("stroke-width", String(Math.max(2.4, Number(path.getAttribute("stroke-width") || 1.5) + 0.6)));
      }
      const bridgeId = edge.bridgeId || "";
      if (bridgeId) {
        path.setAttribute("class", `${path.getAttribute("class") || ""} edge-bridge`.trim());
        path.dataset.bridgeId = bridgeId;
        const hit = document.createElementNS("http://www.w3.org/2000/svg", "path");
        hit.setAttribute("d", d);
        hit.setAttribute("fill", "none");
        hit.setAttribute("stroke", "transparent");
        hit.setAttribute("stroke-width", "16");
        hit.setAttribute("class", "edge-bridge-hit");
        hit.dataset.bridgeId = bridgeId;
        tagEdgeEnds(hit, edge.from, edge.to);
        bindBridgeEdge(hit, bridgeId);
        svg.appendChild(hit);
      }
      svg.appendChild(path);
      const caption = lineCaption(edge.edgeLabel);
      if (edge.kind !== "union" && caption && (labelAt || Math.abs(x2 - x1) > 36 || Math.abs(y2 - y1) > 24 || bridgeId)) {
        const half = Math.max(30, caption.length * 3.35);
        const tight = (boxA, boxB) =>
          boxA.x < boxB.x + boxB.w + 8 && boxA.x + boxA.w + 8 > boxB.x && boxA.y < boxB.y + boxB.h + 10 && boxA.y + boxA.h + 10 > boxB.y;
        const hits = (box) =>
          labelBoxes.some((other) => tight(other, box)) ||
          Object.values(geom).some((card) => tight(card, box));
        const betweenX = (cx1 + cx2) / 2;
        const betweenY = (y1 + y2) / 2;
        const bandPad = 160;
        const minBandX = Math.min(a.x, b2.x) - 48;
        const maxBandX = Math.max(a.x + a.w, b2.x + b2.w) + bandPad;
        const minBandY = Math.min(a.y, b2.y) - 56;
        const maxBandY = Math.max(a.y + a.h, b2.y + b2.h) + bandPad;
        const inBand = (c) => c.x >= minBandX && c.x <= maxBandX && c.y >= minBandY && c.y <= maxBandY;
        const candidates = [];
        if (labelAt) {
          candidates.push({ x: labelAt.x, y: labelAt.y });
          candidates.push({ x: betweenX, y: betweenY - 14 });
          for (let step = 1; step <= 22; step += 1) {
            const t = step / 22;
            candidates.push({ x: cx1 + (cx2 - cx1) * t, y: y1 + (y2 - y1) * t - 14 });
            candidates.push({ x: betweenX, y: betweenY - 14 - step * 15 });
            candidates.push({ x: betweenX, y: betweenY - 14 + step * 15 });
            candidates.push({ x: betweenX + step * 11, y: betweenY - 14 });
            candidates.push({ x: betweenX - step * 11, y: betweenY - 14 });
            candidates.push({ x: labelAt.x, y: labelAt.y - step * 15 });
            candidates.push({ x: labelAt.x, y: labelAt.y + step * 15 });
          }
        } else {
          candidates.push({ x: betweenX, y: betweenY - 14 });
          for (let step = 1; step <= 18; step += 1) {
            candidates.push({ x: betweenX, y: betweenY - 14 - step * 15 });
            candidates.push({ x: betweenX + step * 12, y: betweenY - 14 });
            candidates.push({ x: betweenX - step * 12, y: betweenY - 14 });
            candidates.push({ x: betweenX, y: betweenY + step * 15 });
          }
        }
        let placed = null;
        for (const c of candidates) {
          if (c.y <= 18 || c.x < 24 || !inBand(c)) continue;
          const box = { x: c.x - half, y: c.y - 12, w: half * 2, h: 16 };
          if (!hits(box)) {
            placed = c;
            labelBoxes.push(box);
            break;
          }
        }
        if (!placed) {
          let lx = Math.min(maxBandX - 8, Math.max(minBandX + 8, labelAt ? labelAt.x : betweenX));
          let ly = Math.min(maxBandY - 8, Math.max(minBandY + 8, betweenY - 14));
          for (let step = 0; step < 40 && !placed; step += 1) {
            const trials = [
              { x: lx, y: ly + step * 14 },
              { x: lx, y: ly - step * 14 },
              { x: lx + step * 11, y: ly },
              { x: lx - step * 11, y: ly },
            ];
            for (const c of trials) {
              if (c.y <= 18 || c.x < 24 || !inBand(c)) continue;
              const box = { x: c.x - half, y: c.y - 12, w: half * 2, h: 16 };
              if (!hits(box)) {
                placed = c;
                labelBoxes.push(box);
                break;
              }
            }
          }
          if (!placed) {
            placed = { x: lx, y: ly };
            labelBoxes.push({ x: lx - half * 0.7, y: ly - 10, w: half * 1.4, h: 14 });
          }
        }
        const label = document.createElementNS("http://www.w3.org/2000/svg", "text");
        label.setAttribute("x", String(placed.x));
        label.setAttribute("y", String(placed.y));
        label.setAttribute("class", bridgeId ? "edge-label edge-label-bridge" : "edge-label");
        if (passes) {
          /* Beside the middle of the line, so that the arrow stays clear. */
          const half = cubicPoint(route.p0, route.p1, route.p2, route.p3, 0.5);
          label.setAttribute("class", "edge-label edge-label-bridge edge-label-passes");
          label.setAttribute("x", String(half.x + 34));
          label.setAttribute("y", String(half.y + 5));
        }
        else if (bridgeId && caption.length > 18) label.style.fontSize = "11px";
        if (fade) {
          label.setAttribute("opacity", "0.25");
          label.dataset.revealOpacity = "0.25";
        } else if (branchFade) {
          label.setAttribute("class", `${label.getAttribute("class") || ""} edge-branch-dim`.trim());
          label.setAttribute("fill", "#9a9184");
          label.setAttribute("opacity", "0.35");
          label.dataset.revealOpacity = "0.35";
        }
        tagEdgeEnds(label, edge.from, edge.to);
        label.textContent = tr(caption);
        if (bridgeId) bindBridgeEdge(label, bridgeId);
        svg.appendChild(label);
      }
    };

    const flushReadyEdges = () => {
      for (let i = pendingEdges.length - 1; i >= 0; i -= 1) {
        const edge = pendingEdges[i];
        if (!painted.has(edge.from) || !painted.has(edge.to)) continue;
        pendingEdges.splice(i, 1);
        drawEdge(edge);
      }
    };

    const finishPaint = () => {
      stage.classList.remove("is-painting");
      treePaintRaf = null;
      treePaintDone = true;
      for (let i = pendingEdges.length - 1; i >= 0; i -= 1) {
        const edge = pendingEdges[i];
        if (painted.has(edge.from) && painted.has(edge.to)) {
          pendingEdges.splice(i, 1);
          drawEdge(edge);
        }
      }
      const peopleCount = new Set(
        [...stage.querySelectorAll(".person-card")].map((card) => card.dataset.id)
      ).size;
      const jalons = stage.querySelectorAll(".bridge-card").length;
      setStatus(
        inEnglish()
          ? `${peopleCount} people · ${jalons} gaps`
          : `${peopleCount} personnes · ${jalons} jalons`
      );
      if (selectionCleared) {
        /* Empty click keeps the tree without a selected card. */
      } else if (selectedId) {
        const mapSel = window.PingonMap && typeof PingonMap.selected === "function" ? PingonMap.selected() : null;
        if (mapSel && String(mapSel).startsWith("nom-")) {
          neighbourFocusActive = true;
          stage.querySelectorAll(".person-card, .bridge-card").forEach((card) => {
            card.setAttribute("aria-selected", String(card.dataset.id === selectedId));
          });
          raiseSelectedNode();
        } else {
          selectPerson(selectedId, false);
        }
      } else if (byId["henry-aix-1225"]) selectPerson("henry-aix-1225", false);
      paintNeighbourHighlight(selectedId);
    };

    const paintOne = (id) => {
      const wrap = makeNodeWrap(id, model, query);
      if (!wrap) return;
      stage.appendChild(wrap);
      painted.add(id);
      flushReadyEdges();
    };

    // First visit: stream cards left→right as each DOM node is built.
    // Later re-renders paint at once. Reduced motion also paints at once.
    const progressive = !treePaintDone && !prefersReducedMotion() && orderedIds.length > 0;
    if (!progressive) {
      orderedIds.forEach(paintOne);
      finishPaint();
      return;
    }

    stage.classList.add("is-painting");
    let index = 0;
    const tick = () => {
      if (index < orderedIds.length) {
        paintOne(orderedIds[index]);
        index += 1;
        treePaintRaf = requestAnimationFrame(tick);
        return;
      }
      finishPaint();
    };
    treePaintRaf = requestAnimationFrame(tick);
  }

  function renderTree() {
    stage?.classList.toggle("is-transmission", lineMode === "transmission");
    const query = (searchInput?.value || "").trim().toLowerCase();
    const model = buildModel();
    const years = assignYears(model);
    const laid = layoutPositions(model, years);
    geom = laid.positions;
    layoutModel = model;
    layoutLanes = laid.lanes || layoutLanes;
    // Status, selection and highlight run when progressive paint finishes.
    renderCanvas(model, query);
    paintLaneLabels();
  }

  /** Clear tree highlight; keep the reading panel and selectedId as they are. */
  function clearTreeFocus() {
    neighbourFocusActive = false;
    paintNeighbourHighlight(null);
    stage.querySelectorAll(".person-card, .bridge-card").forEach((card) => {
      card.setAttribute("aria-selected", "false");
    });
    stage.querySelectorAll(".edge-bridge-hit, .edge-label-bridge, .edge-bridge").forEach((el) => {
      el.classList.remove("is-selected");
      el.setAttribute("aria-selected", "false");
    });
    /* Card being read stays above crossing lines. */
    raiseSelectedNode();
  }

  let drawerSheetOpen = false;

  function stackedDrawer() {
    return typeof matchMedia === "function" && matchMedia("(max-width: 1199px)").matches;
  }

  function drawerCloseHtml() {
    return `<button type="button" class="tree-drawer-close" aria-label="${escapeHtml(tr("Fermer"))}">×</button>`;
  }

  function syncDrawerSheet(open) {
    if (!drawer) return;
    drawerSheetOpen = !!open;
    const show = drawerSheetOpen || !stackedDrawer();
    drawer.classList.toggle("is-open", stackedDrawer() ? drawerSheetOpen : false);
    if (stackedDrawer()) drawer.hidden = !drawerSheetOpen;
    else drawer.hidden = false;
    document.body.classList.toggle("arbre-drawer-open", stackedDrawer() && drawerSheetOpen);
    if (!show && stackedDrawer()) drawer.scrollTop = 0;
  }

  function bindDrawerChrome() {
    if (!drawer) return;
    const btn = drawer.querySelector(".tree-drawer-close");
    if (btn) {
      btn.addEventListener("click", (ev) => {
        ev.preventDefault();
        clearSelection(false);
      });
    }
  }

  function shouldOpenDrawerSheet(id, scrollDrawer, hashBeforeSelect) {
    if (!stackedDrawer()) return true;
    if (scrollDrawer || drawerSheetOpen) return true;
    const hash = String(hashBeforeSelect || "").replace(/^#/, "");
    return !!(hash && (hash === id || MERGED[hash] === id));
  }

  function clearSelection(fromMap) {
    selectionCleared = true;
    selectedId = null;
    clearTreeFocus();
    if (drawer) {
      drawer.innerHTML = `<p class="empty">${escapeHtml(tr("Cliquez une fiche pour en lire la notice."))}</p>`;
    }
    syncDrawerSheet(false);
    if (!fromMap) {
      window.dispatchEvent(new CustomEvent("pingon-selection-clear", { detail: { source: "tree" } }));
    }
  }

  function eventLine(mark, value, extra) {
    if (!value && !extra) return "";
    return `<p class="evt"><b>${mark}</b> ${escapeHtml([value, extra].filter(Boolean).join(" · "))}</p>`;
  }

  function firstSource(p) {
    const list = p.sources || [];
    for (const item of list) {
      if (typeof item === "string" && item.trim()) return item.trim();
      if (item && item.label) return item.label;
    }
    return "";
  }

  function factRows(p) {
    const places = placesOf(p);
    const rows = [];
    const anchor = p.dateDisplay ? tr(D.glossFlag(p.dateDisplay)) : "";
    const cited = readableLabel(firstSource(p));
    const dateNoteEn =
      (inEnglish() && PingonI18n.person(p.id, "dateNote")) || tr(p.dateNote || "");
    if (!birthText(p) && anchor) {
      rows.push([tr("Repère"), anchor, "", dateNoteEn]);
    } else {
      rows.push([tr("Naissance"), birthText(p) || "—", places.birth || "", cited]);
    }
    const refined = (audit().refine || {})[p.id];
    rows.push([
      tr("Décès"),
      deathText(p) || "-",
      places.death || "",
      refined ? readableLabel(refined.note) : cited,
    ]);
    marriagesOf(p).forEach((union) => {
      rows.push([
        tr("Mariage"),
        union.date ? D.formatDate(union.date) : "—",
        [union.place, union.otherName].filter(Boolean).join(" · "),
        readableLabel(union.source || ""),
      ]);
    });
    ((audit().cardEvents || {})[p.id] || []).forEach((item) => {
      rows.push([D.speakEvent(item.label, item.date, item.place), "", "", item.source || ""]);
    });
    const cal = (audit().calendar || {})[p.id];
    if (cal) rows.push([tr("Calendrier"), D.formatDate(cal.gregorian), "", cal.note || ""]);
    return rows;
  }

  function renderConflicts() {
    if (!conflictBox) return;
    conflictBox.innerHTML = "";
  }

  function relEvidence(list, title, asParent) {
    if (!list.length) return "";
    const items = list
      .map((entry) => {
        const status = STATUS_LABEL[entry.status] || entry.status;
        return `<li><button type="button" data-goto="${escapeHtml(entry.id)}">${escapeHtml(entry.name)}</button> <span class="status-pill" data-status="${escapeHtml(entry.status)}">${escapeHtml(tr(status))}</span><span class="link-note">${linkedText(entry.source)}</span></li>`;
      })
      .join("");
    return `<p class="section-title">${title}</p><ul class="rel-list">${items}</ul>`;
  }

  function directNeighbourIds(id) {
    const out = new Set([id]);
    if (!id) return out;
    stage.querySelectorAll("[data-edge-from]").forEach((el) => {
      const fromId = el.dataset.edgeFrom;
      const toId = el.dataset.edgeTo;
      if (fromId === id && toId) out.add(toId);
      if (toId === id && fromId) out.add(fromId);
    });
    const bridge = bridgeById[id];
    if (bridge) {
      if (bridge.from) out.add(bridge.from);
      if (bridge.to) out.add(bridge.to);
      if (bridge.near) out.add(bridge.near);
    }
    const person = byId[id];
    if (person) {
      (person.parents || []).forEach((pid) => out.add(pid));
      spouseIds(person).forEach((sid) => out.add(sid));
      (data.people || []).forEach((other) => {
        if ((other.parents || []).includes(id)) out.add(other.id);
        if ((other.spouses || []).includes(id)) out.add(other.id);
      });
      (data.bridges || []).forEach((item) => {
        if (item.from === id || item.to === id || item.near === id) out.add(item.id);
      });
    }
    // Host card that carries this id as a spouse/kin chip.
    stage.querySelectorAll(".hz-node").forEach((node) => {
      const hostId = node.dataset.id;
      if (!hostId || hostId === id) return;
      if (node.querySelector(`[data-id="${id}"]`)) {
        out.add(hostId);
        out.add(id);
      }
    });
    return out;
  }

  /** Parents, spouses, children, and any bridge card that joins them — for tour framing. */
  function kinshipClusterIds(id) {
    const out = new Set([id]);
    if (!id) return out;
    const bridge = bridgeById[id];
    if (bridge) {
      if (bridge.from) out.add(bridge.from);
      if (bridge.to) out.add(bridge.to);
      if (bridge.near) out.add(bridge.near);
      return out;
    }
    const person = byId[id];
    if (!person) return out;
    (person.parents || []).forEach((pid) => out.add(pid));
    spouseIds(person).forEach((sid) => out.add(sid));
    (data.people || []).forEach((other) => {
      if ((other.parents || []).includes(id)) out.add(other.id);
      if ((other.spouses || []).includes(id)) out.add(other.id);
    });
    (data.bridges || []).forEach((item) => {
      if (item.from === id || item.to === id || item.near === id) out.add(item.id);
    });
    // Include spouse/kin chips drawn on the same host card.
    const host = stage.querySelector(`.hz-node[data-id="${CSS.escape(id)}"]`);
    host?.querySelectorAll("[data-id]").forEach((el) => {
      if (el.dataset.id) out.add(el.dataset.id);
    });
    return out;
  }

  function paintNeighbourHighlight(id) {
    if (!stage) return;
    if (!neighbourFocusActive || !id) {
      stage.classList.remove("is-neighbour-focus");
      stage.querySelectorAll(".is-neighbour").forEach((el) => el.classList.remove("is-neighbour"));
      stage.querySelectorAll(".is-neighbour-edge").forEach((el) => el.classList.remove("is-neighbour-edge"));
      return;
    }
    const neighbours = directNeighbourIds(id);
    stage.classList.add("is-neighbour-focus");
    stage.querySelectorAll(".hz-node").forEach((node) => {
      const ids = [node.dataset.id, ...[...node.querySelectorAll("[data-id]")].map((el) => el.dataset.id)].filter(Boolean);
      node.classList.toggle("is-neighbour", ids.some((nid) => neighbours.has(nid)));
    });
    stage.querySelectorAll("[data-edge-from]").forEach((el) => {
      const fromId = el.dataset.edgeFrom;
      const toId = el.dataset.edgeTo;
      const direct = fromId === id || toId === id;
      el.classList.toggle("is-neighbour-edge", direct);
    });
  }

  function selectBridge(bridge, scrollDrawer) {
    const hashBeforeSelect = location.hash.replace(/^#/, "");
    selectionCleared = false;
    selectedId = bridge.id;
    if ((scrollDrawer || hashBeforeSelect) && location.hash.replace(/^#/, "") !== bridge.id) {
      history.replaceState(null, "", `${location.pathname}${location.search}#${bridge.id}`);
    }
    if (scrollDrawer) neighbourFocusActive = true;
    stage.querySelectorAll(".person-card, .bridge-card").forEach((card) => {
      card.setAttribute("aria-selected", String(card.dataset.id === bridge.id));
    });
    stage.querySelectorAll(".edge-bridge-hit, .edge-label-bridge, .edge-bridge").forEach((el) => {
      const on = el.dataset.bridgeId === bridge.id;
      el.classList.toggle("is-selected", on);
      el.setAttribute("aria-selected", String(on));
    });
    paintNeighbourHighlight(bridge.id);
    raiseSelectedNode();
    const from = byId[bridge.from];
    const to = byId[bridge.to];
    const isTie = TIE_KINDS.has(bridge.kind) || TIE_KINDS.has(bridge.status);
    const tieBlurb = {
      transmission: "Transmission par acte : une branche remet ses armes ou ses terres à une autre branche de la maison.",
      reconnaissance: "Reconnaissance par acte : une branche en déclare une autre issue du même Pierre de Pingon.",
      donation: "Lien d’acte : une donation nommée entre deux personnes de l’arbre.",
      legs: "Lien d’acte : un legs ou une disposition testamentaire.",
      kinship: "Parenté nommée hors filiation directe (oncle, cousin, neveu…).",
      office: "Succession d’office ou transmission de charge.",
      chapel: "Lien de chapelle ou de rectorship nommé.",
      patronage: "Appui ou patronage nommé dans les sources.",
      acte: "Acte nommé qui lie deux personnes.",
      "acte-nomme": "Acte nommé qui lie deux personnes.",
    };
    const occupation = bridge.status === "liaison-pignone"
      ? "Deux maisons sur les mêmes chemins, qu’un historien de Naples tient en 1691 pour une seule famille. Leur parenté est vraisemblable."
      : isTie
      ? tieBlurb[bridge.kind] || tieBlurb[bridge.status] || "Lien nommé entre deux personnes de l’arbre."
      : bridge.status === "arret" || bridge.status === "acte"
        ? "L’arrêt de 1779 porte cette continuité. Ce jalon n’est pas une personne."
        : "La lignée se poursuit. Ce jalon n’est pas une personne.";
    drawer.innerHTML = `
      ${drawerCloseHtml()}
      <h2>${escapeHtml(tr(bridge.label))}</h2>
      <p class="drawer-occupation">${escapeHtml(tr(occupation))}</p>
      <p class="summary">${bridge.kind === "transmission" || bridge.kind === "reconnaissance"
        ? `${escapeHtml(tr(bridge.source))}</p><p class="src"><a href="chapitres.html#reunion-branches">${escapeHtml(tr("Comment la maison se transmet, 1566–1781"))}</a>`
        : linkedText(bridge.source)}</p>
      ${bridge.from ? `<p class="section-title">${escapeHtml(tr("De"))}</p>
      <ul class="rel-list"><li><button type="button" data-goto="${escapeHtml(bridge.from)}">${escapeHtml(from ? displayName(from) : bridge.from)}</button></li></ul>` : ""}
      ${bridge.to ? `<p class="section-title">${escapeHtml(tr("Vers"))}</p>
      <ul class="rel-list"><li><button type="button" data-goto="${escapeHtml(bridge.to)}">${escapeHtml(to ? displayName(to) : bridge.to)}</button></li></ul>` : ""}
      <div class="pill-list"><span class="status-pill" data-status="${escapeHtml(bridge.status)}">${escapeHtml(tr(STATUS_LABEL[bridge.status] || bridge.status))}</span></div>
    `;
    drawer.querySelectorAll("[data-goto]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const gid = btn.getAttribute("data-goto");
        selectPerson(gid, true);
        panTo(gid, Math.max(view.scale, 0.9));
      });
    });
    bindDrawerChrome();
    syncDrawerSheet(shouldOpenDrawerSheet(bridge.id, scrollDrawer, hashBeforeSelect));
    drawer.scrollTop = 0;
    if (scrollDrawer) drawer.focus?.({ preventScroll: true });
    if (!syncingFromMap) {
      window.dispatchEvent(new CustomEvent("pingon-person-select", { detail: { id: bridge.id, source: "tree" } }));
    }
  }

  function markLine(person) {
    const marks = person.marks || [];
    const bits = [];
    if (marks.includes("arret")) bits.push("Filiation reconnue par l’arrêt de 1779");
    else if (marks.includes("arret-nomme")) bits.push("Nommé dans l’arrêt de 1779");
    if (marks.includes("preuve")) bits.push("Preuve de noblesse");
    if (!bits.length) return "";
    return `<p class="summary">${bits.map((bit) => escapeHtml(tr(bit))).join(" · ")}</p>`;
  }

  function passagesHtml(id) {
    const items = passages[id] || [];
    if (!items.length) return "";
    return `<p class="section-title">${escapeHtml(tr("Dans l’histoire"))}</p>${items
      .map(
        (item) =>
          `<p class="summary">${escapeHtml(tr(item.text))}</p><p class="src"><a href="${escapeHtml(item.href)}">${escapeHtml(tr(item.where || item.href))}</a></p>`
      )
      .join("")}`;
  }

  function selectPerson(id, scrollDrawer) {
    if (bridgeById[id]) {
      selectBridge(bridgeById[id], scrollDrawer);
      return;
    }
    const p = byId[id];
    if (!p) return;
    const hashBeforeSelect = location.hash.replace(/^#/, "");
    selectionCleared = false;
    selectedId = id;
    if ((scrollDrawer || hashBeforeSelect) && location.hash.replace(/^#/, "") !== id) {
      history.replaceState(null, "", `${location.pathname}${location.search}#${id}`);
    }
    if (scrollDrawer) neighbourFocusActive = true;
    stage.querySelectorAll(".person-card, .bridge-card").forEach((card) => {
      card.setAttribute("aria-selected", String(card.dataset.id === id));
    });
    stage.querySelectorAll(".edge-bridge-hit, .edge-label-bridge, .edge-bridge").forEach((el) => {
      el.classList.remove("is-selected");
      el.setAttribute("aria-selected", "false");
    });
    paintNeighbourHighlight(id);
    raiseSelectedNode();

    const parents = (p.parentLinks || [])
      .map((link) => {
        const person = byId[link.id];
        return person ? { id: person.id, name: displayName(person), status: link.status, source: link.source } : null;
      })
      .filter(Boolean);
    const spouses = spouseIds(p).map((sid) => byId[sid]).filter(Boolean);
    const children = data.people
      .filter((person) => (person.parents || []).includes(p.id))
      .map((person) => {
        const link = evidenceLink(person, p.id);
        return { id: person.id, name: displayName(person), status: link.status, source: link.source };
      });
    const conflicts = conflictFor(p.id);
    const facts = factRows(p)
      .map(
        ([event, date, place, source]) =>
          `<tr><th>${escapeHtml(event)}</th><td>${escapeHtml(date)}</td><td>${escapeHtml(place)}</td><td>${linkedText(source, p.id)}</td></tr>`
      )
      .join("");
    const citedDates = conflicts
      .flatMap((item) => item.variants.map((variant) => window.PingonCite.dateVariant(variant, p.id)))
      .filter(Boolean);
    const conflictHtml = citedDates.length
      ? `<p class="section-title">${escapeHtml(tr("Dates relevées dans les sources"))}</p><ul class="rel-list">${citedDates
          .map((variant) => {
            const when = escapeHtml(readableLabel(D.formatDate(variant.value) || variant.value));
            const label = escapeHtml(leadCap(readableLabel(variant.label)));
            const attrs = variant.external ? ` target="_blank" rel="noopener noreferrer"` : "";
            return `<li><strong>${when}</strong>. <a href="${escapeHtml(variant.href)}"${attrs}>${label}</a></li>`;
          })
          .join("")}</ul>`
      : "";
    const hrefOf = (url) => {
      if (!url) return null;
      if (/^https?:\/\//i.test(url) || url.startsWith("mailto:")) return url;
      return url;
    };
    const sourceHtml = (sources) => {
      if (!sources || !sources.length) return "";
      const items = sources
        .map((s) => {
          const raw = typeof s === "string" ? s : s.label || s.title || "Source";
          const label = escapeHtml(leadCap(readableLabel(raw)));
          const kind = s.kind ? `<span class="src-kind">${escapeHtml(s.kind)}</span>` : "";
          const hit = s.url ? { href: hrefOf(s.url), external: /^https?:\/\//i.test(s.url) } : window.PingonCite.resolve(raw);
          if (hit && hit.href) {
            const attrs = hit.external ? ` target="_blank" rel="noopener noreferrer"` : "";
            return `<li>${kind}<a href="${escapeHtml(hit.href)}"${attrs}>${label}</a></li>`;
          }
          return `<li>${kind}${label}</li>`;
        })
        .join("");
      return `<p class="section-title">${escapeHtml(tr("Sources"))}</p><ul class="source-list">${items}</ul>`;
    };
    const mediaHtml = (media) => {
      if (!media || !media.length) return "";
      const figs = media
        .map((m) => {
          const src = escapeHtml(hrefOf(m.src) || "");
          const cap = escapeHtml(tr(m.caption || ""));
          const credit = m.credit ? `<span class="media-credit">${escapeHtml(tr(m.credit))}</span>` : "";
          const link = m.url ? `<a href="${escapeHtml(hrefOf(m.url))}" target="_blank" rel="noopener noreferrer">source</a>` : "";
          return `<figure class="drawer-media"><img src="${src}" alt="${cap}" loading="lazy" /><figcaption>${cap}${credit ? " · " + credit : ""}${link ? " · " + link : ""}</figcaption></figure>`;
        })
        .join("");
      return `<p class="section-title">${escapeHtml(tr("Portraits & lieux"))}</p><div class="drawer-media-grid">${figs}</div>`;
    };
    const linkListHtml = (items, title) => {
      if (!items || !items.length) return "";
      const lis = items
        .map((it) => {
          const label = escapeHtml(readableLabel(it.label || it.title || "Lien"));
          const kind = it.kind ? `<span class="src-kind">${escapeHtml(tr(it.kind))}</span>` : "";
          const extra = [it.place, it.note].filter(Boolean).map((bit) => escapeHtml(tr(bit))).join(" - ");
          const url = hrefOf(it.url);
          const head = url ? `<a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer">${label}</a>` : label;
          return `<li>${kind}${head}${extra ? `<span class="link-note"> - ${extra}</span>` : ""}</li>`;
        })
        .join("");
      return `<p class="section-title">${title}</p><ul class="source-list">${lis}</ul>`;
    };
    const hyps = (data.bridges || [])
      .filter((bridge) => bridge.from === p.id || bridge.to === p.id || bridge.near === p.id)
      .map((bridge) => {
        const otherId = bridge.from === p.id ? bridge.to : bridge.to === p.id ? bridge.from : bridge.id;
        const other = byId[otherId] || bridgeById[otherId];
        const name = other && other.given ? displayName(other) : (other && other.label) || bridge.label;
        return {
          id: other && other.given ? otherId : bridge.id,
          name,
          status: bridge.kind === "transmission" || bridge.kind === "reconnaissance" ? bridge.kind : bridge.status,
          source: bridge.source,
        };
      });
    const spouseHtml = spouses.length
      ? `<p class="section-title">${tr("Union")}</p><ul class="rel-list">${spouses
          .map((person) => `<li><button type="button" data-goto="${person.id}">${escapeHtml(displayName(person))}</button></li>`)
          .join("")}</ul>`
      : "";
    const sibling = (audit().siblingNotes || {})[p.id];
    const occupationText = inEnglish() ? PingonI18n.person(p.id, "occupation") : "";
    const occupation = p.occupation
      ? `<p class="drawer-occupation">${escapeHtml(occupationText || readableLabel(p.occupation))}</p>`
      : "";
    const summaryText = (inEnglish() && PingonI18n.person(p.id, "summary")) || readableLabel(String(p.summary || tr("Les actes sont cités plus bas.")));

    drawer.innerHTML = `
      ${drawerCloseHtml()}
      <h2>${escapeHtml(displayName(p))}</h2>
      ${occupation}
      <p class="section-title">${escapeHtml(tr("Faits datés"))}</p>
      <table class="facts"><thead><tr><th>${escapeHtml(tr("Fait"))}</th><th>${escapeHtml(tr("Date"))}</th><th>${escapeHtml(tr("Lieu"))}</th><th>${escapeHtml(tr("Source"))}</th></tr></thead><tbody>${facts}</tbody></table>
      ${conflictHtml}
      <p class="section-title">${escapeHtml(tr("La personne"))}</p>
      ${summaryText
        .trim()
        .split(/\n\s*\n/)
        .map((para) => `<p class="summary">${escapeHtml(para.trim())}</p>`)
        .join("")}
      ${sibling ? `<p class="summary">${escapeHtml(readableLabel(sibling))}</p>` : ""}
      ${(p.aliases || []).length ? `<p class="summary">${escapeHtml(tr("On le nomme aussi"))} ${(p.aliases || []).map((alias) => escapeHtml(typeof alias === "string" ? alias : alias.label || alias.name || "")).filter(Boolean).join(", ")}.</p>` : ""}
      ${p.place ? `<p class="summary">${escapeHtml(tr(p.place))}</p>` : ""}
      ${p.dateNote ? `<p class="summary">${escapeHtml((inEnglish() && PingonI18n.person(p.id, "dateNote")) || readableLabel(p.dateNote))}</p>` : ""}
      ${markLine(p)}
      ${passagesHtml(p.id)}
      ${mediaHtml(p.media)}
      ${relEvidence(parents, tr("Parents"), true)}
      ${spouseHtml}
      ${relEvidence(children, tr("Enfants"), false)}
      ${relEvidence(hyps, tr("Dans la lignée"), false)}
      ${linkListHtml(p.possessions, tr("Maisons & possessions"))}
      ${linkListHtml(p.companies, tr("Entreprises"))}
      ${linkListHtml(p.links, tr("Articles, wikis & PDF"))}
      ${sourceHtml(p.sources)}
      <div class="btn-row">
        <a class="btn" href="monographie.html">${escapeHtml(tr("Histoire"))}</a>
        <a class="btn btn-ghost" href="recherche.html?view=pieces">${escapeHtml(tr("Voir les pièces"))}</a>
        <a class="btn btn-ghost" href="monographie.html#ponts-aranc">${escapeHtml(tr("La lignée d’Aranc"))}</a>
        <a class="btn btn-ghost" href="arbre.html?view=map#${escapeHtml(p.id)}">${escapeHtml(tr("Voir sur la carte"))}</a>
      </div>
      <div class="pill-list">
        <span class="pill">${escapeHtml(branchOf(p.branch))}</span>
        ${(p.tags || []).map((tag) => `<span class="pill">${escapeHtml(readableLabel(tag))}</span>`).join("")}
      </div>
      ${armsDrawerHtml(p)}
    `;
    drawer.querySelectorAll("[data-goto]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const gid = btn.getAttribute("data-goto");
        const target = byId[gid];
        if (target && !personLit(target)) {
          revealPersonFilter(target);
          renderChips();
          renderTree();
        }
        selectPerson(gid, true);
        panTo(gid, Math.max(view.scale, 0.9));
      });
    });
    bindDrawerChrome();
    syncDrawerSheet(shouldOpenDrawerSheet(id, scrollDrawer, hashBeforeSelect));
    drawer.scrollTop = 0;
    if (scrollDrawer) drawer.focus?.({ preventScroll: true });
    if (!syncingFromMap) {
      window.dispatchEvent(new CustomEvent("pingon-person-select", { detail: { id, source: "tree" } }));
    }
  }

  function syncHeaderOffset() {
    const header = document.querySelector(".site-header");
    if (!header) return;
    document.documentElement.style.setProperty(
      "--arbre-header-h",
      `${Math.ceil(header.getBoundingClientRect().height)}px`
    );
  }
  syncHeaderOffset();
  window.addEventListener("resize", syncHeaderOffset);

  async function init() {
    if (window.PingonI18n) await PingonI18n.ready;
    try {
      const res = await fetch("data/family.json", { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      data = await res.json();
      if (inEnglish()) {
        (data.bridges || []).forEach((bridge) => {
          ["label", "source", "edgeLabel"].forEach((field) => {
            const text = bridge[field] && PingonI18n.bridge(bridge.id, field);
            if (text) bridge[field] = text;
          });
        });
      }
      byId = Object.fromEntries(data.people.map((p) => [p.id, p]));
      try {
        const pres = await fetch("data/passages.json", { cache: "no-store" });
        if (pres.ok) passages = await pres.json();
      } catch (err) {
        passages = {};
      }
      focusSet = new Set(data.focusLine || []);
      buildCusyMembers();
      buildTransmissionSet();
      applyDefaultFilters();
      renderChips();
      renderConflicts();
      const asked = new URLSearchParams(location.search).get("person") || location.hash.replace(/^#/, "");
      const hash = MERGED[asked] || asked;
      const hashed = hash && (byId[hash] || (data.bridges || []).some((bridge) => bridge.id === hash));
      selectedId = hashed ? hash : "henry-aix-1225";
      if (hashed && (MERGED[asked] || location.search.includes("person="))) history.replaceState(null, "", `${location.pathname}${location.search}#${hash}`);
      renderTree();
      requestAnimationFrame(() => panTo(selectedId, 0.55));
      window.PingonTree = {
        panTo,
        animatePanTo,
        animateFitIds,
        animateViewTo,
        computeFitView,
        cancelPanAnim,
        cardScreenCenter,
        cardScreenBox,
        directNeighbourIds: (id) => directNeighbourIds(id),
        kinshipClusterIds: (id) => kinshipClusterIds(id),
        findSpineEdge,
        setSpineLineMode,
        spine: () => SPINE.slice(),
        select: (id, opts) => {
          const fromMap = !!(opts && opts.fromMap);
          syncingFromMap = fromMap;
          selectPerson(id, fromMap || !!(opts && opts.highlight));
          syncingFromMap = false;
          if (fromMap) panTo(id, Math.max(view.scale, 0.9));
        },
        reveal: (id, scale) => {
          if (!id || !byId[id]) return;
          if (!personLit(byId[id])) {
            revealPersonFilter(byId[id]);
            renderChips();
            renderTree();
          }
          selectionCleared = false;
          selectedId = id;
          neighbourFocusActive = true;
          stage.querySelectorAll(".person-card, .bridge-card").forEach((card) => {
            card.setAttribute("aria-selected", String(card.dataset.id === id));
          });
          paintNeighbourHighlight(id);
          raiseSelectedNode();
          panTo(id, scale != null ? scale : Math.max(view.scale, 0.9));
        },
        selected: () => selectedId,
        clearSelection: (fromMap) => clearSelection(!!fromMap),
        setDrawerOpen: (open) => syncDrawerSheet(!!open),
        clearTreeFocus,
        fit: () => fitIds(null, 0.95),
        fitIds: (ids, maxScale) => fitIds(ids, maxScale),
        fitSpine: () => fitIds(SPINE, 0.72),
        geom: () => geom,
        getView: () => ({ ...view }),
        setView: (next) => {
          if (!next) return;
          if (next.scale != null) view.scale = clampScale(next.scale);
          if (next.x != null) view.x = next.x;
          if (next.y != null) view.y = next.y;
          applyView();
        },
        timelinePx: () => PX,
        setTimelinePx: (value) => applyTimelineScale(value, true),
        crossings: () => {
          const model = buildModel();
          const routes = edgeList(model, geom)
            .filter((edge) => edge.kind !== "union")
            .map((edge) => ({
              from: edge.from,
              to: edge.to,
              kind: edge.kind,
              route: routeBetween(geom[edge.from], geom[edge.to]),
            }));
          const hits = [];
          Object.entries(geom).forEach(([id, card]) => {
            routes.forEach((item) => {
              if (id === item.from || id === item.to) return;
              if (routeHitsCard(item.route, card, 8).hit) hits.push({ through: id, from: item.from, to: item.to, kind: item.kind });
            });
          });
          return hits;
        },
        open: (id) => {
          const next = id && byId[id] ? id : null;
          if (!next) return;
          if (!personLit(byId[next])) {
            revealPersonFilter(byId[next]);
            renderChips();
            renderTree();
          }
          selectPerson(next, false);
        },
        cards: () => [...stage.querySelectorAll(".person-card")].map((card) => card.dataset.id),
        activeBranches: () => [...activeBranches],
        personLit: (id) => personLit(byId[id]),
        cusyOn: () => cusyOn,
      };
      window.dispatchEvent(new CustomEvent("pingon-tree-ready"));
    } catch (err) {
      drawer.innerHTML = `<p class="empty">${escapeHtml(tr("Impossible de charger l’arbre"))} (${escapeHtml(err.message)}).</p>`;
      setStatus(tr("Erreur de chargement"));
    }
  }

  searchInput?.addEventListener("input", () => {
    renderTree();
    const query = (searchInput.value || "").trim().toLowerCase();
    if (!query) return;
    const hit = data.people.find((person) =>
      `${displayName(person)} ${person.summary || ""}`.toLowerCase().includes(query)
    );
    if (hit) panTo(hit.id, Math.max(view.scale, 0.9));
  });

  document.getElementById("btn-all")?.addEventListener("click", () => {
    lineMode = false;
    applyDefaultFilters();
    renderChips();
    renderTree();
    requestAnimationFrame(() => fitIds(null, 0.9));
  });
  document.getElementById("btn-expand")?.addEventListener("click", () => {
    lineMode = false;
    applyDefaultFilters();
    renderChips();
    renderTree();
    requestAnimationFrame(() => fitIds(null, 0.9));
  });
  document.getElementById("btn-transmission")?.addEventListener("click", () => {
    setSpineLineMode("transmission");
    selectPerson("convention-1566", false);
    /* Frame the deeds themselves: from the two sons of Pierre to the deed of 1781. */
    requestAnimationFrame(() => fitIds(["francois-1424", "jean-frere-francois", ...TRANSMISSION_ENDS, "emmanuel-philibert", "louis-prangin-1634", "antoine-pere-gaspard"], 0.9));
  });
  document.getElementById("btn-line")?.addEventListener("click", () => {
    lineMode = "line";
    applyAllFilters();
    renderChips();
    renderTree();
    selectPerson("pont-1437-1644", false);
    requestAnimationFrame(() => fitIds(SPINE, 0.7));
  });
  document.getElementById("btn-zoom-in")?.addEventListener("click", () => zoomBy(1.18));
  document.getElementById("btn-zoom-out")?.addEventListener("click", () => zoomBy(1 / 1.18));
  document.getElementById("btn-zoom-fit")?.addEventListener("click", () => fitIds(null, 0.95));
  document.getElementById("btn-zoom-reset")?.addEventListener("click", () => {
    view = { x: 24, y: 16, scale: 0.86 };
    applyView();
    panTo("henry-aix-1225", 0.86);
  });

  const timelineScale = document.getElementById("timeline-scale");
  const timelineScaleLabel = document.getElementById("timeline-scale-label");
  const syncTimelineLabel = () => {
    if (!timelineScaleLabel) return;
    const unit = inEnglish() ? "px/yr" : "px/an";
    timelineScaleLabel.textContent = `${PX} ${unit}`;
  };
  const applyTimelineScale = (raw, refit) => {
    const next = Math.max(PX_MIN, Math.min(PX_MAX, Number(raw)));
    if (!Number.isFinite(next)) return;
    PX = Math.round(next * 2) / 2;
    if (timelineScale && Number(timelineScale.value) !== PX) timelineScale.value = String(PX);
    syncTimelineLabel();
    // Slider reflows keep a full paint (no second progressive stream).
    treePaintDone = true;
    renderTree();
    if (refit) requestAnimationFrame(() => fitIds(null, 0.95));
  };
  if (timelineScale) {
    timelineScale.min = String(PX_MIN);
    timelineScale.max = String(PX_MAX);
    timelineScale.step = "0.5";
    timelineScale.value = String(PX);
    syncTimelineLabel();
    timelineScale.addEventListener("input", () => applyTimelineScale(timelineScale.value, false));
    timelineScale.addEventListener("change", () => applyTimelineScale(timelineScale.value, true));
  }

  window.addEventListener("resize", () => {
    if (!drawer) return;
    if (!stackedDrawer()) {
      drawer.hidden = false;
      drawer.classList.remove("is-open");
      document.body.classList.remove("arbre-drawer-open");
    } else {
      syncDrawerSheet(drawerSheetOpen && !!selectedId);
    }
  });
  document.addEventListener("keydown", (ev) => {
    if (ev.key !== "Escape") return;
    if (stackedDrawer() && drawerSheetOpen) clearSelection(false);
  });

  window.addEventListener("hashchange", () => {
    const raw = location.hash.replace(/^#/, "");
    const id = MERGED[raw] || raw;
    if (!id || (!byId[id] && !(data.bridges || []).some((bridge) => bridge.id === id))) return;
    if (MERGED[raw]) history.replaceState(null, "", `${location.pathname}${location.search}#${id}`);
    if (byId[id] && !personLit(byId[id])) {
      revealPersonFilter(byId[id]);
      renderChips();
    }
    renderTree();
    selectPerson(id, true);
    panTo(id, Math.max(view.scale, 0.9));
  });

  if (viewport) {
    viewport.addEventListener(
      "wheel",
      (ev) => {
        ev.preventDefault();
        zoomBy(ev.deltaY < 0 ? 1.1 : 1 / 1.1, ev.clientX, ev.clientY);
      },
      { passive: false }
    );
    // Safari legacy gesture events would otherwise page-zoom the document.
    ["gesturestart", "gesturechange", "gestureend"].forEach((type) => {
      viewport.addEventListener(type, (ev) => ev.preventDefault(), { passive: false });
    });
    viewport.addEventListener("pointerdown", (ev) => {
      if (ev.pointerType !== "touch" && ev.button !== 0) return;
      const point = localPoint(ev.clientX, ev.clientY);
      const onCard = !!ev.target.closest("button, a, input, .person-card, .bridge-card, .edge-bridge-hit, .edge-label-bridge");
      activePointers.set(ev.pointerId, point);
      panMoved = false;
      panFromEmpty = !onCard;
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
      // Leave card/button taps alone so the person panel still opens.
      if (onCard) return;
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
        const clearFocus = panFromEmpty && !panMoved && !pinchState;
        dragging = false;
        dragOrigin = null;
        pinchState = null;
        panFromEmpty = false;
        panStart = null;
        viewport.classList.remove("is-panning");
        viewport.classList.remove("is-pinching");
        if (clearFocus) clearSelection(false);
      }
    };
    // Window-level so a tap that starts on a card still clears the pointer map.
    window.addEventListener("pointerup", endPointer);
    window.addEventListener("pointercancel", endPointer);
    viewport.addEventListener("lostpointercapture", endPointer);
  }

  init();
})();
