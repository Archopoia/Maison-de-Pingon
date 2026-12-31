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

  function inEnglish() {
    return window.PingonI18n && PingonI18n.lang === "en";
  }

  function tr(s) {
    return window.PingonI18n ? PingonI18n.tr(s) : s;
  }

  function readableLabel(s) {
    return tr(D.speakSource(s));
  }

  function branchLabel(meta) {
    if (inEnglish()) {
      const text = PingonI18n.branch(meta.id, "label");
      if (text) return text;
    }
    return meta.label;
  }

  function branchNote(meta) {
    if (inEnglish()) {
      const text = PingonI18n.branch(meta.id, "note");
      if (text) return text;
    }
    return readableLabel(meta.note || "");
  }

  function escapeHtml(s) {
    return String(s ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function markHtml(person) {
    const marks = person.marks || [];
    const bits = [];
    if (marks.includes("arret")) {
      bits.push(`<span class="seal" title="Filiation reconnue par l’arrêt de 1779">1779</span> Filiation reconnue par l’arrêt de 1779`);
    } else if (marks.includes("arret-nomme")) {
      bits.push(`<span class="seal" title="Nommé dans l’arrêt de 1779">1779</span> Nommé dans l’arrêt de 1779`);
    }
    if (marks.includes("preuve")) {
      bits.push(`<span class="seal seal-preuve">preuve</span> Preuve de noblesse`);
    }
    if (!bits.length) return "";
    return `<p class="feat-headline">${bits.join(" · ")}</p>`;
  }

  function summaryHtml(person) {
    const english = inEnglish() ? PingonI18n.person(person.id, "summary") : "";
    const raw = (english || D.speakSource(String(person.summary || ""))).trim();
    if (!raw) return `<p class="summary">${escapeHtml(tr("Les actes sont cités plus bas."))}</p>`;
    return raw
      .split(/\n\s*\n/)
      .map((para) => `<p class="summary">${escapeHtml(para.trim())}</p>`)
      .join("");
  }

  function cardLead(person) {
    const english = inEnglish() ? PingonI18n.person(person.id, "summary") : "";
    const raw = (english || D.speakSource(String(person.summary || ""))).trim();
    if (!raw) return `<p class="summary">${escapeHtml(tr("Les actes sont cités plus bas."))}</p>`;
    const first = raw.split(/\n\s*\n/)[0].trim();
    const end = first.search(/[.!?…](?=\s|$)/);
    const sentence = end === -1 ? first : first.slice(0, end + 1);
    return `<p class="summary">${escapeHtml(sentence.trim())}</p>`;
  }

  function leadCap(text) {
    return String(text || "").replace(/^(\p{Ll})/u, (ch) => ch.toLocaleUpperCase("fr"));
  }

  function sourceLink(raw) {
    const text = String(raw || "").trim();
    if (!text) return "";
    const label = escapeHtml(leadCap(readableLabel(text)));
    const hit = window.PingonCite.resolve(text);
    if (!hit || !hit.href) return label;
    const attrs = hit.external ? ` target="_blank" rel="noopener noreferrer"` : "";
    return `<a href="${escapeHtml(hit.href)}"${attrs}>${label}</a>`;
  }

  function sourcesHtml(sources) {
    if (!sources || !sources.length) return "";
    const items = sources
      .map((s) => {
        const raw = typeof s === "string" ? s : s.label || s.title || "Source";
        const shown = raw === "à sourcer" ? tr("Source encore à trouver") : leadCap(readableLabel(raw));
        const label = escapeHtml(shown);
        const explicit = typeof s === "object" && s.url ? String(s.url) : "";
        const hit = explicit
          ? { href: explicit, external: /^https?:\/\//i.test(explicit) }
          : window.PingonCite.resolve(raw);
        if (hit && hit.href) {
          const attrs = hit.external ? ` target="_blank" rel="noopener noreferrer"` : "";
          return `<li><a href="${escapeHtml(hit.href)}"${attrs}>${label}</a></li>`;
        }
        return `<li>${label}</li>`;
      })
      .join("");
    return `<p class="section-title">${escapeHtml(tr("Sources"))}</p><ul class="source-list">${items}</ul>`;
  }

  function displayName(p) {
    if (!p) return "";
    let given = String(p.given || "").trim();
    if (window.PingonI18n && PingonI18n.lang === "en" && p.id) {
      const givenEn = PingonI18n.person(p.id, "given");
      if (givenEn) given = givenEn;
    }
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
    if (p.occupation) {
      if (inEnglish()) {
        const text = PingonI18n.person(p.id, "occupation");
        if (text) return text;
      }
      return D.speakSource(p.occupation);
    }
    const tags = p.tags || [];
    const roleish = tags.find((t) =>
      /maire|chanoine|recteur|écuyer|Malte|baron|comte|secrétaire|chapelain|vice|praticien|greffier|prêtre|ingénieur|industriel|chevalier|noble|marchand|cultivateur|laboureur|vicaire|juge/i.test(
        t
      )
    );
    return roleish || tr("Fiche familiale");
  }

  function yearSpan(p) {
    const b = D.formatDate(p.birth);
    const d = D.formatDate(p.death);
    const anchor = p.dateDisplay ? D.glossFlag(p.dateDisplay) : "";
    if (inEnglish()) {
      if (b && d) return `born ${b} · died ${d}`;
      if (b) return `born ${b}`;
      if (d) return `died ${d}`;
      if (anchor) return anchor;
      return "";
    }
    if (b && d) return `° ${b} · † ${d}`;
    if (b) return `° ${b}`;
    if (d) return `† ${d}`;
    if (anchor) return anchor;
    return "";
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
        btn.textContent = branchLabel(b);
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

    const gradeWord = {
      acte: "acte",
      "arret": "arrêt de 1779",
      tradition: "tradition familiale",
      "collige": "sources familiales",
      historien: "reconstitué par un historien",
    };
    const parentGrade = (parentId) => {
      const link = (p.parentLinks || []).find((item) => item.id === parentId);
      if (!link) return "";
      const word = gradeWord[link.status] || "";
      if (!word) return "";
      const extra = link.edgeLabel ? ` · ${link.edgeLabel}` : "";
      return ` <span class="muted">(${escapeHtml(word + extra)})</span>`;
    };
    const rel = (list, title, graded) =>
      list.length
        ? `<p class="section-title">${title}</p><ul class="rel-list">${list
            .map(
              (x) =>
                `<li><a href="#${escapeHtml(x.id)}" data-goto="${escapeHtml(x.id)}">${escapeHtml(
                  displayName(x)
                )}</a>${graded ? parentGrade(x.id) : ""} · <a class="quiet-link" href="arbre.html#${escapeHtml(x.id)}">${escapeHtml(tr("arbre"))}</a></li>`
            )
            .join("")}</ul>`
        : "";

    const eventHtml = events.length
      ? `<p class="section-title">${escapeHtml(tr("Faits datés"))}</p><ul class="feat-list">${events
          .map(
            (e) =>
              `<li>${escapeHtml(D.speakEvent(e.label, e.date, e.place))}${
                e.source ? ` <span class="muted">(${sourceLink(e.source)})</span>` : ""
              }</li>`
          )
          .join("")}</ul>`
      : "";

    detailEl.innerHTML = `
      <article class="roster-detail" style="--accent:${escapeHtml(meta.color)}">
        <p class="kicker">${escapeHtml(branchLabel(meta))}</p>
        <h2>${escapeHtml(displayName(p))}</h2>
        ${markHtml(p)}
        <p class="feat-headline">${escapeHtml(featHeadline(p))}</p>
        <p class="muted">${escapeHtml(yearSpan(p))}${
          p.place ? ` · ${escapeHtml(tr(p.place))}` : ""
        }${places.birth ? ` · ${escapeHtml(inEnglish() ? "born" : "né(e)")} ${escapeHtml(tr(places.birth))}` : ""}${
          places.death ? ` · † ${escapeHtml(tr(places.death))}` : ""
        }</p>
        <p class="section-title">${escapeHtml(tr("La personne"))}</p>
        ${summaryHtml(p)}
        ${eventHtml}
        ${rel(parents, tr("Parents"), true)}
        ${rel(spouses, tr("Unions"))}
        ${rel(children, tr("Enfants"))}
        ${sourcesHtml(p.sources)}
        <div class="btn-row">
          <a class="btn" href="arbre.html#${escapeHtml(p.id)}">${escapeHtml(tr("Voir dans l’arbre"))}</a>
          <a class="btn btn-ghost" href="monographie.html">${escapeHtml(tr("Histoire"))}</a>
          <a class="btn btn-ghost" href="recherche.html?view=pieces">${escapeHtml(tr("Archive · Pièces"))}</a>
        </div>
        <div class="pill-list">
          ${(p.tags || []).map((tag) => `<span class="pill">${escapeHtml(readableLabel(tag))}</span>`).join("")}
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
        branchLabel(meta)
      )}</h2><p>${escapeHtml(branchNote(meta))}</p></header>`;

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
            p.place ? ` · ${escapeHtml(tr(p.place))}` : ""
          }</p>
          ${cardLead(p)}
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
          <span class="roster-card-link muted">${escapeHtml(tr("Fiche complète →"))}</span>
        `;
        btn.addEventListener("click", () => selectPerson(p.id, false));
        grid.appendChild(btn);
      });

      section.appendChild(grid);
      listEl.appendChild(section);
    });

    setStatus(
      inEnglish()
        ? `${shown} / ${data.people.length} people`
        : `${shown} / ${data.people.length} personnes`
    );
    if (selectedId && byId[selectedId] && activeBranches.has(byId[selectedId].branch)) {
      selectPerson(selectedId, false);
    } else if (!selectedId && shown) {
      const first = listEl.querySelector(".roster-card");
      if (first) selectPerson(first.dataset.id, false);
    }
  }

  const MERGED = {
    "pierre-ayeul-malte": "pierre-secretaire",
    "antoine-francois-annecy-clouterie": "antoine-francois-annecy",
    "claude-agathe-pere": "claude-fils-alexis",
    "jean-pigoz": "jean-aranc-1644",
    "felix-pigoz": "felix-pingon",
    "symond-pingonis-1465": "symond-pingon-1465",
  };

  function applyHash() {
    const raw = location.hash.replace(/^#/, "");
    const id = MERGED[raw] || raw;
    if (raw && MERGED[raw]) history.replaceState(null, "", `#${id}`);
    if (id && byId[id]) {
      if (!activeBranches.has(byId[id].branch)) {
        activeBranches.add(byId[id].branch);
        renderChips();
      }
      renderList();
      selectPerson(id, true);
    }
  }

  const boot = window.PingonI18n ? PingonI18n.ready : Promise.resolve();
  boot.then(() => fetch("data/family.json"))
    .then((r) => r.json())
    .then((json) => {
      data = json;
      byId = Object.fromEntries(data.people.map((p) => [p.id, p]));
      data.branches.forEach((b) => activeBranches.add(b.id));
      renderChips();
      const hashId = MERGED[location.hash.replace(/^#/, "")] || location.hash.replace(/^#/, "");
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
      listEl.innerHTML = `<p class="note">${escapeHtml(tr("Impossible de charger les notices"))} (${escapeHtml(
        err.message
      )}).</p>`;
    });
})();
