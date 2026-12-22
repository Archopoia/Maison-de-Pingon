/* Interactive name tree: inline SVG + side drawer (arbre.html pattern). */
(function () {
  const host = document.getElementById("name-tree-host");
  const drawer = document.getElementById("name-tree-drawer");
  if (!host || !drawer) return;

  const srcFr = host.getAttribute("data-src-fr") || "pieces/name-tree/arbre-du-nom.svg";
  const srcEn = host.getAttribute("data-src-en") || "pieces/name-tree/arbre-du-nom.en.svg";
  const noticesUrl = "pieces/name-tree/notices.json";

  function lang() {
    if (window.PingonLang && PingonLang.lang) return PingonLang.lang;
    if (window.PingonI18n && PingonI18n.lang) return PingonI18n.lang;
    const q = new URLSearchParams(location.search);
    return q.get("lang") === "en" ? "en" : "fr";
  }

  function tr(fr, en) {
    return lang() === "en" ? en || fr : fr;
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  let notices = {};
  let svgRoot = null;
  let activeId = null;

  function kindLabel(kind) {
    const map = {
      person: tr("Graphie / personne", "Spelling / person"),
      place: tr("Lieu / seigneurie", "Place / lordship"),
      both: tr("Nom et lieu", "Name and place"),
      branch: tr("Branche", "Branch"),
    };
    return map[kind] || kind;
  }

  function clearHighlight() {
    if (!svgRoot) return;
    svgRoot.classList.remove("is-focused");
    svgRoot.querySelectorAll(".is-active, .is-linked").forEach((el) => {
      el.classList.remove("is-active", "is-linked");
    });
  }

  function highlight(id) {
    if (!svgRoot) return;
    clearHighlight();
    const node = svgRoot.querySelector(`.nt-node[data-id="${CSS.escape(id)}"]`);
    if (!node) return;
    svgRoot.classList.add("is-focused");
    node.classList.add("is-active");
    svgRoot.querySelectorAll(`.nt-edge[data-from="${CSS.escape(id)}"], .nt-edge[data-to="${CSS.escape(id)}"]`).forEach((edge) => {
      edge.classList.add("is-linked");
      const other = edge.getAttribute("data-from") === id ? edge.getAttribute("data-to") : edge.getAttribute("data-from");
      const otherNode = svgRoot.querySelector(`.nt-node[data-id="${CSS.escape(other)}"]`);
      if (otherNode) otherNode.classList.add("is-linked");
    });
  }

  function emptyDrawer() {
    activeId = null;
    clearHighlight();
    drawer.innerHTML = `<p class="empty">${escapeHtml(
      tr(
        "Cliquez un nom, un lieu, une seigneurie ou une branche pour en lire la notice.",
        "Click a name, place, lordship or branch to read its notice."
      )
    )}</p>`;
  }

  function openNotice(id) {
    const n = notices[id];
    if (!n) {
      drawer.innerHTML = `<p class="empty">${escapeHtml(
        tr("Notice introuvable pour cet élément.", "No notice found for this element.")
      )}</p>`;
      return;
    }
    activeId = id;
    highlight(id);
    const L = lang();
    const title = (n.title && (n.title[L] || n.title.fr)) || id;
    const summary = (n.summary && (n.summary[L] || n.summary.fr)) || "";
    const href = n.href || "chapitres.html#arbre-du-nom";
    const paras = summary
      .trim()
      .split(/\n\s*\n/)
      .map((p) => `<p class="summary">${escapeHtml(p.trim())}</p>`)
      .join("");
    drawer.innerHTML = `
      <button type="button" class="name-tree-drawer-close" id="name-tree-drawer-close" aria-label="${escapeHtml(
        tr("Fermer", "Close")
      )}">×</button>
      <h2>${escapeHtml(title)}</h2>
      <div class="pill-list">
        <span class="pill">${escapeHtml(kindLabel(n.kind))}</span>
      </div>
      <p class="section-title">${escapeHtml(tr("Dans l’arbre du nom", "On the name tree"))}</p>
      ${paras}
      <div class="btn-row">
        <a class="btn" href="${escapeHtml(href)}">${escapeHtml(tr("Voir le contexte", "See the context"))}</a>
        <button type="button" class="btn btn-ghost" id="name-tree-drawer-clear">${escapeHtml(
          tr("Fermer", "Close")
        )}</button>
      </div>`;
    const close = () => emptyDrawer();
    const btnClose = document.getElementById("name-tree-drawer-close");
    const btnClear = document.getElementById("name-tree-drawer-clear");
    if (btnClose) btnClose.addEventListener("click", close);
    if (btnClear) btnClear.addEventListener("click", close);
    drawer.focus({ preventScroll: true });
  }

  function onActivate(ev) {
    const g = ev.target.closest && ev.target.closest(".nt-node");
    if (!g || !svgRoot.contains(g)) return;
    ev.preventDefault();
    const id = g.getAttribute("data-id");
    if (!id) return;
    if (activeId === id) {
      emptyDrawer();
      return;
    }
    openNotice(id);
  }

  function bindSvg(svg) {
    svgRoot = svg;
    svg.style.cursor = "default";
    svg.addEventListener("click", onActivate);
    svg.addEventListener("keydown", (ev) => {
      if (ev.key !== "Enter" && ev.key !== " ") return;
      onActivate(ev);
    });
    emptyDrawer();
  }

  async function load() {
    const svgUrl = lang() === "en" ? srcEn : srcFr;
    try {
      const [svgRes, noticeRes] = await Promise.all([fetch(svgUrl), fetch(noticesUrl)]);
      if (!svgRes.ok) throw new Error("SVG " + svgRes.status);
      if (!noticeRes.ok) throw new Error("notices " + noticeRes.status);
      const svgText = await svgRes.text();
      notices = await noticeRes.json();
      host.innerHTML = svgText;
      const svg = host.querySelector("svg.name-tree-svg");
      if (!svg) throw new Error("no svg root");
      bindSvg(svg);
    } catch (err) {
      host.innerHTML = "";
      const img = document.createElement("img");
      img.className = "name-tree-img";
      img.src = svgUrl;
      img.alt = tr(
        "Arbre taxonomique des graphies du nom Pingon à travers les siècles",
        "Taxonomic tree of the spellings of the name Pingon through the centuries"
      );
      img.width = 2040;
      img.height = 1360;
      host.appendChild(img);
      drawer.innerHTML = `<p class="empty">${escapeHtml(
        tr(
          "L’arbre est affiché en image. Le panneau interactif n’a pas pu se charger.",
          "The tree is shown as an image. The interactive panel could not load."
        )
      )} (${escapeHtml(err.message)}).</p>`;
    }
  }

  const boot = window.PingonI18n && PingonI18n.ready ? PingonI18n.ready : Promise.resolve();
  boot.then(load);
})();
