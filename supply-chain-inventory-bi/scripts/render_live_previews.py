"""Build interactive live-data HTML dashboard & render 2560x1440 populated PNG previews.

Uses the exact cleaned CSV datasets (datasets/2_cleaned_data/*.csv), exact 36-state
India GeoJSON geometry (scripts/india_states_clean.json), and the exact 2560x1440
background canvases (assets/backgrounds_png/bg_*.png) to show real live metrics
and dynamic cross-filtering visually outside Power BI Desktop.
"""

from __future__ import annotations

import base64
import csv
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT / "datasets" / "2_cleaned_data"
BG_DIR = ROOT / "assets" / "backgrounds_png"
OUT_HTML = ROOT / "assets" / "live_dashboard_preview.html"
PREVIEW_DIR = ROOT / "assets" / "live_previews"
EDGE_EXE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


def load_csv(name: str) -> list[dict]:
    with (CLEAN_DIR / name).open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def b64_png(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_html() -> str:
    orders = []
    for r in load_csv("orders_clean.csv"):
        orders.append(
            {
                "id": int(r["order_id"]),
                "od": r["order_date"],
                "ym": r["order_date"][:7],
                "m": int(r["order_date"][5:7]),
                "sc": float(r["shipping_cost"]) if r["shipping_cost"] else None,
                "st": r["delivery_status"],
                "reg": r["region"],
                "ov": float(r["order_value"]) if r["order_value"] else None,
                "dl": float(r["delay_days"]) if r["delay_days"] else None,
                "rid": int(r["route_id"]) if r["route_id"] else None,
                "sid": int(r["supplier_id"]) if r["supplier_id"] else None,
                "cid": int(r["carrier_id"]) if r["carrier_id"] else None,
                "tr": int(r["ActualTransitDays"]) if r["ActualTransitDays"] else None,
            }
        )

    routes = {
        int(r["route_id"]): {
            "id": int(r["route_id"]),
            "origin": r["origin"],
            "dest": r["destination"],
            "label": r["RouteLabel"],
            "short": r["CorridorShort"],
            "dist": float(r["distance"]) if r["distance"] else None,
            "adt": float(r["avg_delivery_time"]) if r["avg_delivery_time"] else None,
        }
        for r in load_csv("routes_clean.csv")
    }
    suppliers = {
        int(r["supplier_id"]): {
            "id": int(r["supplier_id"]),
            "name": r["SupplierName"],
            "cpu": float(r["cost_per_unit"]) if r["cost_per_unit"] else None,
            "lt": float(r["lead_time"]) if r["lead_time"] else None,
            "dr": float(r["defect_rate"]) if r["defect_rate"] else None,
        }
        for r in load_csv("suppliers_clean.csv")
    }
    carriers = {
        int(r["carrier_id"]): {
            "id": int(r["carrier_id"]),
            "name": r["CarrierName"],
            "cpk": float(r["cost_per_km"]) if r["cost_per_km"] else None,
            "otr": float(r["on_time_rate"]) if r["on_time_rate"] else None,
        }
        for r in load_csv("carriers_clean.csv")
    }

    geo = json.loads((ROOT / "scripts" / "india_states_clean.json").read_text(encoding="utf-8"))
    region_paths: dict[str, str] = {}
    for reg in ("North", "West", "Central", "East", "South"):
        cmds = []
        for st in geo["states"]:
            if st["region"] == reg and len(st["points"]) >= 3:
                pts = st["points"]
                cmds.append(f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(f"L{p[0]:.1f} {p[1]:.1f}" for p in pts[1:]) + "Z")
        region_paths[reg] = "".join(cmds)

    bgs = {
        "p1": b64_png(BG_DIR / "bg_executive.png"),
        "p2": b64_png(BG_DIR / "bg_routes.png"),
        "p3": b64_png(BG_DIR / "bg_suppliers.png"),
        "p4": b64_png(BG_DIR / "bg_about.png"),
    }

    payload_json = json.dumps(
        {
            "orders": orders,
            "routes": routes,
            "suppliers": suppliers,
            "carriers": carriers,
            "regionPaths": region_paths,
        },
        separators=(",", ":"),
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Indian Supply Chain & Logistics Control Tower — Live Data Dashboard</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: "Segoe UI", Arial, sans-serif; }}
  html, body {{ background: #0A162B; display: flex; justify-content: center; align-items: flex-start; width: 1280px; height: 720px; overflow: hidden; }}
  #stage {{ position: relative; width: 1280px; height: 720px; background-size: 1280px 720px; background-repeat: no-repeat; flex-shrink: 0; overflow: hidden; }}
  .nav-btn {{ position: absolute; left: 10px; width: 122px; height: 44px; background: transparent; border: none; cursor: pointer; border-radius: 8px; }}
  .nav-btn:hover {{ background: rgba(56, 189, 248, 0.10); }}
  #hdr-title {{ position: absolute; left: 168px; top: 11px; width: 574px; font-size: 19px; font-weight: 700; color: #FFFFFF; letter-spacing: -0.2px; }}
  #hdr-sub {{ position: absolute; left: 168px; top: 41px; width: 574px; font-size: 10.5px; color: #CBD5E1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .slicer-box {{ position: absolute; top: 12px; width: 160px; height: 58px; background: rgba(15, 32, 61, 0.84); border: 1px solid #3B5886; border-radius: 6px; padding: 5px 8px; display: flex; flex-direction: column; justify-content: space-between; }}
  .slicer-lbl {{ font-size: 9px; font-weight: 600; color: #CBD5E1; }}
  .slicer-sel {{ background: #0B1830; color: #FFFFFF; border: 1px solid #2A4365; border-radius: 4px; padding: 4px 6px; font-size: 10px; font-weight: 600; outline: none; cursor: pointer; }}
  .kpi-val {{ position: absolute; top: 115px; height: 32px; display: flex; align-items: center; justify-content: center; color: #FFFFFF; font-weight: 700; font-size: 19px; letter-spacing: -0.3px; }}
  .kpi-sub {{ position: absolute; top: 149px; height: 18px; display: flex; align-items: center; justify-content: center; font-size: 9px; font-weight: 600; }}
  .panel {{ position: absolute; overflow: hidden; }}
  table.sc-tbl {{ width: 100%; border-collapse: collapse; font-size: 9px; color: #0F172A; }}
  table.sc-tbl th {{ text-align: left; background: #F8FAFC; color: #1E293B; font-weight: 600; padding: 4px 6px; border-bottom: 1px solid #CBD5E1; position: sticky; top: 0; }}
  table.sc-tbl td {{ padding: 4px 6px; border-bottom: 1px solid #E2E8F0; white-space: nowrap; }}
  table.sc-tbl tr:nth-child(even) td {{ background: #F8FAFC; }}
  table.sc-tbl tr.clickable {{ cursor: pointer; }}
  table.sc-tbl tr.clickable:hover td {{ background: #EFF6FF; }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .insight-txt {{ position: absolute; top: 669px; height: 40px; width: 202px; display: flex; align-items: center; font-size: 9.5px; font-weight: 600; color: #E2E8F0; line-height: 1.25; }}
  .stat-box {{ background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 6px; padding: 5px 8px; display: flex; flex-direction: column; justify-content: center; }}
  .stat-k {{ font-size: 8px; color: #64748B; font-weight: 600; }}
  .stat-v {{ font-size: 10px; color: #0F172A; font-weight: 700; margin-top: 2px; }}
</style>
</head>
<body>
<div id="stage">
  <!-- Nav overlays matching PBIR pages -->
  <button class="nav-btn" style="top:148px" onclick="switchPage('p1')" title="Overview"></button>
  <button class="nav-btn" style="top:200px" onclick="switchPage('p2')" title="Routes & Carriers"></button>
  <button class="nav-btn" style="top:252px" onclick="switchPage('p3')" title="Suppliers & Orders"></button>
  <button class="nav-btn" style="top:332px" onclick="switchPage('p4')" title="About & Data Source"></button>

  <div id="hdr-title">Supply Chain &amp; Logistics Control Tower</div>
  <div id="hdr-sub">Live Scope</div>

  <!-- 3 dynamic slicers -->
  <div class="slicer-box" style="left:760px">
    <div class="slicer-lbl" id="sl1-lbl">Region</div>
    <select class="slicer-sel" id="sl1" onchange="onSlicerChange(1)"></select>
  </div>
  <div class="slicer-box" style="left:932px">
    <div class="slicer-lbl" id="sl2-lbl">Month (2024)</div>
    <select class="slicer-sel" id="sl2" onchange="onSlicerChange(2)"></select>
  </div>
  <div class="slicer-box" style="left:1104px">
    <div class="slicer-lbl" id="sl3-lbl">Status</div>
    <select class="slicer-sel" id="sl3" onchange="onSlicerChange(3)"></select>
  </div>

  <div id="kpis"></div>
  <div id="body-panels"></div>

  <!-- Footer Key Insights -->
  <div class="insight-txt" id="ins-1" style="left:328px"></div>
  <div class="insight-txt" id="ins-2" style="left:571px"></div>
  <div class="insight-txt" id="ins-3" style="left:814px"></div>
  <div class="insight-txt" id="ins-4" style="left:1057px"></div>
</div>

<script>
const DB = {payload_json};
const BGS = {json.dumps(bgs)};
const MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const STATE = {{ page: "p1", region: "ALL", month: "ALL", status: "ALL", origin: "ALL", carrier: "ALL", supplier: "ALL" }};

function fmtInt(n) {{ return Math.round(n || 0).toLocaleString("en-IN"); }}
function fmtINR(n) {{ return "₹" + Math.round(n || 0).toLocaleString("en-IN"); }}
function fmtShortINR(n) {{
  if (n >= 100000) return "₹" + (n/100000).toFixed(2) + "L";
  if (n >= 1000) return "₹" + Math.round(n/1000) + "K";
  return "₹" + Math.round(n);
}}
function fmtPct(v) {{ return ((v || 0) * 100).toFixed(1) + "%"; }}

function filteredOrders() {{
  return DB.orders.filter(o => {{
    if (STATE.region !== "ALL" && o.reg !== STATE.region) return false;
    if (STATE.month !== "ALL" && MONTHS[o.m - 1] !== STATE.month) return false;
    if (STATE.status !== "ALL" && o.st !== STATE.status) return false;
    if (STATE.origin !== "ALL") {{
      const r = DB.routes[o.rid];
      if (!r || r.origin !== STATE.origin) return false;
    }}
    if (STATE.carrier !== "ALL") {{
      const c = DB.carriers[o.cid];
      if (!c || c.name !== STATE.carrier) return false;
    }}
    if (STATE.supplier !== "ALL") {{
      const s = DB.suppliers[o.sid];
      if (!s || s.name !== STATE.supplier) return false;
    }}
    return true;
  }});
}}

function computeKPIs(rows) {{
  const total = rows.length;
  const ot = rows.filter(r => r.st === "Delivered").length;
  const lateRows = rows.filter(r => r.st === "Delayed");
  const late = lateRows.length;
  const otPct = total ? ot / total : 0;
  const latePct = total ? late / total : 0;
  const orderVal = rows.reduce((a, r) => a + (r.ov || 0), 0);
  const ovCnt = rows.filter(r => r.ov !== null).length;
  const avgOV = ovCnt ? orderVal / ovCnt : 0;
  const shipCost = rows.reduce((a, r) => a + (r.sc || 0), 0);
  const scCnt = rows.filter(r => r.sc !== null).length;
  const avgSC = scCnt ? shipCost / scCnt : 0;
  const shipRatio = orderVal ? shipCost / orderVal : 0;
  const lateDl = lateRows.filter(r => r.dl !== null);
  const avgLateDl = lateDl.length ? lateDl.reduce((a, r) => a + r.dl, 0) / lateDl.length : 0;
  const trRows = rows.filter(r => r.tr !== null);
  const avgTransit = trRows.length ? trRows.reduce((a, r) => a + r.tr, 0) / trRows.length : 0;

  const rids = [...new Set(rows.map(r => r.rid).filter(Boolean))];
  const sids = [...new Set(rows.map(r => r.sid).filter(Boolean))];
  const cids = [...new Set(rows.map(r => r.cid).filter(Boolean))];
  const hubs = [...new Set(rids.map(id => DB.routes[id]?.origin).filter(Boolean))];

  const dists = rids.map(id => DB.routes[id]?.dist).filter(v => v !== null && v !== undefined);
  const avgDist = dists.length ? dists.reduce((a, b) => a + b, 0) / dists.length : 0;
  const estTs = rids.map(id => DB.routes[id]?.adt).filter(v => v !== null && v !== undefined);
  const avgEstT = estTs.length ? estTs.reduce((a, b) => a + b, 0) / estTs.length : 0;
  const cOts = cids.map(id => DB.carriers[id]?.otr).filter(v => v !== null && v !== undefined);
  const avgCarrBench = cOts.length ? cOts.reduce((a, b) => a + b, 0) / cOts.length : 0;
  const sLts = sids.map(id => DB.suppliers[id]?.lt).filter(v => v !== null && v !== undefined);
  const avgLead = sLts.length ? sLts.reduce((a, b) => a + b, 0) / sLts.length : 0;
  const sDrs = sids.map(id => DB.suppliers[id]?.dr).filter(v => v !== null && v !== undefined);
  const avgDef = sDrs.length ? sDrs.reduce((a, b) => a + b, 0) / sDrs.length : 0;
  const sCpus = sids.map(id => DB.suppliers[id]?.cpu).filter(v => v !== null && v !== undefined);
  const avgCpu = sCpus.length ? sCpus.reduce((a, b) => a + b, 0) / sCpus.length : 0;

  return {{
    total, ot, late, otPct, latePct, orderVal, avgOV, shipCost, avgSC, shipRatio, avgLateDl, avgTransit,
    activeRoutes: rids.length, activeSuppliers: sids.length, hubs: hubs.length,
    avgDist, avgEstT, avgCarrBench, avgLead, avgDef, avgCpu, sids
  }};
}}

function colorOnTime(p) {{ return p >= 0.70 ? "#34D399" : p >= 0.50 ? "#FBBF24" : "#FCA5A5"; }}
function colorDelay(late, latePct) {{ return (late === 0 || latePct < 0.25) ? "#34D399" : latePct < 0.45 ? "#FBBF24" : "#FCA5A5"; }}
function colorCost(r) {{ return r <= 0.28 ? "#34D399" : r <= 0.36 ? "#FBBF24" : "#FCA5A5"; }}
function colorDefect(d) {{ return d <= 0.03 ? "#34D399" : d <= 0.075 ? "#FBBF24" : "#FCA5A5"; }}
function tblOtColor(p) {{ return p >= 0.55 ? "#047857" : p >= 0.40 ? "#B45309" : "#DC2626"; }}

function renderSlicers() {{
  const regs = ["ALL", "Central", "East", "North", "South", "West"];
  const mons = ["ALL", ...MONTHS];
  const stats = ["ALL", "Delayed", "Delivered"];
  const origins = ["ALL", ...[...new Set(Object.values(DB.routes).map(r => r.origin))].sort()];
  const carrs = ["ALL", ...Object.values(DB.carriers).map(c => c.name).sort()];
  const supps = ["ALL", ...Object.values(DB.suppliers).map(s => s.name).sort()];

  const fillSel = (id, lblId, lbl, opts, cur) => {{
    document.getElementById(lblId).textContent = lbl;
    const el = document.getElementById(id);
    el.innerHTML = opts.map(v => `<option value="${{v}}" ${{v === cur ? "selected" : ""}}>${{v === "ALL" ? "All" : v}}</option>`).join("");
  }};

  if (STATE.page === "p1" || STATE.page === "p4") {{
    fillSel("sl1", "sl1-lbl", "Region", regs, STATE.region);
    fillSel("sl2", "sl2-lbl", "Month (2024)", mons, STATE.month);
    fillSel("sl3", "sl3-lbl", "Status", stats, STATE.status);
  }} else if (STATE.page === "p2") {{
    fillSel("sl1", "sl1-lbl", "Region", regs, STATE.region);
    fillSel("sl2", "sl2-lbl", "Origin City", origins, STATE.origin);
    fillSel("sl3", "sl3-lbl", "Carrier", carrs, STATE.carrier);
  }} else {{
    fillSel("sl1", "sl1-lbl", "Region", regs, STATE.region);
    fillSel("sl2", "sl2-lbl", "Supplier", supps, STATE.supplier);
    fillSel("sl3", "sl3-lbl", "Status", stats, STATE.status);
  }}
}}

function onSlicerChange(idx) {{
  const v = document.getElementById("sl" + idx).value;
  if (idx === 1) STATE.region = v;
  else if (idx === 2) {{
    if (STATE.page === "p1" || STATE.page === "p4") STATE.month = v;
    else if (STATE.page === "p2") STATE.origin = v;
    else STATE.supplier = v;
  }} else {{
    if (STATE.page === "p2") STATE.carrier = v;
    else STATE.status = v;
  }}
  render();
}}

function renderKPIs(k) {{
  const container = document.getElementById("kpis");
  let cards = [];
  if (STATE.page === "p1" || STATE.page === "p4") {{
    cards = [
      {{ x:156, w:212, val: fmtInt(k.total), sub: `${{fmtInt(k.ot)}} On-Time · ${{fmtInt(k.late)}} Late`, col: "#34D399" }},
      {{ x:380, w:212, val: fmtINR(k.orderVal), sub: `Avg ${{fmtINR(k.avgOV)}} / Order`, col: "#38BDF8" }},
      {{ x:604, w:212, val: fmtPct(k.otPct), sub: `${{fmtInt(k.ot)}} of ${{fmtInt(k.total)}} Delivered`, col: colorOnTime(k.otPct) }},
      {{ x:828, w:212, val: `${{k.avgLateDl.toFixed(1)}} Days`, sub: `${{fmtPct(k.latePct)}} Late Share`, col: colorDelay(k.late, k.latePct) }},
      {{ x:1052, w:212, val: fmtINR(k.shipCost), sub: `${{fmtPct(k.shipRatio)}} of Order Value`, col: colorCost(k.shipRatio) }},
    ];
  }} else if (STATE.page === "p2") {{
    cards = [
      {{ x:156, w:268, val: fmtInt(k.activeRoutes), sub: `${{k.hubs}} Hubs · ${{fmtInt(k.total)}} Orders`, col: "#38BDF8" }},
      {{ x:436, w:268, val: `${{Math.round(k.avgDist).toLocaleString("en-IN")}} km`, sub: `Avg Est. Transit ${{k.avgEstT.toFixed(1)}}d`, col: "#38BDF8" }},
      {{ x:716, w:268, val: fmtPct(k.avgCarrBench), sub: `Actual OT ${{fmtPct(k.otPct)}} (${{fmtInt(k.ot)}})`, col: colorOnTime(k.otPct) }},
      {{ x:996, w:268, val: fmtPct(k.shipRatio), sub: `${{fmtINR(k.shipCost)}} Total Freight`, col: colorCost(k.shipRatio) }},
    ];
  }} else {{
    const peakS = k.sids.map(id => DB.suppliers[id]).sort((a,b) => b.dr - a.dr)[0];
    cards = [
      {{ x:156, w:268, val: fmtInt(k.activeSuppliers), sub: `${{fmtInt(k.total)}} Orders · ${{fmtINR(k.avgOV)}} Avg`, col: "#38BDF8" }},
      {{ x:436, w:268, val: `${{k.avgLead.toFixed(1)}} Days`, sub: `Actual Transit ${{k.avgTransit.toFixed(1)}}d Avg`, col: "#38BDF8" }},
      {{ x:716, w:268, val: `${{(k.avgDef*100).toFixed(2)}}%`, sub: peakS ? `Peak: ${{peakS.name}} (${{(peakS.dr*100).toFixed(1)}}%)` : "No active suppliers", col: colorDefect(k.avgDef) }},
      {{ x:996, w:268, val: fmtINR(k.avgCpu), sub: `Shipping ${{fmtINR(k.avgSC)}} / Order`, col: "#34D399" }},
    ];
  }}
  container.innerHTML = cards.map(c => `
    <div class="kpi-val" style="left:${{c.x+10}}px;width:${{c.w-20}}px">${{c.val}}</div>
    <div class="kpi-sub" style="left:${{c.x+10}}px;width:${{c.w-20}}px;color:${{c.col}}">${{c.sub}}</div>
  `).join("");
}}

function renderInsights(rows, k) {{
  const regMap = {{}};
  rows.forEach(r => {{ regMap[r.reg] = (regMap[r.reg] || 0) + 1; }});
  const topReg = Object.entries(regMap).sort((a,b) => b[1]-a[1] || a[0].localeCompare(b[0]))[0];
  document.getElementById("ins-1").textContent = topReg ? `${{topReg[0]}} leads (${{fmtInt(topReg[1])}} orders)` : "No matching orders";
  document.getElementById("ins-2").textContent = `${{fmtInt(k.late)}} late orders (${{k.avgLateDl.toFixed(1)}}d avg)`;
  document.getElementById("ins-2").style.color = colorDelay(k.late, k.latePct);

  const hubVal = {{}};
  rows.forEach(r => {{ const o = DB.routes[r.rid]?.origin; if (o) hubVal[o] = (hubVal[o] || 0) + (r.ov || 0); }});
  const topHub = Object.entries(hubVal).sort((a,b) => b[1]-a[1] || a[0].localeCompare(b[0]))[0];
  document.getElementById("ins-3").textContent = topHub ? `Top Hub: ${{topHub[0]}} (₹${{Math.round(topHub[1]/1000)}}K)` : "Top Hub: N/A";

  const topSup = k.sids.map(id => DB.suppliers[id]).sort((a,b) => b.dr - a.dr || a.name.localeCompare(b.name))[0];
  document.getElementById("ins-4").textContent = topSup ? `${{topSup.name}} (${{(topSup.dr*100).toFixed(1)}}% defect)` : "Defect: N/A";
  document.getElementById("ins-4").style.color = topSup ? colorDefect(topSup.dr) : "#E2E8F0";
}}

function svgMonthlyCombo(rows, mode) {{
  const W = 582, H = 190, pl = 42, pr = 34, pt = 22, pb = 32;
  const cw = W - pl - pr, ch = H - pt - pb;
  const buckets = MONTHS.map((m, i) => {{
    const sub = rows.filter(r => r.m === i + 1);
    const val = sub.reduce((a, r) => a + (r.ov || 0), 0);
    const ot = sub.filter(r => r.st === "Delivered").length;
    const lateR = sub.filter(r => r.st === "Delayed");
    const lateDl = lateR.filter(r => r.dl !== null);
    return {{
      lbl: m, n: sub.length, val,
      otPct: sub.length ? ot / sub.length : 0,
      late: lateR.length,
      avgLate: lateDl.length ? lateDl.reduce((a,r) => a + r.dl, 0)/lateDl.length : 0
    }};
  }});
  const maxBar = mode === "ov" ? Math.max(125000, ...buckets.map(b => b.val)) : Math.max(20, ...buckets.map(b => b.late));
  const bw = cw / 12;
  let bars = "", pts = [], dots = "", xlbls = "";
  buckets.forEach((b, i) => {{
    const cx = pl + i * bw + bw * 0.5;
    const barVal = mode === "ov" ? b.val : b.late;
    const bh = (barVal / maxBar) * ch;
    const by = pt + ch - bh;
    const col = mode === "ov" ? "#0F3460" : "#FCA5A5";
    bars += `<rect x="${{(cx - bw*0.30).toFixed(1)}}" y="${{by.toFixed(1)}}" width="${{(bw*0.60).toFixed(1)}}" height="${{bh.toFixed(1)}}" rx="2" fill="${{col}}"><title>${{b.lbl}} 2024: ${{mode==="ov"?fmtINR(b.val):b.late+" Late"}}</title></rect>`;
    const lineNorm = mode === "ov" ? b.otPct : Math.min(b.avgLate / 6.0, 1.0);
    const ly = pt + ch - lineNorm * ch;
    pts.push(`${{cx.toFixed(1)}},${{ly.toFixed(1)}}`);
    const lcol = mode === "ov" ? "#0EA5E9" : "#DC2626";
    const lblTxt = mode === "ov" ? `${{Math.round(b.otPct*100)}}%` : `${{b.avgLate.toFixed(1)}}d`;
    dots += `<circle cx="${{cx.toFixed(1)}}" cy="${{ly.toFixed(1)}}" r="3" fill="${{lcol}}" stroke="#fff" stroke-width="1"/>`;
    if (b.n > 0) dots += `<text x="${{cx.toFixed(1)}}" y="${{(ly - 6).toFixed(1)}}" text-anchor="middle" font-size="7.5" font-weight="700" fill="${{mode==="ov"?"#0F172A":"#991B1B"}}" stroke="#FFFFFF" stroke-width="2.6" stroke-linejoin="round" paint-order="stroke">${{lblTxt}}</text>`;
    xlbls += `<text x="${{cx.toFixed(1)}}" y="${{H - 12}}" text-anchor="middle" font-size="8" fill="#475569">${{b.lbl}}</text>`;
  }});
  const grid = [0, 0.5, 1].map(f => {{
    const gy = pt + ch * (1 - f);
    const yLbl = mode === "ov" ? `₹${{Math.round(maxBar*f/1000)}}K` : `${{Math.round(maxBar*f)}}`;
    const rLbl = mode === "ov" ? `${{Math.round(f*100)}}%` : `${{(f*6).toFixed(0)}}d`;
    return `<line x1="${{pl}}" y1="${{gy}}" x2="${{W-pr}}" y2="${{gy}}" stroke="#E2E8F0" stroke-dasharray="3 2"/>
            <text x="${{pl-5}}" y="${{gy+3}}" text-anchor="end" font-size="7.5" fill="#64748B">${{yLbl}}</text>
            <text x="${{W-pr+5}}" y="${{gy+3}}" text-anchor="start" font-size="7.5" fill="#64748B">${{rLbl}}</text>`;
  }}).join("");
  const leg1 = mode === "ov" ? "Total Order Value (₹)" : "Delayed Orders";
  const leg2 = mode === "ov" ? "On-Time Delivery %" : "Avg Delay (Days)";
  return `<svg viewBox="0 0 ${{W}} ${{H}}" width="100%" height="100%">
    <circle cx="50" cy="9" r="3.5" fill="${{mode==="ov"?"#0F3460":"#FCA5A5"}}"/><text x="58" y="12" font-size="8.5" fill="#334155">${{leg1}}</text>
    <circle cx="195" cy="9" r="3.5" fill="${{mode==="ov"?"#0EA5E9":"#DC2626"}}"/><text x="203" y="12" font-size="8.5" fill="#334155">${{leg2}}</text>
    ${{grid}}${{bars}}
    <polyline fill="none" stroke="${{mode==="ov"?"#0EA5E9":"#DC2626"}}" stroke-width="2" points="${{pts.join(" ")}}"/>
    ${{dots}}${{xlbls}}
  </svg>`;
}}

function renderLiveMapSVG(rows) {{
  const regs = ["North", "West", "Central", "East", "South"];
  const counts = {{}};
  regs.forEach(r => counts[r] = rows.filter(o => o.reg === r).length);
  const pal = ["#0F3460", "#1E40AF", "#2563EB", "#3B82F6", "#60A5FA"];
  const colors = {{}};
  regs.forEach(r => {{
    if (counts[r] <= 0) {{ colors[r] = "#E2E8F0"; return; }}
    const rank = regs.filter(o => counts[o] > counts[r]).length;
    colors[r] = pal[Math.min(rank, 4)];
  }});
  const actZones = regs.filter(r => counts[r] > 0).length;
  const badge = rows.length ? `${{actZones}} ${{actZones===1?"Zone":"Zones"}} · ${{fmtInt(rows.length)}}` : "No orders";
  const paths = regs.map(r => `<path fill="${{colors[r]}}" stroke="#FFFFFF" stroke-width="0.6" stroke-linejoin="round" style="cursor:pointer" onclick="toggleRegion('${{r}}')" d="${{DB.regionPaths[r]}}"><title>${{r}}: ${{counts[r]}} orders</title></path>`).join("");
  return `<svg viewBox="0 0 156 184" width="100%" height="100%">
    <g transform="translate(2,0)">${{paths}}</g>
    <text x="78" y="180" text-anchor="middle" font-size="8.5" font-weight="600" fill="#475569">${{badge}}</text>
  </svg>`;
}}

function toggleRegion(r) {{
  STATE.region = (STATE.region === r ? "ALL" : r);
  render();
}}

function renderDonut(rows) {{
  const deliv = rows.filter(r => r.st === "Delivered").length;
  const late = rows.filter(r => r.st === "Delayed").length;
  const tot = deliv + late || 1;
  const r = 56, cx = 115, cy = 96, circ = 2 * Math.PI * r;
  const dLen = (deliv / tot) * circ;
  const lLen = (late / tot) * circ;
  return `<svg viewBox="0 0 324 192" width="100%" height="100%">
    <circle cx="${{cx}}" cy="${{cy}}" r="${{r}}" fill="none" stroke="#E2E8F0" stroke-width="20"/>
    <circle cx="${{cx}}" cy="${{cy}}" r="${{r}}" fill="none" stroke="#0F4C81" stroke-width="20" stroke-dasharray="${{dLen.toFixed(1)}} ${{circ.toFixed(1)}}" transform="rotate(-90 ${{cx}} ${{cy}})"/>
    <circle cx="${{cx}}" cy="${{cy}}" r="${{r}}" fill="none" stroke="#EF4444" stroke-width="20" stroke-dasharray="${{lLen.toFixed(1)}} ${{circ.toFixed(1)}}" stroke-dashoffset="${{-dLen.toFixed(1)}}" transform="rotate(-90 ${{cx}} ${{cy}})"/>
    <text x="${{cx}}" y="${{cy-2}}" text-anchor="middle" font-size="18" font-weight="700" fill="#0F172A">${{fmtInt(rows.length)}}</text>
    <text x="${{cx}}" y="${{cy+12}}" text-anchor="middle" font-size="8" font-weight="600" fill="#64748B">Total Orders</text>
    <circle cx="208" cy="78" r="4.5" fill="#0F4C81"/><text x="218" y="81" font-size="9" font-weight="600" fill="#1E293B">Delivered: ${{deliv}} (${{fmtPct(deliv/tot)}})</text>
    <circle cx="208" cy="104" r="4.5" fill="#EF4444"/><text x="218" y="107" font-size="9" font-weight="600" fill="#1E293B">Delayed: ${{late}} (${{fmtPct(late/tot)}})</text>
  </svg>`;
}}

function renderPage1(rows) {{
  const regs = ["North", "South", "West", "East", "Central"].map(reg => {{
    const sub = rows.filter(r => r.reg === reg);
    const ot = sub.filter(r => r.st === "Delivered").length;
    return {{ reg, n: sub.length, otPct: sub.length ? ot / sub.length : 0 }};
  }}).filter(x => x.n > 0).sort((a,b) => b.n - a.n || a.reg.localeCompare(b.reg));

  const hubsMap = {{}};
  rows.forEach(r => {{
    const rt = DB.routes[r.rid]; if (!rt) return;
    if (!hubsMap[rt.origin]) hubsMap[rt.origin] = {{ origin: rt.origin, ov: 0, sc: 0 }};
    hubsMap[rt.origin].ov += (r.ov || 0);
    hubsMap[rt.origin].sc += (r.sc || 0);
  }});
  const hubs = Object.values(hubsMap).sort((a,b) => b.ov - a.ov).slice(0, 6);
  const maxHubOv = Math.max(100000, ...hubs.map(h => h.ov));

  const corMap = {{}};
  rows.forEach(r => {{
    const rt = DB.routes[r.rid]; if (!rt) return;
    if (!corMap[rt.id]) corMap[rt.id] = {{ short: rt.short, dist: rt.dist, adt: rt.adt, n: 0, ot: 0 }};
    corMap[rt.id].n++;
    if (r.st === "Delivered") corMap[rt.id].ot++;
  }});
  const topCor = Object.values(corMap).sort((a,b) => b.n - a.n).slice(0, 5);

  document.getElementById("body-panels").innerHTML = `
    <div class="panel" style="left:162px;top:218px;width:582px;height:190px">${{svgMonthlyCombo(rows, "ov")}}</div>
    <div class="panel" style="left:774px;top:214px;width:184px;height:178px">${{renderLiveMapSVG(rows)}}</div>
    <div class="panel" style="left:966px;top:220px;width:290px;height:184px">
      <table class="sc-tbl">
        <thead><tr><th>Region</th><th class="num">Orders</th><th class="num">On-Time %</th></tr></thead>
        <tbody>${{regs.map(r => `<tr class="clickable" onclick="toggleRegion('${{r.reg}}')"><td>${{r.reg}}</td><td class="num">${{fmtInt(r.n)}}</td><td class="num" style="font-weight:700;color:${{tblOtColor(r.otPct)}}">${{fmtPct(r.otPct)}}</td></tr>`).join("")}}</tbody>
      </table>
    </div>
    <div class="panel" style="left:162px;top:456px;width:324px;height:192px">${{renderDonut(rows)}}</div>
    <div class="panel" style="left:510px;top:456px;width:364px;height:192px">
      <svg viewBox="0 0 364 192" width="100%" height="100%">
        <circle cx="84" cy="9" r="3.5" fill="#0F3460"/><text x="92" y="12" font-size="8" fill="#334155">Total Order Value</text>
        <circle cx="204" cy="9" r="3.5" fill="#0EA5E9"/><text x="212" y="12" font-size="8" fill="#334155">Total Shipping Cost</text>
        ${{hubs.map((h, i) => {{
          const y = 26 + i * 26, bw1 = (h.ov/maxHubOv)*215, bw2 = (h.sc/maxHubOv)*215;
          return `<text x="64" y="${{y+12}}" text-anchor="end" font-size="8.5" fill="#334155">${{h.origin}}</text>
                  <rect x="70" y="${{y}}" width="${{bw1.toFixed(1)}}" height="9" rx="1.5" fill="#0F3460"/>
                  <text x="${{74+bw1}}" y="${{y+7.5}}" font-size="7.5" font-weight="600" fill="#0F172A">${{fmtShortINR(h.ov)}}</text>
                  <rect x="70" y="${{y+10}}" width="${{bw2.toFixed(1)}}" height="8" rx="1.5" fill="#0EA5E9"/>
                  <text x="${{74+bw2}}" y="${{y+17}}" font-size="7" fill="#475569">${{fmtShortINR(h.sc)}}</text>`;
        }}).join("")}}
      </svg>
    </div>
    <div class="panel" style="left:898px;top:456px;width:360px;height:192px">
      <table class="sc-tbl">
        <thead><tr><th>Corridor</th><th class="num">Dist</th><th class="num">Est</th><th class="num">Orders</th><th class="num">OT %</th></tr></thead>
        <tbody>${{topCor.map(c => `<tr><td>${{c.short}}</td><td class="num">${{c.dist?Math.round(c.dist):"–"}}</td><td class="num">${{c.adt?c.adt.toFixed(1)+"d":"–"}}</td><td class="num">${{c.n}}</td><td class="num" style="font-weight:700;color:${{tblOtColor(c.ot/c.n)}}">${{fmtPct(c.ot/c.n)}}</td></tr>`).join("")}}</tbody>
      </table>
    </div>`;
}}

function renderPage2(rows) {{
  const cArr = Object.values(DB.carriers).map(c => {{
    const sub = rows.filter(r => r.cid === c.id);
    const ot = sub.filter(r => r.st === "Delivered").length;
    return {{ name: c.name.replace("Carrier ","C"), full: c.name, ot, late: sub.length - ot, n: sub.length }};
  }}).filter(x => x.n > 0).sort((a,b) => b.n - a.n);
  const maxC = Math.max(25, ...cArr.map(x => Math.max(x.ot, x.late)));

  const hMap = {{}};
  rows.forEach(r => {{
    const rt = DB.routes[r.rid]; if (!rt || r.tr === null) return;
    if (!hMap[rt.origin]) hMap[rt.origin] = {{ origin: rt.origin, sum: 0, n: 0 }};
    hMap[rt.origin].sum += r.tr; hMap[rt.origin].n++;
  }});
  const hArr = Object.values(hMap).map(h => ({{ origin: h.origin, avg: h.sum/h.n }})).sort((a,b) => b.avg - a.avg);

  const rMap = {{}};
  rows.forEach(r => {{
    const rt = DB.routes[r.rid]; if (!rt) return;
    if (!rMap[rt.id]) rMap[rt.id] = {{ label: rt.label, dist: rt.dist, adt: rt.adt, n: 0, ot: 0, trSum: 0, trN: 0, ov: 0, sc: 0 }};
    const x = rMap[rt.id]; x.n++; x.ov += (r.ov||0); x.sc += (r.sc||0);
    if (r.st === "Delivered") x.ot++;
    if (r.tr !== null) {{ x.trSum += r.tr; x.trN++; }}
  }});
  const corList = Object.values(rMap).sort((a,b) => b.ov - a.ov).slice(0, 5);

  document.getElementById("body-panels").innerHTML = `
    <div class="panel" style="left:162px;top:218px;width:582px;height:190px">
      <svg viewBox="0 0 582 190" width="100%" height="100%">
        <circle cx="48" cy="9" r="3.5" fill="#0F3460"/><text x="56" y="12" font-size="8.5" fill="#334155">On-Time Orders</text>
        <circle cx="155" cy="9" r="3.5" fill="#EF4444"/><text x="163" y="12" font-size="8.5" fill="#334155">Delayed Orders</text>
        ${{cArr.map((c,i) => {{
          const gx = 32 + i * (530 / cArr.length), h1 = (c.ot/maxC)*128, h2 = (c.late/maxC)*128;
          return `<rect x="${{gx}}" y="${{156-h1}}" width="16" height="${{h1}}" rx="2" fill="#0F3460"/>
                  <text x="${{gx+8}}" y="${{152-h1}}" text-anchor="middle" font-size="7.5" fill="#0F172A">${{c.ot}}</text>
                  <rect x="${{gx+18}}" y="${{156-h2}}" width="16" height="${{h2}}" rx="2" fill="#EF4444"/>
                  <text x="${{gx+26}}" y="${{152-h2}}" text-anchor="middle" font-size="7.5" fill="#991B1B">${{c.late}}</text>
                  <text x="${{gx+17}}" y="172" text-anchor="middle" font-size="8" fill="#475569">${{c.name}}</text>`;
        }}).join("")}}
      </svg>
    </div>
    <div class="panel" style="left:768px;top:218px;width:490px;height:190px">
      <svg viewBox="0 0 490 190" width="100%" height="100%">
        ${{hArr.map((h, i) => {{
          const y = 14 + i * 24, bw = (h.avg / 10.0) * 330;
          const col = h.avg > 8.2 ? "#EF4444" : h.avg > 7.6 ? "#F59E0B" : h.avg > 7.2 ? "#0EA5E9" : "#0F3460";
          return `<text x="72" y="${{y+12}}" text-anchor="end" font-size="8.5" fill="#334155">${{h.origin}}</text>
                  <rect x="78" y="${{y+2}}" width="${{bw.toFixed(1)}}" height="14" rx="2" fill="${{col}}"/>
                  <text x="${{84+bw}}" y="${{y+12}}" font-size="8" font-weight="600" fill="#0F172A">${{h.avg.toFixed(1)}} d</text>`;
        }}).join("")}}
      </svg>
    </div>
    <div class="panel" style="left:162px;top:456px;width:1096px;height:192px">
      <table class="sc-tbl">
        <thead><tr><th>Corridor</th><th class="num">Distance (km)</th><th class="num">Est. Transit</th><th class="num">Orders</th><th class="num">On-Time %</th><th class="num">Actual Transit</th><th class="num">Order Value</th><th class="num">Shipping Cost</th></tr></thead>
        <tbody>${{corList.map(c => `<tr><td>${{c.label}}</td><td class="num">${{c.dist?c.dist.toFixed(1):"–"}}</td><td class="num">${{c.adt?c.adt.toFixed(1)+" d":"–"}}</td><td class="num">${{c.n}}</td><td class="num" style="font-weight:700;color:${{tblOtColor(c.ot/c.n)}}">${{fmtPct(c.ot/c.n)}}</td><td class="num">${{c.trN?(c.trSum/c.trN).toFixed(1)+" d":"–"}}</td><td class="num">${{fmtINR(c.ov)}}</td><td class="num">${{fmtINR(c.sc)}}</td></tr>`).join("")}}</tbody>
      </table>
    </div>`;
}}

function renderPage3(rows) {{
  const activeIds = new Set(rows.map(r => r.sid).filter(Boolean));
  const sList = [...activeIds].map(id => {{
    const s = DB.suppliers[id];
    const sub = rows.filter(r => r.sid === id);
    return {{ name: s.name.replace("Supplier ","S"), dr: s.dr || 0, ov: sub.reduce((a,r)=>a+(r.ov||0),0) }};
  }});
  const byDef = [...sList].sort((a,b) => b.dr - a.dr);
  const byOv = [...sList].sort((a,b) => b.ov - a.ov);
  const maxDef = Math.max(0.10, ...byDef.map(s => s.dr));
  const maxOv = Math.max(150000, ...byOv.map(s => s.ov));
  const audit = [...rows].filter(r => r.dl !== null).sort((a,b) => b.dl - a.dl).slice(0, 5);

  document.getElementById("body-panels").innerHTML = `
    <div class="panel" style="left:162px;top:218px;width:536px;height:190px">
      <svg viewBox="0 0 536 190" width="100%" height="100%">
        ${{byDef.map((s,i) => {{
          const gx = 28 + i * (496 / Math.max(byDef.length,1)), w = Math.min(22, 420/Math.max(byDef.length,1));
          const h = (s.dr / maxDef) * 135;
          const col = s.dr >= 0.075 ? "#DC2626" : s.dr >= 0.03 ? "#F59E0B" : "#0EA5E9";
          return `<rect x="${{gx}}" y="${{160-h}}" width="${{w}}" height="${{h}}" rx="2" fill="${{col}}"/>
                  <text x="${{gx+w/2}}" y="${{155-h}}" text-anchor="middle" font-size="7" font-weight="600" fill="#0F172A">${{(s.dr*100).toFixed(1)}}%</text>
                  <text x="${{gx+w/2}}" y="175" text-anchor="middle" font-size="7.5" fill="#475569">${{s.name}}</text>`;
        }}).join("")}}
      </svg>
    </div>
    <div class="panel" style="left:722px;top:218px;width:536px;height:190px">${{svgMonthlyCombo(rows, "late")}}</div>
    <div class="panel" style="left:162px;top:456px;width:536px;height:192px">
      <svg viewBox="0 0 536 192" width="100%" height="100%">
        ${{byOv.map((s,i) => {{
          const gx = 28 + i * (496 / Math.max(byOv.length,1)), w = Math.min(22, 420/Math.max(byOv.length,1));
          const h = (s.ov / maxOv) * 138;
          return `<rect x="${{gx}}" y="${{162-h}}" width="${{w}}" height="${{h}}" rx="2" fill="#0F3460"/>
                  <text x="${{gx+w/2}}" y="177" text-anchor="middle" font-size="7.5" fill="#475569">${{s.name}}</text>`;
        }}).join("")}}
      </svg>
    </div>
    <div class="panel" style="left:722px;top:456px;width:536px;height:192px">
      <table class="sc-tbl">
        <thead><tr><th>Order ID</th><th>Supplier</th><th>Region</th><th>Status</th><th class="num">Delay</th><th class="num">Order Value</th></tr></thead>
        <tbody>${{audit.map(r => {{
          const dcol = r.dl <= 0 ? "#047857" : r.dl <= 3 ? "#B45309" : "#DC2626";
          return `<tr><td>#${{r.id}}</td><td>${{DB.suppliers[r.sid]?.name || "Unassigned"}}</td><td>${{r.reg}}</td><td>${{r.st}}</td><td class="num" style="font-weight:700;color:${{dcol}}">${{r.dl.toFixed(1)}} d</td><td class="num">${{r.ov?fmtINR(r.ov):"–"}}</td></tr>`;
        }}).join("")}}</tbody>
      </table>
    </div>`;
}}

function renderPage4(rows, k) {{
  const dates = rows.map(r => r.od).sort();
  const span = dates.length ? `${{dates[0]}} – ${{dates[dates.length-1]}}` : "No matching orders";
  const mr = rows.filter(r => !r.rid).length, ms = rows.filter(r => !r.sid).length, mc = rows.filter(r => !r.cid).length;
  document.getElementById("body-panels").innerHTML = `
    <div class="panel" style="left:166px;top:220px;width:528px;height:186px;font-size:10px;color:#334155;line-height:1.45">
      <div style="font-weight:700;color:#0F172A">Primary Repository: github.com/shobhnatanwar/supply-chain-optimisation (dataset_raw/)</div>
      <div>Source CSVs: orders_raw.csv, routes_raw.csv, suppliers_raw.csv, carriers_raw.csv · Indian 5-Zone Freight Network.</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px">
        <div class="stat-box" style="grid-column:span 2"><div class="stat-k">Live Filtered Dataset Footprint</div><div class="stat-v">${{fmtInt(k.total)}} Orders · ${{k.activeRoutes}} Active Routes · ${{k.activeSuppliers}} Active Suppliers · 10 Carriers</div></div>
        <div class="stat-box"><div class="stat-k">Order Date Span</div><div class="stat-v">${{span}}</div></div>
        <div class="stat-box"><div class="stat-k">Null Foreign Keys in Filter</div><div class="stat-v">${{mr}} route · ${{ms}} supplier · ${{mc}} carrier</div></div>
      </div>
    </div>
    <div class="panel" style="left:726px;top:220px;width:528px;height:186px;font-size:10px;color:#334155;line-height:1.45">
      <div style="font-weight:700;color:#0F172A">Star Schema: Fact Orders (300) → 4 Dimensions (DimDate, Routes, Suppliers, Carriers)</div>
      <div>Semantic Layer: _Measures table organized in 7 folders with CROSSFILTER(..., Both) &amp; dynamic conditional colors.</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px">
        <div class="stat-box" style="grid-column:span 2"><div class="stat-k">DimDate Calendar Range</div><div class="stat-v">366 Days (2024-01-01 to 2024-12-31, Leap Year)</div></div>
        <div class="stat-box"><div class="stat-k">Active Corridors (Filtered)</div><div class="stat-v">${{k.activeRoutes}}</div></div>
        <div class="stat-box"><div class="stat-k">Active Suppliers (Filtered)</div><div class="stat-v">${{k.activeSuppliers}}</div></div>
      </div>
    </div>
    <div class="panel" style="left:166px;top:458px;width:528px;height:184px;font-size:10px;color:#334155;line-height:1.55">
      <div>• Locale-Safe Parsing: en-US numeric, currency, and ISO date normalization.</div>
      <div>• Float FK Repair: Int64 normalization preserves missing FKs safely without errors.</div>
      <div>• Route Enrichment: Blank cities tagged 'Unknown'; CorridorShort &amp; RouteLabel built.</div>
      <div>• Delay &amp; Transit Imputation: 32/33 blank delays recovered; ActualTransitDays computed.</div>
    </div>
    <div class="panel" style="left:726px;top:458px;width:528px;height:184px;font-size:10px;color:#334155;line-height:1.55">
      <div>• Dynamic Scope Subtitle &amp; Slicers: Cross-page Region/Month/Status synchronization.</div>
      <div>• Selective CROSSFILTER(..., Both): Keeps star schema clean without ambiguous joins.</div>
      <div>• Live 36-State SVG Map: Offline ImageUrl DAX SVG responding to every slicer click.</div>
      <div>• Dynamic Threshold Formatting: KPIs, bars &amp; scorecard text auto-color by SLA risk.</div>
    </div>`;
}}

function switchPage(p) {{ STATE.page = p; render(); }}

function render() {{
  document.getElementById("stage").style.backgroundImage = `url('${{BGS[STATE.page]}}')`;
  const titles = {{
    p1: "Supply Chain & Logistics Control Tower",
    p2: "Routes & Carriers Performance",
    p3: "Suppliers & Order Delay Audit",
    p4: "Data Provenance, Model & Methodology",
  }};
  document.getElementById("hdr-title").textContent = titles[STATE.page];
  renderSlicers();
  const rows = filteredOrders();
  const k = computeKPIs(rows);
  const scopeParts = [
    STATE.region === "ALL" ? "All Regions" : STATE.region,
    STATE.month === "ALL" ? "Full Year 2024" : STATE.month + " 2024",
    STATE.status === "ALL" ? "All Statuses" : STATE.status,
  ];
  if (STATE.origin !== "ALL") scopeParts.push("Hub: " + STATE.origin);
  if (STATE.carrier !== "ALL") scopeParts.push("Carrier: " + STATE.carrier);
  if (STATE.supplier !== "ALL") scopeParts.push("Supplier: " + STATE.supplier);
  document.getElementById("hdr-sub").textContent = `Live Scope: ${{scopeParts.join(" · ")}}  (${{fmtInt(k.total)}} Orders)`;
  renderKPIs(k);
  renderInsights(rows, k);
  if (STATE.page === "p1") renderPage1(rows);
  else if (STATE.page === "p2") renderPage2(rows);
  else if (STATE.page === "p3") renderPage3(rows);
  else renderPage4(rows, k);
}}

// Allow headless screenshot presets via URL hash (#p1, #p1-south, #p2, #p3)
function applyHash() {{
  const h = location.hash.replace("#", "");
  if (h === "p1-south") {{ STATE.page = "p1"; STATE.region = "South"; }}
  else if (h === "p1-nov") {{ STATE.page = "p1"; STATE.month = "Nov"; }}
  else if (["p1","p2","p3","p4"].includes(h)) {{ STATE.page = h; }}
}}
applyHash();
render();
</script>
</body>
</html>
"""


def main() -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    html_text = build_html()
    OUT_HTML.write_text(html_text, encoding="utf-8")

    shots = [
        ("p1", "live_overview_2024.png"),
        ("p1-south", "live_overview_south_filtered.png"),
        ("p2", "live_routes_2024.png"),
        ("p3", "live_suppliers_2024.png"),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        for idx, (frag, fname) in enumerate(shots):
            out_png = PREVIEW_DIR / fname
            subprocess.run(
                [
                    str(EDGE_EXE),
                    "--headless=new",
                    "--disable-gpu",
                    "--no-sandbox",
                    f"--user-data-dir={tmp}/prof_{idx}",
                    f"--screenshot={out_png}",
                    "--window-size=1280,720",
                    "--force-device-scale-factor=2",
                    f"{OUT_HTML.as_uri()}#{frag}",
                ],
                check=True,
                capture_output=True,
                timeout=45,
            )
    print(f"Generated {OUT_HTML} and {len(shots)} 2560x1440 live preview PNGs in {PREVIEW_DIR}")


if __name__ == "__main__":
    main()
