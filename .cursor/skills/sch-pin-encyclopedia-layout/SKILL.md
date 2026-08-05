---
name: sch-pin-encyclopedia-layout
description: >-
  Layout CEM ×16 interconnect pin encyclopedias: bank pitch, label-at-pin,
  four bank headers, sideband separation, crossing hygiene. No incomplete MU
  CEM swap. Use with sch-a3-page-composer on sheet 20.
---

# Pin Encyclopedia Layout (sheet 20)

## Purpose

Keep the dual-CEM ×16 interconnect sheet as a **readable pin encyclopedia** while the page composer spreads it across A3. Information density stays high; page emptiness is fixed by placement, not by deleting pins.

## When to use

- Editing `20_pcie_interconnect.kicad_sch` / SVG `20_*.svg`
- Banks, pin numbers, or net labels collide or float away from pins
- Spreading J2/J3 after an A3 rebalance

## Hard rules

1. Stock `Bus_PCI_Express_x16` only — **never** swap incomplete `PCIe_CEM_x16_MU_x8elec`.
2. **A-row and B-row** both visible; pin numbers readable at encyclopedia density.
3. Net labels **at pins** (not only distant bus stubs); lanes **0–15**.
4. **Four** bank headers: 0–3, 4–7, 8–11, 12–15 — consistent vertical pitch.
5. Sideband (REFCLK / PERST / slot power) visually separated from HS banks.
6. Permanent **Tx↔Rx** + **RC-perspective** note (counts against annotation budget as one loud note).
7. Remove hollow U1–U4 “CEM MULTI-UNIT READING MAP” sidebar if it reappears.
8. **0** `P3: orthogonalized` agent strings.
9. No connectivity churn for cosmetics; hier ERC 0 after moves.

## Layout recipe

1. Place **J2 (RC)** and **J3 (EP)** as facing anchors with enough horizontal span for bank columns.
2. Align pin rows so A/B stacks share a common pitch; avoid stacked text on pins.
3. Route/label banks as four vertical (or horizontal) bands with headers above each.
4. Keep green/HS wires readable; prefer orthogonal runs; avoid label-on-wire piles.
5. After spread: re-check labels still sit at pin exits (composer must not orphan labels).

## Checklist

- [ ] J2/J3 anchors use mid/right A3 (with `sch-a3-page-composer`)
- [ ] 4 bank headers visible; pitch consistent
- [ ] Labels at pins for lanes 0–15
- [ ] Sideband group separated
- [ ] Tx↔Rx + RC-perspective present; MU map absent
- [ ] Cosmetic ≥80 + `sch_visual_qa` + hier ERC 0

## Related

- `sch-a3-page-composer`, `sch-annotation-budget`, `mcp-sch-score-filter`
- `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md` — SCH-08/09
- `pcie-backplane-schematic-drawing`
