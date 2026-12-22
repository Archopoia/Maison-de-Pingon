/**
 * Sample --tour-x/y/r every animation frame across lineage-tour step changes.
 * Confirms the vignette eases (no single-frame jump larger than a fraction of total Δ).
 *
 * Usage: node scripts/verify-vignette-ease.mjs [baseUrl]
 */
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { extname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const root = resolve(fileURLToPath(new URL("..", import.meta.url)));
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
      const { port } = server.address();
      resolvePromise({ server, base: `http://127.0.0.1:${port}` });
    });
  });
}

function parsePx(v) {
  if (!v) return NaN;
  if (v.endsWith("%")) return NaN;
  return parseFloat(v);
}

function analyzeTransition(samples, label) {
  if (samples.length < 3) {
    return { label, ok: false, reason: `too few samples (${samples.length})` };
  }
  const first = samples[0];
  const last = samples[samples.length - 1];
  const dx = last.x - first.x;
  const dy = last.y - first.y;
  const dr = last.r - first.r;
  const total = Math.hypot(dx, dy) + Math.abs(dr);
  const jumps = [];
  for (let i = 1; i < samples.length; i++) {
    const a = samples[i - 1];
    const b = samples[i];
    const step = Math.hypot(b.x - a.x, b.y - a.y) + Math.abs(b.r - a.r);
    jumps.push(step);
  }
  const maxJump = Math.max(...jumps);
  const firstDelta = jumps[0] ?? 0;
  /* Peak excursion from the start (handles interrupt out-and-back paths). */
  let peak = 0;
  for (const s of samples) {
    peak = Math.max(peak, Math.hypot(s.x - first.x, s.y - first.y) + Math.abs(s.r - first.r));
  }
  const span = Math.max(total, peak, 1);
  /* Classic snap: first painted frame after the click leaps a large share of the move. */
  const firstFraction = firstDelta / span;
  const maxFraction = maxJump / span;
  /*
   * Pass when there is no opening snap and no single frame eats most of the path.
   * Curved blends (moving target × rising ease) can exceed end-to-end |Δ| mid-flight.
   */
  const ok = firstFraction <= 0.22 && (span < 12 || maxFraction <= 0.55);
  return {
    label,
    ok,
    frames: samples.length,
    total: Number(total.toFixed(2)),
    peak: Number(peak.toFixed(2)),
    maxJump: Number(maxJump.toFixed(2)),
    firstJump: Number(firstDelta.toFixed(2)),
    firstFraction: Number(firstFraction.toFixed(3)),
    maxFraction: Number(maxFraction.toFixed(3)),
    from: first,
    to: last,
  };
}

async function recordViewport(browser, base, viewport, name) {
  const page = await browser.newPage({ viewport, deviceScaleFactor: 1 });
  await page.goto(`${base}/arbre.html`, { waitUntil: "networkidle", timeout: 120000 });
  await page.waitForFunction(() => window.PingonTree && window.PingonLineageTour, null, {
    timeout: 120000,
  });
  /* Extra settle for geom. */
  await page.waitForTimeout(800);

  await page.click("#btn-lineage-tour");
  await page.waitForFunction(() => window.PingonLineageTour?.active?.(), null, { timeout: 60000 });
  await page.waitForTimeout(1200);
  /* Pause auto-advance. */
  await page.click("#tour-pause");

  const transitions = [];

  async function waitSettled() {
    /* Camera 780ms + optional edge trace 900ms + buffer. */
    await page.waitForTimeout(1900);
  }

  async function captureStepChange(action) {
    await waitSettled();
    const startIndex = await page.evaluate(() => window.PingonLineageTour.index());
    const startV = await page.evaluate(() => {
      const el = document.querySelector(".lineage-tour-vignette");
      return {
        x: el.style.getPropertyValue("--tour-x").trim(),
        y: el.style.getPropertyValue("--tour-y").trim(),
        r: el.style.getPropertyValue("--tour-r").trim(),
      };
    });

    const sampling = page.evaluate(async () => {
      const el = document.querySelector(".lineage-tour-vignette");
      const out = [];
      const read = () => ({
        t: performance.now(),
        x: el.style.getPropertyValue("--tour-x").trim(),
        y: el.style.getPropertyValue("--tour-y").trim(),
        r: el.style.getPropertyValue("--tour-r").trim(),
        index: window.PingonLineageTour.index(),
      });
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
    if (action === "next") await page.click("#tour-next");
    else if (action === "prev") await page.click("#tour-prev");
    else if (action === "space") {
      await page.locator("#tour-prev").focus();
      await page.keyboard.press("Space");
    }

    const samples = await sampling;
    await waitSettled();
    const endIndex = await page.evaluate(() => window.PingonLineageTour.index());
    const numeric = samples
      .map((s) => ({
        t: s.t,
        x: parsePx(s.x),
        y: parsePx(s.y),
        r: parsePx(s.r),
        index: s.index,
        raw: s,
      }))
      .filter((s) => Number.isFinite(s.x) && Number.isFinite(s.y) && Number.isFinite(s.r));
    /* Prepend the settled pre-click sample so firstJump measures the true opening step. */
    const sx = parsePx(startV.x);
    const sy = parsePx(startV.y);
    const sr = parsePx(startV.r);
    if (Number.isFinite(sx) && Number.isFinite(sy) && Number.isFinite(sr)) {
      numeric.unshift({ t: samples[0]?.t ?? 0, x: sx, y: sy, r: sr, index: startIndex, raw: startV });
    }
    numeric.startIndex = startIndex;
    numeric.endIndex = endIndex;
    return numeric;
  }

  const seq = [
    { action: "next", label: `${name} forward 0→1` },
    { action: "next", label: `${name} forward 1→2` },
    { action: "prev", label: `${name} back 2→1` },
    { action: "space", label: `${name} space 1→2` },
    { action: "next", label: `${name} forward 2→3 (interrupt prep)` },
  ];

  for (const step of seq) {
    const samples = await captureStepChange(step.action);
    const analysis = analyzeTransition(samples, step.label);
    analysis.startIndex = samples.startIndex;
    analysis.endIndex = samples.endIndex;
    transitions.push({ ...analysis, samples });
  }

  /* Interrupt mid-transition: start next, then prev ~200ms later. */
  await page.waitForTimeout(300);
  const interruptSamples = await page.evaluate(async () => {
    const el = document.querySelector(".lineage-tour-vignette");
    const out = [];
    const read = () => {
      const x = el.style.getPropertyValue("--tour-x").trim();
      const y = el.style.getPropertyValue("--tour-y").trim();
      const r = el.style.getPropertyValue("--tour-r").trim();
      return { t: performance.now(), x, y, r };
    };
    out.push(read());
    document.getElementById("tour-next").click();
    let flipped = false;
    await new Promise((resolve) => {
      const t0 = performance.now();
      const tick = () => {
        out.push(read());
        if (!flipped && performance.now() - t0 > 180) {
          flipped = true;
          document.getElementById("tour-prev").click();
        }
        if (performance.now() - t0 > 1600) resolve();
        else requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    });
    return out;
  });
  const interruptNumeric = interruptSamples
    .map((s) => ({
      t: s.t,
      x: parsePx(s.x),
      y: parsePx(s.y),
      r: parsePx(s.r),
    }))
    .filter((s) => Number.isFinite(s.x) && Number.isFinite(s.y) && Number.isFinite(s.r));
  transitions.push({
    ...analyzeTransition(interruptNumeric, `${name} interrupt mid-step`),
    samples: interruptNumeric,
  });

  await page.close();
  return transitions;
}

const { server, base } = await startServer();
const browser = await chromium.launch({ headless: true });
try {
  const desktop = await recordViewport(browser, base, { width: 1440, height: 900 }, "desktop-1440x900");
  const phone = await recordViewport(browser, base, { width: 390, height: 844 }, "phone-390x844");
  const all = [...desktop, ...phone];
  const report = {
    base,
    ok: all.every((t) => t.ok),
    transitions: all.map(({ samples, ...rest }) => ({
      ...rest,
      sampleCount: samples.length,
      frames: samples.map((s, i) => ({
        i,
        x: +s.x.toFixed(2),
        y: +s.y.toFixed(2),
        r: +s.r.toFixed(2),
        d: i
          ? +(
              Math.hypot(s.x - samples[i - 1].x, s.y - samples[i - 1].y) +
              Math.abs(s.r - samples[i - 1].r)
            ).toFixed(2)
          : 0,
      })),
      head: samples.slice(0, 4).map((s) => ({
        x: +s.x.toFixed(2),
        y: +s.y.toFixed(2),
        r: +s.r.toFixed(2),
      })),
      mid: samples[Math.floor(samples.length / 2)]
        ? {
            x: +samples[Math.floor(samples.length / 2)].x.toFixed(2),
            y: +samples[Math.floor(samples.length / 2)].y.toFixed(2),
            r: +samples[Math.floor(samples.length / 2)].r.toFixed(2),
          }
        : null,
      tail: samples.slice(-3).map((s) => ({
        x: +s.x.toFixed(2),
        y: +s.y.toFixed(2),
        r: +s.r.toFixed(2),
      })),
    })),
  };
  const outPath = process.env.VIGNETTE_REPORT || "/tmp/vignette-ease-report.json";
  await import("node:fs/promises").then((fs) => fs.writeFile(outPath, JSON.stringify(report, null, 2)));
  console.log(JSON.stringify({ ok: report.ok, outPath, summary: report.transitions.map((t) => ({
    label: t.label,
    ok: t.ok,
    startIndex: t.startIndex,
    endIndex: t.endIndex,
    frames: t.sampleCount,
    total: t.total,
    peak: t.peak,
    maxJump: t.maxJump,
    firstJump: t.firstJump,
    firstFraction: t.firstFraction,
    maxFraction: t.maxFraction,
  })) }, null, 2));
  if (!report.ok) process.exitCode = 1;
} finally {
  await browser.close();
  server.close();
}
