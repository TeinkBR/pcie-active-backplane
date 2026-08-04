# Brochure Schematic — Citation Index

**Date:** 2026-08-04  
**Artifact:** `hardware/pcie_active_backplane_x16/brochure/50_product_brochure_A1.kicad_sch`  
**Notion:** [TeinkBR Brochure Schematic Commission](https://app.notion.com/p/3b2946edafbb8147a759de022f931dce) (near Pre-Fab Engineering Report)  
**Research agents:** Peer [7fcba2c6](7fcba2c6-8922-4f5a-af1e-062e3d5f97db) · Literature [03567edd](03567edd-e548-408e-a3af-53bd6ee58841)

Brochure = **gallery hero / portal overview**, not electrical SoT. Hierarchical sheets `10` / `20` / `25` remain netlist authority.

---

## 1. Peer presentation patterns (adopt)

| Source | Pattern adopted | Skip |
|--------|-----------------|------|
| Antmicro [oculink-pcie-adapter](https://github.com/antmicro/oculink-pcie-adapter) | Portal hero + schematic PDF + block diagram tabs; hierarchy = electrical SoT | Mega-netlist as marketing page |
| Antmicro [jetson-orin-baseboard](https://github.com/antmicro/jetson-orin-baseboard) | Docs **IO map / board overview** separate from pin encyclopedia | Treating IO map as ERC root |
| openPCIE backplane | Function-named hierarchy + committed hierarchy PDF | Gen2×4 switch/FPC as netlist template |
| CPR (peer pack `04`) | **Power L→R** story density on one page | CPR Gerber / BOM / silk clone |
| PCIexpress-KiCad | CEM chrome checklist; host vs module perspective trap | CERN-OHL `Library/` wholesale import |
| Peer pack `01`–`04` / Phase 6.1 | RC/EP identity; Tx↔Rx + RC-perspective; impedance-named netclasses | ADT-Link R33* / proprietary riser IP |

**KiCad approach (peer verdict):** standalone decorative A1 `.kicad_sch` **not** linked into `00_hierarchical_root`; banner **PRESENTATION ONLY**.

---

## 2. Standards / CEM story (cite only)

| Source | Brochure use | Do **not** claim |
|--------|--------------|------------------|
| **IEC 61082-1** | Overview / function diagram class vs full circuit | Brochure as fab master drawing |
| **IEC 60617** / **IEEE 315** | One symbol family (house style) | Mixing families without legend |
| **IPC-2221** §1.2 / §3.3 | Brochure is **downstream** presentation art; SoT schematic drives layout | Clearance/creepage from brochure art |
| **IPC-2612** family | Brochure ≠ Class-C full documentation package | Brochure as BOM/fab SoT |
| [PCI-SIG CEM overview](https://pcisig.com/specification-overview/pci-express-cem) (public) | Tx↔Rx, REFCLK from system, PERST#, +12V/+3.3V/GND callouts | CEM 5.1 cert / fake compliance numbers |
| PCIe Base (member/paywall) | Footnote only if membership held | Pasted paywalled tables on art |
| [TI SNLA426](https://www.ti.com/lit/pdf/snla426) + vendor app notes | AC-cap on TX existence; REFCLK no multi-drop Y-split | Impedance lab coupon PASS |
| Prior `VISUAL_EXCELLENCE_SOURCES.md` | SCH-*/brand ban / MCP cosmetic bar | SI PASS from polish |

---

## 3. Mandatory brochure callouts

1. Tx→Rx cross / **RC-perspective** annotation  
2. AC-cap on TX (existence callout; caps on endpoints, not backplane dump)  
3. REFCLK 100 MHz HCSL + **no multi-drop**  
4. PERST# (RC→EP)  
5. +12V / +3.3V / GND rails  
6. Permanent **NOT ELECTRICAL SoT** / PRESENTATION ONLY stamp  

---

## 4. MCP allow / deny (brochure only)

| Allow | Deny as pass criteria |
|-------|----------------------|
| `kicad_set_project` (absolute; `output_dir` under `.kicad-mcp/`) | `project_quality_gate*` |
| `sch_cosmetic_score` ≥80 (stretch 85) or fixers `no_change` | `schematic_connectivity_gate` |
| `sch_visual_qa`, `sch_render_png` / visual_diff | `schematic_quality_gate` (as brochure FAIL gate) |
| `export_sch_pdf` / SVG; title-block tools | `pcb_transfer_quality_gate` |
| Content-bbox export QA (`viz/reports/run_export_qa.py`) | Hier ERC **on brochure**; netlist/BOM as deliverable |

Hier ERC on `00_hierarchical_root` must remain **0** (unchanged SoT).

---

## 5. Region map (A1 ~30 / 45 / 25)

| Region | Content |
|--------|---------|
| Left ~30% | Power L→R: J1 brick + J4 aux → protect/OR → load switches → bucks → `SLOT_RC_*` / `SLOT_EP_*` |
| Center ~45% | J2 RC ↔ J3 EP bank stubs 0–15; loud Tx↔Rx + RC-perspective |
| Right ~25% | REFCLK 100 MHz HCSL Option A + PERST# + PG sequencing footnote |

Diagrammatic silhouettes OK; **no** incomplete `PCIe_CEM_x16_MU_x8elec`; **no** hollow U1–U4 reading map; **no** ADT clone.
