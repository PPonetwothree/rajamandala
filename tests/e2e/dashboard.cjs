// End-to-end checks of the dashboard in a real browser (Chromium via Playwright).
//
//   python tools/serve.py 8000 &
//   node tests/e2e/dashboard.cjs [http://localhost:8000/]
//
// Exits non-zero on the first failed check. Runs in CI (.github/workflows/e2e.yml).
const { chromium } = require("playwright");

const URL = process.argv[2] || "http://localhost:8000/";
let failures = 0;
const check = (ok, what) => {
  console.log(`${ok ? "ok  " : "FAIL"} ${what}`);
  if (!ok) failures += 1;
};

async function page(browser, opts = {}, path = "") {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, ...opts });
  const p = await ctx.newPage();
  const errors = [];
  p.on("pageerror", (e) => errors.push(String(e)));
  p.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  await p.addInitScript(() => {
    window.__cls = 0;
    new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; })
      .observe({ type: "layout-shift", buffered: true });
  });
  await p.goto(URL + path, { waitUntil: "networkidle" });
  await p.waitForTimeout(500);
  return { p, ctx, errors };
}

(async () => {
const browser = await chromium.launch();
try {
  // Desktop, default view
  const { p, ctx, errors } = await page(browser);
  check((await p.locator("#kpis .kpi").count()) === 4, "four headline figures");
  const filled = await p.locator("#map-svg path.country[fill]").count();
  check(filled > 150, `map draws countries (${filled})`);
  check((await p.locator("#rank-table tbody tr").count()) > 190, "ranking lists every scored country");
  check((await p.textContent("#rank-table tbody tr:first-child td:nth-child(2)")) === "Pakistan", "Pakistan ranks first in 2021");
  check((await p.locator("#net-svg circle").count()) > 150, "voting network draws (deferred data loaded)");
  check((await p.locator("#globe-svg path[stroke-opacity]").count()) > 10, "globe draws flow arcs");
  check((await p.locator("#alluvial-svg path").count()) > 10, "bloc tracker draws ribbons");
  check((await p.evaluate(() => window.__cls)) < 0.1, "no layout shift on load (CLS < 0.1)");

  // Interactions
  await p.click('#map .seg button[data-metric="relative"]');
  check((await p.textContent("#map-title")).includes("China or to the US"), "map switches to China vs US");
  await p.selectOption("#rank-region", "Sub-Saharan Africa");
  await p.selectOption("#rank-lean", "china");
  const africa = await p.locator("#rank-table tbody tr").count();
  check(africa > 20 && africa < 60, `ranking filters by region and lean (${africa} rows)`);
  await p.selectOption("#profile-country", "KEN");
  check((await p.textContent("#profile-title")) === "Kenya", "profile switches country");
  check((await p.evaluate(() => location.hash)).includes("country=KEN"), "address keeps the selected country");
  const before = await p.textContent(".whatif-out");
  await p.fill("#wi-economic", "0");
  await p.dispatchEvent("#wi-economic", "input");
  check((await p.textContent(".whatif-out")) !== before, "what-if recomputes the score");
  await p.selectOption("#flow-layer", "arms");
  await p.click('#flow-power button[data-power="USA"]');
  check((await p.textContent("#flows-sub")).includes("Saudi Arabia"), "US arms flows list Saudi Arabia");
  await p.click("#theme-toggle");
  check((await p.evaluate(() => document.documentElement.dataset.theme)) === "dark", "theme toggle switches to dark");
  check(errors.length === 0, `no console errors (${errors.join("; ")})`);
  await ctx.close();

  // A shared link opens the same view
  const shared = await page(browser, {}, "#country=LKA&year=2015&metric=relative");
  check((await shared.p.textContent("#profile-title")) === "Sri Lanka", "shared link opens the country");
  check((await shared.p.inputValue("#map-year")) === "2015", "shared link opens the year");
  await shared.ctx.close();

  // Phone
  const phone = await page(browser, { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  const [sw, iw] = await phone.p.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth]);
  check(sw <= iw, `no sideways scrolling on a phone (${sw} <= ${iw})`);
  check((await phone.p.evaluate(() => window.__cls)) < 0.1, "no layout shift on a phone");
  check(phone.errors.length === 0, "no console errors on a phone");
  await phone.ctx.close();

  // Static API and downloads (Playwright's request client, as a browser would fetch them)
  const req = await browser.newContext();
  const api = await (await req.request.get(URL + "api/v1/countries/PAK.json")).json();
  check(api.name === "Pakistan" && api.years["2021"].scores.score > 70, "API serves a country file");
  const csv = await (await req.request.get(URL + "downloads/rajamandala_scores_2000_2024.csv")).text();
  check(csv.startsWith("iso3,name,region,year,score"), "scores CSV downloads");
  await req.close();
} finally {
  await browser.close();
}
console.log(failures ? `\n${failures} check(s) failed` : "\nall checks passed");
process.exit(failures ? 1 : 0);
})();
