# Indian Supply Chain & Logistics Control Tower
## Comprehensive Project Report, Technical Architecture & Presentation Guide

---

## 1. Executive Summary
The **Indian Supply Chain & Logistics Control Tower** is an interactive, multi-page Microsoft Power BI Project (`.pbip`) engineered using **TMDL (Tabular Model Definition Language)**, **PBIR (Power BI Enhanced Report Format)**, **Power Query (M)**, and **53 dynamic DAX measures**. Analyzing **`300` B2B freight orders (`₹12,00,652` total value, `₹3,65,604` freight spend)** across `20` Indian corridors, `15` suppliers, and `10` carriers over **Calendar Year 2024**, the platform gives operations leaders immediate visibility into **delivery delays (`54.7%` late rate)**, **carrier SLA breaches (`-21.4 pp` to `-66.6 pp` below contracted targets)**, **regional imbalances**, and **supplier defect exposure (`0.5%` to `9.5%`)**.

---

## 2. Problem Statement & Business Objectives

### Problem Statement
Mid-to-large Indian distribution networks frequently operate across fragmented spreadsheets tracking orders, freight corridors, carrier rate cards, and supplier quality separately. Because promised delivery dates rarely align with real-world corridor congestion and master data contains missing foreign keys, corrupted float IDs (`"2.0"`), and blank metrics, operations managers cannot answer critical questions quickly:
1. **Where are delays concentrating** (regions, months, origin hubs, or specific carriers)?
2. **Are carriers actually meeting their contracted benchmark On-Time SLAs?**
3. **Which high-spend suppliers carry unacceptable defect rates (`> 7.5%`)?**
4. **What share of order revenue is eroded by freight costs across regions and corridors?**
5. **How reliable is our underlying ERP/master data (missing IDs, missing delivery dates, unlabeled cities)?**

### Project Objectives
- Consolidate 4 siloed raw CSV tables into a normalized **Star Schema** semantic model inside Power BI.
- Automate reproducible **Power Query (M)** data cleansing without mutating raw source data.
- Build a **4-page Executive Control Tower UI** featuring synchronized cross-page slicers, dynamic threshold conditional formatting, multi-metric hover tooltips, and a **live filter-responsive 36-State/UT India SVG Choropleth Map**.
- Maintain **zero hardcoded numbers**: every KPI, sub-label, map shade, bar color, and insight banner responds dynamically to user filtering.

---

## 3. Folder Architecture & Project Deliverables
```text
supply-chain-inventory-bi/
├── IndianSupplyChainAnalytics.pbip                 # Power BI Project launcher
├── IndianSupplyChainAnalytics.SemanticModel/       # Star schema (TMDL tables, relationships, 53 DAX measures)
├── IndianSupplyChainAnalytics.Report/              # PBIR 4-page layout & 2560x1440 Retina templates
├── datasets/
│   ├── 1_raw_data/                                 # Untouched raw source CSVs (archive copy)
│   └── 2_cleaned_data/                             # Python/M-cleaned CSV outputs + dim_date_clean + data_dictionary
├── data/                                           # Active M DataFolderPath source
├── docs/                                           # Comprehensive reports, gap audits & presentation guide
├── requirements/                                   # Python prerequisites & final delivery checklist
├── scripts/                                        # Generator, cleaner, GeoJSON India map & schema validator
└── assets/                                         # UI renders & live SVG verification previews
```

---

## 4. End-to-End Engineering Concepts (For Presentation Explanation)

### Concept A: Data Ingestion & Reproducible Power Query (M) ETL (`datasets/1_raw_data` -> `2_cleaned_data`)
Raw operational CSVs (`orders_raw.csv`, `routes_raw.csv`, `suppliers_raw.csv`, `carriers_raw.csv` from `shobhnatanwar/supply-chain-optimisation`) contained real-world anomalies. Instead of hand-editing spreadsheets, **Power Query (M)** handles every transformation programmatically on load:
1. **Locale-Safe Parsing:** Explicit `"en-US"` numeric/date conversion (`Number.FromText`, `Date.FromText`) guarantees consistent parsing regardless of regional Windows OS settings (`DD-MM-YYYY` vs `MM-DD-YYYY`).
2. **Float-to-Integer Foreign Key Normalization:** CSV exports stored integer keys like `route_id = "2.0"`. Parsing via `Int64.From(Number.FromText(...))` repairs joins without crashing on `null` rows.
3. **Deterministic Null Imputation (`Orders`):** `32 of 33` blank `delay_days` rows are computed deterministically via `Duration.Days([delivery_date] - [promised_delivery_date])`. Financial nulls (`13` `order_value`, `18` `shipping_cost`) are deliberately kept `null` (not replaced with `0`) so `AVERAGE()` metrics stay unbiased.
4. **Derived Lead & Transit Time Metrics:** Added `ActualTransitDays = Duration.Days([delivery_date] - [order_date])` to measure end-to-end operational fulfillment speed (`7.81 Days` overall).
5. **Dimension Standardization:** Blank `origin` (2 rows) and `destination` (3 rows) in `Routes` map to `"Unknown"`; `Carrier 01..10` and `Supplier 01..15` sort deterministically via `sortByColumn` on IDs rather than alphabetically.
6. **Continuous Calendar Dimension (`DimDate`):** Built a complete 366-day 2024 leap-year calendar marked `dataCategory: Time` with hidden sort columns (`MonthNumber`, `YearMonthSort`) so `Jan..Dec` never sort alphabetically (`Apr, Aug, Dec...`).

---

### Concept B: Star Schema Data Modeling & Cross-Filtering (`relationships.tmdl`)
- **Fact Table (`Orders`):** `300` rows at order grain, with hidden foreign key columns (`route_id`, `supplier_id`, `carrier_id`) forcing report authors to use clean dimension labels and semantic measures.
- **4 Dimension Tables (`DimDate`, `Routes`, `Suppliers`, `Carriers`):** Joined via **Many-to-One (`*:1`) single-direction** relationships.
- **Dedicated Measure Table (`_Measures`):** Stores all `53` DAX measures cleanly grouped into `7` display folders (`01. Order & Revenue` through `07. Dynamic Conditional Colors`).
- **Key Modeling Technique — Bidirectional `CROSSFILTER` inside Measures:**
  - *Why?* Because single-direction `Dim -> Fact` filters flow *into* `Orders`, slicing by `Region` or `Month` would normally NOT filter dimension-level attributes like `Routes[distance]`, `Carriers[on_time_rate]`, or `Suppliers[defect_rate]`.
  - *Solution:* Instead of turning on risky global bi-directional relationships (which can create ambiguity), dimension KPIs apply `CROSSFILTER(Orders[carrier_id], Carriers[carrier_id], Both)` selectively inside `CALCULATE(...)` — keeping the star schema safe while making every KPI fully interactive!

---

### Concept C: Advanced DAX Patterns Used
1. **Zero-Safe Ratios:** `DIVIDE([On-Time Orders], [Total Orders], 0)` avoids division-by-zero errors on empty slices.
2. **Dynamic Filter Scope Banner (`Dynamic Filter Context`):** Uses `ISFILTERED(...)` and `CONCATENATEX(VALUES(...))` across all 6 slicer dimensions to generate a live banner on every page (e.g., *"Live Scope: South · Jul · Delayed (4 Orders)"*).
3. **Deterministic Top-N Tie-Breaking (`TOPN`):** Footer insights (`Insight Top Region`, `Insight Top Hub`, `Insight Defect Watch`) wrap `TOPN(1, FILTER(VALUES(...), [Total Orders] > 0 && NOT(ISBLANK(...))), ..., ASC)` so blank foreign keys or tied values never break visual cards.
4. **Empty-Context Protection (`COALESCE` Placement Rule):**
   - KPI cards and insight pills wrap scalars with `COALESCE(..., 0)` so zero-match intersections show `0` instead of `(Blank)`.
   - Bar/column charts intentionally omit `COALESCE` so unrelated categories auto-hide when filtered!
5. **Threshold Conditional Color Measures:** `8` measures return dynamic HEX codes (`#34D399`, `#FBBF24`, `#EF4444`) bound directly to KPI sub-labels, table cells (`Table Color On-Time`, `Table Color Order Delay`), and bar fills (`Chart Color Defect Bar`, `Chart Color Transit Bar`) via PBIR `"Field Value"` expressions.

---

### Concept D: Real-Time 36-State/UT India Choropleth SVG Map in DAX (`ImageUrl`)
- Standard Power BI Filled Maps require online Bing/Azure Maps access and misclassify custom operational zones (`North`, `South`, `West`, `East`, `Central`).
- **Engineering Solution:**
  1. Real GeoJSON boundaries across **all 36 Indian States & UTs** (including Ladakh, J&K, Telangana, Northeast Seven Sisters, Goa, Lakshadweep, and Andaman & Nicobar) were simplified and projected with `cos(22°)` aspect correction into seamless vector paths (`scripts/india_states_clean.json`).
  2. Those 42 paths are compiled into `5` regional `<path fill-rule='nonzero'>` SVG groups inside a single DAX measure (`India Region Map SVG`) tagged `dataCategory: ImageUrl`.
  3. **Crucial Technical Detail:** Uses single-quoted XML attributes and `rgb(r,g,b)` color syntax instead of `#RRGGBB`, avoiding Chromium/WebView2 URL truncation at the `#` character!
  4. Clicking any Region, Month, Status, Hub, Carrier, or Supplier immediately recalculates `KEEPFILTERS(Orders[region] = "...")`, dynamically re-ranks active zones from deep navy to sky blue, and dims filtered-out zones to neutral slate (`rgb(226,232,240)`).

---

### Concept E: PBIP, PBIR, and Enterprise Control Tower UI Design
- **Headless Retina Rendering (`2560x1440`):** Four bespoke dusk-navy + frosted-glass Control Tower background canvases (`bg_executive.png`, `bg_routes.png`, `bg_suppliers.png`, `bg_about.png`) render crisp icons, typography hierarchy, and a dotted India hub-network silhouette inside the left navigation rail (`Delhi`, `Jaipur`, `Mumbai`, `Pune`, `Hyderabad`, `Bangalore`, `Chennai`, `Kolkata`).
- **4-Page Analytical Flow:**
  1. **Overview:** Executive scorecard (`300` Orders, `₹12,00,652`, `45.3%` OT, `3.5d` Late Avg, `₹3,65,604` Freight), monthly trend combo chart, **live dynamic India SVG Map + Region table**, Delivery Status donut with live center total, Origin Hub spend bars, and Top Corridors.
  2. **Routes & Carriers:** Corridors (`20`), Avg Distance (`710 km`), Carrier Benchmark OT (`86.5%` claimed vs `45.3%` actual!), Carrier Fulfillment split, Transit Days by Hub (dynamically colored against `7.2–8.2d+` thresholds), and 1096px Corridor Efficiency Scorecard.
  3. **Suppliers & Orders:** Supplier quality (`15` active, defect rates `0.5%–9.5%` color-coded dynamically), Monthly Delay Spikes combo chart highlighting **Nov `24.0%` OT** crisis, Spend by Supplier, and Order Audit Log with conditional delay severity coloring.
  4. **About & Data Source:** Full data lineage, live model health cards (`Model Dataset Summary`, `Model Order Span`, `Model Missing FKs`, `Model Calendar Span`), M ETL pipeline summary, and DAX methodology documentation.
- **Cross-Page Slicer Sync (`syncGroup`):** `Region`, `Month (2024)`, and `Delivery Status` slicers persist user selections smoothly across pages.
- **Automated Schema Gate (`scripts/validate_pbip.py`):** Validates CSV column contracts, TMDL tabs, zero orphan relationships, Microsoft JSON schemas, `1280x720` bounds, zero overlapping visuals, and zero hardcoded metrics (`53` measures, `4` pages, `112` visuals, `0 errors`).

---

## 5. Key Business Insights & Strategic Recommendations

| Finding | Evidence in Data | Recommended Business Action |
|---|---|---|
| **1. Severe Carrier SLA Gap** | Carriers report **75%–98%** benchmark OT, but actual OT is **29.4%–53.6%** (`Carrier 01` is `-66.6 pp` below SLA). | Audit promised delivery date formulas and enforce quarterly SLA penalty/reallocation on `Carrier 01` & `Carrier 10`. |
| **2. November Festive Bottleneck** | **Nov 2024** On-Time Delivery crashed to **24.0%** (`19/25` orders late) despite high volume (`₹1.16L`). | Pre-book backup fleet capacity in East/West corridors ahead of Oct–Nov peak season. |
| **3. Southern & Western Hub Transit Drag** | **Bangalore (`8.65d`, `35.1%` OT)** and **Mumbai (`8.62d`, `28.6%` OT)** lag **Delhi (`7.18d`, `55.7%` OT)** by `~1.5` days. | Shift urgent shipments on congested lanes away from slow corridors and review hub dispatch cutoff times. |
| **4. High-Spend / High-Defect Suppliers** | **6 suppliers exceed `7.5%` defect rate** (`Supplier 05: 9.5%`, `10: 9.1%`, `15: 8.9%`), whereas `Supplier 03` (`0.5%`, `3d` LT) handles `₹1.00L` at `54.5%` OT. | Rebalance volume toward Tier-1 quality partners (`Supplier 03`, `04`, `07`) and require QC gates for Suppliers `05/10/15/06`. |
| **5. ERP Master Data Hygiene** | **`35` orders (`11.7%`)** lack a `route_id`/`supplier_id`/`carrier_id`; **`66+` orders** run on `"Unknown"` origin/destination corridors. | Enforce mandatory FK & city validation at order creation in the upstream OMS/ERP. |

---

## 6. Presentation Walkthrough & Viva Q&A Prep

### Suggested 5-Minute Presentation Flow
1. **Hook & Problem (`45s`):** Show the raw spreadsheet challenge (`33` missing delays, float FKs `"2.0"`, blank hubs, disconnected CSVs) vs business urgency (`54.7%` late rate, `30.5%` freight-to-value ratio).
2. **Architecture & Cleaning (`60s`):** Show `datasets/1_raw_data` -> Power Query M (`2_cleaned_data`) -> Star Schema (`DimDate`, `Routes`, `Suppliers`, `Carriers` -> `Orders`) -> `CROSSFILTER`.
3. **Live Demo on Overview (`75s`):** Click **Month = Nov** and **Region = South / West** to watch the **36-state India SVG Map**, header `Live Scope`, KPI colors, and insights strip react instantaneously in real time.
4. **Deep Dive on Routes & Suppliers (`60s`):** Switch pages to show the **synced Region slicer**, expose the **Carrier Benchmark vs Actual SLA gap** (`-21 pp` to `-67 pp`), and highlight **high-defect suppliers (`9.5%`)**.
5. **Governance, Gaps & Close (`30s`):** Show **Page 4 (About & Data Source)** displaying live `Model Missing FKs`, automated `validate_pbip.py` (`0 errors`), and Phase-2 inventory SKU roadmap.

### Anticipated Questions & Crisp Answers
- **Q: Why build the India map as a DAX SVG measure instead of Power BI's built-in Map visual?**  
  *A:* Native Bing/Filled maps require internet access and mis-geocode abstract operational zones like `"Central"` or `"West"`. Compiling simplified 36-state/UT GeoJSON paths into a `data:image/svg+xml;utf8` `ImageUrl` DAX measure (with `rgb()` instead of `#`) works 100% offline, has zero state gaps, and updates dynamically on any slicer click.
- **Q: Why didn't you set global bidirectional relationships between `Orders` and `Routes`/`Suppliers`/`Carriers`?**  
  *A:* Always-on bidirectional cross-filtering can introduce filter ambiguity and performance overhead in larger models. Using targeted `CROSSFILTER(..., Both)` only inside the specific dimension KPI measures keeps the Star Schema clean and predictable.
- **Q: How did you handle missing values without distorting averages?**  
  *A:* Only deterministic delays (`delivery_date - promised_delivery_date`) and missing route city labels (`"Unknown"`) were imputed (`32/33` delays recovered). Financial blanks (`13` order values, `18` shipping costs) remain `null` so `AVERAGE()` denominators stay mathematically accurate.
- **Q: Why use `.pbip` (TMDL + PBIR) instead of a monolithic `.pbix`?**  
  *A:* `.pbip` decomposes semantics and layout into human-readable Git-diffable files, enabling CI/CD schema validation (`validate_pbip.py`), automated asset regeneration (`build_indian_pbip.py`), and programmatic QA with zero manual click drift.
