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
  const ROW = 58;
  const PX = 5.4;
  const YEAR0 = 1180;
  const MIN_DX = 236;
  const PAD_X = 28;
  const PAD_Y = 46;

  const STATUS_DRAW = {
    acte: { dash: "", color: "#1e3d6e", width: 3.6, label: "" },
    "arrêt-officiel": { dash: "", color: "#8f7328", width: 3.15, label: "" },
    tradition: { dash: "3 4.5", color: "#a67c2a", width: 1.6, label: "" },
    "geneanet-probable": { dash: "7 4", color: "#3d6b8a", width: 1.45, label: "" },
    "non-prouvé": { dash: "1.2 4.5", color: "#7a4558", width: 1.2, label: "non prouvé" },
    hypothèse: { dash: "9 3 2 3", color: "#1f6b4a", width: 1.45, label: "" },
  };

  const STATUS_LABEL = {
    acte: "Acte original",
    "arrêt-officiel": "Arrêt de 1779",
    tradition: "Mémoire ou tradition",
    "geneanet-probable": "Arbre colligé",
    "non-prouvé": "Non prouvé",
    hypothèse: "Hypothèse",
  };

  const SPINE = [
    "henry-aix-1225",
    "nicolas-aix",
    "bermond-aix-1332",
    "pont-bermond-pierre",
    "pierre-damoiseau",
    "francois-1424",
    "pont-1437-1644",
    "jean-pigoz",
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

  /** @type {any} */
  let data = null;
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

  let view = { x: 24, y: 16, scale: 0.82 };
  let dragging = false;
  let dragOrigin = null;

  function applyView() {
    stage.style.transform = `translate(${view.x}px, ${view.y}px) scale(${view.scale})`;
    const label = document.getElementById("zoom-label");
    if (label) label.textContent = `${Math.round(view.scale * 100)} %`;
  }

  function zoomBy(factor, cx, cy) {
    if (!viewport) return;
    const rect = viewport.getBoundingClientRect();
    const px = (cx ?? rect.width / 2) - rect.left;
    const py = (cy ?? rect.height / 2) - rect.top;
    const next = Math.min(2.4, Math.max(0.08, view.scale * factor));
    const wx = (px - view.x) / view.scale;
    const wy = (py - view.y) / view.scale;
    view.scale = next;
    view.x = px - wx * view.scale;
    view.y = py - wy * view.scale;
    applyView();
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
    view.scale = Math.min(maxScale || 1, Math.max(0.08, Math.min(vw / sw, vh / sh)));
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
      status: "non-prouvé",
      source: "Lien présent dans la fiche, sans grade versé.",
    };
  }

  function statusDraw(status) {
    return STATUS_DRAW[status] || STATUS_DRAW["non-prouvé"];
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
    if (extras.length) text = `${text || tr("date absente")} · ${tr("aussi")} ${extras.join(" · ")}`;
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
    if (bridge.float) return true;
    const from = byId[bridge.from];
    const to = byId[bridge.to];
    return !!(from && to && visible(from) && visible(to));
  }

  function buildModel() {
    const all = (data.bridges || []).filter(bridgeVisible);
    const cards = all.filter((bridge) => !bridge.edge && !bridge.float);
    const hypothesisEdges = all.filter((bridge) => bridge.edge);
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
    hypothesisEdges.forEach((bridge) => {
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
          return spouseIds(person).length > 0;
        })
        .map((person) => person.id)
    );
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

    const nodeIds = [...full].filter((id) => !sideOf[id] || full.has(id));
    const placed = new Set(nodeIds.filter((id) => !sideOf[id]));
    Object.keys(sideOf).forEach((id) => placed.add(id));

    return { bridges, hypothesisEdges, layoutParent, kids, sideOf, placed, spouseOnly };
  }

  function nodeHeight(id, spouseOnly) {
    if (bridgeById[id]) return BRIDGE_H;
    const person = byId[id];
    if (!person) return CARD_H;
    const chips = spouseIds(person).filter((sid) => spouseOnly.has(sid) && visible(byId[sid]));
    return CARD_H + chips.length * SPOUSE_H;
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
      const h = nodeHeight(id, model.spouseOnly);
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

    return { positions, bandTop: others.length ? bandTop : null, inMain: mainSeen };
  }

  function edgeList(model) {
    const edges = [];
    const push = (from, to, status, source, kind, edgeLabel) => {
      if (!geom[from] || !geom[to]) return;
      const key = `${from}|${to}|${kind}`;
      if (edges.some((edge) => `${edge.from}|${edge.to}|${edge.kind}` === key)) return;
      edges.push({ from, to, status, source, kind, edgeLabel: edgeLabel || "" });
    };
    const hypothesisOf = (from, to) =>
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
      const hinted = hypothesisOf(parentId, id);
      if (hinted) {
        push(parentId, id, hinted.status, hinted.source, "hypothesis", hinted.edgeLabel);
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
        push(bridge.from, bridge.to, bridge.status, bridge.source, "hypothesis", bridge.edgeLabel);
        return;
      }
      if (bridge.reach && geom[bridge.id] && geom[bridge.to]) {
        push(bridge.id, bridge.to, bridge.status, bridge.source, "hypothesis", bridge.edgeLabel);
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
    btn.className = role === "spouse" ? "person-card is-compact is-mini is-spouse" : "person-card is-compact";
    btn.dataset.id = person.id;
    btn.dataset.role = role;
    btn.dataset.branch = person.branch;
    btn.style.borderLeftColor = branchMeta(person.branch).color || "#2f5a96";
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
    const kicker = bridge.float || bridge.kind === "hypothèse"
      ? "Hypothèse, pas un acte"
      : "Jalon, pas une personne";
    btn.innerHTML = `<span class="bridge-kicker">${escapeHtml(tr(kicker))}</span><span class="name">${escapeHtml(bridge.label)}</span>`;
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
    const height = Math.max(640, b.maxY + 48);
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
    edgeList(model).forEach((edge) => {
      const a = geom[edge.from];
      const b2 = geom[edge.to];
      const x1 = a.x + a.w;
      const y1 = a.y + Math.min(CARD_H, a.h) / 2;
      const x2 = b2.x;
      const y2 = b2.y + Math.min(CARD_H, b2.h) / 2;
      const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      const dx = Math.max(28, (x2 - x1) / 2);
      path.setAttribute("d", `M ${x1} ${y1} C ${x1 + dx} ${y1}, ${x2 - dx} ${y2}, ${x2} ${y2}`);
      path.setAttribute("fill", "none");
      if (edge.kind === "union") {
        path.setAttribute("stroke", "#b7c0ce");
        path.setAttribute("stroke-width", "1.25");
        path.setAttribute("stroke-dasharray", "2 3");
      } else {
        const style = statusDraw(edge.status);
        path.setAttribute("stroke", style.color);
        path.setAttribute("stroke-width", String(style.width));
        if (style.dash) path.setAttribute("stroke-dasharray", style.dash);
      }
      const fade = dimmed(edge.from, query) && dimmed(edge.to, query);
      if (fade) path.setAttribute("opacity", "0.18");
      svg.appendChild(path);
      const caption = edge.edgeLabel || statusDraw(edge.status).label;
      if (edge.kind !== "union" && caption && x2 - x1 > 36) {
        const lx = (x1 + x2) / 2;
        let ly = (y1 + y2) / 2 - 7;
        const half = Math.max(28, caption.length * 3.4);
        const boxAt = (yy) => ({ x: lx - half, y: yy - 10, w: half * 2, h: 12 });
        const tight = (a, b) => a.x < b.x + b.w + 2 && a.x + a.w + 2 > b.x && a.y < b.y + b.h + 2 && a.y + a.h + 2 > b.y;
        const hits = (box) =>
          labelBoxes.some((other) => tight(other, box)) ||
          Object.values(geom).some((card) => tight(card, box));
        let placedLabel = false;
        for (let attempt = 0; attempt < 5; attempt += 1) {
          const box = boxAt(ly);
          if (!hits(box)) {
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
        "Sans trait vers le tronc. La lignée de Cusy s’arrête, dans les fiches, à Jacques Sylvestre. Hyacinthe et Aimé-Vincent, et Antoine père de Gaspard, ne sont pas raccordés aux barons. Le dictionnaire de 1759 les dit frères, Hyacinthe, Gaspard et Marie-Hyacinthe, sans qu’un père soit versé. Symond Pingonis, en 1465, la fiche de l’aïeul Pierre des preuves de Malte, et le pont D restent à l’écart : aucune pièce ne les fait fils de quelqu’un du tronc. Jean de 1295 et les autres fiches isolées sont sur la même échelle."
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
        spouseIds(person)
          .filter((sid) => model.spouseOnly.has(sid) && visible(byId[sid]))
          .forEach((sid) => wrap.appendChild(cardButton(byId[sid], "spouse")));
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

  function factRows(p) {
    const places = placesOf(p);
    const rows = [];
    const anchor = p.dateDisplay ? D.glossFlag(p.dateDisplay) : "";
    if (!birthText(p) && anchor) {
      rows.push([tr("Repère"), anchor, "", p.dateNote || ""]);
    } else {
      rows.push([tr("Naissance"), birthText(p) || tr("Non datée"), places.birth || "", tr("La fiche")]);
    }
    const refined = (audit().refine || {})[p.id];
    rows.push([
      tr("Décès"),
      deathText(p) || "-",
      places.death || "",
      readableLabel(refined ? refined.note : tr("La fiche")),
    ]);
    marriagesOf(p).forEach((union) => {
      rows.push([
        tr("Mariage"),
        union.date ? D.formatDate(union.date) : tr("Date non connue"),
        [union.place, union.otherName].filter(Boolean).join(" · "),
        readableLabel(union.source || ""),
      ]);
    });
    ((audit().cardEvents || {})[p.id] || []).forEach((item) => {
      rows.push([D.speakEvent(item.label, item.date, item.place), "", "", readableLabel(item.source || "")]);
    });
    const cal = (audit().calendar || {})[p.id];
    if (cal) rows.push([tr("Calendrier"), D.formatDate(cal.gregorian), "", readableLabel(cal.note)]);
    return rows;
  }

  function renderConflicts() {
    if (!conflictBox) return;
    const conflicts = audit().conflicts || [];
    const uncertain = audit().uncertain || [];
    const rows = conflicts
      .map((item) => {
        const who = byId[item.personId] ? displayName(byId[item.personId]) : item.personId;
        const lead = (s) => String(s || "").replace(/^(\p{Ll})/u, (ch) => ch.toLocaleUpperCase("fr"));
        const said = {
          "anne-jasseron|1671/1673": "La fiche garde les deux années de naissance, 1671 et 1673.",
          "anne-jasseron|1673–1706|recherche.html": "L’archive porte 1673–1706, d’après l’arbre de Lucile.",
          "anne-jasseron|1673–1706|notice d'Anne": "La notice d’Anne porte « Anne Galeroz Jasseron », de 1673 à 1706, sur l’arbre de Lucile.",
          "joseph-1649|1649": "La fiche, en abrégé, donne 1649 pour la naissance.",
          "joseph-1649|30 XI 1650": "La notice cite une fiche d’arbre en ligne, qui donne le 30 novembre 1650.",
          "aime-vincent|1748": "La fiche retient 1748, d’après le titre de Devos en 1994 et le dossier.",
          "aime-vincent|1753": "La notice et l’archive donnent 1753, d’après l’arbre de Dubreuil.",
          "agathe-pingon|Claude, fils d'Alexis × Barbe Besson": "Les parents indiqués, l’arbre de Faust et la requête de 1906 donnent Claude, fils d’Alexis et de Barbe Besson. C’est le lien retenu pour le dessin.",
          "agathe-pingon|Pierre Claude (?), lecture du BMS 1789": "La fiche de Claude, père d’Agathe, le donne encore comme son enfant, d’après une lecture des registres de 1789. L’arbre de Faust ne le montre pas comme père.",
          "suzanne-cattin|children[] de Suzanne omet Antoine François, Jean Baptiste, Mamert, Marie Marguerite": "La liste des enfants de Suzanne omet Antoine François, Jean Baptiste, Mamert et Marie Marguerite, alors que ces enfants ont Suzanne parmi leurs parents.",
          "suzanne-cattin|children[] d'Agathe omet Mamert et Jean Claude ; children[] de Louise Bied omet Claude": "La liste des enfants d’Agathe omet Mamert et Jean Claude, et celle de Louise Bied omet Claude. Le dessin suit les parents indiqués.",
          "joseph-mollie|1725 = mariage 18 VI 1725 à Vieu-d’Izenave": "1725 est l’année du mariage, le 18 juin 1725 à Vieu-d’Izenave, et non une naissance.",
          "joseph-mollie|naissance absente": "La date de naissance n’est pas remplie. 1725 date le mariage.",
        };
        const variants = item.variants
          .map((variant) => {
            const key = `${item.personId}|${variant.value}`;
            const keyWhere = `${key}|${variant.where}`;
            const sentence = said[keyWhere] || said[key];
            if (sentence) return `<li>${escapeHtml(tr(sentence))}</li>`;
            const value = lead(readableLabel(D.formatDate(variant.value)));
            const where = lead(readableLabel(variant.where));
            const source = lead(readableLabel(variant.source));
            return `<li>${escapeHtml(where)} retient ${escapeHtml(value)}. ${escapeHtml(source)}.</li>`;
          })
          .join("");
        return `<section><h3>${escapeHtml(who)}</h3><p>${escapeHtml(readableLabel(item.question))}</p><ul>${variants}</ul></section>`;
      })
      .join("");
    const unsure = uncertain.map((line) => `<li>${escapeHtml(readableLabel(line))}</li>`).join("");
    conflictBox.innerHTML = `
      <details>
        <summary>${inEnglish()
          ? `Dates that do not agree. ${conflicts.length} disagreements stay side by side, and ${uncertain.length} dates are still to be settled.`
          : `Dates qui ne concordent pas. ${conflicts.length} désaccords restent en regard, et ${uncertain.length} dates sont encore à préciser.`}</summary>
        <div class="conflict-grid">${rows}</div>
        <h3>${escapeHtml(tr("Dates à préciser"))}</h3>
        <ul>${unsure}</ul>
      </details>
    `;
  }

  function relEvidence(list, title, asParent) {
    if (!list.length) return "";
    const items = list
      .map((entry) => {
        const status = STATUS_LABEL[entry.status] || entry.status;
        return `<li><button type="button" data-goto="${escapeHtml(entry.id)}">${escapeHtml(entry.name)}</button> <span class="status-pill" data-status="${escapeHtml(entry.status)}">${escapeHtml(tr(status))}</span><span class="link-note">${escapeHtml(readableLabel(entry.source))}</span></li>`;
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
      <h2>${escapeHtml(bridge.label)}</h2>
      <p class="drawer-occupation">${escapeHtml(tr(bridge.float
        ? "Cette carte n’est pas une personne, et ce n’est pas une filiation. C’est une hypothèse."
        : bridge.kind === "hypothèse"
          ? "Ce jalon n’est pas une personne. Le trait est une hypothèse, pas un acte."
          : "Ce jalon n’est pas une personne. Il marque des générations que les pièces ne nomment pas."))}</p>
      <div class="pill-list"><span class="status-pill" data-status="${escapeHtml(bridge.status)}">${escapeHtml(tr(STATUS_LABEL[bridge.status] || bridge.status))}</span></div>
      <p class="summary">${escapeHtml(bridge.source)}</p>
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
          `<tr><th>${escapeHtml(event)}</th><td>${escapeHtml(date)}</td><td>${escapeHtml(place)}</td><td>${escapeHtml(source)}</td></tr>`
      )
      .join("");
    const conflictHtml = conflicts
      .map(
        (item) =>
          `<p class="section-title">${escapeHtml(readableLabel(item.question))}</p><ul class="rel-list">${item.variants
            .map(
              (variant) =>
                `<li><strong>${escapeHtml(readableLabel(D.formatDate(variant.value)))}</strong>. ${escapeHtml(readableLabel(variant.where))}</li>`
            )
            .join("")}</ul>`
      )
      .join("");
    const hrefOf = (url) => {
      if (!url) return null;
      if (/^https?:\/\//i.test(url) || url.startsWith("mailto:")) return url;
      return url;
    };
    const leadCap = (text) => String(text || "").replace(/^(\p{Ll})/u, (ch) => ch.toLocaleUpperCase("fr"));
    const sourceHtml = (sources) => {
      if (!sources || !sources.length) return "";
      const items = sources
        .map((s) => {
          if (typeof s === "string") return `<li>${escapeHtml(leadCap(readableLabel(s)))}</li>`;
          const label = escapeHtml(leadCap(readableLabel(s.label || s.title || "Source")));
          const kind = s.kind ? `<span class="src-kind">${escapeHtml(s.kind)}</span>` : "";
          const url = hrefOf(s.url);
          if (url) return `<li>${kind}<a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer">${label}</a></li>`;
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
          name: `${bridge.edgeLabel ? `${bridge.edgeLabel} · ` : ""}${name}`,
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
    const summaryText = (inEnglish() && PingonI18n.person(p.id, "summary")) || readableLabel(String(p.summary || tr("Notice à compléter.")));

    drawer.innerHTML = `
      <h2>${escapeHtml(displayName(p))}</h2>
      ${occupation}
      <div class="pill-list">
        <span class="pill">${escapeHtml(branchOf(p.branch))}</span>
        ${(p.tags || []).map((tag) => `<span class="pill">${escapeHtml(readableLabel(tag))}</span>`).join("")}
        ${conflicts.length ? `<span class="pill conflict-pill">${escapeHtml(tr("conflit"))}</span>` : ""}
      </div>
      <p class="section-title">${escapeHtml(tr("Faits datés"))}</p>
      <table class="facts"><thead><tr><th>${escapeHtml(tr("Fait"))}</th><th>${escapeHtml(tr("Date"))}</th><th>${escapeHtml(tr("Lieu"))}</th><th>${escapeHtml(tr("Source"))}</th></tr></thead><tbody>${facts}</tbody></table>
      ${conflictHtml}
      <p class="section-title">${escapeHtml(tr("Notice"))}</p>
      ${summaryText
        .trim()
        .split(/\n\s*\n/)
        .map((para) => `<p class="summary">${escapeHtml(para.trim())}</p>`)
        .join("")}
      ${sibling ? `<p class="summary">${escapeHtml(readableLabel(sibling))}</p>` : ""}
      ${mediaHtml(p.media)}
      ${relEvidence(parents, tr("Parents"), true)}
      ${spouseHtml}
      ${relEvidence(children, tr("Enfants"), false)}
      ${relEvidence(hyps, tr("Hypothèses"), false)}
      ${linkListHtml(p.possessions, tr("Maisons & possessions"))}
      ${linkListHtml(p.companies, tr("Entreprises"))}
      ${linkListHtml(p.links, tr("Articles, wikis & PDF"))}
      ${sourceHtml(p.sources)}
      <div class="btn-row">
        <a class="btn" href="personnes.html#${escapeHtml(p.id)}">${escapeHtml(tr("Fiche personnes"))}</a>
        <a class="btn btn-ghost" href="recherche.html?view=pieces">${escapeHtml(tr("Voir les pièces"))}</a>
        <a class="btn btn-ghost" href="monographie.html#lacune-1424-1644">${escapeHtml(tr("La lacune 1424–1644"))}</a>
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
      focusSet = new Set(data.focusLine || []);
      activeBranches = new Set(data.branches.map((b) => b.id));
      renderChips();
      renderConflicts();
      const hash = location.hash.replace(/^#/, "");
      const hashed = hash && (byId[hash] || (data.bridges || []).some((bridge) => bridge.id === hash));
      selectedId = hashed ? hash : "henry-aix-1225";
      renderTree();
      requestAnimationFrame(() => panTo(selectedId, 0.55));
      window.PingonTree = {
        panTo,
        fit: () => fitIds(null, 0.95),
        fitSpine: () => fitIds(SPINE, 0.72),
        geom: () => geom,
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

  if (viewport) {
    viewport.addEventListener(
      "wheel",
      (ev) => {
        ev.preventDefault();
        zoomBy(ev.deltaY < 0 ? 1.1 : 1 / 1.1, ev.clientX, ev.clientY);
      },
      { passive: false }
    );
    viewport.addEventListener("pointerdown", (ev) => {
      if (ev.button !== 0) return;
      if (ev.target.closest("button, a, input, .person-card, .bridge-card")) return;
      ev.preventDefault();
      dragging = true;
      dragOrigin = { x: ev.clientX - view.x, y: ev.clientY - view.y };
      viewport.classList.add("is-panning");
      window.getSelection()?.removeAllRanges();
      viewport.setPointerCapture(ev.pointerId);
    });
    viewport.addEventListener("pointermove", (ev) => {
      if (!dragging || !dragOrigin) return;
      ev.preventDefault();
      view.x = ev.clientX - dragOrigin.x;
      view.y = ev.clientY - dragOrigin.y;
      applyView();
    });
    const endPan = (ev) => {
      if (!dragging) return;
      dragging = false;
      dragOrigin = null;
      viewport.classList.remove("is-panning");
      try {
        viewport.releasePointerCapture(ev.pointerId);
      } catch (_) {}
    };
    viewport.addEventListener("pointerup", endPan);
    viewport.addEventListener("pointercancel", endPan);
  }

  init();
})();
