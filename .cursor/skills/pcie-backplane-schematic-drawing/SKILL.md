---
name: pcie-backplane-schematic-drawing
description: >-
  Draw and polish hierarchical CEM ×16 PCIe active-backplane schematics:
  margins, pin-row alignment, net labels at pins, lane banks, title/rev,
  no off-sheet overflow, ERC-before-export. Use for TeinkBR PCIe Active
  Backplane sheet presentation and industrial redraws.
---

# PCIe Backplane Schematic Drawing

## Purpose

Produce **presentation-safe** hierarchical schematics for a dual-CEM powered backplane (RC silk + EP CEM ×16). Connectivity changes are out of scope unless explicitly commissioned.

## Related

| Artifact | Role |
|----------|------|
| `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md` | Human checklist |
| `pcie-backplane-pcb-silk` | Silk / Dwgs rules |
| `schematic-export-qa` rule | Hard reject blank / OOB exports |
| `schematic-industrial-drafter` agent | Redraw + export QA only |

## Decision process

1. Confirm customer SoT = hierarchical root + children (not flat archival).
2. Paper size: prefer A3/A2 for sheet 20 interconnect; keep ≥5 mm margin inside frame.
3. Align CEM A/B pin rows; net labels **at pins**; lane banks 0–15 with even pitch.
4. Unify title/rev: company **TeinkBR**, product **PCIe Active Backplane**.
5. Demote future sheets with a clear banner.
6. Run hierarchical ERC; then export PDF/PNG; run export QA gate.

## Checklist

- [ ] Scope written (presentation vs connectivity)
- [ ] All content inside drawing frame
- [ ] Pin-row density readable; no stacked text on pins
- [ ] Lane banks labeled consistently
- [ ] Title/rev/company consistent across customer sheets
- [ ] Hierarchical ERC on customer root
- [ ] Export QA PASS (non-blank, in-bounds bbox)
- [ ] No SI/lab PASS language in notes or banners

## Failure modes

- Exporting flat archival as customer PDF
- Off-page symbols/labels after “fit” without checking bbox
- Blind sexp regex that moves wires → ERC spikes
- Branding with third-party cable-riser product names in public notes

## Acceptance

- Constraints doc + PNG/PDF evidence paths
- Export QA report PASS
- Zero intentional netlist changes (unless commissioned)
