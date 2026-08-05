---
name: hero-page-composer
description: >-
  Pipeline v3 agent 8. Compose TeinkBR architecture overview hero from
  architecture_manifest only. ≤8 blocks, ≤12 labels, ≤3 callouts.
---

# Hero Page Composer

## Responsibility

Draw one industrial architecture overview (SVG; optional KiCad/draw under `brochure/`) showing real TeinkBR signal flow.

## Product lock

TeinkBR-real topology only (RC/EP ×16, power, REFCLK, PERST). **FAIL** if hero shows QSFP/DDR/FPGA datapath.

## Inputs

- `docs/pipeline/architecture_manifest.yaml` only
- Skills: `sch-annotation-budget`, `mcp-brochure-architecture-check` (budget rules)

## Outputs

- `gallery/00_cover/teinkbr_architecture_overview.svg`
- Optional draw source under `brochure/`

## Pass criteria

- ≤8 blocks, ≤12 labels, ≤3 callouts
- 5s / 20s / 60s readable; TeinkBR-real topology

## Out of scope

Editing hierarchical SoT electrical sheets; inventing blocks
