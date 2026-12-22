/* Single chart under the family tree: Charges et offices, stacked by branch. */
(function () {
  const ROOT_ID = "arbre-stats";

  const BRANCH_ORDER = [
    "savoy-tradition",
    "aranc-medieval",
    "savoy",
    "dole",
    "aranc",
    "collateral",
    "pignone-del-carretto",
  ];

  const BRANCH_COLORS = {
    "savoy-tradition": "#a67c2a",
    "aranc-medieval": "#1e3d6e",
    savoy: "#8f7328",
    dole: "#7a4558",
    aranc: "#2f5a96",
    collateral: "#5c6d86",
    "pignone-del-carretto": "#2f6f5e",
  };

  /* Exclusive: first matching pattern wins. Patterns read the occupation field. */
  const OCC_CATS = [
    { id: "malte", label: "Malte / Rhodes", re: /Malte|Rhodes|commandeur/i },
    {
      id: "clerge",
      label: "Clergé",
      re: /chanoine|chapelain|prieur|abb[ée]|aum[oô]nier|cur[ée]|vicaire|pr[eê]tre|clerc|protonotaire|mansionnaire|recteur|pr[eé]v[oô]t/i,
    },
    { id: "notaire", label: "Notariat", re: /notaire/i },
    {
      id: "offices",
      label: "Offices ducaux / civils",
      re: /secr[eé]taire|conseiller|chambellan|historiographe|chancelier|procureur|commissaire|receveur|cell[eé]rier|vice-ch[aâ]telain|ch[aâ]telain|juge|magistrate|avocat|avocate/i,
    },
    {
      id: "armee",
      label: "Armée / marine",
      re: /capitaine|gal[eè]re|dragons|officier|sergent/i,
    },
    {
      id: "titres",
      label: "Seigneurie / titres",
      re: /seigneur|baron|comte|chevalier|[eé]cuyer|damoiseau|dame de/i,
    },
    {
      id: "metiers",
      label: "Métiers civils",
      re: /ma[cç]on|cultivateur|laboureur|fermier|marchand|m[eé]canicien|ing[eé]nieur|industriel|instituteur/i,
    },
  ];

  function tr(s) {
    return window.PingonI18n ? PingonI18n.tr(s) : s;
  }

  function branchLabel(id, fallback) {
    if (window.PingonI18n && PingonI18n.lang === "en") {
      const en = PingonI18n.branch(id, "label");
      if (en) return en;
    }
    return fallback || id;
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function occupationCategory(occ) {
    const text = (occ || "").trim();
    if (!text) return null;
    for (const cat of OCC_CATS) {
      if (cat.re.test(text)) return cat;
    }
    return null;
  }

  function compute(data) {
    const people = data.people || [];
    const branchMeta = Object.fromEntries(
      (data.branches || []).map((b) => [b.id, b.label || b.name || b.id])
    );

    const rows = OCC_CATS.map((cat) => {
      const byBranch = Object.create(null);
      for (const id of BRANCH_ORDER) byBranch[id] = 0;
      let total = 0;
      for (const p of people) {
        const hit = occupationCategory(p.occupation);
        if (!hit || hit.id !== cat.id) continue;
        const bid = p.branch || "";
        if (!Object.prototype.hasOwnProperty.call(byBranch, bid)) continue;
        byBranch[bid] += 1;
        total += 1;
      }
      return {
        id: cat.id,
        label: cat.label,
        total,
        byBranch,
      };
    }).filter((row) => row.total > 0);

    rows.sort((a, b) => b.total - a.total);

    const branches = BRANCH_ORDER.map((id) => ({
      id,
      label: branchLabel(id, branchMeta[id] || id),
      color: BRANCH_COLORS[id] || "#5c6d86",
    }));

    const classified = rows.reduce((s, r) => s + r.total, 0);

    return {
      total: people.length,
      classified,
      rows,
      branches,
    };
  }

  function renderStacked(stats) {
    const max = Math.max(...stats.rows.map((r) => r.total), 1);
    const bars = stats.rows
      .map((row) => {
        const segments = stats.branches
          .map((b) => {
            const n = row.byBranch[b.id] || 0;
            if (!n) return "";
            const pct = (n / max) * 100;
            const title = `${tr(row.label)} · ${b.label}: ${n}`;
            return `<span class="stats-stack-seg" style="width:${pct}%;background:${escapeHtml(
              b.color
            )}" title="${escapeHtml(title)}"></span>`;
          })
          .join("");
        return `<li>
          <span class="stats-bar-label">${escapeHtml(tr(row.label))}</span>
          <span class="stats-bar-track" aria-hidden="true">${segments}</span>
          <span class="stats-bar-n">${row.total}</span>
        </li>`;
      })
      .join("");

    const legend = stats.branches
      .map(
        (b) =>
          `<li><span class="stats-swatch" style="background:${escapeHtml(
            b.color
          )}"></span><span class="stats-legend-label">${escapeHtml(b.label)}</span></li>`
      )
      .join("");

    return `
      <article class="stats-chart stats-chart-solo" aria-label="${escapeHtml(tr("Charges et offices"))}">
        <h3>${escapeHtml(tr("Charges et offices"))}</h3>
        <p class="stats-note">${escapeHtml(
          tr("Catégories lues dans le champ occupation (une seule par notice, première correspondance)") +
            ` : ${stats.classified} ` +
            tr("notices classées sur") +
            ` ${stats.total}. ` +
            tr("Chaque barre est colorée selon l’ensemble de la maison.")
        )}</p>
        <ul class="stats-bars stats-stacked">${bars}</ul>
        <ul class="stats-legend stats-legend-branches">${legend}</ul>
      </article>`;
  }

  function render(root, stats) {
    const intro =
      tr("Lecture des") +
      ` ${stats.total} ` +
      tr("notices de l’arbre. Une seule lecture : les charges et offices, ventilés par ensemble.");

    root.innerHTML = `
      <h2>${escapeHtml(tr("Charges et offices"))}</h2>
      <p class="lede stats-intro">${escapeHtml(intro)}</p>
      <div class="stats-grid stats-grid-solo">
        ${renderStacked(stats)}
      </div>`;
  }

  async function init() {
    const root = document.getElementById(ROOT_ID);
    if (!root) return;
    if (window.PingonI18n) await PingonI18n.ready;
    try {
      const res = await fetch("data/family.json", { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      const stats = compute(data);
      render(root, stats);
      if (window.PingonI18n) PingonI18n.apply(root);
    } catch (err) {
      root.innerHTML = `<p class="note">${escapeHtml(tr("Impossible de charger les statistiques"))} (${escapeHtml(
        err.message
      )}).</p>`;
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
