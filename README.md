# Indian Supply Chain Analytics — Power BI Control Tower

A Power BI project (`.pbip`) that turns raw Indian logistics data (orders, routes, suppliers,
carriers) into a 4-page executive "Control Tower" report with a 36-state India choropleth,
a TMDL star-schema semantic model (6 tables, 53 DAX measures), and reproducible build/QA scripts.

> Dataset source: [`shobhnatanwar/supply-chain-optimisation`](https://github.com/shobhnatanwar/supply-chain-optimisation)
> (`dataset_raw/`) — publicly shared simulated Indian supply chain & logistics data. See
> [`DATA_PROVENANCE.md`](supply-chain-inventory-bi/DATA_PROVENANCE.md) for full methodology.

---

## Project layout

Everything lives under [`supply-chain-inventory-bi/`](supply-chain-inventory-bi/):

| Path | What it is |
|---|---|
| `IndianSupplyChainAnalytics.pbip` | Open this in Power BI Desktop |
| `IndianSupplyChainAnalytics.SemanticModel/` | TMDL star schema — `model.tmdl`, `relationships.tmdl`, `expressions.tmdl`, `tables/*.tmdl` (Power Query M cleaning + 53 DAX measures) |
| `IndianSupplyChainAnalytics.Report/` | PBIR 4-page report definition + 2560×1440 canvas backgrounds |
| `data/` | Raw source CSVs used by the Power Query `DataFolderPath` (unmodified) |
| `datasets/1_raw_data/` | Unmodified raw CSVs (SHA-256 identical to `data/`) |
| `datasets/2_cleaned_data/` | Cleaned CSVs matching the Power Query M transforms + `data_dictionary.csv` |
| `scripts/` | `build_indian_pbip.py`, `export_cleaned_and_audit.py`, `export_assets.py`, `render_live_previews.py`, `validate_pbip.py` |
| `assets/` | Backgrounds (PNG/SVG), India maps, theme JSON, live previews, `live_dashboard_preview.html` |
| `docs/` | Executive report, data analysis & gap audit, visual assets & design spec, presentation guide |
| `requirements/` | `requirements.txt` and `DELIVERABLES_CHECKLIST.md` |
| `setup_and_run.ps1` | One-command setup: repoints `DataFolderPath`, launches Power BI Desktop (or `-PreviewOnly` to open the HTML preview) |

---

## Quick start

```powershell
cd supply-chain-inventory-bi
powershell -ExecutionPolicy Bypass -File .\setup_and_run.ps1
# or just open the offline HTML preview:
powershell -ExecutionPolicy Bypass -File .\setup_and_run.ps1 -PreviewOnly
```

Needs **Power BI Desktop** (for the `.pbip` report). If a yellow *"Apply changes"* bar appears on
first open, click **Apply changes** once and save.

Validate the model and report definitions without Power BI:

```powershell
python .\supply-chain-inventory-bi\scripts\validate_pbip.py
```

---

## Notes

- `*.zip` archives are ignored by git (duplicate of the project folder).
- `.pbi/localSettings.json` and `.pbi/cache.abf` are git-ignored (machine-local Power BI state).
