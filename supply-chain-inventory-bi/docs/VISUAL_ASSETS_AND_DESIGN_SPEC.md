# Dashboard Background, Visual Architecture & Asset Catalog

## 1. Visual Design Philosophy ("Executive Freight Control Tower")
Most operational BI dashboards suffer from low-contrast clutter or generic boxy white grids. This Control Tower borrows from real-world maritime/air-freight Operations Centers using a **two-zone visual hierarchy**:

1. **Command Zone (Top Hero & Left Navigation Rail — Deep Dusk Navy `#071226` → `#0B1830`):**
   - Houses persistent orientation (`Supply Chain Control Tower` isometric cube emblem + 4 navigation pills), global synced slicers (`Region`, `Month`, `Status`, `Origin`, `Carrier`, `Supplier`), and high-emphasis **frosted-glass KPI cards** with `4.5px` semantic left-edge accent strips (`#0EA5E9`, `#06B6D4`, `#10B981`, `#EF4444`, `#8B5CF6`).
   - A photographic dusk logistics scene (`hero_logistics_full.jpg` showing container vessel, gantry cranes, freight aircraft, and semi-truck) is cropped (`2276x364`) and masked beneath directional linear gradients (`heroGrad`, `heroVert`) so crisp white KPI typography stays high-contrast against moody horizon glow.
   - The left rail (`142px` wide) blends a port crane vignette (`portFade`) beneath the **36-state dotted constellation India map**, highlighting `8` interconnected logistics hubs (`Delhi`, `Jaipur`, `Mumbai`, `Pune`, `Hyderabad`, `Bangalore`, `Chennai`, `Kolkata`).

2. **Analytics Zone (Body Canvas — Soft Slate `#EDF2F7` + Elevated White Cards `#FFFFFF`):**
   - Transitions into an ultra-clean light analytics workspace (`#EDF2F7` backdrop, `#DCE3EC` 1px card strokes, subtle drop shadows `cardShadow`) so dense tables, combo charts, multi-series bars, and the **live interactive India SVG Choropleth Map** maximize legibility.

3. **Intelligence Footer (`y=664..714` Dark Navy Key Insights Bar):**
   - Mirrors the top command bar with a dark rounded strip housing `4` live DAX insight cards (`Insight Top Region`, `Insight Late Exposure`, `Insight Top Hub`, `Insight Defect Watch`) paired with vector status icons and dynamic threshold colors.

---

## 2. Grid Coordinates & Typography Specification
- **Logical Canvas:** `1280 × 720` px (`16:9`), rendered cleanly to **`2560 × 1440` px (2× Retina)** via headless Microsoft Edge (`--force-device-scale-factor=2`).
- **Left Navigation Rail:** `x = 0..142` (`142px`), active page highlighted with `#0284C7 → #2563EB` gradient + cyan glow (`pillGlow`).
- **Hero Header Band:** `x = 142..1280`, `y = 0..182`.
- **Content Grid:** `x = 156..1264` (`1108px` content width, `12px` column gutters).
- **Color Tokens:**
  - Deep Navy Primary: `#0F3460` / `#071226`
  - Cyan Accent: `#0EA5E9` / `#38BDF8`
  - Emerald Healthy: `#10B981` / `#34D399`
  - Amber Watch: `#F59E0B` / `#FBBF24`
  - Crimson Alert: `#EF4444` / `#DC2626`
- **Font Family:** `Segoe UI Bold`, `Segoe UI Semibold`, `Segoe UI` (consistent across SVG canvases, custom theme JSON, and native PBIR containers).

---

## 3. Complete Asset Inventory (`assets/`)

| Folder / File | Format & Size | Role in Dashboard |
|---|---|---|
| [`assets/backgrounds_png/bg_executive.png`](../assets/backgrounds_png/bg_executive.png) | PNG `2560×1440` | Overview page canvas background (`RegisteredResources`) |
| [`assets/backgrounds_png/bg_routes.png`](../assets/backgrounds_png/bg_routes.png) | PNG `2560×1440` | Routes & Carriers page canvas background |
| [`assets/backgrounds_png/bg_suppliers.png`](../assets/backgrounds_png/bg_suppliers.png) | PNG `2560×1440` | Suppliers & Orders page canvas background |
| [`assets/backgrounds_png/bg_about.png`](../assets/backgrounds_png/bg_about.png) | PNG `2560×1440` | About & Data Source page canvas background |
| [`assets/backgrounds_svg/`](../assets/backgrounds_svg/) | Editable `.svg` (`4` files) | Vector masters (`1280×720`) used to rasterize the 4 Retina page PNGs |
| [`assets/hero_and_textures/hero_logistics_full.jpg`](../assets/hero_and_textures/hero_logistics_full.jpg) | JPG | Full multimodal dusk freight backdrop (ship, aircraft, truck, cranes) |
| [`assets/hero_and_textures/hero_banner_crop_2276x364.jpg`](../assets/hero_and_textures/hero_banner_crop_2276x364.jpg) | JPG `2276×364` | Top-banner crop centered to preserve unobstructed aircraft/ship/truck composition |
| [`assets/hero_and_textures/sidebar_port_crop_284x176.jpg`](../assets/hero_and_textures/sidebar_port_crop_284x176.jpg) | JPG `284×176` | Bottom-left rail port vignette blended smoothly via vertical alpha mask |
| [`assets/maps/india_36states_choropleth.svg`](../assets/maps/india_36states_choropleth.svg) | SVG | Full 36-state/UT vector map shaded dynamically by `orders_raw.csv` region counts |
| [`assets/maps/india_sidebar_constellation.svg`](../assets/maps/india_sidebar_constellation.svg) | SVG | Dotted-constellation silhouette + 8 connected Indian freight hubs |
| [`assets/maps/svg_map_preview.png`](../assets/maps/svg_map_preview.png) | PNG | Proof render of live DAX `[India Region Map SVG]` in 5-Zone vs South-filtered states |
| [`assets/live_dashboard_preview.html`](../assets/live_dashboard_preview.html) | Interactive HTML | Standalone browser Control Tower powered by real cleaned CSV JSON & live dropdown slicers |
| [`assets/live_previews/`](../assets/live_previews/) | PNG `2560×1440` (`4` files) | Populated live-data snapshots (`live_overview_2024.png`, `live_overview_south_filtered.png`, `live_routes_2024.png`, `live_suppliers_2024.png`) |
| [`assets/theme/IndiaSupplyChainTheme.json`](../assets/theme/IndiaSupplyChainTheme.json) | JSON | Power BI Desktop custom theme palette & typography configuration |
