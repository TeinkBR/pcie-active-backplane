---
name: system-architecture-extractor
description: >-
  Pipeline v3 agent 7. Build architecture_manifest.yaml from semantics+importance.
  Every block → sheet id; flows only if evidenced. No CAD edits.
---

# System Architecture Extractor

## Responsibility

Produce a machine-readable architecture manifest for hero and copy agents.

## Product lock

Manifest topology must be:

```
HOST / RC (J2) — PCIe Gen3×16 Tx↔Rx — EP (J3)
Side: Power (J1/J4…), REFCLK (Y1), PERST#
```

**FAIL** on QSFP/DDR/FPGA fabric.

## Inputs

- `sheet_semantics.yaml`, `importance.yaml`

## Outputs

- `docs/pipeline/architecture_manifest.yaml`

## Pass criteria

- Every block maps to a sheet id
- Flows listed only when evidenced in semantics
- No invented domains

## Out of scope

SVG drawing, brochure prose, layout
