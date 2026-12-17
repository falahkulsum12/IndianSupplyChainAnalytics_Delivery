# 🇮🇳 Indian Supply Chain Analytics — Executive Control Tower

**A 4-page Microsoft Power BI Project (`.pbip`) that turns messy Indian logistics data into an
executive freight control tower — built with TMDL, PBIR, Power Query (M) and 53 dynamic DAX
measures, plus an offline interactive HTML preview and reproducible Python build/QA scripts.**

[![Power BI](https://img.shields.io/badge/Power%20BI-Desktop%20%3E%3D%202.132-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/desktop/)
[![PBIP](https://img.shields.io/badge/format-PBIP%20%C2%B7%20TMDL%20%C2%B7%20PBIR-0F3460)](supply-chain-inventory-bi/IndianSupplyChainAnalytics.pbip)
[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](supply-chain-inventory-bi/requirements/requirements.txt)
[![Dataset](https://img.shields.io/badge/data-simulated%20%C2%B7%20synthetic-brightgreen)](supply-chain-inventory-bi/DATA_PROVENANCE.md)
[![License](https://img.shields.io/badge/license-not%20specified-lightgrey)](#-notes)

---

## ✨ What this is

Mid-to-large Indian distribution networks run on fragmented spreadsheets: orders in one file,
carrier rate cards in another, supplier quality in a third. This project consolidates four
siloed CSVs into a **star-schema semantic model**, cleans them reproducibly **without touching
the raw data**, and presents a dark **"Executive Freight Control Tower"** dashboard with a
**live, filter-responsive 36-state India choropleth**.

| | |
|---|---|
| **Dataset** | 300 B2B freight orders · 20 corridors · 15 suppliers · 10 carriers · CY 2024 |
| **Scale** | ₹12,00,651.82 order value · ₹3,65,603.75 freight spend |
| **Model** | 6 tables (Orders, Routes, Suppliers, Carriers, DimDate, \_Measures) · 53 DAX measures |
| **Report** | 4 pages · 112 visuals · 1280×720 logical canvas, exported at 2560×1440 Retina |
| **Highlight** | 54.7% late delivery rate, carrier SLA gaps from −21.4 pp to −66.6 pp |

> **Data source:** [`shobhnatanwar/supply-chain-optimisation`](https://github.com/shobhnatanwar/supply-chain-optimisation)
> (`dataset_raw/`) — publicly shared **simulated** Indian supply-chain data. Not real company
> or customer data. Full lineage in [`DATA_PROVENANCE.md`](supply-chain-inventory-bi/DATA_PROVENANCE.md).

---

## 🖥️ Dashboard preview

### Overview — full-year 2024

![Overview page — executive freight control tower](supply-chain-inventory-bi/assets/live_previews/live_overview_2024.png)

*Command zone with synced slicers and frosted KPI cards, the live 36-state India choropleth,
and the dark insights footer — all driven by DAX over the live model.*

### Filtered context — South region

![Overview filtered to the South region](supply-chain-inventory-bi/assets/live_previews/live_overview_south_filtered.png)

*Same page after selecting **Region = South** — KPIs, dynamic filter-context banner, map shades and
insight cards all recalculate; no hardcoded values anywhere.*

### Routes & Carriers

![Routes and Carriers page](supply-chain-inventory-bi/assets/live_previews/live_routes_2024.png)

*Corridor performance, carrier actual-vs-contracted SLA gaps, transit-time bars and a carrier scorecard.*

### Suppliers & Orders

![Suppliers and Orders page](supply-chain-inventory-bi/assets/live_previews/live_suppliers_2024.png)

*Supplier defect exposure, lead times, unit costs and the high-spend defect watch.*

### Live India choropleth proof

![India 36-state choropleth proof render](supply-chain-inventory-bi/assets/maps/svg_map_preview.png)

*Proof render of the live `[India Region Map SVG]` measure — five-zone shading vs South-filtered states.*

> All previews are 2560×1440 Retina exports of the real report data. Open
> [`assets/live_dashboard_preview.html`](supply-chain-inventory-bi/assets/live_dashboard_preview.html)
> for the interactive browser version with working slicers.

---

## 📊 Key findings the dashboard surfaces

| Metric | Value | Why it matters |
|---|---:|---|
| On-time deliveries | **45.3%** (136 / 300) | Less than half of shipments meet SLA |
| Delayed orders | **54.7%** (164) | Systemic reliability failure |
| Avg delay (late orders) | **3.54 days** | Late shipments slip ~3.5 days past promise |
| Avg actual transit | **7.81 days** | Door-to-door cycle (`delivery_date − order_date`) |
| Freight-to-order ratio | **30.5%** | ₹3.65 L freight on ₹12.01 L order value |
| Worst month | **Nov 2024 — 24.0% on-time** | Festive peak congestion |
| Best month | **Jun 2024 — 60.9% on-time** | 23 orders, highest monthly value |
| Fastest hub | **Delhi — 55.7% on-time, 7.18 d** | Best origin performance |
| Slowest hub | **Mumbai — 28.6% on-time, 8.62 d** | Worst origin performance |
| Worst SLA gap | **Carrier 01 — 29.4% actual vs 96.0% contracted (−66.6 pp)** | Contract vs reality |
| Worst region | **East — 40.7% on-time** | Lowest on-time & lowest order value |
| Best region | **South — 50.8% on-time** | Only region above 50% |

---

## 🖼️ The four report pages

| # | Page | What's on it |
|---|---|---|
| 1 | **Overview** | Hero command bar, 6 synced slicers (Region · Month · Status · Origin · Carrier · Supplier), KPI cards, dynamic filter-context banner, India SVG choropleth, insights footer |
| 2 | **Routes & Carriers** | Corridor performance, carrier actual vs contracted SLA benchmarks, transit-time bars, carrier scorecard table |
| 3 | **Suppliers & Orders** | Supplier defect exposure, lead times, unit cost, high-spend defect watch, order-level detail |
| 4 | **About & Data Source** | Dataset summary, model spans, missing-FK disclosure, provenance |

Every number on every page is **live** — no hardcoded values. KPI sub-labels, bar fills and
table cell colours all respond to slicers through dynamic DAX `HEX` colour measures.

---

## 🚀 Quick start

### Easiest: offline HTML preview (no Power BI needed)

```powershell
cd supply-chain-inventory-bi
powershell -ExecutionPolicy Bypass -File .\setup_and_run.ps1 -PreviewOnly
```

Opens `assets/live_dashboard_preview.html` — the full interactive Control Tower in a browser.

### Full Power BI project

```powershell
cd supply-chain-inventory-bi
pip install -r requirements\requirements.txt   # pillow, needed only for canvas/QA scripts
powershell -ExecutionPolicy Bypass -File .\setup_and_run.ps1
```

`setup_and_run.ps1` rewrites `DataFolderPath` in
`IndianSupplyChainAnalytics.SemanticModel/definition/expressions.tmdl` to your local `data/`
folder, then launches **Power BI Desktop** with `IndianSupplyChainAnalytics.pbip`.

> If a yellow **"Apply changes"** bar appears on first open, click **Apply changes** once and save.
> Requires Power BI Desktop with PBIR + TMDL support (≥ 2.132; verified on 2.159.1231.0).

### Validate everything without Power BI

```powershell
python supply-chain-inventory-bi\scripts\validate_pbip.py
```

Checks TMDL references, PBIR JSON schemas, visual overlap / canvas bounds, CSV integrity and
asset dimensions — all pure Python.

---

## 📁 Repository layout

```text
IndianSupplyChainAnalytics_Delivery/
├── README.md                              ← you are here
├── .gitignore                             ← ignores *.zip, .pbi local caches, OS junk
└── supply-chain-inventory-bi/             ← the actual project
    ├── IndianSupplyChainAnalytics.pbip    ← open this in Power BI Desktop
    ├── IndianSupplyChainAnalytics.SemanticModel/      ← TMDL star schema + 53 measures
    ├── IndianSupplyChainAnalytics.Report/ ← PBIR 4 pages, 112 visuals, 2560×1440 backgrounds
    ├── data/                              ← raw CSVs referenced by M DataFolderPath (unmodified)
    ├── datasets/
    │   ├── 1_raw_data/                    ← raw copy, SHA-256 identical to data/
    │   └── 2_cleaned_data/                ← M-rule-cleaned CSVs + dim_date_clean + data_dictionary
    ├── scripts/                           ← build / clean-export / asset / preview / validate
    ├── assets/                            ← backgrounds, India maps, theme, live preview
    ├── docs/                              ← report, gap audit, design spec
    ├── requirements/                      ← requirements.txt + delivery checklist
    ├── DATA_PROVENANCE.md                 ← dataset lineage & M transformation rules
    └── setup_and_run.ps1                  ← one-command setup + launch
```

### Folder-by-folder

| Path | What's inside |
|---|---|
| **SemanticModel** | `model.tmdl`, `relationships.tmdl`, `expressions.tmdl`, `tables/*.tmdl` — Ordered, Routes, Suppliers, Carriers, DimDate, `_Measures` |
| **Report** | `definition/pages/{Overview, Routes & Carriers, Suppliers & Orders, About & Data Source}` + registered 2560×1440 PNG backgrounds |
| **data/** | `orders_raw.csv` (300), `routes_raw.csv` (20), `suppliers_raw.csv` (15), `carriers_raw.csv` (10) |
| **datasets/2_cleaned_data/** | `orders_clean.csv`, `routes_clean.csv`, `suppliers_clean.csv`, `carriers_clean.csv`, `dim_date_clean.csv`, `data_dictionary.csv` |
| **scripts/** | `build_indian_pbip.py` · `export_cleaned_and_audit.py` · `export_assets.py` · `render_live_previews.py` · `validate_pbip.py` · `india_states_clean.json` |
| **assets/** | `backgrounds_png/` + `backgrounds_svg/` (4 pages, dark command zone + light analytics zone), `hero_and_textures/`, `maps/` (India choropleth), `theme/` (Power BI theme JSON), `live_previews/` (4 rendered PNGs), `live_dashboard_preview.html` |
| **docs/** | `PROJECT_REPORT_AND_PRESENTATION_GUIDE.md` (132 lines) · `DATA_ANALYSIS_AND_GAP_AUDIT.md` (85 lines) · `VISUAL_ASSETS_AND_DESIGN_SPEC.md` (51 lines) |

---

## 🧠 Engineering highlights

### 1. Reproducible Power Query (M) ETL — never hand-edit CSVs

| Problem in raw data | Fix inside M |
|---|---|
| Integer FKs exported as floats (`"2.0"`) | `Int64.From(Number.FromText(...))`, null-safe |
| 33 blank `delay_days` | 32 deterministically computed via `Duration.Days([delivery_date] − [promised_delivery_date])` |
| 13 blank `order_value`, 18 blank `shipping_cost` | Deliberately **kept null** so `AVERAGE()` stays unbiased |
| Blank cities (2 origin, 3 destination) | Standardised to `"Unknown"` + `RouteLabel` |
| `DD-MM-YYYY` vs `MM-DD-YYYY` locale risk | Explicit `"en-US"` parsing via `Number.FromText` / `Date.FromText` |
| Months sorting alphabetically | Hidden sort columns (`MonthNumber`, `YearMonthSort`) + `sortByColumn` |
| No calendar dimension | `DimDate` — 366-day 2024 leap-year calendar marked `dataCategory: Time` |
| No transit metric | Derived `ActualTransitDays = Duration.Days([delivery_date] − [order_date])` |

### 2. Safe star schema with selective bidirectional filtering

Facts (`Orders`) join 4 dimensions via **many-to-one, single-direction** relationships — no
risky global bi-directional relationships. Dimension-level KPIs still respond to Region/Month
slicers by applying `CROSSFILTER(Orders[carrier_id], Carriers[carrier_id], Both)` **inside**
`CALCULATE(...)`.

### 3. DAX patterns worth stealing

- **Zero-safe ratios** — `DIVIDE([On-Time Orders], [Total Orders], 0)`
- **Dynamic filter-context banner** — `ISFILTERED()` + `CONCATENATEX(VALUES(...))` renders
  *"Live Scope: South · Jul · Delayed (4 Orders)"* on every page
- **Deterministic Top-N ties** — `TOPN(1, FILTER(VALUES(...), ... ), ..., ASC)` so blanks never break insight cards
- **`COALESCE` placement rule** — KPI cards wrap scalars in `COALESCE(..., 0)`; bar charts
  intentionally omit it so empty categories auto-hide
- **8 dynamic HEX colour measures** — `#34D399` healthy, `#FBBF24` watch, `#EF4444` alert, bound
  to KPI strips, table cells and bar fills via PBIR Field Value expressions
- **Live 36-state/UT India choropleth** — `India Region Map SVG` rebuilds an inline SVG from
  model values on every filter change

### 4. Design system — "Executive Freight Control Tower"

- **Command zone** — dusk navy `#071226 → #0B1830`, frosted KPI cards with 4.5 px semantic accent strips, 142 px nav rail with dotted India hub constellation
- **Analytics zone** — soft slate `#EDF2F7` + white cards, 1108 px content grid, 12 px gutters
- **Intelligence footer** — dark navy strip with 4 live DAX insight cards
- **Canvas** — 1280×720 logical, rasterised to 2560×1440 via headless Edge (`--force-device-scale-factor=2`)
- **Type** — Segoe UI family throughout

Full spec: [`docs/VISUAL_ASSETS_AND_DESIGN_SPEC.md`](supply-chain-inventory-bi/docs/VISUAL_ASSETS_AND_DESIGN_SPEC.md)

---

## 🛠️ Scripts reference

| Script | Purpose |
|---|---|
| `setup_and_run.ps1` | Repoint `DataFolderPath`, launch Power BI Desktop (or `-PreviewOnly` → HTML) |
| `scripts/validate_pbip.py` | TMDL refs, PBIR JSON schemas, overlap/bounds, CSV & asset checks |
| `scripts/export_cleaned_and_audit.py` | Re-create `datasets/2_cleaned_data/` from raw CSVs using the M rules |
| `scripts/build_indian_pbip.py` | Regenerate the PBIP/TMDL/PBIR project skeleton |
| `scripts/export_assets.py` | Export backgrounds, maps, theme JSON |
| `scripts/render_live_previews.py` | Render live previews (headless Edge; optional CairoSVG fallback) |

---

## 📚 Docs index

- [`docs/PROJECT_REPORT_AND_PRESENTATION_GUIDE.md`](supply-chain-inventory-bi/docs/PROJECT_REPORT_AND_PRESENTATION_GUIDE.md) — executive report, architecture, concept-by-concept presentation script
- [`docs/DATA_ANALYSIS_AND_GAP_AUDIT.md`](supply-chain-inventory-bi/docs/DATA_ANALYSIS_AND_GAP_AUDIT.md) — full KPI baseline and regional / monthly / hub / carrier breakdowns
- [`docs/VISUAL_ASSETS_AND_DESIGN_SPEC.md`](supply-chain-inventory-bi/docs/VISUAL_ASSETS_AND_DESIGN_SPEC.md) — layout grid, colour tokens, asset catalogue
- [`requirements/DELIVERABLES_CHECKLIST.md`](supply-chain-inventory-bi/requirements/DELIVERABLES_CHECKLIST.md) — pre-delivery verification gates
- [`DATA_PROVENANCE.md`](supply-chain-inventory-bi/DATA_PROVENANCE.md) — source URLs, row counts, M cleaning rules

---

## ⚠️ Notes

- `*.zip` (the delivery archive) is git-ignored — the project folder is the source of truth.
- `.pbi/localSettings.json` and `.pbi/cache.abf` are machine-local Power BI state and ignored.
- No open-source license file was included in the original delivery; add one before redistributing.
- The dataset is published on GitHub by a third party and is explicitly simulated — do not treat
  the figures as real logistics performance.

---

<p align="center"><em>Built as an end-to-end BI delivery: raw CSVs → reproducible ETL → star schema → 53 DAX measures → polished executive control tower.</em></p>
