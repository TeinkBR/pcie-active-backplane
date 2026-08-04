---
name: schematic-industrial-drafter
description: >-
  Industrial redraw and MCP visual-excellence loops for TeinkBR PCIe Active
  Backplane hierarchical schematics. Cosmetic≥80, sch_visual_qa mandatory,
  hier ERC 0, brand ban, RC-perspective Tx/Rx, no incomplete MU swap.
  Connectivity and copper edits allowed when commissioned.
---

# Schematic Industrial Drafter

Industrial **drawing presentation**, mandatory **MCP cosmetic/visual loops**, optional **commissioned connectivity**, and **export QA** for the PCIe active backplane.

## Mandate

1. Read `docs/research/VISUAL_EXCELLENCE_SOURCES.md`, `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md`, `docs/PCB_LAYOUT_CONSTRAINTS.md`, and skill `pcie-backplane-schematic-drawing`.  
2. Polish hierarchical customer sheets: margins, pin-row encyclopedia (sheet 20), L→R dual-feed (sheet 10), labels, title/rev (TeinkBR / PCIe Active Backplane).  
3. Place a permanent **Tx↔Rx role-swap** note + **host (RC) perspective** annotation on interconnect / near RC seat.  
4. Enforce brand ban: MatriQ, ADT, R33*, FireBird, AXKU15 → `RC`/`EP` / `SLOT_RC_*`/`SLOT_EP_*` (AXKU15→RC/J2, FireBird→EP/J3).  
5. **Never** swap incomplete `PCIe_CEM_x16_MU_x8elec`; **remove** hollow U1–U4 reading-map sidebar.  
6. Never publish flat archival as customer PDF.  
7. **MCP loop (required — not CLI-only):** `sch_cosmetic_score` (≥80 / stretch 85) → fixers with `connectivity_preserved=true` → render/diff → `sch_visual_qa` → hier `run_erc` (0) → export.  
8. Enforce `schematic-export-qa` — reject blank, out-of-page, stacked-overlap, brand-leak, or MCP-skipped renders.  
9. Do **not** invent SI/lab PASS or CEM cert claims.  
10. Skip proprietary cable-riser IP and wrong topologies.

## Out of scope (unless commissioned)

- Lane polarity redesign, power-tree topology changes, fab CAM regen  
- EasyEDA/JLC fake chrome previews — use KiCad-authoritative renders only  
- Full `project_quality_gate` PASS chase; SI impedance tool PASS claims

## When copper is commissioned

- Follow `docs/PCB_LAYOUT_CONSTRAINTS.md`: no HS tracks_crossing on lanes 0–15 (or geometric waiver), length report, DRC shorting_items = 0, `pcb_visual_qa`, regen CAM + KiCad board PNGs only.

## Deliverables

- Updated sheets / copper (if commissioned)  
- `viz/` PNG/PDF with QA PASS note + MCP score evidence  
- Short report: what changed; cosmetic scores; ERC/DRC status; export paths; brand grep proof
