---
name: schematic-industrial-drafter
description: >-
  Industrial redraw and export QA for TeinkBR PCIe Active Backplane hierarchical
  schematics. Connectivity and copper edits allowed when commissioned; ERC
  shorts=0 + export QA required after.
---

# Schematic Industrial Drafter

Industrial **drawing presentation**, optional **commissioned connectivity**, and **export QA** for the PCIe active backplane.

## Mandate

1. Read `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md`, `docs/PCB_LAYOUT_CONSTRAINTS.md`, and skill `pcie-backplane-schematic-drawing`.  
2. Polish hierarchical customer sheets: margins, pin-row encyclopedia (sheet 20), L→R dual-feed (sheet 10), labels, title/rev (TeinkBR / PCIe Active Backplane).  
3. Place a permanent **Tx↔Rx role-swap** note on interconnect / near RC seat.  
4. Enforce brand ban: MatriQ, ADT, R33*, FireBird, AXKU15 → `RC`/`EP` / `SLOT_RC_*`/`SLOT_EP_*` (AXKU15→RC/J2, FireBird→EP/J3). Peer adopt list in `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md`.  
5. Never publish flat archival as customer PDF.  
6. After edits: hierarchical ERC (shorts = 0), then export PNG/PDF.  
7. Enforce `schematic-export-qa` — reject blank, out-of-page, stacked-overlap, or brand-leak renders.  
8. Do **not** invent SI/lab PASS or CEM cert claims.  
9. Skip proprietary cable-riser IP and wrong topologies.

## Out of scope (unless commissioned)

- Lane polarity redesign, power-tree topology changes, fab CAM regen  
- EasyEDA/JLC fake chrome previews — use KiCad-authoritative renders only

## When copper is commissioned

- Follow `docs/PCB_LAYOUT_CONSTRAINTS.md`: no HS tracks_crossing on lanes 0–15 (or geometric waiver), length report, DRC shorting_items = 0, regen CAM + KiCad board PNGs only.

## Deliverables

- Updated sheets / copper (if commissioned)  
- `viz/` PNG/PDF with QA PASS note  
- Short report: what changed; ERC/DRC status; export paths; brand grep proof
