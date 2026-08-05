---
name: sch-block-importance-score
description: >-
  Rank TeinkBR architecture blocks for layout/hero ink budget. Elevate
  J2/J3, power, REFCLK, PERST; demote FMC/JTAG stubs.
---

# Schematic Block Importance Score

## Purpose

Produce `importance.yaml` priorities from evidenced semantics.

## When to use

- Agent `architecture-block-ranker` (pipeline v3 agent 2)

## Priority bands

| Priority | Score | Examples |
|----------|-------|----------|
| P0 critical | 90–100 | J2 RC, J3 EP, ×16 Tx↔Rx fabric |
| P1 primary | 75–89 | J1/J4 entry, load switches, bucks, `SLOT_*` rails |
| P2 infrastructure | 60–74 | Y1 REFCLK HCSL, PERST# |
| P3 support | 40–59 | Debug TPs, fuse/LED status |
| P4 stub/noise | 0–39 | FMC future stub, unused JTAG pin noise, EEPROM-class if absent |

## Rules

1. Rank only blocks present in `sheet_semantics.yaml`.
2. Hero candidates = P0–P2 only (≤8 total later).
3. Never invent QSFP/DDR/FPGA to fill ranks.
4. Sheet 41 / hollow sideband always ≤ P4 unless product commission changes SoT.

## Output fields

- `blocks[]`: `{id, sheet, priority, score, hero_candidate, rationale}`
- `layout_hints`: which sheet owns which P0–P2 blocks
