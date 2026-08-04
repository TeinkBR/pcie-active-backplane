---
name: pcie-backplane-schematic-drawing
description: >-
  Draw and polish hierarchical CEM ×16 PCIe active-backplane schematics:
  MCP cosmetic/visual loops (score≥80), margins, pin-row alignment, net labels
  at pins, lane banks, title/rev, RC-perspective Tx↔Rx note, L→R power,
  hier ERC 0, brand ban. No incomplete MU CEM swap. Connectivity + copper
  edits allowed when commissioned (ERC + export QA required).
---

# PCIe Backplane Schematic Drawing

## Purpose

Produce industrial hierarchical schematics for a dual-CEM powered backplane (`RC` silk + `EP` CEM ×16). **Connectivity and copper edits are allowed when commissioned**; otherwise prefer presentation-safe redraws. After commissioned edits: ERC shorts = 0 and export QA PASS are mandatory.

**Hard bar:** `sch_cosmetic_score` ≥ **80** (stretch **85**) or fixers `no_change` + residuals; **`sch_visual_qa` mandatory**; hier ERC **0**; brand ban; RC-perspective Tx/Rx; **B2 incomplete MU swap forbidden**. Checklist: `docs/research/VISUAL_EXCELLENCE_SOURCES.md`.

## Brand ban (public)

Hard ban on silk, titles, banners, and net *display* names: MatriQ, ADT, R33*, FireBird, AXKU15 → use `RC`/`EP` / `SLOT_RC_*`/`SLOT_EP_*` (AXKU15→RC/J2, FireBird→EP/J3). Peer adopt: RC/EP identity, loud Tx↔Rx + RC-perspective note, L→R power, impedance netclasses, CEM hygiene, gallery. Skip proprietary cable-riser IP, wrong topologies, incomplete MU CEM, hollow U1–U4 reading map.

## Related

| Artifact | Role |
|----------|------|
| `docs/research/VISUAL_EXCELLENCE_SOURCES.md` | Citations + SCH-*/PCB-* IDs |
| `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md` | Human checklist |
| `docs/PCB_LAYOUT_CONSTRAINTS.md` | Copper / SI / silk |
| `pcie-backplane-pcb-silk` | Silk / Dwgs rules |
| `schematic-export-qa` rule | Hard reject blank / OOB / brand-leak exports |
| `schematic-industrial-drafter` agent | Industrial redraw + MCP visual loop |

## Decision process

1. Confirm customer SoT = hierarchical root + children (not flat archival). Root = navigation; A/B pin encyclopedia on interconnect only.
2. Paper: A3/A2 for sheet 20; ≥5 mm margin; rev table; title rev = root history top; no off-frame content.
3. Sheet 20 (SCH-08/09): align CEM A/B pin rows; net labels **at pins**; **4** lane bank headers 0–15; sideband group; **permanent Tx↔Rx + RC-perspective note**; remove hollow U1–U4 sidebar; keep stock `Bus_PCI_Express_x16` (no incomplete MU swap).
4. Sheet 10 (SCH-07): dual-feed **L→R**; ≤2 power-story blocks; **0** `P3: orthogonalized` strings; label domains raw/aux 12 V, `VIN_12V`, slot 12 V, slot 3.3 V.
5. Title/rev: company **TeinkBR**, product **PCIe Active Backplane**; RC/EP identity everywhere.
6. **MCP loop (required — not CLI-only):** `sch_cosmetic_score` → fixers (`connectivity_preserved=true`) → `sch_render_png`/`sch_render_visual_diff` → re-score ≥80 → `sch_visual_qa`.
7. Hierarchical ERC (SCH-11); export PDF/PNG; export QA gate (brand OCR reject).

## Checklist

- [ ] Scope written (presentation vs commissioned connectivity/copper)
- [ ] All content inside drawing frame
- [ ] Pin-row density readable; no stacked text on pins; 4 bank headers (sheet 20)
- [ ] Lane banks labeled; Tx↔Rx + RC-perspective note present; no hollow MU map
- [ ] Power L→R dual-feed story; ≤2 story blocks; no `P3:` strings
- [ ] Title/rev/company consistent; brand ban clean (SCH-10)
- [ ] `sch_cosmetic_score` ≥ 80 (or no_change residuals) — SCH-02/03
- [ ] `sch_visual_qa` PASS or waived — SCH-04/05
- [ ] Hierarchical ERC = 0 on customer root — SCH-11
- [ ] Export QA PASS (non-blank, in-bounds, no banned brands)
- [ ] No SI/lab PASS / CEM cert language; no incomplete MU swap

## Failure modes

- Exporting flat archival as customer PDF
- Off-page symbols/labels after “fit” without checking bbox
- Blind sexp regex that moves wires → ERC spikes
- Third-party cable-riser / card product names in public notes
- Shipping with CLI-only QA and skipping `sch_cosmetic_score` / `sch_visual_qa`
- Incomplete MU CEM swap causing hollow hierarchy
- Shipping commissioned edits without ERC + export QA

## Acceptance

- Constraints docs + PNG/PDF evidence paths
- MCP cosmetic ≥80 + visual QA + hier ERC 0
- Export QA report PASS
- ERC shorts = 0 after any connectivity edit
