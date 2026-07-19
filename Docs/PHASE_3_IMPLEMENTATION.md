# Phase 3 Implementation Plan – Visual UI Redesign & Dashboard Customization

This document outlines the detailed layout, spacing, typography, card hierarchy, color palette, animations, and visual structure to implement a premium, enterprise-grade data validation dashboard.

---

## 1. Design System & Aesthetics (Premium Visual Language)

Our design system draws inspiration from Vercel, Apple, Linear, and Vercel AI layouts:

- **Color Palette**:
  - Background: Obsidian Black (`#080c10` / `#0b0f19`).
  - Containers: Deep Charcoal Glassmorphism (`rgba(22, 28, 45, 0.65)` with fine border `1px solid rgba(255, 255, 255, 0.08)`).
  - Highlights: Purple + Blue gradient accents (`#7c4dff` to `#00b0ff`).
  - Text: Standard Off-White (`#f3f4f6`) and muted grey (`#9ca3af`).
- **Spacing & Padding**: Large, comfortable gutters and padding (e.g. `24px` to `32px`) to give the content room to breathe.
- **Card Hierarchy**: High-contrast, floating cards with rounded corners (`18px` to `24px`) and soft box-shadows.
- **Typography**: Google Fonts Inter and Outfit, styled dynamically.
- **Interactions**: Smooth hover transitions, glowing button outlines, and fluid visual animations.

---

## 2. Page Structure & Components

### Sticky Navigation Header (Navbar)
- A sticky top horizontal header that displays:
  - **Logo**: `DataCLEAN` (large glowing brand text).
  - **Menu Links (Anchor Navigation)**: `Home`, `Profiling`, `Logs`, `Results`, `Reports`.
- The navbar coordinates section transitions. Clicking these options scrolls the page directly to the target container or changes active tabs dynamically.

### Premium Hero Ingestion Area (Inactive State)
- **Top Badge**: `ENTERPRISE DATA VALIDATION ENGINE`.
- **Title**: Large bold title: `"Intelligent Data Cleaning Pipeline"`.
- **Subtitle**: *"Automatically detect, validate, clean and export enterprise datasets."*
- **Drop Target**: Large rounded card with a glowing dashed border (`2px dashed rgba(124, 77, 255, 0.3)`) and action text: `[ Upload Excel Workbook ]`.

### Double-Column Workspace Layout (Active State)
When a sheet is loaded, display:
- **Left Column (Cleaning Controls)**:
  - Set of checkboxes for cleaning rules.
  - Apply button styled with a glowing violet-to-blue gradient transition.
- **Right Column (Cleaned Preview)**:
  - Ingested metrics card (rows count, column count, schema type).
  - Cleaned table preview showing 10 rows per page with custom styling.

### Navigation Sections (Scrolling Targets)
1. **Home**: KPI cards (quality progression, resolved counts) and dynamic charts.
2. **Profiling**: Metric comparison graphs (null value before vs after charts).
3. **Logs**: Categorized tabular audit records with column search options.
4. **Results**: Final cleaned tabular spreadsheet preview.
5. **Reports**: Styled printable HTML templates and PDF/MD summary downloads.

---

## 3. Checklist of In-Scope Tasks

1. **CSS Stylesheet Overhaul**:
   - Write custom global CSS stylesheet mapping fonts, background frames, borders, cards, hover animations, and buttons.
2. **Top Sticky Navbar Implementations**:
   - Write custom navigation columns. Use Streamlit state management to coordinate navbar transitions.
3. **Redesigned Hero Upload Center**:
   - Style a dashed upload area matching the "[ Upload Excel Workbook ]" action card.
4. **Scrolling Anchors & Tabs**:
   - Layout the main app into clear panels: Dashboard, Profiling, Issue Log, Results, and Reports.
