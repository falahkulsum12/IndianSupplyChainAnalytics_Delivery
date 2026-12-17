"""Validate IndianSupplyChainAnalytics PBIP project integrity, TMDL references, and PBIR JSON schemas."""

from __future__ import annotations

import csv
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_NAME = "IndianSupplyChainAnalytics"
SM_DIR = BASE_DIR / f"{PROJECT_NAME}.SemanticModel"
RPT_DIR = BASE_DIR / f"{PROJECT_NAME}.Report"


def check_csv_headers() -> list[str]:
    errors: list[str] = []
    expected = {
        "carriers_raw.csv": ("Carriers.tmdl", 3),
        "routes_raw.csv": ("Routes.tmdl", 5),
        "suppliers_raw.csv": ("Suppliers.tmdl", 4),
        "orders_raw.csv": ("Orders.tmdl", 12),
    }
    for csv_name, (tmdl_name, col_count) in expected.items():
        csv_path = BASE_DIR / "data" / csv_name
        if not csv_path.exists():
            errors.append(f"Missing CSV: {csv_path}")
            continue
        with csv_path.open("r", encoding="utf-8-sig") as f:
            headers = next(csv.reader(f))
        if len(headers) != col_count:
            errors.append(f"{csv_name}: expected {col_count} cols, got {len(headers)}")
        tmdl_text = (SM_DIR / "definition" / "tables" / tmdl_name).read_text(encoding="utf-8")
        for h in headers:
            if f"sourceColumn: {h}" not in tmdl_text:
                errors.append(f"{tmdl_name}: missing sourceColumn {h}")
    return errors


def collect_tmdl_symbols() -> tuple[dict[str, set[str]], dict[str, set[str]], list[str]]:
    errors: list[str] = []
    columns: dict[str, set[str]] = {}
    measures: dict[str, set[str]] = {}

    model_text = (SM_DIR / "definition" / "model.tmdl").read_text(encoding="utf-8")
    if re.search(r"^\tref table ", model_text, re.MULTILINE):
        errors.append("model.tmdl: 'ref table' must NOT be indented with a tab")
    ref_tables = re.findall(r"^ref table (\S+)", model_text, re.MULTILINE)

    for tbl in ref_tables:
        tmdl_path = SM_DIR / "definition" / "tables" / f"{tbl}.tmdl"
        if not tmdl_path.exists():
            errors.append(f"Missing table TMDL: {tmdl_path}")
            continue
        txt = tmdl_path.read_text(encoding="utf-8")
        for line_no, line in enumerate(txt.splitlines(), start=1):
            if line.startswith(" ") and not line.strip().startswith("//"):
                errors.append(f"{tmdl_path.name}:{line_no} uses leading spaces instead of tabs")
        cols = set(re.findall(r"^\tcolumn '?([^'\n]+?)'?\s*$", txt, re.MULTILINE))
        meas = set(re.findall(r"^\tmeasure '?([^'=\n]+?)'?\s*=", txt, re.MULTILINE))
        columns[tbl] = cols
        measures[tbl] = meas

    rel_text = (SM_DIR / "definition" / "relationships.tmdl").read_text(encoding="utf-8")
    for side in ("fromColumn", "toColumn"):
        for tbl, col in re.findall(rf"^\t{side}: (\w+)\.(\w+)", rel_text, re.MULTILINE):
            if tbl not in columns or col not in columns[tbl]:
                errors.append(f"relationships.tmdl invalid {side}: {tbl}.{col}")

    return columns, measures, errors


def _validate_field_ref(
    fld: dict,
    columns: dict[str, set[str]],
    measures: dict[str, set[str]],
    context: str,
    errors: list[str],
) -> None:
    if "Column" in fld:
        ent = fld["Column"]["Expression"]["SourceRef"]["Entity"]
        prop = fld["Column"]["Property"]
        if ent not in columns or prop not in columns[ent]:
            errors.append(f"{context}: invalid Column {ent}.{prop}")
    elif "Measure" in fld:
        ent = fld["Measure"]["Expression"]["SourceRef"]["Entity"]
        prop = fld["Measure"]["Property"]
        if ent not in measures or prop not in measures[ent]:
            errors.append(f"{context}: invalid Measure {ent}.{prop}")


def _validate_nested_exprs(
    obj: object,
    columns: dict[str, set[str]],
    measures: dict[str, set[str]],
    context: str,
    errors: list[str],
) -> None:
    if isinstance(obj, dict):
        if "expr" in obj and isinstance(obj["expr"], dict):
            _validate_field_ref(obj["expr"], columns, measures, context, errors)
        for v in obj.values():
            _validate_nested_exprs(v, columns, measures, context, errors)
    elif isinstance(obj, list):
        for v in obj:
            _validate_nested_exprs(v, columns, measures, context, errors)


def _is_donut_center_card(card_vis: dict, donut_vis: dict) -> bool:
    """Allow intentional live-DAX Total Orders card nested strictly inside donutChart bounds."""
    if card_vis["type"] != "card" or donut_vis["type"] != "donutChart":
        return False
    if card_vis["z"] <= donut_vis["z"]:
        return False
    return (
        card_vis["x"] >= donut_vis["x"]
        and card_vis["y"] >= donut_vis["y"]
        and card_vis["r"] <= donut_vis["r"]
        and card_vis["b"] <= donut_vis["b"]
    )


def check_pbir_files(columns: dict[str, set[str]], measures: dict[str, set[str]]) -> list[str]:
    errors: list[str] = []
    schema_cache: dict[str, dict] = {}

    def fetch_schema(url: str) -> dict:
        if url not in schema_cache:
            try:
                with urllib.request.urlopen(url, timeout=10) as r:
                    schema_cache[url] = json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError:
                # Desktop versions (e.g. visualContainer/2.14.0) may precede public CDN publication; validate against baseline 2.4.0 contract
                if "/visualContainer/" in url:
                    fallback = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json"
                    return fetch_schema(fallback)
                schema_cache[url] = {}
        return schema_cache[url]

    pages_meta_path = RPT_DIR / "definition" / "pages" / "pages.json"
    pages_meta = json.loads(pages_meta_path.read_text(encoding="utf-8"))
    valid_page_ids = set(pages_meta.get("pageOrder", []))

    report_json_path = RPT_DIR / "definition" / "report.json"
    report_data = json.loads(report_json_path.read_text(encoding="utf-8"))
    registered_images: set[str] = set()
    for pkg in report_data.get("resourcePackages", []):
        if pkg.get("name") == "RegisteredResources":
            for item in pkg.get("items", []):
                if item.get("type") == "Image":
                    registered_images.add(item["name"])
                    img_path = RPT_DIR / "StaticResources" / "RegisteredResources" / item["path"]
                    if not img_path.exists():
                        errors.append(f"RegisteredResources missing image file: {img_path}")
                    else:
                        with Image.open(img_path) as im:
                            if im.size != (2560, 1440):
                                errors.append(f"{img_path.name}: expected 2560x1440 PNG, got {im.size}")

    json_files = [
        BASE_DIR / f"{PROJECT_NAME}.pbip",
        SM_DIR / "definition.pbism",
        RPT_DIR / "definition.pbir",
        RPT_DIR / "definition" / "version.json",
        report_json_path,
        pages_meta_path,
    ]
    page_files = sorted((RPT_DIR / "definition" / "pages").rglob("page.json"))
    visual_files = sorted((RPT_DIR / "definition" / "pages").rglob("visual.json"))
    json_files.extend(page_files)
    json_files.extend(visual_files)

    page_visuals: dict[str, list[dict]] = {}
    hardcoded_kpi_re = re.compile(
        r"(?:₹\s*[\d,]+(?:\.\d+)?|\b\d+(?:\.\d+)?%|\b\d{2,}(?:,\d{3})*(?:\.\d+)?\s*(?:orders?|routes?|corridors?|vendors?|suppliers?|carriers?|days?|km)\b|\b\d+\.\d+\s*(?:days?|km|k|m|cr)\b)",
        re.IGNORECASE,
    )

    default_schemas = {
        f"{PROJECT_NAME}.pbip": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "definition.pbism": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "definition.pbir": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
    }

    for jf in json_files:
        data = json.loads(jf.read_text(encoding="utf-8"))
        schema_url = data.get("$schema") or default_schemas.get(jf.name)
        if not schema_url:
            errors.append(f"{jf}: missing $schema")
            continue
        schema = fetch_schema(schema_url)
        for req_key in schema.get("required", []):
            if req_key == "$schema" and jf.name in default_schemas:
                continue
            if req_key not in data:
                errors.append(f"{jf}: missing required key '{req_key}'")
        allowed = set(schema.get("properties", {}).keys())
        if schema.get("additionalProperties") is False:
            extra = set(data.keys()) - allowed
            if extra:
                errors.append(f"{jf}: unexpected top-level keys {extra}")

        if jf.name == "page.json":
            bg_list = data.get("objects", {}).get("background", [])
            for bg in bg_list:
                item_name = (
                    bg.get("properties", {})
                    .get("image", {})
                    .get("image", {})
                    .get("url", {})
                    .get("expr", {})
                    .get("ResourcePackageItem", {})
                    .get("ItemName")
                )
                if item_name and item_name not in registered_images:
                    errors.append(f"{jf}: background image '{item_name}' not in report.json RegisteredResources")

        if jf.name == "visual.json":
            page_id = jf.parent.parent.parent.name
            vis = data.get("visual", {})
            vtype = vis.get("visualType")
            allowed_types = {
                "barChart", "clusteredBarChart", "columnChart", "clusteredColumnChart",
                "lineChart", "lineClusteredColumnComboChart", "donutChart",
                "card", "slicer", "tableEx", "textbox", "actionButton",
            }
            if vtype not in allowed_types:
                errors.append(f"{jf}: unsupported visualType '{vtype}'")

            # Bounds check (1280x720 canvas)
            pos = data.get("position", {})
            vx = float(pos.get("x", -1))
            vy = float(pos.get("y", -1))
            vw = float(pos.get("width", 0))
            vh = float(pos.get("height", 0))
            vz = float(pos.get("z", 0))
            if vw <= 0 or vh <= 0 or vx < 0 or vy < 0 or (vx + vw) > 1280 or (vy + vh) > 720:
                errors.append(f"{jf}: out-of-bounds position x={vx}, y={vy}, w={vw}, h={vh}")
            page_visuals.setdefault(page_id, []).append(
                {
                    "path": jf,
                    "name": data.get("name", jf.parent.name),
                    "type": vtype,
                    "x": vx,
                    "y": vy,
                    "r": vx + vw,
                    "b": vy + vh,
                    "z": vz,
                }
            )

            # QueryState + sortDefinition validation
            query = vis.get("query", {})
            qs = query.get("queryState", {})
            for role, state in qs.items():
                for proj in state.get("projections", []):
                    _validate_field_ref(proj.get("field", {}), columns, measures, f"{jf} ({role})", errors)
            for sort_item in query.get("sortDefinition", {}).get("sort", []):
                _validate_field_ref(sort_item.get("field", {}), columns, measures, f"{jf} (sortDefinition)", errors)
            _validate_nested_exprs(vis.get("objects", {}), columns, measures, f"{jf} (objects)", errors)

            # actionButton PageNavigation target validation
            if vtype == "actionButton":
                links = vis.get("visualContainerObjects", {}).get("visualLink", [])
                for lnk in links:
                    props = lnk.get("properties", {})
                    nav_val = props.get("navigationSection", {}).get("expr", {}).get("Literal", {}).get("Value")
                    if nav_val:
                        target_id = nav_val.strip("'")
                        if target_id not in valid_page_ids:
                            errors.append(f"{jf}: invalid navigationSection '{target_id}' not in pages.json pageOrder")

            # Hardcoded KPI metric guard in textbox visuals
            if vtype == "textbox":
                for gen in vis.get("objects", {}).get("general", []):
                    for para in gen.get("properties", {}).get("paragraphs", []):
                        for run in para.get("textRuns", []):
                            txt = run.get("value", "")
                            m = hardcoded_kpi_re.search(txt)
                            if m:
                                errors.append(f"{jf}: hardcoded KPI metric '{m.group(0)}' in textbox: {txt!r}")

    # Pairwise visual overlap detection per page
    for page_id, vlist in page_visuals.items():
        for i in range(len(vlist)):
            for j in range(i + 1, len(vlist)):
                a, b = vlist[i], vlist[j]
                if min(a["r"], b["r"]) > max(a["x"], b["x"]) and min(a["b"], b["b"]) > max(a["y"], b["y"]):
                    if _is_donut_center_card(a, b) or _is_donut_center_card(b, a):
                        continue
                    errors.append(
                        f"Page {page_id}: overlapping visuals {a['type']}({a['name']}) "
                        f"[{a['x']}..{a['r']}, {a['y']}..{a['b']}] and "
                        f"{b['type']}({b['name']}) [{b['x']}..{b['r']}, {b['y']}..{b['b']}]"
                    )

    return errors


def main() -> None:
    errors: list[str] = []
    errors.extend(check_csv_headers())
    columns, measures, tmdl_errs = collect_tmdl_symbols()
    errors.extend(tmdl_errs)
    errors.extend(check_pbir_files(columns, measures))

    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(" -", e)
        raise SystemExit(1)

    total_measures = sum(len(v) for v in measures.values())
    pages_count = len(list((RPT_DIR / "definition" / "pages").glob("*/page.json")))
    total_visuals = len(list((RPT_DIR / "definition" / "pages").rglob("visual.json")))
    print(
        f"VALIDATION PASSED: {len(columns)} tables, {total_measures} measures, "
        f"{pages_count} report pages, {total_visuals} visuals, 0 errors."
    )


if __name__ == "__main__":
    main()
