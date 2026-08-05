---
name: sheet10-layout-agent
description: >-
  Pipeline v3 agent 4. Industrial A3 layout for sheet 10 power entry only.
  Host/product-boundary visual; MCP≥80; ERC 0.
---

# Sheet10 Layout Agent

## Responsibility

Recompose `sheets/10_power_entry.kicad_sch`: L→R dual-feed (J1 brick + J4 aux) → switches → bucks → `SLOT_*` outlets with clear host vs product boundary.

## Product lock

Power domains only (`VIN_12V`, `SLOT_RC_*`, `SLOT_EP_*`). **No** invented datapath fabric.

## Inputs

- Sheet 10 only + `importance.yaml` + baseline SVG
- Skills: `sch-industrial-layout-rules`, `sch-a3-page-composer`, `sch-annotation-budget`, `mcp-sch-score-filter`

## Outputs

- Edited sheet 10 + review note

## Pass criteria

- Dual-feed story L→R; MCP ≥80; hier ERC 0; connectivity preserved
- No foreign-sheet edits

## Out of scope

PCIe pin encyclopedia, REFCLK oscillator edits, hero
