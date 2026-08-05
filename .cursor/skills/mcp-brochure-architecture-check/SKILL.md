---
name: mcp-brochure-architecture-check
description: >-
  Parity gate for TeinkBR hero/brochure vs SoT semantics. FAIL on
  QSFP/DDR/FPGA invention; enforce annotation budgets.
---

# Brochure Architecture Check

## Purpose

Validate commercial architecture artifacts against hierarchical SoT.

## When to use

- `hero-parity-agent` (required)
- `hero-page-composer` before publish
- Optional pre-check for `brochure-copy-agent`

## Checks

1. Every hero block id ∈ `sheet_semantics.yaml` blocks
2. Every hero flow evidenced in semantics `flows[]`
3. Annotation budget: ≤8 blocks, ≤12 labels, ≤3 callouts
4. Topology matches TeinkBR:

```
HOST/RC (J2) ↔ Gen3×16 Tx↔Rx ↔ EP (J3)
Side: Power (J1/J4…), REFCLK (Y1), PERST#
```

5. **Hard FAIL** tokens (unless literal SoT — they are not): `QSFP`, `DDR4`, `DDR`, `AXI`, `GTY`, `FPGA datapath`, remote fabric

## Output

Populate `parity_report.md` with PASS/FAIL per check and listed offenders.
