---
name: pcie-backplane-pcb-silk
description: >-
  PCB silk and Dwgs rules for TeinkBR PCIe Active Backplane: RC/EP/J1 polarity,
  brand ban, density, keepouts, fab-readable RefDes. Use when editing
  F.SilkS / B.SilkS / Dwgs.User on the dual-CEM backplane.
---

# PCIe Backplane PCB Silk

## Purpose

Keep assembly and lab mating **unambiguous**: which seat is RC, which is EP, where power enters, and polarity of keying. Match schematic legends.

## Brand ban (hard)

Public fab silk and ProjectId must **not** contain: MatriQ, ADT, R33*, FireBird, AXKU15. Use **TeinkBR** / **PCIe Active Backplane**, seat tokens `RC` / `EP`, nets `SLOT_RC_*` / `SLOT_EP_*` (AXKU15→RC/J2, FireBird→EP/J3).

## Rules

1. **RC / EP silk** — Clear `RC` (J2) and `EP` (J3) legends near the seats; same legend language as schematic.  
2. **J1 / J4 power** — Mark `+12V` / polarity; aux isolated from brick in legend notes if space.  
3. **Density** — Prefer legible 1.0–1.27 mm height text; avoid silk on pads, vias, and differential pair necks.  
4. **Keepouts** — No silk in CEM keepout / connector shroud zones; CEM hygiene notes on Cmts/Dwgs not silk.  
5. **Dwgs.User** — Assembly notes, stackup/SI callouts, board outline helpers; not a substitute for silk.  
6. **Brand** — Public fab silk: **TeinkBR** / **PCIe Active Backplane** only.  
7. **No SI claims** — Silk must not say PASS / Gen3 certified / CEM cert.

## Checklist

- [ ] RC and EP readable after fab; match sch legends
- [ ] Power entry polarity marked
- [ ] No silk-on-pad / silk-in-keepout DRC
- [ ] RefDes not colliding with differential necks
- [ ] Brand strings sanitized for public CAM
- [ ] No banned OCR tokens in silk SVG/PNG

## Acceptance

- Silk layer SVG/PNG with non-empty bbox
- DRC silk-to-pad clean or waived with reason
- Brand grep clean on public silk surfaces
