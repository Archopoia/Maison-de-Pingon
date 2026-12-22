/**
 * Check that person cards sit on the timeline near their layout/birth year,
 * and that Jean-Baptiste (fl. 1698) is not dragged back by the Bourgogne edge.
 *
 * Usage: node scripts/verify-timeline-years.mjs
 */
import { createServer } from "node:http";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { extname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const root = resolve(fileURLToPath(new URL("..", import.meta.url)));
const ART = process.env.TIMELINE_ART || "/opt/cursor/artifacts";
const YEAR0 = 1180;
const PAD_X = 36;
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

function expectedYear(person) {
  if (person.omitCardBirth) {
    /* fall through */
  } else if (person.birth) {
    const m = String(person.birth).match(/(\d{4})/);
    if (m && !/^avant\b|^av\./i.test(String(person.birth))) return +m[1];
  }
  if (person.layoutYear) return Number(person.layoutYear);
  if (person.dateDisplay) {
    const m = String(person.dateDisplay).match(/(\d{4})/);
    if (m) return +m[1];
  }
  return null;
}

async function main() {
  const family = JSON.parse(await readFile(join(root, "data/family.json"), "utf8"));
  const byId = Object.fromEntries(family.people.map((p) => [p.id, p]));
  const { server, base } = await startServer();
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
  await page.goto(`${base}/arbre.html#jean-baptiste-etrepigney`, { waitUntil: "networkidle", timeout: 120000 });
  await page.waitForFunction(() => window.PingonTree?.geom, null, { timeout: 120000 });
  await page.waitForTimeout(800);

  const report = await page.evaluate(({ year0, padX }) => {
    const px = window.PingonTree.timelinePx();
    const geom = window.PingonTree.geom();
    const yearOfX = (x) => year0 + (x - padX) / px;
    const cards = {};
    for (const [id, g] of Object.entries(geom)) {
      cards[id] = { x: g.x, y: g.y, year: Math.round(yearOfX(g.x) * 10) / 10 };
    }
    return { px, cards };
  }, { year0: YEAR0, padX: PAD_X });

  const focus = [
    "jean-baptiste-etrepigney",
    "francoise-leschenard",
    "claude-antoine-1698",
    "nicolas-pingon-macon",
    "louis-ii",
  ];
  const focusRows = focus.map((id) => {
    const person = byId[id];
    const card = report.cards[id];
    // Spouse chips share the host node; Françoise has no geom of her own.
    const host =
      id === "francoise-leschenard" ? report.cards["jean-baptiste-etrepigney"] : card;
    return {
      id,
      name: person ? `${person.given} ${person.family}` : id,
      dateDisplay: person?.dateDisplay || null,
      layoutYear: person?.layoutYear ?? null,
      birth: person?.birth || null,
      expected: person ? expectedYear(person) : null,
      placedYear: host ? host.year : null,
      x: host ? host.x : null,
      inGeom: !!card,
    };
  });

  const mismatches = [];
  for (const p of family.people) {
    const g = report.cards[p.id];
    if (!g) continue;
    const exp = expectedYear(p);
    if (exp == null) continue;
    const delta = Math.abs(g.year - exp);
    if (delta >= 40) {
      mismatches.push({
        id: p.id,
        name: `${p.given} ${p.family}`,
        expected: exp,
        placed: g.year,
        delta: Math.round((g.year - exp) * 10) / 10,
        dateDisplay: p.dateDisplay || null,
        layoutYear: p.layoutYear ?? null,
        birth: p.birth || null,
      });
    }
  }
  mismatches.sort((a, b) => Math.abs(b.delta) - Math.abs(a.delta));

  const jb = focusRows.find((r) => r.id === "jean-baptiste-etrepigney");
  const okJb = jb && jb.placedYear != null && jb.placedYear >= 1650 && jb.placedYear <= 1700;
  const nicolas = focusRows.find((r) => r.id === "nicolas-pingon-macon");
  const okNicolas = nicolas && nicolas.placedYear != null && Math.abs(nicolas.placedYear - 1500) < 5;

  const siblingCheck = await page.evaluate(() => {
    const YEAR0 = 1180;
    const PAD_X = 36;
    const px = window.PingonTree.timelinePx();
    const geom = window.PingonTree.geom();
    const yearOf = (x) => Math.round(YEAR0 + (x - PAD_X) / px);
    const col = (ids) => {
      const rows = ids.map((id) => geom[id]).filter(Boolean);
      if (rows.length < 2) return { ok: false };
      const same = rows.every((r) => r.x === rows[0].x);
      return { ok: same, year: yearOf(rows[0].x), ys: rows.map((r) => r.y) };
    };
    return {
      jean: col(["laureline", "louis-jean", "charles-jean", "hugues"]),
      pierre: col(["anne-pierre", "julia-pierre"]),
    };
  });
  const okSiblings = !!(siblingCheck.jean.ok && siblingCheck.pierre.ok);

  await mkdir(ART, { recursive: true });
  await page.evaluate(() => {
    window.PingonTree.select("jean-baptiste-etrepigney");
    window.PingonTree.setTimelinePx(16);
  });
  await page.waitForTimeout(400);
  await page.evaluate(() => window.PingonTree.panTo("jean-baptiste-etrepigney", 0.85));
  await page.waitForTimeout(600);
  await page.screenshot({ path: join(ART, "arbre-jean-baptiste-timeline.png"), fullPage: false });

  await page.evaluate(() => window.PingonTree.panTo("nicolas-pingon-macon", 0.85));
  await page.waitForTimeout(600);
  await page.screenshot({ path: join(ART, "arbre-nicolas-macon-timeline.png"), fullPage: false });

  const out = {
    ok: okJb && okNicolas && okSiblings,
    okJb,
    okNicolas,
    okSiblings,
    siblingCheck,
    focusRows,
    mismatchCount: mismatches.length,
    mismatches: mismatches.slice(0, 40),
  };
  await writeFile(join(ART, "timeline-years-report.json"), JSON.stringify(out, null, 2));
  console.log(JSON.stringify(out, null, 2));

  await browser.close();
  server.close();
  if (!out.ok) process.exit(1);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
