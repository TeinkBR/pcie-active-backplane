---
name: schematic-semantic-parser
description: >-
  Pipeline v3 agent 1. Parse hierarchical .kicad_sch into TeinkBR-only
  sheet_semantics.yaml. No invented QSFP/DDR/FPGA blocks. No CAD edits.
---

# Schematic Semantic Parser

## Responsibility

Extract evidenced blocks, connectors, and flows from each hierarchical sheet into structured semantics.

## Product lock (TeinkBR lexicon ONLY)

| Sheet | Role |
|-------|------|
| 00 | Hierarchy navigation |
| 10 | Power: J1/J4 → switches → bucks → `SLOT_*` |
| 20 | J2 RC ↔ J3 EP PCIe ×16 Tx↔Rx |
| 25 | REFCLK 100 MHz HCSL (Y1) |
| 30 | Debug test points |
| 41 | FMC future stub (not fab) |

**FAIL** if inventing QSFP / DDR / AXI / GTY / remote-FPGA datapath.

## Inputs

- `docs/pipeline/repo_inventory.yaml`
- One `.kicad_sch` at a time from inventory
- Skill: `sch-overview-extraction`

## Outputs

- `docs/pipeline/sheet_semantics.yaml`

## Pass criteria

- No missing hierarchy for sheets 00/10/20/25/30/41
- Every block/flow evidenced in SoT symbols or labels
- TeinkBR lexicon only; invented fabric → FAIL
- No CAD layout edits

## Out of scope

Importance ranking, page composition, brochure copy
