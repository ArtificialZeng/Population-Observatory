#!/usr/bin/env python3
"""Build standalone offline bilingual interactive BirthShare.html and summary CSV.

Pure Python standard library only. Reads strictly from the current directory:
  locations22.csv, fertility22.csv, locations24.csv, fertility24.csv
No parent-directory reads, no network access, no external assets.
"""

import csv
import json
from collections import defaultdict
from pathlib import Path


def load_vintage(loc_path, fert_path, max_year):
    locs = {}
    with open(loc_path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            locs[r["id"]] = r["location"]

    b15 = defaultdict(lambda: [0.0] * (max_year - 1950 + 1))
    btot = defaultdict(lambda: [0.0] * (max_year - 1950 + 1))
    asfr15 = [0.0] * (max_year - 1950 + 1)

    with open(fert_path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            y = int(r["year"])
            if y < 1950 or y > max_year:
                continue
            lid = r["id"]
            if lid not in locs:
                continue
            idx = y - 1950
            b = float(r["Births"])
            btot[lid][idx] += b
            if int(r["age"]) == 15:
                b15[lid][idx] = b
                if lid == "900":
                    asfr15[idx] = float(r["ASFR"])

    years = list(range(1950, max_year + 1))
    regions = {}
    for lid in sorted(locs.keys(), key=lambda x: int(x)):
        if lid not in btot:
            continue
        regions[lid] = {
            "n": locs[lid],
            # Preserve exact single-person precision (UN CSV Births are in thousands)
            "b15": [round(x, 3) for x in b15[lid]],
            "bt": [round(x, 3) for x in btot[lid]],
        }

    return {
        "years": years,
        "asfr15": [round(x, 3) for x in asfr15],
        "regions": regions,
    }


def metrics(vdata, y0, y1, excl_id=None):
    i0 = y0 - 1950
    i1 = y1 - 1950
    w = vdata["regions"]["900"]
    b15_0, bt_0 = w["b15"][i0], w["bt"][i0]
    b15_1, bt_1 = w["b15"][i1], w["bt"][i1]
    if excl_id and excl_id != "900" and excl_id in vdata["regions"]:
        e = vdata["regions"][excl_id]
        b15_0 -= e["b15"][i0]
        bt_0 -= e["bt"][i0]
        b15_1 -= e["b15"][i1]
        bt_1 -= e["bt"][i1]
    sh0 = 100.0 * b15_0 / bt_0
    sh1 = 100.0 * b15_1 / bt_1
    r0 = vdata["asfr15"][i0]
    r1 = vdata["asfr15"][i1]
    return {
        "b15_0": b15_0, "b15_1": b15_1, "db15": b15_1 - b15_0,
        "bt_0": bt_0, "bt_1": bt_1, "dbt": bt_1 - bt_0,
        "sh0": sh0, "sh1": sh1, "dsh": sh1 - sh0,
        "r0": r0, "r1": r1, "dr": r1 - r0,
    }


def write_summary(v24, v22):
    flips = []
    for lid, r in v24["regions"].items():
        if lid == "900":
            continue
        m = metrics(v24, 2018, 2023, lid)
        if m["dsh"] <= 0:
            flips.append((lid, r["n"], m["dsh"]))

    cases = [
        ("WPP2024", v24, 2018, 2023, "NONE"),
        ("WPP2024", v24, 2018, 2023, "156"),
        ("WPP2024", v24, 2015, 2023, "NONE"),
        ("WPP2024", v24, 2015, 2023, "156"),
        ("WPP2024", v24, 2018, 2021, "NONE"),
        ("WPP2024", v24, 2018, 2021, "156"),
        ("WPP2022", v22, 2018, 2021, "NONE"),
        ("WPP2022", v22, 2018, 2021, "156"),
        ("WPP2024", v24, 2022, 2023, "NONE"),
        ("WPP2024", v24, 2022, 2023, "156"),
    ]
    rows = []
    for vname, vd, y0, y1, excl in cases:
        m = metrics(vd, y0, y1, None if excl == "NONE" else excl)
        rows.append({
            "vintage": vname,
            "start_year": y0,
            "end_year": y1,
            "excluded_region": excl,
            "births_15_19_start_k": f"{m['b15_0']:.2f}",
            "births_15_19_end_k": f"{m['b15_1']:.2f}",
            "d_births_15_19_k": f"{m['db15']:.2f}",
            "total_births_start_k": f"{m['bt_0']:.2f}",
            "total_births_end_k": f"{m['bt_1']:.2f}",
            "d_total_births_k": f"{m['dbt']:.2f}",
            "world_asfr_15_19_start": f"{m['r0']:.3f}",
            "world_asfr_15_19_end": f"{m['r1']:.3f}",
            "d_world_asfr_15_19": f"{m['dr']:.3f}",
            "share_15_19_start_pct": f"{m['sh0']:.4f}",
            "share_15_19_end_pct": f"{m['sh1']:.4f}",
            "d_share_15_19_pp": f"{m['dsh']:.4f}",
            "loro_2018_2023_flip_regions": ";".join(f"{x[0]}:{x[1]}" for x in flips) if vname == "WPP2024" and y0 == 2018 and y1 == 2023 and excl == "156" else "",
        })

    with open("birthshare_summary.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return flips


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>BirthShare — Teen Birth Rate Fell, Global Share Rose</title>
<style>
:root{
  --paper:#faf7f2;--card:#ffffff;--ink:#182026;--muted:#5a646e;
  --rule:#ded6c8;--cobalt:#1e40af;--teal:#0f766e;--ochre:#b45309;
  --crimson:#9f1239;--cobalt-soft:#eef3ff;--amber-soft:#fef6e6;
  --crimson-soft:#fff1f3;--teal-soft:#eefaf8;
  --serif:Georgia,"Iowan Old Style","Palatino Linotype","Songti SC","Noto Serif SC",serif;
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"PingFang SC","Microsoft YaHei",sans-serif;
}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.62 var(--sans);-webkit-font-smoothing:antialiased}
.wrap{max-width:1080px;margin:0 auto;padding:28px 20px 64px}
.masthead{border-bottom:2px solid var(--ink);padding-bottom:20px;margin-bottom:22px}
.masthead-top{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:14px}
.kicker{font-size:0.78rem;letter-spacing:.12em;text-transform:uppercase;color:var(--crimson);font-weight:700}
.top-actions{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
button,select{font:inherit;cursor:pointer;border:1px solid var(--rule);background:var(--card);color:var(--ink);border-radius:6px;padding:6px 12px;transition:background .15s,border-color .15s,color .15s}
button:hover,select:hover{border-color:#948a7a}
button:focus-visible,select:focus-visible,[tabindex="0"]:focus-visible{outline:2px solid var(--cobalt);outline-offset:2px}
button.active{background:var(--ink);border-color:var(--ink);color:#fff;font-weight:600}
.masthead h1{font-family:var(--serif);margin:0 0 10px;font-size:clamp(1.75rem,3.6vw,2.65rem);line-height:1.14;letter-spacing:-0.02em;font-weight:700;max-width:860px}
.deck{margin:0;color:var(--muted);font-size:1.04rem;max-width:820px;line-height:1.58}
.lead-metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1px;background:var(--rule);border:1px solid var(--rule);border-radius:8px;overflow:hidden;margin:20px 0 16px}
.lm{background:var(--card);padding:14px 16px}
.lm-k{font-size:0.76rem;color:var(--muted);text-transform:uppercase;letter-spacing:.04em;margin:0 0 4px}
.lm-v{font-family:var(--serif);font-size:1.38rem;font-weight:700;margin:0 0 2px;line-height:1.2}
.lm-v.up{color:var(--crimson)}
.lm-v.down{color:var(--teal)}
.lm-s{font-size:0.82rem;color:var(--muted);margin:0}
.alert-2015{background:var(--amber-soft);border:1px solid #e6c687;border-left:4px solid var(--ochre);border-radius:6px;padding:11px 15px;display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:20px;font-size:0.92rem}
.alert-2015 button{background:var(--ochre);border-color:var(--ochre);color:#fff;font-weight:600;padding:6px 12px;white-space:nowrap}
.alert-2015 button:hover{background:#92400e;border-color:#92400e}
.bench-banner{background:var(--cobalt-soft);border:1px solid #c7d7fe;border-radius:6px;padding:9px 14px;margin-bottom:16px;font-size:0.88rem;color:#1e3a8a;display:none}
.bench-banner.show{display:block}
.controls{background:var(--card);border:1px solid var(--rule);border-radius:8px;padding:14px 16px;display:flex;flex-wrap:wrap;gap:12px 16px;align-items:flex-end;margin-bottom:18px}
.ctrl{display:flex;flex-direction:column;gap:4px;font-size:0.8rem;color:var(--muted);font-weight:600}
.ctrl select{min-width:96px;font-size:0.92rem;color:var(--ink);font-weight:500}
.ctrl.region select{min-width:220px;max-width:300px}
.presets{display:flex;gap:6px;flex-wrap:wrap;margin-left:auto}
.presets button{padding:6px 11px;font-size:0.85rem}
.heroes{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px;margin-bottom:16px}
.hero{background:var(--card);border:1px solid var(--rule);border-radius:8px;padding:18px 20px}
.hero.world{border-top:3px solid var(--cobalt)}
.hero.excl{border-top:3px solid var(--teal)}
.hero-label{font-size:0.78rem;letter-spacing:.04em;color:var(--muted);margin:0 0 6px;font-weight:600}
.hero-val{font-family:var(--serif);font-size:clamp(1.9rem,3.2vw,2.45rem);font-weight:700;line-height:1.1;margin:0 0 6px}
.hero-val.up{color:var(--crimson)}
.hero-val.down{color:var(--teal)}
.hero-meta{font-size:0.9rem;color:var(--muted);margin:0}
.hero-pair{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px;padding-top:10px;border-top:1px dashed var(--rule);font-size:0.82rem}
.pill{display:inline-block;padding:3px 9px;border-radius:4px;font-weight:600}
.pill.cobalt{background:var(--cobalt-soft);color:#1e3a8a}
.pill.teal{background:var(--teal-soft);color:#115e59}
.explain{background:var(--card);border:1px solid var(--rule);border-left:4px solid var(--cobalt);border-radius:6px;padding:14px 18px;margin-bottom:18px;font-size:0.94rem}
.explain p{margin:0 0 6px}
.explain p:last-child{margin:0;color:var(--muted);font-size:0.89rem}
.chart-toolbar{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:10px}
.chart-toolbar-note{font-size:0.84rem;color:var(--muted)}
.zoom-btns{display:flex;gap:6px}
.zoom-btns button{padding:5px 11px;font-size:0.83rem}
.charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px;margin-bottom:20px}
.chart-card{background:var(--card);border:1px solid var(--rule);border-radius:8px;padding:14px 16px 12px}
.chart-card h2{font-family:var(--serif);margin:0 0 4px;font-size:1.06rem}
.chart-sub{margin:0 0 8px;font-size:0.82rem;color:var(--muted)}
svg.chart{width:100%;height:auto;display:block;overflow:visible}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:0.82rem;color:var(--muted);margin-top:8px}
.leg-item{display:flex;align-items:center;gap:6px}
.sw{width:16px;height:3px;border-radius:2px;display:inline-block}
.tooltip{position:fixed;pointer-events:none;background:#182026;color:#fff;padding:7px 11px;border-radius:6px;font-size:0.8rem;line-height:1.45;opacity:0;transition:opacity .12s;z-index:50;max-width:290px}
.table-card{background:var(--card);border:1px solid var(--rule);border-radius:8px;padding:18px;margin-bottom:20px;overflow-x:auto}
.table-card h2{font-family:var(--serif);margin:0 0 10px;font-size:1.1rem}
table{width:100%;border-collapse:collapse;font-size:0.89rem}
th,td{padding:8px 10px;border-bottom:1px solid var(--rule);text-align:right;white-space:nowrap}
th:first-child,td:first-child{text-align:left}
th{color:var(--muted);font-weight:600;font-size:0.8rem;background:#f7f4ee}
.notes{background:var(--card);border:1px solid var(--rule);border-top:3px solid var(--ink);border-radius:8px;padding:16px 20px;margin-bottom:18px;font-size:0.9rem}
.notes h2{font-family:var(--serif);margin:0 0 8px;font-size:1.06rem}
.notes ul{margin:0;padding-left:18px}
.notes li{margin-bottom:6px}
footer{font-size:0.82rem;color:var(--muted);border-top:1px solid var(--rule);padding-top:12px}
footer a{color:var(--cobalt)}
@media (max-width:680px){
  .presets{margin-left:0;width:100%}
  .ctrl.region select{min-width:100%}
  th,td{padding:6px 6px;font-size:0.8rem}
}
summary{cursor:pointer;color:#0f615c;font-weight:700}
#scope-test{border-left:4px solid #0f766e}
#scope-test p{margin:.55rem 0}
@media(max-width:500px){html[lang=zh] h1{font-size:1.55rem;line-height:1.35}}
@media(max-width:680px){.ctrl.region{width:100%;min-width:0}.ctrl.region select{width:100%;max-width:100%}.heroes,.charts{grid-template-columns:minmax(0,1fr)}.hero,.chart-card{min-width:0}.hero-val{font-size:clamp(1.65rem,7.3vw,2.35rem)}.hero-label{overflow-wrap:anywhere}.zoom-btns{flex-wrap:wrap}}
</style>
</head>
<body>
<div class="wrap">
  <header class="masthead">
    <div class="masthead-top">
      <span class="kicker" id="t-kicker"></span>
      <div class="top-actions">
        <button id="btn-v24" type="button" class="active">WPP 2024</button>
        <button id="btn-v22" type="button">WPP 2022</button>
        <button id="btn-lang" type="button">中文</button>
      </div>
    </div>
    <h1 id="t-title"></h1>
    <p class="deck" id="t-sub"></p>

    <div class="lead-metrics" id="lead-metrics"></div>

    <div class="alert-2015">
      <span id="t-alert-2015"></span>
      <button id="btn-alert-2015" type="button"></button>
    </div>
  </header>

  <div class="bench-banner" id="bench-banner"></div>

  <section class="controls" aria-label="Controls">
    <label class="ctrl"><span id="t-lbl-start"></span><select id="sel-start"></select></label>
    <label class="ctrl"><span id="t-lbl-end"></span><select id="sel-end"></select></label>
    <label class="ctrl region"><span id="t-lbl-excl"></span><select id="sel-excl"></select></label>
    <div class="presets">
      <button id="pre-2015-2023" type="button">2015–2023</button>
      <button id="pre-2018-2023" type="button" class="active">2018–2023</button>
      <button id="pre-2018-2021" type="button">2018–2021</button>
    </div>
  </section>

  <section class="heroes">
    <div class="hero world">
      <p class="hero-label" id="h-world-label"></p>
      <p class="hero-val" id="h-world-val"></p>
      <p class="hero-meta" id="h-world-meta"></p>
      <div class="hero-pair" id="h-world-pair"></div>
    </div>
    <div class="hero excl">
      <p class="hero-label" id="h-excl-label"></p>
      <p class="hero-val" id="h-excl-val"></p>
      <p class="hero-meta" id="h-excl-meta"></p>
      <div class="hero-pair" id="h-excl-pair"></div>
    </div>
  </section>

  <div class="explain">
    <p id="t-explain"></p>
    <p id="t-explain-weight"></p>
  </div>

  <div class="chart-toolbar">
    <span class="chart-toolbar-note" id="t-zoom-note"></span>
    <div class="zoom-btns">
      <button id="btn-zoom" type="button" class="active"></button>
      <button id="btn-full" type="button"></button>
    </div>
  </div>

  <section class="charts">
    <div class="chart-card">
      <h2 id="c1-title"></h2>
      <p class="chart-sub" id="c1-sub"></p>
      <svg id="svg-share" class="chart" viewBox="0 0 460 255" role="img" aria-labelledby="c1-title"></svg>
      <div class="legend" id="leg-share"></div>
    </div>
    <div class="chart-card">
      <h2 id="c2-title"></h2>
      <p class="chart-sub" id="c2-sub"></p>
      <svg id="svg-index" class="chart" viewBox="0 0 460 255" role="img" aria-labelledby="c2-title"></svg>
      <div class="legend" id="leg-index"></div>
    </div>
  </section>

  <section class="table-card">
    <h2 id="t-tbl-title"></h2>
    <table>
      <thead id="tbl-head"></thead>
      <tbody id="tbl-body"></tbody>
    </table>
  </section>

  <section class="notes" id="scope-test">
    <h2 id="cert-title"></h2><p id="cert-body"></p>
    <details><summary id="cert-toggle"></summary>
      <p id="cert-info"></p>
      <input id="remove-step" type="range" style="width:100%;accent-color:#0f766e" min="0" max="14" value="14" aria-labelledby="cert-toggle">
      <p id="cert-live" style="font-size:1.12rem;font-weight:700" aria-live="polite"></p>
      <p id="cert-list"></p>
    </details>
  </section>

  <section class="table-card" id="baseline-card">
    <h2 id="t-base-title"></h2>
    <p class="chart-sub" id="t-base-sub"></p>
    <table>
      <thead id="base-head"></thead>
      <tbody id="base-body"></tbody>
    </table>
  </section>

  <section class="notes">
    <h2 id="t-notes-title"></h2>
    <ul id="t-notes-list"></ul>
  </section>

  <footer id="t-footer"></footer>
</div>
<div id="tooltip" class="tooltip" role="status" aria-live="polite"></div>

<script>
const DATA = __EMBED_JSON__;
const LORO_FLIPS_2018_2023 = __LORO_FLIPS__;

const ZH_FALLBACK = {
  "156": "中国",
  "356": "印度",
  "566": "尼日利亚",
  "24": "安哥拉",
  "840": "美国",
  "76": "巴西",
  "360": "印度尼西亚",
  "586": "巴基斯坦",
  "50": "孟加拉国",
  "231": "埃塞俄比亚",
  "180": "刚果（金）",
  "392": "日本",
  "410": "韩国",
  "344": "中国香港",
  "446": "中国澳门",
  "158": "中国台湾省"
};

let ZH_DISPLAY = null;
try {
  if (typeof Intl !== "undefined" && typeof Intl.DisplayNames === "function") {
    ZH_DISPLAY = new Intl.DisplayNames(["zh-Hans"], { type: "region" });
  }
} catch (_) {
  ZH_DISPLAY = null;
}

function regionName(id, enName, lang) {
  if (lang !== "zh") return enName;
  if (ZH_FALLBACK[id]) return ZH_FALLBACK[id];
  const code = String(id).padStart(3, "0");
  if (ZH_DISPLAY) {
    try {
      const n = ZH_DISPLAY.of(code);
      if (n && n !== code && n !== id) return n;
    } catch (_) {}
  }
  return enName;
}

const I18N = {
  en: {
    langBtn: "中文",
    kicker: (v) => v === "v24"
      ? "UN WPP 2024 Modeled Estimates · 1950–2023"
      : "UN WPP 2022 Modeled Estimates · 1950–2021",
    title: "Fewer births to teens, a larger share in selected recent windows",
    sub: "Choosing 2018–2023 is an exploratory window selection on UN WPP 2024 estimates: the global birth rate among women aged 15–19 fell (41.974 to 39.005 per 1,000) and they had 413,513 fewer babies (-3.29%), while total births fell faster (-5.86%), lifting their share of all births (+0.2442 pp).",
    alert2015: "Baseline choice can reverse the direction: starting in 2015 gives -0.1737 pp (2015–2023), and adjacent 5-year pooling (2014–2018 to 2019–2023) gives -0.1619 pp.",
    alert2015Btn: "Compare 2015–2023",
    benchBanner: (v, y0, y1) => `Top benchmark cards use the exploratory WPP 2024 2018–2023 window (share +0.2442 pp, births -413,513 persons). Interactive view below is recomputed for ${v === "v24" ? "WPP 2024" : "WPP 2022"}, ${y0}–${y1}.`,
    lblStart: "Start year",
    lblEnd: "End year",
    lblExcl: "Compare by excluding region",
    worldLbl: "World (900) mothers aged 15–19 share change",
    exclLbl: (n, id) => `World minus ${n} (${id})`,
    rateUnit: "per 1,000 women",
    personsUnit: "persons",
    ppUnit: "pp",
    pctUnit: "%",
    zoomBtn: "Zoom (±2 years)",
    fullBtn: "Full history",
    zoomNote: (y0, y1, z0, z1, isZoom) => isZoom
      ? `Showing zoomed span ${z0}–${z1} (selected ${y0}–${y1} plus 2 years each side).`
      : `Showing full modeled estimate series ${z0}–${z1}.`,
    c1Title: "Share of all births to mothers aged 15–19 (%)",
    c1Sub: "Shaded band marks the selected window. Hover or Tab to read values.",
    c2Title: "Births indexed to start year (start = 100)",
    c2Sub: "When total births drop below the 15–19 line, the 15–19 share rises mathematically.",
    legWorldShare: "World (900) share",
    legExclShare: (n) => `World minus ${n}`,
    legTotIdx: "World all-age births",
    leg15Idx: "World mothers aged 15–19 births",
    tblTitle: "Endpoint comparison table",
    cols: ["Metric", "Start", "End", "Change", "Unit"],
    rows: {
      shW: "World 15–19 share",
      shE: (n) => `Ex-${n} 15–19 share`,
      r15W: "World 15–19 fertility rate",
      b15W: "World 15–19 births",
      btW: "World all-age births",
      b15E: (n) => `Ex-${n} 15–19 births`,
      btE: (n) => `Ex-${n} all-age births`,
      wReg: (n) => `${n} weight in global births`,
      shReg: (n) => `${n} local 15–19 share`
    },
    baseTitle: "Baseline sensitivity: start years, 3-year & 5-year pooling (WPP 2024, 15–19)",
    baseSub: "Exact integer-certificate checks show how baseline and pooling choices change fragility or reverse the direction.",
    baseCols: ["Comparison window", "World change", "Ex-China (156)", "Single-area flippers", "Min removals keeping China (156)"],
    baseRows: [
      ["2018 → 2023 (exploratory baseline)", "+0.2442 pp", "-0.0924 pp", "1: China (156)", "k* = 14 (186-leaf proof; witness -0.0005 pp)"],
      ["2016 → 2023 (start-year check)", "+0.2124 pp", "-0.2596 pp", "1: China (156)", "k* = 8 (128-leaf proof; witness -0.0055 pp)"],
      ["2017 → 2023 (start-year check)", "+0.2924 pp", "-0.1928 pp", "1: China (156)", "k* = 14 (122-leaf proof; witness -0.0044 pp)"],
      ["2015 → 2023 (single-year counterexample)", "-0.1737 pp", "-0.4673 pp", "0 (none reverses decline)", "Already negative globally"],
      ["3-yr pooled: 2016–18 → 2019–21", "+0.0697 pp", "-0.1755 pp", "1: China (156)", "Flipped by removing China alone"],
      ["3-yr pooled: 2017–19 → 2020–22", "+0.1471 pp", "-0.1327 pp", "1: China (156)", "Flipped by removing China alone"],
      ["3-yr pooled: 2018–20 → 2021–23", "+0.1556 pp", "-0.0730 pp", "1: China (156)", "Flipped by removing China alone"],
      ["5-yr pooled: 2014–18 → 2019–23 (counterexample)", "-0.1619 pp", "-0.5101 pp", "0 (none reverses decline)", "Already negative globally"]
    ],
    notesTitle: "Key checks, counterexamples, and limits",
    notes: [
      "Exploratory window & historical rank: 2018–2023 is an exploratory choice. In WPP 2024 (1950–2023), the global 15–19 share hit its trough in 2017 (8.9050%) and ranked 8th-lowest of 74 years in 2023 (9.1974%) — still near historical lows, higher than only 7 prior years (2016–2022) and lower than 66 years.",
      "Counterexamples (2015 start, 5-year pooling, 2022–2023 births): Starting in 2015 reverses the global share change to -0.1737 pp (9.3711% to 9.1974%), and adjacent 5-year pooling (2014–2018 vs 2019–2023) is also negative (-0.1619 pp). Meanwhile, global 15–19 births rose slightly from 12,088,784 persons in 2022 to 12,150,750 persons in 2023 (+61,966 persons).",
      "Baseline & multi-region fragility: Across 237 non-World areas, only removing China (156; global birth weight 10.94% to 6.74%, local 15–19 share 2.10% to 2.20%) flips 2018–2023, 2016–2023, 2017–2023, and all three recent adjacent 3-year pooled comparisons. Keeping China, exact integer certificates prove at least k* = 14 areas must be omitted for 2018–2023 (margin -0.0005 pp) and 2017–2023 (-0.0044 pp), dropping to k* = 8 for 2016–2023 (-0.0055 pp).",
      "Modeled estimates & vintage revisions: WPP 2024 (1950–2023) and WPP 2022 (1950–2021) are modeled demographic estimates, not raw vital registration counts or forecasts. Across 2,556 common windows (1950–2021), WPP 2022 has 82 rate-down/births-down/share-up windows and WPP 2024 has 97 (68 in both), showing revision sensitivity.",
      "NBS communiqué check (12 hybrid scenarios + 2 baselines): localtotals_sensitivity.csv has 14 rows across ages 15–19 and 10–19 — specifically 2 pure WPP 2024 baselines plus 12 hypothetical hybrid scenarios (6 per age group) substituting China's 2018 (15.23M) and/or 2023 (9.02M) National Bureau of Statistics communiqué totals; all keep 2018–2023 upward (+0.2278 to +0.2380 pp for 15–19).",
      "Scope & non-causal interpretation: Main figures isolate mothers aged 15–19 (distinct from 10–19 controls). Areas with zero total births (such as Holy See 336 in most years) have undefined local shares shown as missing (—). All decompositions and region exclusions are arithmetic accounting checks with zero causal meaning."
    ],
    footer: `Sources: <a href="https://population.un.org/wpp/" target="_blank" rel="noopener">UN DESA Population Division, World Population Prospects (2022 &amp; 2024)</a>, <a href="https://unstats.un.org/sdgs/metadata/files/Metadata-03-07-02.pdf" target="_blank" rel="noopener">SDG 3.7.2 Metadata</a>, and National Bureau of Statistics of China communiqués (<a href="https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1900202.html" target="_blank" rel="noopener">2018 release</a>, <a href="https://www.stats.gov.cn/english/PressRelease/202402/t20240228_1947918.html" target="_blank" rel="noopener">2023 communiqué</a>). Fully offline report.`
  },
  zh: {
    langBtn: "English",
    kicker: (v) => v === "v24"
      ? "联合国 WPP 2024 模型估计值 · 1950–2023"
      : "联合国 WPP 2022 模型估计值 · 1950–2021",
    title: "选定近期窗口内，15–19 岁女性生育人数减少但全球占比上升",
    sub: "以 2018 至 2023 年为窗口属于探索性选择：在联合国 WPP 2024 估计下，全球 15–19 岁女性生育率下降（41.974 降至 39.005 每千人），所生婴儿减少 413,513 人（-3.29%），但全球总出生降幅更快（-5.86%），令该组占全部出生份额上升（+0.2442 个百分点）。",
    alert2015: "基线选择会反转方向：改从 2015 年算至 2023 年为 -0.1737 个百分点；相邻五年汇总（2014–2018 对 2019–2023）为 -0.1619 个百分点。",
    alert2015Btn: "点选比较 2015–2023",
    benchBanner: (v, y0, y1) => `上方卡片固定展示探索性基准 WPP 2024 的 2018–2023 年（占比 +0.2442 个百分点，出生减少 413,513 人）。下方交互视图当前为 ${v === "v24" ? "WPP 2024" : "WPP 2022"} 版本 ${y0}–${y1} 年的重算值。`,
    lblStart: "起始年份",
    lblEnd: "结束年份",
    lblExcl: "对比剔除地区",
    worldLbl: "全球（900）母亲15–19岁出生占比变化",
    exclLbl: (n, id) => `全球扣除 ${n}（${id}）`,
    rateUnit: "每千名同龄女性",
    personsUnit: "人",
    ppUnit: "百分点",
    pctUnit: "%",
    zoomBtn: "放大所选（前后各2年）",
    fullBtn: "查看全史",
    zoomNote: (y0, y1, z0, z1, isZoom) => isZoom
      ? `当前放大显示 ${z0}–${z1} 年（所选 ${y0}–${y1} 年前后各留 2 年）。`
      : `当前显示全部估计年份 ${z0}–${z1} 年。`,
    c1Title: "母亲15–19岁占全龄总出生份额（%）",
    c1Sub: "底色标示当前选定区间，支持鼠标悬停与 Tab 键盘聚焦读取数值。",
    c2Title: "出生人数相对起始年指数（起始年 = 100）",
    c2Sub: "当全龄总出生曲线跌破母亲15–19岁出生曲线时，该组占比在算术上必然上升。",
    legWorldShare: "全球（900）占比",
    legExclShare: (n) => `扣除 ${n} 后占比`,
    legTotIdx: "全球全龄总出生指数",
    leg15Idx: "全球母亲15–19岁出生指数",
    tblTitle: "起止年份端点对照表",
    cols: ["指标", "起始年", "结束年", "变化", "单位"],
    rows: {
      shW: "全球母亲15–19岁占比",
      shE: (n) => `扣除 ${n} 后占比`,
      r15W: "全球15–19岁生育率",
      b15W: "全球母亲15–19岁出生数",
      btW: "全球全龄总出生数",
      b15E: (n) => `扣除 ${n} 后15–19岁出生数`,
      btE: (n) => `扣除 ${n} 后全龄总出生数`,
      wReg: (n) => `${n} 占全球总出生权重`,
      shReg: (n) => `${n} 局部15–19岁占比`
    },
    baseTitle: "基线敏感性对照：不同起点、相邻三年与五年汇总（WPP 2024，15–19岁）",
    baseSub: "精确整数证书核验显示，基年与汇总跨度选择会显著改变稳健性乃至反转方向。",
    baseCols: ["比较窗口", "全球变化", "扣除中国（156）", "单删可翻号地区", "保留中国（156）最少需删地区数"],
    baseRows: [
      ["2018 → 2023（探索性基准）", "+0.2442 百分点", "-0.0924 百分点", "仅 1 个：中国（156）", "k* = 14（186 叶完备证明；见证 -0.0005 百分点）"],
      ["2016 → 2023（起点对照）", "+0.2124 百分点", "-0.2596 百分点", "仅 1 个：中国（156）", "k* = 8（128 叶完备证明；见证 -0.0055 百分点）"],
      ["2017 → 2023（起点对照）", "+0.2924 百分点", "-0.1928 百分点", "仅 1 个：中国（156）", "k* = 14（122 叶完备证明；见证 -0.0044 百分点）"],
      ["2015 → 2023（单年反例）", "-0.1737 百分点", "-0.4673 百分点", "0（无单地区可翻正）", "全球本身已下降"],
      ["相邻三年汇总：2016–18 → 2019–21", "+0.0697 百分点", "-0.1755 百分点", "仅 1 个：中国（156）", "单删中国即可翻负"],
      ["相邻三年汇总：2017–19 → 2020–22", "+0.1471 百分点", "-0.1327 百分点", "仅 1 个：中国（156）", "单删中国即可翻负"],
      ["相邻三年汇总：2018–20 → 2021–23", "+0.1556 百分点", "-0.0730 百分点", "仅 1 个：中国（156）", "单删中国即可翻负"],
      ["相邻五年汇总：2014–18 → 2019–23（反例）", "-0.1619 百分点", "-0.5101 百分点", "0（无单地区可翻正）", "全球本身已下降"]
    ],
    notesTitle: "关键核查、反例与口径限制",
    notes: [
      "探索性窗口与历史分位：2018–2023 年属探索性窗口选择。在 WPP 2024（1950–2023 共 74 年）序列中，全球 15–19 岁出生占比最低点在 2017 年（8.9050%），2023 年（9.1974%）仅排历史第 8 低——仅高于 7 个年份（2016–2022），低于其余 66 个年份。",
      "核心反例（2015 起点、相邻五年汇总、2022–2023 人数）：改从 2015 年算至 2023 年，全球占比由 9.3711% 降至 9.1974%（-0.1737 个百分点）；相邻五年汇总（2014–2018 对 2019–2023）亦下降 -0.1619 个百分点。此外，2022 至 2023 年全球 15–19 岁出生人数从 12,088,784 人小幅升至 12,150,750 人（+61,966 人），并非逐年下降。",
      "基线敏感与多地区删集边界：在全部 237 个非全球地区中，仅剔除中国（156；占全球出生权重由 10.94% 降至 6.74%，局部占比 2.10% 至 2.20%）会令 2018–2023、2016–2023、2017–2023 及近三组相邻三年汇总由升转降。保留中国时，精确整数证书证明 2018–2023（余量 -0.0005 百分点）与 2017–2023（-0.0044 百分点）至少需删 k* = 14 地，而 2016–2023 降至 k* = 8 地（-0.0055 百分点）。",
      "模型估计与版本修订：WPP 2024（1950–2023）与 WPP 2022（1950–2021）均为模型化人口估计值，不是原始民事登记或预测。在两版共同 2,556 个窗口（1950–2021）中，率降、人数降而占比升的窗口在 2022 版为 82 个、2024 版为 97 个（共同命中 68 个），体现版本修订敏感性。",
      "统计公报实验口径校正（12 个混合情景 + 2 个基准）：localtotals_sensitivity.csv 在 15–19 与 10–19 两个年龄组共 14 行，实际由 2 个纯 WPP 2024 基准与 12 个国家统计局公报总出生（2018 年 1,523 万、2023 年 902 万）替换混合情景（每组 6 个）组成；15–19 岁组全部混合情景仍为正（+0.2278 至 +0.2380 个百分点）。",
      "指标边界与非因果声明：主指标严格限定母亲 15–19 岁（与 10–19 岁对照区分）。总出生为零的地区（如梵蒂冈 336 的多数年份）当地占比无定义，表中留作缺失（—）。全部地区剔除与权重分解仅为描述性算术核查，无任何因果含义。"
    ],
    footer: `数据来源：<a href="https://population.un.org/wpp/" target="_blank" rel="noopener">UN DESA Population Division, World Population Prospects（2022 与 2024 版）</a>、<a href="https://unstats.un.org/sdgs/metadata/files/Metadata-03-07-02.pdf" target="_blank" rel="noopener">SDG 3.7.2 元数据</a> 及中国国家统计局公报（<a href="https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1900202.html" target="_blank" rel="noopener">2018 年度发布</a>、<a href="https://www.stats.gov.cn/english/PressRelease/202402/t20240228_1947918.html" target="_blank" rel="noopener">2023 统计公报</a>）。本报告完全离线自包含。`
  }
};

let state = {
  lang: (location.hash === "#zh") ? "zh" : "en",
  vintage: "v24",
  start: 2018,
  end: 2023,
  excl: "156",
  zoomed: true
};

const $ = (id) => document.getElementById(id);
const fmtNum = (x, d=2) => Number(x).toLocaleString("en-US", {minimumFractionDigits: d, maximumFractionDigits: d});
const fmtSign = (x, d=2) => (x > 0 ? "+" : "") + fmtNum(x, d);
const fmtPersons = (kVal) => Math.round(kVal * 1000).toLocaleString("en-US");
const fmtPersonsSign = (kVal) => {
  const n = Math.round(kVal * 1000);
  return (n > 0 ? "+" : "") + n.toLocaleString("en-US");
};

function getSeries(vkey, exclId) {
  const vd = DATA[vkey];
  const w = vd.regions["900"];
  const safeId = (exclId && exclId !== "900" && vd.regions[exclId]) ? exclId : "156";
  const e = vd.regions[safeId];
  const n = vd.years.length;
  const shareW = new Array(n);
  const shareE = new Array(n);
  for (let i = 0; i < n; i++) {
    shareW[i] = 100 * w.b15[i] / w.bt[i];
    shareE[i] = 100 * (w.b15[i] - e.b15[i]) / (w.bt[i] - e.bt[i]);
  }
  return { years: vd.years, asfr15: vd.asfr15, b15W: w.b15, btW: w.bt, shareW, shareE, exclId: safeId, exclObj: e };
}

function populateSelects() {
  const vd = DATA[state.vintage];
  const yrs = vd.years;
  const maxY = yrs[yrs.length - 1];
  if (state.end > maxY) state.end = maxY;
  if (state.start >= state.end) state.start = Math.max(1950, state.end - 1);

  $("sel-start").innerHTML = yrs.slice(0, -1).map(y => `<option value="${y}">${y}</option>`).join("");
  $("sel-end").innerHTML = yrs.slice(1).map(y => `<option value="${y}">${y}</option>`).join("");
  $("sel-start").value = String(state.start);
  $("sel-end").value = String(state.end);

  const regKeys = Object.keys(vd.regions).filter(k => k !== "900").sort((a,b) => Number(a) - Number(b));
  let html = "";
  for (const k of regKeys) {
    const label = regionName(k, vd.regions[k].n, state.lang);
    html += `<option value="${k}">${k} — ${label}</option>`;
  }
  $("sel-excl").innerHTML = html;
  if (!vd.regions[state.excl] || state.excl === "900") state.excl = "156";
  $("sel-excl").value = state.excl;
}

function showTip(evt, html) {
  const tip = $("tooltip");
  tip.innerHTML = html;
  tip.style.opacity = "1";
  const x = evt.clientX || (evt.target.getBoundingClientRect().left + 8);
  const y = evt.clientY || (evt.target.getBoundingClientRect().top);
  tip.style.left = Math.min(window.innerWidth - 300, Math.max(8, x + 12)) + "px";
  tip.style.top = Math.max(8, y - 54) + "px";
}
function hideTip() { $("tooltip").style.opacity = "0"; }

function drawLineChart(svgEl, years, seriesList, yLabelFmt, startY, endY, titleText, fullStartIdx, fullEndIdx) {
  const W = 460, H = 255, ml = 50, mr = 16, mt = 14, mb = 30;
  const pw = W - ml - mr, ph = H - mt - mb;
  const visYears = years.slice(fullStartIdx, fullEndIdx + 1);
  const visSeries = seriesList.map(s => ({ ...s, vis: s.data.slice(fullStartIdx, fullEndIdx + 1) }));

  let ymin = Infinity, ymax = -Infinity;
  for (const s of visSeries) {
    for (const v of s.vis) {
      if (v < ymin) ymin = v;
      if (v > ymax) ymax = v;
    }
  }
  const range = Math.max(0.15, ymax - ymin);
  const pad = range * 0.14;
  ymin -= pad;
  ymax += pad;
  if (ymin < 0 && seriesList[0].nonNeg) ymin = 0;

  const denom = Math.max(1, visYears.length - 1);
  const xOf = (i) => ml + (i / denom) * pw;
  const yOf = (v) => mt + ph - ((v - ymin) / (ymax - ymin)) * ph;

  const iStart = Math.max(0, visYears.indexOf(startY));
  const iEnd = Math.max(iStart, visYears.indexOf(endY));
  const sx = xOf(iStart), ex = xOf(iEnd);

  let out = `<title>${titleText}</title>`;
  out += `<rect x="${sx.toFixed(1)}" y="${mt}" width="${Math.max(3, ex - sx).toFixed(1)}" height="${ph}" fill="#dbeafe" opacity="0.58"></rect>`;

  // Grid & Y ticks
  for (let g = 0; g <= 4; g++) {
    const val = ymin + (g / 4) * (ymax - ymin);
    const yy = yOf(val);
    out += `<line x1="${ml}" y1="${yy.toFixed(1)}" x2="${W-mr}" y2="${yy.toFixed(1)}" stroke="#e6dfd3" stroke-width="1"></line>`;
    out += `<text x="${ml-6}" y="${(yy+3.5).toFixed(1)}" text-anchor="end" font-size="10" fill="#5a646e">${yLabelFmt(val)}</text>`;
  }

  // Dynamic non-overlapping X ticks
  const span = visYears.length;
  let step = 1;
  if (span > 55) step = 15;
  else if (span > 35) step = 10;
  else if (span > 18) step = 5;
  else if (span > 10) step = 2;

  const tickIdxs = [];
  for (let i = 0; i < span; i++) {
    const y = visYears[i];
    if (i === 0 || i === span - 1 || y % step === 0) {
      if (tickIdxs.length === 0 || (xOf(i) - xOf(tickIdxs[tickIdxs.length - 1])) >= 34) {
        tickIdxs.push(i);
      } else if (i === span - 1) {
        tickIdxs[tickIdxs.length - 1] = i;
      }
    }
  }
  for (const i of tickIdxs) {
    out += `<text x="${xOf(i).toFixed(1)}" y="${H-9}" text-anchor="middle" font-size="10" fill="#5a646e">${visYears[i]}</text>`;
  }

  // Lines
  for (const s of visSeries) {
    const d = s.vis.map((v, i) => `${i===0?"M":"L"}${xOf(i).toFixed(1)},${yOf(v).toFixed(1)}`).join(" ");
    out += `<path d="${d}" fill="none" stroke="${s.color}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" ${s.dash ? 'stroke-dasharray="5,3"' : ''}></path>`;
  }

  // Interactive focus circles
  const focusIdxs = new Set([iStart, iEnd]);
  if (span <= 20) {
    for (let i = 0; i < span; i++) focusIdxs.add(i);
  } else {
    const i22 = visYears.indexOf(2022);
    if (i22 >= 0) focusIdxs.add(i22);
    for (const i of tickIdxs) focusIdxs.add(i);
  }

  for (const s of visSeries) {
    for (const i of focusIdxs) {
      const y = visYears[i], v = s.vis[i];
      const lbl = `${s.name} ${y}: ${yLabelFmt(v)}`;
      const isEnd = (i === iStart || i === iEnd);
      out += `<circle cx="${xOf(i).toFixed(1)}" cy="${yOf(v).toFixed(1)}" r="${isEnd ? 4.4 : 2.8}" fill="${s.color}" stroke="#fff" stroke-width="1.2" tabindex="0" aria-label="${lbl}" data-tip="${lbl}"></circle>`;
    }
  }

  svgEl.innerHTML = out;
  svgEl.querySelectorAll("circle[data-tip]").forEach(el => {
    const msg = el.getAttribute("data-tip");
    el.addEventListener("mouseenter", (e) => showTip(e, msg));
    el.addEventListener("mousemove", (e) => showTip(e, msg));
    el.addEventListener("mouseleave", hideTip);
    el.addEventListener("focus", (e) => showTip(e, msg));
    el.addEventListener("blur", hideTip);
  });
}

function render() {
  const t = I18N[state.lang];
  document.documentElement.lang = state.lang;
  $("btn-lang").textContent = t.langBtn;
  $("btn-v24").classList.toggle("active", state.vintage === "v24");
  $("btn-v22").classList.toggle("active", state.vintage === "v22");
  $("pre-2015-2023").classList.toggle("active", state.vintage==="v24" && state.start===2015 && state.end===2023);
  $("pre-2018-2023").classList.toggle("active", state.vintage==="v24" && state.start===2018 && state.end===2023);
  $("pre-2018-2021").classList.toggle("active", state.start===2018 && state.end===2021);
  $("btn-zoom").classList.toggle("active", state.zoomed);
  $("btn-full").classList.toggle("active", !state.zoomed);
  $("btn-zoom").textContent = t.zoomBtn;
  $("btn-full").textContent = t.fullBtn;

  $("t-kicker").textContent = t.kicker(state.vintage);
  $("t-title").textContent = t.title;
  $("t-sub").textContent = t.sub;
  $("t-alert-2015").textContent = t.alert2015;
  $("btn-alert-2015").textContent = t.alert2015Btn;
  $("t-lbl-start").textContent = t.lblStart;
  $("t-lbl-end").textContent = t.lblEnd;
  $("t-lbl-excl").textContent = t.lblExcl;

  // Fixed benchmark lead strip (WPP 2024, 2018->2023)
  const B = getSeries("v24", "156");
  const b18 = 2018 - 1950, b23 = 2023 - 1950;
  const br0 = B.asfr15[b18], br1 = B.asfr15[b23];
  const bb0 = B.b15W[b18], bb1 = B.b15W[b23];
  const bs0 = B.shareW[b18], bs1 = B.shareW[b23];
  const cnW18 = 100 * B.exclObj.bt[b18] / B.btW[b18];
  const cnW23 = 100 * B.exclObj.bt[b23] / B.btW[b23];
  const lm = state.lang === "zh" ? [
    ["2018–2023 全球生育率", `${fmtSign(br1 - br0, 3)}`, `${fmtNum(br0,3)} → ${fmtNum(br1,3)} 每千名同龄女性`, "down"],
    ["2018–2023 全球15–19岁出生", `${fmtPersonsSign(bb1 - bb0)} 人`, `${fmtPersons(bb0)} → ${fmtPersons(bb1)} 人`, "down"],
    ["2018–2023 全球出生份额", `${fmtSign(bs1 - bs0, 4)} 百分点`, `${fmtNum(bs0,4)}% → ${fmtNum(bs1,4)}%`, "up"],
    ["中国占全球全部出生的比例", `${fmtNum(cnW18,2)}% → ${fmtNum(cnW23,2)}%`, `中国该年龄组占比从 2.10% 升至 2.20%`, "down"]
  ] : [
    ["2018–2023 World 15–19 rate", `${fmtSign(br1 - br0, 3)}`, `${fmtNum(br0,3)} → ${fmtNum(br1,3)} per 1,000 women`, "down"],
    ["2018–2023 World 15–19 births", `${fmtPersonsSign(bb1 - bb0)}`, `${fmtPersons(bb0)} → ${fmtPersons(bb1)} persons`, "down"],
    ["2018–2023 World 15–19 share", `${fmtSign(bs1 - bs0, 4)} pp`, `${fmtNum(bs0,4)}% → ${fmtNum(bs1,4)}%`, "up"],
    ["China (156) weight of world", `${fmtNum(cnW18,2)}% → ${fmtNum(cnW23,2)}%`, `Local 15–19 share 2.10% → 2.20% (below world)`, "down"]
  ];
  $("lead-metrics").innerHTML = lm.map(x => `<div class="lm"><p class="lm-k">${x[0]}</p><p class="lm-v ${x[3]}">${x[1]}</p><p class="lm-s">${x[2]}</p></div>`).join("");

  const isBenchmark = (state.vintage === "v24" && state.start === 2018 && state.end === 2023);
  const bb = $("bench-banner");
  bb.textContent = t.benchBanner(state.vintage, state.start, state.end);
  bb.classList.toggle("show", !isBenchmark);

  const S = getSeries(state.vintage, state.excl);
  const i0 = state.start - 1950, i1 = state.end - 1950;
  const shW0 = S.shareW[i0], shW1 = S.shareW[i1], dShW = shW1 - shW0;
  const b15W0 = S.b15W[i0], b15W1 = S.b15W[i1], db15W = b15W1 - b15W0;
  const btW0 = S.btW[i0], btW1 = S.btW[i1], dbtW = btW1 - btW0;
  const r0 = S.asfr15[i0], r1 = S.asfr15[i1], dr = r1 - r0;

  const compId = S.exclId;
  const compObj = S.exclObj;
  const compLabel = regionName(compId, compObj.n, state.lang);
  const shE0 = S.shareE[i0], shE1 = S.shareE[i1], dShE = shE1 - shE0;
  const b15E0 = b15W0 - compObj.b15[i0], b15E1 = b15W1 - compObj.b15[i1];
  const btE0 = btW0 - compObj.bt[i0], btE1 = btW1 - compObj.bt[i1];
  const wReg0 = 100 * compObj.bt[i0] / btW0;
  const wReg1 = 100 * compObj.bt[i1] / btW1;
  const shReg0 = compObj.bt[i0] > 0 ? 100 * compObj.b15[i0] / compObj.bt[i0] : 0;
  const shReg1 = compObj.bt[i1] > 0 ? 100 * compObj.b15[i1] / compObj.bt[i1] : 0;

  $("h-world-label").textContent = `${t.worldLbl} (${state.start}→${state.end})`;
  const hwVal = $("h-world-val");
  hwVal.textContent = `${fmtSign(dShW, 4)} ${t.ppUnit}`;
  hwVal.className = "hero-val " + (dShW >= 0 ? "up" : "down");
  $("h-world-meta").textContent = `${fmtNum(shW0, 4)}% → ${fmtNum(shW1, 4)}%`;
  $("h-world-pair").innerHTML = state.lang === "zh"
    ? `<span class="pill cobalt">生育率 ${fmtNum(r0,3)} → ${fmtNum(r1,3)}（${fmtSign(dr,3)} 每千人）</span>` +
      `<span class="pill cobalt">15–19岁出生 ${fmtPersonsSign(db15W)} 人</span>`
    : `<span class="pill cobalt">Rate ${fmtNum(r0,3)} → ${fmtNum(r1,3)} (${fmtSign(dr,3)} per 1,000)</span>` +
      `<span class="pill cobalt">15–19 births ${fmtPersonsSign(db15W)} persons</span>`;

  $("h-excl-label").textContent = `${t.exclLbl(compLabel, compId)} (${state.start}→${state.end})`;
  const heVal = $("h-excl-val");
  heVal.textContent = `${fmtSign(dShE, 4)} ${t.ppUnit}`;
  heVal.className = "hero-val " + (dShE >= 0 ? "up" : "down");
  $("h-excl-meta").textContent = `${fmtNum(shE0, 4)}% → ${fmtNum(shE1, 4)}%`;
  $("h-excl-pair").innerHTML = state.lang === "zh"
    ? `<span class="pill teal">扣除后15–19岁出生 ${fmtPersonsSign(b15E1 - b15E0)} 人</span>` +
      `<span class="pill teal">扣除后全龄总出生 ${fmtPersonsSign(btE1 - btE0)} 人</span>`
    : `<span class="pill teal">Ex-${compLabel} 15–19 ${fmtPersonsSign(b15E1 - b15E0)} persons</span>` +
      `<span class="pill teal">Ex-${compLabel} all-age ${fmtPersonsSign(btE1 - btE0)} persons</span>`;

  const pct15 = 100 * db15W / b15W0;
  const pctTot = 100 * dbtW / btW0;
  $("t-explain").textContent = state.lang === "en"
    ? `From ${state.start} to ${state.end}, births to mothers aged 15–19 changed by ${fmtPersonsSign(db15W)} (${fmtSign(pct15,2)}%) while all-age global births changed by ${fmtPersonsSign(dbtW)} (${fmtSign(pctTot,2)}%). The share rises when the first percentage change exceeds the second.`
    : `${state.start} 至 ${state.end} 年间，全球母亲15–19岁出生数变化 ${fmtPersonsSign(db15W)} 人（${fmtSign(pct15,2)}%），全龄总出生变化 ${fmtPersonsSign(dbtW)} 人（${fmtSign(pctTot,2)}%）。两者的相对变化决定了占比的升降。`;

  const relTextEn = shReg1 < shW1 ? "below" : "above";
  const relTextZh = shReg1 < shW1 ? "低于" : "高于";
  $("t-explain-weight").textContent = state.lang === "en"
    ? `${compLabel} (${compId}) accounted for ${fmtNum(wReg0,2)}% of global total births in ${state.start} and ${fmtNum(wReg1,2)}% in ${state.end}. Its local 15–19 share moved from ${fmtNum(shReg0,2)}% to ${fmtNum(shReg1,2)}% (${relTextEn} the global ${fmtNum(shW1,2)}%).`
    : `${compLabel}（${compId}）出生总数占全球权重在 ${state.start} 年为 ${fmtNum(wReg0,2)}%，在 ${state.end} 年为 ${fmtNum(wReg1,2)}%。其局部15–19岁占比由 ${fmtNum(shReg0,2)}% 变为 ${fmtNum(shReg1,2)}%（${relTextZh}全球 ${fmtNum(shW1,2)}%）。`;

  if (compObj.bt[i0]===0 || compObj.bt[i1]===0) $("t-explain-weight").textContent = state.lang==="zh"
    ? "该地区至少一端的总出生数为零，无法计算当地年龄占比。"
    : "This area has zero births at one or both endpoints. Its local share is undefined.";
  // Zoom indices
  const maxIdx = S.years.length - 1;
  const fullStartIdx = state.zoomed ? Math.max(0, i0 - 2) : 0;
  const fullEndIdx = state.zoomed ? Math.min(maxIdx, i1 + 2) : maxIdx;
  $("t-zoom-note").textContent = t.zoomNote(state.start, state.end, S.years[fullStartIdx], S.years[fullEndIdx], state.zoomed);

  // Chart 1: Share (%)
  $("c1-title").textContent = t.c1Title;
  $("c1-sub").textContent = t.c1Sub;
  const s1Series = [
    { name: t.legWorldShare, data: S.shareW, color: "#1e40af", nonNeg: true },
    { name: t.legExclShare(compLabel), data: S.shareE, color: "#0f766e", dash: true, nonNeg: true }
  ];
  drawLineChart($("svg-share"), S.years, s1Series, v => `${v.toFixed(2)}%`, state.start, state.end, t.c1Title, fullStartIdx, fullEndIdx);
  $("leg-share").innerHTML = s1Series.map(s => `<span class="leg-item"><span class="sw" style="background:${s.color}"></span>${s.name}</span>`).join("");

  // Chart 2: Indexed births (start=100)
  $("c2-title").textContent = t.c2Title;
  $("c2-sub").textContent = t.c2Sub;
  const idxTot = S.btW.map(v => 100 * v / btW0);
  const idx15 = S.b15W.map(v => 100 * v / b15W0);
  const s2Series = [
    { name: t.legTotIdx, data: idxTot, color: "#b45309", nonNeg: true },
    { name: t.leg15Idx, data: idx15, color: "#1e40af", nonNeg: true }
  ];
  drawLineChart($("svg-index"), S.years, s2Series, v => v.toFixed(1), state.start, state.end, t.c2Title, fullStartIdx, fullEndIdx);
  $("leg-index").innerHTML = s2Series.map(s => `<span class="leg-item"><span class="sw" style="background:${s.color}"></span>${s.name}</span>`).join("");

  // Table
  $("t-tbl-title").textContent = t.tblTitle;
  $("tbl-head").innerHTML = `<tr>${t.cols.map(c => `<th>${c}</th>`).join("")}</tr>`;
  const rows = [
    [t.rows.shW, `${fmtNum(shW0,4)}%`, `${fmtNum(shW1,4)}%`, `${fmtSign(dShW,4)} ${t.ppUnit}`, `% / ${t.ppUnit}`],
    [t.rows.shE(compLabel), `${fmtNum(shE0,4)}%`, `${fmtNum(shE1,4)}%`, `${fmtSign(dShE,4)} ${t.ppUnit}`, `% / ${t.ppUnit}`],
    [t.rows.r15W, fmtNum(r0,3), fmtNum(r1,3), fmtSign(dr,3), t.rateUnit],
    [t.rows.b15W, fmtPersons(b15W0), fmtPersons(b15W1), fmtPersonsSign(db15W), t.personsUnit],
    [t.rows.btW, fmtPersons(btW0), fmtPersons(btW1), fmtPersonsSign(dbtW), t.personsUnit],
    [t.rows.b15E(compLabel), fmtPersons(b15E0), fmtPersons(b15E1), fmtPersonsSign(b15E1 - b15E0), t.personsUnit],
    [t.rows.btE(compLabel), fmtPersons(btE0), fmtPersons(btE1), fmtPersonsSign(btE1 - btE0), t.personsUnit],
    [t.rows.wReg(compLabel), `${fmtNum(wReg0,2)}%`, `${fmtNum(wReg1,2)}%`, `${fmtSign(wReg1 - wReg0,2)} ${t.ppUnit}`, `% / ${t.ppUnit}`],
    [t.rows.shReg(compLabel), `${fmtNum(shReg0,2)}%`, `${fmtNum(shReg1,2)}%`, `${fmtSign(shReg1 - shReg0,2)} ${t.ppUnit}`, `% / ${t.ppUnit}`]
  ];
  if(!compObj.bt[i0]) rows[8][1]="—";
  if(!compObj.bt[i1]) rows[8][2]="—";
  if(!compObj.bt[i0] || !compObj.bt[i1]) rows[8][3]="—";
  $("tbl-body").innerHTML = rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join("")}</tr>`).join("");

  $("t-base-title").textContent = t.baseTitle;
  $("t-base-sub").textContent = t.baseSub;
  $("base-head").innerHTML = `<tr>${t.baseCols.map(c => `<th>${c}</th>`).join("")}</tr>`;
  $("base-body").innerHTML = t.baseRows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join("")}</tr>`).join("");

  $("t-notes-title").textContent = t.notesTitle;
  showProof();
  $("t-notes-list").innerHTML = t.notes.map(n => `<li>${n}</li>`).join("");
  $("t-footer").innerHTML = t.footer;
}

function showProof(){
  const cn=state.lang==="zh";
  $("cert-title").textContent = cn?"2018 至 2023 年的对照　一个地区，或至少十四个":"2018–2023 · One area, or at least fourteen";
  $("cert-body").textContent = cn?
    "按 2024 年版估计，逐一扣除 237 个国家和地区，只有扣除中国会让全球占比由升转降。保留中国时，即使同时扣除任意 13 地也做不到。下面有一组 14 地可以做到，变动只有约 −0.0005 个百分点。这个极小差值对估计修订很敏感。":
    "Only China reverses the rise when each of 237 countries and areas is omitted separately. Keeping China, no group of 13 or fewer can do it. This example with 14 just crosses zero, by about 0.0005 percentage points. A revision to the WPP 2024 estimates could change the result.";
  $("cert-toggle").textContent=cn?"拖动查看这 14 个地区依次扣除后的结果":"Explore one example, step by step";
  $("cert-info").textContent=cn?"固定 WPP 2024 和 2018 至 2023 年。每次从两个年份同时扣除当地该组及全部出生人数。证据包中的程序另行核对了所有更小组合。":"Fixed at WPP 2024 and 2018–2023. Each step subtracts births to this age group and all births for that area in both years. The evidence package checks the lower bound separately.";
  const ids=[566,24,834,180,466,508,454,562,384,800,894,120,704,450], keep=ids.slice(0,Number($("remove-step").value)),reg=DATA.v24.regions;
  function pct(y){
    function count(k){return Math.round(reg[900][k][y]*1000)-keep.reduce((s,i)=>s+Math.round(reg[i][k][y]*1000),0)}
    return 100*count("b15")/count("bt");
  }
  const x=pct(68),y=pct(73);
  $("cert-live").textContent=keep.length+" / 14     ·     "+fmtNum(x,6)+"% → "+fmtNum(y,6)+"%     ·     "+fmtSign(y-x,6)+(cn?" 个百分点":" pp");
  $("cert-list").textContent=keep.map(i=>regionName(String(i),reg[i].n,state.lang)).join(cn?"、":", ");
}
$("remove-step").addEventListener("input",showProof);
$("btn-lang").addEventListener("click", () => {
  state.lang = state.lang === "en" ? "zh" : "en";
  history.replaceState(null, "", state.lang === "zh" ? "#zh" : "#en");
  populateSelects();
  render();
});
$("btn-v24").addEventListener("click", () => { state.vintage = "v24"; populateSelects(); render(); });
$("btn-v22").addEventListener("click", () => { state.vintage = "v22"; populateSelects(); render(); });
$("sel-start").addEventListener("change", (e) => {
  state.start = Number(e.target.value);
  if (state.start >= state.end) state.end = Math.min(DATA[state.vintage].years[DATA[state.vintage].years.length - 1], state.start + 1);
  $("sel-end").value = String(state.end);
  render();
});
$("sel-end").addEventListener("change", (e) => {
  state.end = Number(e.target.value);
  if (state.end <= state.start) state.start = Math.max(1950, state.end - 1);
  $("sel-start").value = String(state.start);
  render();
});
$("sel-excl").addEventListener("change", (e) => { state.excl = e.target.value; render(); });
$("pre-2015-2023").addEventListener("click", () => { state.vintage = "v24"; state.start = 2015; state.end = 2023; populateSelects(); render(); });
$("btn-alert-2015").addEventListener("click", () => { state.vintage = "v24"; state.start = 2015; state.end = 2023; populateSelects(); render(); });
$("pre-2018-2023").addEventListener("click", () => { state.vintage = "v24"; state.start = 2018; state.end = 2023; populateSelects(); render(); });
$("pre-2018-2021").addEventListener("click", () => { state.start = 2018; state.end = 2021; populateSelects(); render(); });
$("btn-zoom").addEventListener("click", () => { state.zoomed = true; render(); });
$("btn-full").addEventListener("click", () => { state.zoomed = false; render(); });

window.addEventListener("hashchange", () => {
  state.lang = (location.hash === "#zh") ? "zh" : "en";
  populateSelects();
  render();
});

populateSelects();
render();
</script>
</body>
</html>
"""


def main():
    cwd = Path(".")
    assert (cwd / "fertility24.csv").exists() and (cwd / "fertility22.csv").exists()
    v24 = load_vintage("locations24.csv", "fertility24.csv", 2023)
    v22 = load_vintage("locations22.csv", "fertility22.csv", 2021)

    flips = write_summary(v24, v22)
    embed = json.dumps({"v24": v24, "v22": v22}, separators=(",", ":"))
    html = HTML_TEMPLATE.replace("__EMBED_JSON__", embed).replace("__LORO_FLIPS__", json.dumps(flips))

    with open("BirthShare.html", "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Wrote BirthShare.html ({len(html.encode('utf-8'))} bytes)")
    print("Wrote birthshare_summary.csv")
    print(f"Verified leave-one-region-out flips on WPP2024 2018->2023: {flips}")


if __name__ == "__main__":
    main()
