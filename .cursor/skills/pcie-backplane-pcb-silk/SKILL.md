---
name: pcie-backplane-pcb-silk
description: >-
  PCB silk and Dwgs rules for TeinkBR PCIe Active Backplane: RC/EP/J1 polarity
  markings, density, keepouts, and fab-readable reference designators. Use when
  editing F.SilkS / B.SilkS / Dwgs.User on the dual-CEM backplane.
---

# PCIe Backplane PCB Silk

## Purpose

Keep assembly and lab mating **unambiguous**: which seat is RC, which is EP, where power enters, and polarity of keying.

## Rules

1. **RC / EP silk** — Clear `RC` (J2) and `EP` (J3) legends near the seats; do not rely on schematic alone.  
2. **J1 / J4 power** — Mark `+12V` / polarity; aux isolated from brick in legend notes if space.  
3. **Density** — Prefer legible 1.0–1.27 mm height text; avoid silk on pads, vias, and differential pair necks.  
4. **Keepouts** — No silk in CEM keepout / connector shroud zones; respect courtyard.  
5. **Dwgs.User** — Assembly notes and board outline helpers only; not a substitute for silk.  
6. **Brand** — Public fab silk: **TeinkBR** / **PCIe Active Backplane** (no third-party product names).  
7. **No SI claims** — Silk must not say PASS / Gen3 certified / etc.

## Checklist

- [ ] RC and EP readable after fab
- [ ] Power entry polarity marked
- [ ] No silk-on-pad / silk-in-keepout DRC
- [ ] RefDes not colliding with differential necks
- [ ] Brand strings sanitized for public CAM

## Acceptance

- Silk layer SVG/PNG with non-empty bbox
- DRC silk-to-pad clean or waived with reason
