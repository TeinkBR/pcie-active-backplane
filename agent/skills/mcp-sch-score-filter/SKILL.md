---
name: mcp-sch-score-filter
description: >-
  Score and visual-QA only named hierarchical child schematics via absolute
  sch_file paths. Ignore flat archival mega-sch pollution. Deny brochure through
  connectivity/quality_gate; hier ERC on root only.
---

# MCP Schematic Score Filter

## Purpose

Prevent false FAIL/WARN loops when the flat archival mega-sheet or brochure pollutes aggregate MCP cosmetics. Always bind tools to the **named child** under edit.

## When to use

- Any `sch_cosmetic_score`, `sch_visual_qa`, cosmetic fixer, or `sch_render_*` call
- Reports that mention overall project score ~17 or archival WARN
- Brochure hero work (allow cosmetic/visual only — deny connectivity gates)

## Hard rules

1. **Absolute paths only** for `kicad_set_project` / `sch_file` arguments.
2. Score the **named child**, e.g.:
   - `.../sheets/10_power_entry.kicad_sch`
   - `.../sheets/20_pcie_interconnect.kicad_sch`
   - `.../sheets/25_refclk_hcsl.kicad_sch`
3. **Ignore** flat archival `pcie_active_backplane_x16.kicad_sch` for customer SoT gates.
4. **Hier ERC:** `run_erc` on `00_hierarchical_root` only for release intent (must be **0**).
5. **Brochure** (`brochure/50_product_brochure_A1.kicad_sch`):
   - Allow: cosmetic ≥80, `sch_visual_qa`, content-bbox export QA
   - **Deny** as brochure pass: `project_quality_gate*`, connectivity_gate, pcb_transfer, hier ERC on brochure
6. Fixers: require `connectivity_preserved=true` before `apply=true`.
7. If fixers absent in MCP profile: measure → sexpr place → re-score (do not invent SI PASS).

## Agent checklist

- [ ] Absolute child path set before score
- [ ] Archival WARN noted as out-of-scope, not sheet FAIL
- [ ] Brochure not run through connectivity/quality_gate
- [ ] Evidence lists per-child scores in `viz/reports/`

## Related

- `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md` — MCP loop
- `viz/reports/mcp_failure_analysis.md` — archival pollution background
- `pcie-backplane-schematic-drawing`, `pcie-backplane-brochure-drawing`
