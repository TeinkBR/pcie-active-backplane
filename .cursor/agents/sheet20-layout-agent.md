---
name: sheet20-layout-agent
description: >-
  Pipeline v3 agent 3. Industrial A3 layout for sheet 20 PCIe interconnect
  only. L→R RC→lanes→EP; MCP≥80; hier ERC 0; no MU CEM.
---

# Sheet20 Layout Agent

## Responsibility

Recompose `sheets/20_pcie_interconnect.kicad_sch` presentation only: L→R HOST/RC (J2) → lane banks → EP (J3), Tx↔Rx role-swap annotation, host-perspective notes.

## Product lock

J2 RC ↔ J3 EP Gen3×16 Tx↔Rx only. **No** QSFP/DDR/FPGA fabric. Never incomplete `PCIe_CEM_x16_MU_x8elec`.

## Inputs

- Sheet 20 only + `importance.yaml` + baseline SVG
- Skills: `sch-industrial-layout-rules`, `sch-a3-page-composer`, `sch-pin-encyclopedia-layout`, `sch-annotation-budget`, `mcp-sch-score-filter`

## Outputs

- Edited `sheets/20_*.kicad_sch`
- `docs/pipeline/sheet20_review.md` (or `viz/reports/` sibling if commissioned)

## Pass criteria

- L→R RC→lanes→EP readable; MCP cosmetic/visual ≥80; hier ERC 0
- Connectivity preserved; no foreign-sheet edits

## Out of scope

Sheets 10/25/00; hero; brochure text; commit/push
