// Capture the dashboard maps for the paper (2x resolution, light theme).
//   python tools/serve.py 8000 &   then   node paper/capture_maps.cjs http://localhost:8000/
const { chromium } = require("playwright");
const path = require("path");
(async () => {
  const url = process.argv[2] || "http://localhost:8000/";
  const out = path.join(__dirname, "figures");
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 2, colorScheme: "light" });
  for (const [name, hash] of [["fig1a_map_index_2021", "#year=2021&metric=score&country=PAK"],
                              ["fig1b_map_china_vs_us_2024", "#year=2024&metric=relative&country=PAK"]]) {
    await p.goto(url + hash, { waitUntil: "networkidle" });
    await p.waitForTimeout(600);
    const wrap = p.locator("#map .map-wrap");
    const legend = p.locator("#map-legend");
    const a = await wrap.boundingBox(), l = await legend.boundingBox();
    await p.screenshot({ path: path.join(out, name + ".png"), clip: { x: a.x, y: a.y, width: a.width, height: l.y + l.height - a.y + 4 } });
    console.log("wrote", name);
  }
  await b.close();
})();
