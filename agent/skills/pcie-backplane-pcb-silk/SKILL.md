---
name: pcie-backplane-pcb-silk
description: >-
  PCB silk and Dwgs rules for TeinkBR PCIe Active Backplane: MCP pcb_visual_qa
  mandatory, RC/EP/J1 polarity, brand ban, silk floors, strip Dwgs debug
  markers, silk_over_copper fix/waive. Use when editing F.SilkS / B.SilkS /
  Dwgs.User on the dual-CEM backplane.
---

# PCIe Backplane PCB Silk

## Purpose

Keep assembly and lab mating **unambiguous**: which seat is RC, which is EP, where power enters, and polarity of keying. Match schematic legends.

**Hard bar:** `pcb_visual_qa` mandatory; silk floors (1.0 mm / 0.15 mm); **0** `silk_over_copper` on publish legends or RefDes waive; brand ban; strip `[P61]` / `TEINKBR_DWGS_APPLIED`. Checklist: `docs/research/VISUAL_EXCELLENCE_SOURCES.md` (PCB-*).

## Brand ban (hard) — PCB-11

Public fab silk and ProjectId must **not** contain: MatriQ, ADT, R33*, FireBird, AXKU15. Use **TeinkBR** / **PCIe Active Backplane**, seat tokens `RC` / `EP`, nets `SLOT_RC_*` / `SLOT_EP_*` (AXKU15→RC/J2, FireBird→EP/J3).

## Rules

1. **RC / EP silk** — Clear `RC` (J2) and `EP` (J3) legends near the seats; same legend language as schematic (PCB-10).  
2. **J1 / J4 power** — Mark `+12V` / polarity; aux isolated from brick in legend notes if space.  
3. **Density / floors** — Prefer legible ≥1.0 mm height text; line ≥0.15 mm; avoid silk on pads, vias, and differential pair necks (PCB-02/03).  
4. **Keepouts** — No silk in CEM keepout / connector shroud zones; CEM hygiene notes on Cmts/Dwgs not silk.  
5. **Dwgs.User** — Assembly notes, stackup/SI callouts, board outline helpers; **strip** `[P61]`, `TEINKBR_DWGS_APPLIED`, and similar agent stamps before publish.  
6. **Brand** — Public fab silk: **TeinkBR** / **PCIe Active Backplane** only.  
7. **No SI claims** — Silk must not say PASS / Gen3 certified / CEM cert.  
8. **MCP loop (required):** after silk/Dwgs edits → `pcb_visual_qa` → `run_drc` silk classes → re-export silk SVG/PNG. CLI-only export is insufficient.

## Checklist

- [ ] RC and EP readable after fab; match sch legends (PCB-10)
- [ ] Power entry polarity marked
- [ ] `pcb_visual_qa` run — no blocking off-board / silk-body (or waived) — PCB-01/04/05
- [ ] No silk-on-pad / silk-in-keepout DRC; fix or waive `silk_over_copper` on legends
- [ ] RefDes not colliding with differential necks
- [ ] Dwgs debug markers stripped
- [ ] Brand strings sanitized for public CAM (PCB-11)
- [ ] No banned OCR tokens in silk SVG/PNG

## Acceptance

- Silk layer SVG/PNG with non-empty bbox
- `pcb_visual_qa` evidence + DRC silk-to-pad clean or waived with reason
- Brand grep clean on public silk surfaces
