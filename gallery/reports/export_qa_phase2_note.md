# Export QA Phase 2 — hardened content-bbox gate

## What changed

- Rule: `agent/rules/schematic-export-qa.mdc` (+ `.cursor/rules/` and monorepo `matriq-pcie-rc-ep/.cursor/rules/`)
- Gate: `viz/reports/run_export_qa.py` → writes `viz/reports/export_qa.txt`
- Checks: SVG **union content-bbox** vs paper inset **5 mm**, PDF **MediaBox** vs sheet `(paper …)`, brand-ban, non-empty
- Explicitly **does not** treat SVG `viewBox` ≈ paper as sufficient (that false-PASS’d prior publishes)

## Current assets (pre–Phase 1 CAD / pre–Phase 3 regen)

`python3 viz/reports/run_export_qa.py` → **EXPORT_QA FAIL (5)** — expected until CAD ink is moved in-bounds and viz is regenerated:

| Sheet | Content-bbox overflow (known clip) |
|-------|--------------------------------------|
| `00_hierarchical_root` | L≈44 mm, B≈56 mm (rev text past A4) |
| `10_power_entry` | L≈29 mm (stroked title-block) |
| `20_pcie_interconnect` | L≈23 mm |
| `25_refclk_hcsl` | L≈91 mm |
| `30_debug_testpoints` | L≈9 mm |

Per-sheet `viz/pdf/` MediaBox currently matches CAD paper (A3 for 10/20, A4 elsewhere). Multipage `customer_sheets.pdf` / `hierarchical_full.pdf` emit **WARN** (6×A4 while design has A3 sheets) — Phase 3 rebuild/rename.

## MCP design-review gates exercised (Phase 2)

Absolute paths via `kicad_set_project` on  
`…/hardware/pcie_active_backplane_x16` with customer `sch_file` + in-tree `out/`.

| Gate | Result |
|------|--------|
| `run_erc` (hier root) | **PASS** — 0 violations (`out/erc_report.json`) |
| `sch_visual_qa` on `00_hierarchical_root` | **PASS** (named customer root) |
| `sch_visual_qa` on `10_power_entry` | **PASS** (named child) |
| `sch_visual_qa` on `20_pcie_interconnect` | **PASS** (named child) |
| Archival flat `pcie_active_backplane_x16.kicad_sch` | WARN noise — **ignore** (not customer SoT) |

## Complements `/kicad-mcp-pro/design_review_loop` + `visual_excellence_loop`

| Layer | Catches | Artifact |
|-------|---------|----------|
| MCP loops | Overlaps, off-sheet S-expr geometry, cosmetic score, hier ERC | `sch_visual_qa`, `sch_cosmetic_score`, `run_erc`, `pcb_visual_qa` |
| Export QA | Exported **ink** clipping past paper (stroked paths viewBox misses); wrong plot paper | `export_qa.txt` |

Sheet 10/20 can be `sch_visual_qa` PASS while SVG ink still fails content-bbox — both gates are required before publish. Phase 3: regen viz → re-run this gate until **EXPORT_QA PASS**.
