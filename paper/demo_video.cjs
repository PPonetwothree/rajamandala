// Record a guided tour of the dashboard as a video (Playwright), with captions on screen.
//
//   python tools/serve.py 8000 &
//   node paper/demo_video.cjs http://localhost:8000/ paper/demo
//   ffmpeg -i paper/demo/<file>.webm -c:v libx264 -crf 28 -pix_fmt yuv420p paper/rajamandala_demo.mp4
const { chromium } = require("playwright");

(async () => {
  const url = process.argv[2] || "http://localhost:8000/";
  const dir = process.argv[3] || "paper/demo";
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, colorScheme: "light",
    recordVideo: { dir, size: { width: 1280, height: 720 } } });
  const p = await ctx.newPage();
  const wait = (ms) => p.waitForTimeout(ms);
  const caption = (text) => p.evaluate((t) => {
    let c = document.getElementById("demo-caption");
    if (!c) {
      c = document.createElement("div");
      c.id = "demo-caption";
      Object.assign(c.style, { position: "fixed", left: "50%", bottom: "28px", transform: "translateX(-50%)", zIndex: 99,
        background: "rgba(25,25,25,0.88)", color: "#fff", font: "600 22px/1.35 system-ui, sans-serif",
        padding: "12px 20px", borderRadius: "10px", maxWidth: "1100px", textAlign: "center" });
      document.body.appendChild(c);
    }
    c.textContent = t;
  }, text);
  const to = async (sel, offset = 70) => {
    await p.evaluate(([s, o]) => {
      const e = document.querySelector(s);
      window.scrollTo({ top: e.getBoundingClientRect().top + window.scrollY - o, behavior: "smooth" });
    }, [sel, offset]);
    await wait(900);
  };
  const slide = async (sel, from, to_, step = 1, ms = 140) => {
    for (let v = from; step > 0 ? v <= to_ : v >= to_; v += step) {
      await p.fill(sel, String(v));
      await p.dispatchEvent(sel, "input");
      await wait(ms);
    }
  };

  await p.goto(url, { waitUntil: "networkidle" });
  await wait(600);
  await caption("Rajamandala: how closely is every country tied to China? 213 economies, 2000-2024");
  await wait(4500);
  await caption("Eight dimensions: trade, finance, infrastructure, technology, security, diplomacy, institutions, soft power");
  await wait(4500);

  await to("#map");
  await caption("The China Influence Index, year by year");
  await slide("#map-year", 2000, 2021, 1, 260);
  await wait(1500);
  await p.click('#map .seg button[data-metric="relative"]');
  await p.fill("#map-year", "2024"); await p.dispatchEvent("#map-year", "input");
  await caption("China vs the United States, same six indicators for both: half the world leans to China");
  await wait(5000);

  await to("#ranking");
  await p.fill("#map-year", "2021"); await p.dispatchEvent("#map-year", "input");
  await caption("Ranking with a likely-rank range for every country (1,000 random weightings)");
  await wait(4000);
  await p.selectOption("#rank-region", "Sub-Saharan Africa");
  await p.selectOption("#rank-lean", "china");
  await caption("Filter by region and lean: Sub-Saharan Africa, closer to China");
  await wait(4000);
  await p.selectOption("#rank-region", ""); await p.selectOption("#rank-lean", "");

  await to("#profile");
  await caption("Country profile: Pakistan ranks first in 2021");
  await wait(3500);
  await caption("What if? Move a dimension and the score and rank update");
  await slide("#wi-security", 99, 20, -8, 120);
  await slide("#wi-financial", 81, 20, -8, 120);
  await wait(2500);

  await to("#network");
  await caption("UN voting network: each country tied to its three closest voting partners");
  await slide("#net-year", 2000, 2024, 4, 900);
  await wait(2000);

  await to("#flows");
  await caption("Flows from China: loan commitments, 2021");
  await wait(3500);
  const g = await p.locator("#globe-svg").boundingBox();
  await p.mouse.move(g.x + g.width / 2, g.y + g.height / 2);
  await p.mouse.down();
  await p.mouse.move(g.x + g.width / 2 + 160, g.y + g.height / 2 + 10, { steps: 25 });
  await p.mouse.up();
  await wait(1500);
  await p.click('#flow-power button[data-power="USA"]');
  await p.selectOption("#flow-layer", "arms");
  await caption("Switch to the United States: arms deliveries go to the Gulf");
  await wait(4500);

  await to("#blocs");
  await caption("Bloc tracker: China's UN voting bloc has narrowed to a hard core of about twenty states");
  await wait(5500);

  await to("#findings");
  await caption("Does Chinese money buy UN votes? Three tests say no: lending follows alignment");
  await wait(5500);
  await to("#tw-svg", 220);
  await caption("Recognizing Beijing instead of Taipei brings Chinese projects and money, not new votes");
  await wait(5000);

  await to("#method");
  await caption("Open: CSV downloads, a JSON API, the paper and all code. Validated against the Pardee FBIC index.");
  await wait(5500);
  await caption("pponetwothree.github.io/rajamandala");
  await wait(3500);

  const video = p.video();
  await ctx.close();
  console.log(await video.path());
  await b.close();
})();
