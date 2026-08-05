# Industrial Loop 1 — Baseline (Investigate)

**Date:** 2026-08-05  
**Tree:** `matriq-pcie-active-backplane`  
**Phase:** Research + Investigate only — **no CAD sheet edits**  
**Sources:** `viz/svg/10_power_entry.svg`, `viz/svg/20_pcie_interconnect.svg`; audit gaps 1–3 ([presentation audit](9aa9faf7-433f-4226-b66d-a34d9133bc05))

## Method

Ink content bbox from Eeschema SVG after excluding:

- Full-page background rect (`#F5F4EF`)
- Worksheet / drawing-sheet strokes (`#840000`)

Paper = A3 ≈ **419.99 × 297.00 mm**. Fill % = ink_bbox area / paper area. Target ≥**55%** (or documented waive).

4×3 heatmap = share of kept element centroids in drawable frame (≈12 mm margin), title-block region (x≥290, y≥245) excluded from samples.

## Measurements

| Sheet | SVG | Ink bbox (mm) | Size (mm) | Fill vs paper | vs ≥55% | TL 2×2 share | Right half | Bottom row | Cells ≥2% |
|-------|-----|---------------|-----------|---------------|---------|--------------|------------|------------|-----------|
| **10** Power | `10_power_entry.svg` | [0.00, 0.00]–[299.38, 167.98] | 299×168 | **40.3%** | **FAIL** | **91.8%** | 8.3% | 0.0% | 5/12 |
| **20** Interconnect | `20_pcie_interconnect.svg` | [10.63, 6.35]–[262.39, 221.62] | 252×215 | **43.4%** | **FAIL** | **98.7%** | 0.0% | 1.3% | 4/12 |

### Heatmaps (row top→bottom, cols L→R, % of samples)

**Sheet 10**

| | C0 | C1 | C2 | C3 |
|--|----|----|----|-----|
| R0 | 31.6 | 18.8 | 8.3 | 0.0 |
| R1 | 35.4 | 6.0 | 0.0 | 0.0 |
| R2 | 0.0 | 0.0 | 0.0 | 0.0 |

**Sheet 20**

| | C0 | C1 | C2 | C3 |
|--|----|----|----|-----|
| R0 | 32.0 | 33.0 | 0.0 | 0.0 |
| R1 | 24.2 | 9.5 | 0.0 | 0.0 |
| R2 | 1.3 | 0.0 | 0.0 | 0.0 |

### Annotation / stroke signal (sheet 20)

High counts of loud red strokes (`#A90000` ~6.2k, `#A01414` ~0.9k, `#B40000` ~0.8k) alongside pin/wire ink — consistent with audit gap 3 (prose/warning louder than geometry).

Phase-3 MCP floor still **PASS** (sheet 10 cosmetic 97 / sheet 20 100) — composition debt is **page fill**, not gate score.

## Fix queue (audit gaps 1–3)

### Gap 1 — Sheet 20 corner-pack (priority 1)

| Item | Detail |
|------|--------|
| Symptom | Pin encyclopedia + J2/J3 crammed top-left; right half **0%** samples; fill **43.4%** |
| Owner | Sheet20 composer (`sch-page-composer` + `sch-a3-page-composer` + `sch-pin-encyclopedia-layout`) |
| Exit | Ink fill ≥55%; TL 2×2 share <70%; right-half samples ≥15%; ≤3 loud notes; cosmetic≥80; `sch_visual_qa`; hier ERC 0 |

### Gap 2 — Sheet 10 sparse A3 (priority 2)

| Item | Detail |
|------|--------|
| Symptom | Dual-feed in top-left; fill **40.3%**; bottom row empty; domains/notes float |
| Owner | Sheet10 densifier (`sch-a3-page-composer` + `sch-annotation-budget`) |
| Exit | Ink fill ≥55%; right-half samples ≥20%; occupied cells ≥8/12; ≤2 story blocks; domains coupled to outlets; same MCP/ERC gates |

### Gap 3 — Annotation hierarchy (priority 1–2, both sheets)

| Item | Detail |
|------|--------|
| Symptom | Loud red/blue notes compete with circuit; sheet 20 commission warning especially |
| Owner | Both execute agents via `sch-annotation-budget` |
| Exit | Sheet 10 ≤2 story blocks; sheet 20 ≤3 loud notes; geometry visually primary |

## Recommended move targets (for Execute agents)

### Sheet20 composer

| Block | From (approx, mm) | Toward |
|-------|-------------------|--------|
| J2 (RC) seat | Upper-left cluster (~x 10–130) | Left-mid anchor; keep A/B rows readable |
| J3 (EP) seat | Same cluster / adjacent | Mid-right (~x 220–380), still above title block (y < 240) |
| Lane banks 0–15 | Stacked in TL | Four bank columns/bands spanning **C1–C3**; headers at bank tops |
| Sideband REFCLK/PERST/PWR | Crowded with HS | Dedicated band bottom-mid (**R2**, x 80–280) — not title chrome |
| Loud red warning | Dominant near encyclopedia | Quiet single note; total loud ≤3 (Tx↔Rx counts as 1) |
| Empty zones to fill | C2–C3 all rows; R2 | Primary rebalance real estate |

**Do not:** MU CEM swap; connectivity churn; leave TL 2×2 ≥85% samples.

### Sheet10 densifier

| Block | From (approx, mm) | Toward |
|-------|-------------------|--------|
| J1 brick + J4 aux entry | Far left / TL | Keep left entry; stretch stages L→R |
| OR / protect / rails | Mid of current cluster (~x 100–200) | Push into **C2** (x ~210–310) |
| PG / PERST / slot outlets | Crowded left-mid | **C2–C3** upper-mid; couple domain labels to each outlet |
| Floating domain list | Top-right prose | Attach to rails; delete duplicate story banners |
| Story blocks | Possibly >2 | Collapse to ≤2 |
| Empty zones to fill | R2 entire; C3 | Use mid/right A3; avoid title block |

**Do not:** Force USB-PD/multi-OR triad; leave fill <55% without waive.

## Skills / constraints landed (Research)

| Artifact | Path |
|----------|------|
| Skills | `agent/skills/sch-a3-page-composer/`, `sch-pin-encyclopedia-layout/`, `sch-annotation-budget/`, `mcp-sch-score-filter/` |
| Agent | `agent/agents/sch-page-composer.md` |
| Constraints | `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md` — A3 fill ≥55%, annotation budgets |
| Mirrors | `.cursor/` + `matriq-pcie-rc-ep/.cursor/` |

## Next (Loop 1 Execute — not this phase)

Parallel Sheet20 composer + Sheet10 densifier with MCP visual excellence; then Fix/self-correct → `industrial_loop1_closeout.md`.
