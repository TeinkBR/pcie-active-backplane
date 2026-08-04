# Visual Excellence — Citation List & MCP Checklist

**Date:** 2026-08-04  
**CAD SoT:** TeinkBR publish univ ×16 (`hardware/pcie_active_backplane_x16/`)  
**Mode:** Distillation of completed research briefs — **no IP dump**, patterns/citations only.  
**Briefs:** Peer [a8079c67](a8079c67-f1de-47ad-bd53-a4cf307361e6) · Standards [294b67ad](294b67ad-48e3-48b2-a511-3e7c42bcc8c9)  
**Peer pack (read-only):** `matriq-pcie-rc-ep/docs/phase6_pcb/research/powered_riser_repos/`

---

## 1. Adopt / Skip (peer + Phase 6.1)

### Adopt

| Pattern | Source |
|---------|--------|
| Power L→R (entry → OR/protect → rails → PG/PERST) | CPR visual / peer pack `04`; Antmicro sheet split |
| Dual TPS22810 + brick+aux product story | Peer industrial pattern; not GPU dual-PSU |
| Quality-brick / polarity silk; sparse F.SilkS | Phase 6.1 B3; JLCPCB silk floors |
| RC/EP identity everywhere (sch + silk) | Peer + Phase 6.1 |
| Loud Tx↔Rx role-swap + **host (RC) perspective** net notes | Peer; standards brief (PCIexpress-KiCad module-perspective trap) |
| Function-named hierarchy; root = navigation | Antmicro oculink / jetson-orin docs |
| CEM keepouts on Dwgs/Cmts — not silk fill | PCIexpress-KiCad checklist; Phase 6.1 B1 |
| Impedance-named netclasses; length/skew report before CAM | Peer SI docs pattern; IPC-2141 guidance |
| Portal gallery: hero + IO map + stackup + sch PDF | Antmicro openhardware portal pattern |

### Skip (hard)

| Skip | Rationale |
|------|-----------|
| CPR Gerber / BOM / silk clone | Unlicensed; independent redraw only |
| PCIexpress-KiCad `Library/` wholesale import | CERN-OHL reciprocal; checklist only |
| openPCIE Gen2×4 switch / FPC as netlist template | Wrong topology / gen |
| Incomplete MU CEM swap (`PCIe_CEM_x16_MU_x8elec`) | Hollow hierarchy / pin UUID risk — **B2 forbidden this round** |
| Hollow U1–U4 “reading map” sidebar as product art | Decorative; remove |
| B4 extra entry TVS / B5 current sense without lab | Deferred |
| ADT-Link R33* / MatriQ FireBird Gerber or jumper IP | Proprietary fence |
| USB-PD / multi-OR triad forced onto J1/J4 | Product is brick+aux |
| SI PASS / CEM cert / measured eye claims from polish | Out of scope |
| JLCPCB blogs as schematic-art standards | Fab floors only |

---

## 2. Standards / app notes (cite only)

| Source | What we use | What we do **not** claim |
|--------|-------------|---------------------------|
| PCI-SIG CEM (overview + public older pin tables; CEM 5.1 member-gated) | Pin encyclopedia, PERST/REFCLK roles, keepouts | Full CEM 5.1 compliance / cert |
| PCIe Base (paywall) + public polarity / LTSSM notes | Mandatory Rx polarity inversion; Tx↔Rx role-swap justification | Measured eye / BER PASS |
| [TI SNLA426](https://www.ti.com/lit/pdf/snla426), TI/Renesas/Congatec/Samtec app notes | AC-cap Tx-side, REFCLK fanout (no Y-split), intrapair skew ≤5 mil *guidance* | Impedance lab coupon PASS this round |
| IPC-2221/2222 / IPC-2141 | Spacing, stackup, controlled-Z design hierarchy | Assembly IPC-A-610 sign-off |
| IPC-2612-1 / IEEE 315 / IEC 60617 | Symbol grid / pick-one symbol family | Mixing IEEE+IEC passives |
| IPC-7351 | Footprints only if pads touched | Schematic art |
| IPC-A-610 | Out of scope | — |
| JLCPCB silk floors (1.0 mm char / 0.15 mm line) | DRC / silk floor | “Industrial art” standard |
| IEEE multi-connector / DC-wander papers | Channel-budget awareness for dual-connector | Simulation-as-PASS |

**Antmicro presentation peers (patterns only):**  
[oculink-pcie-adapter](https://github.com/antmicro/oculink-pcie-adapter) · [jetson-orin-baseboard](https://github.com/antmicro/jetson-orin-baseboard) docs/`img/` — one concern per sheet; filled title block; L→R power; portal PDF/`img/`; boundary annotations.

**Peer pack files:** `01_GIT_REPO_CANDIDATES.md` · `03_ADAPTATION_PLAN.md` · `04_CPR_AND_PCIEXPRESS_KICAD_DEEP_DIVE.md` · `PHASE6_1_INDUSTRIALIZATION_REPORT.md`

---

## 3. MCP checklist IDs (this operation)

Hard bar for publish visual excellence. **SI impedance / length SI tools = stretch / non-blocking** unless Auditor finds free wins. Full `project_quality_gate` PASS is **not** required this round — document residuals.

### Schematic (op-mapped hard IDs)

| ID | Criterion | MCP / evidence |
|----|-----------|----------------|
| **SCH-01** | Title block filled; rev = root history top (`2.1-teinkbr-x16` or `2.2-visual`) | `sch_visual_qa` |
| **SCH-02/03** | `sch_cosmetic_score` ≥ **80** (stretch **85**) **or** fixers `no_change` + residual list | `sch_cosmetic_score` + fixers |
| **SCH-04/05** | `sch_visual_qa`: 0 blocking overlap / off-sheet (or waived with cite) | `sch_visual_qa` |
| **SCH-07** | Sheet 10: L→R single primary map; ≤2 power-story blocks; **0** `P3: orthogonalized` strings; label domains raw/aux 12 V, `VIN_12V`, slot 12 V, slot 3.3 V | Sheet edit + visual QA |
| **SCH-08/09** | Sheet 20: labels lanes 0–15; **4** bank headers; loud Tx↔Rx + **RC-perspective** note; hollow U1–U4 sidebar **removed**; **no incomplete MU swap** | Sheet edit + visual QA |
| **SCH-10** | Brand ban: 0 MatriQ/AXKU15/FireBird/ADT/R33* on public sch surfaces | Grep + export QA |
| **SCH-11** | Hier ERC on `00_hierarchical_root`: **0 errors** | `run_erc` |

### PCB / silk (op-mapped hard IDs)

| ID | Criterion | MCP / evidence |
|----|-----------|----------------|
| **PCB-01/04/05** | `pcb_visual_qa`: no off-board / silk-body collisions (or waived) | `pcb_visual_qa` |
| **PCB-02/03** | Silk floors + **0** `silk_over_copper` on publish legends (fix `J2 RC`) or RefDes waive | `run_drc` silk classes |
| **PCB-10** | RC/EP / 12V polarity legends readable | Silk audit |
| **PCB-11** | Brand ban on silk | Grep |
| — | Strip Dwgs debug markers (`[P61]`, `TEINKBR_DWGS_APPLIED`) | PCB edit |
| — | HS lanes 0–15: keep `tracks_crossing` = 0 | `run_drc` |
| — | Power `tracks_crossing` (5): **document waiver** unless easy fix | Report |
| **PCB-08/09/12/13** | Stretch only — report in baseline; do **not** block publish | SI / EMC tools |

### Standards-brief crosswalk (reference)

Scholar brief also defines SCH-01…13 / PCB-01…14 with slightly different numbering (e.g. brief SCH-12 = brand ban ≈ op SCH-10; brief PCB-01 = shorts). **This op uses the op-mapped table above** as the acceptance SoT; brief IDs remain citation context.

---

## 4. Mandatory MCP visual loop (not CLI-only)

Prior refine failed the visual bar by relying on `kicad-cli` + Python brand/bbox QA. Agents **must**:

1. `kicad_set_project` → active sch sheet  
2. `sch_cosmetic_score` → worst category first  
3. Cosmetic fixers (`sch_align_to_grid`, `sch_straighten_wires`, `sch_resolve_label_overlaps`, …) with `connectivity_preserved=true` before `apply=true`  
4. `sch_render_png` / `sch_render_visual_diff` as available → re-score  
5. `sch_visual_qa` PASS (or waived findings with cite)  
6. PCB: `pcb_visual_qa` + silk DRC classes; optional `pcb_score_placement`  
7. Hier `run_erc` = 0; export QA PASS  

CLI export QA remains a **publish adjunct**, not a substitute for MCP cosmetic/visual loops.

---

## 5. Related regulators

- `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md`  
- `docs/PCB_LAYOUT_CONSTRAINTS.md`  
- `.cursor/skills/pcie-backplane-schematic-drawing/SKILL.md`  
- `.cursor/skills/pcie-backplane-pcb-silk/SKILL.md`  
- `.cursor/rules/schematic-export-qa.mdc`  
- `.cursor/agents/schematic-industrial-drafter.md`  
- Baseline report: `viz/reports/design_review_baseline.md`
