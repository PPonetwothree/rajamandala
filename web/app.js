/* Rajamandala dashboard. Plain D3, static JSON from tools/export_web.py. */
(async function () {
  "use strict";

  const DIM_LABELS = {
    economic: "Economic", financial: "Financial", infrastructure: "Infrastructure", technology: "Technology",
    security: "Security", diplomatic: "Diplomatic", institutional: "Institutional", soft_power: "Soft power",
  };
  const MAP_NAME_FALLBACK = { Kosovo: "XKX" }; // map features without an ISO numeric id
  const DEFAULT_YEAR = 2021; // latest year with every dimension (Chinese loan data ends in 2021)

  // ---------- data ----------
  const get = (f) => fetch(f).then((r) => { if (!r.ok) throw new Error(f + " " + r.status); return r.json(); });
  // Network and flow data sit further down the page: fetched after the first render (see below)
  let network = null, flows = null;
  const [countries, index, findings, meta, world] = await Promise.all([
    get("data/countries.json"), get("data/index.json"),
    get("data/findings.json"), get("data/meta.json"), get("vendor/countries-110m.json"),
  ]);
  const F = Object.fromEntries(meta.fields.map((f, i) => [f, i]));
  const DIMS = meta.dimensions;
  const YEARS = d3.range(2000, 2025);
  const val = (iso3, year, field) => {
    const row = index[iso3] && index[iso3][year];
    return row ? row[F[field]] : null;
  };
  const name = (iso3) => (countries[iso3] ? countries[iso3].name : iso3);
  const byNum = {};
  for (const [iso3, c] of Object.entries(countries)) if (c.num) byNum[c.num] = iso3;

  // ---------- state, theme, helpers ----------
  const state = { year: DEFAULT_YEAR, metric: "score", country: "PAK", netYear: 2024 };
  // Shareable links: #country=KEN&year=2015&metric=relative (values are validated before use)
  (function readHash() {
    const h = new URLSearchParams(location.hash.slice(1));
    const y = +h.get("year"), c = (h.get("country") || "").toUpperCase(), m = h.get("metric");
    if (y >= 2000 && y <= 2024) state.year = y;
    if (index[c]) state.country = c;
    if (m === "score" || m === "relative") state.metric = m;
  })();
  function writeHash() {
    const h = new URLSearchParams({ country: state.country, year: state.year, metric: state.metric });
    history.replaceState(null, "", "#" + h.toString());
  }
  const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  const isDark = () => css("color-scheme") === "dark";
  const fmt1 = d3.format(".1f");
  const fmtSigned = (v) => (v > 0 ? "+" : v < 0 ? "−" : "") + fmt1(Math.abs(v));

  function colors() {
    const dark = isDark();
    const seq = dark ? ["#3a2626", "#f5a5a5"] : ["#fde0e0", "#8e1b1c"];
    return {
      china: css("--china"), us: css("--us"), mid: css("--mid"), none: css("--none"),
      ink: css("--ink"), ink2: css("--ink-2"), surface: css("--surface"), grid: css("--grid"), axis: css("--axis"),
      seq: d3.scaleSequential(d3.interpolateLab(seq[0], seq[1])).domain([0, 100]).clamp(true),
      div: d3.scaleDiverging(d3.piecewise(d3.interpolateLab, [css("--us"), css("--mid"), css("--china")]))
        .domain([-60, 0, 60]).clamp(true),
    };
  }
  let C = colors();

  const themeBtn = document.getElementById("theme-toggle");
  function storedTheme() { try { return localStorage.getItem("rm-theme"); } catch (e) { return null; } }
  function applyTheme(t) {
    if (t) document.documentElement.setAttribute("data-theme", t);
    themeBtn.textContent = isDark() ? "Light theme" : "Dark theme";
  }
  applyTheme(storedTheme());
  themeBtn.addEventListener("click", () => {
    const next = isDark() ? "light" : "dark";
    try { localStorage.setItem("rm-theme", next); } catch (e) { /* private mode: theme just isn't remembered */ }
    applyTheme(next);
    C = colors();
    renderAll();
  });
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => { applyTheme(storedTheme()); C = colors(); renderAll(); });

  // tooltip
  const tip = document.getElementById("tooltip");
  function showTip(event, build) {
    tip.replaceChildren();
    build(tip);
    tip.hidden = false;
    const pad = 14, w = tip.offsetWidth, h = tip.offsetHeight;
    let x = event.clientX + pad, y = event.clientY + pad;
    if (x + w > window.innerWidth - 8) x = event.clientX - w - pad;
    if (y + h > window.innerHeight - 8) y = event.clientY - h - pad;
    tip.style.left = Math.max(8, x) + "px";
    tip.style.top = Math.max(8, y) + "px";
  }
  const hideTip = () => { tip.hidden = true; };
  function tipTitle(el, text) { const d = document.createElement("div"); d.className = "t-title"; d.textContent = text; el.appendChild(d); }
  function tipRow(el, value, label, color) {
    const row = document.createElement("div"); row.className = "t-row";
    if (color) { const k = document.createElement("span"); k.className = "t-key"; k.style.background = color; row.appendChild(k); }
    const b = document.createElement("b"); b.textContent = value; row.appendChild(b);
    const s = document.createElement("span"); s.textContent = label; row.appendChild(s);
    el.appendChild(row);
  }
  const widthOf = (el) => Math.max(280, el.getBoundingClientRect().width || 600);
  function el(tag, attrs = {}, text) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
    if (text != null) e.textContent = text;
    return e;
  }

  // ---------- KPIs ----------
  function renderKpis() {
    const box = document.getElementById("kpis");
    box.replaceChildren();
    const share = findings.share_closer_to_china["2024"];
    const ranked = Object.keys(index).filter((c) => val(c, DEFAULT_YEAR, "score") != null)
      .sort((a, b) => val(b, DEFAULT_YEAR, "score") - val(a, DEFAULT_YEAR, "score"));
    let best = null;
    for (const c of Object.keys(index)) {
      const a = val(c, 2000, "relative_trend"), b = val(c, 2024, "relative_trend");
      if (a != null && b != null && c !== "USA" && (!best || b - a > best.d)) best = { c, d: b - a };
    }
    const tiles = [
      ["Countries closer to China than to the US", d3.format(".0%")(share), "2024, same six indicators for both powers"],
      ["Highest China Influence Index", name(ranked[0]), `${fmt1(val(ranked[0], DEFAULT_YEAR, "score"))} of 100 in ${DEFAULT_YEAR}`],
      ["Biggest shift toward China", name(best.c), `${fmtSigned(best.d)} points, 2000–2024`],
      ["Countries scored", String(ranked.length), `${DEFAULT_YEAR}, 8 dimensions, 9 data sources`],
    ];
    for (const [label, value, ctx] of tiles) {
      const k = el("div", { class: "kpi" });
      k.append(el("div", { class: "label" }, label), el("div", { class: "value" }, value), el("div", { class: "ctx" }, ctx));
      box.appendChild(k);
    }
  }

  // ---------- map ----------
  const mapSvg = d3.select("#map-svg").attr("viewBox", "0 0 960 470");
  const land = topojson.feature(world, world.objects.countries).features.filter((f) => f.id !== "010");
  const projection = d3.geoEqualEarth().fitSize([960, 470], { type: "FeatureCollection", features: land });
  const pathGen = d3.geoPath(projection);
  const featureIso = (f) => (f.id === "156" ? "CHN" : byNum[f.id] || MAP_NAME_FALLBACK[f.properties.name] || null);
  const mapPaths = mapSvg.append("g").selectAll("path").data(land).join("path")
    .attr("class", "country").attr("d", pathGen).attr("tabindex", (f) => (featureIso(f) ? 0 : null))
    .on("pointermove focus", function (event, f) {
      const iso = featureIso(f), y = state.year;
      showTip(event.clientX ? event : { clientX: this.getBoundingClientRect().x, clientY: this.getBoundingClientRect().y }, (t) => {
        tipTitle(t, `${iso ? name(iso) : f.properties.name}, ${y}`);
        if (iso === "CHN") { tipRow(t, "China", "the centre of the circle"); return; }
        if (iso === "USA" && state.metric === "relative") { tipRow(t, "United States", "the other pole of the comparison"); return; }
        if (!iso || val(iso, y, state.metric) == null) { tipRow(t, "No score", ""); return; }
        if (state.metric === "score") {
          tipRow(t, fmt1(val(iso, y, "score")), "China Influence Index");
        } else {
          const rel = val(iso, y, "relative");
          tipRow(t, fmtSigned(rel), rel > 0 ? "closer to China" : "closer to the US");
          tipRow(t, fmt1(val(iso, y, "china_common")), "China", C.china);
          tipRow(t, fmt1(val(iso, y, "us_common")), "US", C.us);
        }
      });
    })
    .on("pointerleave blur", hideTip)
    .on("click keydown", (event, f) => {
      if (event.type === "keydown" && event.key !== "Enter") return;
      const iso = featureIso(f);
      if (iso && index[iso]) { selectCountry(iso); document.getElementById("profile").scrollIntoView(); }
    });

  function renderMap() {
    const y = state.year, m = state.metric;
    mapPaths.attr("fill", (f) => {
      const iso = featureIso(f), v = iso ? val(iso, y, m) : null;
      if (iso === "CHN") return C.ink;
      if (iso === "USA" && m === "relative") return C.us; // the other pole of the comparison
      if (v == null) return C.none;
      return m === "score" ? C.seq(v) : C.div(v);
    });
    document.getElementById("map-title").textContent = m === "score" ? "China Influence Index" : "Closer to China or to the US?";
    document.getElementById("map-sub").textContent = m === "score"
      ? `${y}. 0–100: how closely each country is tied to China across 8 dimensions. China itself is filled solid.`
      : `${y}. China score minus US score on the same six indicators; red leans to China, blue to the US. China and the US are filled solid.`;
    document.getElementById("map-year-out").textContent = y;
    renderMapLegend();
  }
  function renderMapLegend() {
    const box = document.getElementById("map-legend");
    box.replaceChildren();
    const w = 260, h = 10;
    const svg = d3.select(box).append("svg").attr("width", w + 20).attr("height", 34);
    const id = "grad-" + state.metric;
    const grad = svg.append("defs").append("linearGradient").attr("id", id);
    const scale = state.metric === "score" ? C.seq : C.div;
    const dom = state.metric === "score" ? [0, 100] : [-60, 60];
    d3.range(0, 1.01, 0.1).forEach((t) => grad.append("stop").attr("offset", t).attr("stop-color", scale(dom[0] + t * (dom[1] - dom[0]))));
    svg.append("rect").attr("x", 10).attr("y", 2).attr("width", w).attr("height", h).attr("rx", 2).attr("fill", `url(#${id})`);
    const labels = state.metric === "score"
      ? [[0, "0 weak ties"], [w / 2, "50"], [w, "100 strong ties"]]
      : [[0, "← closer to US"], [w / 2, "0"], [w, "closer to China →"]];
    labels.forEach(([x, t], i) => svg.append("text").attr("x", 10 + x).attr("y", 28)
      .attr("text-anchor", i === 0 ? "start" : i === 1 ? "middle" : "end").text(t));
  }
  const mapYear = document.getElementById("map-year");
  mapYear.value = state.year;
  mapYear.addEventListener("input", () => { state.year = +mapYear.value; syncYear(); });
  document.querySelectorAll("#map .seg button").forEach((b) => b.addEventListener("click", () => {
    state.metric = b.dataset.metric;
    document.querySelectorAll("#map .seg button").forEach((x) => x.setAttribute("aria-checked", String(x === b)));
    renderMap(); writeHash();
  }));

  // ---------- ranking ----------
  const rankYear = document.getElementById("rank-year");
  YEARS.slice().reverse().forEach((y) => rankYear.appendChild(el("option", { value: y }, String(y))));
  rankYear.value = state.year;
  rankYear.addEventListener("change", () => { state.year = +rankYear.value; syncYear(); });
  const search = document.getElementById("rank-search");
  search.addEventListener("input", renderRanking);
  const regionSel = document.getElementById("rank-region");
  Array.from(new Set(Object.values(countries).map((c) => c.region).filter(Boolean))).sort()
    .forEach((r) => regionSel.appendChild(el("option", { value: r }, r)));
  regionSel.addEventListener("change", renderRanking);
  document.getElementById("rank-lean").addEventListener("change", renderRanking);
  let sortKey = "score", sortDir = -1;
  const rankCols = [
    ["rank", "#"], ["name", "Country"], ["score", "Index"], ["interval", "Likely rank"], ...DIMS.map((d) => [d, DIM_LABELS[d]]), ["relative", "China vs US"],
  ];
  function renderRanking() {
    const y = state.year, q = search.value.trim().toLowerCase();
    let rows = Object.keys(index).filter((c) => val(c, y, "score") != null).map((c) => ({ iso: c, name: name(c), score: val(c, y, "score") }));
    rows.sort((a, b) => b.score - a.score).forEach((r, i) => { r.rank = i + 1; });
    const iv = y === DEFAULT_YEAR ? findings.rank_intervals_2021 : {};
    rows.forEach((r) => {
      DIMS.forEach((d) => { r[d] = val(r.iso, y, d); });
      r.relative = val(r.iso, y, "relative");
      r.iv = iv[r.iso] || null;
      r.interval = r.iv ? r.iv[0] + r.iv[1] / 1000 : null; // sort by best likely rank
    });
    rows.sort((a, b) => {
      const A = a[sortKey], B = b[sortKey];
      if (A == null) return 1; if (B == null) return -1;
      return (typeof A === "string" ? A.localeCompare(B) : A - B) * (sortKey === "rank" ? -sortDir : sortDir);
    });
    if (q) rows = rows.filter((r) => r.name.toLowerCase().includes(q) || r.iso.toLowerCase() === q);
    const reg = document.getElementById("rank-region").value, lean = document.getElementById("rank-lean").value;
    if (reg) rows = rows.filter((r) => countries[r.iso] && countries[r.iso].region === reg);
    if (lean) rows = rows.filter((r) => r.relative != null && (lean === "china" ? r.relative > 0 : r.relative < 0));

    const table = document.getElementById("rank-table");
    table.replaceChildren();
    const thead = table.createTHead().insertRow();
    for (const [key, label] of rankCols) {
      const th = el("th", { scope: "col", tabindex: 0 }, label);
      if (key === sortKey) th.setAttribute("aria-sort", sortDir < 0 ? "descending" : "ascending");
      const sortBy = () => { sortDir = key === sortKey ? -sortDir : (key === "name" ? 1 : -1); sortKey = key; renderRanking(); };
      th.addEventListener("click", sortBy);
      th.addEventListener("keydown", (e) => { if (e.key === "Enter") sortBy(); });
      thead.appendChild(th);
    }
    const tbody = table.createTBody();
    for (const r of rows) {
      const tr = tbody.insertRow();
      tr.tabIndex = 0;
      tr.addEventListener("click", () => { selectCountry(r.iso); document.getElementById("profile").scrollIntoView(); });
      tr.addEventListener("keydown", (e) => { if (e.key === "Enter") { selectCountry(r.iso); document.getElementById("profile").scrollIntoView(); } });
      tr.insertCell().textContent = r.rank;
      tr.insertCell().textContent = r.name;
      const sc = tr.insertCell();
      const wrap = el("div", { class: "bar-cell" });
      const track = el("span", { class: "track" });
      const bar = el("span", { class: "bar" }); bar.style.width = (0.9 * r.score) + "px";
      track.appendChild(bar);
      wrap.append(el("span", {}, fmt1(r.score)), track);
      sc.appendChild(wrap);
      const ic = tr.insertCell();
      ic.textContent = r.iv ? (r.iv[0] === r.iv[1] ? String(r.iv[0]) : `${r.iv[0]}–${r.iv[1]}`) : "–";
      if (r.iv) ic.title = "Rank in 90% of 1,000 random near-equal weightings";
      for (const d of DIMS) tr.insertCell().textContent = r[d] == null ? "–" : Math.round(r[d]);
      const rc = tr.insertCell();
      if (r.relative == null) rc.textContent = "–";
      else {
        const s = el("span", { class: "lean" });
        const dot = el("i"); dot.style.background = C.div(r.relative);
        s.append(dot, el("span", {}, fmtSigned(r.relative)));
        rc.appendChild(s);
      }
    }
    if (!rows.length) tbody.insertRow().insertCell().textContent = "No country matches.";
  }

  // ---------- country profile ----------
  const profileSel = document.getElementById("profile-country");
  Object.keys(index).filter((c) => YEARS.some((y) => val(c, y, "score") != null))
    .sort((a, b) => name(a).localeCompare(name(b)))
    .forEach((c) => profileSel.appendChild(el("option", { value: c }, name(c))));
  profileSel.value = state.country;
  profileSel.addEventListener("change", () => selectCountry(profileSel.value));
  function selectCountry(iso) { state.country = iso; profileSel.value = iso; renderProfile(); writeHash(); }

  function renderProfile() {
    const iso = state.country, y = state.year;
    document.getElementById("profile-title").textContent = name(iso);
    const s = val(iso, y, "score"), rel = val(iso, y, "relative");
    const parts = [s != null ? `China Influence Index ${fmt1(s)} in ${y}` : `No index score in ${y}`];
    if (rel != null) parts.push(`${fmtSigned(rel)} China vs US (${rel > 0 ? "closer to China" : "closer to the US"})`);
    const fc = findings.forecast.forecast[iso];
    if (fc) parts.push(`2027 forecast ${fmtSigned(fc[1])} (80% range ${fmtSigned(fc[2])} to ${fmtSigned(fc[3])}, trend score)`);
    document.getElementById("profile-sub").textContent = parts.join(" \u00b7 ");
    document.getElementById("dims-caption").textContent = `Dimension scores, ${y} (0–100, percentile-based)`;
    renderDims(iso, y);
    renderWhatIf(iso, y);
    renderLines(iso);
    renderProfileTable(iso);
  }

  // What if: move a dimension and see the index and rank (equal-weight mean of dimensions)
  function renderWhatIf(iso, y) {
    const box = document.getElementById("whatif");
    box.replaceChildren();
    const base = Object.fromEntries(DIMS.map((d) => [d, val(iso, y, d)]));
    const present = DIMS.filter((d) => base[d] != null);
    const others = Object.keys(index).filter((c) => c !== iso && val(c, y, "score") != null).map((c) => val(c, y, "score"));
    if (present.length < 4) { box.appendChild(el("p", { class: "note" }, "Not enough dimensions with data this year.")); return; }
    const out = el("p", { class: "whatif-out" });
    const sliders = {};
    const update = () => {
      const vals = present.map((d) => +sliders[d].value);
      const score = d3.mean(vals);
      const rank = 1 + others.filter((v) => v > score).length;
      const was = val(iso, y, "score"), wasRank = 1 + others.filter((v) => v > was).length;
      out.textContent = `Index ${fmt1(score)} (now ${fmt1(was)}) \u00b7 rank ${rank} of ${others.length + 1} (now ${wasRank})`;
      present.forEach((d) => { sliders[d].nextSibling.textContent = Math.round(sliders[d].value); });
    };
    const grid = el("div", { class: "whatif-grid" });
    for (const d of DIMS) {
      const id = `wi-${d}`;
      const lab = el("label", { for: id }, DIM_LABELS[d]);
      const input = el("input", { type: "range", id, min: 0, max: 100, step: 1, value: base[d] == null ? 0 : Math.round(base[d]) });
      const v = el("output", { for: id }, base[d] == null ? "no data" : String(Math.round(base[d])));
      if (base[d] == null) input.disabled = true;
      else { sliders[d] = input; input.addEventListener("input", update); }
      grid.append(lab, input, v);
    }
    const reset = el("button", { type: "button", class: "ghost" }, "Reset");
    reset.addEventListener("click", () => renderWhatIf(iso, y));
    box.append(grid, out, reset);
    update();
  }

  function renderDims(iso, y) {
    const svgEl = document.getElementById("dims-svg");
    const W = widthOf(svgEl.parentNode), rowH = 30, left = 104, right = 44, top = 8;
    const H = top + DIMS.length * rowH + 22;
    const svg = d3.select(svgEl).attr("viewBox", `0 0 ${W} ${H}`).attr("height", H);
    svg.selectAll("*").remove();
    const x = d3.scaleLinear().domain([0, 100]).range([left, W - right]);
    [0, 50, 100].forEach((t) => {
      svg.append("line").attr("class", "gridline").attr("x1", x(t)).attr("x2", x(t)).attr("y1", top).attr("y2", H - 20);
      svg.append("text").attr("x", x(t)).attr("y", H - 4).attr("text-anchor", "middle").text(t);
    });
    DIMS.forEach((d, i) => {
      const v = val(iso, y, d), cy = top + i * rowH + rowH / 2;
      svg.append("text").attr("x", left - 10).attr("y", cy + 4).attr("text-anchor", "end").attr("class", "ink").text(DIM_LABELS[d]);
      if (v == null) { svg.append("text").attr("x", x(0) + 6).attr("y", cy + 4).text("no data this year"); return; }
      const w = Math.max(0, x(v) - x(0)), h = 14, r = Math.min(4, w / 2);
      svg.append("path").attr("fill", C.china)
        .attr("d", `M${x(0)},${cy - h / 2}h${w - r}a${r},${r} 0 0 1 ${r},${r}v${h - 2 * r}a${r},${r} 0 0 1 ${-r},${r}h${-(w - r)}z`);
      svg.append("text").attr("x", x(v) + 6).attr("y", cy + 4).attr("class", "ink").text(Math.round(v));
      svg.append("rect").attr("x", left).attr("y", cy - rowH / 2).attr("width", W - left - right).attr("height", rowH)
        .attr("fill", "transparent")
        .on("pointermove", (event) => showTip(event, (t) => {
          tipTitle(t, `${DIM_LABELS[d]}, ${y}`);
          tipRow(t, fmt1(v), "of 100");
          const inds = meta.china_spec[d].map((i) => i.description).join("; ");
          const n = document.createElement("div"); n.className = "t-title"; n.style.marginTop = "4px"; n.textContent = inds; t.appendChild(n);
        }))
        .on("pointerleave", hideTip);
    });
  }

  function lineChart(svgEl, { series, xDomain, yDomain, xTicks, yTicks, yFmt, xFmt, title, zeroLine, marker }) {
    const W = widthOf(svgEl.parentNode), H = Math.round(Math.min(300, Math.max(220, W * 0.55)));
    const m = { top: 12, right: 64, bottom: 26, left: 40 };
    const svg = d3.select(svgEl).attr("viewBox", `0 0 ${W} ${H}`).attr("height", H);
    svg.selectAll("*").remove();
    const x = d3.scaleLinear().domain(xDomain).range([m.left, W - m.right]);
    const y = d3.scaleLinear().domain(yDomain).range([H - m.bottom, m.top]).nice();
    y.ticks(yTicks || 5).forEach((t) => {
      svg.append("line").attr("class", t === 0 && zeroLine ? "baseline" : "gridline").attr("x1", m.left).attr("x2", W - m.right).attr("y1", y(t)).attr("y2", y(t));
      svg.append("text").attr("x", m.left - 8).attr("y", y(t) + 4).attr("text-anchor", "end").text(yFmt(t));
    });
    (xTicks || x.ticks(6)).forEach((t) => svg.append("text").attr("x", x(t)).attr("y", H - 6).attr("text-anchor", "middle").text(xFmt(t)));
    if (marker != null) {
      svg.append("line").attr("class", "baseline").attr("x1", x(marker.at)).attr("x2", x(marker.at)).attr("y1", m.top).attr("y2", H - m.bottom);
      svg.append("text").attr("x", x(marker.at) + 4).attr("y", m.top + 10).text(marker.label);
    }
    const line = d3.line().defined((d) => d[1] != null).x((d) => x(d[0])).y((d) => y(d[1]));
    for (const s of series) {
      svg.append("path").attr("fill", "none").attr("stroke", s.color).attr("stroke-width", 2)
        .attr("stroke-linejoin", "round").attr("stroke-linecap", "round").attr("d", line(s.points));
      if (s.dots) svg.append("g").selectAll("circle").data(s.points.filter((p) => p[1] != null)).join("circle")
        .attr("cx", (p) => x(p[0])).attr("cy", (p) => y(p[1])).attr("r", 4).attr("fill", s.color)
        .attr("stroke", C.surface).attr("stroke-width", 2);
      const last = s.points.filter((p) => p[1] != null).at(-1);
      if (last && s.label) {
        svg.append("circle").attr("cx", x(last[0])).attr("cy", y(last[1])).attr("r", 4).attr("fill", s.color).attr("stroke", C.surface).attr("stroke-width", 2);
        svg.append("text").attr("x", x(last[0]) + 8).attr("y", y(last[1]) + 4 + (s.labelDy || 0)).attr("class", "ink").text(s.label);
      }
    }
    // crosshair + tooltip snapping to the nearest x
    const xs = Array.from(new Set(series.flatMap((s) => s.points.map((p) => p[0])))).sort((a, b) => a - b);
    const cross = svg.append("line").attr("class", "crosshair").attr("y1", m.top).attr("y2", H - m.bottom).style("display", "none");
    svg.append("rect").attr("x", m.left).attr("y", m.top).attr("width", W - m.left - m.right).attr("height", H - m.top - m.bottom)
      .attr("fill", "transparent")
      .on("pointermove", (event) => {
        const [px] = d3.pointer(event);
        const xv = xs.reduce((a, b) => (Math.abs(x(b) - px) < Math.abs(x(a) - px) ? b : a));
        cross.style("display", null).attr("x1", x(xv)).attr("x2", x(xv));
        showTip(event, (t) => {
          tipTitle(t, title(xv));
          for (const s of series) {
            const p = s.points.find((q) => q[0] === xv);
            tipRow(t, p && p[1] != null ? yFmt(p[1], true) : "no data", s.name + (p && p[2] != null ? ` (${p[2]})` : ""), s.color);
          }
        });
      })
      .on("pointerleave", () => { cross.style("display", "none"); hideTip(); });
  }

  function renderLines(iso) {
    const cn = YEARS.map((y) => [y, val(iso, y, "china_common")]);
    const us = YEARS.map((y) => [y, val(iso, y, "us_common")]);
    const lc = cn.filter((p) => p[1] != null).at(-1), lu = us.filter((p) => p[1] != null).at(-1);
    const close = lc && lu && Math.abs(lc[1] - lu[1]) < 8;
    const up = lc && lu && lc[1] >= lu[1];
    const legend = document.getElementById("lines-legend");
    legend.replaceChildren();
    for (const [label, color] of [["China", C.china], ["United States", C.us]]) {
      const k = el("span", { class: "key" });
      const sw = el("span", { class: "swatch-line" }); sw.style.background = color;
      k.append(sw, el("span", {}, label));
      legend.appendChild(k);
    }
    lineChart(document.getElementById("lines-svg"), {
      series: [
        { name: "China", color: C.china, points: cn, label: "China", labelDy: close ? (up ? -7 : 7) : 0 },
        { name: "United States", color: C.us, points: us, label: "US", labelDy: close ? (up ? 7 : -7) : 0 },
      ],
      xDomain: [2000, 2024], yDomain: [0, 100], xTicks: [2000, 2006, 2012, 2018, 2024],
      yFmt: (v) => fmt1(v).replace(/\.0$/, ""), xFmt: String, title: (y) => String(y),
    });
  }

  function renderProfileTable(iso) {
    const table = document.getElementById("profile-table");
    table.replaceChildren();
    const cols = ["year", "score", ...DIMS, "china_common", "us_common", "relative"];
    const labels = { year: "Year", score: "Index", china_common: "China (like for like)", us_common: "US (like for like)", relative: "China vs US", ...DIM_LABELS };
    const h = table.createTHead().insertRow();
    cols.forEach((c) => h.appendChild(el("th", { scope: "col" }, labels[c])));
    const b = table.createTBody();
    YEARS.slice().reverse().forEach((y) => {
      if (!index[iso] || !index[iso][y]) return;
      const tr = b.insertRow();
      cols.forEach((c) => {
        const v = c === "year" ? y : val(iso, y, c);
        tr.insertCell().textContent = v == null ? "–" : c === "year" ? v : c === "relative" ? fmtSigned(v) : fmt1(v);
      });
    });
  }

  // ---------- network ----------
  const netYear = document.getElementById("net-year");
  netYear.value = state.netYear;
  netYear.addEventListener("input", () => { state.netYear = +netYear.value; renderNetwork(); });
  function renderNetwork() {
    const y = state.netYear;
    document.getElementById("net-year-out").textContent = y;
    const N = network[y] || { links: [], pos: {} };
    const nodes = Object.entries(N.pos).map(([id, [px, py]]) => ({ id, x: px, y: py }));
    const byId = Object.fromEntries(nodes.map((n) => [n.id, n]));
    const links = N.links.filter(([a, b]) => byId[a] && byId[b]).map(([a, b, w]) => ({ source: byId[a], target: byId[b], w }));
    const pad = 24, W = 960, H = Math.round(W * 0.6);
    const sx = d3.scaleLinear().domain([0, 1]).range([pad, W - pad]);
    const sy = d3.scaleLinear().domain([0, 1]).range([pad, H - pad]);
    const svg = d3.select("#net-svg").attr("viewBox", `0 0 ${W} ${H}`);
    svg.selectAll("*").remove();
    svg.append("g").attr("stroke", C.grid).attr("stroke-width", 1).selectAll("line").data(links).join("line")
      .attr("x1", (d) => sx(d.source.x)).attr("y1", (d) => sy(d.source.y)).attr("x2", (d) => sx(d.target.x)).attr("y2", (d) => sy(d.target.y));
    const fill = (id) => {
      if (id === "CHN") return C.china;
      if (id === "USA") return C.us;
      const r = val(id, y, "relative");
      return r == null ? C.none : C.div(r);
    };
    const g = svg.append("g").selectAll("g").data(nodes).join("g").attr("transform", (d) => `translate(${sx(d.x)},${sy(d.y)})`);
    g.append("circle").attr("r", (d) => (d.id === "CHN" || d.id === "USA" ? 9 : 5)).attr("fill", (d) => fill(d.id))
      .attr("stroke", C.surface).attr("stroke-width", 2);
    g.filter((d) => d.id === "CHN" || d.id === "USA").append("text").attr("class", "ink").attr("x", 12).attr("y", 4)
      .style("font-weight", 600).text((d) => (d.id === "CHN" ? "China" : "United States"));
    g.append("circle").attr("r", 12).attr("fill", "transparent").attr("tabindex", 0)
      .on("pointermove focus", function (event, d) {
        const r = val(d.id, y, "relative");
        const partners = links.filter((l) => l.source.id === d.id || l.target.id === d.id)
          .map((l) => (l.source.id === d.id ? l.target.id : l.source.id));
        const ev = event.clientX ? event : { clientX: this.getBoundingClientRect().x, clientY: this.getBoundingClientRect().y };
        showTip(ev, (t) => {
          tipTitle(t, `${name(d.id)}, ${y}`);
          if (r != null) tipRow(t, fmtSigned(r), r > 0 ? "closer to China" : "closer to the US");
          const n = document.createElement("div"); n.className = "t-title"; n.style.marginTop = "4px";
          n.textContent = "Votes most like: " + partners.slice(0, 6).map(name).join(", ");
          t.appendChild(n);
          const b = (findings.blocs[y] || {})[d.id];
          if (b && d.id !== "CHN" && d.id !== "USA") {
            const m = document.createElement("div"); m.className = "t-title";
            m.textContent = b[0] >= 0.5 ? `In China's voting bloc (${Math.round(b[0] * 100)}% of runs)`
              : b[1] >= 0.5 ? `In the US voting bloc (${Math.round(b[1] * 100)}% of runs)` : "In neither power's voting bloc";
            t.appendChild(m);
          }
        });
      })
      .on("pointerleave blur", hideTip)
      .on("click", (event, d) => { if (index[d.id]) { selectCountry(d.id); document.getElementById("profile").scrollIntoView(); } });

    const legend = document.getElementById("net-legend");
    legend.replaceChildren();
    const key = (label, color) => { const k = el("span", { class: "key" }); const s = el("span", { class: "swatch-dot" }); s.style.background = color; k.append(s, el("span", {}, label)); legend.appendChild(k); };
    key("Closer to the US", C.div(-40)); key("Even", C.div(0)); key("Closer to China", C.div(40)); key("No score", C.none);
    const L = findings.links;
    const next = document.getElementById("net-next");
    next.textContent = `Likeliest new close voting partners after 2024 (link prediction, AUC ${L.scores["model (all signals)"].auc.toFixed(2)}): ` +
      `China \u2014 ${L.china_next.slice(0, 5).map((x) => name(x[0])).join(", ")}; ` +
      `US \u2014 ${L.us_next.slice(0, 5).map((x) => name(x[0])).join(", ")}.`;
  }

  // ---------- findings ----------
  function renderLoansVotes() {
    const box = document.getElementById("lv-table");
    box.replaceChildren();
    const lines = findings.loans_votes_md.split("\n").filter((l) => l.startsWith("|") && !/^\|\s*-/.test(l));
    if (!lines.length) return;
    const table = el("table", { class: "data compact" });
    const cells = (l) => l.split("|").slice(1, -1).map((c) => c.trim());
    const keep = [0, 1, 3]; // outcome, estimate, p-value
    const h = table.createTHead().insertRow();
    ["Outcome", "Effect", "p-value"].forEach((t) => h.appendChild(el("th", { scope: "col" }, t)));
    const b = table.createTBody();
    lines.slice(1).forEach((l) => { const c = cells(l); const tr = b.insertRow(); keep.forEach((i) => { tr.insertCell().textContent = c[i]; }); });
    const wrap = el("div", { class: "table-scroll" }); wrap.appendChild(table);
    box.appendChild(wrap);
    const iv = findings.iv, f4 = (v) => (v > 0 ? "+" : "") + v.toFixed(3);
    const note = el("p", { class: "note" },
      `Causal test (instrument: China's foreign-exchange reserves \u00d7 how often a country borrows, first-stage F = ${iv.first_stage_f}): ` +
      `effect on agreement with China ${f4(iv.votes_china.b)} (95% CI ${f4(iv.votes_china.lo)} to ${f4(iv.votes_china.hi)}); ` +
      `with a separate trend for frequent borrowers ${f4(iv.votes_china_trend.b)} (${f4(iv.votes_china_trend.lo)} to ${f4(iv.votes_china_trend.hi)}). ` +
      "Neither shows lending raising agreement with China.");
    note.style.marginTop = "10px";
    box.appendChild(note);
  }

  // Taiwan switches: synthetic-control gaps (analysis/08_synthetic_control.py)
  const SC = findings.synth;
  const twOrder = ["projects_3y", "finance_pct_gdp_3y", "imports_from_china_share", "china_vote_agree"];
  const twShort = { projects_3y: "Chinese projects", finance_pct_gdp_3y: "Chinese finance", imports_from_china_share: "Imports", china_vote_agree: "UN votes" };
  let twSel = "projects_3y";
  const twToggle = document.getElementById("tw-toggle");
  twOrder.forEach((o) => {
    const b = el("button", { type: "button", role: "radio", "aria-checked": String(o === twSel) }, twShort[o]);
    b.addEventListener("click", () => { twSel = o; twToggle.querySelectorAll("button").forEach((x) => x.setAttribute("aria-checked", String(x === b))); renderTaiwan(); });
    twToggle.appendChild(b);
  });
  function renderTaiwan() {
    const s = SC[twSel];
    const unit = s.unit ? " " + s.unit : "";
    const dp = twSel === "china_vote_agree" ? 3 : twSel === "projects_3y" ? 0 : 1;
    const f = (v) => (v > 0 ? "+" : "") + d3.format(`.${dp}f`)(v);
    const pts = s.k.map((k, i) => [k, s.gap[i]]);
    const vals = pts.map((p) => p[1]);
    const lo = Math.min(0, d3.min(vals)), hi = Math.max(0, d3.max(vals));
    const pad = (hi - lo) * 0.1 || 0.01;
    const sig = s.p < 0.05 ? "a clear effect" : "not distinguishable from chance";
    document.getElementById("tw-sub").textContent =
      `Gap between ${s.n} switching countries and synthetic look-alikes built from countries that always recognized Beijing. ` +
      `${s.label}: average ${f(s.effect)}${unit} after the switch (placebo p ${s.p < 0.001 ? "< 0.001" : "= " + s.p.toFixed(3)}, ${sig}; ` +
      `median switcher ${f(s.median)}${unit}).` +
      (twSel === "projects_3y" || twSel === "finance_pct_gdp_3y" ? " AidData ends in 2021, so the last years after a switch cover only the earlier switchers." : "");
    lineChart(document.getElementById("tw-svg"), {
      series: [{ name: "Switchers minus look-alikes", color: C.china, points: pts, dots: true }],
      xDomain: [-6, 5], yDomain: [lo - pad, hi + pad],
      xTicks: widthOf(document.getElementById("tw-svg").parentNode) < 480 ? [-6, -3, 0, 3] : d3.range(-6, 6),
      yFmt: (v, full) => f(v) + (full ? unit : ""), xFmt: (k) => (k === 0 ? "switch" : k > 0 ? `+${k}` : String(k)),
      title: (k) => (k === 0 ? "Switch year" : `${Math.abs(k)} year${Math.abs(k) > 1 ? "s" : ""} ${k < 0 ? "before" : "after"}`),
      zeroLine: true,
    });
  }

  function renderBlocs() {
    const N = findings.network;
    const list = (ids) => ids.filter((c) => c !== "CHN").map(name).join(", ");
    const p = document.getElementById("bloc-text");
    p.replaceChildren();
    const add = (label, text) => { const d = el("p"); d.append(el("b", {}, label + " "), el("span", {}, text)); p.appendChild(d); };
    const b16 = N.between_blocs["2016"], b24 = N.between_blocs["2024"];
    add(`In China's bloc, 2024 (${N.china_bloc["2024"].length - 1} countries):`, list(N.china_bloc["2024"]) + ".");
    add("Most consistently with China, 2000–2024:", list(N.most_consistent) + ".");
    add("Joined since the 2000s:", list(N.joined) + ". Left: " + list(N.left) + ".");
    add("Polarization:", `the two blocs agreed on ${Math.round(b16 * 100)}% of votes in 2016 and ${Math.round(b24 * 100)}% in 2024. Since 2020 Europe and Japan vote with the US bloc in every run; before, they often formed their own.`);
  }

  function renderRegions() {
    const regs = Object.entries(findings.by_region).map(([r, ys]) => ({ r, a: ys["2000"], b: ys["2024"] }))
      .filter((d) => d.a != null && d.b != null).sort((p, q) => q.b - p.b);
    const legend = document.getElementById("reg-legend");
    legend.replaceChildren();
    for (const [label, filled] of [["2000", false], ["2024", true]]) {
      const k = el("span", { class: "key" });
      const s = el("span", { class: "swatch-dot" });
      s.style.background = filled ? C.ink : "transparent"; s.style.border = `2px solid ${filled ? C.ink : C.ink2}`;
      k.append(s, el("span", {}, label)); legend.appendChild(k);
    }
    const svgEl = document.getElementById("reg-svg");
    const W = widthOf(svgEl.parentNode), narrow = W < 560;
    const left = narrow ? 8 : 300, rowH = narrow ? 44 : 30, top = 6, H = top + regs.length * rowH + 30;
    const svg = d3.select(svgEl).attr("viewBox", `0 0 ${W} ${H}`).attr("height", H);
    svg.selectAll("*").remove();
    const x = d3.scaleLinear().domain([-50, 50]).range([left + 10, W - 16]);
    [-40, -20, 0, 20, 40].forEach((t) => {
      svg.append("line").attr("class", t === 0 ? "baseline" : "gridline").attr("x1", x(t)).attr("x2", x(t)).attr("y1", top).attr("y2", H - 28);
      svg.append("text").attr("x", x(t)).attr("y", H - 14).attr("text-anchor", "middle").text(t > 0 ? `+${t}` : t);
    });
    svg.append("text").attr("x", x(-50)).attr("y", H - 1).text("← closer to US");
    svg.append("text").attr("x", x(50)).attr("y", H - 1).attr("text-anchor", "end").text("closer to China →");
    regs.forEach((d, i) => {
      const cy = top + i * rowH + (narrow ? 30 : rowH / 2);
      svg.append("text").attr("class", "ink").attr("x", narrow ? x(-50) : left - 8).attr("y", narrow ? cy - 14 : cy + 4)
        .attr("text-anchor", narrow ? "start" : "end").text(d.r);
      svg.append("line").attr("stroke", C.axis).attr("stroke-width", 2).attr("x1", x(d.a)).attr("x2", x(d.b)).attr("y1", cy).attr("y2", cy);
      svg.append("circle").attr("cx", x(d.a)).attr("cy", cy).attr("r", 4).attr("fill", C.surface).attr("stroke", C.ink2).attr("stroke-width", 2);
      svg.append("circle").attr("cx", x(d.b)).attr("cy", cy).attr("r", 5).attr("fill", C.ink).attr("stroke", C.surface).attr("stroke-width", 2);
      svg.append("rect").attr("x", 0).attr("y", cy - rowH / 2).attr("width", W).attr("height", rowH).attr("fill", "transparent")
        .on("pointermove", (event) => showTip(event, (t) => { tipTitle(t, d.r); tipRow(t, fmtSigned(d.a), "in 2000"); tipRow(t, fmtSigned(d.b), "in 2024"); }))
        .on("pointerleave", hideTip);
    });
  }

  // ---------- method ----------
  function renderMethod() {
    const ul = document.getElementById("dim-list");
    ul.replaceChildren();
    for (const d of DIMS) {
      const li = el("li");
      li.append(el("b", {}, DIM_LABELS[d] + ": "), el("span", { class: "desc" }, meta.china_spec[d].map((i) => i.description).join("; ")));
      ul.appendChild(li);
    }
    document.getElementById("generated").textContent = `Data exported ${meta.generated}.`;
    const V = findings.validation;
    const vp = document.getElementById("validation-text");
    vp.replaceChildren(el("b", {}, "Validation. "), el("span", {},
      `Against the Pardee Center's independent FBIC index of China's influence, the ranking's rank correlation is ` +
      `${V.fbic_level["2024"].toFixed(2)} in 2024 (${V.fbic_relative["2024"].toFixed(2)} for China versus the US); the two agree ` +
      `more on who is close to China than on who moved (${V.fbic_change.toFixed(2)} for 2010\u20132021 changes). ` +
      `A high 2015 score, leaving memberships out, picked out later SCO and BRICS joiners (AUC ${V.accession_auc.toFixed(2)}). ` +
      "Case studies (CPEC, Kenya's railway loan, Hambantota) register in the data; two flaws they exposed were fixed."));
  }

  // ---------- flows globe ----------
  const FLOW_UNITS = { trade: "usd", investment: "usd", loans: "usd", arms: "tiv" };
  const FLOW_WORDS = { trade: "Trade (exports + imports)", investment: "FDI stock", loans: "Loan commitments", arms: "Arms deliveries" };
  const ORIGIN = { CHN: [104.2, 35.9], USA: [-98.6, 39.8] };
  const fmtUsd = (v) => (v >= 1e9 ? `$${d3.format(".1f")(v / 1e9)}B` : `$${d3.format(".0f")(v / 1e6)}M`);
  const fmtFlow = (v, layer) => (FLOW_UNITS[layer] === "usd" ? fmtUsd(v) : `${d3.format(",.0f")(v)} TIV`);
  const centroid = {};
  for (const f of land) { const iso = featureIso(f); if (iso) centroid[iso] = d3.geoCentroid(f); }
  const flowState = { power: "CHN", layer: "loans", year: 2021, rotate: [-60, -20] };
  const globeSvg = d3.select("#globe-svg").attr("viewBox", "0 0 600 600");
  const globeProj = d3.geoOrthographic().scale(285).translate([300, 300]).clipAngle(90).precision(0.5);
  const globePath = d3.geoPath(globeProj);
  globeSvg.call(d3.drag().on("drag", (event) => {
    const k = 75 / globeProj.scale();
    flowState.rotate = [flowState.rotate[0] + event.dx * k * 2, Math.max(-80, Math.min(80, flowState.rotate[1] - event.dy * k * 2))];
    drawGlobe();
  }));
  function flowData() {
    const byPower = (flows[flowState.layer] || {})[flowState.power] || {};
    return (byPower[flowState.year] || []).filter(([iso]) => centroid[iso]);
  }
  function drawGlobe() {
    hideTip(); // arcs are redrawn, so the one under the pointer cannot hide its own tooltip
    globeProj.rotate(flowState.rotate);
    globeSvg.selectAll("*").remove();
    const color = flowState.power === "CHN" ? C.china : C.us;
    globeSvg.append("path").datum({ type: "Sphere" }).attr("d", globePath).attr("fill", C.surface).attr("stroke", C.axis);
    globeSvg.append("path").datum(d3.geoGraticule10()).attr("d", globePath).attr("fill", "none").attr("stroke", C.grid).attr("stroke-width", 0.5);
    globeSvg.append("g").selectAll("path").data(land).join("path").attr("d", globePath)
      .attr("fill", (f) => (featureIso(f) === flowState.power ? color : C.none)).attr("stroke", C.surface).attr("stroke-width", 0.4);
    const data = flowData();
    if (!data.length) return;
    const w = d3.scaleSqrt().domain([0, d3.max(data, (d) => d[1])]).range([0.6, 7]);
    const arcs = globeSvg.append("g").attr("fill", "none").attr("stroke-linecap", "round");
    for (const [iso, v] of data.slice().reverse()) {
      const line = { type: "LineString", coordinates: [ORIGIN[flowState.power], centroid[iso]] };
      const show = (event) => showTip(event, (t) => { tipTitle(t, `${name(iso)}, ${flowState.year}`); tipRow(t, fmtFlow(v, flowState.layer), FLOW_WORDS[flowState.layer], color); });
      arcs.append("path").attr("d", globePath(line)).attr("stroke", color).attr("stroke-opacity", 0.75).attr("stroke-width", w(v));
      arcs.append("path").attr("d", globePath(line)).attr("stroke", "transparent").attr("stroke-width", Math.max(10, w(v) + 6))
        .on("pointermove", show).on("pointerleave", hideTip);
    }
  }
  function renderFlows() {
    const data = flowData();
    const who = flowState.power === "CHN" ? "China" : "the United States";
    document.getElementById("flows-title").textContent = `Flows from ${who}`;
    document.getElementById("flow-year-out").textContent = flowState.year;
    const total = d3.sum(data, (d) => d[1]);
    document.getElementById("flows-sub").textContent = data.length
      ? `${FLOW_WORDS[flowState.layer]}, ${flowState.year}: ${data.length} largest destinations, ${fmtFlow(total, flowState.layer)} together. Top: ${data.slice(0, 3).map((d) => name(d[0])).join(", ")}.`
      : `No ${FLOW_WORDS[flowState.layer].toLowerCase()} data for ${who} in ${flowState.year}${flowState.layer === "loans" ? " (Chinese loans only, 2000\u20132021)" : ""}.`;
    drawGlobe();
    const table = document.getElementById("flow-table");
    table.replaceChildren();
    const h = table.createTHead().insertRow();
    ["#", "Country", FLOW_WORDS[flowState.layer]].forEach((t) => h.appendChild(el("th", { scope: "col" }, t)));
    const b = table.createTBody();
    data.forEach(([iso, v], i) => { const tr = b.insertRow(); tr.insertCell().textContent = i + 1; tr.insertCell().textContent = name(iso); tr.insertCell().textContent = fmtFlow(v, flowState.layer); });
  }
  const flowYear = document.getElementById("flow-year");
  flowYear.value = flowState.year;
  flowYear.addEventListener("input", () => { flowState.year = +flowYear.value; renderFlows(); });
  document.getElementById("flow-layer").addEventListener("change", (e) => { flowState.layer = e.target.value; renderFlows(); });
  document.querySelectorAll("#flow-power button").forEach((btn) => btn.addEventListener("click", () => {
    flowState.power = btn.dataset.power;
    flowState.rotate = flowState.power === "CHN" ? [-60, -20] : [80, -30];
    document.querySelectorAll("#flow-power button").forEach((x) => x.setAttribute("aria-checked", String(x === btn)));
    renderFlows();
  }));

  // ---------- bloc tracker (alluvial) ----------
  function renderAlluvial() {
    const B = findings.bloc_flows, cats = ["china", "neither", "us"];
    const label = { china: "China's bloc", neither: "Neither", us: "US bloc" };
    const col = { china: C.china, neither: C.axis, us: C.us };
    const legend = document.getElementById("alluvial-legend");
    legend.replaceChildren();
    cats.forEach((c) => { const k = el("span", { class: "key" }); const sw = el("span", { class: "swatch-dot" }); sw.style.background = col[c]; k.append(sw, el("span", {}, label[c])); legend.appendChild(k); });
    const svgEl = document.getElementById("alluvial-svg");
    const W = widthOf(svgEl.parentNode), narrow = W < 560, H = 380, top = 24, bottom = 28, nodeW = 14, gap = 10;
    const side = narrow ? 34 : 120;
    const svg = d3.select(svgEl).attr("viewBox", `0 0 ${W} ${H}`).attr("height", H);
    svg.selectAll("*").remove();
    const years = B.snapshots;
    const x = d3.scalePoint().domain(years).range([nodeW / 2 + side, W - nodeW / 2 - side]);
    const maxTotal = d3.max(years, (y) => d3.sum(cats, (c) => B.counts[y][c] || 0));
    const k = (H - top - bottom - gap * 2) / maxTotal;
    const nodes = {};
    years.forEach((y) => {
      let y0 = top;
      cats.forEach((c) => { const n = B.counts[y][c] || 0; nodes[`${y}-${c}`] = { y0, y1: y0 + n * k, out: y0, in: y0 }; y0 += n * k + gap; });
    });
    // ribbons, largest first so small ones stay on top
    const links = B.links.slice().sort((a, b) => b.countries.length - a.countries.length);
    const ribbons = svg.append("g");
    for (const l of links) {
      const s = nodes[`${l.from_year}-${l.from}`], t = nodes[`${l.to_year}-${l.to}`], h = l.countries.length * k;
      const x0 = x(l.from_year) + nodeW / 2, x1 = x(l.to_year) - nodeW / 2, xm = (x0 + x1) / 2;
      const a0 = s.out, b0 = t.in;
      s.out += h; t.in += h;
      const path = `M${x0},${a0}C${xm},${a0} ${xm},${b0} ${x1},${b0}L${x1},${b0 + h}C${xm},${b0 + h} ${xm},${a0 + h} ${x0},${a0 + h}Z`;
      ribbons.append("path").attr("d", path).attr("fill", col[l.from]).attr("fill-opacity", l.from === l.to ? 0.18 : 0.42)
        .on("pointermove", (event) => showTip(event, (tt) => {
          tipTitle(tt, `${label[l.from]} ${l.from_year} \u2192 ${label[l.to]} ${l.to_year}`);
          tipRow(tt, String(l.countries.length), l.countries.length === 1 ? "country" : "countries");
          if (l.from !== l.to) { const n = document.createElement("div"); n.className = "t-title"; n.style.marginTop = "4px"; n.textContent = l.countries.map(name).join(", "); tt.appendChild(n); }
        }))
        .on("pointerleave", hideTip);
    }
    years.forEach((y) => {
      cats.forEach((c) => {
        const n = nodes[`${y}-${c}`];
        if (n.y1 - n.y0 < 0.5) return;
        svg.append("rect").attr("x", x(y) - nodeW / 2).attr("y", n.y0).attr("width", nodeW).attr("height", n.y1 - n.y0).attr("rx", 2).attr("fill", col[c]);
        const count = B.counts[y][c];
        const lx = y === years[0] ? x(y) - nodeW / 2 - 6 : x(y) + nodeW / 2 + 6;
        svg.append("text").attr("x", lx).attr("y", (n.y0 + n.y1) / 2 + 4).attr("text-anchor", y === years[0] ? "end" : "start")
          .attr("class", "ink").text((y === years[0] || y === years.at(-1)) && !narrow ? `${label[c]} ${count}` : String(count));
      });
      svg.append("text").attr("x", x(y)).attr("y", 14).attr("text-anchor", "middle").attr("class", "ink").style("font-weight", 600).text(y);
    });
  }

  // ---------- wiring ----------
  function syncYear() {
    mapYear.value = state.year; rankYear.value = state.year;
    renderMap(); renderRanking(); renderProfile(); writeHash();
  }
  function renderAll() {
    renderKpis(); renderMap(); renderRanking(); renderProfile();
    if (network) renderNetwork();
    if (flows) renderFlows();
    renderAlluvial();
    renderLoansVotes(); renderTaiwan(); renderBlocs(); renderRegions(); renderMethod();
  }
  document.querySelectorAll("#map .seg button").forEach((x) => x.setAttribute("aria-checked", String(x.dataset.metric === state.metric)));
  renderAll();
  for (const id of ["net-legend", "flows-sub"]) document.getElementById(id).textContent = "Loading\u2026";
  Promise.all([get("data/network.json"), get("data/flows.json")]).then(([n, f]) => {
    network = n; flows = f;
    renderNetwork(); renderFlows();
  });
  window.addEventListener("hashchange", () => {
    const before = JSON.stringify(state);
    const h = new URLSearchParams(location.hash.slice(1));
    const y = +h.get("year"), c = (h.get("country") || "").toUpperCase();
    if (y >= 2000 && y <= 2024) state.year = y;
    if (index[c]) state.country = c;
    if (JSON.stringify(state) !== before) { profileSel.value = state.country; syncYear(); }
  });
  let resizeTimer;
  window.addEventListener("resize", () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => { renderProfile(); renderTaiwan(); renderRegions(); renderAlluvial(); }, 150);
  });
})().catch((err) => {
  const m = document.createElement("p");
  m.className = "wrap note";
  m.textContent = "The dashboard could not load its data: " + err.message;
  document.querySelector("main").prepend(m);
});
