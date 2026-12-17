"""Export all standalone dashboard backgrounds, SVGs, cropped photos, maps, and theme JSON into assets/."""

from __future__ import annotations

import base64
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_indian_pbip as pb

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
RES_DIR = ROOT / "IndianSupplyChainAnalytics.Report" / "StaticResources" / "RegisteredResources"


def save_data_uri_image(uri: str, out_path: Path) -> None:
    if not uri or "," not in uri:
        return
    out_path.parent.mkdir(parents=True, exist_ok=True)
    _, b64 = uri.split(",", 1)
    out_path.write_bytes(base64.b64decode(b64))


def main() -> None:
    # Remove any old flat files from assets/ before organizing cleanly into subfolders
    if ASSETS_DIR.exists():
        for old_file in ASSETS_DIR.iterdir():
            if old_file.is_file():
                old_file.unlink()

    bg_png_dir = ASSETS_DIR / "backgrounds_png"
    bg_svg_dir = ASSETS_DIR / "backgrounds_svg"
    hero_dir = ASSETS_DIR / "hero_and_textures"
    maps_dir = ASSETS_DIR / "maps"
    theme_dir = ASSETS_DIR / "theme"
    for d in (bg_png_dir, bg_svg_dir, hero_dir, maps_dir, theme_dir):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Copy 2560x1440 rendered PNG backgrounds & Custom Theme JSON
    for png in RES_DIR.glob("bg_*.png"):
        shutil.copy2(png, bg_png_dir / png.name)
    theme_file = RES_DIR / "IndiaSupplyChainTheme.json"
    if theme_file.exists():
        shutil.copy2(theme_file, theme_dir / theme_file.name)

    # 2. Export full hero image & exact cropped variants used in composite backgrounds
    if pb.HERO_IMG.exists():
        shutil.copy2(pb.HERO_IMG, hero_dir / "hero_logistics_full.jpg")
    hero_uri = pb.hero_banner_data_uri()
    port_uri = pb.sidebar_port_data_uri()
    save_data_uri_image(hero_uri, hero_dir / "hero_banner_crop_2276x364.jpg")
    save_data_uri_image(port_uri, hero_dir / "sidebar_port_crop_284x176.jpg")

    # 3. Export standalone vector page background SVGs matching build_report() geometry
    p1_kpis = [
        (156, 212, "Total Orders", "#0EA5E9", "box"),
        (380, 212, "Total Order Value (₹)", "#06B6D4", "rupee"),
        (604, 212, "On-Time Delivery %", "#10B981", "check"),
        (828, 212, "Avg Delay (Late Orders)", "#EF4444", "clock"),
        (1052, 212, "Total Shipping Cost (₹)", "#8B5CF6", "coins"),
    ]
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
    reg_counts = pb.load_live_region_counts()
    svgs = {
        "bg_executive.svg": pb.generate_page_svg(0, p1_kpis, p1_cards, hero_uri, port_uri, region_counts=reg_counts, show_india_region_map=True),
        "bg_routes.svg": pb.generate_page_svg(1, p2_kpis, p2_cards, hero_uri, port_uri),
        "bg_suppliers.svg": pb.generate_page_svg(2, p3_kpis, p3_cards, hero_uri, port_uri),
        "bg_about.svg": pb.generate_page_svg(3, p1_kpis, p4_cards, hero_uri, port_uri),
    }
    for name, content in svgs.items():
        (bg_svg_dir / name).write_text(content, encoding="utf-8")

    # 4. Export standalone India vector map assets + live filter preview PNG
    choropleth_inner = pb.build_india_choropleth_svg(reg_counts)
    (maps_dir / "india_36states_choropleth.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 152 174" width="304" height="348">\n  {choropleth_inner}\n</svg>\n',
        encoding="utf-8",
    )
    constellation_inner = pb.build_sidebar_india_constellation()
    (maps_dir / "india_sidebar_constellation.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 152 174" width="304" height="348" style="background:#081429">\n  {constellation_inner}\n</svg>\n',
        encoding="utf-8",
    )
    preview_src = ROOT / "assets" / "maps" / "svg_map_preview.png"
    if preview_src.exists() and preview_src != (maps_dir / "svg_map_preview.png"):
        shutil.copy2(preview_src, maps_dir / "svg_map_preview.png")

    print(f"Exported organized assets into {ASSETS_DIR}")


if __name__ == "__main__":
    main()
