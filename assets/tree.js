(() => {
  const D = window.PingonDates;
  const stage = document.getElementById("tree-canvas");
  const drawer = document.getElementById("tree-drawer");
  const searchInput = document.getElementById("tree-search");
  const branchChips = document.getElementById("branch-chips");
  const statusEl = document.getElementById("tree-status");
  const conflictBox = document.getElementById("date-conflicts");

  if (!stage || !drawer || !D) return;

  /** @type {any} */
  let data = null;
  /** @type {Record<string, any>} */
  let byId = {};
  /** @type {Record<string, any[]>} */
  let kidsOf = {};
  /** @type {Set<string>} */
  let activeBranches = new Set([
    "savoy-tradition",
    "aranc-medieval",
    "savoy",
    "aranc",
    "dole",
    "collateral",
  ]);
  /** @type {Set<string>} */
  let focusSet = new Set();
  /** @type {Set<string>} */
  let openIds = new Set();
  let selectedId = null;

  const BRANCH_ORDER = [
    "savoy-tradition",
    "aranc-medieval",
    "savoy",
    "aranc",
    "dole",
    "collateral",
  ];

  /* --- Canvas pan / zoom (all lines at once) --- */
  const viewport = document.getElementById("tree-viewport");
  let view = { x: 0, y: 0, scale: 1 };
  let dragging = false;
  let dragOrigin = null;

  function applyView() {
    if (!stage) return;
    stage.style.transform = `translate(${view.x}px, ${view.y}px) scale(${view.scale})`;
    const label = document.getElementById("zoom-label");
    if (label) label.textContent = `${Math.round(view.scale * 100)} %`;
  }

  function zoomBy(factor, cx, cy) {
    if (!viewport) return;
    const rect = viewport.getBoundingClientRect();
    const px = (cx ?? rect.width / 2) - rect.left;
    const py = (cy ?? rect.height / 2) - rect.top;
    const next = Math.min(2.8, Math.max(0.28, view.scale * factor));
    const wx = (px - view.x) / view.scale;
    const wy = (py - view.y) / view.scale;
    view.scale = next;
    view.x = px - wx * view.scale;
    view.y = py - wy * view.scale;
    applyView();
  }

  function resetView() {
    view = { x: 24, y: 16, scale: 0.72 };
    applyView();
  }

  function fitView() {
    if (!viewport || !stage) return;
    const pad = 48;
    const vw = viewport.clientWidth - pad * 2;
    const vh = viewport.clientHeight - pad * 2;
    const sw = Math.max(stage.scrollWidth, stage.offsetWidth, 800);
    const sh = Math.max(stage.scrollHeight, stage.offsetHeight, 600);
    const scale = Math.min(1.2, Math.max(0.28, Math.min(vw / sw, vh / sh)));
    view.scale = scale;
    view.x = pad + (vw - sw * scale) / 2;
    view.y = pad;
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
    const already =
      family && given.toLocaleLowerCase("fr").endsWith(family.toLocaleLowerCase("fr"));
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

  function primaryParentId(p) {
    const ids = (p.parents || []).filter((id) => byId[id]);
    if (!ids.length) return null;
    if (ids.length === 1) return ids[0];
    const focus = ids.find((id) => focusSet.has(id));
    if (focus) return focus;
    const male = ids.find((id) => {
      const q = byId[id];
      return q.sex === "M" && /pingon/i.test(q.family || "");
    });
    return male || ids[0];
  }

  function rebuildLinks() {
    kidsOf = {};
    for (const person of data.people) {
      const parentId = primaryParentId(person);
      if (!parentId) continue;
      if (!kidsOf[parentId]) kidsOf[parentId] = [];
      kidsOf[parentId].push(person);
    }
    for (const [parentId, list] of Object.entries(kidsOf)) {
      const order = byId[parentId].children || [];
      const rank = new Map(order.map((id, index) => [id, index]));
      list.sort((a, b) => (rank.get(a.id) ?? 999) - (rank.get(b.id) ?? 999));
    }
  }

  function orderedChildren(id) {
    const list = kidsOf[id] || [];
    const entries = list.map((person, index) => ({ p: person, i: index }));
    return D.orderSiblings(entries);
  }

  function personYear(p, seen) {
    const guard = seen || new Set();
    if (!p || guard.has(p.id)) return null;
    guard.add(p.id);
    const own =
      D.birthKey(p.birth) ||
      marriagesOf(p).map((item) => D.birthKey(item.date)).find(Boolean) ||
      D.birthKey(p.death);
    const years = [];
    if (own && own.prec !== "bound") years.push(own.y);
    else if (own) years.push(own.y);
    for (const child of kidsOf[p.id] || []) {
      const y = personYear(child, guard);
      if (y) years.push(y);
    }
    return years.length ? Math.min(...years) : null;
  }

  function isSpouseOnly(p) {
    if ((p.parents || []).some((id) => byId[id])) return false;
    if ((kidsOf[p.id] || []).length) return false;
    return spouseIds(p).length > 0;
  }

  function groupedIds() {
    const ids = new Set();
    for (const group of audit().claimedGroups || []) {
      group.memberIds.forEach((id) => ids.add(id));
    }
    return ids;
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

  function yearSpan(people) {
    const years = [];
    people.forEach((p) => {
      const y = personYear(p);
      if (y) years.push(y);
    });
    if (!years.length) return tr("sans millésime");
    const min = Math.min(...years);
    const max = Math.max(...years);
    return min === max ? String(min) : `${min}–${max}`;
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
        } else {
          activeBranches.add(b.id);
        }
        renderChips();
        renderTree();
      });
      branchChips.appendChild(btn);
    });
  }

  function eventLine(mark, value, extra) {
    if (!value && !extra) return "";
    return `<p class="evt"><b>${mark}</b> ${escapeHtml([value, extra].filter(Boolean).join(" · "))}</p>`;
  }

  function personButton(p, role) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "person-card";
    btn.dataset.id = p.id;
    btn.dataset.role = role;
    btn.dataset.branch = p.branch;
    btn.setAttribute("aria-selected", String(p.id === selectedId));
    if (focusSet.has(p.id)) btn.classList.add("is-focus");

    const places = placesOf(p);
    const birth = birthText(p);
    const death = deathText(p);
    const marriages = marriagesOf(p);
    const conflicts = conflictFor(p.id);
    const events = ((audit().cardEvents || {})[p.id] || []).slice(0, 3);
    const flag = D.yearFlag(p, marriages);

    const elle = p.sex === "F";
    const marriageHtml = marriages
      .map((union) => {
        const when = union.date ? D.whenPhrase(union.date) : "";
        const who = union.otherName || "";
        const place = union.place ? (inEnglish() ? `, at ${union.place}` : `, à ${union.place}`) : "";
        const verb = inEnglish() ? (elle ? "She marries" : "He marries") : elle ? "Elle épouse" : "Il épouse";
        const line = who
          ? `${verb} ${who}${when ? ` ${when}` : ""}${place}`
          : when
            ? `${inEnglish() ? (elle ? "She marries" : "He marries") : elle ? "Elle se marie" : "Il se marie"} ${when}${place}`
            : tr("Mariage sans date");
        return `<p class="evt">${escapeHtml(line)}${
          union.certainty === "fourchette" || union.certainty === "borne" ? ` <span class="muted">${escapeHtml(tr("(date incertaine)"))}</span>` : ""
        }</p>`;
      })
      .join("");

    const eventHtml = events
      .map((item) => `<p class="evt">${escapeHtml(D.speakEvent(item.label, item.date, item.place || ""))}</p>`)
      .join("");

    const birthExtra = places.birth || "";
    const deathExtra = places.death || "";
    const lieu =
      p.place && p.place !== birthExtra && p.place !== deathExtra
        ? `<p class="evt lieu"><b>${escapeHtml(tr("Lieu"))}</b> ${escapeHtml(p.place)}</p>`
        : "";

    btn.innerHTML = `
      <span class="year-flag" title="${escapeHtml(tr("Repère chronologique, pas un numéro de génération"))}">${escapeHtml(tr(flag))}</span>
      <p class="name">${escapeHtml(displayName(p))}</p>
      ${eventLine(tr("Naissance"), birth || tr("non datée"), birthExtra)}
      ${marriageHtml}
      ${eventLine(tr("Décès"), death || tr("non daté"), deathExtra)}
      ${lieu}
      ${eventHtml}
      <span class="tag">${escapeHtml(branchOf(p.branch))}</span>
      ${conflicts.length ? `<span class="conflict-badge">${escapeHtml(tr("deux dates"))}</span>` : ""}
    `;
    btn.addEventListener("click", () => selectPerson(p.id, true));
    return btn;
  }

  function unionBridge(union) {
    const el = document.createElement("div");
    el.className = "union-bridge";
    const when = union.date ? D.formatDate(union.date) : tr("sans date");
    el.innerHTML = `<span>${escapeHtml(when)}</span>${
      union.place ? `<small>${escapeHtml(union.place)}</small>` : ""
    }`;
    return el;
  }

  function citedLine(unions) {
    const cited = [];
    unions.forEach((union) => {
      (union.mentionedChildren || []).forEach((child) => {
        const bits = [child.name];
        if (child.birth) bits.push(`${tr("né")} ${D.formatDate(child.birth)}`);
        if (child.death) bits.push(`${tr("mort")} ${D.formatDate(child.death)}`);
        cited.push(bits.join(" "));
      });
    });
    if (!cited.length) return null;
    const p = document.createElement("p");
    p.className = "cited";
    p.textContent = `${tr("Cités dans la notice, sans fiche")} : ${cited.join(" · ")}`;
    return p;
  }

  function makeNode(p) {
    const li = document.createElement("li");
    const ordered = orderedChildren(p.id);
    const visibleKids = ordered.people.filter(visible);
    const node = document.createElement("div");
    node.className = "node";

    const couple = document.createElement("div");
    couple.className = "couple";
    couple.appendChild(personButton(p, "primary"));

    const unions = marriagesOf(p).filter((union) => union.otherId && visible(byId[union.otherId]));
    unions.forEach((union) => {
      couple.appendChild(unionBridge(union));
      const plaque = personButton(byId[union.otherId], "spouse");
      plaque.classList.add("is-spouse");
      couple.appendChild(plaque);
    });
    node.appendChild(couple);

    const cited = citedLine(marriagesOf(p));
    if (cited) node.appendChild(cited);

    if (visibleKids.length) {
      const collapsed = !openIds.has(p.id);
      li.classList.toggle("is-collapsed", collapsed);
      const twig = document.createElement("button");
      twig.type = "button";
      twig.className = "twig";
      twig.setAttribute("aria-expanded", String(!collapsed));
      const n = visibleKids.length;
      twig.textContent = collapsed
        ? `${tr("Déplier")} ${n} ${n > 1 ? tr("enfants") : tr("enfant")}`
        : `${tr("Replier")} ${n}`;
      twig.addEventListener("click", () => {
        if (openIds.has(p.id)) openIds.delete(p.id);
        else openIds.add(p.id);
        renderTree();
      });
      node.appendChild(twig);
    }
    li.appendChild(node);

    if (visibleKids.length) {
      const ul = document.createElement("ul");
      visibleKids.forEach((child) => {
        const childLi = makeNode(child);
        if (ordered.undated.has(child.id)) childLi.classList.add("birth-unknown");
        if (ordered.uncertain.has(child.id)) childLi.classList.add("order-uncertain");
        ul.appendChild(childLi);
      });
      li.appendChild(ul);
      if (visibleKids.length) li.classList.add("has-kids");
    }
    return li;
  }

  function timeAxis(people) {
    const ticks = [];
    people.forEach((p) => {
      const marriages = marriagesOf(p);
      const label = D.yearFlag(p, marriages);
      if (label === "s.d.") return;
      const key =
        D.birthKey(p.birth) ||
        marriages.map((item) => D.birthKey(item.date)).find(Boolean) ||
        D.birthKey(p.death) ||
        ((audit().cardEvents || {})[p.id] || []).map((item) => D.birthKey(item.date)).find(Boolean);
      if (!key) return;
      ticks.push({ y: key.y, m: key.m || 0, d: key.d || 0, id: p.id, label, name: p.given });
    });
    ticks.sort((a, b) => a.y - b.y || a.m - b.m || a.d - b.d);
    const seen = new Set();
    const unique = ticks.filter((tick) => {
      if (seen.has(tick.id)) return false;
      seen.add(tick.id);
      return true;
    });
    if (!unique.length) return null;
    const nav = document.createElement("div");
    nav.className = "time-axis";
    nav.setAttribute("aria-label", tr("Axe chronologique"));
    unique.forEach((tick) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.innerHTML = `<time>${escapeHtml(tr(tick.label))}</time><span>${escapeHtml(tick.name)}</span>`;
      btn.addEventListener("click", () => {
        const card = stage.querySelector(`.person-card[data-id="${tick.id}"][data-role="primary"]`)
          || stage.querySelector(`.person-card[data-id="${tick.id}"]`);
        card?.scrollIntoView({ block: "center", inline: "nearest" });
        selectPerson(tick.id, false);
      });
      nav.appendChild(btn);
    });
    return nav;
  }

  function section(branchId, roots, reperes, groups) {
    const meta = branchMeta(branchId);
    const block = document.createElement("section");
    block.className = "branch-block";
    block.dataset.branch = branchId;
    block.style.setProperty("--branch", meta.color || "#2f5a96");

    const head = document.createElement("header");
    head.className = "branch-head";
    const span = yearSpan([...roots, ...reperes, ...groups.flatMap((g) => g.memberIds.map((id) => byId[id]).filter(Boolean))]);
    const headLabel = (inEnglish() && PingonI18n.branch(branchId, "label")) || meta.label;
    const headNote = (inEnglish() && PingonI18n.branch(branchId, "note")) || readableLabel(meta.note || "");
    head.innerHTML = `<h2>${escapeHtml(headLabel)}</h2><p class="span">${escapeHtml(span)}</p><p class="branch-note">${escapeHtml(headNote)}</p>`;
    block.appendChild(head);

    const pool = new Set();
    const walk = (person) => {
      if (!person || pool.has(person)) return;
      pool.add(person);
      (kidsOf[person.id] || []).forEach(walk);
      spouseIds(person).forEach((id) => visible(byId[id]) && walk(byId[id]));
    };
    roots.forEach(walk);
    groups.forEach((group) => group.memberIds.forEach((id) => byId[id] && walk(byId[id])));
    reperes.forEach((person) => pool.add(person));
    const axis = timeAxis([...pool]);
    if (axis) block.appendChild(axis);

    if (roots.length || groups.length) {
      const scroll = document.createElement("div");
      scroll.className = "ped-scroll";
      groups.forEach((group) => {
        const wrap = document.createElement("div");
        wrap.className = "claimed-group";
        const title = document.createElement("p");
        title.className = "sibling-note";
        const groupTitle = (inEnglish() && PingonI18n.group(group.id, "title")) || group.title;
        const groupNote = (inEnglish() && PingonI18n.group(group.id, "note")) || group.note;
        title.textContent = `${groupTitle}. ${groupNote}`;
        wrap.appendChild(title);
        const ul = document.createElement("ul");
        ul.className = "pedigree";
        const members = group.memberIds.map((id) => byId[id]).filter((p) => p && visible(p));
        const ordered = D.orderSiblings(members.map((person, index) => ({ p: person, i: index })));
        ordered.people.forEach((person) => {
          const li = makeNode(person);
          if (ordered.undated.has(person.id)) li.classList.add("birth-unknown");
          ul.appendChild(li);
        });
        wrap.appendChild(ul);
        scroll.appendChild(wrap);
      });
      if (roots.length) {
        const ul = document.createElement("ul");
        ul.className = "pedigree";
        roots.forEach((root) => ul.appendChild(makeNode(root)));
        scroll.appendChild(ul);
      }
      block.appendChild(scroll);
    }

    if (reperes.length) {
      const box = document.createElement("div");
      box.className = "reperes";
      const h = document.createElement("h3");
      h.textContent = tr("Personnes non raccordées, rangées par la date connue");
      box.appendChild(h);
      const row = document.createElement("div");
      row.className = "repere-row";
      reperes.forEach((p) => row.appendChild(personButton(p, "primary")));
      box.appendChild(row);
      block.appendChild(box);
    }
    return block;
  }

  function collectForest() {
    const grouped = groupedIds();
    const roots = [];
    const reperes = [];
    for (const person of data.people) {
      if (!visible(person) || grouped.has(person.id) || isSpouseOnly(person)) continue;
      const parentId = primaryParentId(person);
      const parentVisible = parentId && visible(byId[parentId]);
      if (parentVisible) continue;
      const hasKids = (kidsOf[person.id] || []).some(visible);
      if (hasKids || (person.parents || []).length) roots.push(person);
      else reperes.push(person);
    }
    const byYear = (a, b) => (personYear(a) ?? 9999) - (personYear(b) ?? 9999);
    roots.sort(byYear);
    reperes.sort(byYear);
    return { roots, reperes };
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

  function renderTree() {
    const query = (searchInput?.value || "").trim().toLowerCase();
    if (query) {
      data.people.forEach((person) => {
        const hay = `${displayName(person)} ${person.summary || ""} ${person.birth || ""} ${person.death || ""} ${person.place || ""}`.toLowerCase();
        if (!hay.includes(query)) return;
        let cursor = person;
        const guard = new Set();
        while (cursor && !guard.has(cursor.id)) {
          guard.add(cursor.id);
          openIds.add(cursor.id);
          const parentId = primaryParentId(cursor);
          cursor = parentId ? byId[parentId] : null;
        }
      });
    }

    stage.innerHTML = "";
    const { roots, reperes } = collectForest();
    const groups = (audit().claimedGroups || []).filter((group) =>
      group.memberIds.some((id) => byId[id] && visible(byId[id]))
    );

    const intro = document.createElement("p");
    intro.className = "tree-lead";
    intro.textContent = tr(
      "Les générations se lisent de haut en bas, et les aînés à gauche quand la naissance est connue. Une union sans date porte « sans date ». Les frères et sœurs sans naissance restent à part. Chaque enfant n’est dessiné qu’une fois, sous le parent de la lignée."
    );
    stage.appendChild(intro);

    BRANCH_ORDER.forEach((branchId) => {
      if (!activeBranches.has(branchId)) return;
      const branchRoots = roots.filter((p) => p.branch === branchId);
      const branchReperes = reperes.filter((p) => p.branch === branchId);
      const branchGroups = groups.filter((group) => group.branch === branchId);
      if (!branchRoots.length && !branchReperes.length && !branchGroups.length) return;
      stage.appendChild(section(branchId, branchRoots, branchReperes, branchGroups));
    });

    if (query) {
      stage.querySelectorAll(".person-card").forEach((card) => {
        const person = byId[card.dataset.id];
        const hay = `${displayName(person)} ${person.summary || ""} ${person.occupation || ""} ${person.birth || ""} ${person.death || ""}`.toLowerCase();
        card.classList.toggle("is-dim", !hay.includes(query));
      });
    }

    const count = new Set(
      [...stage.querySelectorAll(".person-card")].map((card) => card.dataset.id)
    ).size;
    setStatus(inEnglish() ? `${count} people` : `${count} personnes`);
    if (selectedId && byId[selectedId]) selectPerson(selectedId, false);
  }

  function factRows(p) {
    const places = placesOf(p);
    const rows = [];
    rows.push([tr("Naissance"), birthText(p) || tr("Non datée"), places.birth || "", tr("La fiche")]);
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

  function selectPerson(id, scrollDrawer) {
    const p = byId[id];
    if (!p) return;
    selectedId = id;
    if (location.hash.replace(/^#/, "") !== id) {
      history.replaceState(null, "", `#${id}`);
    }
    stage.querySelectorAll(".person-card").forEach((card) => {
      card.setAttribute("aria-selected", String(card.dataset.id === id));
    });

    const parents = (p.parents || []).map((x) => byId[x]).filter(Boolean);
    const spouses = spouseIds(p).map((x) => byId[x]).filter(Boolean);
    const children = (kidsOf[p.id] || []).slice();
    // aussi les enfants dont l'autre parent est primaire
    data.people.forEach((person) => {
      if ((person.parents || []).includes(p.id) && !children.some((child) => child.id === person.id)) {
        children.push(person);
      }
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

    const rel = (list, title) =>
      list.length
        ? `<p class="section-title">${title}</p><ul class="rel-list">${list
            .map(
              (x) =>
                `<li><button type="button" data-goto="${x.id}">${escapeHtml(displayName(x))}</button></li>`
            )
            .join("")}</ul>`
        : "";

    const hrefOf = (url) => {
      if (!url) return null;
      if (/^https?:\/\//i.test(url) || url.startsWith("mailto:")) return url;
      return url;
    };

    const leadCap = (text) =>
      String(text || "").replace(/^(\p{Ll})/u, (ch) => ch.toLocaleUpperCase("fr"));

    const sourceHtml = (sources) => {
      if (!sources || !sources.length) return "";
      const items = sources
        .map((s) => {
          if (typeof s === "string") return `<li>${escapeHtml(leadCap(readableLabel(s)))}</li>`;
          const label = escapeHtml(leadCap(readableLabel(s.label || s.title || "Source")));
          const kind = s.kind ? `<span class="src-kind">${escapeHtml(s.kind)}</span>` : "";
          const url = hrefOf(s.url);
          if (url) {
            return `<li>${kind}<a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer">${label}</a></li>`;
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
          const link = m.url
            ? `<a href="${escapeHtml(hrefOf(m.url))}" target="_blank" rel="noopener noreferrer">source</a>`
            : "";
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
          const head = url
            ? `<a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer">${label}</a>`
            : label;
          return `<li>${kind}${head}${extra ? `<span class="link-note"> - ${extra}</span>` : ""}</li>`;
        })
        .join("");
      return `<p class="section-title">${title}</p><ul class="source-list">${lis}</ul>`;
    };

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
      ${mediaHtml(p.media)}
      ${rel(parents, tr("Parents"))}
      ${rel(spouses, tr("Union"))}
      ${rel(children, tr("Enfants"))}
      ${linkListHtml(p.possessions, tr("Maisons & possessions"))}
      ${linkListHtml(p.companies, tr("Entreprises"))}
      ${linkListHtml(p.links, tr("Articles, wikis & PDF"))}
      ${sourceHtml(p.sources)}
      <div class="btn-row">
        <a class="btn" href="personnes.html#${escapeHtml(p.id)}">${escapeHtml(tr("Fiche personnes"))}</a>
        <a class="btn btn-ghost" href="recherche.html?view=pieces">${escapeHtml(tr("Voir les pièces"))}</a>
        <a class="btn btn-ghost" href="personnes.html">${escapeHtml(tr("Archive dossiers"))}</a>
        <a class="btn btn-ghost" href="monographie.html">${escapeHtml(tr("Lire la monographie"))}</a>
      </div>
    `;
    drawer.querySelectorAll("[data-goto]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const gid = btn.getAttribute("data-goto");
        const target = byId[gid];
        if (target && !activeBranches.has(target.branch)) {
          activeBranches.add(target.branch);
          renderChips();
        }
        let cursor = target;
        const guard = new Set();
        while (cursor && !guard.has(cursor.id)) {
          guard.add(cursor.id);
          openIds.add(cursor.id);
          const parentId = primaryParentId(cursor);
          cursor = parentId ? byId[parentId] : null;
        }
        renderTree();
        selectPerson(gid, true);
        const card = stage.querySelector(`.person-card[data-id="${gid}"]`);
        card?.scrollIntoView({ block: "center", inline: "nearest" });
      });
    });
    if (scrollDrawer) drawer.focus?.();
  }

  function openAncestors(id, acc) {
    if (!byId[id] || acc.has(id)) return;
    acc.add(id);
    (byId[id].parents || []).forEach((pid) => openAncestors(pid, acc));
  }

  function setBranches(ids, select) {
    activeBranches = new Set(ids);
    renderChips();
    renderTree();
    if (select) selectPerson(select, false);
  }

  async function init() {
    if (window.PingonI18n) await PingonI18n.ready;
    try {
      const res = await fetch("data/family.json", { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      data = await res.json();
      byId = Object.fromEntries(data.people.map((p) => [p.id, p]));
      focusSet = new Set(data.focusLine || []);
      rebuildLinks();
      openIds = new Set();
      (data.focusLine || []).forEach((id) => openAncestors(id, openIds));
      ["savoy-tradition", "aranc-medieval", "savoy", "dole"].forEach((branchId) => {
        data.people
          .filter((p) => p.branch === branchId)
          .forEach((p) => openIds.add(p.id));
      });
      // default: every branch visible (canvas of the whole house)
      activeBranches = new Set(data.branches.map((b) => b.id));
      renderChips();
      renderConflicts();
      renderTree();
      requestAnimationFrame(() => {
        fitView();
      });
      const hash = location.hash.replace(/^#/, "");
      if (hash && byId[hash]) {
        if (!activeBranches.has(byId[hash].branch)) activeBranches.add(byId[hash].branch);
        openAncestors(hash, openIds);
        renderChips();
        renderTree();
        selectPerson(hash, false);
        requestAnimationFrame(() => fitView());
      } else {
        // bare load: open on the Aix stem (Henry 1225), whole house still visible
        ["henry-aix-1225", "bermond-aix-1332", "jean-1295"].forEach((id) => {
          if (byId[id]) openAncestors(id, openIds);
        });
        selectPerson("henry-aix-1225", false);
      }
    } catch (err) {
      drawer.innerHTML = `<p class="empty">${escapeHtml(tr("Impossible de charger l’arbre"))} (${escapeHtml(err.message)}).</p>`;
      setStatus(tr("Erreur de chargement"));
    }
  }

  searchInput?.addEventListener("input", () => renderTree());
  document.getElementById("btn-focus-aix")?.addEventListener("click", () => {
    setBranches(["savoy-tradition", "aranc-medieval", "savoy"], "henry-aix-1225");
    ["henry-aix-1225", "bermond-aix-1332", "jean-1295", "nicolas-aix"].forEach((id) => {
      if (byId[id]) openAncestors(id, openIds);
    });
    renderTree();
    requestAnimationFrame(fitView);
  });
  document.getElementById("btn-focus-aranc")?.addEventListener("click", () => {
    setBranches(["aranc", "collateral"], "augustin-1761");
    requestAnimationFrame(fitView);
  });
  document.getElementById("btn-focus-savoy")?.addEventListener("click", () => {
    setBranches(["savoy-tradition", "savoy", "aranc-medieval"], "emmanuel-philibert");
    requestAnimationFrame(fitView);
  });
  document.getElementById("btn-all")?.addEventListener("click", () => {
    setBranches(
      data.branches.map((b) => b.id),
      selectedId
    );
    data.people.forEach((p) => openIds.add(p.id));
    renderTree();
    requestAnimationFrame(fitView);
  });
  document.getElementById("btn-expand")?.addEventListener("click", () => {
    data.people.forEach((p) => openIds.add(p.id));
    renderTree();
    requestAnimationFrame(fitView);
  });
  document.getElementById("btn-line")?.addEventListener("click", () => {
    openIds = new Set();
    (data.focusLine || []).forEach((id) => openAncestors(id, openIds));
    renderTree();
    selectPerson("jean-antoine-pingon", false);
    requestAnimationFrame(fitView);
  });
  document.getElementById("btn-zoom-in")?.addEventListener("click", () => zoomBy(1.18));
  document.getElementById("btn-zoom-out")?.addEventListener("click", () => zoomBy(1 / 1.18));
  document.getElementById("btn-zoom-fit")?.addEventListener("click", () => fitView());
  document.getElementById("btn-zoom-reset")?.addEventListener("click", () => resetView());

  if (viewport) {
    viewport.addEventListener(
      "wheel",
      (ev) => {
        if (ev.ctrlKey || ev.metaKey || Math.abs(ev.deltaY) > 0) {
          ev.preventDefault();
          const factor = ev.deltaY < 0 ? 1.1 : 1 / 1.1;
          zoomBy(factor, ev.clientX, ev.clientY);
        }
      },
      { passive: false }
    );
    viewport.addEventListener("pointerdown", (ev) => {
      if (ev.button !== 0) return;
      if (ev.target.closest("button, a, input, .person-card, .twig, .time-axis")) return;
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
      window.getSelection()?.removeAllRanges();
      try {
        viewport.releasePointerCapture(ev.pointerId);
      } catch (_) {}
    };
    viewport.addEventListener("selectstart", (ev) => {
      if (dragging || ev.target.closest(".tree-stage")) ev.preventDefault();
    });
    viewport.addEventListener("dragstart", (ev) => ev.preventDefault());
    viewport.addEventListener("pointerup", endPan);
    viewport.addEventListener("pointercancel", endPan);
  }

  init();
})();
