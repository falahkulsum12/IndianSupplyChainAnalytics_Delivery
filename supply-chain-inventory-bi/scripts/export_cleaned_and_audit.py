"""Export cleaned datasets matching Power Query M transforms and audit all data gaps.

Creates:
- datasets/1_raw_data/      (exact unmodified copies of raw CSV files)
- datasets/2_cleaned_data/  (cleaned tables matching Power Query M transformations + DimDate + data_dictionary.csv)
Prints full quantitative profiling & gap audit summary to stdout.
"""

from __future__ import annotations

import csv
import hashlib
import shutil
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_OUT = BASE_DIR / "datasets" / "1_raw_data"
CLEAN_OUT = BASE_DIR / "datasets" / "2_cleaned_data"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_opt_int(val: str | None) -> int | None:
    s = (val or "").strip()
    return int(float(s)) if s else None


def parse_opt_float(val: str | None) -> float | None:
    s = (val or "").strip()
    return float(s) if s else None


def parse_opt_date(val: str | None) -> date | None:
    s = (val or "").strip()
    return date.fromisoformat(s) if s else None


def export_raw() -> None:
    RAW_OUT.mkdir(parents=True, exist_ok=True)
    for csv_name in ("orders_raw.csv", "routes_raw.csv", "suppliers_raw.csv", "carriers_raw.csv"):
        src = DATA_DIR / csv_name
        dst = RAW_OUT / csv_name
        shutil.copy2(src, dst)
        assert sha256_file(src) == sha256_file(dst), f"Hash mismatch copying {csv_name}"


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def export_cleaned_and_audit() -> None:
    CLEAN_OUT.mkdir(parents=True, exist_ok=True)

    # 1. Carriers (matches Carriers.tmdl M logic)
    carriers_raw = list(csv.DictReader((DATA_DIR / "carriers_raw.csv").open(encoding="utf-8-sig")))
    carriers_clean = []
    carriers_map: dict[int, dict] = {}
    for r in carriers_raw:
        cid = parse_opt_int(r["carrier_id"])
        assert cid is not None
        cpk = parse_opt_float(r["cost_per_km"])
        otr = parse_opt_float(r["on_time_rate"])
        row = {
            "carrier_id": cid,
            "CarrierName": f"Carrier {cid:02d}",
            "cost_per_km": "" if cpk is None else f"{cpk:.2f}",
            "on_time_rate": "" if otr is None else f"{otr:.4f}",
        }
        carriers_clean.append(row)
        carriers_map[cid] = {"cost_per_km": cpk, "on_time_rate": otr, "CarrierName": row["CarrierName"]}
    write_csv(CLEAN_OUT / "carriers_clean.csv", ["carrier_id", "CarrierName", "cost_per_km", "on_time_rate"], carriers_clean)

    # 2. Routes (matches Routes.tmdl M logic)
    routes_raw = list(csv.DictReader((DATA_DIR / "routes_raw.csv").open(encoding="utf-8-sig")))
    routes_clean = []
    routes_map: dict[int, dict] = {}
    for r in routes_raw:
        rid = parse_opt_int(r["route_id"])
        assert rid is not None
        origin = (r["origin"] or "").strip() or "Unknown"
        dest = (r["destination"] or "").strip() or "Unknown"
        dist = parse_opt_float(r["distance"])
        adt = parse_opt_float(r["avg_delivery_time"])
        row = {
            "route_id": rid,
            "origin": origin,
            "destination": dest,
            "RouteLabel": f"R{rid:02d} · {origin} → {dest}",
            "CorridorShort": f"{origin} → {dest}",
            "distance": "" if dist is None else f"{dist:.2f}",
            "avg_delivery_time": "" if adt is None else f"{adt:.2f}",
        }
        routes_clean.append(row)
        routes_map[rid] = {"origin": origin, "destination": dest, "distance": dist, "avg_delivery_time": adt, "CorridorShort": row["CorridorShort"]}
    write_csv(
        CLEAN_OUT / "routes_clean.csv",
        ["route_id", "origin", "destination", "RouteLabel", "CorridorShort", "distance", "avg_delivery_time"],
        routes_clean,
    )

    # 3. Suppliers (matches Suppliers.tmdl M logic)
    suppliers_raw = list(csv.DictReader((DATA_DIR / "suppliers_raw.csv").open(encoding="utf-8-sig")))
    suppliers_clean = []
    suppliers_map: dict[int, dict] = {}
    for r in suppliers_raw:
        sid = parse_opt_int(r["supplier_id"])
        assert sid is not None
        cpu = parse_opt_float(r["cost_per_unit"])
        lt = parse_opt_float(r["lead_time"])
        dr = parse_opt_float(r["defect_rate"])
        row = {
            "supplier_id": sid,
            "SupplierName": f"Supplier {sid:02d}",
            "cost_per_unit": "" if cpu is None else f"{cpu:.2f}",
            "lead_time": "" if lt is None else f"{lt:.1f}",
            "defect_rate": "" if dr is None else f"{dr:.4f}",
        }
        suppliers_clean.append(row)
        suppliers_map[sid] = {"cost_per_unit": cpu, "lead_time": lt, "defect_rate": dr, "SupplierName": row["SupplierName"]}
    write_csv(
        CLEAN_OUT / "suppliers_clean.csv",
        ["supplier_id", "SupplierName", "cost_per_unit", "lead_time", "defect_rate"],
        suppliers_clean,
    )

    # 4. DimDate (matches DimDate.tmdl 2024 calendar)
    dim_date_rows = []
    cur = date(2024, 1, 1)
    end = date(2024, 12, 31)
    while cur <= end:
        dim_date_rows.append(
            {
                "Date": cur.isoformat(),
                "Year": cur.year,
                "Quarter": f"Q{(cur.month - 1) // 3 + 1}",
                "MonthNumber": cur.month,
                "MonthName": cur.strftime("%B"),
                "MonthShort": cur.strftime("%b"),
                "YearMonth": cur.strftime("%Y-%m"),
                "MonthYearLabel": cur.strftime("%b %Y"),
                "YearMonthSort": cur.year * 100 + cur.month,
                "WeekOfYear": cur.isocalendar().week,
            }
        )
        cur += timedelta(days=1)
    write_csv(
        CLEAN_OUT / "dim_date_clean.csv",
        ["Date", "Year", "Quarter", "MonthNumber", "MonthName", "MonthShort", "YearMonth", "MonthYearLabel", "YearMonthSort", "WeekOfYear"],
        dim_date_rows,
    )

    # 5. Orders (matches Orders.tmdl M logic + audit profiling)
    orders_raw = list(csv.DictReader((DATA_DIR / "orders_raw.csv").open(encoding="utf-8-sig")))
    orders_clean = []
    orphans = Counter()
    imputed_delays = 0
    unrecoverable_delays = 0
    any_missing_fk = 0
    reg_stats = defaultdict(lambda: {"n": 0, "ot": 0, "late": 0, "val": 0.0, "ship": 0.0})
    month_stats = defaultdict(lambda: {"n": 0, "ot": 0, "late": 0, "val": 0.0, "ship": 0.0, "late_d": 0.0, "late_d_n": 0})
    hub_stats = defaultdict(lambda: {"n": 0, "ot": 0, "val": 0.0, "ship": 0.0, "tr_sum": 0.0, "tr_n": 0})
    carr_stats = defaultdict(lambda: {"n": 0, "ot": 0, "late": 0, "val": 0.0})
    supp_stats = defaultdict(lambda: {"n": 0, "ot": 0, "late": 0, "val": 0.0})
    corridor_stats = defaultdict(lambda: {"n": 0, "ot": 0, "val": 0.0})
    late_delays = []
    transits = []

    for r in orders_raw:
        oid = parse_opt_int(r["order_id"])
        od = parse_opt_date(r["order_date"])
        dd = parse_opt_date(r["delivery_date"])
        pd = parse_opt_date(r["promised_delivery_date"])
        sc = parse_opt_float(r["shipping_cost"])
        ov = parse_opt_float(r["order_value"])
        dl_raw = parse_opt_float(r["delay_days"])
        rid = parse_opt_int(r["route_id"])
        sid = parse_opt_int(r["supplier_id"])
        cid = parse_opt_int(r["carrier_id"])
        st = (r["delivery_status"] or "").strip()
        reg = (r["region"] or "").strip()

        if dl_raw is not None:
            dl = dl_raw
        elif dd is not None and pd is not None:
            dl = float((dd - pd).days)
            imputed_delays += 1
        else:
            dl = None
            unrecoverable_delays += 1

        transit = (dd - od).days if (dd is not None and od is not None) else None
        if rid is None or sid is None or cid is None:
            any_missing_fk += 1
        if rid is not None and rid not in routes_map:
            orphans["route_id"] += 1
        if sid is not None and sid not in suppliers_map:
            orphans["supplier_id"] += 1
        if cid is not None and cid not in carriers_map:
            orphans["carrier_id"] += 1

        orders_clean.append(
            {
                "order_id": oid,
                "order_date": od.isoformat() if od else "",
                "delivery_date": dd.isoformat() if dd else "",
                "promised_delivery_date": pd.isoformat() if pd else "",
                "shipping_cost": "" if sc is None else f"{sc:.2f}",
                "delivery_status": st,
                "region": reg,
                "order_value": "" if ov is None else f"{ov:.2f}",
                "delay_days": "" if dl is None else f"{dl:.1f}",
                "route_id": "" if rid is None else rid,
                "supplier_id": "" if sid is None else sid,
                "carrier_id": "" if cid is None else cid,
                "ActualTransitDays": "" if transit is None else transit,
            }
        )

        # Stats
        rs = reg_stats[reg]
        rs["n"] += 1
        rs["val"] += ov or 0.0
        rs["ship"] += sc or 0.0
        if st == "Delivered":
            rs["ot"] += 1
        else:
            rs["late"] += 1

        ym = od.strftime("%Y-%m") if od else "Unknown"
        ms = month_stats[ym]
        ms["n"] += 1
        ms["val"] += ov or 0.0
        ms["ship"] += sc or 0.0
        if st == "Delivered":
            ms["ot"] += 1
        else:
            ms["late"] += 1
            if dl is not None:
                ms["late_d"] += dl
                ms["late_d_n"] += 1

        if st == "Delayed" and dl is not None:
            late_delays.append(dl)
        if transit is not None:
            transits.append(transit)

        if rid in routes_map:
            org = routes_map[rid]["origin"]
            hs = hub_stats[org]
            hs["n"] += 1
            hs["val"] += ov or 0.0
            hs["ship"] += sc or 0.0
            if st == "Delivered":
                hs["ot"] += 1
            if transit is not None:
                hs["tr_sum"] += transit
                hs["tr_n"] += 1
            cor = routes_map[rid]["CorridorShort"]
            cs = corridor_stats[cor]
            cs["n"] += 1
            cs["val"] += ov or 0.0
            if st == "Delivered":
                cs["ot"] += 1

        if cid in carriers_map:
            cstats = carr_stats[cid]
            cstats["n"] += 1
            cstats["val"] += ov or 0.0
            if st == "Delivered":
                cstats["ot"] += 1
            else:
                cstats["late"] += 1

        if sid in suppliers_map:
            sstats = supp_stats[sid]
            sstats["n"] += 1
            sstats["val"] += ov or 0.0
            if st == "Delivered":
                sstats["ot"] += 1
            else:
                sstats["late"] += 1

    write_csv(
        CLEAN_OUT / "orders_clean.csv",
        [
            "order_id",
            "order_date",
            "delivery_date",
            "promised_delivery_date",
            "shipping_cost",
            "delivery_status",
            "region",
            "order_value",
            "delay_days",
            "route_id",
            "supplier_id",
            "carrier_id",
            "ActualTransitDays",
        ],
        orders_clean,
    )

    # 6. Data Dictionary CSV
    dd_rows = [
        {"Table": "Orders", "Column": "order_id", "Type": "Int64 (PK)", "CleaningRule": "Trimmed, parsed Int64 from numeric text"},
        {"Table": "Orders", "Column": "order_date", "Type": "Date (FK -> DimDate)", "CleaningRule": "Parsed en-US ISO date (2024-01-03..2024-12-31)"},
        {"Table": "Orders", "Column": "delivery_date", "Type": "Date", "CleaningRule": "13 nulls preserved cleanly"},
        {"Table": "Orders", "Column": "promised_delivery_date", "Type": "Date", "CleaningRule": "0 nulls"},
        {"Table": "Orders", "Column": "shipping_cost", "Type": "Double (₹)", "CleaningRule": "Parsed en-US decimal; 18 nulls preserved"},
        {"Table": "Orders", "Column": "delivery_status", "Type": "Text", "CleaningRule": "Trimmed (Delivered / Delayed)"},
        {"Table": "Orders", "Column": "region", "Type": "Text", "CleaningRule": "Trimmed (North / South / West / East / Central)"},
        {"Table": "Orders", "Column": "order_value", "Type": "Double (₹)", "CleaningRule": "Parsed en-US decimal; 13 nulls preserved"},
        {"Table": "Orders", "Column": "delay_days", "Type": "Double (Days)", "CleaningRule": "32/33 blanks imputed via Duration.Days(delivery_date - promised_delivery_date); 1 remains null (no delivery_date)"},
        {"Table": "Orders", "Column": "route_id", "Type": "Int64 (Hidden FK -> Routes)", "CleaningRule": "Float string '2.0' normalized to Int64; 12 nulls preserved"},
        {"Table": "Orders", "Column": "supplier_id", "Type": "Int64 (Hidden FK -> Suppliers)", "CleaningRule": "Float string normalized to Int64; 5 nulls preserved"},
        {"Table": "Orders", "Column": "carrier_id", "Type": "Int64 (Hidden FK -> Carriers)", "CleaningRule": "Float string normalized to Int64; 19 nulls preserved"},
        {"Table": "Orders", "Column": "ActualTransitDays", "Type": "Int64 (Derived)", "CleaningRule": "Computed Duration.Days(delivery_date - order_date)"},
        {"Table": "Routes", "Column": "route_id", "Type": "Int64 (PK)", "CleaningRule": "Unique 1..20"},
        {"Table": "Routes", "Column": "origin / destination", "Type": "Text", "CleaningRule": "2 blank origins and 3 blank destinations labeled 'Unknown'"},
        {"Table": "Routes", "Column": "RouteLabel / CorridorShort", "Type": "Text (Derived)", "CleaningRule": "Standardized 'R01 · CityA → CityB' and 'CityA → CityB'"},
        {"Table": "Routes", "Column": "distance / avg_delivery_time", "Type": "Double", "CleaningRule": "1 null distance preserved"},
        {"Table": "Suppliers", "Column": "supplier_id / SupplierName", "Type": "Int64 (PK) / Text", "CleaningRule": "Generated 'Supplier 01..15' sorted by supplier_id"},
        {"Table": "Suppliers", "Column": "cost_per_unit / lead_time / defect_rate", "Type": "Double", "CleaningRule": "2 null lead_times preserved"},
        {"Table": "Carriers", "Column": "carrier_id / CarrierName", "Type": "Int64 (PK) / Text", "CleaningRule": "Generated 'Carrier 01..10' sorted by carrier_id"},
        {"Table": "Carriers", "Column": "cost_per_km / on_time_rate", "Type": "Double", "CleaningRule": "3 null cost_per_km preserved"},
        {"Table": "DimDate", "Column": "Date..WeekOfYear", "Type": "Time Dimension", "CleaningRule": "Continuous 366-day 2024 calendar with MonthNumber & YearMonthSort keys"},
    ]
    write_csv(CLEAN_OUT / "data_dictionary.csv", ["Table", "Column", "Type", "CleaningRule"], dd_rows)

    tot_orders = len(orders_clean)
    ot_orders = sum(1 for r in orders_clean if r["delivery_status"] == "Delivered")
    late_orders = sum(1 for r in orders_clean if r["delivery_status"] == "Delayed")
    tot_val = sum(float(r["order_value"]) for r in orders_clean if r["order_value"])
    tot_ship = sum(float(r["shipping_cost"]) for r in orders_clean if r["shipping_cost"])
    print(f"Exported raw -> {RAW_OUT}")
    print(f"Exported cleaned -> {CLEAN_OUT}")
    print(f"SUMMARY: Orders={tot_orders}, OT={ot_orders} ({ot_orders/tot_orders*100:.1f}%), Late={late_orders} ({late_orders/tot_orders*100:.1f}%), OrderVal={tot_val:.2f}, ShipCost={tot_ship:.2f} ({tot_ship/tot_val*100:.1f}%)")
    print(f"AUDIT: imputed_delays={imputed_delays}, unrecoverable_delays={unrecoverable_delays}, any_missing_fk={any_missing_fk}, orphans={dict(orphans)}, avg_late_delay={sum(late_delays)/len(late_delays):.2f}d, avg_transit={sum(transits)/len(transits):.2f}d")
    print("REGIONS:", sorted([(k, v["n"], round(v["ot"] / v["n"] * 100, 1), round(v["val"], 2), round(v["ship"], 2)) for k, v in reg_stats.items()], key=lambda x: -x[1]))
    print("MONTHS:", sorted([(k, v["n"], round(v["ot"] / v["n"] * 100, 1), round(v["val"], 2), v["late"], round(v["late_d"] / max(v["late_d_n"], 1), 2)) for k, v in month_stats.items()]))
    print("HUBS:", sorted([(k, v["n"], round(v["ot"] / v["n"] * 100, 1), round(v["val"], 2), round(v["ship"], 2), round(v["tr_sum"] / max(v["tr_n"], 1), 2)) for k, v in hub_stats.items()], key=lambda x: -x[3]))
    print("CARRIERS:", [(f"Carrier {cid:02d}", v["n"], round(v["ot"] / v["n"] * 100, 1), round(carriers_map[cid]["on_time_rate"] * 100, 1), round(v["ot"] / v["n"] * 100 - carriers_map[cid]["on_time_rate"] * 100, 1)) for cid, v in sorted(carr_stats.items())])
    print("SUPPLIERS_BY_DEFECT:", sorted([(f"Supplier {sid:02d}", round(s["defect_rate"] * 100, 2), s["lead_time"], s["cost_per_unit"], supp_stats[sid]["n"], round(supp_stats[sid]["val"], 2), round(supp_stats[sid]["ot"] / supp_stats[sid]["n"] * 100, 1)) for sid, s in suppliers_map.items()], key=lambda x: -x[1]))
    print("TOP_CORRIDORS:", sorted([(k, v["n"], round(v["ot"] / v["n"] * 100, 1), round(v["val"], 2)) for k, v in corridor_stats.items()], key=lambda x: -x[1])[:8])


def main() -> None:
    export_raw()
    export_cleaned_and_audit()


if __name__ == "__main__":
    main()
