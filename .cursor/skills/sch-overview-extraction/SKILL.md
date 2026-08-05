---
name: sch-overview-extraction
description: >-
  Extract TeinkBR hierarchical schematic semantics (sheets, blocks, labels,
  evidenced flows) into YAML. Reject invented QSFP/DDR/FPGA fabric.
---

# Schematic Overview Extraction

## Purpose

Parse one `.kicad_sch` at a time into structured block/flow facts for `sheet_semantics.yaml`.

## When to use

- Agent `schematic-semantic-parser` (pipeline v3 agent 1)
- Any inventory → semantics rebuild

## TeinkBR lexicon (allowed roles)

| Sheet | Allowed story |
|-------|----------------|
| 00 | Hierarchy nav to child sheets |
| 10 | J1/J4 → fuse/OR/switches (TPS22810) → bucks (TPS54302) → `SLOT_*` |
| 20 | J2 RC ↔ J3 EP, lanes 0–15 Tx↔Rx, PERST#, REFCLK labels, slot power |
| 25 | Y1 100 MHz HCSL REFCLK |
| 30 | Debug TPs on power/REFCLK/PERST |
| 41 | FMC stub only (future, not fab) |

## Extraction rules

1. Record only symbols with real References (skip `#PWR` / `#FLG` noise unless needed for power flags).
2. Flows require both ends evidenced (labels, hierarchical pins, or connected refs).
3. **Reject** QSFP28, DDR4, AXI, GTY, remote-FPGA datapath unless present as literal SoT (they are not).
4. Brand ban: prefer RC/EP / `SLOT_RC_*` / `SLOT_EP_*` naming in semantics notes.

## Output fields (per sheet)

- `sheet_id`, `file`, `role`
- `blocks[]`: `{id, refs, kind, summary}`
- `interfaces[]`: labels / hier pins
- `flows[]`: `{from, to, medium, evidence}`
- `forbidden_hits[]`: must be empty for PASS
