# Data Analysis & Comprehensive Gap Audit

## 1. Executive KPI Baseline (Full-Year 2024 Scope)
All metrics below are computed directly from the 300-row 2024 order ledger (`orders_raw.csv` / `orders_clean.csv`):

| Metric | Live Observed Value | Interpretation |
|---|---:|---|
| **Total Orders** | **300** | Span: `2024-01-03` to `2024-12-31` |
| **Delivered (On-Time)** | **136 (45.3%)** | Less than half of shipments meet SLA |
| **Delayed Orders** | **164 (54.7%)** | Systemic delivery reliability failure |
| **Avg Delay (Delayed Orders)** | **3.54 Days** | Late shipments slip ~3.5 days past promised date |
| **Avg Actual Transit Days** | **7.81 Days** | Door-to-door elapsed cycle time (`delivery_date - order_date`) |
| **Total Order Value** | **₹12,00,651.82** | Avg `₹4,002` across all 300 orders |
| **Total Shipping Cost** | **₹3,65,603.75** | **30.5% Freight-to-Order Ratio** (high logistics burden) |

---

## 2. Granular Dimension Breakdown

### A. Regional Performance (`Orders[region]`)
| Region | Orders | On-Time % | Order Value (₹) | Shipping Cost (₹) | Key Observation |
|---|---:|---:|---:|---:|---|
| **North** | 65 | 44.6% | ₹2,54,398.37 | ₹77,263.42 | Highest order volume |
| **South** | 61 | **50.8%** | ₹2,57,869.22 | ₹75,925.46 | Highest on-time rate (only region > 50%) |
| **West** | 59 | 45.8% | ₹2,34,114.53 | ₹78,473.12 | Highest total freight cost despite #3 volume |
| **East** | 59 | **40.7%** | ₹1,96,286.75 | ₹69,473.31 | Worst on-time performance; lowest order value |
| **Central** | 56 | 44.6% | **₹2,57,982.95** | ₹64,468.44 | Highest total order value & best cost efficiency |

### B. Monthly Volatility (`DimDate[YearMonth]`)
- **Best On-Time Month:** **June 2024** (`60.9%` OT across 23 orders; highest monthly value `₹1,19,530.77`) and **July 2024** (`59.3%` OT across 27 orders).
- **Worst On-Time Trough:** **November 2024** collapsed to **`24.0%` On-Time** (`19` of `25` orders delayed despite `₹1,16,349.81` high order value) — likely festive peak congestion (Diwali/post-festive surge). **May (`34.5%`)** and **September (`34.8%`)** also suffered acute slumps.
- **Peak Delay Severity:** **February 2024** averaged **`4.13 Days`** delay on late shipments (`15` delayed orders).

### C. Origin Hub & Corridor Bottlenecks (`Routes`)
| Origin Hub | Orders | On-Time % | Order Value (₹) | Shipping Cost (₹) | Avg Actual Transit |
|---|---:|---:|---:|---:|---:|
| **Delhi** | 61 | **55.7%** | ₹2,54,516.10 | ₹76,353.65 | **7.18 Days** (Fastest hub) |
| **Bangalore** | 57 | 35.1% | ₹2,53,765.25 | ₹78,783.42 | **8.65 Days** (Slowest major hub) |
| **Kolkata** | 60 | 48.3% | ₹2,32,598.63 | ₹68,757.95 | 7.68 Days |
| **Chennai** | 42 | 47.6% | ₹2,00,688.66 | ₹53,395.00 | 7.45 Days |
| **Unknown (Missing Origin)** | 29 | 48.3% | ₹79,242.32 | ₹32,303.82 | 7.71 Days |
| **Pune** | 25 | 44.0% | ₹69,855.69 | ₹21,845.54 | 7.96 Days |
| **Mumbai** | 14 | **28.6%** | ₹50,728.47 | ₹16,709.46 | **8.62 Days** |

### D. Critical Finding — Carrier SLA Benchmark vs. Actual Reality Gap
Every carrier claims a contracted benchmark `on_time_rate` between **`75.0%` and `98.0%`**, yet actual fulfilled On-Time Delivery % ranges from **`29.4%` to `53.6%`**:

| Carrier | Orders | Actual OT % | Benchmark OT % | SLA Gap |
|---|---:|---:|---:|---:|
| **Carrier 01** | 17 | 29.4% | 96.0% | **-66.6 pp** |
| **Carrier 10** | 24 | 33.3% | 93.0% | **-59.7 pp** |
| **Carrier 07** | 28 | 39.3% | 92.0% | **-52.7 pp** |
| **Carrier 08** | 31 | 51.6% | **98.0%** | **-46.4 pp** |
| **Carrier 03** | 25 | 36.0% | 79.0% | **-43.0 pp** |
| **Carrier 09** | 27 | 37.0% | 76.0% | **-39.0 pp** |
| **Carrier 06** | 39 | 51.3% | 85.0% | **-33.7 pp** |
| **Carrier 05** | 24 | 50.0% | 80.0% | **-30.0 pp** |
| **Carrier 04** | 38 | 50.0% | 78.0% | **-28.0 pp** |
| **Carrier 02** | 28 | **53.6%** | 75.0% | **-21.4 pp** |

### E. Supplier Defect & Spend Risk (`Suppliers`)
- **Highest Defect Risk:** `Supplier 05` (`9.5%`, ₹72.7K), `Supplier 10` (`9.1%`, ₹54.7K), `Supplier 15` (`8.9%`, ₹81.8K), `Supplier 06` (`8.1%`, `14d` lead time), `Supplier 01` (`7.9%`), `Supplier 14` (`7.8%`).
- **Best Quality & Volume Partner:** `Supplier 03` (`0.5%` defect rate, `3d` lead time, ₹1,00,524 order value, `54.5%` OT) and `Supplier 04` (`1.7%` defect rate, top volume ₹1,41,778 across 35 orders).
- **Lowest Delivery Reliability:** `Supplier 08` (`21.1%` OT across 19 orders despite ₹357.90 unit cost).

---

## 3. Data Quality, Model & Visualization Gap Register

| # | Gap / Anomaly Detected | Exact Impact Count | Root Cause | Resolution Applied in Project | Residual Risk / Operational Action Needed |
|---|---|---:|---|---|---|
| **G1** | Missing `delay_days` | **33 rows** (`11.0%`) | Unpopulated field in raw order export | Power Query computes `delivery_date - promised_delivery_date`, recovering **32/33** | `1` order lacks `delivery_date`; cannot compute delay until closed |
| **G2** | Float-formatted Foreign Keys | **300 rows** | Pandas/CSV export serialized integers as `"2.0"` | Normalized to `Int64` in M across `Orders`, `Routes`, `Suppliers`, `Carriers` | None (0 join mismatches) |
| **G3** | Missing Foreign Keys (`Orders`) | **35 orders** (`11.7%`): `12` `route_id`, `5` `supplier_id`, `19` `carrier_id` | Incomplete transactional capture | Preserved nulls safely; `DISTINCTCOUNTNOBLANK` & `Model Missing FKs` audit card expose counts | Fix upstream ERP validation before order dispatch |
| **G4** | Missing `origin`/`destination` (`Routes`) | **2 origins**, **3 destinations** (`~66` orders impacted across `Unknown` corridors) | Blank master-table fields | Labeled `"Unknown"` in M (`Routes.tmdl`) so revenue (`₹79.2K` origin) is not silently dropped | Backfill missing route city metadata in master table |
| **G5** | Missing Financials & Dates (`Orders`) | `13` blank `delivery_date`, `13` blank `order_value`, `18` blank `shipping_cost` | In-flight or incomplete billing records | Preserved nulls without zero-imputation bias in `AVERAGE()` measures | Reconcile freight billing invoices before financial close |
| **G6** | Missing Dim Attributes | `1` blank `distance` (Routes), `2` blank `lead_time` (Suppliers), `3` blank `cost_per_km` (Carriers) | Master vendor onboarding gaps | Preserved nulls safely; averages ignore blanks automatically | Complete vendor/carrier rate cards |
| **G7** | Carrier Benchmark vs Actual Gap | **All 10 carriers** (`-21.4 pp` to `-66.6 pp`) | Over-optimistic promised delivery dates or unpenalized carrier delays | Surfaced both KPI benchmark & actual OT side-by-side (`Sub Carrier Benchmark`) | Renegotiate promised transit SLAs & carrier penalty clauses |
| **G8** | Anonymized Entity Names | `15` suppliers, `10` carriers | Raw tables contain numeric IDs only | Generated clean display names (`Supplier 01..15`, `Carrier 01..10`) sorted by ID | Map real legal entity names when connecting production ERP |
| **G9** | Unverified Inventory Stock Columns *(Scope Gap)* | N/A | Raw public dataset lacks SKU/warehouse Stock-on-Hand tables | Focused accurately on Order Fulfillment, Corridors, Suppliers & Freight Cost | Phase 2: Add Warehouse SKU Inventory & Reorder Point fact tables |

### Technical QA Status (`validate_pbip.py`)
- **Schema Compliance:** `100%` pass against official Microsoft Fabric PBIR/TMDL JSON Schemas.
- **Referential Integrity:** `0` orphan keys (`Orders` -> `Routes`/`Suppliers`/`Carriers`/`DimDate`).
- **Formula & Layout Safety:** `53` DAX measures validated (`0` invalid refs, `0` hardcoded KPIs, `0` overlapping visuals across 4 report pages / `112` visuals).
