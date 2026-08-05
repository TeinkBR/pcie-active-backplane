# Sheet 25 review — sideband-agent (Pipeline v3 agent 5)

**Sheet:** `hardware/pcie_active_backplane_x16/sheets/25_refclk_hcsl.kicad_sch`  
**Date:** 2026-08-05  
**Role:** Infrastructure layer — **CLOCK** (primary), with POWER / RESET / SIDEBAND relation notes

## Pass criteria

| Gate | Result |
|------|--------|
| MCP `sch_cosmetic_score` (sheet 25 only) | **100** (PASS) — ignore archival mega-sheet aggregate ~17 |
| MCP `sch_visual_qa` (sheet 25 only) | **PASS** (0 findings) |
| Hier ERC (`00_hierarchical_root`) | **0** violations |
| No PCIe interconnect / sheet 20 pin edits | **Held** (this agent owned sheet 25 only) |
| No QSFP / DDR / FPGA invention | **Held** |

## Baseline → after

| Metric | Before | After |
|--------|--------|-------|
| Paper | A4 | **A3** |
| Cosmetic (child) | 57 (overlaps + density) | **100** |
| Visual QA | WARN (Y1↔PWR_FLAG / text overlaps) | **PASS** |

## Layout story

1. **CLOCK (primary):** Dashed domain around Y1 SiT9365-100M-HCSL, R22 OE pull-up, C20 decap, R20/R21 0R series → `PCIE_REFCLK_P/N`.
2. **POWER (quiet note):** Y1 VDD = `SLOT_RC_3V3` from sheet 10; C20 at oscillator — no sheet 10 edits.
3. **RESET (quiet note):** PERST# RC↔EP sideband pointed to sheet 20 — not driven here; no sheet 20 pin edits.
4. **SIDEBAND (quiet note):** REFCLK labels land on sheet 20 CEM; common-clock fabric with PERST#.

Composition: left chrome (INFRASTRUCTURE · CLOCK), center CLOCK circuit, right **INFRASTRUCTURE RELATIONS** panel. Annotation budget: one loud banner + quiet italic relation notes (no PHASE6 residue).

## Connectivity

Presentation moves only. Preserved nets/refs: Y1, C20, R20/R21/R22, `SLOT_RC_3V3`, `PCIE_REFCLK_P`, `PCIE_REFCLK_N`, PWR_FLAG/GND. Copper Rule-2 unchanged.

## Importance alignment

- Focus P2 `y1_hcsl_100m` + P3 `refclk_coupling` (importance.yaml `sideband_agent`).
- PERST documented as cross-sheet pointer only (owned by sheet 20).

## Out of scope (unchanged)

Sheets 10/20 layout, hero/brochure, SI lab / `project_quality_gate`, commit/push.
