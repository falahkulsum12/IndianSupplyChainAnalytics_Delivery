# Project Delivery Readiness & Verification Checklist

## 1. Separated Folder Structure
| Folder | Purpose | Key Contents |
|---|---|---|
| [`datasets/1_raw_data/`](../datasets/1_raw_data/) | Unmodified source CSV datasets (SHA-256 identical to `data/`) | `orders_raw.csv`, `routes_raw.csv`, `suppliers_raw.csv`, `carriers_raw.csv` |
| [`datasets/2_cleaned_data/`](../datasets/2_cleaned_data/) | Cleaned datasets matching Power Query M transforms + schema guide | `orders_clean.csv`, `routes_clean.csv`, `suppliers_clean.csv`, `carriers_clean.csv`, `dim_date_clean.csv`, `data_dictionary.csv` |
| [`data/`](../data/) | Live Power BI `DataFolderPath` source folder referenced by `.tmdl` M partitions | Preserved unaltered raw CSVs |
| [`IndianSupplyChainAnalytics.SemanticModel/`](../IndianSupplyChainAnalytics.SemanticModel/) | TMDL star-schema semantic model (`6` tables, `53` DAX measures) | `model.tmdl`, `relationships.tmdl`, `expressions.tmdl`, `tables/*.tmdl` |
| [`IndianSupplyChainAnalytics.Report/`](../IndianSupplyChainAnalytics.Report/) | PBIR 4-page Control Tower report & 2560×1440 canvas backgrounds | `definition/pages/*`, `StaticResources/RegisteredResources/*` |
| [`scripts/`](../scripts/) | Reproducible build, clean export, asset extraction, live preview & QA scripts | `build_indian_pbip.py`, `export_cleaned_and_audit.py`, `export_assets.py`, `render_live_previews.py`, `validate_pbip.py`, `india_states_clean.json` |
| [`docs/`](../docs/) | Executive report, statistical/gap audit, design spec & presentation guide | `PROJECT_REPORT_AND_PRESENTATION_GUIDE.md`, `DATA_ANALYSIS_AND_GAP_AUDIT.md`, `VISUAL_ASSETS_AND_DESIGN_SPEC.md` |
| [`requirements/`](../requirements/) | Runtime prerequisites & delivery checklist | `requirements.txt`, `DELIVERABLES_CHECKLIST.md` |
| [`assets/`](../assets/) | Standalone backgrounds (PNG + SVG), interactive HTML preview, populated live PNGs, maps & theme JSON | `backgrounds_png/`, `backgrounds_svg/`, `hero_and_textures/`, `maps/`, `live_previews/`, `live_dashboard_preview.html`, `theme/` |

## 2. Pre-Delivery Verification Gates
- [x] Raw CSV preservation verified (SHA-256 match between `data/` and `datasets/1_raw_data/`)
- [x] Cleaned data exported cleanly matching Power Query M rules (`32/33` delay imputations, `ActualTransitDays`, `"Unknown"` corridor standardization, `DimDate` 366-day 2024 calendar)
- [x] PBIP TMDL & PBIR JSON schemas validated (`0 errors` via `scripts/validate_pbip.py`)
- [x] Visual overlap check & canvas boundary check (`1280x720`) passed (`0 errors`)
- [x] Dynamic conditional formatting threshold measures calibrated against actual distributions
- [x] Live slicer-responsive 36-state/UT India SVG choropleth (`India Region Map SVG`) tested in both unfiltered and filtered contexts (`#`-free `rgb(...)` XML)
- [x] Synced cross-page slicers (`SyncRegion`, `SyncMonth`, `SyncStatus`) configured in PBIR
- [x] All background PNGs, editable SVGs, hero crops, standalone India maps, and theme JSON exported into `assets/`

## 3. How to Run on Any Machine
Extract the archive, open PowerShell inside the extracted folder, and run:
```powershell
powershell -ExecutionPolicy Bypass -File .\setup_and_run.ps1
```
*(Updates `DataFolderPath` in `expressions.tmdl` to match the local folder and launches Power BI Desktop — or opens `assets\live_dashboard_preview.html` if `-PreviewOnly` is passed.)*
*(If a yellow "Apply changes" bar appears after first opening the project files, click **Apply changes** once and save.)*
