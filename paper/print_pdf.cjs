// Print an HTML file to an A4 PDF with Chromium (used by paper/build.sh).
const { chromium } = require("playwright");
const path = require("path");
(async () => {
  const [src, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ colorScheme: "light" });
  await p.goto("file://" + path.resolve(src), { waitUntil: "load" });
  await p.pdf({ path: out, format: "A4", printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: true, headerTemplate: "<span></span>",
    footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#888">Rajamandala · <span class="pageNumber"></span> / <span class="totalPages"></span></div>' });
  await b.close();
  console.log("wrote", out);
})();
