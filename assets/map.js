/* Carte de la maison : une épingle par fiche de l’arbre et par notice de l’arbre du nom. */
(() => {
  const mapHost = document.getElementById("family-map");
  if (!mapHost || typeof L === "undefined") return;

  const STATUS_DRAW = {
    acte: { dash: "", color: "#1e3d6e", width: 3.2 },
    arret: { dash: "", color: "#8f7328", width: 3.1 },
    tradition: { dash: "1.2 3.4", color: "#1e3d6e", width: 1.8 },
    collige: { dash: "1.2 3.4", color: "#1e3d6e", width: 1.8 },
    donation: { dash: "", color: "#4f6b3c", width: 2.55 },
    legs: { dash: "5 3", color: "#6a7a3e", width: 2.15 },
    kinship: { dash: "3 2.6", color: "#7a4558", width: 1.65 },
    office: { dash: "2.2 2.4", color: "#2f6a7a", width: 2.05 },
    chapel: { dash: "6 2 1.4 2", color: "#8a5a28", width: 1.85 },
    patronage: { dash: "1.4 2.4 4 2.4", color: "#5c6d86", width: 1.75 },
    "acte-nomme": { dash: "7 2.8", color: "#2a5a5a", width: 1.95 },
    "liaison-pignone": { dash: "2.6 2.4", color: "#3d9fd6", width: 2.45 },
    suite: { dash: "1.2 3.4", color: "#1e3d6e", width: 1.8 },
  };

  const NAME_TREE_COLOR = "#6b4c2a";
  const state = {
    family: null,
    places: null,
    notices: null,
    nameEdges: [],
    map: null,
    cluster: null,
    lineLayer: null,
    markers: new Map(),
    showFamily: true,
    showNameTree: true,
    showLabels: false,
    selectedId: null,
    hoverId: null,
  };

  function inEnglish() {
    return window.PingonI18n && PingonI18n.lang === "en";
  }

  function tr(fr, en) {
    if (inEnglish()) {
      if (window.PingonI18n) {
        const hit = PingonI18n.tr(fr);
        if (hit && hit !== fr) return hit;
      }
      return en || fr;
    }
    return fr;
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
    let given = String(p.given || "").trim();
    if (inEnglish() && p.id && window.PingonI18n) {
      const givenEn = PingonI18n.person(p.id, "given");
      if (givenEn) given = givenEn;
    }
    const family = String(p.family || "").trim();
    const part = p.particle ? `${p.particle} ` : "";
    const already = family && given.toLocaleLowerCase("fr").endsWith(family.toLocaleLowerCase("fr"));
    return `${already ? given : `${given} ${part}${family}`}`.replace(/\s+/g, " ").trim();
  }

  function noticeTitle(id) {
    const n = state.notices && state.notices[id];
    if (!n) return id;
    const L = inEnglish() ? "en" : "fr";
    return (n.title && (n.title[L] || n.title.fr)) || id;
  }

  function branchMeta(id) {
    const branches = (state.family && state.family.branches) || [];
    return branches.find((b) => b.id === id) || { id, label: id, color: "#5a675f" };
  }

  function darken(hex, amount) {
    const raw = String(hex || "#1e3d6e").replace("#", "");
    const n = raw.length === 3 ? raw.split("").map((c) => c + c).join("") : raw;
    const num = parseInt(n, 16);
    if (!Number.isFinite(num)) return "#1c3568";
    const r = Math.max(0, ((num >> 16) & 255) - amount);
    const g = Math.max(0, ((num >> 8) & 255) - amount);
    const b = Math.max(0, (num & 255) - amount);
    return `#${[r, g, b].map((v) => v.toString(16).padStart(2, "0")).join("")}`;
  }

  function fold(s) {
    return String(s || "")
      .normalize("NFKD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase();
  }

  function resolveFromGazetteer(raw) {
    const places = state.places;
    if (!places || !raw) return null;
    const aliases = places.aliases || {};
    if (aliases[raw]) return aliases[raw];
    const folded = fold(raw);
    for (const [label, key] of Object.entries(aliases)) {
      if (fold(label) === folded) return key;
    }
    const gaz = places.gazetteer || {};
    let best = null;
    for (const [key, row] of Object.entries(gaz)) {
      const labels = [row.label, row.labelEn, key];
      for (const lab of labels) {
        const needle = fold(lab);
        if (needle.length < 5) continue;
        if (folded.includes(needle) && (!best || needle.length > best.len)) {
          best = { key, len: needle.length };
        }
      }
    }
    return best ? best.key : null;
  }

  function entryFromKey(key, from, reason) {
    const row = (state.places.gazetteer || {})[key];
    if (!row) return null;
    return {
      placeKey: key,
      label: row.label,
      labelEn: row.labelEn,
      lat: row.lat,
      lon: row.lon,
      precision: row.precision,
      from,
      reason,
    };
  }

  function placeForPerson(person) {
    const stored = state.places.people && state.places.people[person.id];
    if (stored && stored.lat != null) return stored;
    const raw = (person.place || "").trim();
    if (raw) {
      const key = resolveFromGazetteer(raw);
      if (key) return entryFromKey(key, "place", `place : ${raw}`);
    }
    const blob = `${person.occupation || ""}\n${person.summary || ""}`;
    const key = resolveFromGazetteer(blob);
    if (key) return entryFromKey(key, "summary", `fiche : ${key}`);
    const seat = (state.places.branchSeats || {})[person.branch];
    if (seat) return entryFromKey(seat, "branch-seat", `siège de branche (${person.branch})`);
    return stored || null;
  }

  function placeForNotice(id, notice) {
    const stored = state.places.nameTree && state.places.nameTree[id];
    if (stored && stored.lat != null) return stored;
    const title = ((notice.title || {}).fr || "") + " " + ((notice.summary || {}).fr || "");
    const key = resolveFromGazetteer(title);
    if (key) return entryFromKey(key, "summary", `notice : ${key}`);
    return stored || null;
  }

  function datesOf(person) {
    const bits = [];
    if (person.birth) bits.push(person.birth);
    if (person.death) bits.push(person.death);
    return bits.join(" – ");
  }

  function armsSrc(person) {
    const ids = (person && person.arms) || [];
    const cat = (state.family && state.family.armsCatalog) || {};
    for (const id of ids) {
      if (cat[id] && cat[id].src) return cat[id].src;
    }
    return "";
  }

  function activeBranchIds() {
    if (window.PingonTree && typeof PingonTree.activeBranches === "function") {
      return new Set(PingonTree.activeBranches());
    }
    return new Set(((state.family && state.family.branches) || []).map((b) => b.id));
  }

  function allBranchesOn() {
    const all = ((state.family && state.family.branches) || []).map((b) => b.id);
    const on = activeBranchIds();
    return all.length > 0 && all.every((id) => on.has(id));
  }

  function personDimmed(person) {
    if (!person || allBranchesOn()) return false;
    return !activeBranchIds().has(person.branch);
  }

  function metersPerPixel(lat, zoom) {
    return (156543.03392 * Math.cos((lat * Math.PI) / 180)) / Math.pow(2, zoom);
  }

  function offsetLatLon(lat, lon, index, total, zoom) {
    if (total <= 1) return [lat, lon];
    const z = zoom == null ? (state.map ? state.map.getZoom() : 6) : zoom;
    const ring = Math.floor((Math.sqrt(index) + 0.001) * 1.15);
    const angle = index * 2.399963;
    let meters;
    if (z >= 11) {
      const px = 34 + ring * 30;
      meters = px * metersPerPixel(lat, z);
    } else {
      meters = 16 + ring * 10;
    }
    const dLat = (meters * Math.cos(angle)) / 111320;
    const dLon = (meters * Math.sin(angle)) / (111320 * Math.cos((lat * Math.PI) / 180) || 1);
    return [lat + dLat, lon + dLon];
  }

  function applyMarkerOffsets() {
    if (!state.map) return;
    const zoom = state.map.getZoom();
    state.markers.forEach((marker) => {
      const meta = marker._pingonOffset;
      if (!meta) return;
      const [lat, lon] = offsetLatLon(meta.lat, meta.lon, meta.index, meta.total, zoom);
      marker.setLatLng([lat, lon]);
    });
    if (state.hoverId) drawLines(state.hoverId);
    else if (state.selectedId && state.markers.has(state.selectedId)) drawLines(state.selectedId);
  }

  function pinHtml(opts) {
    const fill = opts.fill;
    const border = opts.border;
    const arms = opts.arms
      ? `<img class="map-pin-arms" src="${escapeHtml(opts.arms)}" alt="" width="16" height="18" />`
      : "";
    const label = state.showLabels
      ? `<span class="map-pin-label">${escapeHtml(opts.name)}</span>`
      : "";
    const shape = opts.kind === "name-tree" ? " is-name-tree" : "";
    const dim = opts.dim ? " is-dim" : "";
    return `<div class="map-pin${shape}${dim}" style="--pin-fill:${fill};--pin-border:${border}">
      <span class="map-pin-dot">${arms}</span>${label}
    </div>`;
  }

  function makeIcon(opts) {
    const w = state.showLabels ? 176 : 32;
    const h = state.showLabels ? 38 : 32;
    return L.divIcon({
      className: "map-pin-wrap",
      html: pinHtml(opts),
      iconSize: [w, h],
      iconAnchor: [16, 16],
      tooltipAnchor: [0, -14],
    });
  }

  function tooltipHtml(item) {
    const place = inEnglish() ? item.place.labelEn || item.place.label : item.place.label;
    const dates = item.dates ? `<span class="map-tip-dates">${escapeHtml(item.dates)}</span>` : "";
    return `<strong>${escapeHtml(item.name)}</strong><span>${escapeHtml(place)}</span>${dates}`;
  }

  function spouseIds(person) {
    const ids = new Set(person.spouses || []);
    (state.family.people || []).forEach((other) => {
      if ((other.spouses || []).includes(person.id)) ids.add(other.id);
    });
    return [...ids];
  }

  function connectionsOf(id) {
    const out = [];
    const person = (state.family.people || []).find((p) => p.id === id);
    if (person) {
      (person.parentLinks || []).forEach((link) => {
        out.push({ id: link.id, status: link.status || "tradition" });
      });
      (person.parents || []).forEach((pid) => {
        if (!out.some((row) => row.id === pid)) out.push({ id: pid, status: "tradition" });
      });
      spouseIds(person).forEach((sid) => out.push({ id: sid, status: "acte" }));
      (state.family.people || []).forEach((other) => {
        if ((other.parents || []).includes(id)) {
          const link = (other.parentLinks || []).find((row) => row.id === id);
          out.push({ id: other.id, status: (link && link.status) || "tradition" });
        }
      });
      (state.family.bridges || []).forEach((bridge) => {
        if (bridge.from === id || bridge.to === id || bridge.near === id) {
          const other = bridge.from === id ? bridge.to : bridge.to === id ? bridge.from : bridge.from;
          if (other) out.push({ id: other, status: bridge.status || bridge.kind || "tradition" });
        }
      });
    }
    return out;
  }

  function nameTreeConnections(noticeId) {
    const out = [];
    (state.nameEdges || []).forEach((edge) => {
      if (edge.from === noticeId) out.push(edge);
      else if (edge.to === noticeId) out.push({ ...edge, from: edge.to, to: edge.from });
    });
    return out;
  }

  function clearLines() {
    if (state.lineLayer) state.lineLayer.clearLayers();
  }

  function addLine(origin, target, draw) {
    const line = L.polyline([origin, target], {
      color: draw.color,
      weight: draw.width,
      dashArray: draw.dash || null,
      opacity: 0.92,
      interactive: false,
      pane: "pingonLines",
    });
    state.lineLayer.addLayer(line);
  }

  function drawLines(id) {
    clearLines();
    const from = state.markers.get(id);
    if (!from || !state.lineLayer) return;
    const origin = from.getLatLng();
    const seen = new Set();
    if (String(id).startsWith("nom-")) {
      const noticeId = String(id).slice(4);
      nameTreeConnections(noticeId).forEach((edge) => {
        const otherId = `nom-${edge.to}`;
        if (!edge.to || seen.has(otherId)) return;
        seen.add(otherId);
        const to = state.markers.get(otherId);
        if (!to) return;
        addLine(origin, to.getLatLng(), {
          color: edge.color || "#8f7328",
          width: edge.width || 2.2,
          dash: edge.dash || "",
        });
      });
      return;
    }
    connectionsOf(id).forEach((rel) => {
      if (!rel.id || seen.has(rel.id)) return;
      seen.add(rel.id);
      const to = state.markers.get(rel.id);
      if (!to) return;
      addLine(origin, to.getLatLng(), STATUS_DRAW[rel.status] || STATUS_DRAW.tradition);
    });
  }

  function openFamily(id) {
    state.selectedId = id;
    if (window.PingonTree && typeof PingonTree.select === "function") {
      PingonTree.select(id);
    } else if (location.hash.replace(/^#/, "") !== id) {
      history.replaceState(null, "", `${location.pathname}${location.search}#${id}`);
    }
    const marker = state.markers.get(id);
    if (marker && state.map) state.map.panTo(marker.getLatLng());
    const drawer = document.getElementById("tree-drawer");
    const row = drawer && drawer.querySelector(".btn-row");
    if (row && !row.querySelector("[data-open-tree]")) {
      const btn = document.createElement("a");
      btn.className = "btn btn-ghost";
      btn.href = `arbre.html#${encodeURIComponent(id)}`;
      btn.setAttribute("data-open-tree", "1");
      btn.textContent = tr("Voir la fiche sur l’arbre", "See the card on the tree");
      btn.addEventListener("click", (ev) => {
        ev.preventDefault();
        setViewMode("tree");
        if (window.PingonTree && typeof PingonTree.open === "function") PingonTree.open(id);
        if (window.PingonTree && typeof PingonTree.panTo === "function") {
          PingonTree.panTo(id, 0.9);
        }
        history.replaceState(null, "", `arbre.html#${id}`);
      });
      row.appendChild(btn);
    }
  }

  function openNotice(id) {
    state.selectedId = id;
    const drawer = document.getElementById("tree-drawer");
    const notice = state.notices[id];
    if (!drawer || !notice) return;
    const Lng = inEnglish() ? "en" : "fr";
    const title = (notice.title && (notice.title[Lng] || notice.title.fr)) || id;
    const summary = (notice.summary && (notice.summary[Lng] || notice.summary.fr)) || "";
    const href = notice.href || "chapitres.html#arbre-du-nom";
    const place = placeForNotice(id, notice);
    const placeLabel = place ? (inEnglish() ? place.labelEn || place.label : place.label) : "";
    drawer.innerHTML = `
      <h2>${escapeHtml(title)}</h2>
      <div class="pill-list"><span class="pill">${escapeHtml(tr("Arbre du nom", "Name tree"))}</span></div>
      ${placeLabel ? `<p class="summary">${escapeHtml(placeLabel)}</p>` : ""}
      <p class="summary">${escapeHtml(summary)}</p>
      <div class="btn-row">
        <a class="btn" href="${escapeHtml(href)}">${escapeHtml(tr("Voir l’arbre du nom", "See the name tree"))}</a>
        <a class="btn btn-ghost" href="chapitres.html#arbre-du-nom">${escapeHtml(tr("Chapitres", "Chapters"))}</a>
      </div>`;
    if (location.hash.replace(/^#/, "") !== `nom-${id}`) {
      history.replaceState(null, "", `${location.pathname}${location.search}#nom-${id}`);
    }
  }

  function bindMarker(marker, item) {
    marker.bindTooltip(tooltipHtml(item), {
      direction: "top",
      opacity: 0.96,
      className: "map-tip",
      sticky: true,
    });
    marker.on("mouseover", () => {
      state.hoverId = item.id;
      drawLines(item.id);
      marker.openTooltip();
    });
    marker.on("mouseout", () => {
      if (state.hoverId === item.id) state.hoverId = null;
      if (state.selectedId !== item.id) clearLines();
    });
    marker.on("click", () => {
      if (item.kind === "family") openFamily(item.id);
      else openNotice(item.noticeId);
      drawLines(item.id);
    });
  }

  function rebuildMarkers() {
    if (!state.cluster) return;
    state.cluster.clearLayers();
    state.markers.clear();
    clearLines();
    const buckets = new Map();
    const items = [];

    if (state.showFamily) {
      (state.family.people || []).forEach((person) => {
        const place = placeForPerson(person);
        if (!place || place.lat == null) return;
        items.push({
          id: person.id,
          kind: "family",
          name: displayName(person),
          dates: datesOf(person),
          place,
          person,
        });
      });
    }
    if (state.showNameTree) {
      Object.entries(state.notices || {}).forEach(([id, notice]) => {
        const place = placeForNotice(id, notice);
        if (!place || place.lat == null) return;
        items.push({
          id: `nom-${id}`,
          noticeId: id,
          kind: "name-tree",
          name: noticeTitle(id),
          dates: "",
          place,
          notice,
        });
      });
    }

    items.forEach((item) => {
      const key = item.place.placeKey || `${item.place.lat},${item.place.lon}`;
      if (!buckets.has(key)) buckets.set(key, []);
      buckets.get(key).push(item);
    });

    buckets.forEach((group) => {
      group.forEach((item, index) => {
        const [lat, lon] = offsetLatLon(
          item.place.lat,
          item.place.lon,
          index,
          group.length,
          state.map ? state.map.getZoom() : 6
        );
        let fill = NAME_TREE_COLOR;
        let border = darken(NAME_TREE_COLOR, 40);
        let arms = "";
        let dim = false;
        if (item.kind === "family") {
          const meta = branchMeta(item.person.branch);
          fill = meta.color || "#5a675f";
          border = item.person.arms && item.person.arms.length ? "#c9a227" : darken(fill, 46);
          arms = armsSrc(item.person);
          dim = personDimmed(item.person);
        }
        const marker = L.marker([lat, lon], {
          icon: makeIcon({
            fill,
            border,
            arms,
            name: item.name,
            kind: item.kind,
            dim,
          }),
          title: item.name,
          keyboard: true,
          riseOnHover: true,
        });
        marker._pingon = item;
        marker._pingonOffset = {
          lat: item.place.lat,
          lon: item.place.lon,
          index,
          total: group.length,
        };
        bindMarker(marker, item);
        state.cluster.addLayer(marker);
        state.markers.set(item.id, marker);
      });
    });

    const status = document.getElementById("map-status");
    if (status) {
      const familyCount = items.filter((item) => item.kind === "family").length;
      const nameCount = items.filter((item) => item.kind === "name-tree").length;
      status.textContent = tr(
        `${familyCount} fiches · ${nameCount} notices du nom`,
        `${familyCount} cards · ${nameCount} name-tree notices`
      );
    }
  }

  function inHouseView(latlng) {
    return latlng.lng >= -8 && latlng.lng <= 30 && latlng.lat >= 35 && latlng.lat <= 52;
  }

  function fitVisible(all) {
    const layers = [];
    state.markers.forEach((marker) => {
      const latlng = marker.getLatLng();
      if (all || inHouseView(latlng)) layers.push(latlng);
    });
    if (!layers.length || !state.map) return;
    state.map.fitBounds(L.latLngBounds(layers).pad(0.12));
  }

  function revealMarker(id, zoom) {
    const marker = state.markers.get(id);
    if (!marker || !state.map) return false;
    const targetZoom = zoom || 12;
    const show = () => {
      const again = state.markers.get(id) || marker;
      state.map.setView(again.getLatLng(), Math.max(state.map.getZoom(), targetZoom));
      applyMarkerOffsets();
      const placed = state.markers.get(id);
      if (placed) state.map.setView(placed.getLatLng(), Math.max(state.map.getZoom(), targetZoom));
    };
    if (state.cluster && typeof state.cluster.zoomToShowLayer === "function") {
      state.cluster.zoomToShowLayer(marker, show);
    } else {
      show();
    }
    return true;
  }

  function focusHash() {
    const hash = location.hash.replace(/^#/, "");
    if (!hash || !state.map || !state.markers.has(hash)) return false;
    return revealMarker(hash, 12);
  }

  function setViewMode(mode) {
    const app = document.getElementById("tree-app");
    const treeStage = document.getElementById("tree-viewport");
    const mapStage = document.getElementById("map-viewport");
    const treeOnly = document.querySelectorAll("[data-tree-only]");
    const mapOnly = document.querySelectorAll("[data-map-only]");
    const onMap = mode === "map";
    if (!onMap) window.dispatchEvent(new CustomEvent("pingon-show-tree"));
    if (app) app.classList.toggle("is-map", onMap);
    document.body.classList.toggle("is-map-view", onMap);
    if (treeStage) treeStage.hidden = onMap;
    if (mapStage) mapStage.hidden = !onMap;
    if (treeStage) treeStage.hidden = onMap;
    treeOnly.forEach((el) => {
      el.hidden = onMap;
    });
    mapOnly.forEach((el) => {
      el.hidden = !onMap;
    });
    document.querySelectorAll("[data-view-tab]").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.getAttribute("data-view-tab") === mode));
    });
    const url = new URL(location.href);
    if (onMap) url.searchParams.set("view", "map");
    else url.searchParams.delete("view");
    history.replaceState(null, "", url.pathname + url.search + url.hash);
    if (onMap && state.map) {
      setTimeout(() => {
        state.map.invalidateSize();
        const hash = location.hash.replace(/^#/, "");
        focusHash();
      }, 180);
    }
  }

  function currentView() {
    return new URLSearchParams(location.search).get("view") === "map" ? "map" : "tree";
  }

  function bindUi() {
    document.querySelectorAll("[data-view-tab]").forEach((btn) => {
      btn.addEventListener("click", () => setViewMode(btn.getAttribute("data-view-tab")));
    });
    document.getElementById("map-pins-only")?.addEventListener("click", () => {
      state.showLabels = false;
      syncOptionChips();
      rebuildMarkers();
    });
    document.getElementById("map-pins-names")?.addEventListener("click", () => {
      state.showLabels = true;
      syncOptionChips();
      rebuildMarkers();
    });
    document.getElementById("map-layer-family")?.addEventListener("click", () => {
      state.showFamily = true;
      state.showNameTree = false;
      syncOptionChips();
      rebuildMarkers();
    });
    document.getElementById("map-layer-name")?.addEventListener("click", () => {
      state.showFamily = false;
      state.showNameTree = true;
      syncOptionChips();
      rebuildMarkers();
    });
    document.getElementById("map-layer-both")?.addEventListener("click", () => {
      state.showFamily = true;
      state.showNameTree = true;
      syncOptionChips();
      rebuildMarkers();
    });
    document.getElementById("map-fit")?.addEventListener("click", () => fitVisible(true));
    document.getElementById("tree-search")?.addEventListener("input", () => {
      if (currentView() !== "map" || !state.family) return;
      const query = (document.getElementById("tree-search").value || "").trim().toLowerCase();
      if (!query) return;
      const hit = (state.family.people || []).find((person) =>
        `${displayName(person)} ${person.summary || ""}`.toLowerCase().includes(query)
      );
      if (hit && state.markers.has(hit.id)) {
        const marker = state.markers.get(hit.id);
        state.map.setView(marker.getLatLng(), Math.max(state.map.getZoom(), 9));
        marker.openTooltip();
      }
    });
    window.addEventListener("pingon-tree-ready", () => {
      rebuildMarkers();
      if (currentView() === "map") focusHash();
    });
    window.addEventListener("pingon-tree-filter", () => rebuildMarkers());
    window.addEventListener("hashchange", () => {
      const hash = location.hash.replace(/^#/, "");
      if (currentView() !== "map" || !hash) return;
      if (state.markers.has(hash)) revealMarker(hash, 12);
    });
  }

  function syncOptionChips() {
    const pins = document.getElementById("map-pins-only");
    const names = document.getElementById("map-pins-names");
    const family = document.getElementById("map-layer-family");
    const name = document.getElementById("map-layer-name");
    const both = document.getElementById("map-layer-both");
    if (pins) pins.setAttribute("aria-pressed", String(!state.showLabels));
    if (names) names.setAttribute("aria-pressed", String(state.showLabels));
    if (family) family.setAttribute("aria-pressed", String(state.showFamily && !state.showNameTree));
    if (name) name.setAttribute("aria-pressed", String(!state.showFamily && state.showNameTree));
    if (both) both.setAttribute("aria-pressed", String(state.showFamily && state.showNameTree));
  }

  async function boot() {
    if (window.PingonI18n) await PingonI18n.ready;
    const [family, places, notices, nameSvg] = await Promise.all([
      fetch("data/family.json").then((r) => r.json()),
      fetch("data/places.json").then((r) => r.json()),
      fetch("pieces/name-tree/notices.json").then((r) => r.json()),
      fetch("pieces/name-tree/arbre-du-nom.svg").then((r) => r.text()),
    ]);
    state.family = family;
    state.places = places;
    state.notices = notices;
    state.nameEdges = [];
    const svgDoc = new DOMParser().parseFromString(nameSvg, "image/svg+xml");
    svgDoc.querySelectorAll(".nt-edge[data-from][data-to]").forEach((edge) => {
      state.nameEdges.push({
        from: edge.getAttribute("data-from"),
        to: edge.getAttribute("data-to"),
        color: edge.getAttribute("stroke") || "#8f7328",
        width: Number(edge.getAttribute("stroke-width") || 2.2),
        dash: edge.getAttribute("stroke-dasharray") || "",
      });
    });
    if (currentView() === "map") {
      const treeStage = document.getElementById("tree-viewport");
      const mapStage = document.getElementById("map-viewport");
      if (treeStage) treeStage.hidden = true;
      if (mapStage) mapStage.hidden = false;
      document.getElementById("tree-app")?.classList.add("is-map");
    }
    state.map = L.map(mapHost, { scrollWheelZoom: true, tap: true }).setView([45.6, 6.0], 6);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(state.map);
    state.map.createPane("pingonLines");
    state.map.getPane("pingonLines").style.zIndex = 450;
    state.lineLayer = L.layerGroup().addTo(state.map);
    const clusterOpts = {
      showCoverageOnHover: false,
      spiderfyOnMaxZoom: true,
      disableClusteringAtZoom: 11,
      maxClusterRadius: 42,
    };
    state.cluster =
      typeof L.markerClusterGroup === "function"
        ? L.markerClusterGroup(clusterOpts)
        : L.layerGroup();
    state.map.addLayer(state.cluster);
    state.map.on("zoomend", applyMarkerOffsets);
    bindUi();
    syncOptionChips();
    rebuildMarkers();
    setViewMode(currentView());
    setTimeout(() => {
      if (!state.map) return;
      state.map.invalidateSize();
      if (!focusHash()) fitVisible(false);
    }, 220);
    window.PingonMap = {
      rebuild: rebuildMarkers,
      focus: (id) => {
        setViewMode("map");
        revealMarker(id, 14);
      },
      counts: () => ({
        family: [...state.markers.values()].filter((m) => m._pingon.kind === "family").length,
        nameTree: [...state.markers.values()].filter((m) => m._pingon.kind === "name-tree").length,
      }),
    };
  }

  boot().catch((err) => {
    mapHost.innerHTML = `<p class="empty">${escapeHtml(tr("Impossible de charger la carte", "Unable to load the map"))} (${escapeHtml(err.message)}).</p>`;
  });
})();
