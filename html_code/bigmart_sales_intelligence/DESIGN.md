---
name: BigMart Sales Intelligence
colors:
  surface: '#faf8ff'
  surface-dim: '#d2d9f4'
  surface-bright: '#faf8ff'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f2f3ff'
  surface-container: '#eaedff'
  surface-container-high: '#e2e7ff'
  surface-container-highest: '#dae2fd'
  on-surface: '#131b2e'
  on-surface-variant: '#464555'
  inverse-surface: '#283044'
  inverse-on-surface: '#eef0ff'
  outline: '#777587'
  outline-variant: '#c7c4d8'
  surface-tint: '#4d44e3'
  primary: '#3525cd'
  on-primary: '#ffffff'
  primary-container: '#4f46e5'
  on-primary-container: '#dad7ff'
  inverse-primary: '#c3c0ff'
  secondary: '#006c49'
  on-secondary: '#ffffff'
  secondary-container: '#6cf8bb'
  on-secondary-container: '#00714d'
  tertiary: '#95002b'
  on-tertiary: '#ffffff'
  tertiary-container: '#bf0f3c'
  on-tertiary-container: '#ffd0d2'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#e2dfff'
  primary-fixed-dim: '#c3c0ff'
  on-primary-fixed: '#0f0069'
  on-primary-fixed-variant: '#3323cc'
  secondary-fixed: '#6ffbbe'
  secondary-fixed-dim: '#4edea3'
  on-secondary-fixed: '#002113'
  on-secondary-fixed-variant: '#005236'
  tertiary-fixed: '#ffdadb'
  tertiary-fixed-dim: '#ffb2b7'
  on-tertiary-fixed: '#40000d'
  on-tertiary-fixed-variant: '#92002a'
  background: '#faf8ff'
  on-background: '#131b2e'
  surface-variant: '#dae2fd'
typography:
  headline-xl:
    fontFamily: Plus Jakarta Sans
    fontSize: 36px
    fontWeight: '700'
    lineHeight: 44px
    letterSpacing: -0.025em
  headline-xl-mobile:
    fontFamily: Plus Jakarta Sans
    fontSize: 28px
    fontWeight: '700'
    lineHeight: 36px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
    letterSpacing: -0.02em
  headline-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 20px
    fontWeight: '600'
    lineHeight: 28px
    letterSpacing: -0.015em
  headline-sm:
    fontFamily: Plus Jakarta Sans
    fontSize: 16px
    fontWeight: '600'
    lineHeight: 24px
    letterSpacing: -0.01em
  body-lg:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
    letterSpacing: -0.011em
  body-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
    letterSpacing: -0.006em
  body-sm:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '400'
    lineHeight: 16px
    letterSpacing: 0em
  label-md:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '500'
    lineHeight: 18px
    letterSpacing: 0.01em
  label-sm:
    fontFamily: Inter
    fontSize: 11px
    fontWeight: '600'
    lineHeight: 14px
    letterSpacing: 0.04em
  metric-display:
    fontFamily: Inter
    fontSize: 32px
    fontWeight: '600'
    lineHeight: 38px
    letterSpacing: -0.03em
  code-tabular:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '500'
    lineHeight: 18px
    letterSpacing: 0em
rounded:
  sm: 0.125rem
  DEFAULT: 0.25rem
  md: 0.375rem
  lg: 0.5rem
  xl: 0.75rem
  full: 9999px
spacing:
  gutter: 1rem
  gutter-lg: 1.5rem
  margin: 1.5rem
  margin-lg: 2rem
  space-xs: 0.25rem
  space-sm: 0.5rem
  space-md: 0.75rem
  space-lg: 1.25rem
  space-xl: 2rem
---

## Brand & Style

This design system embodies the rigor, precision, and clarity of a modern predictive modeling workbench. Designed specifically for retail data science teams, commercial planners, and pricing analysts, the interface establishes an atmosphere of controlled authority and diagnostic transparency.

The visual style merges modern technical fintech with the utilitarian ergonomics of professional data science workbenches:
- **Clean Analytical Minimalism:** Uncompromising structural discipline where every pixel, border, and whitespace delta serves legibility and rapid hypothesis evaluation.
- **High-Density Information Architecture:** Balanced spatial hierarchy that houses complex multi-variate regressions, feature importance charts, and model residuals without visual clutter.
- **Chromatically Semantic Diagnostics:** Reserved, surgical use of color. Chromatic accents are reserved strictly for predictive signals, confidence bounds, directional deltas, and state alterations against an immaculate slate foundation.
- **Instrument Precision:** Crisp borders, mathematical alignment, and dedicated micro-interactions designed to give operators instant feedback on parameter tuning and batch estimations.

## Colors

The palette is engineered for prolonged analytical sessions, prioritizing contrast ratios, structural separation, and unambiguous semantic meaning.

### Core Roles
- **Primary (`#4F46E5` / Accent `#6366F1`):** Represents high-confidence ML projections, active filter states, primary triggers, and active crosshair axes in charts.
- **Secondary (`#10B981`):** Indicates positive revenue contributions, uplift predictions, over-performing sales volume, and model validation passes.
- **Tertiary (`#F43F5E` / Warning `#F59E0B`):** Flags negative feature weights, stockout risks, model drift alerts, and negative sales deltas.
- **Neutral (`#0F172A`):** Anchors high-contrast typography, deep slate table headers, active icons, and primary structural labels.

### Canvas & Surface Architecture
- **Base Canvas (`#F8FAFC`):** Low-strain, cool neutral backdrop separating dashboard containers from background margins.
- **Surface Elevation 0 (`#FFFFFF`):** Base layer for predictive cards, data grids, toolbars, and inspection panels.
- **Surface Elevation 1 (`#F1F5F9`):** Sub-containers, nested metrics blocks, code/formula viewports, and table row zebra-striping.
- **Border Neutral (`#E2E8F0`):** Hairline precision borders defining modules, card enclosures, and tabular cell grids.
- **Text Secondary (`#475569`) & Tertiary (`#94A3B8`):** Applied to metadata, parameter units, secondary statistical metrics, and disabled triggers.

## Typography

The typography couples the structural clarity of Plus Jakarta Sans for titles and section hierarchies with the neutral legibility of Inter for telemetry and data display.

### Tabular Numbers & Data Layouts
- All numerical outputs, metrics, KPI displays, regression weights, and coordinate axes must enforce `font-feature-settings: "tnum" 1, "cv05" 1`. This prevents layout shifts when values stream or update interactively.
- `label-sm` utilizes an uppercase transformation with positive letter-spacing (`0.04em`) exclusively for table headings, parameter groupings, and badge tags.
- Primary card numbers leverage `metric-display` to preserve immediate visual hierarchy across dense dashboard grids.

## Layout & Spacing

The layout model is governed by an 8pt base grid with a 4pt sub-grid for dense micro-components, controls, and data tables.

### Grid Architecture
- **Desktop (1440px+):** 12-column fluid grid, `margin-lg` (2rem), `gutter-lg` (1.5rem). Optimized for simultaneous rendering of an interactive parameter sidebar (3 columns) and a multi-chart diagnostic mainstage (9 columns).
- **Tablet (768px - 1439px):** 8-column layout, `margin` (1.5rem), `gutter` (1rem). Parameter controls collapse into a modular horizontal filter drawer or top accordion.
- **Mobile (< 768px):** 4-column layout, `margin` (1rem), `gutter` (0.75rem). KPI cards stack to a 2x2 grid or single column; charting views provide focused scrollable viewports.

### Spacing Principles
- Density takes precedence over excessive vertical margins. Group related analytical tokens with `space-xs` (4px) and `space-sm` (8px).
- Internal card padding is standardized to `space-lg` (20px), tapering to `space-md` (12px) in high-density data tables.

## Elevation & Depth

To maintain a professional, analytical aesthetic, depth is established through micro-borders and subtle tonal layering rather than dramatic, heavy drop shadows.

### Elevation Hierarchy
- **Level 0 (Base Canvas):** `#F8FAFC` flat surface. No elevation.
- **Level 1 (Card & Module Layer):** `#FFFFFF` background with a crisp border of `1px solid #E2E8F0` and an ultra-subtle ambient shadow: `0 1px 3px 0 rgba(15, 23, 42, 0.04), 0 1px 2px -1px rgba(15, 23, 42, 0.02)`.
- **Level 2 (Active / Hover / Inspect State):** Cards under active multi-variate selection or cursor focus transition to `0 4px 6px -1px rgba(15, 23, 42, 0.06), 0 2px 4px -2px rgba(15, 23, 42, 0.04)` with a border tint of `#CBD5E1`.
- **Level 3 (Floating Overlays & Tooltips):** Analytical hover crosshairs, scatterplot detail tooltips, and floating popovers use `#0F172A` with inverted high-contrast text (`#F8FAFC`) and depth shadow: `0 10px 15px -3px rgba(15, 23, 42, 0.1), 0 4px 6px -4px rgba(15, 23, 42, 0.05)`.
- **Level 4 (Modals & Parameter Configuration Shelves):** Deep ambient spread `0 20px 25px -5px rgba(15, 23, 42, 0.12), 0 8px 10px -6px rgba(15, 23, 42, 0.08)` coupled with a backdrop tint of `rgba(15, 23, 42, 0.45)`.

## Shapes

The design system employs a soft corner geometry (`roundedness: 1`), projecting engineered stability and modern restraint without feeling bulbous or casual.

### Corner Radii Guidelines
- **Base Components (`0.25rem` / 4px):** Form fields, interactive inputs, stat pills, table badges, segmented toggle buttons, and tooltip nodes.
- **Containers & Cards (`0.5rem` / 8px):** Primary dashboard cards, chart viewports, parameter side panels, and modal containers.
- **Nested Inner Containers (`0.375rem` / 6px):** Metric sub-panels situated inside parent cards to preserve concentric geometric spacing.
- **Strictly Circular (Full Radius):** User avatars, progress rings, and chart point anchors only. Pill buttons are disallowed in favor of grounded, functional rectangles.

## Components

### Buttons
- **Primary:** Solid `#4F46E5`, foreground `#FFFFFF`, height 36px, horizontal padding 14px, `font-weight: 500`. Hover: `#4338CA`. Active: `#3730A3`. Focus ring: 2px offset with `#6366F1`.
- **Secondary / Outline:** Background `#FFFFFF`, border `1px solid #E2E8F0`, foreground `#0F172A`. Hover: `#F8FAFC` background with border `#CBD5E1`.
- **Subtle / Ghost:** Background transparent, foreground `#475569`. Hover: background `#F1F5F9`, foreground `#0F172A`.

### Interactive Data Inputs & Sliders
- **Inputs & Dropdowns:** Height 36px, background `#FFFFFF`, border `1px solid #CBD5E1`, border-radius 4px, text `#0F172A`, placeholder `#94A3B8`. Focus state shifts border to `#4F46E5` with `0 0 0 1px #4F46E5`.
- **Range & Parameter Sliders:** Track height 4px in `#E2E8F0` with dynamic fill in `#4F46E5`. Thumb is 16px diameter `#FFFFFF` with a 2px solid `#4F46E5` rim and elevation level 1. Tabular readout directly adjacent to track.

### Stat Pills & Badges
- **Positive Metric Pill:** Background `#ECFDF5`, text `#065F46`, border `1px solid #A7F3D0`. Includes directional micro-indicator (`▲ +12.4%`).
- **Negative / Risk Pill:** Background `#FFF1F2`, text `#9F1239`, border `1px solid #FECDD3`. Includes directional micro-indicator (`▼ -4.2%`).
- **Neutral Model Metadata Badge:** Background `#F1F5F9`, text `#334155`, border `1px solid #E2E8F0`. Tabular monospaced font treatment for iterations and seed counts.

### Cards & Analytical Modules
- Construct cards with a clean `#FFFFFF` fill, 8px radius, and `1px solid #E2E8F0`.
- Card headers strictly measure 48px height with bottom hairline border `#F1F5F9`, featuring title on left and contextual actions (timeframe toggle, export CSV icon) on right.
- Metric cards position the label (`label-sm`, uppercase) directly above the large value (`metric-display`, tabular) with the comparison stat pill pinned bottom-right.

### Data Tables & Lists
- Table headers: Height 36px, background `#F8FAFC`, uppercase `label-sm`, text `#64748B`, bottom border `1px solid #E2E8F0`.
- Table rows: Height 44px, alternating hover fill `#F8FAFC`, transition 100ms. Cell borders: bottom only, `1px solid #F1F5F9`. Numerical columns must right-align with matching right-aligned headers.

### High-Fidelity Statistical Charting
- **Grid Lines:** Render horizontal and vertical guides in `#F1F5F9` at 1px stroke.
- **Projection Series:** Smooth spline or bar fills using `#4F46E5`. Confidence interval bands rendered with `rgba(79, 70, 229, 0.08)` fill and dashed `#818CF8` bounding borders.
- **Residual & Waterfall Charts:** Positive attribution features colored `#10B981`; negative drag coefficients colored `#F43F5E`.
- **Chart Tooltip:** Slate container (`#0F172A`), white text, tabular numerical formatting with 4px color swatch identifying the active series.