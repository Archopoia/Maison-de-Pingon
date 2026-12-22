/* Statistics under the family tree: counts from data/family.json only. */
(function () {
  const ROOT_ID = "arbre-stats";

  const BRANCH_COLORS = {
    "savoy-tradition": "#a67c2a",
    "aranc-medieval": "#1e3d6e",
    savoy: "#8f7328",
    dole: "#7a4558",
    aranc: "#2f5a96",
    collateral: "#5c6d86",
  };

  const CAT_COLORS = [
    "#1c3568",
    "#2c4f8c",
    "#8f7328",
    "#7a4558",
    "#2f5a96",
    "#5c6d86",
    "#b8973a",
    "#6f581c",
  ];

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

  const CENTURY_LABELS = {
    13: "XIIIe",
    14: "XIVe",
    15: "XVe",
    16: "XVIe",
    17: "XVIIe",
    18: "XVIIIe",
    19: "XIXe",
    20: "XXe",
    21: "XXIe",
  };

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

  function birthYear(person) {
    const raw = person && person.birth != null ? String(person.birth) : "";
    const m = raw.match(/(1[2-9]\d{2}|20\d{2})/);
    return m ? Number(m[1]) : null;
  }

  function centuryOf(year) {
    return Math.floor((year - 1) / 100) + 1;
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

    const byBranch = [];
    const branchCounts = Object.create(null);
    for (const p of people) {
      const id = p.branch || "unknown";
      branchCounts[id] = (branchCounts[id] || 0) + 1;
    }
    for (const b of data.branches || []) {
      byBranch.push({
        id: b.id,
        label: branchLabel(b.id, branchMeta[b.id]),
        count: branchCounts[b.id] || 0,
        color: BRANCH_COLORS[b.id] || "#5c6d86",
      });
    }
    for (const id of Object.keys(branchCounts)) {
      if (!branchMeta[id]) {
        byBranch.push({
          id,
          label: id,
          count: branchCounts[id],
          color: "#5c6d86",
        });
      }
    }

    const centuryCounts = Object.create(null);
    let withBirthYear = 0;
    for (const p of people) {
      const y = birthYear(p);
      if (y == null) continue;
      withBirthYear += 1;
      const c = centuryOf(y);
      centuryCounts[c] = (centuryCounts[c] || 0) + 1;
    }
    const byCentury = Object.keys(centuryCounts)
      .map(Number)
      .sort((a, b) => a - b)
      .map((c) => ({
        id: String(c),
        label: CENTURY_LABELS[c] || String(c),
        count: centuryCounts[c],
      }));

    const occCounts = Object.create(null);
    let classified = 0;
    for (const p of people) {
      const cat = occupationCategory(p.occupation);
      if (!cat) continue;
      classified += 1;
      occCounts[cat.id] = (occCounts[cat.id] || 0) + 1;
    }
    const byOccupation = OCC_CATS.filter((c) => occCounts[c.id])
      .map((c, i) => ({
        id: c.id,
        label: tr(c.label),
        count: occCounts[c.id],
        color: CAT_COLORS[i % CAT_COLORS.length],
      }))
      .sort((a, b) => b.count - a.count);

    return {
      total: people.length,
      byBranch,
      byCentury,
      withBirthYear,
      byOccupation,
      classified,
    };
  }

  function pieSlices(items) {
    const total = items.reduce((s, it) => s + it.count, 0) || 1;
    let angle = -Math.PI / 2;
    return items.map((it) => {
      const sweep = (it.count / total) * Math.PI * 2;
      const start = angle;
      const end = angle + sweep;
      angle = end;
      return { ...it, start, end, sweep, total };
    });
  }

  function arcPath(cx, cy, r, start, end) {
    const large = end - start > Math.PI ? 1 : 0;
    const x1 = cx + r * Math.cos(start);
    const y1 = cy + r * Math.sin(start);
    const x2 = cx + r * Math.cos(end);
    const y2 = cy + r * Math.sin(end);
    return `M ${cx} ${cy} L ${x1} ${y1} A ${r} ${r} 0 ${large} 1 ${x2} ${y2} Z`;
  }

  function renderPie(items, title) {
    const slices = pieSlices(items.filter((it) => it.count > 0));
    const total = slices.reduce((s, it) => s + it.count, 0);
    const size = 220;
    const cx = size / 2;
    const cy = size / 2;
    const r = 92;
    const paths =
      slices.length === 1
        ? `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${escapeHtml(slices[0].color)}" />`
        : slices
            .map((sl) => {
              const d = arcPath(cx, cy, r, sl.start, sl.end);
              const pct = Math.round((sl.count / total) * 100);
              return `<path d="${d}" fill="${escapeHtml(sl.color)}" tabindex="0"><title>${escapeHtml(
                tr(sl.label)
              )}: ${sl.count} (${pct} %)</title></path>`;
            })
            .join("");

    const legend = slices
      .map((sl) => {
        const pct = Math.round((sl.count / total) * 100);
        return `<li><span class="stats-swatch" style="background:${escapeHtml(
          sl.color
        )}"></span><span class="stats-legend-label">${escapeHtml(
          tr(sl.label)
        )}</span><span class="stats-legend-n">${sl.count} <span class="stats-pct">(${pct} %)</span></span></li>`;
      })
      .join("");

    return `
      <article class="stats-chart" aria-label="${escapeHtml(tr(title))}">
        <h3>${escapeHtml(tr(title))}</h3>
        <div class="stats-chart-body stats-pie-body">
          <svg class="stats-pie" viewBox="0 0 ${size} ${size}" role="img" aria-hidden="true">${paths}</svg>
          <ul class="stats-legend">${legend}</ul>
        </div>
      </article>`;
  }

  function renderBars(items, title, note) {
    const max = Math.max(...items.map((it) => it.count), 1);
    const rows = items
      .map((it) => {
        const pct = Math.max(2, Math.round((it.count / max) * 100));
        return `<li>
          <span class="stats-bar-label">${escapeHtml(tr(it.label))}</span>
          <span class="stats-bar-track" aria-hidden="true"><span class="stats-bar-fill" style="width:${pct}%"></span></span>
          <span class="stats-bar-n">${it.count}</span>
        </li>`;
      })
      .join("");

    return `
      <article class="stats-chart" aria-label="${escapeHtml(tr(title))}">
        <h3>${escapeHtml(tr(title))}</h3>
        ${note ? `<p class="stats-note">${escapeHtml(note)}</p>` : ""}
        <ul class="stats-bars">${rows}</ul>
      </article>`;
  }

  function render(root, stats) {
    const branchTitle = "Répartition par ensemble";
    const centuryTitle = "Siècles de naissance";
    const occTitle = "Charges et offices";
    const centuryNote =
      tr("Année de naissance lisible dans les données") +
      ` : ${stats.withBirthYear} ` +
      tr("personnes sur") +
      ` ${stats.total}.`;
    const occNote =
      tr("Catégories lues dans le champ occupation (une seule par notice, première correspondance)") +
      ` : ${stats.classified} ` +
      tr("notices classées sur") +
      ` ${stats.total}.`;
    const intro =
      tr("Lecture des") +
      ` ${stats.total} ` +
      tr("notices de l’arbre. Les totaux viennent de data/family.json, sans autre source.");

    root.innerHTML = `
      <h2>${escapeHtml(tr("Repères sur la maison"))}</h2>
      <p class="lede stats-intro">${escapeHtml(intro)}</p>
      <div class="stats-grid">
        ${renderPie(stats.byBranch, branchTitle)}
        ${renderBars(stats.byCentury, centuryTitle, centuryNote)}
        ${renderBars(stats.byOccupation, occTitle, occNote)}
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
