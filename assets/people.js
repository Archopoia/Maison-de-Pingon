(() => {
  const D = window.PingonDates;
  const listEl = document.getElementById("people-list");
  const searchInput = document.getElementById("people-search");
  const branchChips = document.getElementById("people-branch-chips");
  const statusEl = document.getElementById("people-status");
  const detailEl = document.getElementById("people-detail");

  if (!listEl || !D) return;

  /** @type {any} */
  let data = null;
  /** @type {Record<string, any>} */
  let byId = {};
  /** @type {Set<string>} */
  let activeBranches = new Set();
  let selectedId = null;

  const BRANCH_ORDER = [
    "savoy-tradition",
    "aranc-medieval",
    "savoy",
    "aranc",
    "dole",
    "collateral",
  ];

  function readableLabel(s) {
    return D.speakSource(s);
  }

  function escapeHtml(s) {
    return String(s ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function summaryHtml(text) {
    const raw = D.speakSource(String(text || "")).trim();
    if (!raw) return `<p class="summary">Notice à compléter.</p>`;
    return raw
      .split(/\n\s*\n/)
      .map((para) => `<p class="summary">${escapeHtml(para.trim())}</p>`)
      .join("");
  }

  function cardLead(text) {
    const raw = D.speakSource(String(text || "")).trim();
    if (!raw) return `<p class="summary">Notice à compléter.</p>`;
    const first = raw.split(/\n\s*\n/)[0].trim();
    const end = first.search(/[.!?…](?=\s|$)/);
    const sentence = end === -1 ? first : first.slice(0, end + 1);
    return `<p class="summary">${escapeHtml(sentence.trim())}</p>`;
  }

  function leadCap(text) {
    return String(text || "").replace(/^(\p{Ll})/u, (ch) => ch.toLocaleUpperCase("fr"));
  }

  function sourcesHtml(sources) {
    if (!sources || !sources.length) return "";
    const items = sources
      .map((s) => {
        if (typeof s === "string") {
          const shown = s === "Arrêt 1779 OCR / preuve Malte 1560"
            ? "Arrêt de 1779 et preuve de Malte, 1560"
            : s === "à sourcer"
              ? "Source encore à trouver"
              : leadCap(readableLabel(s));
          return `<li>${escapeHtml(shown)}</li>`;
        }
        const label = escapeHtml(leadCap(readableLabel(s.label || s.title || "Source")));
        const url = s.url ? String(s.url) : "";
        if (url) {
          return `<li><a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer">${label}</a></li>`;
        }
        return `<li>${label}</li>`;
      })
      .join("");
    return `<p class="section-title">Sources</p><ul class="source-list">${items}</ul>`;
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

  function branchMeta(id) {
    return data.branches.find((b) => b.id === id) || { id, label: id, color: "#5a675f" };
  }

  function cardEvents(id) {
    return ((data.dateAudit || {}).cardEvents || {})[id] || [];
  }

  function placesOf(id) {
    return ((data.dateAudit || {}).places || {})[id] || {};
  }

  function featHeadline(p) {
    if (p.occupation) return D.speakSource(p.occupation);
    const tags = p.tags || [];
    const roleish = tags.find((t) =>
      /maire|chanoine|recteur|écuyer|Malte|baron|comte|secrétaire|chapelain|vice|praticien|greffier|prêtre|ingénieur|industriel|chevalier|noble|marchand|cultivateur|laboureur|vicaire|juge/i.test(
        t
      )
    );
    return roleish || "Fiche familiale";
  }

  function yearSpan(p) {
    const b = D.formatDate(p.birth);
    const d = D.formatDate(p.death);
    if (b && d) return `° ${b} · † ${d}`;
    if (b) return `° ${b}`;
    if (d) return `† ${d}`;
    return "Dates non connues";
  }

  function setStatus(msg) {
    if (statusEl) statusEl.textContent = msg;
  }

  function renderChips() {
    if (!branchChips) return;
    branchChips.innerHTML = "";
    BRANCH_ORDER.map((id) => data.branches.find((b) => b.id === id))
      .filter(Boolean)
      .forEach((b) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "chip";
        btn.textContent = b.label;
        btn.setAttribute("aria-pressed", String(activeBranches.has(b.id)));
        btn.style.setProperty("--chip-accent", b.color || "#5a675f");
        btn.addEventListener("click", () => {
          if (activeBranches.has(b.id)) {
            if (activeBranches.size === 1) return;
            activeBranches.delete(b.id);
          } else {
            activeBranches.add(b.id);
          }
          renderChips();
          renderList();
        });
        branchChips.appendChild(btn);
      });
  }

  function parentsOf(p) {
    return (p.parents || []).map((id) => byId[id]).filter(Boolean);
  }

  function spousesOf(p) {
    const ids = new Set(p.spouses || []);
    data.people.forEach((other) => {
      if ((other.spouses || []).includes(p.id)) ids.add(other.id);
    });
    for (const union of (data.dateAudit || {}).unions || []) {
      if (!union.partners.includes(p.id)) continue;
      const other = union.partners.find((id) => id !== p.id);
      if (other) ids.add(other);
    }
    return [...ids].map((id) => byId[id]).filter(Boolean);
  }

  function childrenOf(p) {
    return data.people.filter((person) => (person.parents || []).includes(p.id));
  }

  function selectPerson(id, scroll) {
    const p = byId[id];
    if (!p || !detailEl) return;
    selectedId = id;
    if (location.hash.replace(/^#/, "") !== id) {
      history.replaceState(null, "", `#${id}`);
    }
    listEl.querySelectorAll(".roster-card").forEach((card) => {
      card.setAttribute("aria-selected", String(card.dataset.id === id));
    });

    const meta = branchMeta(p.branch);
    const places = placesOf(p.id);
    const events = cardEvents(p.id);
    const parents = parentsOf(p);
    const spouses = spousesOf(p);
    const children = childrenOf(p);

    const rel = (list, title) =>
      list.length
        ? `<p class="section-title">${title}</p><ul class="rel-list">${list
            .map(
              (x) =>
                `<li><a href="#${escapeHtml(x.id)}" data-goto="${escapeHtml(x.id)}">${escapeHtml(
                  displayName(x)
                )}</a> · <a class="quiet-link" href="arbre.html#${escapeHtml(x.id)}">arbre</a></li>`
            )
            .join("")}</ul>`
        : "";

    const eventHtml = events.length
      ? `<p class="section-title">Faits datés</p><ul class="feat-list">${events
          .map(
            (e) =>
              `<li>${escapeHtml(D.speakEvent(e.label, e.date, e.place))}${
                e.source ? ` <span class="muted">(${escapeHtml(readableLabel(e.source))})</span>` : ""
              }</li>`
          )
          .join("")}</ul>`
      : "";

    detailEl.innerHTML = `
      <article class="roster-detail" style="--accent:${escapeHtml(meta.color)}">
        <p class="kicker">${escapeHtml(meta.label)}</p>
        <h2>${escapeHtml(displayName(p))}</h2>
        <p class="feat-headline">${escapeHtml(featHeadline(p))}</p>
        <p class="muted">${escapeHtml(yearSpan(p))}${
          p.place ? ` · ${escapeHtml(p.place)}` : ""
        }${places.birth ? ` · né(e) ${escapeHtml(places.birth)}` : ""}${
          places.death ? ` · † ${escapeHtml(places.death)}` : ""
        }</p>
        <div class="pill-list">
          ${(p.tags || []).map((tag) => `<span class="pill">${escapeHtml(readableLabel(tag))}</span>`).join("")}
        </div>
        <p class="section-title">Notice</p>
        ${summaryHtml(p.summary)}
        ${eventHtml}
        ${rel(parents, "Parents")}
        ${rel(spouses, "Unions")}
        ${rel(children, "Enfants")}
        ${sourcesHtml(p.sources)}
        <div class="btn-row">
          <a class="btn" href="arbre.html#${escapeHtml(p.id)}">Voir dans l’arbre</a>
          <a class="btn btn-ghost" href="monographie.html">Récit</a>
          <a class="btn btn-ghost" href="recherche.html?view=pieces">Archive · Pièces</a>
        </div>
      </article>
    `;
    detailEl.scrollTop = 0;

    detailEl.querySelectorAll("[data-goto]").forEach((a) => {
      a.addEventListener("click", (ev) => {
        ev.preventDefault();
        const gid = a.getAttribute("data-goto");
        const target = byId[gid];
        if (target && !activeBranches.has(target.branch)) {
          activeBranches.add(target.branch);
          renderChips();
          renderList();
        }
        selectPerson(gid, true);
      });
    });

    if (scroll) {
      const card = listEl.querySelector(`.roster-card[data-id="${CSS.escape(id)}"]`);
      if (card) card.scrollIntoView({ block: "nearest", behavior: "smooth" });
      detailEl.scrollIntoView({ block: "nearest", behavior: "smooth" });
    }
  }

  function renderList() {
    const query = (searchInput?.value || "").trim().toLowerCase();
    listEl.innerHTML = "";

    let shown = 0;
    BRANCH_ORDER.forEach((branchId) => {
      if (!activeBranches.has(branchId)) return;
      const meta = branchMeta(branchId);
      const people = data.people
        .filter((p) => p.branch === branchId)
        .slice()
        .sort((a, b) => {
          const ya = D.birthKey(a.birth)?.y ?? 9999;
          const yb = D.birthKey(b.birth)?.y ?? 9999;
          if (ya !== yb) return ya - yb;
          return displayName(a).localeCompare(displayName(b), "fr");
        });

      const filtered = people.filter((p) => {
        if (!query) return true;
        const hay = [
          displayName(p),
          p.occupation,
          p.summary,
          p.place,
          p.birth,
          p.death,
          ...(p.tags || []),
          ...(p.sources || []),
          ...cardEvents(p.id).map((e) => `${e.label} ${e.date} ${e.place || ""}`),
        ]
          .join(" ")
          .toLowerCase();
        return hay.includes(query);
      });
      if (!filtered.length) return;

      const section = document.createElement("section");
      section.className = "roster-branch";
      section.style.setProperty("--accent", meta.color);
      section.innerHTML = `<header class="roster-branch-head"><h2>${escapeHtml(
        meta.label
      )}</h2><p>${escapeHtml(readableLabel(meta.note || ""))}</p></header>`;

      const grid = document.createElement("div");
      grid.className = "roster-grid";

      filtered.forEach((p) => {
        shown += 1;
        const events = cardEvents(p.id);
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "roster-card";
        btn.dataset.id = p.id;
        btn.id = `person-${p.id}`;
        btn.setAttribute("aria-selected", String(p.id === selectedId));
        btn.innerHTML = `
          <p class="name">${escapeHtml(displayName(p))}</p>
          <p class="feat-headline">${escapeHtml(featHeadline(p))}</p>
          <p class="muted">${escapeHtml(yearSpan(p))}${
            p.place ? ` · ${escapeHtml(p.place)}` : ""
          }</p>
          ${cardLead(p.summary)}
          ${
            events.length
              ? `<ul class="feat-list compact">${events
                  .slice(0, 3)
                  .map(
                    (e) =>
                      `<li>${escapeHtml(D.speakEvent(e.label, e.date, e.place))}</li>`
                  )
                  .join("")}</ul>`
              : ""
          }
          <div class="pill-list">
            ${(p.tags || [])
              .slice(0, 5)
              .map((tag) => `<span class="pill">${escapeHtml(readableLabel(tag))}</span>`)
              .join("")}
          </div>
          <span class="roster-card-link muted">Fiche complète →</span>
        `;
        btn.addEventListener("click", () => selectPerson(p.id, false));
        grid.appendChild(btn);
      });

      section.appendChild(grid);
      listEl.appendChild(section);
    });

    setStatus(`${shown} / ${data.people.length} personnes`);
    if (selectedId && byId[selectedId] && activeBranches.has(byId[selectedId].branch)) {
      selectPerson(selectedId, false);
    } else if (!selectedId && shown) {
      const first = listEl.querySelector(".roster-card");
      if (first) selectPerson(first.dataset.id, false);
    }
  }

  function applyHash() {
    const id = location.hash.replace(/^#/, "");
    if (id && byId[id]) {
      if (!activeBranches.has(byId[id].branch)) {
        activeBranches.add(byId[id].branch);
        renderChips();
      }
      renderList();
      selectPerson(id, true);
    }
  }

  fetch("data/family.json")
    .then((r) => r.json())
    .then((json) => {
      data = json;
      byId = Object.fromEntries(data.people.map((p) => [p.id, p]));
      data.branches.forEach((b) => activeBranches.add(b.id));
      renderChips();
      const hashId = location.hash.replace(/^#/, "");
      if (hashId && byId[hashId]) selectedId = hashId;
      renderList();
      applyHash();
      window.addEventListener("hashchange", applyHash);
      searchInput?.addEventListener("input", () => {
        renderList();
      });
      document.getElementById("btn-people-all")?.addEventListener("click", () => {
        data.branches.forEach((b) => activeBranches.add(b.id));
        renderChips();
        renderList();
      });
    })
    .catch((err) => {
      listEl.innerHTML = `<p class="note">Impossible de charger les notices (${escapeHtml(
        err.message
      )}).</p>`;
    });
})();
