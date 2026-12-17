"""Build the Indian Supply Chain & Logistics Power BI Project (.pbip).

Cinematic Navy Hero + Frosted-Glass KPI + Light Analytics Control Tower UI:
- Composites generated dusk logistics hero banner into 2560x1440 (2x Retina)
  PNG templates for each page (dark navy rail, dotted India map, frosted glass
  KPI shells with 4px semantic accents, India regional map panel, and dark Key
  Insights footer strip)
- Transparent clickable actionButton overlays for Page Navigation (including About)
- Live DAX sub-metrics & dynamic Key Insight measures (no hardcoded numbers)
- Clean PBIR charts (lineClusteredColumnComboChart, donutChart with ScopeId
  colors, clusteredBarChart, clusteredColumnChart, styled tableEx scorecards).
"""

from __future__ import annotations

import base64
import csv
import hashlib
import json
import shutil
import subprocess
import tempfile
import uuid
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PROJECT_NAME = "IndianSupplyChainAnalytics"
SM_DIR = BASE_DIR / f"{PROJECT_NAME}.SemanticModel"
RPT_DIR = BASE_DIR / f"{PROJECT_NAME}.Report"
EDGE_EXE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
HERO_IMG = BASE_DIR / "assets" / "hero_and_textures" / "hero_logistics_full.jpg"


def stable_guid(seed_name: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"india-sc-{seed_name}"))


def hex20(seed_name: str) -> str:
    return hashlib.sha1(seed_name.encode("utf-8")).hexdigest()[:20]


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.replace("\r\n", "\n"), encoding="utf-8", newline="\n")


def lit(val: str) -> dict:
    return {"expr": {"Literal": {"Value": val}}}


def solid_color(hex_color: str) -> dict:
    return {"solid": {"color": lit(f"'{hex_color}'")}}


def measure_color(measure_name: str, entity: str = "_Measures") -> dict:
    return {
        "solid": {
            "color": {
                "expr": {
                    "Measure": {
                        "Expression": {"SourceRef": {"Entity": entity}},
                        "Property": measure_name,
                    }
                }
            }
        }
    }


def color_prop(val: str) -> dict:
    return solid_color(val) if val.startswith("#") else measure_color(val)


def build_pbip_root() -> None:
    write_json(
        BASE_DIR / f"{PROJECT_NAME}.pbip",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
            "version": "1.0",
            "artifacts": [{"report": {"path": f"{PROJECT_NAME}.Report"}}],
            "settings": {"enableAutoRecovery": True},
        },
    )


def build_semantic_model() -> None:
    write_json(
        SM_DIR / ".platform",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
            "metadata": {"type": "SemanticModel", "displayName": PROJECT_NAME},
            "config": {"version": "2.0", "logicalId": stable_guid("platform-sm")},
        },
    )

    write_json(
        SM_DIR / "definition.pbism",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
            "version": "4.2",
            "settings": {"qnaEnabled": True},
        },
    )

    def_dir = SM_DIR / "definition"
    write_text(def_dir / "database.tmdl", "database\n\tcompatibilityLevel: 1567\n")

    write_text(
        def_dir / "model.tmdl",
        "\n".join(
            [
                "model Model",
                "\tculture: en-US",
                "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
                "\tsourceQueryCulture: en-US",
                "",
                "ref table DimDate",
                "ref table Carriers",
                "ref table Routes",
                "ref table Suppliers",
                "ref table Orders",
                "ref table _Measures",
                "",
            ]
        ),
    )

    data_path_str = str(DATA_DIR).replace('"', '""')
    write_text(
        def_dir / "expressions.tmdl",
        "\n".join(
            [
                f'expression DataFolderPath = "{data_path_str}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
                f"\tlineageTag: {stable_guid('expr-DataFolderPath')}",
                "",
            ]
        ),
    )

    write_text(
        def_dir / "relationships.tmdl",
        "\n".join(
            [
                f"relationship {stable_guid('rel-orders-date')}",
                "\tfromColumn: Orders.order_date",
                "\ttoColumn: DimDate.Date",
                "",
                f"relationship {stable_guid('rel-orders-route')}",
                "\tfromColumn: Orders.route_id",
                "\ttoColumn: Routes.route_id",
                "",
                f"relationship {stable_guid('rel-orders-supplier')}",
                "\tfromColumn: Orders.supplier_id",
                "\ttoColumn: Suppliers.supplier_id",
                "",
                f"relationship {stable_guid('rel-orders-carrier')}",
                "\tfromColumn: Orders.carrier_id",
                "\ttoColumn: Carriers.carrier_id",
                "",
            ]
        ),
    )

    tables_dir = def_dir / "tables"

    write_text(
        tables_dir / "DimDate.tmdl",
        "\n".join(
            [
                "table DimDate",
                f"\tlineageTag: {stable_guid('tbl-DimDate')}",
                "\tdataCategory: Time",
                "",
                "\tcolumn Date",
                "\t\tdataType: dateTime",
                "\t\tisKey",
                "\t\tformatString: Short Date",
                f"\t\tlineageTag: {stable_guid('col-DimDate-Date')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: Date",
                "",
                "\tcolumn Year",
                "\t\tdataType: int64",
                "\t\tformatString: 0",
                f"\t\tlineageTag: {stable_guid('col-DimDate-Year')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: Year",
                "",
                "\tcolumn Quarter",
                "\t\tdataType: string",
                f"\t\tlineageTag: {stable_guid('col-DimDate-Quarter')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: Quarter",
                "",
                "\tcolumn MonthNumber",
                "\t\tdataType: int64",
                "\t\tformatString: 0",
                f"\t\tlineageTag: {stable_guid('col-DimDate-MonthNumber')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: MonthNumber",
                "",
                "\tcolumn MonthName",
                "\t\tdataType: string",
                f"\t\tlineageTag: {stable_guid('col-DimDate-MonthName')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: MonthName",
                "\t\tsortByColumn: MonthNumber",
                "",
                "\tcolumn MonthShort",
                "\t\tdataType: string",
                f"\t\tlineageTag: {stable_guid('col-DimDate-MonthShort')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: MonthShort",
                "\t\tsortByColumn: MonthNumber",
                "",
                "\tcolumn YearMonth",
                "\t\tdataType: string",
                f"\t\tlineageTag: {stable_guid('col-DimDate-YearMonth')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: YearMonth",
                "\t\tsortByColumn: YearMonthSort",
                "",
                "\tcolumn MonthYearLabel",
                "\t\tdataType: string",
                f"\t\tlineageTag: {stable_guid('col-DimDate-MonthYearLabel')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: MonthYearLabel",
                "\t\tsortByColumn: YearMonthSort",
                "",
                "\tcolumn YearMonthSort",
                "\t\tdataType: int64",
                "\t\tformatString: 0",
                "\t\tisHidden",
                f"\t\tlineageTag: {stable_guid('col-DimDate-YearMonthSort')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: YearMonthSort",
                "",
                "\tcolumn WeekOfYear",
                "\t\tdataType: int64",
                "\t\tformatString: 0",
                f"\t\tlineageTag: {stable_guid('col-DimDate-WeekOfYear')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: WeekOfYear",
                "",
                "\tpartition DimDate = m",
                "\t\tmode: import",
                "\t\tsource =",
                "\t\t\tlet",
                "\t\t\t\tStartDate = #date(2024, 1, 1),",
                "\t\t\t\tEndDate = #date(2024, 12, 31),",
                "\t\t\t\tDayCount = Duration.Days(EndDate - StartDate) + 1,",
                "\t\t\t\tDateList = List.Dates(StartDate, DayCount, #duration(1, 0, 0, 0)),",
                '\t\t\t\tTableFromList = Table.FromList(DateList, Splitter.SplitByNothing(), {"Date"}),',
                '\t\t\t\tTypedDate = Table.TransformColumnTypes(TableFromList, {{"Date", type date}}),',
                '\t\t\t\tAddYear = Table.AddColumn(TypedDate, "Year", each Date.Year([Date]), Int64.Type),',
                '\t\t\t\tAddQuarter = Table.AddColumn(AddYear, "Quarter", each "Q" & Number.ToText(Date.QuarterOfYear([Date])), type text),',
                '\t\t\t\tAddMonthNum = Table.AddColumn(AddQuarter, "MonthNumber", each Date.Month([Date]), Int64.Type),',
                '\t\t\t\tAddMonthName = Table.AddColumn(AddMonthNum, "MonthName", each Date.MonthName([Date], "en-US"), type text),',
                '\t\t\t\tAddMonthShort = Table.AddColumn(AddMonthName, "MonthShort", each Date.ToText([Date], "MMM", "en-US"), type text),',
                '\t\t\t\tAddYearMonth = Table.AddColumn(AddMonthShort, "YearMonth", each Date.ToText([Date], "yyyy-MM", "en-US"), type text),',
                '\t\t\t\tAddMonthYearLabel = Table.AddColumn(AddYearMonth, "MonthYearLabel", each Date.ToText([Date], "MMM yyyy", "en-US"), type text),',
                '\t\t\t\tAddYearMonthSort = Table.AddColumn(AddMonthYearLabel, "YearMonthSort", each Date.Year([Date]) * 100 + Date.Month([Date]), Int64.Type),',
                '\t\t\t\tAddWeek = Table.AddColumn(AddYearMonthSort, "WeekOfYear", each Date.WeekOfYear([Date]), Int64.Type)',
                "\t\t\tin",
                "\t\t\t\tAddWeek",
                "",
            ]
        ),
    )

    write_text(
        tables_dir / "Carriers.tmdl",
        "\n".join(
            [
                "table Carriers",
                f"\tlineageTag: {stable_guid('tbl-Carriers')}",
                "",
                "\tcolumn carrier_id",
                "\t\tdataType: int64",
                "\t\tisKey",
                "\t\tformatString: 0",
                f"\t\tlineageTag: {stable_guid('col-Carriers-id')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: carrier_id",
                "",
                "\tcolumn CarrierName",
                "\t\tdataType: string",
                f"\t\tlineageTag: {stable_guid('col-Carriers-name')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: CarrierName",
                "\t\tsortByColumn: carrier_id",
                "",
                "\tcolumn cost_per_km",
                "\t\tdataType: double",
                "\t\tformatString: #,0.00",
                f"\t\tlineageTag: {stable_guid('col-Carriers-cpk')}",
                "\t\tsummarizeBy: average",
                "\t\tsourceColumn: cost_per_km",
                "",
                "\tcolumn on_time_rate",
                "\t\tdataType: double",
                "\t\tformatString: 0.0%",
                f"\t\tlineageTag: {stable_guid('col-Carriers-otr')}",
                "\t\tsummarizeBy: average",
                "\t\tsourceColumn: on_time_rate",
                "",
                "\tpartition Carriers = m",
                "\t\tmode: import",
                "\t\tsource =",
                "\t\t\tlet",
                '\t\t\t\tSource = Csv.Document(File.Contents(DataFolderPath & "\\carriers_raw.csv"), [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
                "\t\t\t\tPromoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
                '\t\t\t\tCleaned = Table.TransformColumns(Promoted, {{"carrier_id", each Int64.From(Number.FromText(Text.Trim(_), "en-US")), Int64.Type}, {"cost_per_km", each if _ = null or Text.Trim(_) = "" then null else Number.FromText(Text.Trim(_), "en-US"), type number}, {"on_time_rate", each if _ = null or Text.Trim(_) = "" then null else Number.FromText(Text.Trim(_), "en-US"), type number}}),',
                '\t\t\t\tWithName = Table.AddColumn(Cleaned, "CarrierName", each "Carrier " & Text.PadStart(Number.ToText([carrier_id]), 2, "0"), type text)',
                "\t\t\tin",
                "\t\t\t\tWithName",
                "",
            ]
        ),
    )

    write_text(
        tables_dir / "Routes.tmdl",
        "\n".join(
            [
                "table Routes",
                f"\tlineageTag: {stable_guid('tbl-Routes')}",
                "",
                "\tcolumn route_id",
                "\t\tdataType: int64",
                "\t\tisKey",
                "\t\tformatString: 0",
                f"\t\tlineageTag: {stable_guid('col-Routes-id')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: route_id",
                "",
                "\tcolumn origin",
                "\t\tdataType: string",
                f"\t\tlineageTag: {stable_guid('col-Routes-origin')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: origin",
                "",
                "\tcolumn destination",
                "\t\tdataType: string",
                f"\t\tlineageTag: {stable_guid('col-Routes-dest')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: destination",
                "",
                "\tcolumn RouteLabel",
                "\t\tdataType: string",
                f"\t\tlineageTag: {stable_guid('col-Routes-label')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: RouteLabel",
                "\t\tsortByColumn: route_id",
                "",
                "\tcolumn CorridorShort",
                "\t\tdataType: string",
                f"\t\tlineageTag: {stable_guid('col-Routes-short')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: CorridorShort",
                "\t\tsortByColumn: route_id",
                "",
                "\tcolumn distance",
                "\t\tdataType: double",
                "\t\tformatString: #,0.0",
                f"\t\tlineageTag: {stable_guid('col-Routes-dist')}",
                "\t\tsummarizeBy: average",
                "\t\tsourceColumn: distance",
                "",
                "\tcolumn avg_delivery_time",
                "\t\tdataType: double",
                "\t\tformatString: #,0.0",
                f"\t\tlineageTag: {stable_guid('col-Routes-adt')}",
                "\t\tsummarizeBy: average",
                "\t\tsourceColumn: avg_delivery_time",
                "",
                "\tpartition Routes = m",
                "\t\tmode: import",
                "\t\tsource =",
                "\t\t\tlet",
                '\t\t\t\tSource = Csv.Document(File.Contents(DataFolderPath & "\\routes_raw.csv"), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
                "\t\t\t\tPromoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
                '\t\t\t\tCleaned = Table.TransformColumns(Promoted, {{"route_id", each Int64.From(Number.FromText(Text.Trim(_), "en-US")), Int64.Type}, {"origin", each if _ = null or Text.Trim(_) = "" then "Unknown" else Text.Trim(_), type text}, {"destination", each if _ = null or Text.Trim(_) = "" then "Unknown" else Text.Trim(_), type text}, {"distance", each if _ = null or Text.Trim(_) = "" then null else Number.FromText(Text.Trim(_), "en-US"), type number}, {"avg_delivery_time", each if _ = null or Text.Trim(_) = "" then null else Number.FromText(Text.Trim(_), "en-US"), type number}}),',
                '\t\t\t\tWithLabel = Table.AddColumn(Cleaned, "RouteLabel", each "R" & Text.PadStart(Number.ToText([route_id]), 2, "0") & " · " & [origin] & " → " & [destination], type text),',
                '\t\t\t\tWithShort = Table.AddColumn(WithLabel, "CorridorShort", each [origin] & " → " & [destination], type text)',
                "\t\t\tin",
                "\t\t\t\tWithShort",
                "",
            ]
        ),
    )

    write_text(
        tables_dir / "Suppliers.tmdl",
        "\n".join(
            [
                "table Suppliers",
                f"\tlineageTag: {stable_guid('tbl-Suppliers')}",
                "",
                "\tcolumn supplier_id",
                "\t\tdataType: int64",
                "\t\tisKey",
                "\t\tformatString: 0",
                f"\t\tlineageTag: {stable_guid('col-Suppliers-id')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: supplier_id",
                "",
                "\tcolumn SupplierName",
                "\t\tdataType: string",
                f"\t\tlineageTag: {stable_guid('col-Suppliers-name')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: SupplierName",
                "\t\tsortByColumn: supplier_id",
                "",
                "\tcolumn cost_per_unit",
                "\t\tdataType: double",
                "\t\tformatString: ₹#,0.00",
                f"\t\tlineageTag: {stable_guid('col-Suppliers-cpu')}",
                "\t\tsummarizeBy: average",
                "\t\tsourceColumn: cost_per_unit",
                "",
                "\tcolumn lead_time",
                "\t\tdataType: double",
                "\t\tformatString: #,0.0",
                f"\t\tlineageTag: {stable_guid('col-Suppliers-lt')}",
                "\t\tsummarizeBy: average",
                "\t\tsourceColumn: lead_time",
                "",
                "\tcolumn defect_rate",
                "\t\tdataType: double",
                "\t\tformatString: 0.00%",
                f"\t\tlineageTag: {stable_guid('col-Suppliers-dr')}",
                "\t\tsummarizeBy: average",
                "\t\tsourceColumn: defect_rate",
                "",
                "\tpartition Suppliers = m",
                "\t\tmode: import",
                "\t\tsource =",
                "\t\t\tlet",
                '\t\t\t\tSource = Csv.Document(File.Contents(DataFolderPath & "\\suppliers_raw.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
                "\t\t\t\tPromoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
                '\t\t\t\tCleaned = Table.TransformColumns(Promoted, {{"supplier_id", each Int64.From(Number.FromText(Text.Trim(_), "en-US")), Int64.Type}, {"cost_per_unit", each if _ = null or Text.Trim(_) = "" then null else Number.FromText(Text.Trim(_), "en-US"), type number}, {"lead_time", each if _ = null or Text.Trim(_) = "" then null else Number.FromText(Text.Trim(_), "en-US"), type number}, {"defect_rate", each if _ = null or Text.Trim(_) = "" then null else Number.FromText(Text.Trim(_), "en-US"), type number}}),',
                '\t\t\t\tWithName = Table.AddColumn(Cleaned, "SupplierName", each "Supplier " & Text.PadStart(Number.ToText([supplier_id]), 2, "0"), type text)',
                "\t\t\tin",
                "\t\t\t\tWithName",
                "",
            ]
        ),
    )

    write_text(
        tables_dir / "Orders.tmdl",
        "\n".join(
            [
                "table Orders",
                f"\tlineageTag: {stable_guid('tbl-Orders')}",
                "",
                "\tcolumn order_id",
                "\t\tdataType: int64",
                "\t\tisKey",
                "\t\tformatString: 0",
                f"\t\tlineageTag: {stable_guid('col-Orders-id')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: order_id",
                "",
                "\tcolumn order_date",
                "\t\tdataType: dateTime",
                "\t\tformatString: Short Date",
                f"\t\tlineageTag: {stable_guid('col-Orders-orderdate')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: order_date",
                "",
                "\tcolumn delivery_date",
                "\t\tdataType: dateTime",
                "\t\tformatString: Short Date",
                f"\t\tlineageTag: {stable_guid('col-Orders-delivdate')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: delivery_date",
                "",
                "\tcolumn promised_delivery_date",
                "\t\tdataType: dateTime",
                "\t\tformatString: Short Date",
                f"\t\tlineageTag: {stable_guid('col-Orders-promdate')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: promised_delivery_date",
                "",
                "\tcolumn shipping_cost",
                "\t\tdataType: double",
                "\t\tformatString: ₹#,0",
                f"\t\tlineageTag: {stable_guid('col-Orders-shipcost')}",
                "\t\tsummarizeBy: sum",
                "\t\tsourceColumn: shipping_cost",
                "",
                "\tcolumn delivery_status",
                "\t\tdataType: string",
                f"\t\tlineageTag: {stable_guid('col-Orders-status')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: delivery_status",
                "",
                "\tcolumn region",
                "\t\tdataType: string",
                f"\t\tlineageTag: {stable_guid('col-Orders-region')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: region",
                "",
                "\tcolumn order_value",
                "\t\tdataType: double",
                "\t\tformatString: ₹#,0",
                f"\t\tlineageTag: {stable_guid('col-Orders-orderval')}",
                "\t\tsummarizeBy: sum",
                "\t\tsourceColumn: order_value",
                "",
                "\tcolumn delay_days",
                "\t\tdataType: double",
                "\t\tformatString: #,0.0",
                f"\t\tlineageTag: {stable_guid('col-Orders-delaydays')}",
                "\t\tsummarizeBy: average",
                "\t\tsourceColumn: delay_days",
                "",
                "\tcolumn route_id",
                "\t\tdataType: int64",
                "\t\tisHidden",
                "\t\tformatString: 0",
                f"\t\tlineageTag: {stable_guid('col-Orders-routeid')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: route_id",
                "",
                "\tcolumn supplier_id",
                "\t\tdataType: int64",
                "\t\tisHidden",
                "\t\tformatString: 0",
                f"\t\tlineageTag: {stable_guid('col-Orders-supplierid')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: supplier_id",
                "",
                "\tcolumn carrier_id",
                "\t\tdataType: int64",
                "\t\tisHidden",
                "\t\tformatString: 0",
                f"\t\tlineageTag: {stable_guid('col-Orders-carrierid')}",
                "\t\tsummarizeBy: none",
                "\t\tsourceColumn: carrier_id",
                "",
                "\tcolumn ActualTransitDays",
                "\t\tdataType: int64",
                "\t\tformatString: 0",
                f"\t\tlineageTag: {stable_guid('col-Orders-transit')}",
                "\t\tsummarizeBy: average",
                "\t\tsourceColumn: ActualTransitDays",
                "",
                "\tpartition Orders = m",
                "\t\tmode: import",
                "\t\tsource =",
                "\t\t\tlet",
                '\t\t\t\tSource = Csv.Document(File.Contents(DataFolderPath & "\\orders_raw.csv"), [Delimiter=",", Columns=12, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
                "\t\t\t\tPromoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
                '\t\t\t\tParseInt = (v as nullable text) as nullable number => if v = null or Text.Trim(v) = "" then null else Int64.From(Number.FromText(Text.Trim(v), "en-US")),',
                '\t\t\t\tParseNum = (v as nullable text) as nullable number => if v = null or Text.Trim(v) = "" then null else Number.FromText(Text.Trim(v), "en-US"),',
                '\t\t\t\tParseDate = (v as nullable text) as nullable date => if v = null or Text.Trim(v) = "" then null else Date.FromText(Text.Trim(v), "en-US"),',
                '\t\t\t\tCleaned = Table.TransformColumns(Promoted, {{"order_id", ParseInt, Int64.Type}, {"order_date", ParseDate, type date}, {"delivery_date", ParseDate, type date}, {"promised_delivery_date", ParseDate, type date}, {"shipping_cost", ParseNum, type number}, {"delivery_status", each Text.Trim(_), type text}, {"region", each Text.Trim(_), type text}, {"order_value", ParseNum, type number}, {"delay_days", ParseNum, type number}, {"route_id", ParseInt, Int64.Type}, {"supplier_id", ParseInt, Int64.Type}, {"carrier_id", ParseInt, Int64.Type}}),',
                '\t\t\t\tFillDelay = Table.AddColumn(Cleaned, "delay_days_clean", each if [delay_days] <> null then [delay_days] else if [delivery_date] <> null and [promised_delivery_date] <> null then Duration.Days([delivery_date] - [promised_delivery_date]) else null, type number),',
                '\t\t\t\tDropOldDelay = Table.RemoveColumns(FillDelay, {"delay_days"}),',
                '\t\t\t\tRenameDelay = Table.RenameColumns(DropOldDelay, {{"delay_days_clean", "delay_days"}}),',
                '\t\t\t\tWithTransit = Table.AddColumn(RenameDelay, "ActualTransitDays", each if [delivery_date] <> null and [order_date] <> null then Duration.Days([delivery_date] - [order_date]) else null, Int64.Type)',
                "\t\t\tin",
                "\t\t\t\tWithTransit",
                "",
            ]
        ),
    )

    measures_defs = [
        ("Total Orders", "COUNTROWS(Orders)", "#,0", "01. Order & Revenue"),
        ("Total Order Value", "SUM(Orders[order_value])", "₹#,0", "01. Order & Revenue"),
        ("Avg Order Value", "AVERAGE(Orders[order_value])", "₹#,0", "01. Order & Revenue"),
        ("On-Time Orders", 'CALCULATE(COUNTROWS(Orders), Orders[delivery_status] = "Delivered")', "#,0", "02. Delivery & Delays"),
        ("Delayed Orders", 'CALCULATE(COUNTROWS(Orders), Orders[delivery_status] = "Delayed")', "#,0", "02. Delivery & Delays"),
        ("On-Time Delivery %", "DIVIDE([On-Time Orders], [Total Orders], 0)", "0.0%", "02. Delivery & Delays"),
        ("Delay Rate %", "DIVIDE([Delayed Orders], [Total Orders], 0)", "0.0%", "02. Delivery & Delays"),
        ("Avg Delay (Days)", 'AVERAGE(Orders[delay_days])', '0.0" Days"', "02. Delivery & Delays"),
        ("Avg Delay (Late Orders)", 'VAR LateAvg = CALCULATE(AVERAGE(Orders[delay_days]), Orders[delivery_status] = "Delayed") RETURN COALESCE(LateAvg, 0)', '0.0" Days"', "02. Delivery & Delays"),
        ("Avg Actual Transit Days", 'AVERAGE(Orders[ActualTransitDays])', '0.0" Days"', "02. Delivery & Delays"),
        ("Total Shipping Cost", "SUM(Orders[shipping_cost])", "₹#,0", "03. Cost & Efficiency"),
        ("Avg Shipping Cost / Order", "AVERAGE(Orders[shipping_cost])", "₹#,0", "03. Cost & Efficiency"),
        ("Shipping Cost Ratio %", "DIVIDE([Total Shipping Cost], [Total Order Value], 0)", "0.0%", "03. Cost & Efficiency"),
        ("Net Order Value", "[Total Order Value] - [Total Shipping Cost]", "₹#,0", "03. Cost & Efficiency"),
        ("Active Routes", "DISTINCTCOUNTNOBLANK(Orders[route_id])", "#,0", "04. Network & Partners"),
        ("Avg Route Distance (km)", 'CALCULATE(AVERAGE(Routes[distance]), CROSSFILTER(Orders[route_id], Routes[route_id], Both))', '#,0" km"', "04. Network & Partners"),
        ("Avg Carrier On-Time Rate", "CALCULATE(AVERAGE(Carriers[on_time_rate]), CROSSFILTER(Orders[carrier_id], Carriers[carrier_id], Both))", "0.0%", "04. Network & Partners"),
        ("Active Suppliers", "DISTINCTCOUNTNOBLANK(Orders[supplier_id])", "#,0", "04. Network & Partners"),
        ("Avg Supplier Lead Time", 'CALCULATE(AVERAGE(Suppliers[lead_time]), CROSSFILTER(Orders[supplier_id], Suppliers[supplier_id], Both))', '0.0" Days"', "04. Network & Partners"),
        ("Avg Supplier Defect Rate", "CALCULATE(AVERAGE(Suppliers[defect_rate]), CROSSFILTER(Orders[supplier_id], Suppliers[supplier_id], Both))", "0.00%", "04. Network & Partners"),
        ("Avg Cost per Unit", "CALCULATE(AVERAGE(Suppliers[cost_per_unit]), CROSSFILTER(Orders[supplier_id], Suppliers[supplier_id], Both))", "₹#,0", "04. Network & Partners"),
        # Live Dynamic Insights, Filter Context & Live SVG Visuals
        ("Dynamic Filter Context", 'VAR RegSel = IF(ISFILTERED(Orders[region]), IF(COUNTROWS(VALUES(Orders[region])) > 2, FORMAT(COUNTROWS(VALUES(Orders[region])), "0") & " Regions", CONCATENATEX(VALUES(Orders[region]), Orders[region], ", ")), "All Regions") VAR MonSel = IF(ISFILTERED(DimDate[MonthShort]), IF(COUNTROWS(VALUES(DimDate[MonthShort])) > 3, FORMAT(COUNTROWS(VALUES(DimDate[MonthShort])), "0") & " Months", CONCATENATEX(VALUES(DimDate[MonthShort]), DimDate[MonthShort], ", ")), "Full Year 2024") VAR StaSel = IF(ISFILTERED(Orders[delivery_status]), CONCATENATEX(VALUES(Orders[delivery_status]), Orders[delivery_status], ", "), "All Statuses") VAR OrgSel = IF(ISFILTERED(Routes[origin]), " · Hub: " & IF(COUNTROWS(VALUES(Routes[origin])) > 2, FORMAT(COUNTROWS(VALUES(Routes[origin])), "0") & " Hubs", CONCATENATEX(VALUES(Routes[origin]), Routes[origin], ", ")), "") VAR CarSel = IF(ISFILTERED(Carriers[CarrierName]), " · Carrier: " & IF(COUNTROWS(VALUES(Carriers[CarrierName])) > 1, FORMAT(COUNTROWS(VALUES(Carriers[CarrierName])), "0") & " Carriers", CONCATENATEX(VALUES(Carriers[CarrierName]), Carriers[CarrierName], ", ")), "") VAR SupSel = IF(ISFILTERED(Suppliers[SupplierName]), " · Supplier: " & IF(COUNTROWS(VALUES(Suppliers[SupplierName])) > 1, FORMAT(COUNTROWS(VALUES(Suppliers[SupplierName])), "0") & " Suppliers", CONCATENATEX(VALUES(Suppliers[SupplierName]), Suppliers[SupplierName], ", ")), "") RETURN "Live Scope: " & RegSel & " · " & MonSel & " · " & StaSel & OrgSel & CarSel & SupSel & "  (" & FORMAT(COALESCE([Total Orders], 0), "#,0") & " Orders)"', "@", "05. Dynamic Insights"),
        ("India Region Map SVG", build_india_svg_dax_expr(), "@", "05. Dynamic Insights", "ImageUrl"),
        ("Delivery Health Status", 'IF([Total Orders] = 0, "—", IF([On-Time Delivery %] >= 0.65, "On Track", IF([On-Time Delivery %] >= 0.45, "Watch", "At Risk")))', "@", "05. Dynamic Insights"),
        ("Sub Total Orders", 'FORMAT(COALESCE([On-Time Orders], 0), "#,0") & " On-Time · " & FORMAT(COALESCE([Delayed Orders], 0), "#,0") & " Late"', "@", "05. Dynamic Insights"),
        ("Sub Order Value", '"Avg " & FORMAT(COALESCE([Avg Order Value], 0), "₹#,0") & " / Order"', "@", "05. Dynamic Insights"),
        ("Sub On-Time", 'FORMAT(COALESCE([On-Time Orders], 0), "#,0") & " of " & FORMAT(COALESCE([Total Orders], 0), "#,0") & " Delivered"', "@", "05. Dynamic Insights"),
        ("Sub Avg Delay", 'FORMAT([Delay Rate %], "0.0%") & " Late Share"', "@", "05. Dynamic Insights"),
        ("Sub Shipping Cost", 'FORMAT([Shipping Cost Ratio %], "0.0%") & " of Order Value"', "@", "05. Dynamic Insights"),
        ("Sub Active Routes", 'FORMAT(CALCULATE(DISTINCTCOUNTNOBLANK(Routes[origin]), CROSSFILTER(Orders[route_id], Routes[route_id], Both), NOT(ISBLANK(Orders[route_id]))), "#,0") & " Hubs · " & FORMAT(COALESCE([Total Orders], 0), "#,0") & " Orders"', "@", "05. Dynamic Insights"),
        ("Sub Route Distance", 'VAR EstT = CALCULATE(AVERAGE(Routes[avg_delivery_time]), CROSSFILTER(Orders[route_id], Routes[route_id], Both)) RETURN "Avg Est. Transit " & FORMAT(COALESCE(EstT, 0), "0.0") & "d"', "@", "05. Dynamic Insights"),
        ("Sub Carrier Benchmark", '"Actual OT " & FORMAT([On-Time Delivery %], "0.0%") & " (" & FORMAT(COALESCE([On-Time Orders], 0), "#,0") & ")"', "@", "05. Dynamic Insights"),
        ("Sub Shipping Ratio", 'FORMAT(COALESCE([Total Shipping Cost], 0), "₹#,0") & " Total Freight"', "@", "05. Dynamic Insights"),
        ("Sub Active Suppliers", 'FORMAT(COALESCE([Total Orders], 0), "#,0") & " Orders · " & FORMAT(COALESCE([Avg Order Value], 0), "₹#,0") & " Avg"', "@", "05. Dynamic Insights"),
        ("Sub Lead Time", '"Actual Transit " & FORMAT(COALESCE([Avg Actual Transit Days], 0), "0.0") & "d Avg"', "@", "05. Dynamic Insights"),
        ("Sub Defect Rate", 'VAR ActiveS = FILTER(VALUES(Suppliers[SupplierName]), [Total Orders] > 0 && NOT(ISBLANK(Suppliers[SupplierName]))) VAR TopS = TOPN(1, ActiveS, [Avg Supplier Defect Rate], DESC, Suppliers[SupplierName], ASC) VAR SName = CONCATENATEX(TopS, Suppliers[SupplierName], ", ") VAR SRate = CALCULATE([Avg Supplier Defect Rate], TopS) RETURN IF(ISEMPTY(TopS), "No active suppliers", "Peak: " & SName & " (" & FORMAT(COALESCE(SRate, 0), "0.0%") & ")")', "@", "05. Dynamic Insights"),
        ("Sub Unit Cost", '"Shipping " & FORMAT(COALESCE([Avg Shipping Cost / Order], 0), "₹#,0") & " / Order"', "@", "05. Dynamic Insights"),
        # Live Key Insights Footer Banner (BLANK, COALESCE & tie guarded)
        ("Insight Top Region", 'VAR ActiveR = FILTER(VALUES(Orders[region]), [Total Orders] > 0 && NOT(ISBLANK(Orders[region]))) VAR TopR = TOPN(1, ActiveR, [Total Orders], DESC, Orders[region], ASC) VAR RName = CONCATENATEX(TopR, Orders[region], ", ") VAR ROrders = CALCULATE([Total Orders], TopR) RETURN IF(ISEMPTY(TopR), "No matching orders", RName & " leads (" & FORMAT(COALESCE(ROrders, 0), "#,0") & " orders)")', "@", "05. Dynamic Insights"),
        ("Insight Late Exposure", 'FORMAT(COALESCE([Delayed Orders], 0), "#,0") & " late orders (" & FORMAT(COALESCE([Avg Delay (Late Orders)], 0), "0.0") & "d avg)"', "@", "05. Dynamic Insights"),
        ("Insight Top Hub", 'VAR ActiveH = FILTER(VALUES(Routes[origin]), [Total Orders] > 0 && NOT(ISBLANK(Routes[origin]))) VAR TopH = TOPN(1, ActiveH, [Total Order Value], DESC, Routes[origin], ASC) VAR HName = CONCATENATEX(TopH, Routes[origin], ", ") VAR HVal = COALESCE(CALCULATE([Total Order Value], TopH), 0) RETURN IF(ISEMPTY(TopH), "Top Hub: N/A", "Top Hub: " & HName & " (₹" & FORMAT(DIVIDE(HVal, 1000, 0), "#,0") & "K)")', "@", "05. Dynamic Insights"),
        ("Insight Defect Watch", 'VAR ActiveS = FILTER(VALUES(Suppliers[SupplierName]), [Total Orders] > 0 && NOT(ISBLANK(Suppliers[SupplierName]))) VAR TopS = TOPN(1, ActiveS, [Avg Supplier Defect Rate], DESC, Suppliers[SupplierName], ASC) VAR SName = CONCATENATEX(TopS, Suppliers[SupplierName], ", ") VAR SRate = CALCULATE([Avg Supplier Defect Rate], TopS) RETURN IF(ISEMPTY(TopS), "Defect: N/A", SName & " (" & FORMAT(COALESCE(SRate, 0), "0.0%") & " defect)")', "@", "05. Dynamic Insights"),
        # Live Model Metadata Measures (Page 4)
        ("Model Dataset Summary", 'FORMAT(COALESCE(COUNTROWS(Orders), 0), "#,0") & " Orders · " & FORMAT(COALESCE(COUNTROWS(Routes), 0), "#,0") & " Routes · " & FORMAT(COALESCE(COUNTROWS(Suppliers), 0), "#,0") & " Suppliers · " & FORMAT(COALESCE(COUNTROWS(Carriers), 0), "#,0") & " Carriers"', "@", "06. Model Metadata"),
        ("Model Order Span", 'VAR MinD = MIN(Orders[order_date]) RETURN IF(ISBLANK(MinD), "No matching orders", FORMAT(MinD, "dd MMM yyyy") & " – " & FORMAT(MAX(Orders[order_date]), "dd MMM yyyy"))', "@", "06. Model Metadata"),
        ("Model Calendar Span", 'FORMAT(COALESCE(COUNTROWS(DimDate), 0), "#,0") & " Days (" & FORMAT(MIN(DimDate[Date]), "yyyy-MM-dd") & " to " & FORMAT(MAX(DimDate[Date]), "yyyy-MM-dd") & ")"', "@", "06. Model Metadata"),
        ("Model Missing FKs", 'FORMAT(COALESCE(CALCULATE(COUNTROWS(Orders), ISBLANK(Orders[route_id])), 0), "#,0") & " route · " & FORMAT(COALESCE(CALCULATE(COUNTROWS(Orders), ISBLANK(Orders[supplier_id])), 0), "#,0") & " supplier · " & FORMAT(COALESCE(CALCULATE(COUNTROWS(Orders), ISBLANK(Orders[carrier_id])), 0), "#,0") & " carrier"', "@", "06. Model Metadata"),
        # Dynamic Conditional Color Thresholds (bound via Field Value formatting)
        ("Color KPI On-Time", 'IF([Total Orders] = 0, "#94A3B8", IF([On-Time Delivery %] >= 0.70, "#34D399", IF([On-Time Delivery %] >= 0.50, "#FBBF24", "#FCA5A5")))', "@", "07. Dynamic Conditional Colors"),
        ("Color KPI Delay", 'IF([Delayed Orders] = 0 || [Delay Rate %] < 0.25, "#34D399", IF([Delay Rate %] < 0.45, "#FBBF24", "#FCA5A5"))', "@", "07. Dynamic Conditional Colors"),
        ("Color KPI Cost Ratio", 'IF([Total Order Value] = 0, "#94A3B8", IF([Shipping Cost Ratio %] <= 0.28, "#34D399", IF([Shipping Cost Ratio %] <= 0.36, "#FBBF24", "#FCA5A5")))', "@", "07. Dynamic Conditional Colors"),
        ("Color KPI Defect", 'VAR d = COALESCE([Avg Supplier Defect Rate], 0) RETURN IF([Total Orders] = 0, "#94A3B8", IF(d <= 0.03, "#34D399", IF(d <= 0.075, "#FBBF24", "#FCA5A5")))', "@", "07. Dynamic Conditional Colors"),
        ("Chart Color Defect Bar", 'VAR d = COALESCE([Avg Supplier Defect Rate], 0) RETURN IF(d >= 0.075, "#DC2626", IF(d >= 0.03, "#F59E0B", "#0EA5E9"))', "@", "07. Dynamic Conditional Colors"),
        ("Chart Color Transit Bar", 'VAR t = COALESCE([Avg Actual Transit Days], 0) RETURN IF(t > 8.2, "#EF4444", IF(t > 7.6, "#F59E0B", IF(t > 7.2, "#0EA5E9", "#0F3460")))', "@", "07. Dynamic Conditional Colors"),
        ("Table Color On-Time", 'IF([Total Orders] = 0, "#64748B", IF([On-Time Delivery %] >= 0.55, "#047857", IF([On-Time Delivery %] >= 0.40, "#B45309", "#DC2626")))', "@", "07. Dynamic Conditional Colors"),
        ("Table Color Order Delay", 'VAR d = COALESCE(AVERAGE(Orders[delay_days]), 0) RETURN IF(d <= 0, "#047857", IF(d <= 3, "#B45309", "#DC2626"))', "@", "07. Dynamic Conditional Colors"),
    ]

    m_lines = ["table _Measures", f"\tlineageTag: {stable_guid('tbl-Measures')}", ""]
    for item in measures_defs:
        name, expr, fmt, folder = item[:4]
        data_cat = item[4] if len(item) > 4 else None
        m_lines.extend(
            [
                f"\tmeasure '{name}' = {expr}",
                f"\t\tformatString: {fmt}",
                *([f"\t\tdataCategory: {data_cat}"] if data_cat else []),
                f'\t\tdisplayFolder: "{folder}"',
                f"\t\tlineageTag: {stable_guid('m-' + name)}",
                "",
            ]
        )
    m_lines.extend(
        [
            "\tcolumn _Placeholder",
            "\t\tdataType: int64",
            "\t\tisHidden",
            "\t\tformatString: 0",
            f"\t\tlineageTag: {stable_guid('col-Measures-placeholder')}",
            "\t\tsummarizeBy: none",
            "\t\tsourceColumn: _Placeholder",
            "",
            "\tpartition _Measures = m",
            "\t\tmode: import",
            "\t\tsource =",
            "\t\t\tlet",
            '\t\t\t\tSource = #table({"_Placeholder"}, {{1}})',
            "\t\t\tin",
            "\t\t\t\tSource",
            "",
        ]
    )
    write_text(tables_dir / "_Measures.tmdl", "\n".join(m_lines))


def svg_kpi_icon(kind: str, color: str) -> str:
    icons = {
        "box": f'<path d="M8 2l6 3.2v5.6L8 14l-6-3.2V5.2L8 2zm0 0v6m6-2.8L8 8 2 5.2" fill="none" stroke="{color}" stroke-width="1.65" stroke-linejoin="round"/>',
        "rupee": f'<path d="M4.5 3.5h7M4.5 6.5h7M4.5 3.5c2.4 0 4 1.2 4 3s-1.6 3-4 3l4.5 4" fill="none" stroke="{color}" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>',
        "check": f'<circle cx="8" cy="8" r="6" fill="none" stroke="{color}" stroke-width="1.65"/><path d="M5.2 8.2l1.9 1.9 3.7-4" fill="none" stroke="{color}" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>',
        "clock": f'<circle cx="8" cy="8" r="6" fill="none" stroke="{color}" stroke-width="1.65"/><path d="M8 4.8v3.4l2.4 1.4" fill="none" stroke="{color}" stroke-width="1.75" stroke-linecap="round"/>',
        "coins": f'<ellipse cx="8" cy="5" rx="4.5" ry="1.8" fill="none" stroke="{color}" stroke-width="1.65"/><path d="M3.5 5v3c0 1 2 1.8 4.5 1.8s4.5-.8 4.5-1.8V5M3.5 8v3c0 1 2 1.8 4.5 1.8s4.5-.8 4.5-1.8V8" fill="none" stroke="{color}" stroke-width="1.65"/>',
        "route": f'<circle cx="4" cy="12" r="2" fill="none" stroke="{color}" stroke-width="1.65"/><circle cx="12" cy="4" r="2" fill="none" stroke="{color}" stroke-width="1.65"/><path d="M5.6 10.6C7 8 9 8 10.4 5.4" fill="none" stroke="{color}" stroke-width="1.65" stroke-linecap="round"/>',
        "shield": f'<path d="M8 2l5 2v4c0 3.2-2.1 5.2-5 6-2.9-.8-5-2.8-5-6V4l5-2z" fill="none" stroke="{color}" stroke-width="1.65" stroke-linejoin="round"/>',
    }
    return icons.get(kind, icons["box"])


def svg_card_icon(kind: str) -> str:
    """Crisp 12x12 white/cyan vector glyph centered inside 20x20 dark navy card header badge."""
    icons = {
        "chart": '<rect x="1.5" y="7" width="2" height="4.5" rx="0.5" fill="#38BDF8"/><rect x="5" y="4.5" width="2" height="7" rx="0.5" fill="#FFFFFF"/><rect x="8.5" y="2.5" width="2" height="9" rx="0.5" fill="#38BDF8"/><path d="M1.5 5.5l3.5-2 3.5-1.5 2.5-1" fill="none" stroke="#FBBF24" stroke-width="1.2" stroke-linecap="round"/>',
        "pin": '<path d="M6 1.2a3.6 3.6 0 0 0-3.6 3.6c0 2.7 3.6 6.2 3.6 6.2s3.6-3.5 3.6-6.2A3.6 3.6 0 0 0 6 1.2z" fill="none" stroke="#38BDF8" stroke-width="1.35"/><circle cx="6" cy="4.8" r="1.3" fill="#FFFFFF"/>',
        "pie": '<path d="M6 1.2A4.8 4.8 0 1 0 10.8 6H6V1.2z" fill="none" stroke="#FFFFFF" stroke-width="1.3" stroke-linejoin="round"/><path d="M7.5 1.4A4.6 4.6 0 0 1 10.6 4.5H7.5V1.4z" fill="#38BDF8"/>',
        "truck": '<rect x="1" y="3.5" width="6.2" height="5" rx="0.8" fill="none" stroke="#FFFFFF" stroke-width="1.2"/><path d="M7.2 5h2.2l1.4 1.6v1.9H7.2V5z" fill="none" stroke="#38BDF8" stroke-width="1.2"/><circle cx="3.2" cy="9.8" r="1.1" fill="#FFFFFF"/><circle cx="9" cy="9.8" r="1.1" fill="#38BDF8"/>',
        "trophy": '<path d="M3.2 2h5.6v3.2a2.8 2.8 0 0 1-5.6 0V2z" fill="none" stroke="#FBBF24" stroke-width="1.25"/><path d="M3.2 2.8H1.8v1.4c0 .8.6 1.4 1.4 1.4M8.8 2.8h1.4v1.4c0 .8-.6 1.4-1.4 1.4M6 8v2.2M4 10.5h4" fill="none" stroke="#FFFFFF" stroke-width="1.2" stroke-linecap="round"/>',
        "clock": '<circle cx="6" cy="6" r="4.6" fill="none" stroke="#38BDF8" stroke-width="1.3"/><path d="M6 3.4v2.8l2 1.1" fill="none" stroke="#FFFFFF" stroke-width="1.3" stroke-linecap="round"/>',
        "table": '<rect x="1.2" y="2" width="9.6" height="8" rx="1" fill="none" stroke="#FFFFFF" stroke-width="1.2"/><line x1="1.2" y1="4.6" x2="10.8" y2="4.6" stroke="#38BDF8" stroke-width="1.2"/><line x1="4.8" y1="4.6" x2="4.8" y2="10" stroke="#94A3B8" stroke-width="1"/>',
        "shield": '<path d="M6 1.3l4 1.6v3c0 2.4-1.7 4-4 4.8-2.3-.8-4-2.4-4-4.8v-3l4-1.6z" fill="none" stroke="#FCA5A5" stroke-width="1.3" stroke-linejoin="round"/>',
        "rupee": '<path d="M3 2.5h6M3 5h6M3 2.5c2 0 3.3 1 3.3 2.5S5 7.5 3 7.5l3.6 3" fill="none" stroke="#34D399" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>',
        "database": '<ellipse cx="6" cy="3" rx="4.2" ry="1.4" fill="none" stroke="#38BDF8" stroke-width="1.25"/><path d="M1.8 3v6c0 .8 1.9 1.4 4.2 1.4s4.2-.6 4.2-1.4V3M1.8 6c0 .8 1.9 1.4 4.2 1.4s4.2-.6 4.2-1.4" fill="none" stroke="#FFFFFF" stroke-width="1.15"/>',
        "schema": '<rect x="4" y="1.4" width="4" height="2.4" rx="0.6" fill="#38BDF8"/><rect x="1" y="8" width="3.5" height="2.4" rx="0.6" fill="#FFFFFF"/><rect x="7.5" y="8" width="3.5" height="2.4" rx="0.6" fill="#FFFFFF"/><path d="M6 3.8v2.2M2.8 8V6h6.4v2" fill="none" stroke="#94A3B8" stroke-width="1.1"/>',
        "pipeline": '<circle cx="2.6" cy="6" r="1.6" fill="#38BDF8"/><circle cx="9.4" cy="3" r="1.4" fill="#FFFFFF"/><circle cx="9.4" cy="9" r="1.4" fill="#FFFFFF"/><path d="M4.1 5.4l3.8-2M4.1 6.6l3.8 2" stroke="#94A3B8" stroke-width="1.2" stroke-linecap="round"/>',
        "formula": '<path d="M3 2.5h6l-3 3.5 3 3.5H3" fill="none" stroke="#34D399" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>',
    }
    return icons.get(kind, icons["chart"])


INDIA_GEO_FILE = Path(__file__).resolve().parent / "india_states_clean.json"
_INDIA_GEO_CACHE: dict | None = None


def _load_india_geometry() -> dict:
    """Load real simplified 36-state/UT India geometry and projected logistics hubs."""
    global _INDIA_GEO_CACHE
    if _INDIA_GEO_CACHE is None:
        _INDIA_GEO_CACHE = json.loads(INDIA_GEO_FILE.read_text(encoding="utf-8"))
    return _INDIA_GEO_CACHE


def _point_in_poly(px: float, py: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if ((y1 > py) != (y2 > py)) and (px < (x2 - x1) * (py - y1) / ((y2 - y1) or 1e-9) + x1):
            inside = not inside
    return inside


def load_live_region_counts() -> dict[str, int]:
    """Compute live order counts per region directly from data/orders_raw.csv."""
    orders_csv = DATA_DIR / "orders_raw.csv"
    counts: Counter[str] = Counter()
    with orders_csv.open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            reg = (row.get("region") or "").strip()
            if reg:
                counts[reg] += 1
    return dict(counts)


def build_sidebar_india_constellation() -> str:
    """Cartographic dotted-constellation India map + 8 glowing logistics hubs."""
    geo = _load_india_geometry()
    width = float(geo["width"])
    height = float(geo["height"])
    state_polys: list[tuple[list[tuple[float, float]], tuple[float, float, float, float]]] = []
    for st in geo["states"]:
        pts = [(float(x), float(y)) for x, y in st["points"]]
        if len(pts) < 3:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        state_polys.append((pts, (min(xs), min(ys), max(xs), max(ys))))

    dots: list[str] = []
    hit_polys: set[int] = set()
    y = 2.0
    row_idx = 0
    step = 2.9
    while y <= height - 1.5:
        x = 2.0 + (step * 0.5 if row_idx % 2 else 0.0)
        while x <= width - 1.5:
            matched_idx = None
            for idx, (poly, (minx, miny, maxx, maxy)) in enumerate(state_polys):
                if minx <= x <= maxx and miny <= y <= maxy and _point_in_poly(x, y, poly):
                    matched_idx = idx
                    break
            if matched_idx is not None:
                hit_polys.add(matched_idx)
                op = 0.48 + 0.34 * (((int(x * 7 + y * 13)) % 5) / 4.0)
                col = "#7DD3FC" if ((int(x + y)) % 3 == 0) else "#38BDF8"
                dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="0.82" fill="{col}" fill-opacity="{op:.2f}"/>')
            x += step
        y += step
        row_idx += 1

    # Ensure tiny island/UT polygons (e.g., Lakshadweep, A&N, Goa, Daman) remain dotted
    for idx, (poly, _) in enumerate(state_polys):
        if idx not in hit_polys:
            cx = sum(p[0] for p in poly) / len(poly)
            cy = sum(p[1] for p in poly) / len(poly)
            dots.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="0.78" fill="#7DD3FC" fill-opacity="0.72"/>')

    outlines = [
        f'<polygon points="{" ".join(f"{px:.1f},{py:.1f}" for px, py in poly)}" fill="#122B54" fill-opacity="0.24" stroke="#38BDF8" stroke-opacity="0.20" stroke-width="0.40" stroke-linejoin="round"/>'
        for poly, _ in state_polys
    ]
    hub_map = {h["name"]: (float(h["x"]), float(h["y"])) for h in geo["hubs"]}
    corridors = [
        ("Delhi", "Jaipur"),
        ("Delhi", "Kolkata"),
        ("Delhi", "Hyderabad"),
        ("Jaipur", "Mumbai"),
        ("Mumbai", "Pune"),
        ("Mumbai", "Hyderabad"),
        ("Pune", "Bangalore"),
        ("Hyderabad", "Bangalore"),
        ("Hyderabad", "Chennai"),
        ("Hyderabad", "Kolkata"),
        ("Bangalore", "Chennai"),
        ("Chennai", "Kolkata"),
    ]
    lines_svg = [
        f'<line x1="{hub_map[a][0]:.1f}" y1="{hub_map[a][1]:.1f}" x2="{hub_map[b][0]:.1f}" y2="{hub_map[b][1]:.1f}" stroke="#7DD3FC" stroke-opacity="0.58" stroke-width="0.72" stroke-dasharray="2.1 1.9"/>'
        for a, b in corridors
        if a in hub_map and b in hub_map
    ]
    nodes_svg = [
        f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="4.0" fill="#0EA5E9" fill-opacity="0.30"/><circle cx="{hx:.1f}" cy="{hy:.1f}" r="1.85" fill="#E0F2FE"/>'
        for hx, hy in hub_map.values()
    ]
    return "\n    ".join(outlines + dots + lines_svg + nodes_svg)


def build_india_choropleth_svg(region_counts: dict[str, int]) -> str:
    """Complete 36-state/UT India choropleth shaded dynamically from live orders_raw.csv counts."""
    geo = _load_india_geometry()
    all_regions = sorted({st["region"] for st in geo["states"]})
    palette = ["#0F3460", "#1E40AF", "#2563EB", "#3B82F6", "#60A5FA"]
    distinct_counts = sorted({region_counts.get(r, 0) for r in all_regions}, reverse=True)
    count_to_color = {cnt: palette[min(idx, len(palette) - 1)] for idx, cnt in enumerate(distinct_counts)}
    region_colors = {reg: count_to_color[region_counts.get(reg, 0)] for reg in all_regions}

    state_paths: list[str] = []
    # Subtle shade variation per state within each region while keeping regional tier distinct
    state_opacities = [1.0, 0.94, 0.88, 0.97, 0.91]
    reg_seen: Counter[str] = Counter()
    for st in geo["states"]:
        reg = st["region"]
        base_col = region_colors[reg]
        s_idx = reg_seen[reg]
        reg_seen[reg] += 1
        pts = " ".join(f"{float(px):.1f},{float(py):.1f}" for px, py in st["points"])
        op = state_opacities[s_idx % len(state_opacities)]
        state_paths.append(
            f'<polygon points="{pts}" fill="{base_col}" fill-opacity="{op:.2f}" stroke="#FFFFFF" stroke-width="0.55" stroke-linejoin="round"/>'
        )

    return "\n    ".join(state_paths)


def build_india_svg_dax_expr() -> str:
    """Build a dynamic single-line DAX ImageUrl SVG expression across all 36 states/UTs."""
    geo = _load_india_geometry()
    paths_by_region: dict[str, list[str]] = defaultdict(list)
    for st in geo["states"]:
        pts = st["points"]
        if len(pts) < 3:
            continue
        cmds = [f"M{float(pts[0][0]):.1f} {float(pts[0][1]):.1f}"]
        cmds.extend(f"L{float(px):.1f} {float(py):.1f}" for px, py in pts[1:])
        cmds.append("Z")
        paths_by_region[st["region"]].append("".join(cmds))

    def _d(reg: str) -> str:
        return "".join(paths_by_region[reg])

    # Single-quoted XML attributes + rgb(...) fills keep the data:image/svg+xml;utf8 URI safe from '#' truncation
    return (
        'VAR cN = COALESCE(CALCULATE([Total Orders], KEEPFILTERS(Orders[region] = "North")), 0) '
        'VAR cW = COALESCE(CALCULATE([Total Orders], KEEPFILTERS(Orders[region] = "West")), 0) '
        'VAR cC = COALESCE(CALCULATE([Total Orders], KEEPFILTERS(Orders[region] = "Central")), 0) '
        'VAR cE = COALESCE(CALCULATE([Total Orders], KEEPFILTERS(Orders[region] = "East")), 0) '
        'VAR cS = COALESCE(CALCULATE([Total Orders], KEEPFILTERS(Orders[region] = "South")), 0) '
        'VAR rN = IF(cN <= 0, -1, IF(cW > cN, 1, 0) + IF(cC > cN, 1, 0) + IF(cE > cN, 1, 0) + IF(cS > cN, 1, 0)) '
        'VAR rW = IF(cW <= 0, -1, IF(cN > cW, 1, 0) + IF(cC > cW, 1, 0) + IF(cE > cW, 1, 0) + IF(cS > cW, 1, 0)) '
        'VAR rC = IF(cC <= 0, -1, IF(cN > cC, 1, 0) + IF(cW > cC, 1, 0) + IF(cE > cC, 1, 0) + IF(cS > cC, 1, 0)) '
        'VAR rE = IF(cE <= 0, -1, IF(cN > cE, 1, 0) + IF(cW > cE, 1, 0) + IF(cC > cE, 1, 0) + IF(cS > cE, 1, 0)) '
        'VAR rS = IF(cS <= 0, -1, IF(cN > cS, 1, 0) + IF(cW > cS, 1, 0) + IF(cC > cS, 1, 0) + IF(cE > cS, 1, 0)) '
        'VAR colN = SWITCH(rN, -1, "rgb(226,232,240)", 0, "rgb(15,52,96)", 1, "rgb(30,64,175)", 2, "rgb(37,99,235)", 3, "rgb(59,130,246)", "rgb(96,165,250)") '
        'VAR colW = SWITCH(rW, -1, "rgb(226,232,240)", 0, "rgb(15,52,96)", 1, "rgb(30,64,175)", 2, "rgb(37,99,235)", 3, "rgb(59,130,246)", "rgb(96,165,250)") '
        'VAR colC = SWITCH(rC, -1, "rgb(226,232,240)", 0, "rgb(15,52,96)", 1, "rgb(30,64,175)", 2, "rgb(37,99,235)", 3, "rgb(59,130,246)", "rgb(96,165,250)") '
        'VAR colE = SWITCH(rE, -1, "rgb(226,232,240)", 0, "rgb(15,52,96)", 1, "rgb(30,64,175)", 2, "rgb(37,99,235)", 3, "rgb(59,130,246)", "rgb(96,165,250)") '
        'VAR colS = SWITCH(rS, -1, "rgb(226,232,240)", 0, "rgb(15,52,96)", 1, "rgb(30,64,175)", 2, "rgb(37,99,235)", 3, "rgb(59,130,246)", "rgb(96,165,250)") '
        'VAR activeZones = IF(cN > 0, 1, 0) + IF(cW > 0, 1, 0) + IF(cC > 0, 1, 0) + IF(cE > 0, 1, 0) + IF(cS > 0, 1, 0) '
        'VAR totOrd = cN + cW + cC + cE + cS '
        'VAR badge = IF(totOrd = 0, "No orders", FORMAT(activeZones, "0") & IF(activeZones = 1, " Zone", " Zones") & " · " & FORMAT(totOrd, "#,0")) '
        f'RETURN "data:image/svg+xml;utf8,<svg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 156 184\'>'
        f'<g transform=\'translate(2,0)\' stroke=\'rgb(255,255,255)\' stroke-width=\'0.55\' stroke-linejoin=\'round\'>'
        f'<path fill-rule=\'nonzero\' fill=\'" & colN & "\' d=\'{_d("North")}\'/>'
        f'<path fill-rule=\'nonzero\' fill=\'" & colW & "\' d=\'{_d("West")}\'/>'
        f'<path fill-rule=\'nonzero\' fill=\'" & colC & "\' d=\'{_d("Central")}\'/>'
        f'<path fill-rule=\'nonzero\' fill=\'" & colE & "\' d=\'{_d("East")}\'/>'
        f'<path fill-rule=\'nonzero\' fill=\'" & colS & "\' d=\'{_d("South")}\'/>'
        f'</g>'
        f'<text x=\'78\' y=\'181\' text-anchor=\'middle\' font-family=\'Segoe UI,sans-serif\' font-size=\'8.5\' font-weight=\'600\' fill=\'rgb(71,85,105)\'>" & badge & "</text>'
        f'</svg>"'
    )


def hero_banner_data_uri() -> str:
    """Create a cropped 1138x182 (2x: 2276x364) hero strip showing unclipped plane, cranes, ship & truck."""
    if not HERO_IMG.exists():
        return ""
    with Image.open(HERO_IMG) as im:
        im = im.convert("RGB")
        w, h = im.size
        top = int(h * 0.05)
        bottom = int(h * 0.77)
        cropped = im.crop((0, top, w, bottom)).resize((2276, 364), Image.Resampling.LANCZOS)
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            cropped.save(tmp.name, "JPEG", quality=92)
            raw = Path(tmp.name).read_bytes()
        Path(tmp.name).unlink(missing_ok=True)
        return "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii")


def sidebar_port_data_uri() -> str:
    """Create a cropped 142x88 (2x: 284x176) port/cranes thumbnail for bottom-left rail blend."""
    if not HERO_IMG.exists():
        return ""
    with Image.open(HERO_IMG) as im:
        im = im.convert("RGB")
        w, h = im.size
        cropped = im.crop((int(w * 0.16), int(h * 0.24), int(w * 0.56), int(h * 0.72))).resize(
            (284, 176), Image.Resampling.LANCZOS
        )
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            cropped.save(tmp.name, "JPEG", quality=90)
            raw = Path(tmp.name).read_bytes()
        Path(tmp.name).unlink(missing_ok=True)
        return "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii")


def generate_page_svg(
    active_idx: int,
    kpis: list[tuple[int, int, str, str, str]],
    cards: list[tuple[int, int, int, int, str, str]],
    hero_uri: str,
    port_uri: str,
    region_counts: dict[str, int] | None = None,
    show_india_region_map: bool = False,
) -> str:
    """Render 1280x720 (2x: 2560x1440) SVG template with rail, hero, KPIs, card shells, and footer."""
    nav_items = [
        (0, 148, "Overview", "", "home"),
        (1, 200, "Routes &amp;", "Carriers", "truck"),
        (2, 252, "Suppliers &amp;", "Orders", "users"),
        (3, 332, "About &amp;", "Data Source", "info"),
    ]

    nav_svg = []
    for idx, ny, line1, line2, icon_kind in nav_items:
        is_active = idx == active_idx
        fill = "url(#activePill)" if is_active else "transparent"
        pill_filter = ' filter="url(#pillGlow)"' if is_active else ""
        text_col = "#FFFFFF" if is_active else "#CBD5E1"
        icon_col = "#FFFFFF" if is_active else "#94A3B8"
        if icon_kind == "home":
            ic = f'<path d="M2 8l6-5 6 5v6H9.8V9.8H6.2V14H2V8z" fill="none" stroke="{icon_col}" stroke-width="1.5" stroke-linejoin="round"/>'
        elif icon_kind == "truck":
            ic = f'<rect x="1.5" y="4" width="8.5" height="6.5" rx="1" fill="none" stroke="{icon_col}" stroke-width="1.4"/><path d="M10 6h2.8l1.7 2v2.5H10V6z" fill="none" stroke="{icon_col}" stroke-width="1.4"/><circle cx="4.5" cy="12" r="1.4" fill="none" stroke="{icon_col}" stroke-width="1.4"/><circle cx="12" cy="12" r="1.4" fill="none" stroke="{icon_col}" stroke-width="1.4"/>'
        elif icon_kind == "users":
            ic = f'<circle cx="6" cy="5.5" r="2.2" fill="none" stroke="{icon_col}" stroke-width="1.4"/><path d="M2.2 13c.5-2.1 2-3.2 3.8-3.2s3.3 1.1 3.8 3.2" fill="none" stroke="{icon_col}" stroke-width="1.4" stroke-linecap="round"/><circle cx="11.5" cy="6.2" r="1.6" fill="none" stroke="{icon_col}" stroke-width="1.3"/><path d="M11 10c1.4.2 2.5 1.1 2.8 2.8" fill="none" stroke="{icon_col}" stroke-width="1.3" stroke-linecap="round"/>'
        else:
            ic = f'<circle cx="8" cy="8" r="6" fill="none" stroke="{icon_col}" stroke-width="1.4"/><line x1="8" y1="7.2" x2="8" y2="11.2" stroke="{icon_col}" stroke-width="1.5" stroke-linecap="round"/><circle cx="8" cy="4.8" r="0.8" fill="{icon_col}"/>'

        if line2:
            txt_block = f'<text x="42" y="{ny + 18}" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="{"600" if is_active else "500"}" fill="{text_col}">{line1}</text><text x="42" y="{ny + 32}" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="{"600" if is_active else "500"}" fill="{text_col}">{line2}</text>'
        else:
            txt_block = f'<text x="42" y="{ny + 26}" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="{"600" if is_active else "500"}" fill="{text_col}">{line1}</text>'

        nav_svg.append(
            f"""
  <rect x="10" y="{ny}" width="122" height="44" rx="8" fill="{fill}"{pill_filter}/>
  <g transform="translate(18, {ny + 14})">{ic}</g>
  {txt_block}"""
        )

    kpi_clips = []
    kpi_svg = []
    for idx, (kx, kw, title, accent_color, icon_kind) in enumerate(kpis):
        ky, kh = 84, 88
        kpi_clips.append(f'<clipPath id="kpiClip_{idx}"><rect x="{kx}" y="{ky}" width="{kw}" height="{kh}" rx="8"/></clipPath>')
        kpi_svg.append(
            f"""
  <rect x="{kx}" y="{ky}" width="{kw}" height="{kh}" rx="8" fill="#0B1830" fill-opacity="0.82" stroke="#3B5886" stroke-opacity="0.65" stroke-width="1"/>
  <rect x="{kx}" y="{ky}" width="4.5" height="{kh}" fill="{accent_color}" clip-path="url(#kpiClip_{idx})"/>
  <rect x="{kx + 12}" y="{ky + 6}" width="22" height="22" rx="5" fill="{accent_color}" fill-opacity="0.16" stroke="{accent_color}" stroke-opacity="0.35" stroke-width="0.8"/>
  <g transform="translate({kx + 15}, {ky + 9}) scale(1.0)">{svg_kpi_icon(icon_kind, accent_color)}</g>
  <text x="{kx + 40}" y="{ky + 21}" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="600" fill="#CBD5E1">{title}</text>"""
        )

    cards_svg = []
    for cx, cy, cw, ch, ctitle, cicon in cards:
        cards_svg.append(
            f"""
  <g filter="url(#cardShadow)">
    <rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="8" fill="#FFFFFF" stroke="#DCE3EC" stroke-width="1"/>
  </g>
  <rect x="{cx + 12}" y="{cy + 8}" width="20" height="20" rx="5" fill="#0F172A"/>
  <g transform="translate({cx + 16}, {cy + 12})">{svg_card_icon(cicon)}</g>
  <text x="{cx + 38}" y="{cy + 22}" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="700" fill="#0F172A">{ctitle}</text>"""
        )

    region_map_svg = ""
    if show_india_region_map:
        region_map_svg = """
  <!-- Legend for the Live Interactive India Choropleth Map Visual -->
  <circle cx="796" cy="401" r="4" fill="#0F3460"/><text x="804" y="404.5" font-family="Segoe UI, sans-serif" font-size="9.5" font-weight="600" fill="#475569">High</text>
  <circle cx="846" cy="401" r="4" fill="#2563EB"/><text x="854" y="404.5" font-family="Segoe UI, sans-serif" font-size="9.5" font-weight="600" fill="#475569">Med</text>
  <circle cx="892" cy="401" r="4" fill="#60A5FA"/><text x="900" y="404.5" font-family="Segoe UI, sans-serif" font-size="9.5" font-weight="600" fill="#475569">Low</text>"""

    hero_img_tag = (
        f'<image href="{hero_uri}" x="142" y="0" width="1138" height="182" preserveAspectRatio="xMidYMid slice"/>'
        if hero_uri
        else ""
    )
    port_img_tag = (
        f"""
  <g clip-path="url(#portClip)">
    <image href="{port_uri}" x="0" y="636" width="142" height="84" preserveAspectRatio="xMidYMid slice" opacity="0.58"/>
    <rect x="0" y="636" width="142" height="84" fill="url(#portFade)"/>
  </g>"""
        if port_uri
        else ""
    )
    sidebar_india_svg = build_sidebar_india_constellation()

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720">
  <defs>
    <linearGradient id="railGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#081429"/>
      <stop offset="48%" stop-color="#0D1E3A"/>
      <stop offset="100%" stop-color="#071122"/>
    </linearGradient>
    <linearGradient id="heroGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#071226" stop-opacity="0.92"/>
      <stop offset="28%" stop-color="#08162E" stop-opacity="0.72"/>
      <stop offset="48%" stop-color="#0A1A36" stop-opacity="0.16"/>
      <stop offset="72%" stop-color="#0A1A36" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#071226" stop-opacity="0.46"/>
    </linearGradient>
    <linearGradient id="heroVert" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#071226" stop-opacity="0.10"/>
      <stop offset="68%" stop-color="#08162E" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#081429" stop-opacity="0.70"/>
    </linearGradient>
    <linearGradient id="portFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#071122" stop-opacity="1.0"/>
      <stop offset="45%" stop-color="#071122" stop-opacity="0.62"/>
      <stop offset="100%" stop-color="#071122" stop-opacity="0.28"/>
    </linearGradient>
    <linearGradient id="activePill" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0284C7"/>
      <stop offset="100%" stop-color="#2563EB"/>
    </linearGradient>
    <clipPath id="portClip">
      <rect x="0" y="636" width="142" height="84"/>
    </clipPath>
    <filter id="pillGlow" x="-10%" y="-20%" width="120%" height="145%">
      <feDropShadow dx="0" dy="2" stdDeviation="4" flood-color="#0EA5E9" flood-opacity="0.45"/>
    </filter>
    <filter id="cardShadow" x="-4%" y="-6%" width="108%" height="116%">
      <feDropShadow dx="0" dy="2" stdDeviation="3.5" flood-color="#0F172A" flood-opacity="0.07"/>
    </filter>
    {''.join(kpi_clips)}
  </defs>

  <!-- Light Analytics Lower Canvas -->
  <rect width="1280" height="720" fill="#EDF2F7"/>

  <!-- Top Hero Photographic Backdrop -->
  <rect x="142" y="0" width="1138" height="182" fill="#0B162C"/>
  {hero_img_tag}
  <rect x="142" y="0" width="1138" height="182" fill="url(#heroGrad)"/>
  <rect x="142" y="0" width="1138" height="182" fill="url(#heroVert)"/>

  <!-- Left Dark Navy Sidebar Rail -->
  <rect x="0" y="0" width="142" height="720" fill="url(#railGrad)"/>
  {port_img_tag}
  <line x1="142" y1="0" x2="142" y2="720" stroke="#1E3256" stroke-width="1"/>

  <!-- Top-Left Isometric Cube Emblem -->
  <g transform="translate(50, 14)">
    <path d="M20 2l16 9v18l-16 9-16-9V11L20 2z" fill="#0EA5E9" fill-opacity="0.12" stroke="#38BDF8" stroke-width="2" stroke-linejoin="round"/>
    <path d="M20 2v18m16-9l-16 9-16-9" fill="none" stroke="#38BDF8" stroke-width="1.6" stroke-linejoin="round"/>
    <circle cx="20" cy="20" r="3" fill="#38BDF8"/>
  </g>
  <text x="71" y="74" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="700" fill="#FFFFFF">Supply Chain</text>
  <text x="71" y="91" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="500" fill="#CBD5E1">Control Tower</text>
  <line x1="16" y1="112" x2="126" y2="112" stroke="#1E3256" stroke-width="1"/>

  <!-- Sidebar Navigation Pills -->
  {''.join(nav_svg[:3])}
  <line x1="16" y1="314" x2="126" y2="314" stroke="#1E3256" stroke-width="1"/>
  {nav_svg[3]}

  <!-- Dotted-Constellation India Network Silhouette -->
  <g transform="translate(13, 434) scale(0.76)">
    {sidebar_india_svg}
  </g>
  <text x="71" y="596" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="600" fill="#E2E8F0">India Operations</text>
  <text x="71" y="611" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="9.5" fill="#94A3B8">v2.0</text>

  <!-- Hero Title Left Cyan Accent Bar -->
  <rect x="156" y="14" width="4" height="52" rx="2" fill="#0EA5E9"/>

  <!-- Frosted Glass KPI Shells -->
  {''.join(kpi_svg)}

  <!-- Unified Rounded White Card Shells & Dark Header Icon Badges -->
  {''.join(cards_svg)}

  <!-- Optional Overview India Regional Choropleth -->
  {region_map_svg}

  <!-- Bottom Rounded Dark Key Insights Footer Strip -->
  <g filter="url(#cardShadow)">
    <rect x="156" y="664" width="1108" height="50" rx="8" fill="#0B162C" stroke="#1E3256" stroke-width="1"/>
  </g>
  <!-- Bulb Icon + Label -->
  <g transform="translate(172, 678)">
    <circle cx="10" cy="9" r="6" fill="#FBBF24" fill-opacity="0.16" stroke="#FBBF24" stroke-width="1.6"/>
    <line x1="7.5" y1="17" x2="12.5" y2="17" stroke="#FBBF24" stroke-width="1.6" stroke-linecap="round"/>
    <line x1="8.5" y1="20" x2="11.5" y2="20" stroke="#FBBF24" stroke-width="1.6" stroke-linecap="round"/>
  </g>
  <text x="200" y="693" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="700" fill="#FFFFFF">Key Insights</text>
  <line x1="292" y1="673" x2="292" y2="705" stroke="#1E3256" stroke-width="1"/>
  <line x1="535" y1="673" x2="535" y2="705" stroke="#1E3256" stroke-width="1"/>
  <line x1="778" y1="673" x2="778" y2="705" stroke="#1E3256" stroke-width="1"/>
  <line x1="1021" y1="673" x2="1021" y2="705" stroke="#1E3256" stroke-width="1"/>
  <!-- Crisp 18px Insight Status Icons -->
  <g transform="translate(304, 680) scale(1.125)"><path d="M2 12l4-4 3 3 5-6" fill="none" stroke="#10B981" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>
  <g transform="translate(547, 680) scale(1.125)"><path d="M8 2L1.5 14h13L8 2z" fill="none" stroke="#EF4444" stroke-width="1.6" stroke-linejoin="round"/><line x1="8" y1="6.5" x2="8" y2="10" stroke="#EF4444" stroke-width="1.6"/><circle cx="8" cy="12" r="0.8" fill="#EF4444"/></g>
  <g transform="translate(790, 680) scale(1.125)"><path d="M2 12l4-4 3 2 5-6" fill="none" stroke="#38BDF8" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>
  <g transform="translate(1033, 680) scale(1.125)"><circle cx="8" cy="8" r="6" fill="none" stroke="#F59E0B" stroke-width="1.6"/><path d="M5.5 8.2l1.8 1.8 3.5-3.8" fill="none" stroke="#F59E0B" stroke-width="1.6" stroke-linecap="round"/></g>
</svg>
"""


def render_svg_to_png(svg_text: str, out_png: Path) -> None:
    """Render SVG to crisp 2560x1440 PNG using headless Edge (with CairoSVG fallback)."""
    out_png.parent.mkdir(parents=True, exist_ok=True)
    if EDGE_EXE.exists():
        with tempfile.TemporaryDirectory() as tmp:
            html_path = Path(tmp) / "canvas.html"
            html_path.write_text(
                f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{{margin:0;padding:0;}}html,body{{width:1280px;height:720px;overflow:hidden;background:#0A162B;}}</style></head><body>{svg_text}</body></html>',
                encoding="utf-8",
            )
            prof_dir = Path(tmp) / "edge_profile"
            cmd = [
                str(EDGE_EXE),
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                f"--user-data-dir={prof_dir}",
                f"--screenshot={out_png}",
                "--window-size=1280,720",
                "--force-device-scale-factor=2",
                html_path.as_uri(),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
            if res.returncode == 0 and out_png.exists():
                with Image.open(out_png) as im:
                    if im.size != (2560, 1440):
                        im.resize((2560, 1440), Image.Resampling.LANCZOS).save(out_png, "PNG")
                return

    import cairosvg

    cairosvg.svg2png(bytestring=svg_text.encode("utf-8"), write_to=str(out_png), output_width=2560, output_height=1440)


def col_ref(entity: str, prop: str, display_name: str | None = None) -> dict:
    proj: dict = {
        "field": {
            "Column": {
                "Expression": {"SourceRef": {"Entity": entity}},
                "Property": prop,
            }
        },
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }
    if display_name:
        proj["displayName"] = display_name
    return proj


def meas_ref(entity: str, prop: str, display_name: str | None = None) -> dict:
    proj: dict = {
        "field": {
            "Measure": {
                "Expression": {"SourceRef": {"Entity": entity}},
                "Property": prop,
            }
        },
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }
    if display_name:
        proj["displayName"] = display_name
    return proj


def card_container_style(
    title: str | None = None,
    bg: str = "#FFFFFF",
    border_color: str = "#DCE3EC",
    pad_top: int = 8,
    pad_side: int = 12,
    pad_bottom: int = 8,
    show_bg: bool = True,
    show_border: bool = True,
) -> dict:
    vco: dict = {
        "background": [
            {
                "properties": {
                    "show": lit("true" if show_bg else "false"),
                    **({"color": solid_color(bg), "transparency": lit("0D")} if show_bg else {}),
                }
            }
        ],
        "border": [
            {
                "properties": {
                    "show": lit("true" if show_border else "false"),
                    **({"color": solid_color(border_color), "radius": lit("8D")} if show_border else {}),
                }
            }
        ],
        "padding": [
            {
                "properties": {
                    "top": lit(f"{pad_top}D"),
                    "right": lit(f"{pad_side}D"),
                    "bottom": lit(f"{pad_bottom}D"),
                    "left": lit(f"{pad_side}D"),
                }
            }
        ],
    }
    if show_bg:
        vco["dropShadow"] = [
            {
                "properties": {
                    "show": lit("true"),
                    "color": solid_color("#0F172A"),
                    "transparency": lit("93D"),
                }
            }
        ]
    if title is not None:
        vco["title"] = [
            {
                "properties": {
                    "show": lit("true"),
                    "text": lit(f"'{title}'"),
                    "fontColor": solid_color("#0F172A"),
                    "fontSize": lit("10.5D"),
                    "bold": lit("true"),
                    "fontFamily": lit("'Segoe UI Semibold'"),
                }
            }
        ]
    else:
        vco["title"] = [{"properties": {"show": lit("false")}}]
    return vco


def make_nav_button(page_key: str, idx: int, target_page_id: str, y: int) -> tuple[str, dict]:
    vid = hex20(f"{page_key}-nav-{idx}")
    payload = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
        "name": vid,
        "position": {"x": 10, "y": y, "z": 500 + idx, "width": 122, "height": 44, "tabOrder": 500 + idx},
        "visual": {
            "visualType": "actionButton",
            "objects": {
                "fill": [{"properties": {"show": lit("false")}}],
                "outline": [{"properties": {"show": lit("false")}}],
                "icon": [{"properties": {"show": lit("false")}}],
                "text": [{"properties": {"show": lit("false")}}],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("false")}}],
                "title": [{"properties": {"show": lit("false")}}],
                "visualHeader": [{"properties": {"show": lit("false")}}],
                "visualLink": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "type": lit("'PageNavigation'"),
                            "navigationSection": lit(f"'{target_page_id}'"),
                        }
                    }
                ],
            },
        },
    }
    return vid, payload


def make_textbox(
    page_key: str,
    idx: int,
    paragraphs: list[tuple[str, str, str, str]],
    x: int,
    y: int,
    w: int,
    h: int,
    bg_show: bool = False,
    bg_color: str = "#FFFFFF",
) -> tuple[str, dict]:
    vid = hex20(f"{page_key}-tb-{idx}")
    para_objs = [
        {
            "textRuns": [
                {
                    "value": txt,
                    "textStyle": {"fontFamily": ffam, "fontSize": fsize, "color": fcol},
                }
            ],
            "horizontalTextAlignment": "left",
        }
        for txt, ffam, fsize, fcol in paragraphs
    ]
    vco: dict = {
        "background": [{"properties": {"show": lit("true" if bg_show else "false"), **({"color": solid_color(bg_color)} if bg_show else {})}}],
        "border": [{"properties": {"show": lit("true" if bg_show else "false"), **({"color": solid_color("#DCE3EC"), "radius": lit("8D")} if bg_show else {})}}],
        "padding": [{"properties": {"top": lit("0D"), "right": lit("0D"), "bottom": lit("0D"), "left": lit("0D")}}],
        "title": [{"properties": {"show": lit("false")}}],
        "visualHeader": [{"properties": {"show": lit("false")}}],
    }
    payload = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
        "name": vid,
        "position": {"x": x, "y": y, "z": idx * 10, "width": w, "height": h, "tabOrder": idx * 10},
        "visual": {
            "visualType": "textbox",
            "objects": {"general": [{"properties": {"paragraphs": para_objs}}]},
            "visualContainerObjects": vco,
        },
    }
    return vid, payload


def make_subtitle_card(page_key: str, idx: int, x: int = 168, y: int = 44, w: int = 574, h: int = 24) -> tuple[str, dict]:
    """Dynamic live filter context banner subtitle driven by _Measures.Dynamic Filter Context."""
    vid = hex20(f"{page_key}-subhdr-{idx}")
    payload = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
        "name": vid,
        "position": {"x": x, "y": y, "z": idx * 10 + 2, "width": w, "height": h, "tabOrder": idx * 10 + 2},
        "visual": {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [meas_ref("_Measures", "Dynamic Filter Context")]}}},
            "objects": {
                "labels": [
                    {
                        "properties": {
                            "color": solid_color("#CBD5E1"),
                            "fontSize": lit("9.5D"),
                            "fontFamily": lit("'Segoe UI'"),
                        }
                    }
                ],
                "categoryLabels": [{"properties": {"show": lit("false")}}],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("false")}}],
                "title": [{"properties": {"show": lit("false")}}],
                "visualHeader": [{"properties": {"show": lit("false")}}],
                "padding": [{"properties": {"top": lit("0D"), "right": lit("0D"), "bottom": lit("0D"), "left": lit("0D")}}],
            },
            "drillFilterOtherVisuals": True,
        },
    }
    return vid, payload


def make_slicer(
    page_key: str,
    idx: int,
    entity: str,
    prop: str,
    label: str,
    x: int,
    y: int,
    w: int,
    h: int,
    sync_group: str | None = None,
) -> tuple[str, dict]:
    vid = hex20(f"{page_key}-slicer-{idx}")
    vis_obj: dict = {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [{**col_ref(entity, prop, label), "active": True}]}}},
        "objects": {
            "data": [{"properties": {"mode": lit("'Dropdown'")}}],
            "header": [
                {
                    "properties": {
                        "show": lit("true"),
                        "text": lit(f"'{label}'"),
                        "fontColor": solid_color("#CBD5E1"),
                        "textSize": lit("9D"),
                        "fontFamily": lit("'Segoe UI Semibold'"),
                    }
                }
            ],
            "items": [
                {
                    "properties": {
                        "fontColor": solid_color("#FFFFFF"),
                        "background": solid_color("#0F203D"),
                        "textSize": lit("9.5D"),
                    }
                }
            ],
        },
        "visualContainerObjects": {
            "background": [
                {
                    "properties": {
                        "show": lit("true"),
                        "color": solid_color("#0F203D"),
                        "transparency": lit("18D"),
                    }
                }
            ],
            "border": [
                {
                    "properties": {
                        "show": lit("true"),
                        "color": solid_color("#3B5886"),
                        "radius": lit("6D"),
                    }
                }
            ],
            "title": [{"properties": {"show": lit("false")}}],
            "padding": [
                {
                    "properties": {
                        "top": lit("3D"),
                        "right": lit("8D"),
                        "bottom": lit("3D"),
                        "left": lit("8D"),
                    }
                }
            ],
        },
        "drillFilterOtherVisuals": True,
    }
    if sync_group:
        vis_obj["syncGroup"] = {"groupName": sync_group, "fieldChanges": True, "filterChanges": True}
    payload = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
        "name": vid,
        "position": {"x": x, "y": y, "z": idx * 10, "width": w, "height": h, "tabOrder": idx * 10},
        "visual": vis_obj,
    }
    return vid, payload


def make_glass_kpi(
    page_key: str,
    idx: int,
    measure_name: str,
    sub_measure_name: str,
    x: int,
    w: int,
    font_size: int = 19,
    sub_color: str = "#34D399",
) -> list[tuple[str, dict]]:
    """Value card + live sub-metric card inside the frosted-glass KPI shell."""
    v_id = hex20(f"{page_key}-kpiv-{idx}")
    val_card = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
        "name": v_id,
        "position": {"x": x + 10, "y": 114, "z": idx * 10, "width": w - 20, "height": 34, "tabOrder": idx * 10},
        "visual": {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [meas_ref("_Measures", measure_name)]}}},
            "objects": {
                "labels": [
                    {
                        "properties": {
                            "color": solid_color("#FFFFFF"),
                            "fontSize": lit(f"{font_size}D"),
                            "fontFamily": lit("'Segoe UI Bold'"),
                            "labelDisplayUnits": lit("1D"),
                        }
                    }
                ],
                "categoryLabels": [{"properties": {"show": lit("false")}}],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("false")}}],
                "title": [{"properties": {"show": lit("false")}}],
                "visualHeader": [{"properties": {"show": lit("false")}}],
                "padding": [{"properties": {"top": lit("0D"), "right": lit("0D"), "bottom": lit("0D"), "left": lit("0D")}}],
            },
            "drillFilterOtherVisuals": True,
        },
    }

    s_id = hex20(f"{page_key}-kpisub-{idx}")
    sub_card = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
        "name": s_id,
        "position": {"x": x + 10, "y": 148, "z": idx * 10 + 1, "width": w - 20, "height": 22, "tabOrder": idx * 10 + 1},
        "visual": {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [meas_ref("_Measures", sub_measure_name)]}}},
            "objects": {
                "labels": [
                    {
                        "properties": {
                            "color": color_prop(sub_color),
                            "fontSize": lit("8.5D"),
                            "fontFamily": lit("'Segoe UI Semibold'"),
                        }
                    }
                ],
                "categoryLabels": [{"properties": {"show": lit("false")}}],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("false")}}],
                "title": [{"properties": {"show": lit("false")}}],
                "visualHeader": [{"properties": {"show": lit("false")}}],
                "padding": [{"properties": {"top": lit("0D"), "right": lit("0D"), "bottom": lit("0D"), "left": lit("0D")}}],
            },
            "drillFilterOtherVisuals": True,
        },
    }
    return [(v_id, val_card), (s_id, sub_card)]


def make_insight_pill(page_key: str, idx: int, measure_name: str, x: int, text_color: str = "#E2E8F0") -> tuple[str, dict]:
    vid = hex20(f"{page_key}-insight-{idx}")
    payload = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
        "name": vid,
        "position": {"x": x, "y": 669, "z": 400 + idx, "width": 200, "height": 40, "tabOrder": 400 + idx},
        "visual": {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [meas_ref("_Measures", measure_name)]}}},
            "objects": {
                "labels": [
                    {
                        "properties": {
                            "color": color_prop(text_color),
                            "fontSize": lit("9D"),
                            "fontFamily": lit("'Segoe UI Semibold'"),
                        }
                    }
                ],
                "categoryLabels": [{"properties": {"show": lit("false")}}],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("false")}}],
                "title": [{"properties": {"show": lit("false")}}],
                "visualHeader": [{"properties": {"show": lit("false")}}],
                "padding": [{"properties": {"top": lit("0D"), "right": lit("0D"), "bottom": lit("0D"), "left": lit("0D")}}],
            },
            "drillFilterOtherVisuals": True,
        },
    }
    return vid, payload


def make_live_stat_card(
    page_key: str,
    idx: int,
    measure_name: str,
    display_label: str,
    x: int,
    y: int,
    w: int,
    h: int,
    font_size: int = 10,
) -> tuple[str, dict]:
    """Compact light-surface live DAX readout card for Page 4 metadata."""
    vid = hex20(f"{page_key}-stat-{idx}")
    payload = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
        "name": vid,
        "position": {"x": x, "y": y, "z": idx * 10, "width": w, "height": h, "tabOrder": idx * 10},
        "visual": {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [meas_ref("_Measures", measure_name, display_label)]}}},
            "objects": {
                "labels": [
                    {
                        "properties": {
                            "color": solid_color("#0F172A"),
                            "fontSize": lit(f"{font_size}D"),
                            "fontFamily": lit("'Segoe UI Semibold'"),
                            "labelDisplayUnits": lit("1D"),
                        }
                    }
                ],
                "categoryLabels": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "color": solid_color("#64748B"),
                            "fontSize": lit("7.5D"),
                            "fontFamily": lit("'Segoe UI'"),
                        }
                    }
                ],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("true"), "color": solid_color("#F8FAFC"), "transparency": lit("0D")}}],
                "border": [{"properties": {"show": lit("true"), "color": solid_color("#E2E8F0"), "radius": lit("6D")}}],
                "title": [{"properties": {"show": lit("false")}}],
                "visualHeader": [{"properties": {"show": lit("false")}}],
                "padding": [{"properties": {"top": lit("2D"), "right": lit("6D"), "bottom": lit("2D"), "left": lit("6D")}}],
            },
            "drillFilterOtherVisuals": True,
        },
    }
    return vid, payload


def clean_axis_objects(
    show_legend: bool = True,
    show_labels: bool = True,
    series_colors: list[tuple[str, str]] | None = None,
    dynamic_fill_measure: str | None = None,
    line_label_measure: str | None = None,
    line_label_color: str = "#0F172A",
    extra_objects: dict | None = None,
) -> dict:
    labels_cfg: list[dict] = [
        {
            "properties": {
                "show": lit("true" if show_labels else "false"),
                "color": solid_color("#1E293B"),
                "fontSize": lit("8D"),
            }
        }
    ]
    if line_label_measure:
        labels_cfg.append(
            {
                "selector": {"metadata": line_label_measure},
                "properties": {
                    "show": lit("true"),
                    "color": solid_color(line_label_color),
                    "fontSize": lit("7.5D"),
                    "labelPosition": lit("'Above'"),
                },
            }
        )

    objs: dict = {
        "legend": [
            {
                "properties": {
                    "show": lit("true" if show_legend else "false"),
                    "position": lit("'Top'"),
                    "fontSize": lit("8.5D"),
                    "labelColor": solid_color("#334155"),
                    "showTitle": lit("false"),
                }
            }
        ],
        "labels": labels_cfg,
        "categoryAxis": [
            {
                "properties": {
                    "showAxisTitle": lit("false"),
                    "labelColor": solid_color("#475569"),
                    "fontSize": lit("8D"),
                }
            }
        ],
        "valueAxis": [
            {
                "properties": {
                    "showAxisTitle": lit("false"),
                    "labelColor": solid_color("#64748B"),
                    "fontSize": lit("8D"),
                    "gridlineColor": solid_color("#E2E8F0"),
                    "gridlineStyle": lit("'dashed'"),
                }
            }
        ],
    }
    if series_colors:
        objs["dataPoint"] = [
            {
                "selector": {"metadata": m_ref},
                "properties": {"fill": solid_color(col_hex)},
            }
            for m_ref, col_hex in series_colors
        ]
    elif dynamic_fill_measure:
        objs["dataPoint"] = [
            {
                "properties": {"fill": measure_color(dynamic_fill_measure)},
            }
        ]
    if extra_objects:
        objs.update(extra_objects)
    return objs


def make_chart(
    page_key: str,
    idx: int,
    visual_type: str,
    title: str | None,
    cat_entity: str,
    cat_prop: str,
    measures: list[str],
    x: int,
    y: int,
    w: int,
    h: int,
    y2_measures: list[str] | None = None,
    tooltips: list[str] | None = None,
    sort_by_measure: str | None = None,
    sort_dir: str = "Descending",
    sort_by_cat_asc: bool = False,
    objects: dict | None = None,
    show_bg: bool = False,
    show_border: bool = False,
) -> tuple[str, dict]:
    vid = hex20(f"{page_key}-chart-{idx}")
    qstate: dict = {
        "Category": {"projections": [{**col_ref(cat_entity, cat_prop), "active": True}]},
        "Y": {"projections": [meas_ref("_Measures", m) for m in measures]},
    }
    if y2_measures:
        qstate["Y2"] = {"projections": [meas_ref("_Measures", m) for m in y2_measures]}
    if tooltips:
        qstate["Tooltips"] = {"projections": [meas_ref("_Measures", m) for m in tooltips]}

    query: dict = {"queryState": qstate}
    if sort_by_measure:
        query["sortDefinition"] = {
            "sort": [{"field": meas_ref("_Measures", sort_by_measure)["field"], "direction": sort_dir}],
            "isDefaultSort": False,
        }
    elif sort_by_cat_asc:
        query["sortDefinition"] = {
            "sort": [{"field": col_ref(cat_entity, cat_prop)["field"], "direction": "Ascending"}],
            "isDefaultSort": False,
        }

    payload = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
        "name": vid,
        "position": {"x": x, "y": y, "z": idx * 10, "width": w, "height": h, "tabOrder": idx * 10},
        "visual": {
            "visualType": visual_type,
            "query": query,
            "objects": objects if objects is not None else clean_axis_objects(show_legend=len(measures) + len(y2_measures or []) > 1),
            "visualContainerObjects": card_container_style(
                title=title,
                bg="#FFFFFF",
                border_color="#DCE3EC",
                pad_top=4,
                pad_side=8,
                pad_bottom=4,
                show_bg=show_bg,
                show_border=show_border,
            ),
            "drillFilterOtherVisuals": True,
        },
    }
    return vid, payload


def make_donut(
    page_key: str,
    idx: int,
    title: str | None,
    cat_entity: str,
    cat_prop: str,
    measure: str,
    x: int,
    y: int,
    w: int,
    h: int,
    tooltips: list[str] | None = None,
    show_bg: bool = False,
    show_border: bool = False,
) -> tuple[str, dict]:
    vid = hex20(f"{page_key}-donut-{idx}")
    donut_qs: dict = {
        "Category": {"projections": [{**col_ref(cat_entity, cat_prop), "active": True}]},
        "Y": {"projections": [meas_ref("_Measures", measure)]},
    }
    if tooltips:
        donut_qs["Tooltips"] = {"projections": [meas_ref("_Measures", m) for m in tooltips]}
    payload = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
        "name": vid,
        "position": {"x": x, "y": y, "z": idx * 10, "width": w, "height": h, "tabOrder": idx * 10},
        "visual": {
            "visualType": "donutChart",
            "query": {"queryState": donut_qs},
            "objects": {
                "legend": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "position": lit("'RightCenter'"),
                            "showTitle": lit("false"),
                            "labelColor": solid_color("#334155"),
                            "fontSize": lit("8.5D"),
                        }
                    }
                ],
                "labels": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "labelStyle": lit("'Category, percent of total'"),
                            "color": solid_color("#1E293B"),
                            "fontSize": lit("8.5D"),
                        }
                    }
                ],
                "slices": [{"properties": {"innerRadiusRatio": lit("62D")}}],
                "dataPoint": [
                    {
                        "selector": {
                            "data": [
                                {
                                    "scopeId": {
                                        "Comparison": {
                                            "ComparisonKind": 0,
                                            "Left": {
                                                "Column": {
                                                    "Expression": {"SourceRef": {"Entity": cat_entity}},
                                                    "Property": cat_prop,
                                                }
                                            },
                                            "Right": {"Literal": {"Value": "'Delivered'"}},
                                        }
                                    }
                                }
                            ]
                        },
                        "properties": {"fill": solid_color("#0F4C81")},
                    },
                    {
                        "selector": {
                            "data": [
                                {
                                    "scopeId": {
                                        "Comparison": {
                                            "ComparisonKind": 0,
                                            "Left": {
                                                "Column": {
                                                    "Expression": {"SourceRef": {"Entity": cat_entity}},
                                                    "Property": cat_prop,
                                                }
                                            },
                                            "Right": {"Literal": {"Value": "'Delayed'"}},
                                        }
                                    }
                                }
                            ]
                        },
                        "properties": {"fill": solid_color("#EF4444")},
                    },
                ],
            },
            "visualContainerObjects": card_container_style(
                title=title,
                bg="#FFFFFF",
                border_color="#DCE3EC",
                pad_top=4,
                pad_side=6,
                pad_bottom=4,
                show_bg=show_bg,
                show_border=show_border,
            ),
            "drillFilterOtherVisuals": True,
        },
    }
    return vid, payload


def make_donut_center_card(
    page_key: str,
    idx: int,
    measure_name: str,
    x: int,
    y: int,
    w: int,
    h: int,
    z: int = 135,
) -> tuple[str, dict]:
    """Live DAX center total callout inside the 62% donut hole."""
    vid = hex20(f"{page_key}-donut-center-{idx}")
    payload = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
        "name": vid,
        "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z},
        "visual": {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [meas_ref("_Measures", measure_name)]}}},
            "objects": {
                "labels": [
                    {
                        "properties": {
                            "color": solid_color("#0F172A"),
                            "fontSize": lit("16D"),
                            "fontFamily": lit("'Segoe UI Bold'"),
                            "labelDisplayUnits": lit("1D"),
                        }
                    }
                ],
                "categoryLabels": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "color": solid_color("#64748B"),
                            "fontSize": lit("7.5D"),
                            "fontFamily": lit("'Segoe UI Semibold'"),
                        }
                    }
                ],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("false")}}],
                "title": [{"properties": {"show": lit("false")}}],
                "visualHeader": [{"properties": {"show": lit("false")}}],
                "padding": [{"properties": {"top": lit("0D"), "right": lit("0D"), "bottom": lit("0D"), "left": lit("0D")}}],
            },
            "drillFilterOtherVisuals": True,
        },
    }
    return vid, payload


def make_table(
    page_key: str,
    idx: int,
    title: str | None,
    columns: list[tuple[str, str, str]],
    measures: list[tuple[str, str]],
    x: int,
    y: int,
    w: int,
    h: int,
    sort_field: dict | None = None,
    sort_dir: str = "Descending",
    show_bg: bool = False,
    show_border: bool = False,
    show_totals: bool = True,
    column_font_colors: list[tuple[str, str]] | None = None,
) -> tuple[str, dict]:
    vid = hex20(f"{page_key}-table-{idx}")
    projections = [col_ref(e, p, lbl) for e, p, lbl in columns] + [meas_ref("_Measures", m, lbl) for m, lbl in measures]
    query: dict = {"queryState": {"Values": {"projections": projections}}}
    if sort_field:
        query["sortDefinition"] = {
            "sort": [{"field": sort_field, "direction": sort_dir}],
            "isDefaultSort": False,
        }
    values_objs: list[dict] = [
        {
            "properties": {
                "fontColorPrimary": solid_color("#0F172A"),
                "backColorPrimary": solid_color("#FFFFFF"),
                "fontColorSecondary": solid_color("#0F172A"),
                "backColorSecondary": solid_color("#F8FAFC"),
                "fontSize": lit("8.5D"),
            }
        }
    ]
    if column_font_colors:
        for col_qref, color_meas in column_font_colors:
            values_objs.append(
                {
                    "selector": {"metadata": col_qref},
                    "properties": {"fontColor": measure_color(color_meas)},
                }
            )
    payload = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
        "name": vid,
        "position": {"x": x, "y": y, "z": idx * 10, "width": w, "height": h, "tabOrder": idx * 10},
        "visual": {
            "visualType": "tableEx",
            "query": query,
            "objects": {
                "grid": [
                    {
                        "properties": {
                            "gridVertical": lit("false"),
                            "gridHorizontal": lit("true"),
                            "gridHorizontalColor": solid_color("#E2E8F0"),
                            "rowPadding": lit("3D"),
                            "textSize": lit("8.5D"),
                        }
                    }
                ],
                "columnHeaders": [
                    {
                        "properties": {
                            "fontColor": solid_color("#1E293B"),
                            "backColor": solid_color("#F8FAFC"),
                            "fontSize": lit("8.5D"),
                            "fontFamily": lit("'Segoe UI Semibold'"),
                        }
                    }
                ],
                "values": values_objs,
                "total": [
                    {
                        "properties": {
                            "totals": lit("true" if show_totals else "false"),
                            "fontColor": solid_color("#0F172A"),
                            "backColor": solid_color("#F1F5F9"),
                        }
                    }
                ],
            },
            "visualContainerObjects": card_container_style(
                title=title,
                bg="#FFFFFF",
                border_color="#DCE3EC",
                pad_top=4,
                pad_side=6,
                pad_bottom=4,
                show_bg=show_bg,
                show_border=show_border,
            ),
            "drillFilterOtherVisuals": True,
        },
    }
    return vid, payload


def make_svg_map_table(page_key: str, idx: int, x: int, y: int, w: int, h: int) -> tuple[str, dict]:
    """Borderless single-cell tableEx rendering live filter-responsive _Measures.India Region Map SVG."""
    vid = hex20(f"{page_key}-svgmap-{idx}")
    payload = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
        "name": vid,
        "position": {"x": x, "y": y, "z": idx * 10, "width": w, "height": h, "tabOrder": idx * 10},
        "visual": {
            "visualType": "tableEx",
            "query": {"queryState": {"Values": {"projections": [meas_ref("_Measures", "India Region Map SVG", " ")]}}},
            "objects": {
                "grid": [
                    {
                        "properties": {
                            "gridVertical": lit("false"),
                            "gridHorizontal": lit("false"),
                            "outlineWeight": lit("0D"),
                            "outlineColor": solid_color("#FFFFFF"),
                            "rowPadding": lit("0D"),
                            "textSize": lit("8D"),
                            "imageHeight": lit("150D"),
                        }
                    }
                ],
                "columnHeaders": [
                    {
                        "properties": {
                            "fontColor": solid_color("#FFFFFF"),
                            "backColor": solid_color("#FFFFFF"),
                            "outline": lit("'None'"),
                            "fontSize": lit("8D"),
                        }
                    }
                ],
                "values": [
                    {
                        "properties": {
                            "fontColorPrimary": solid_color("#0F172A"),
                            "backColorPrimary": solid_color("#FFFFFF"),
                            "fontColorSecondary": solid_color("#0F172A"),
                            "backColorSecondary": solid_color("#FFFFFF"),
                            "outline": lit("'None'"),
                            "fontSize": lit("8D"),
                        }
                    }
                ],
                "columnWidth": [
                    {
                        "selector": {"metadata": "_Measures.India Region Map SVG"},
                        "properties": {"value": lit(f"{max(w - 10, 140)}D")},
                    }
                ],
                "total": [{"properties": {"totals": lit("false")}}],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("false")}}],
                "title": [{"properties": {"show": lit("false")}}],
                "visualHeader": [{"properties": {"show": lit("false")}}],
                "padding": [{"properties": {"top": lit("0D"), "right": lit("0D"), "bottom": lit("0D"), "left": lit("0D")}}],
            },
            "drillFilterOtherVisuals": True,
        },
    }
    return vid, payload


def build_report() -> None:
    write_json(
        RPT_DIR / ".platform",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
            "metadata": {"type": "Report", "displayName": PROJECT_NAME},
            "config": {"version": "2.0", "logicalId": stable_guid("platform-report")},
        },
    )

    write_json(
        RPT_DIR / "definition.pbir",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
            "version": "4.0",
            "datasetReference": {"byPath": {"path": f"../{PROJECT_NAME}.SemanticModel"}},
        },
    )

    res_dir = RPT_DIR / "StaticResources" / "RegisteredResources"
    if res_dir.exists():
        shutil.rmtree(res_dir)

    theme_name = "IndiaSupplyChainTheme"
    write_json(
        res_dir / f"{theme_name}.json",
        {
            "name": theme_name,
            "dataColors": ["#0F3460", "#EF4444", "#0EA5E9", "#10B981", "#F59E0B", "#475569", "#8B5CF6"],
            "background": "#EDF2F7",
            "foreground": "#0F172A",
            "tableAccent": "#0F3460",
            "good": "#10B981",
            "neutral": "#F59E0B",
            "bad": "#EF4444",
            "textClasses": {
                "title": {"fontFace": "Segoe UI Semibold", "color": "#0F172A", "fontSize": 10.5},
                "header": {"fontFace": "Segoe UI Semibold", "color": "#1E293B", "fontSize": 9.5},
                "label": {"fontFace": "Segoe UI", "color": "#64748B", "fontSize": 8.5},
                "callout": {"fontFace": "Segoe UI Bold", "color": "#FFFFFF", "fontSize": 19},
            },
            "visualStyles": {
                "actionButton": {
                    "*": {
                        "fill": [{"show": False}],
                        "outline": [{"show": False}],
                        "icon": [{"show": False}],
                        "text": [{"show": False}],
                    }
                }
            },
        },
    )

    p1_id = hex20("page-executive")
    p2_id = hex20("page-routes")
    p3_id = hex20("page-suppliers")
    p4_id = hex20("page-about")

    # Content width x=156..1264 (1108px)
    # 5 cards: 5*212 + 4*12 = 1108px
    p1_kpis = [
        (156, 212, "Total Orders", "#0EA5E9", "box"),
        (380, 212, "Total Order Value (₹)", "#06B6D4", "rupee"),
        (604, 212, "On-Time Delivery %", "#10B981", "check"),
        (828, 212, "Avg Delay (Late Orders)", "#EF4444", "clock"),
        (1052, 212, "Total Shipping Cost (₹)", "#8B5CF6", "coins"),
    ]
    # 4 cards: 4*268 + 3*12 = 1108px
    p2_kpis = [
        (156, 268, "Active Corridors", "#0EA5E9", "route"),
        (436, 268, "Avg Corridor Distance", "#06B6D4", "route"),
        (716, 268, "Carrier Benchmark OT %", "#10B981", "check"),
        (996, 268, "Shipping Cost % of Value", "#EF4444", "coins"),
    ]
    p3_kpis = [
        (156, 268, "Active Suppliers", "#0EA5E9", "box"),
        (436, 268, "Avg Supplier Lead Time", "#06B6D4", "clock"),
        (716, 268, "Avg Defect Rate %", "#EF4444", "shield"),
        (996, 268, "Avg Unit Cost (₹)", "#10B981", "rupee"),
    ]
    p4_kpis = p1_kpis

    p1_cards = [
        (156, 186, 594, 226, "Monthly Order Performance", "chart"),
        (762, 186, 502, 226, "Orders by Region", "pin"),
        (156, 424, 336, 228, "Delivery Status Split", "pie"),
        (504, 424, 376, 228, "Order Value &amp; Shipping Cost by Origin Hub", "truck"),
        (892, 424, 372, 228, "Top Corridors Performance", "trophy"),
    ]
    p2_cards = [
        (156, 186, 594, 226, "Carrier Fulfillment: On-Time vs. Delayed Orders", "chart"),
        (762, 186, 502, 226, "Avg Actual Transit Days by Origin City", "clock"),
        (156, 424, 1108, 228, "Corridor Efficiency &amp; Delay Scorecard", "table"),
    ]
    p3_cards = [
        (156, 186, 548, 226, "Supplier Defect Rate % (Ranked High to Low)", "shield"),
        (716, 186, 548, 226, "Monthly Delayed Orders &amp; Avg Delay (Days)", "chart"),
        (156, 424, 548, 228, "Order Value by Supplier (Ranked High to Low)", "rupee"),
        (716, 424, 548, 228, "Order Fulfillment &amp; Delay Audit Log", "table"),
    ]
    p4_cards = [
        (156, 186, 548, 226, "Dataset Provenance &amp; Live Scope", "database"),
        (716, 186, 548, 226, "Star Schema &amp; Model Footprint", "schema"),
        (156, 424, 548, 228, "Power Query (M) Cleaning Pipeline", "pipeline"),
        (716, 424, 548, 228, "DAX KPI &amp; Slicer Methodology", "formula"),
    ]

    hero_uri = hero_banner_data_uri()
    port_uri = sidebar_port_data_uri()
    region_counts = load_live_region_counts()
    png_specs = {
        "bg_executive.png": generate_page_svg(
            0, p1_kpis, p1_cards, hero_uri, port_uri, region_counts=region_counts, show_india_region_map=True
        ),
        "bg_routes.png": generate_page_svg(1, p2_kpis, p2_cards, hero_uri, port_uri),
        "bg_suppliers.png": generate_page_svg(2, p3_kpis, p3_cards, hero_uri, port_uri),
        "bg_about.png": generate_page_svg(3, p4_kpis, p4_cards, hero_uri, port_uri),
    }
    for fname, svg_text in png_specs.items():
        render_svg_to_png(svg_text, res_dir / fname)

    def_dir = RPT_DIR / "definition"
    write_json(
        def_dir / "version.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
            "version": "2.0.0",
        },
    )

    write_json(
        def_dir / "report.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.1.0/schema.json",
            "themeCollection": {
                "baseTheme": {
                    "name": "CY24SU10",
                    "reportVersionAtImport": {"visual": "1.8.95", "report": "2.0.95", "page": "1.3.95"},
                    "type": "SharedResources",
                },
                "customTheme": {
                    "name": f"{theme_name}.json",
                    "reportVersionAtImport": {"visual": "1.8.95", "report": "2.0.95", "page": "1.3.95"},
                    "type": "RegisteredResources",
                },
            },
            "resourcePackages": [
                {
                    "name": "RegisteredResources",
                    "type": "RegisteredResources",
                    "items": [
                        {"name": f"{theme_name}.json", "path": f"{theme_name}.json", "type": "CustomTheme"},
                        {"name": "bg_executive.png", "path": "bg_executive.png", "type": "Image"},
                        {"name": "bg_routes.png", "path": "bg_routes.png", "type": "Image"},
                        {"name": "bg_suppliers.png", "path": "bg_suppliers.png", "type": "Image"},
                        {"name": "bg_about.png", "path": "bg_about.png", "type": "Image"},
                    ],
                }
            ],
            "settings": {
                "useStylableVisualContainerHeader": True,
                "useEnhancedTooltips": True,
                "filterPaneHiddenInEditMode": True,
                "pagesPosition": "Bottom",
            },
        },
    )

    def nav_buttons_for(page_key: str) -> list[tuple[str, dict]]:
        return [
            make_nav_button(page_key, 1, p1_id, 148),
            make_nav_button(page_key, 2, p2_id, 200),
            make_nav_button(page_key, 3, p3_id, 252),
            make_nav_button(page_key, 4, p4_id, 332),
        ]

    def insights_footer_for(page_key: str) -> list[tuple[str, dict]]:
        return [
            make_insight_pill(page_key, 1, "Insight Top Region", 328),
            make_insight_pill(page_key, 2, "Insight Late Exposure", 571, text_color="Color KPI Delay"),
            make_insight_pill(page_key, 3, "Insight Top Hub", 814),
            make_insight_pill(page_key, 4, "Insight Defect Watch", 1057, text_color="Color KPI Defect"),
        ]

    pages_spec = [
        {
            "id": p1_id,
            "displayName": "Overview",
            "bg_img": "bg_executive.png",
            "visuals": [
                *nav_buttons_for("p1"),
                make_textbox(
                    "p1",
                    1,
                    [("Supply Chain & Logistics Control Tower", "Segoe UI Bold", "19px", "#FFFFFF")],
                    168,
                    10,
                    574,
                    32,
                ),
                make_subtitle_card("p1", 1),
                make_slicer("p1", 2, "Orders", "region", "Region", 760, 12, 160, 58, sync_group="SyncRegion"),
                make_slicer("p1", 3, "DimDate", "MonthShort", "Month (2024)", 932, 12, 160, 58, sync_group="SyncMonth"),
                make_slicer("p1", 4, "Orders", "delivery_status", "Status", 1104, 12, 160, 58, sync_group="SyncStatus"),
                *make_glass_kpi("p1", 5, "Total Orders", "Sub Total Orders", 156, 212, font_size=20, sub_color="#34D399"),
                *make_glass_kpi("p1", 6, "Total Order Value", "Sub Order Value", 380, 212, font_size=18, sub_color="#38BDF8"),
                *make_glass_kpi("p1", 7, "On-Time Delivery %", "Sub On-Time", 604, 212, font_size=20, sub_color="Color KPI On-Time"),
                *make_glass_kpi("p1", 8, "Avg Delay (Late Orders)", "Sub Avg Delay", 828, 212, font_size=19, sub_color="Color KPI Delay"),
                *make_glass_kpi("p1", 9, "Total Shipping Cost", "Sub Shipping Cost", 1052, 212, font_size=18, sub_color="Color KPI Cost Ratio"),
                make_chart(
                    "p1",
                    10,
                    "lineClusteredColumnComboChart",
                    None,
                    "DimDate",
                    "MonthYearLabel",
                    ["Total Order Value"],
                    162,
                    218,
                    582,
                    190,
                    y2_measures=["On-Time Delivery %"],
                    tooltips=["Total Orders", "On-Time Orders", "Delayed Orders", "Total Shipping Cost"],
                    sort_by_cat_asc=True,
                    objects=clean_axis_objects(
                        show_legend=True,
                        show_labels=False,
                        series_colors=[
                            ("_Measures.Total Order Value", "#0F3460"),
                            ("_Measures.On-Time Delivery %", "#0EA5E9"),
                        ],
                        line_label_measure="_Measures.On-Time Delivery %",
                        line_label_color="#0F172A",
                        extra_objects={
                            "lineStyles": [{"properties": {"showMarker": lit("true"), "markerSize": lit("4D"), "strokeWidth": lit("2.5D")}}],
                        },
                    ),
                ),
                # Live interactive 36-state/UT India SVG Choropleth Map reacting to every slicer & cross-filter
                make_svg_map_table("p1", 11, 774, 214, 184, 178),
                # Region summary scorecard beside the live SVG India Choropleth
                make_table(
                    "p1",
                    12,
                    None,
                    [("Orders", "region", "Region")],
                    [("Total Orders", "Orders"), ("On-Time Delivery %", "On-Time %")],
                    966,
                    220,
                    290,
                    184,
                    sort_field=meas_ref("_Measures", "Total Orders")["field"],
                    show_bg=False,
                    show_border=False,
                    show_totals=False,
                    column_font_colors=[("_Measures.On-Time Delivery %", "Table Color On-Time")],
                ),
                make_donut(
                    "p1",
                    13,
                    None,
                    "Orders",
                    "delivery_status",
                    "Total Orders",
                    162,
                    456,
                    324,
                    192,
                    tooltips=["Total Order Value", "Avg Delay (Late Orders)", "Shipping Cost Ratio %"],
                ),
                make_donut_center_card("p1", 13, "Total Orders", 244, 528, 72, 48, z=135),
                make_chart(
                    "p1",
                    14,
                    "clusteredBarChart",
                    None,
                    "Routes",
                    "origin",
                    ["Total Order Value", "Total Shipping Cost"],
                    510,
                    456,
                    364,
                    192,
                    tooltips=["Total Orders", "On-Time Delivery %", "Avg Actual Transit Days"],
                    sort_by_measure="Total Order Value",
                    objects=clean_axis_objects(
                        show_legend=True,
                        show_labels=True,
                        series_colors=[
                            ("_Measures.Total Order Value", "#0F3460"),
                            ("_Measures.Total Shipping Cost", "#0EA5E9"),
                        ],
                    ),
                ),
                make_table(
                    "p1",
                    15,
                    None,
                    [
                        ("Routes", "CorridorShort", "Corridor"),
                        ("Routes", "distance", "Dist (km)"),
                        ("Routes", "avg_delivery_time", "Est. Transit"),
                    ],
                    [
                        ("Total Orders", "Orders"),
                        ("On-Time Delivery %", "OT %"),
                    ],
                    898,
                    456,
                    360,
                    192,
                    sort_field=meas_ref("_Measures", "Total Orders")["field"],
                    show_totals=False,
                    column_font_colors=[("_Measures.On-Time Delivery %", "Table Color On-Time")],
                ),
                *insights_footer_for("p1"),
            ],
        },
        {
            "id": p2_id,
            "displayName": "Routes & Carriers",
            "bg_img": "bg_routes.png",
            "visuals": [
                *nav_buttons_for("p2"),
                make_textbox(
                    "p2",
                    1,
                    [("Routes & Carriers Performance", "Segoe UI Bold", "19px", "#FFFFFF")],
                    168,
                    10,
                    574,
                    32,
                ),
                make_subtitle_card("p2", 1),
                make_slicer("p2", 2, "Orders", "region", "Region", 760, 12, 160, 58, sync_group="SyncRegion"),
                make_slicer("p2", 3, "Routes", "origin", "Origin City", 932, 12, 160, 58),
                make_slicer("p2", 4, "Carriers", "CarrierName", "Carrier", 1104, 12, 160, 58),
                *make_glass_kpi("p2", 5, "Active Routes", "Sub Active Routes", 156, 268, font_size=20, sub_color="#38BDF8"),
                *make_glass_kpi("p2", 6, "Avg Route Distance (km)", "Sub Route Distance", 436, 268, font_size=20, sub_color="#38BDF8"),
                *make_glass_kpi("p2", 7, "Avg Carrier On-Time Rate", "Sub Carrier Benchmark", 716, 268, font_size=20, sub_color="Color KPI On-Time"),
                *make_glass_kpi("p2", 8, "Shipping Cost Ratio %", "Sub Shipping Ratio", 996, 268, font_size=20, sub_color="Color KPI Cost Ratio"),
                make_chart(
                    "p2",
                    9,
                    "clusteredColumnChart",
                    None,
                    "Carriers",
                    "CarrierName",
                    ["On-Time Orders", "Delayed Orders"],
                    162,
                    218,
                    582,
                    190,
                    tooltips=["On-Time Delivery %", "Avg Carrier On-Time Rate", "Total Shipping Cost"],
                    sort_by_measure="Total Orders",
                    objects=clean_axis_objects(
                        show_legend=True,
                        show_labels=True,
                        series_colors=[
                            ("_Measures.On-Time Orders", "#0F3460"),
                            ("_Measures.Delayed Orders", "#EF4444"),
                        ],
                    ),
                ),
                make_chart(
                    "p2",
                    10,
                    "clusteredBarChart",
                    None,
                    "Routes",
                    "origin",
                    ["Avg Actual Transit Days"],
                    768,
                    218,
                    490,
                    190,
                    tooltips=["Total Orders", "Avg Route Distance (km)", "On-Time Delivery %"],
                    sort_by_measure="Avg Actual Transit Days",
                    objects=clean_axis_objects(
                        show_legend=False,
                        show_labels=True,
                        dynamic_fill_measure="Chart Color Transit Bar",
                    ),
                ),
                make_table(
                    "p2",
                    11,
                    None,
                    [
                        ("Routes", "RouteLabel", "Corridor"),
                        ("Routes", "distance", "Distance (km)"),
                        ("Routes", "avg_delivery_time", "Est. Transit"),
                    ],
                    [
                        ("Total Orders", "Orders"),
                        ("On-Time Delivery %", "On-Time %"),
                        ("Avg Actual Transit Days", "Actual Transit"),
                        ("Total Order Value", "Order Value"),
                        ("Total Shipping Cost", "Shipping Cost"),
                    ],
                    162,
                    456,
                    1096,
                    192,
                    sort_field=meas_ref("_Measures", "Total Order Value")["field"],
                    column_font_colors=[("_Measures.On-Time Delivery %", "Table Color On-Time")],
                ),
                *insights_footer_for("p2"),
            ],
        },
        {
            "id": p3_id,
            "displayName": "Suppliers & Orders",
            "bg_img": "bg_suppliers.png",
            "visuals": [
                *nav_buttons_for("p3"),
                make_textbox(
                    "p3",
                    1,
                    [("Suppliers & Order Delay Audit", "Segoe UI Bold", "19px", "#FFFFFF")],
                    168,
                    10,
                    574,
                    32,
                ),
                make_subtitle_card("p3", 1),
                make_slicer("p3", 2, "Orders", "region", "Region", 760, 12, 160, 58, sync_group="SyncRegion"),
                make_slicer("p3", 3, "Suppliers", "SupplierName", "Supplier", 932, 12, 160, 58),
                make_slicer("p3", 4, "Orders", "delivery_status", "Status", 1104, 12, 160, 58, sync_group="SyncStatus"),
                *make_glass_kpi("p3", 5, "Active Suppliers", "Sub Active Suppliers", 156, 268, font_size=20, sub_color="#38BDF8"),
                *make_glass_kpi("p3", 6, "Avg Supplier Lead Time", "Sub Lead Time", 436, 268, font_size=20, sub_color="#38BDF8"),
                *make_glass_kpi("p3", 7, "Avg Supplier Defect Rate", "Sub Defect Rate", 716, 268, font_size=20, sub_color="Color KPI Defect"),
                *make_glass_kpi("p3", 8, "Avg Cost per Unit", "Sub Unit Cost", 996, 268, font_size=20, sub_color="#34D399"),
                make_chart(
                    "p3",
                    9,
                    "clusteredColumnChart",
                    None,
                    "Suppliers",
                    "SupplierName",
                    ["Avg Supplier Defect Rate"],
                    162,
                    218,
                    536,
                    190,
                    tooltips=["Total Orders", "Total Order Value", "Avg Supplier Lead Time", "Avg Cost per Unit"],
                    sort_by_measure="Avg Supplier Defect Rate",
                    objects=clean_axis_objects(
                        show_legend=False,
                        show_labels=False,
                        dynamic_fill_measure="Chart Color Defect Bar",
                    ),
                ),
                make_chart(
                    "p3",
                    10,
                    "lineClusteredColumnComboChart",
                    None,
                    "DimDate",
                    "MonthYearLabel",
                    ["Delayed Orders"],
                    722,
                    218,
                    536,
                    190,
                    y2_measures=["Avg Delay (Late Orders)"],
                    tooltips=["Total Orders", "Delay Rate %", "Total Shipping Cost"],
                    sort_by_cat_asc=True,
                    objects=clean_axis_objects(
                        show_legend=True,
                        show_labels=False,
                        series_colors=[
                            ("_Measures.Delayed Orders", "#FCA5A5"),
                            ("_Measures.Avg Delay (Late Orders)", "#DC2626"),
                        ],
                        line_label_measure="_Measures.Avg Delay (Late Orders)",
                        line_label_color="#991B1B",
                        extra_objects={
                            "lineStyles": [{"properties": {"showMarker": lit("true"), "markerSize": lit("4D"), "strokeWidth": lit("2.5D")}}],
                        },
                    ),
                ),
                make_chart(
                    "p3",
                    11,
                    "clusteredColumnChart",
                    None,
                    "Suppliers",
                    "SupplierName",
                    ["Total Order Value"],
                    162,
                    456,
                    536,
                    192,
                    tooltips=["Total Orders", "On-Time Delivery %", "Avg Supplier Defect Rate"],
                    sort_by_measure="Total Order Value",
                    objects=clean_axis_objects(
                        show_legend=False,
                        show_labels=False,
                        series_colors=[("_Measures.Total Order Value", "#0F3460")],
                    ),
                ),
                make_table(
                    "p3",
                    12,
                    None,
                    [
                        ("Orders", "order_id", "Order ID"),
                        ("Suppliers", "SupplierName", "Supplier"),
                        ("Orders", "region", "Region"),
                        ("Orders", "delivery_status", "Status"),
                        ("Orders", "delay_days", "Delay (Days)"),
                    ],
                    [("Total Order Value", "Order Value")],
                    722,
                    456,
                    536,
                    192,
                    sort_field=col_ref("Orders", "delay_days")["field"],
                    column_font_colors=[("Orders.delay_days", "Table Color Order Delay")],
                ),
                *insights_footer_for("p3"),
            ],
        },
        {
            "id": p4_id,
            "displayName": "About & Data Source",
            "bg_img": "bg_about.png",
            "visuals": [
                *nav_buttons_for("p4"),
                make_textbox(
                    "p4",
                    1,
                    [("Data Provenance, Model & Methodology", "Segoe UI Bold", "19px", "#FFFFFF")],
                    168,
                    10,
                    574,
                    32,
                ),
                make_subtitle_card("p4", 1),
                make_slicer("p4", 2, "Orders", "region", "Region", 760, 12, 160, 58, sync_group="SyncRegion"),
                make_slicer("p4", 3, "DimDate", "MonthShort", "Month (2024)", 932, 12, 160, 58, sync_group="SyncMonth"),
                make_slicer("p4", 4, "Orders", "delivery_status", "Status", 1104, 12, 160, 58, sync_group="SyncStatus"),
                *make_glass_kpi("p4", 5, "Total Orders", "Sub Total Orders", 156, 212, font_size=20, sub_color="#34D399"),
                *make_glass_kpi("p4", 6, "Total Order Value", "Sub Order Value", 380, 212, font_size=18, sub_color="#38BDF8"),
                *make_glass_kpi("p4", 7, "On-Time Delivery %", "Sub On-Time", 604, 212, font_size=20, sub_color="Color KPI On-Time"),
                *make_glass_kpi("p4", 8, "Avg Delay (Late Orders)", "Sub Avg Delay", 828, 212, font_size=19, sub_color="Color KPI Delay"),
                *make_glass_kpi("p4", 9, "Total Shipping Cost", "Sub Shipping Cost", 1052, 212, font_size=18, sub_color="Color KPI Cost Ratio"),
                # Card 1: Dataset Provenance & Live Scope (structural text + live DAX footprint cards)
                make_textbox(
                    "p4",
                    10,
                    [
                        ("Primary Repository: github.com/shobhnatanwar/supply-chain-optimisation (dataset_raw/)", "Segoe UI Semibold", "10.5px", "#0F172A"),
                        ("Source CSV Tables: orders_raw.csv (fact), routes_raw.csv, suppliers_raw.csv, and carriers_raw.csv (dimensions).", "Segoe UI", "10px", "#334155"),
                        ("Network Coverage: Simulated Indian freight operations across North, South, East, West, and Central zones.", "Segoe UI", "10px", "#475569"),
                    ],
                    166,
                    220,
                    528,
                    94,
                ),
                make_live_stat_card("p4", 11, "Model Dataset Summary", "Live Dataset Footprint", 166, 320, 528, 40, font_size=10),
                make_live_stat_card("p4", 12, "Model Order Span", "Order Date Span", 166, 364, 260, 40, font_size=10),
                make_live_stat_card("p4", 13, "Model Missing FKs", "Null Foreign Keys", 434, 364, 260, 40, font_size=9),
                # Card 2: Star Schema & Model Footprint
                make_textbox(
                    "p4",
                    14,
                    [
                        ("Star Schema Architecture: Fact table Orders joined Many-to-One single-direction to DimDate, Routes, Suppliers, and Carriers.", "Segoe UI Semibold", "10.5px", "#0F172A"),
                        ("Semantic Layer: Dedicated _Measures table with organized display folders and dynamic cross-filtered KPIs.", "Segoe UI", "10px", "#334155"),
                        ("Calendar Sorting: DimDate attributes MonthShort and MonthYearLabel sort chronologically via MonthNumber and YearMonthSort.", "Segoe UI", "10px", "#475569"),
                    ],
                    726,
                    220,
                    528,
                    94,
                ),
                make_live_stat_card("p4", 15, "Model Calendar Span", "DimDate Calendar Range", 726, 320, 528, 40, font_size=10),
                make_live_stat_card("p4", 16, "Active Routes", "Active Corridors (Filtered)", 726, 364, 260, 40, font_size=11),
                make_live_stat_card("p4", 17, "Active Suppliers", "Active Suppliers (Filtered)", 994, 364, 260, 40, font_size=11),
                # Card 3: Power Query (M) Cleaning Pipeline
                make_textbox(
                    "p4",
                    18,
                    [
                        ("• Locale-Safe Parsing: Text.Trim and Number.FromText(..., \"en-US\") applied to numeric, currency, and date fields.", "Segoe UI", "10px", "#334155"),
                        ("• Foreign Key Normalization: Float-formatted CSV keys converted cleanly to Int64 while preserving missing FK nulls.", "Segoe UI", "10px", "#334155"),
                        ("• Route Enrichment: Blank origin/destination cities standardized as 'Unknown'; CorridorShort and RouteLabel generated.", "Segoe UI", "10px", "#334155"),
                        ("• Delay & Transit Imputation: Missing delay_days derived from delivery_date - promised_delivery_date; ActualTransitDays computed from delivery_date - order_date.", "Segoe UI", "10px", "#334155"),
                        ("• Calendar Table: Continuous DimDate built in M spanning the full active order calendar year.", "Segoe UI", "10px", "#334155"),
                    ],
                    166,
                    458,
                    528,
                    184,
                ),
                # Card 4: DAX KPI & Slicer Methodology
                make_textbox(
                    "p4",
                    19,
                    [
                        ("• Zero-Safe Ratios: DIVIDE() computes On-Time Delivery %, Delay Rate %, and Shipping Cost Ratio % cleanly.", "Segoe UI", "10px", "#334155"),
                        ("• Cross-Filter Propagation: Dimension KPIs (Route Distance, Carrier OT %, Lead Time, Defect Rate, Unit Cost) apply CROSSFILTER(..., Both) so fact slicers propagate dynamically.", "Segoe UI", "10px", "#334155"),
                        ("• Blank & Tie Guards: COALESCE(..., 0) and FILTER(VALUES(...), [Total Orders] > 0) with deterministic TOPN tie-breaking prevent blank strings.", "Segoe UI", "10px", "#334155"),
                        ("• Live Sub-Metrics & Insights: Every KPI sub-label, donut center total, and footer insight is driven by live DAX.", "Segoe UI", "10px", "#334155"),
                    ],
                    726,
                    458,
                    528,
                    184,
                ),
                *insights_footer_for("p4"),
            ],
        },
    ]

    pages_dir = def_dir / "pages"
    if pages_dir.exists():
        shutil.rmtree(pages_dir)

    write_json(
        pages_dir / "pages.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
            "pageOrder": [p["id"] for p in pages_spec],
            "activePageName": pages_spec[0]["id"],
        },
    )

    for page in pages_spec:
        pdir = pages_dir / page["id"]
        bg_name = page["bg_img"]
        write_json(
            pdir / "page.json",
            {
                "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
                "name": page["id"],
                "displayName": page["displayName"],
                "displayOption": "FitToPage",
                "width": 1280,
                "height": 720,
                "objects": {
                    "background": [
                        {
                            "properties": {
                                "transparency": lit("0D"),
                                "image": {
                                    "image": {
                                        "name": lit(f"'{bg_name}'"),
                                        "url": {
                                            "expr": {
                                                "ResourcePackageItem": {
                                                    "PackageName": "RegisteredResources",
                                                    "PackageType": 1,
                                                    "ItemName": bg_name,
                                                }
                                            }
                                        },
                                        "scaling": lit("'Fit'"),
                                    }
                                },
                            }
                        }
                    ],
                    "outspace": [
                        {
                            "properties": {
                                "color": solid_color("#0A162B"),
                                "transparency": lit("0D"),
                            }
                        }
                    ],
                },
            },
        )
        for vid, vpayload in page["visuals"]:
            write_json(pdir / "visuals" / vid / "visual.json", vpayload)


def main() -> None:
    build_pbip_root()
    build_semantic_model()
    build_report()
    print(f"Built {PROJECT_NAME}.pbip, SemanticModel, and Report successfully.")


if __name__ == "__main__":
    main()
