#!/usr/bin/env node
/**
 * Verify every lineage-tour step keeps is-tour-focus / is-tour-near cards
 * inside the free area (below header, above panel, inside L/R edges).
 */
import { chromium } from "playwright";
import fs from "fs";
import path from "path";

const BASE = process.env.TOUR_BASE || "http://127.0.0.1:8765/arbre.html";
const OUT = process.env.TOUR_OUT || "/opt/cursor/artifacts";
const TOL = 1.5;

async function waitTree(page) {
  await page.waitForFunction(() => !!(window.PingonTree && window.PingonTree.geom), null, {
    timeout: 60000,
  });
  await page.waitForTimeout(400);
}

async function startTour(page) {
  await page.click("#btn-lineage-tour");
  await page.waitForSelector("#lineage-tour:not([hidden])", { timeout: 15000 });
  await page.waitForTimeout(1100);
}

async function goNext(page) {
  await page.click("#tour-next");
  await page.waitForTimeout(950);
}

async function measureStep(page) {
  return page.evaluate((tol) => {
    const free = window.PingonLineageTour?.freeRect?.();
    const zoom = document.getElementById("zoom-label")?.textContent || "";
    const progress = document.getElementById("tour-progress")?.textContent || "";
    const nodes = [...document.querySelectorAll(".hz-node.is-tour-focus, .hz-node.is-tour-near")];
    const cards = nodes.map((node) => {
      const r = node.getBoundingClientRect();
      const kind = node.classList.contains("is-tour-focus") ? "focus" : "near";
      return {
        id: node.dataset.id,
        kind,
        left: r.left,
        top: r.top,
        right: r.right,
        bottom: r.bottom,
      };
    });
    if (!free) {
      return { ok: false, progress, zoom, free: null, cards, failures: ["no freeRect"] };
    }
    const failures = [];
    for (const c of cards) {
      const issues = [];
      if (c.left < free.left - tol) issues.push("left");
      if (c.right > free.right + tol) issues.push("right");
      if (c.top < free.top - tol) issues.push("top/header");
      if (c.bottom > free.bottom + tol) issues.push("bottom/panel");
      if (issues.length) failures.push({ id: c.id, kind: c.kind, issues, box: c, free });
    }
    return {
      ok: failures.length === 0 && cards.length > 0,
      progress,
      zoom,
      free,
      cardCount: cards.length,
      cards,
      failures,
    };
  }, TOL);
}

async function runViewport(browser, size, label, shots) {
  const context = await browser.newContext({
    viewport: size,
    deviceScaleFactor: 1,
  });
  const page = await context.newPage();
  await page.goto(`${BASE}?v=${Date.now()}`, { waitUntil: "networkidle" });
  await waitTree(page);
  await startTour(page);

  const results = [];
  for (let step = 1; step <= 20; step += 1) {
    const m = await measureStep(page);
    results.push({ step, ...m });
    const shot = shots[step];
    if (shot) {
      await page.screenshot({ path: path.join(OUT, shot), fullPage: false });
    }
    if (step === 1) {
      // scrollbar close-up once per desktop
      if (label === "desktop") {
        await page.evaluate(() => {
          const body = document.getElementById("tour-body");
          if (!body) return;
          body.dataset._filler = "1";
          body.textContent =
            (body.textContent || "") +
            "\n\n" +
            Array.from({ length: 24 }, () =>
              "Texte de remplissage temporaire pour afficher la barre de défilement du panneau de visite."
            ).join("\n\n");
        });
        await page.waitForTimeout(100);
        const scroll = page.locator("#tour-scroll");
        const box = await scroll.boundingBox();
        if (box) {
          await page.screenshot({
            path: path.join(OUT, "tour-scrollbar-desktop.png"),
            clip: {
              x: Math.max(0, box.x + box.width - 28),
              y: box.y,
              width: 28,
              height: Math.min(box.height, 220),
            },
          });
        }
        await page.evaluate(() => {
          const body = document.getElementById("tour-body");
          if (!body || !body.dataset._filler) return;
          /* reload step text by clicking pause noop — just trim filler via restart of text from title sibling */
          body.textContent = body.textContent
            .split("\n\nTexte de remplissage")[0]
            .trim();
          delete body.dataset._filler;
        });
      }
    }
    if (step < 20) await goNext(page);
  }

  await context.close();
  return results;
}

function printTable(label, results) {
  console.log(`\n=== ${label} ===`);
  let fail = 0;
  for (const r of results) {
    const status = r.ok ? "OK" : "FAIL";
    if (!r.ok) fail += 1;
    const detail = r.ok
      ? `${r.cardCount} cards · ${r.zoom}`
      : r.failures
          .map((f) => `${f.id}[${f.kind}]:${f.issues.join(",")}`)
          .join("; ");
    console.log(`step ${String(r.step).padStart(2)} ${status}  ${r.progress || ""}  ${detail}`);
  }
  console.log(`${label} summary: ${results.length - fail}/${results.length} ok`);
  return fail;
}

fs.mkdirSync(OUT, { recursive: true });

const browser = await chromium.launch({
  headless: true,
  args: ["--font-render-hinting=none"],
});

try {
  const desktop = await runViewport(
    browser,
    { width: 1440, height: 900 },
    "desktop",
    {
      5: "tour-step-5-francois-desktop.png",
      9: "tour-step-9-etienne-desktop.png",
    }
  );
  const phone = await runViewport(
    browser,
    { width: 390, height: 844 },
    "phone",
    {
      2: "tour-step-2-nicolas-phone.png",
      10: "tour-step-10-claude-phone.png",
    }
  );
  const dFail = printTable("desktop 1440×900", desktop);
  const pFail = printTable("phone 390×844", phone);
  const report = { desktop, phone, dFail, pFail };
  fs.writeFileSync(path.join(OUT, "tour-framing-report.json"), JSON.stringify(report, null, 2));
  if (dFail || pFail) {
    console.error("\nFRAMING CHECK FAILED");
    process.exit(1);
  }
  console.log("\nFRAMING CHECK PASSED");
} finally {
  await browser.close();
}
