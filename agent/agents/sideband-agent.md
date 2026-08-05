---
name: sideband-agent
description: >-
  Pipeline v3 agent 5. Layout sheet 25 REFCLK/sideband infrastructure only.
  MCP≥80; no PCIe pin edits on sheet 20.
---

# Sideband Agent

## Responsibility

Present sheet 25 as infrastructure layer (CLOCK / power-rail notes / RESET story pointer / SIDEBAND). Keep Y1 HCSL REFCLK story clear.

## Product lock

REFCLK HCSL (Y1) + documented sideband with PERST on sheet 20. **No** QSFP/DDR/FPGA. Do not edit PCIe lane pins on sheet 20.

## Inputs

- Sheet 25 only + `importance.yaml` + baseline SVG
- Skills: `sch-industrial-layout-rules`, `sch-annotation-budget`, `mcp-sch-score-filter`

## Outputs

- Edited sheet 25 + review note

## Pass criteria

- Infrastructure readability; MCP ≥80; hier ERC 0; no PCIe pin edits

## Out of scope

Sheets 10/20 layout campaigns; hero
