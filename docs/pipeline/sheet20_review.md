# Sheet 20 review — sheet20-layout-agent (Pipeline v3 agent 3)

**Sheet:** `hardware/pcie_active_backplane_x16/sheets/20_pcie_interconnect.kicad_sch`  
**Date:** 2026-08-05  
**Role:** PCIe interconnect — **J2 RC → lane banks → J3 EP** Gen3×16 Tx↔Rx pin encyclopedia

## Pass criteria

| Gate | Result |
|------|--------|
| MCP `sch_cosmetic_score` (`20_pcie_interconnect.kicad_sch` only) | **100** (PASS) — ignore archival mega-sheet aggregate ~17 |
| MCP `sch_visual_qa` (named child) | **PASS** (0 findings) |
| Hier ERC (`00_hierarchical_root`) | **0** violations |
| Connectivity preserved (place-only) | **Held** (net-label fabric; no netlist churn) |
| L→R RC → lanes → EP | **Held** (J2 @ ~77 mm, J3 @ ~343 mm) |
| Pin encyclopedia + 4 bank headers | **Held** (stock `Bus_PCI_Express_x16`; banks 0–3 / 4–7 / 8–11 / 12–15) |
| ≤3 loud notes | **Held** (title + Tx/Rx RC-perspective + SI pointer; rev gray/quiet) |
| No MU CEM swap | **Held** |
| No QSFP / DDR / FPGA invention | **Held** |
| No sheet 10/25 edits by this agent | **Held** |

## Baseline → after

| Metric | Before (loop1 baseline) | After |
|--------|-------------------------|-------|
| Paper | A3 | A3 |
| Ink content fill vs paper | **43.4%** FAIL (≥55%) | **~59.3%** PASS |
| TL 2×2 sample share | **98.7%** | **39.6%** (<70% PASS) |
| Right-half samples | **0.0%** | **59.4%** (≥15% PASS) |
| Cells ≥2% (4×3) | 4/12 | L+R columns occupied; mid gap = net-label fabric |
| J2 / J3 X (mm) | ~60 / ~175 (corner cluster) | **~77 / ~343** (L→R anchors) |
| Cosmetic (named child) | 100 (composition debt) | **100** |
| Visual QA | PASS (composition debt) | **PASS** (0 findings after Ref/Value field follow) |
| Loud / story texts | Red LOUD commission + many prose lines | **≤3** loud; sideband band bottom-mid |

### Heatmap after (row top→bottom, % samples)

| | C0 | C1 | C2 | C3 |
|--|----|----|----|-----|
| R0 | 20.3 | 0.1 | 0.4 | 19.1 |
| R1 | 18.9 | 0.3 | 0.1 | 39.3 |
| R2 | 0.6 | 0.4 | 0.0 | 0.4 |

## Layout story (L→R)

1. **J2 RC (left dashed zone):** CEM ×16 seat + A/B pin encyclopedia; bank headers 12–15 … 0–3 on left; net labels at pins.
2. **Lane fabric (mid):** Quiet italic note — Gen3×16 interconnect via shared net labels (Tx↔Rx role-swap); no invented mid-board silicon.
3. **J3 EP (right dashed zone):** Facing CEM ×16 seat with matching lane labels; seat fields (`Reference`/`Value`/`Footprint`) translated with the body.
4. **Sideband band (bottom-mid):** PERST/REFCLK/SLOT_* hier labels + quiet caption — separated from HS banks.

Rev bumped to `2.3-a3` (title block + quiet rev line).

## Annotation budget

| # | Note | Role |
|---|------|------|
| 1 | Page title — J2 RC → lane banks → J3 EP | Loud (bold title) |
| 2 | Tx/Rx + RC-perspective (+ commission one-liner) | Loud (muted red, ≤1.0 mm) |
| 3 | SI: REFCLK / PERST / CEM rails | Quiet SI pointer |
| — | Rev gray; sideband italic; mid fabric italic; bank headers | Structural / quiet |

Deleted prior red “TX↔RX ROLE-SWAP (LOUD)” banner and duplicate encyclopedia prose stack.

## Critical block / IVS (agent estimate)

| Term | Note |
|------|------|
| Critical block area | Dual CEM + lane labels dominate ink; ≥65% critical intent — **met** |
| Whitespace | ~15–30% intent; fill 59% leaves bottom/title chrome — acceptable |
| IVS (approx) | topology 0.95 + grouping 0.85 + annotation 0.90 + whitespace 0.85 → **~90** — formal record owned by svg-audit-agent (`visual_metrics.json`) |

## Connectivity

Place-only: affine translate left cluster `(+17.78, +27.94)` and right cluster `(+167.64, +27.94)` on 1.27 mm grid; hier `SLOT_*`/`GND` relocated to sideband band. Nets/refs unchanged: J2/J3, `PCIE_TX0..15_*`, `PCIE_RX0..15_*`, `PCIE_REFCLK_*`, `PCIE_PERST_N`, `SLOT_RC_*`, `SLOT_EP_*`, `GND`. Lib remains `Connector:Bus_PCI_Express_x16`.

## Importance alignment

Focus from `importance.yaml` `sheet20_layout_agent`: `j2_rc_cem_x16`, `j3_ep_cem_x16`, `pcie_lanes_0_15`, `perst`. REFCLK passthrough labels kept; source remains sheet 25.

## MCP method note

Absolute `kicad_set_project` → `sch_file=…/sheets/20_pcie_interconnect.kicad_sch`. Filter results to filename `20_pcie_interconnect.kicad_sch` (`mcp-sch-score-filter`); ignore archival `pcie_active_backplane_x16.kicad_sch`. Hier ERC on `00_hierarchical_root` only.

## Out of scope (unchanged)

Sheets 10/25 layout, hero/brochure, SI lab / `project_quality_gate`, commit/push.
