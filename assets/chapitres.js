/* Chapitres : un chapitre à la fois. Sans ce script, la page montre tout, à la suite.
   Une ancre (#voltaire-feuillasse, #nom-…) ouvre le chapitre qui la contient.
   hidden="until-found" laisse la recherche du navigateur trouver le texte des chapitres fermés. */
(function () {
  const nav = document.getElementById("chapitres-nav");
  const parts = [...document.querySelectorAll(".chapitre")];
  if (!nav || !parts.length) return;
  const tabs = [...nav.querySelectorAll("a")];
  let open = null;

  function target(hash) {
    let id = "";
    try { id = decodeURIComponent((hash || "").replace(/^#/, "")); } catch (_) { return null; }
    if (!id) return null;
    return document.getElementById(id) || (id.startsWith("nom-") ? document.getElementById("name-tree-app") : null);
  }

  function show(part) {
    if (!part || part === open) return false;
    open = part;
    const id = part.getAttribute("aria-labelledby");
    parts.forEach((p) => (p === part ? p.removeAttribute("hidden") : p.setAttribute("hidden", "until-found")));
    tabs.forEach((t) => {
      if (t.hash === "#" + id) t.setAttribute("aria-current", "true");
      else t.removeAttribute("aria-current");
    });
    document.dispatchEvent(new CustomEvent("pingon:chapitre", { detail: id }));
    return true;
  }

  function showHash(hash) {
    const el = target(hash);
    const part = el && el.closest(".chapitre");
    return part && show(part) ? el : null;
  }

  document.documentElement.classList.add("js-chapitres");
  const first = showHash(location.hash);
  if (!first) show(parts[0]);
  else if (first.id !== decodeURIComponent(location.hash.slice(1))) {
    window.addEventListener("load", () => first.scrollIntoView({ behavior: "instant" }));
  }

  document.addEventListener("click", (e) => {
    if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const a = e.target.closest && e.target.closest("a[href]");
    if (!a || !a.hash || a.target || a.pathname !== location.pathname || a.origin !== location.origin) return;
    if (a.closest(".lang-switch")) return;
    const el = target(a.hash);
    const part = el && el.closest(".chapitre");
    if (!part) return;
    // un onglet, ou « chapitre suivant » : on repart du haut du chapitre
    const whole = a.closest(".chapitres-nav, .chapitre-suite");
    e.preventDefault();
    show(part);
    if (a.hash !== location.hash) history.pushState(null, "", location.pathname + location.search + a.hash);
    if (!whole) el.scrollIntoView();
    else if (a.closest(".chapitre-suite") || nav.getBoundingClientRect().top < 0) nav.scrollIntoView({ behavior: "instant" });
    if (a.closest(".chapitre-suite")) {
      const h = part.querySelector("h2");
      h.tabIndex = -1;
      h.focus({ preventScroll: true });
    }
  });

  window.addEventListener("popstate", () => {
    if (!location.hash) show(parts[0]);
    else {
      const el = showHash(location.hash);
      if (el) el.scrollIntoView({ behavior: "instant" });
    }
  });
  document.addEventListener("beforematch", (e) => show(e.target.closest(".chapitre")));
  window.addEventListener("beforeprint", () => parts.forEach((p) => p.removeAttribute("hidden")));
  window.addEventListener("afterprint", () => { const p = open; open = null; show(p); });
})();
