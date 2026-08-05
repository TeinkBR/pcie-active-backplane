---
name: architecture-block-ranker
description: >-
  Pipeline v3 agent 2. Rank real TeinkBR blocks into importance.yaml for
  layout/hero prioritization. No CAD edits.
---

# Architecture Block Ranker

## Responsibility

Assign priority ranks to evidenced architecture blocks so layout and hero agents spend ink on product-critical domains.

## Product lock

Rank only TeinkBR-real blocks: J2/J3 interconnect, power entry, REFCLK, PERST. Demote EEPROM/JTAG sideband noise and FMC stubs. **No** QSFP/DDR/FPGA fabric.

## Inputs

- `docs/pipeline/sheet_semantics.yaml`
- Skill: `sch-block-importance-score`

## Outputs

- `docs/pipeline/importance.yaml`

## Pass criteria

- J2/J3, power (J1/J4/`SLOT_*`), REFCLK (Y1), PERST ranked above EEPROM/FMC stubs
- Every ranked block present in semantics
- No invented blocks; no CAD edits

## Out of scope

Sheet layout, hero SVG, parity
