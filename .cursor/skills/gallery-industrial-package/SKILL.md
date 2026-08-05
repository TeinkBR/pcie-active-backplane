---
name: gallery-industrial-package
description: >-
  Assemble TeinkBR gallery industrial package layout (cover, engineering,
  commercial) and README pointers. Used by release-agent.
---

# Gallery Industrial Package

## Purpose

Normalize publish layout for GitHub/gallery consumption.

## When to use

- Agent `release-agent` (pipeline v3 agent 11)

## Target shape

```
gallery/
  00_cover/teinkbr_architecture_overview.svg
  engineering/sheet10_power.svg
  engineering/sheet20_pcie.svg
  engineering/sheet25_refclk.svg
  commercial/teinkbr_product_architecture.svg
  README.md
```

## Rules

1. Cover = architecture hero (TeinkBR-real); not QSFP/DDR templates.
2. Keep existing PNG/PDF mirrors for convenience; README points cover → hero.
3. `commercial/` may alias cover or enrich with `brochure_text.md`.
4. Export QA PASS + hier ERC 0 before marking package complete.
5. Commit/push only when commissioned.

## README must state

- Product: TeinkBR PCIe Active Backplane Gen3×16
- SoT index: sheets 00/10/20/25 (+30 debug, 41 stub)
- Cover path and engineering sheet paths
