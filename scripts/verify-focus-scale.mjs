/**
 * Measure focused-card on-screen width before/after tour focus scale across all steps,
 * and confirm scale eases between steps. Also saves screenshots of a zoomed-out step.
 *
 * Usage: node scripts/verify-focus-scale.mjs
 */
import { createServer } from "node:http";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { extname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const root = resolve(fileURLToPath(new URL("..", import.meta.url)));
const ART = process.env.FOCUS_SCALE_ART || "/opt/cursor/artifacts";
const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".woff2": "font/woff2",
};

function startServer() {
  const server = createServer(async (req, res) => {
    const url = new URL(req.url || "/", "http://127.0.0.1");
    let path = decodeURIComponent(url.pathname);
    if (path.endsWith("/")) path += "index.html";
    const file = join(root, path.replace(/^\//, ""));
    if (!file.startsWith(root)) {
      res.writeHead(403);
      res.end("forbidden");
      return;
    }
    try {
      const body = await readFile(file);
      res.writeHead(200, { "Content-Type": MIME[extname(file)] || "application/octet-stream" });
      res.end(body);
    } catch {
      res.writeHead(404);
      res.end("missing");
    }
  });
  return new Promise((resolvePromise) => {
    server.listen(0, "127.0.0.1", () => {
      resolvePromise({ server, base: `http://127.0.0.1:${server.address().port}` });
    });
  });
}

async function measureViewport(browser, base, viewport, name, shotStepIndex) {
  const page = await browser.newPage({ viewport, deviceScaleFactor: 1 });
  await page.goto(`${base}/arbre.html`, { waitUntil: "networkidle", timeout: 120000 });
  await page.waitForFunction(() => window.PingonTree && window.PingonLineageTour, null, {
    timeout: 120000,
  });
  await page.waitForTimeout(900);
  await page.click("#btn-lineage-tour");
  await page.waitForFunction(() => window.PingonLineageTour?.active?.(), null, { timeout: 60000 });
  await page.waitForTimeout(1600);
  await page.click("#tour-pause");
  await page.waitForTimeout(400);

  const stepCount = await page.evaluate(() => {
    const el = document.querySelector("#tour-progress");
    const m = el?.textContent?.match(/(\d+)\s*$/);
    return m ? Number(m[1]) : 20;
  });

  const steps = [];
  const transitions = [];

  async function readFocusMetrics() {
    return page.evaluate(() => {
      const node = document.querySelector(".hz-node.is-tour-focus, .hz-node.is-tour-scaled");
      const card = node?.querySelector(".person-card, .bridge-card");
      const t = window.PingonTree;
      const stepIndex = window.PingonLineageTour.index();
      const focusPerson = node?.dataset?.id || card?.dataset?.id || null;
      const view = t.getView();
      const box = focusPerson && t.cardScreenBox(focusPerson);
      const naturalW = box ? box.w : null;
      const painted = card ? card.getBoundingClientRect().width : node?.getBoundingClientRect().width;
      const scale = window.PingonLineageTour.focusScale();
      const cssVar = node ? parseFloat(node.style.getPropertyValue("--tour-focus-scale")) : NaN;
      const cssScale = Number.isFinite(cssVar) && cssVar > 0 ? cssVar : scale;
      return {
        stepIndex,
        focusPerson,
        naturalW,
        paintedW: painted,
        scale: cssScale,
        viewScale: view.scale,
      };
    });
  }

  for (let i = 0; i < stepCount; i++) {
    if (i > 0) {
      /* Sample scale during the transition. */
      const sampling = page.evaluate(async () => {
        const out = [];
        const read = () => {
          const byId = {};
          document.querySelectorAll(".hz-node.is-tour-scaled, .hz-node.is-tour-focus").forEach((node) => {
            const id = node.dataset.id;
            if (!id) return;
            const raw = parseFloat(node.style.getPropertyValue("--tour-focus-scale"));
            byId[id] = Number.isFinite(raw) && raw > 0 ? raw : 1;
          });
          /* Also include any map entries still easing down without the class yet. */
          const map = window.PingonLineageTour.focusScaleById?.() || {};
          Object.keys(map).forEach((id) => {
            if (byId[id] == null) byId[id] = map[id];
          });
          return { t: performance.now(), byId, index: window.PingonLineageTour.index() };
        };
        out.push(read());
        const t0 = performance.now();
        await new Promise((resolve) => {
          const tick = () => {
            out.push(read());
            if (performance.now() - t0 > 900) resolve();
            else requestAnimationFrame(tick);
          };
          requestAnimationFrame(tick);
        });
        return out;
      });
      await page.waitForTimeout(32);
      await page.click("#tour-next");
      const samples = await sampling;
      await page.waitForTimeout(1900);

      /* Per-node scale paths: each id must ease without an opening snap. */
      const ids = new Set();
      samples.forEach((s) => Object.keys(s.byId || {}).forEach((id) => ids.add(id)));
      let maxJump = 0;
      let firstJump = 0;
      let total = 0;
      let ok = true;
      ids.forEach((id) => {
        const series = samples.map((s) => s.byId?.[id]).filter((n) => Number.isFinite(n));
        if (series.length < 2) return;
        const pathTotal = Math.abs(series.at(-1) - series[0]);
        total = Math.max(total, pathTotal);
        const fj = Math.abs(series[1] - series[0]);
        firstJump = Math.max(firstJump, fj);
        for (let k = 1; k < series.length; k++) {
          maxJump = Math.max(maxJump, Math.abs(series[k] - series[k - 1]));
        }
        const span = Math.max(pathTotal, 0.05);
        if (fj / span > 0.35 && fj > 0.08) ok = false;
        if (pathTotal >= 0.05 && maxJump > Math.max(0.2, pathTotal * 0.55)) ok = false;
      });
      const first = samples[0]?.byId || {};
      const last = samples.at(-1)?.byId || {};
      transitions.push({
        from: i - 1,
        to: i,
        frames: samples.length,
        fromScale: +Object.values(first).reduce((a, b) => Math.max(a, b || 1), 1).toFixed(3),
        toScale: +Object.values(last).reduce((a, b) => Math.max(a, b || 1), 1).toFixed(3),
        total: +total.toFixed(3),
        maxJump: +maxJump.toFixed(3),
        firstJump: +firstJump.toFixed(3),
        ok,
      });
    } else {
      await page.waitForTimeout(200);
    }

    const m = await readFocusMetrics();
    steps.push({
      step: i + 1,
      id: m.focusPerson,
      naturalW: m.naturalW != null ? +m.naturalW.toFixed(1) : null,
      paintedW: m.paintedW != null ? +m.paintedW.toFixed(1) : null,
      scale: m.scale != null ? +m.scale.toFixed(3) : null,
      viewScale: m.viewScale != null ? +m.viewScale.toFixed(4) : null,
      gained: m.naturalW && m.paintedW ? +(m.paintedW / m.naturalW).toFixed(3) : null,
    });

    if (i === shotStepIndex) {
      const shotPath = join(ART, `focus-scale-${name}-step${i + 1}.png`);
      await page.screenshot({ path: shotPath, fullPage: false });
      steps[steps.length - 1].screenshot = shotPath;
    }
  }

  /* Confirm restore on close. */
  await page.click("#btn-lineage-tour");
  await page.waitForTimeout(400);
  const restored = await page.evaluate(() => {
    const scaled = document.querySelectorAll(".hz-node.is-tour-scaled").length;
    const focus = window.PingonLineageTour.focusScale();
    return { scaled, focus, active: window.PingonLineageTour.active() };
  });

  await page.close();
  return {
    name,
    viewport,
    steps,
    transitions,
    restored,
    ok:
      steps.every((s) => s.paintedW != null && s.naturalW != null && s.paintedW + 0.5 >= s.naturalW) &&
      transitions.every((t) => t.ok) &&
      restored.scaled === 0 &&
      !restored.active,
  };
}

await mkdir(ART, { recursive: true });
const { server, base } = await startServer();
const browser = await chromium.launch({ headless: true });
try {
  const desktop = await measureViewport(browser, base, { width: 1440, height: 900 }, "desktop-1440x900", 5);
  const phone = await measureViewport(browser, base, { width: 390, height: 844 }, "phone-390x844", 5);
  const report = {
    ok: desktop.ok && phone.ok,
    desktop,
    phone,
  };
  const outPath = join(ART, "focus-scale-report.json");
  await writeFile(outPath, JSON.stringify(report, null, 2));
  const summary = {
    ok: report.ok,
    outPath,
    desktop: {
      ok: desktop.ok,
      restored: desktop.restored,
      transitionsOk: desktop.transitions.every((t) => t.ok),
      steps: desktop.steps.map((s) => ({
        step: s.step,
        id: s.id,
        naturalW: s.naturalW,
        paintedW: s.paintedW,
        scale: s.scale,
        viewScale: s.viewScale,
      })),
      worstTransition: desktop.transitions.reduce(
        (a, b) => (!a || b.maxJump > a.maxJump ? b : a),
        null
      ),
      screenshot: desktop.steps.find((s) => s.screenshot)?.screenshot,
    },
    phone: {
      ok: phone.ok,
      restored: phone.restored,
      transitionsOk: phone.transitions.every((t) => t.ok),
      steps: phone.steps.map((s) => ({
        step: s.step,
        id: s.id,
        naturalW: s.naturalW,
        paintedW: s.paintedW,
        scale: s.scale,
        viewScale: s.viewScale,
      })),
      worstTransition: phone.transitions.reduce(
        (a, b) => (!a || b.maxJump > a.maxJump ? b : a),
        null
      ),
      screenshot: phone.steps.find((s) => s.screenshot)?.screenshot,
    },
  };
  console.log(JSON.stringify(summary, null, 2));
  if (!report.ok) process.exitCode = 1;
} finally {
  await browser.close();
  server.close();
}
