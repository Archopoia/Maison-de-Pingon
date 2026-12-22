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
  const ROW = 58;
  const PX = 5.4;
  const YEAR0 = 1180;
  const MIN_DX = 236;
  const PAD_X = 28;
  const PAD_Y = 46;

  const STATUS_DRAW = {
    acte: { dash: "", color: "#1e3d6e", width: 3.2, label: "" },
    "arret": { dash: "", color: "#8f7328", width: 3.1, label: "" },
    tradition: { dash: "1.2 3.4", color: "#1e3d6e", width: 1.8, label: "" },
    "collige": { dash: "1.2 3.4", color: "#1e3d6e", width: 1.8, label: "" },
  };

  const STATUS_LABEL = {
    acte: "Acte",
    "arret": "Arrêt de 1779",
    tradition: "Tradition familiale",
    "collige": "Sources familiales",
  };

  const SPINE = [
    "henry-aix-1225",
    "nicolas-aix",
    "bermond-aix-1332",
    "pont-bermond-pierre",
    "pierre-damoiseau",
    "francois-1424",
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
    "jean-1952",
    "hugues",
  ];

  const BRANCH_ORDER = [
    "savoy-tradition",
    "aranc-medieval",
    "savoy",
    "aranc",
    "dole",
    "collateral",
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
  /** @type {Set<string>} */
  let focusSet = new Set();
  let selectedId = null;
  let lineMode = false;
  /** @type {Record<string, any>} */
  let geom = {};

  const MIN_SCALE = 0.08;
  const MAX_SCALE = 3.2;

  let view = { x: 24, y: 16, scale: 0.82 };
  let dragging = false;
  let dragOrigin = null;
  /** @type {Map<number, { x: number, y: number }>} */
  const activePointers = new Map();
  /** @type {{ lastDist: number, lastMidX: number, lastMidY: number } | null} */
  let pinchState = null;

  function applyView() {
    stage.style.transform = `translate(${view.x}px, ${view.y}px) scale(${view.scale})`;
    const label = document.getElementById("zoom-label");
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
    const b = boundsOf(ids);
    const pad = 36;
    const vw = Math.max(200, viewport.clientWidth - pad * 2);
    const vh = Math.max(200, viewport.clientHeight - pad * 2);
    const sw = Math.max(1, b.maxX - b.minX);
    const sh = Math.max(1, b.maxY - b.minY);
    view.scale = Math.min(maxScale || 1, Math.max(MIN_SCALE, Math.min(vw / sw, vh / sh)));
    view.x = pad - b.minX * view.scale + Math.max(0, (vw - sw * view.scale) / 2);
    view.y = pad - b.minY * view.scale;
    applyView();
  }

  function panTo(id, scale) {
    const g = geom[id];
    if (!g || !viewport) return;
    if (scale) view.scale = scale;
    const rect = viewport.getBoundingClientRect();
    view.x = rect.width / 2 - (g.x + g.w / 2) * view.scale;
    view.y = rect.height / 2 - (g.y + g.h / 2) * view.scale;
    applyView();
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
    const given = String(p.given || "").trim();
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

  function visible(p) {
    return !!(p && activeBranches.has(p.branch));
  }

  function setStatus(msg) {
    if (statusEl) statusEl.textContent = msg;
  }

  function isPingon(person) {
    return /pingon/i.test(String((person && person.family) || ""));
  }

  function isAlly(person) {
    return !!person && !isPingon(person);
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
    const key = D.birthKey(p.birth);
    if (!key || key.prec === "bound") return null;
    return key.y;
  }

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
      return q.sex === "M" && /pingon/i.test(q.family || "");
    });
    return male || ids[0];
  }

  function renderChips() {
    if (!branchChips || !data) return;
    branchChips.innerHTML = "";
    const ordered = BRANCH_ORDER.map((id) => data.branches.find((b) => b.id === id)).filter(Boolean);
    ordered.forEach((b) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip";
      btn.textContent = branchOf(b.id);
      btn.setAttribute("aria-pressed", String(activeBranches.has(b.id)));
      btn.addEventListener("click", () => {
        if (activeBranches.has(b.id)) {
          if (activeBranches.size === 1) return;
          activeBranches.delete(b.id);
        } else activeBranches.add(b.id);
        renderChips();
        renderTree();
      });
      branchChips.appendChild(btn);
    });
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
    bridgeById = Object.fromEntries(bridges.map((bridge) => [bridge.id, bridge]));

    /** @type {Record<string, string|null>} */
    const layoutParent = {};
    const people = data.people.filter(visible);

    people.forEach((person) => {
      const inserted = bridges.find((bridge) => bridge.insert && bridge.to === person.id);
      if (inserted) {
        layoutParent[person.id] = inserted.id;
        return;
      }
      const claim = cards.find((bridge) => !bridge.insert && !bridge.reach && bridge.to === person.id);
      const father = agnaticParentId(person);
      if (claim && father) {
        const recorded = byId[father];
        const fatherHasAncestor = (recorded.parents || []).some((id) => byId[id]);
        layoutParent[person.id] = fatherHasAncestor ? father : claim.id;
        return;
      }
      if (father) {
        layoutParent[person.id] = father;
        return;
      }
      layoutParent[person.id] = claim ? claim.id : null;
    });
    cards.forEach((bridge) => {
      layoutParent[bridge.id] = bridge.from;
    });
    floats.forEach((bridge) => {
      layoutParent[bridge.id] = null;
    });
    extraEdges.forEach((bridge) => {
      if (!layoutParent[bridge.to]) layoutParent[bridge.to] = bridge.from;
    });

    const kids = {};
    const addKid = (parentId, childId) => {
      if (!parentId) return;
      if (!kids[parentId]) kids[parentId] = [];
      kids[parentId].push(childId);
    };
    Object.entries(layoutParent).forEach(([id, parentId]) => addKid(parentId, id));

    const full = new Set([...people.map((p) => p.id), ...bridgeIds]);
    const spouseOnly = new Set(
      people
        .filter((person) => {
          if ((person.parents || []).some((id) => byId[id])) return false;
          if (people.some((other) => (other.parents || []).includes(person.id))) return false;
          if (isPingon(person)) return false;
          return spouseIds(person).length > 0;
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
        spouseOnly.add(person.id);
        full.delete(person.id);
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

    const nodeIds = [...full].filter((id) => !sideOf[id] || full.has(id));
    const placed = new Set(nodeIds.filter((id) => !sideOf[id]));
    Object.keys(sideOf).forEach((id) => placed.add(id));
    people.forEach((person) => {
      if (!placed.has(person.id) && !spouseOnly.has(person.id) && !kinIds.has(person.id)) placed.add(person.id);
    });

    return { bridges, extraEdges, layoutParent, kids, sideOf, placed, spouseOnly, kinOf, kinIds };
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
        kinChips(sid, model).forEach((kid) => out.push({ id: kid, role: "kin" }));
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
      const locked = bridge ? bridge.layoutYear : person ? lockedBirth(person) : null;
      nodes[id] = {
        id,
        locked,
        floruit: person ? floruitOf(person) : bridge.layoutYear,
        year: locked,
      };
    });
    const kidsOf = (id) => (model.kids[id] || []).filter((kid) => nodes[kid]);
    for (let pass = 0; pass < 40; pass += 1) {
      let changed = false;
      ids.forEach((id) => {
        const node = nodes[id];
        if (node.locked != null) {
          if (node.year !== node.locked) {
            node.year = node.locked;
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
          else next = Math.max(parentYear + 26, earliestChild - 28);
        } else if (parentYear != null) {
          next = node.floruit != null && node.floruit > parentYear + 8 ? node.floruit : parentYear + 32;
        } else if (childYears.length) {
          const earliestChild = Math.min(...childYears);
          next = node.floruit != null && node.floruit < earliestChild ? node.floruit : earliestChild - 32;
        } else if (node.floruit != null) next = node.floruit;
        if (next !== node.year) {
          node.year = next;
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

  function overlaps(a, b) {
    return a.x < b.x + b.w + 10 && a.x + a.w + 10 > b.x && a.y < b.y + b.h + 8 && a.y + a.h + 8 > b.y;
  }

  function componentRoots(model) {
    return [...model.placed].filter((id) => {
      if (model.sideOf[id] || model.spouseOnly.has(id)) return false;
      const parentId = model.layoutParent[id];
      return !parentId || !model.placed.has(parentId);
    });
  }

  function layoutPositions(model, years) {
    const positions = {};
    const placedRects = [];
    const put = (id, preferY, x, main, direction) => {
      const h = nodeHeight(id, model.spouseOnly, model);
      let y = preferY;
      let step = 0;
      const hit = (yy) => placedRects.some((rect) => overlaps(rect, { x, y: yy, w: CARD_W, h }));
      while (step < 90 && hit(y)) {
        step += 1;
        y = preferY + (direction < 0 ? -step : step) * ROW;
        if (y < 36) y = preferY + step * ROW;
      }
      positions[id] = { x, y, w: CARD_W, h, main };
      placedRects.push(positions[id]);
    };

    const placeTree = (rootId, originY, main) => {
      const order = [];
      const seen = new Set();
      const walk = (id) => {
        if (!id || seen.has(id) || !model.placed.has(id) || model.sideOf[id]) return;
        seen.add(id);
        order.push(id);
        const kids = (model.kids[id] || []).filter((kid) => model.placed.has(kid) && !model.sideOf[kid]);
        kids.sort((a, b) => (years[a].year ?? 9999) - (years[b].year ?? 9999) || a.localeCompare(b, "fr"));
        kids.forEach(walk);
      };
      walk(rootId);
      order.forEach((id) => {
        const parentId = model.layoutParent[id];
        const yearX = xOfYear(years[id] && years[id].year);
        const parent = parentId && positions[parentId] && seen.has(parentId) ? positions[parentId] : null;
        const x = parent ? Math.max(yearX, parent.x + MIN_DX) : yearX;
        const prefer = parent ? parent.y : originY;
        put(id, prefer, x, main, 1);
      });
      return seen;
    };

    const roots = componentRoots(model).sort((a, b) => {
      if (a === "henry-aix-1225") return -1;
      if (b === "henry-aix-1225") return 1;
      return (years[a].year ?? 9999) - (years[b].year ?? 9999);
    });
    const sized = roots.map((id) => {
      const ids = new Set();
      const walk = (cur) => {
        if (!cur || ids.has(cur) || !model.placed.has(cur) || model.sideOf[cur]) return;
        ids.add(cur);
        (model.kids[cur] || []).forEach(walk);
      };
      walk(id);
      return { id, n: ids.size };
    });
    sized.sort((a, b) => b.n - a.n || (a.id === "henry-aix-1225" ? -1 : 1));
    const mainRoot = sized.length ? sized[0].id : null;
    const mainSeen = mainRoot ? placeTree(mainRoot, PAD_Y, true) : new Set();

    Object.entries(model.sideOf).forEach(([id, childId]) => {
      if (!positions[childId] || !mainSeen.has(childId)) return;
      const child = positions[childId];
      const x = Math.max(PAD_X, Math.min(xOfYear(years[id] && years[id].year), child.x - MIN_DX));
      put(id, Math.max(36, child.y - ROW), x, true, -1);
    });

    let bandTop = PAD_Y;
    placedRects.forEach((rect) => {
      if (rect.main) bandTop = Math.max(bandTop, rect.y + rect.h);
    });
    const others = sized.filter((item) => item.id !== mainRoot);
    bandTop += others.length ? 118 : 0;
    others.forEach((item) => {
      placeTree(item.id, bandTop, false);
    });
    Object.entries(model.sideOf).forEach(([id, childId]) => {
      if (positions[id] || !positions[childId]) return;
      const child = positions[childId];
      const x = Math.max(PAD_X, Math.min(xOfYear(years[id] && years[id].year), child.x - MIN_DX));
      put(id, Math.max(36, child.y - ROW), x, !!child.main, -1);
    });

    (data.bridges || []).forEach((bridge) => {
      if (!bridge.back || !positions[bridge.id] || !positions[bridge.to]) return;
      const node = positions[bridge.id];
      const target = positions[bridge.to];
      const others = Object.entries(positions)
        .filter(([key]) => key !== bridge.id)
        .map(([, rect]) => rect);
      const free = (y) => !others.some((rect) => overlaps(rect, { x: node.x, y, w: node.w, h: node.h }));
      let chosen = null;
      for (let step = 0; step < 36 && chosen == null; step += 1) {
        const ys = step === 0 ? [target.y] : [target.y - step * ROW, target.y + step * ROW];
        for (const y of ys) {
          if (y < 36) continue;
          if (free(y)) {
            chosen = y;
            break;
          }
        }
      }
      if (chosen != null) node.y = chosen;
    });

    return { positions, bandTop: others.length ? bandTop : null, inMain: mainSeen };
  }

  function edgeList(model) {
    const edges = [];
    const push = (from, to, status, source, kind, edgeLabel, back, lift) => {
      if (!geom[from] || !geom[to]) return;
      const key = `${from}|${to}|${kind}`;
      if (edges.some((edge) => `${edge.from}|${edge.to}|${edge.kind}` === key)) return;
      edges.push({ from, to, status, source, kind, edgeLabel: edgeLabel || "", back: !!back, lift: !!lift });
    };
    const extraOf = (from, to) =>
      (data.bridges || []).find((bridge) => bridge.edge && bridge.from === from && bridge.to === to);
    Object.entries(model.layoutParent).forEach(([id, parentId]) => {
      if (!parentId || !geom[id] || !geom[parentId]) return;
      if (bridgeById[id]) {
        const bridge = bridgeById[id];
        push(parentId, id, bridge.status, bridge.source, "bridge", bridge.edgeLabel);
        return;
      }
      if (bridgeById[parentId]) {
        const bridge = bridgeById[parentId];
        push(parentId, id, bridge.status, bridge.source, "bridge", bridge.edgeLabel);
        return;
      }
      const hinted = extraOf(parentId, id);
      if (hinted) {
        push(parentId, id, hinted.status, hinted.source, "ligne", hinted.edgeLabel, hinted.back, hinted.lift);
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
        push(bridge.from, bridge.to, bridge.status, bridge.source, "ligne", bridge.edgeLabel, bridge.back, bridge.lift);
        return;
      }
      if (bridge.reach && geom[bridge.id] && geom[bridge.to]) {
        push(bridge.id, bridge.to, bridge.status, bridge.source, "ligne", bridge.edgeLabel, bridge.back);
      }
    });
    const seenUnion = new Set();
    data.people.filter(visible).forEach((person) => {
      spouseIds(person).forEach((sid) => {
        if (!geom[person.id] || !geom[sid]) return;
        const key = [person.id, sid].sort().join("|");
        if (seenUnion.has(key)) return;
        seenUnion.add(key);
        edges.push({ from: person.id, to: sid, status: "union", source: "", kind: "union" });
      });
    });
    return edges;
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
    if (lineMode) return !SPINE.includes(id);
    return false;
  }

  function cardButton(person, role) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = role === "spouse" ? "person-card is-compact is-mini is-spouse" : role === "kin" ? "person-card is-compact is-mini is-kin" : "person-card is-compact";
    if (isAlly(person)) btn.classList.add("is-ally");
    if (person.allieNotable) btn.classList.add("is-ally-notable");
    btn.dataset.id = person.id;
    btn.dataset.role = role;
    btn.dataset.branch = person.branch;
    btn.style.borderLeftColor = isAlly(person) ? "#c3c0b8" : (branchMeta(person.branch).color || "#2f5a96");
    const marks = person.marks || [];
    const links = person.parentLinks || [];
    if (links.some((link) => link.status === "acte")) btn.classList.add("is-acte");
    if (marks.includes("arret") || marks.includes("arret-nomme")) btn.classList.add("is-arret");
    if (marks.includes("preuve")) btn.classList.add("is-preuve");
    const flag = D.yearFlag(person, marriagesOf(person));
    const bits = [];
    if (marks.includes("arret")) bits.push(`<span class="seal" title="Filiation reconnue par l’arrêt de 1779">1779</span>`);
    else if (marks.includes("arret-nomme")) bits.push(`<span class="seal" title="Nommé dans l’arrêt de 1779">1779</span>`);
    if (marks.includes("preuve")) bits.push(`<span class="seal seal-preuve" title="Preuve de noblesse">preuve</span>`);
    const seal = bits.join("");
    btn.innerHTML = `<span class="year-flag">${seal}${escapeHtml(tr(flag))}</span><span class="name">${escapeHtml(displayName(person))}</span>`;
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
    btn.dataset.id = bridge.id;
    btn.dataset.status = bridge.status;
    btn.dataset.kind = bridge.kind;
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

  function renderCanvas(model, bandTop, query) {
    stage.innerHTML = "";
    stage.classList.add("hz-tree");
    const b = boundsOf();
    const width = Math.max(900, b.maxX + 80);
    const drawnEdges = edgeList(model);
    let backExtra = 0;
    drawnEdges.forEach((edge) => {
      if (!edge.back) return;
      const a = geom[edge.from];
      const b2 = geom[edge.to];
      if (!a || !b2) return;
      const y1 = a.y + Math.min(CARD_H, a.h) / 2;
      const y2 = b2.y + Math.min(CARD_H, b2.h) / 2;
      if (b2.x + b2.w >= a.x) return;
      const drop = Math.max(92, Math.abs(y2 - y1) * 0.2 + 78);
      backExtra = Math.max(backExtra, Math.max(y1, y2) + drop + 28 - b.maxY);
    });
    const height = Math.max(640, b.maxY + 48 + Math.max(0, backExtra));
    stage.style.width = `${width}px`;
    stage.style.height = `${height}px`;

    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("class", "tree-svg");
    svg.setAttribute("width", String(width));
    svg.setAttribute("height", String(height));
    svg.setAttribute("aria-hidden", "true");

    for (let year = 1200; year <= 2020; year += 50) {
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

    const labelBoxes = [];
    drawnEdges.forEach((edge) => {
      const a = geom[edge.from];
      const b2 = geom[edge.to];
      const x1 = a.x + a.w;
      const y1 = a.y + Math.min(CARD_H, a.h) / 2;
      const x2 = b2.x;
      const y2 = b2.y + Math.min(CARD_H, b2.h) / 2;
      const backward = !!(edge.back && x2 < x1);
      if (edge.kind !== "union" && x2 < x1 && !backward) return;
      const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      let d;
      let labelAt = null;
      if (backward) {
        const xStart = a.x;
        const xEnd = b2.x + b2.w;
        const drop = Math.max(92, Math.abs(y2 - y1) * 0.2 + 78);
        const low = Math.max(y1, y2) + drop;
        d = `M ${xStart} ${y1} C ${xStart} ${low}, ${xEnd} ${low}, ${xEnd} ${y2}`;
        labelAt = { x: (xStart + xEnd) / 2, y: low - 8 };
      } else if (edge.lift) {
        const between = Object.entries(geom).filter(([id, card]) => {
          if (id === edge.from || id === edge.to) return false;
          if (card.x + card.w <= x1 + 6) return false;
          if (card.x >= x2 - 6) return false;
          return true;
        });
        const top = between.length ? Math.min(...between.map(([, card]) => card.y)) : Math.min(y1, y2) - 72;
        const yHigh = Math.max(36, top - 36);
        const blocked = (x, yFrom, yTo) => {
          const bandTop = Math.min(yFrom, yTo) - 5;
          const bandBot = Math.max(yFrom, yTo) + 5;
          return Object.entries(geom).some(([id, card]) => {
            if (id === edge.from || id === edge.to) return false;
            if (x < card.x - 8 || x > card.x + card.w + 8) return false;
            return card.y < bandBot && card.y + card.h > bandTop;
          });
        };
        let riseX = x1 + 20;
        for (let x = x1 + 12; x < x2 - 70; x += 6) {
          if (!blocked(x, y1, yHigh)) {
            riseX = x;
            break;
          }
        }
        let fallX = x2 - 20;
        for (let x = x2 - 12; x > riseX + 70; x -= 6) {
          if (!blocked(x, y2, yHigh)) {
            fallX = x;
            break;
          }
        }
        const rad = Math.max(8, Math.min(18, riseX - x1 - 4, x2 - fallX - 4, (fallX - riseX) / 6, Math.abs(y1 - yHigh) / 5));
        d = `M ${x1} ${y1} H ${riseX - rad} Q ${riseX} ${y1} ${riseX} ${y1 - rad} V ${yHigh + rad} Q ${riseX} ${yHigh} ${riseX + rad} ${yHigh} H ${fallX - rad} Q ${fallX} ${yHigh} ${fallX} ${yHigh + rad} V ${y2 - rad} Q ${fallX} ${y2} ${fallX + rad} ${y2} H ${x2}`;
        labelAt = { x: (riseX + fallX) / 2, y: yHigh - 14 };
      } else {
        const dx = Math.max(28, (x2 - x1) / 2);
        d = `M ${x1} ${y1} C ${x1 + dx} ${y1}, ${x2 - dx} ${y2}, ${x2} ${y2}`;
      }
      path.setAttribute("d", d);
      path.setAttribute("fill", "none");
      if (edge.kind === "union") {
        // Marriage between two full cards: a solid double line in muted gold, distinct from the parent-child lines.
        path.setAttribute("stroke", "#b8922f");
        path.setAttribute("stroke-width", "7");
        path.setAttribute("class", "edge-marriage");
        const inner = document.createElementNS("http://www.w3.org/2000/svg", "path");
        inner.setAttribute("d", d);
        inner.setAttribute("fill", "none");
        inner.setAttribute("stroke", "#f7f5f0");
        inner.setAttribute("stroke-width", "2");
        inner.setAttribute("class", "edge-marriage-inner");
        if (dimmed(edge.from, query) && dimmed(edge.to, query)) {
          path.setAttribute("opacity", "0.18");
          inner.setAttribute("opacity", "0.18");
        }
        svg.appendChild(path);
        svg.appendChild(inner);
        return;
      } else {
        const style = statusDraw(edge.status);
        path.setAttribute("stroke", style.color);
        path.setAttribute("stroke-width", String(style.width));
        if (style.dash) path.setAttribute("stroke-dasharray", style.dash);
      }
      const fade = dimmed(edge.from, query) && dimmed(edge.to, query);
      if (fade) path.setAttribute("opacity", "0.18");
      svg.appendChild(path);
      const caption = lineCaption(edge.edgeLabel);
      if (edge.kind !== "union" && caption && (labelAt || x2 - x1 > 36)) {
        const lx = labelAt ? labelAt.x : (x1 + x2) / 2;
        let ly = labelAt ? labelAt.y : (y1 + y2) / 2 - 7;
        const half = Math.max(28, caption.length * 3.4);
        const boxAt = (yy) => ({ x: lx - half, y: yy - 10, w: half * 2, h: 12 });
        const tight = (a, b) => a.x < b.x + b.w + 2 && a.x + a.w + 2 > b.x && a.y < b.y + b.h + 2 && a.y + a.h + 2 > b.y;
        const hits = (box) =>
          labelBoxes.some((other) => tight(other, box)) ||
          Object.values(geom).some((card) => tight(card, box));
        let placedLabel = false;
        const attempts = labelAt ? 16 : 5;
        for (let attempt = 0; attempt < attempts; attempt += 1) {
          const box = boxAt(ly);
          if (ly > 18 && !hits(box)) {
            placedLabel = true;
            labelBoxes.push(box);
            break;
          }
          ly -= 13;
        }
        if (!placedLabel) return;
        const label = document.createElementNS("http://www.w3.org/2000/svg", "text");
        label.setAttribute("x", String(lx));
        label.setAttribute("y", String(ly));
        label.setAttribute("class", "edge-label");
        if (edge.lift) label.style.fontSize = "12px";
        if (fade) label.setAttribute("opacity", "0.25");
        label.textContent = tr(caption);
        svg.appendChild(label);
      }
    });
    stage.appendChild(svg);

    if (bandTop) {
      const note = document.createElement("p");
      note.className = "band-note";
      note.style.left = "16px";
      note.style.top = `${bandTop - 92}px`;
      note.textContent = tr(
        "D’autres porteurs du nom sont dessinés à la hauteur de leur temps : Michel, chapelain en 1457 ; Jean en 1532 ; Nicolas, prévôt de Mâcon ; Amédée, notaire à Poncin ; Claude à Saint-Romain en 1778 ; Charlotte à Dole ; Jeanne à Falletans ; Louis en 1828."
      );
      stage.appendChild(note);
    }

    Object.keys(geom).forEach((id) => {
      const g = geom[id];
      const wrap = document.createElement("div");
      wrap.className = "hz-node";
      wrap.style.left = `${g.x}px`;
      wrap.style.top = `${g.y}px`;
      wrap.style.width = `${CARD_W}px`;
      if (dimmed(id, query)) wrap.classList.add("is-dim");
      if (focusSet.has(id)) wrap.classList.add("is-focus");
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
      stage.appendChild(wrap);
    });
  }

  function renderTree() {
    const query = (searchInput?.value || "").trim().toLowerCase();
    const model = buildModel();
    const years = assignYears(model);
    const laid = layoutPositions(model, years);
    geom = laid.positions;
    renderCanvas(model, laid.bandTop, query);
    const peopleCount = new Set(
      [...stage.querySelectorAll(".person-card")].map((card) => card.dataset.id)
    ).size;
    const jalons = stage.querySelectorAll(".bridge-card").length;
    setStatus(
      inEnglish()
        ? `${peopleCount} people · ${jalons} gaps`
        : `${peopleCount} personnes · ${jalons} jalons`
    );
    if (selectedId) selectPerson(selectedId, false);
    else if (byId["henry-aix-1225"]) selectPerson("henry-aix-1225", false);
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
    const anchor = p.dateDisplay ? D.glossFlag(p.dateDisplay) : "";
    const cited = firstSource(p);
    if (!birthText(p) && anchor) {
      rows.push([tr("Repère"), anchor, "", p.dateNote || ""]);
    } else {
      rows.push([tr("Naissance"), birthText(p) || "—", places.birth || "", cited]);
    }
    const refined = (audit().refine || {})[p.id];
    rows.push([
      tr("Décès"),
      deathText(p) || "-",
      places.death || "",
      refined ? refined.note : cited,
    ]);
    marriagesOf(p).forEach((union) => {
      rows.push([
        tr("Mariage"),
        union.date ? D.formatDate(union.date) : "—",
        [union.place, union.otherName].filter(Boolean).join(" · "),
        union.source || "",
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

  function selectBridge(bridge, scrollDrawer) {
    selectedId = bridge.id;
    if (location.hash.replace(/^#/, "") !== bridge.id) history.replaceState(null, "", `#${bridge.id}`);
    stage.querySelectorAll(".person-card, .bridge-card").forEach((card) => {
      card.setAttribute("aria-selected", String(card.dataset.id === bridge.id));
    });
    const from = byId[bridge.from];
    const to = byId[bridge.to];
    drawer.innerHTML = `
      <h2>${escapeHtml(tr(bridge.label))}</h2>
      <p class="drawer-occupation">${escapeHtml(tr(bridge.status === "arret" || bridge.status === "acte"
        ? "L’arrêt de 1779 porte cette continuité. Ce jalon n’est pas une personne."
        : "La lignée se poursuit. Ce jalon n’est pas une personne."))}</p>
      <div class="pill-list"><span class="status-pill" data-status="${escapeHtml(bridge.status)}">${escapeHtml(tr(STATUS_LABEL[bridge.status] || bridge.status))}</span></div>
      <p class="summary">${linkedText(bridge.source)}</p>
      ${bridge.from ? `<p class="section-title">${escapeHtml(tr("De"))}</p>
      <ul class="rel-list"><li><button type="button" data-goto="${escapeHtml(bridge.from)}">${escapeHtml(from ? displayName(from) : bridge.from)}</button></li></ul>` : ""}
      ${bridge.to ? `<p class="section-title">${escapeHtml(tr("Vers"))}</p>
      <ul class="rel-list"><li><button type="button" data-goto="${escapeHtml(bridge.to)}">${escapeHtml(to ? displayName(to) : bridge.to)}</button></li></ul>` : ""}
    `;
    drawer.querySelectorAll("[data-goto]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const gid = btn.getAttribute("data-goto");
        selectPerson(gid, true);
        panTo(gid, Math.max(view.scale, 0.9));
      });
    });
    if (scrollDrawer) drawer.focus?.();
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
    selectedId = id;
    if (location.hash.replace(/^#/, "") !== id) history.replaceState(null, "", `#${id}`);
    stage.querySelectorAll(".person-card, .bridge-card").forEach((card) => {
      card.setAttribute("aria-selected", String(card.dataset.id === id));
    });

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
          const cap = escapeHtml(m.caption || "");
          const credit = m.credit ? `<span class="media-credit">${escapeHtml(m.credit)}</span>` : "";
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
          const kind = it.kind ? `<span class="src-kind">${escapeHtml(it.kind)}</span>` : "";
          const extra = [it.place, it.note].filter(Boolean).map(escapeHtml).join(" - ");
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
          status: bridge.status,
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
      <h2>${escapeHtml(displayName(p))}</h2>
      ${occupation}
      <div class="pill-list">
        <span class="pill">${escapeHtml(branchOf(p.branch))}</span>
        ${(p.tags || []).map((tag) => `<span class="pill">${escapeHtml(readableLabel(tag))}</span>`).join("")}
        ${""}
      </div>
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
      ${p.place ? `<p class="summary">${escapeHtml(p.place)}</p>` : ""}
      ${p.dateNote ? `<p class="summary">${escapeHtml(readableLabel(p.dateNote))}</p>` : ""}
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
      </div>
    `;
    drawer.querySelectorAll("[data-goto]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const gid = btn.getAttribute("data-goto");
        const target = byId[gid];
        if (target && !activeBranches.has(target.branch)) {
          activeBranches.add(target.branch);
          renderChips();
          renderTree();
        }
        selectPerson(gid, true);
        panTo(gid, Math.max(view.scale, 0.9));
      });
    });
    if (scrollDrawer) drawer.focus?.();
  }

  function setBranches(ids, select, scale) {
    lineMode = false;
    activeBranches = new Set(ids);
    renderChips();
    renderTree();
    if (select) {
      selectPerson(select, false);
      panTo(select, scale || 0.9);
    }
  }

  async function init() {
    if (window.PingonI18n) await PingonI18n.ready;
    try {
      const res = await fetch("data/family.json", { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      data = await res.json();
      byId = Object.fromEntries(data.people.map((p) => [p.id, p]));
      try {
        const pres = await fetch("data/passages.json", { cache: "no-store" });
        if (pres.ok) passages = await pres.json();
      } catch (err) {
        passages = {};
      }
      focusSet = new Set(data.focusLine || []);
      activeBranches = new Set(data.branches.map((b) => b.id));
      renderChips();
      renderConflicts();
      const asked = new URLSearchParams(location.search).get("person") || location.hash.replace(/^#/, "");
      const hash = MERGED[asked] || asked;
      const hashed = hash && (byId[hash] || (data.bridges || []).some((bridge) => bridge.id === hash));
      selectedId = hashed ? hash : "henry-aix-1225";
      if (hashed && (MERGED[asked] || location.search.includes("person="))) history.replaceState(null, "", `#${hash}`);
      renderTree();
      requestAnimationFrame(() => panTo(selectedId, 0.55));
      window.PingonTree = {
        panTo,
        fit: () => fitIds(null, 0.95),
        fitSpine: () => fitIds(SPINE, 0.72),
        geom: () => geom,
        open: (id) => {
          const next = id && byId[id] ? id : null;
          if (!next) return;
          if (!activeBranches.has(byId[next].branch)) {
            activeBranches.add(byId[next].branch);
            renderChips();
            renderTree();
          }
          selectPerson(next, false);
        },
        cards: () => [...stage.querySelectorAll(".person-card")].map((card) => card.dataset.id),
      };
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

  document.getElementById("btn-focus-aix")?.addEventListener("click", () => {
    setBranches(["savoy-tradition", "aranc-medieval", "savoy", "dole"], "henry-aix-1225", 0.8);
  });
  document.getElementById("btn-focus-aranc")?.addEventListener("click", () => {
    setBranches(["aranc", "collateral", "aranc-medieval", "dole"], "augustin-1761", 0.9);
  });
  document.getElementById("btn-focus-savoy")?.addEventListener("click", () => {
    setBranches(["savoy-tradition", "savoy", "aranc-medieval"], "emmanuel-philibert", 0.9);
  });
  document.getElementById("btn-all")?.addEventListener("click", () => {
    lineMode = false;
    activeBranches = new Set(data.branches.map((b) => b.id));
    renderChips();
    renderTree();
    requestAnimationFrame(() => fitIds(null, 0.9));
  });
  document.getElementById("btn-expand")?.addEventListener("click", () => {
    lineMode = false;
    activeBranches = new Set(data.branches.map((b) => b.id));
    renderChips();
    renderTree();
    requestAnimationFrame(() => fitIds(null, 0.9));
  });
  document.getElementById("btn-line")?.addEventListener("click", () => {
    lineMode = true;
    activeBranches = new Set(data.branches.map((b) => b.id));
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

  window.addEventListener("hashchange", () => {
    const raw = location.hash.replace(/^#/, "");
    const id = MERGED[raw] || raw;
    if (!id || (!byId[id] && !(data.bridges || []).some((bridge) => bridge.id === id))) return;
    if (MERGED[raw]) history.replaceState(null, "", `#${id}`);
    if (byId[id] && !activeBranches.has(byId[id].branch)) {
      activeBranches.add(byId[id].branch);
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
      const onCard = !!ev.target.closest("button, a, input, .person-card, .bridge-card");
      activePointers.set(ev.pointerId, point);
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
        viewport.classList.remove("is-panning");
        viewport.classList.remove("is-pinching");
      }
    };
    // Window-level so a tap that starts on a card still clears the pointer map.
    window.addEventListener("pointerup", endPointer);
    window.addEventListener("pointercancel", endPointer);
    viewport.addEventListener("lostpointercapture", endPointer);
  }

  init();
})();
