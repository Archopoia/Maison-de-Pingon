/* French is the page. English is a catalog applied when the URL says ?lang=en.
   A catalog entry that is not listed stays in French, so a new paragraph is visible
   at once and the status script can name it. */
(function () {
  const lang = window.PingonLang && window.PingonLang.lang === "en" ? "en" : "fr";
  let htmlMap = Object.create(null);
  let stringMap = Object.create(null);
  let peopleMap = Object.create(null);

  function norm(s) {
    return String(s ?? "")
      .replace(/&amp;/g, "&")
      .replace(/&nbsp;/g, " ")
      .replace(/\s+/g, " ")
      .replace(/> </g, "><")
      .trim();
  }

  const ready =
    lang === "en"
      ? Promise.all([
          fetch("locales/en/html.json").then((r) => r.json()),
          fetch("locales/en/strings.json").then((r) => r.json()),
          fetch("locales/en/people.json").then((r) => r.json()),
        ])
          .then(([html, strings, people]) => {
            htmlMap = html || {};
            stringMap = strings || {};
            peopleMap = people || {};
          })
          .catch(() => {
            /* catalogs not loaded: the French page remains */
          })
      : Promise.resolve();

  function tr(s) {
    if (lang !== "en" || s == null) return s;
    const key = norm(s);
    if (Object.prototype.hasOwnProperty.call(stringMap, key)) return stringMap[key];
    if (Object.prototype.hasOwnProperty.call(htmlMap, key)) return htmlMap[key];
    return s;
  }

  function person(id, field) {
    const row = peopleMap[id];
    return (row && row[field]) || "";
  }

  function branch(id, field) {
    const row = (peopleMap._branches || {})[id];
    return (row && row[field]) || "";
  }

  function bridge(id, field) {
    const row = (peopleMap._bridges || {})[id];
    return (row && row[field]) || "";
  }

  function group(id, field) {
    const row = (peopleMap._groups || {})[id];
    return (row && row[field]) || "";
  }

  const BLOCK =
    "h1,h2,h3,h4,p,li,figcaption,button,label,td,th,summary,.skip-link,nav a,.legend span,.archive-cat-label,footer .wrap,footer .wrap-wide";

  function translateTree(root) {
    if (lang !== "en" || !root) return;
    const nodes = [...root.querySelectorAll(BLOCK)];
    const set = new Set(nodes);
    for (const el of nodes) {
      if (el.closest(".lang-switch")) continue;
      let nested = false;
      for (const child of el.querySelectorAll(BLOCK)) {
        if (set.has(child)) {
          // Seal marks inside a legend line are ornaments, not nested copy.
          if (
            el.closest(".legend") &&
            child.classList &&
            (child.classList.contains("seal") || child.classList.contains("seal-preuve"))
          ) {
            continue;
          }
          nested = true;
          break;
        }
      }
      if (nested) continue;
      const key = norm(el.innerHTML);
      const next = htmlMap[key] || stringMap[key];
      if (next) el.innerHTML = next;
    }
    root.querySelectorAll("[placeholder],[title],[aria-label],[alt]").forEach((el) => {
      ["placeholder", "title", "aria-label", "alt"].forEach((attr) => {
        const value = el.getAttribute(attr);
        if (!value) return;
        const next = stringMap[norm(value)] || htmlMap[norm(value)];
        if (next) el.setAttribute(attr, next);
      });
    });
  }

  function keepEnglishLinks(root) {
    root.querySelectorAll("a[href]").forEach((a) => {
      if (a.closest(".lang-switch")) return;
      const href = a.getAttribute("href");
      if (!href || /^(https?:|mailto:|tel:|#)/.test(href)) return;
      let url;
      try {
        url = new URL(href, location.href);
      } catch (_) {
        return;
      }
      if (url.origin !== location.origin) return;
      // Une pièce, une note ou un PDF garde son chemin : seules les pages ont deux langues.
      if (/^(\.\/)?(pieces|assets|data)\//.test(href)) return;
      url.searchParams.set("lang", "en");
      const file = url.pathname.split("/").pop();
      a.setAttribute("href", file + url.search + url.hash);
    });
  }

  function markSwitch() {
    document.querySelectorAll(".lang-switch a").forEach((a) => {
      const target = a.getAttribute("data-lang");
      if (window.PingonLang) a.setAttribute("href", window.PingonLang.href(target));
      if (target === lang) a.setAttribute("aria-current", "true");
      else a.removeAttribute("aria-current");
    });
    const label = document.querySelector(".lang-switch");
    if (label) label.setAttribute("aria-label", lang === "en" ? "Language" : "Langue");
  }

  function applyPage() {
    if (lang === "en") {
      translateTree(document);
      keepEnglishLinks(document);
      const title = document.querySelector("title");
      if (title) {
        const next = tr(title.textContent);
        if (next) title.textContent = next;
      }
      document
        .querySelectorAll(
          'meta[name="description"], meta[property="og:description"], meta[property="og:title"], meta[property="og:image:alt"], meta[name="twitter:title"], meta[name="twitter:description"], meta[name="twitter:image:alt"]'
        )
        .forEach((meta) => {
          const content = meta.getAttribute("content");
          if (!content) return;
          const next = tr(content);
          if (next && next !== content) meta.setAttribute("content", next);
        });
      const locale = document.querySelector('meta[property="og:locale"]');
      if (locale) locale.setAttribute("content", "en_GB");
      document.documentElement.lang = "en";
      document.querySelectorAll('script[type="application/ld+json"]').forEach((el) => {
        const raw = el.textContent;
        if (!raw) return;
        try {
          const data = JSON.parse(raw);
          const walk = (node) => {
            if (Array.isArray(node)) {
              node.forEach(walk);
              return;
            }
            if (!node || typeof node !== "object") return;
            for (const key of Object.keys(node)) {
              const val = node[key];
              if (typeof val === "string") {
                if (key === "inLanguage" && val === "fr") {
                  node[key] = "en";
                  continue;
                }
                const next = tr(val);
                if (next && next !== val) node[key] = next;
              } else if (val && typeof val === "object") {
                walk(val);
              }
            }
          };
          walk(data);
          el.textContent = JSON.stringify(data);
        } catch (_) {
          /* leave malformed JSON-LD alone */
        }
      });
    }
    markSwitch();
    document.documentElement.removeAttribute("data-lang-loading");
    if (location.hash) {
      const id = decodeURIComponent(location.hash.slice(1));
      const el = id && document.getElementById(id);
      if (el) el.scrollIntoView();
    }
  }

  function apply(root) {
    if (lang !== "en") return;
    translateTree(root || document);
    keepEnglishLinks(root || document);
  }

  window.PingonI18n = {
    lang,
    ready,
    tr,
    person,
    branch, bridge,
    group,
    norm,
    apply,
  };

  function start() {
    ready.then(applyPage).catch(() => {
      document.documentElement.removeAttribute("data-lang-loading");
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
  window.addEventListener("load", () => {
    if (!location.hash) return;
    const id = decodeURIComponent(location.hash.slice(1));
    const el = id && document.getElementById(id);
    if (el) el.scrollIntoView();
  });
})();
