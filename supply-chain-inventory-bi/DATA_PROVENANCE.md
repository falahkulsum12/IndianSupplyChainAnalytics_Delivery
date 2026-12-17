# Data Provenance & Methodology

## Primary Dataset Source
- **Repository:** [`shobhnatanwar/supply-chain-optimisation`](https://github.com/shobhnatanwar/supply-chain-optimisation)
- **Dataset Folder:** `dataset_raw/`
- **Retrieval Date:** 2026-12-01
- **Nature of Dataset:** Publicly shared simulated Indian supply chain & logistics portfolio dataset covering 2024 orders across Indian corridors (`Pune`, `Mumbai`, `Jaipur`, `Hyderabad`, `Kolkata`, etc.) and regional zones (`North`, `South`, `East`, `West`, `Central`).

## Downloaded Source Files (`data/`)
| Local File | Source URL | Rows | Description |
|---|---|---:|---|
| `orders_raw.csv` | `https://raw.githubusercontent.com/shobhnatanwar/supply-chain-optimisation/main/dataset_raw/orders_raw.csv` | 300 | Order-level records (`2024-01-03` to `2024-12-31`), shipping costs, order values, promised vs. actual delivery dates, delivery status, delay days, and foreign keys |
| `routes_raw.csv` | `https://raw.githubusercontent.com/shobhnatanwar/supply-chain-optimisation/main/dataset_raw/routes_raw.csv` | 20 | Indian origin–destination corridors, route distance (km), and average delivery time |
| `suppliers_raw.csv` | `https://raw.githubusercontent.com/shobhnatanwar/supply-chain-optimisation/main/dataset_raw/suppliers_raw.csv` | 15 | Supplier unit cost, contractual lead time, and defect rate |
| `carriers_raw.csv` | `https://raw.githubusercontent.com/shobhnatanwar/supply-chain-optimisation/main/dataset_raw/carriers_raw.csv` | 10 | Carrier cost per km and benchmark on-time rate |

## Power Query (M) Cleaning & Transformations
Raw CSV files in `data/` are preserved unaltered. All cleaning occurs reproducibly inside `IndianSupplyChainAnalytics.SemanticModel/definition/tables/*.tmdl`:
1. **ID Normalization (`Orders`, `Routes`, `Suppliers`, `Carriers`):** Converts float-formatted foreign keys (e.g., `"2.0"`) to `Int64` while preserving nulls where raw IDs are missing.
2. **Missing Route Cities (`Routes`):** Blank `origin` (2 rows) and `destination` (3 rows) are labeled `"Unknown"` and combined into `RouteLabel`.
3. **Missing Delay Days (`Orders`):** When `delay_days` is blank (33 rows) and both `delivery_date` and `promised_delivery_date` are present, Power Query computes `Duration.Days([delivery_date] - [promised_delivery_date])`.
4. **Derived Transit Metric (`Orders`):** Adds `ActualTransitDays` (`Duration.Days([delivery_date] - [order_date])`).
5. **Calendar Table (`DimDate`):** Power Query generates a continuous date table (`2024-01-01` to `2024-12-31`) marked as a Time dimension (`Date` key, sorted `MonthShort`, `YearMonth`, and `MonthYearLabel`).
