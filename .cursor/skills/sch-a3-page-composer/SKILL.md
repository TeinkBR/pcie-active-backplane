---
name: sch-a3-page-composer
description: >-
  Fill and rebalance hierarchical A3 schematic pages (sheets 10/20) without
  connectivity churn: ink-bbox ≥55% or documented waive, spread corner-packed
  blocks across the frame, keep ≥5 mm margins, preserve hier ERC 0.
---

# A3 Page Composer (hierarchical SoT)

## Purpose

Turn gate-PASS but **sparse / corner-packed** A3 sheets into industrial page composition. Prefer **fill + rebalance** over shrinking paper. Do **not** change netlist topology unless commissioned.

## When to use

- Sheet 20 interconnect encyclopedia sits in one corner while most of A3 is empty
- Sheet 10 dual-feed story occupies only top-left; mid/right unused
- Export/SVG ink-bbox fill vs paper **< 55%** (see Investigate baseline)
- Agent `sch-page-composer` owns this loop

## Hard rules

1. **Paper:** keep A3 for sheets 10/20 unless explicitly commissioned otherwise.
2. **Fill target:** content **ink bbox** (exclude worksheet border + full-page background + title-block chrome) covers **≥55%** of paper area, **or** write a dated waive in `viz/reports/` with measured %.
3. **Margins:** ≥5 mm from drawing frame; no off-frame labels.
4. **Connectivity:** presentation moves only (`connectivity_preserved=true` fixers / sexpr place-only). Hier ERC on `00_hierarchical_root` must stay **0**.
5. **Brand ban / MU CEM:** unchanged — no incomplete `PCIe_CEM_x16_MU_x8elec`.
6. **Title block:** leave in KiCad default corner; do not stretch content into title chrome.

## Composition playbook

### Sheet 20 (interconnect)

1. Treat J2 (RC) and J3 (EP) as **page anchors** — spread seats horizontally/vertically so banks use mid and right columns.
2. Keep pin encyclopedia readable: bank pitch + label-at-pin (`sch-pin-encyclopedia-layout`).
3. Quiet commission / warning text (`sch-annotation-budget`: ≤3 loud notes).
4. Sideband (REFCLK/PERST/power) as a distinct band, not stacked on lane banks.
5. Re-measure SVG ink bbox + 4×3 heatmap; reject if top-left 2×2 still holds ≥85% of samples.

### Sheet 10 (power)

1. Keep L→R dual-feed story; **extend** stages into mid/right A3.
2. Couple domain labels to outlets (not a floating top-right list).
3. ≤2 story blocks (`sch-annotation-budget`).
4. Target occupied cells in heatmap ≥8/12 at ≥2% sample share.

## Measure (Investigate / Fix)

From `viz/svg/10_*.svg` / `20_*.svg`:

| Metric | Pass |
|--------|------|
| Paper | ~420×297 mm A3 |
| Ink bbox fill vs paper | ≥55% (or waive) |
| Top-left 2×2 sample share (4×3 grid) | <70% after rebalance |
| Right-half sample share | Sheet 20 ≥15%; sheet 10 ≥20% |

## MCP loop

1. Absolute child path via `mcp-sch-score-filter`.
2. Place/rebalance → `sch_cosmetic_score` ≥80 (stretch 85) → `sch_visual_qa` → hier ERC 0 → export QA.
3. If cosmetic fixers absent: sexpr place + re-score after MCP measure.

## Related

- `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md` — A3 fill + annotation budget
- `sch-pin-encyclopedia-layout`, `sch-annotation-budget`, `mcp-sch-score-filter`
- Agent: `sch-page-composer`
- Parent skill: `pcie-backplane-schematic-drawing`
