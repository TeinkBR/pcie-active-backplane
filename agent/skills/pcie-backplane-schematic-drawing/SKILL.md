---
name: pcie-backplane-schematic-drawing
description: >-
  Draw and polish hierarchical CEM ×16 PCIe active-backplane schematics:
  margins, pin-row alignment, net labels at pins, lane banks, title/rev,
  Tx↔Rx note, L→R power, ERC-before-export. Connectivity + copper edits
  allowed when commissioned (ERC shorts=0 + export QA required).
---

# PCIe Backplane Schematic Drawing

## Purpose

Produce industrial hierarchical schematics for a dual-CEM powered backplane (`RC` silk + `EP` CEM ×16). **Connectivity and copper edits are allowed when commissioned**; otherwise prefer presentation-safe redraws. After commissioned edits: ERC shorts = 0 and export QA PASS are mandatory.

## Brand ban (public)

Hard ban on silk, titles, banners, and net *display* names: MatriQ, ADT, R33*, FireBird, AXKU15 → use `RC`/`EP` / `SLOT_RC_*`/`SLOT_EP_*` (AXKU15→RC/J2, FireBird→EP/J3). Peer adopt: RC/EP identity, loud Tx↔Rx note, L→R power, impedance netclasses, CEM hygiene, gallery. Skip proprietary cable-riser IP and wrong topologies.

## Related

| Artifact | Role |
|----------|------|
| `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md` | Human checklist |
| `docs/PCB_LAYOUT_CONSTRAINTS.md` | Copper / SI / silk |
| `pcie-backplane-pcb-silk` | Silk / Dwgs rules |
| `schematic-export-qa` rule | Hard reject blank / OOB / brand-leak exports |
| `schematic-industrial-drafter` agent | Industrial redraw + export QA |

## Decision process

1. Confirm customer SoT = hierarchical root + children (not flat archival). Root = navigation; A/B pin encyclopedia on interconnect only.
2. Paper: A3/A2 for sheet 20; ≥5 mm margin; rev table; no off-frame content.
3. Sheet 20: align CEM A/B pin rows; net labels **at pins**; lane banks 0–15; sideband group; **permanent Tx↔Rx role-swap note**.
4. Sheet 10: dual-feed **L→R** (J1 brick + J4 aux → OR/protect → rails → PG/PERST).
5. Title/rev: company **TeinkBR**, product **PCIe Active Backplane**; RC/EP identity everywhere.
6. Impedance-aware net naming where practical (`85Ohm-diff_PCIe` class language).
7. Run hierarchical ERC; export PDF/PNG; run export QA gate (brand OCR reject).

## Checklist

- [ ] Scope written (presentation vs commissioned connectivity/copper)
- [ ] All content inside drawing frame
- [ ] Pin-row density readable; no stacked text on pins
- [ ] Lane banks labeled; Tx↔Rx note present
- [ ] Power L→R dual-feed story
- [ ] Title/rev/company consistent; brand ban clean
- [ ] Hierarchical ERC shorts = 0 on customer root
- [ ] Export QA PASS (non-blank, in-bounds, no banned brands)
- [ ] No SI/lab PASS / CEM cert language

## Failure modes

- Exporting flat archival as customer PDF
- Off-page symbols/labels after “fit” without checking bbox
- Blind sexp regex that moves wires → ERC spikes
- Third-party cable-riser / card product names in public notes
- Shipping commissioned edits without ERC + export QA

## Acceptance

- Constraints docs + PNG/PDF evidence paths
- Export QA report PASS
- ERC shorts = 0 after any connectivity edit
