# Schematic Drawing Constraints — TeinkBR PCIe Active Backplane

Human-readable checklist for industrial hierarchical CEM ×16 sheets. Agents must follow this and the export QA rule before publishing PNG/PDF.

**Edit scope:** When commissioned, **connectivity and copper edits are allowed**. After any such edit: hierarchical ERC shorts = 0, DRC shorting_items = 0 (PCB), and export QA PASS are required before publish.

**Hard visual bar (this op):** `sch_cosmetic_score` ≥ **80** (stretch **85**) **or** fixers report `no_change` + residual list; `sch_visual_qa` mandatory; hierarchical ERC **0**; brand ban; RC-perspective Tx/Rx note; **B2 incomplete MU CEM swap forbidden**. See `docs/research/VISUAL_EXCELLENCE_SOURCES.md` (SCH-*/PCB-* IDs).

## Brand ban (hard — public surfaces)

Do **not** place these on public silk, title blocks, sheet banners, or net *display* names for publish:

| Banned | Public substitute |
|--------|-------------------|
| MatriQ / matriq_* product strings | TeinkBR / `pcie_active_backplane_x16` |
| ADT, R33* | Omit (no cable-riser branding) |
| AXKU15 (legacy RC card alias) | `RC` / `SLOT_RC_*` |
| FireBird / Firebird (legacy EP card alias) | `EP` / `SLOT_EP_*` |

Internal aliases map **AXKU15 → RC (J2)** and **FireBird → EP (J3)**. Skip proprietary cable-riser IP and wrong topologies (Gen2×4 switch/FPC as netlist template, un-audited power_out pin types, forced USB-PD/multi-OR onto J1/J4).

## Peer patterns adopted (open hardware)

| # | Adopt |
|---|--------|
| 1 | RC/EP identity everywhere — same legend in sch text + PCB silk |
| 2 | One loud Tx↔Rx role-swap note on interconnect + near RC seat; nets annotated from **host (RC) perspective** (call out PCIexpress-KiCad “module/card perspective” trap) |
| 3 | SI rules as product docs — Z0 / skew / stub policy in `docs/` + Dwgs |
| 4 | Function-named hierarchy — root = navigation; A/B pin rows on interconnect |
| 5 | Power L→R — entry → OR/protect → rails → PG/PERST |
| 6 | Impedance-named netclasses (e.g. `85Ohm-diff_PCIe`) + DRC skew/gap awareness |
| 7 | Lane bus naming banks `PCIe_x16.Ln.TX±/RX±` |
| 8 | CEM hygiene — A/B rows, CEM names, keepouts on Cmts/Dwgs not silk |
| 9 | Lab-readable power silk — short tokens, polarity, rev |
| 10 | Gallery — hero + IO map + stackup + sch PDF; short README |

**Skip:** proprietary cable-riser artwork; openPCIE Gen2×4 switch/FPC as netlist template; un-audited `power_out` pin types; forced USB-PD/multi-OR onto J1/J4; heavy EMS video dumps in customer README; **incomplete MU CEM symbol swap** (`PCIe_CEM_x16_MU_x8elec`); hollow U1–U4 reading-map sidebar as product art.

## Paper and frame

- Use a consistent paper size (A3 or A2 for dense interconnect; A4 only for sparse sheets).
- Keep **all** symbols, wires, net labels, and notes **inside** the drawing frame with ≥5 mm margin from the border.
- Title block: company **TeinkBR**, product **PCIe Active Backplane**, sheet name, revision, date.
- Revision history table on interconnect sheets when space allows; **title rev = root history top**.
- No off-frame content.

### A3 fill target (sheets 10 / 20)

- Prefer **fill + rebalance** over shrinking paper.
- **Ink bbox** of schematic content (exclude worksheet border, full-page background, and title-block chrome) must cover **≥55%** of paper area, **or** document a dated waive with measured % in `viz/reports/`.
- Reject corner-pack: after polish, top-left quadrant must not hold nearly all ink while mid/right stay empty (see `sch-a3-page-composer`).
- Owner agent: `sch-page-composer`.

### Annotation budget

- **Sheet 10:** ≤**2** power-story text blocks (no duplicate L→R banners); couple domain labels to outlets.
- **Sheet 20:** ≤**3** loud notes (Tx↔Rx + RC-perspective counts as one; quiet commission/status; optional SI pointer). Geometry must read louder than red/blue prose.
- Skill: `sch-annotation-budget`.

## Connector / pin presentation (sheet 20) — SCH-08/09

- CEM ×16 bodies: present **A-row and B-row** clearly; pin numbers readable (pin encyclopedia density).
- Place **net labels at pins** (not only at a distant bus stub); lanes **0–15**.
- Group lanes in banks (0–3, 4–7, 8–11, 12–15) with **4 visible bank headers**; consistent vertical pitch.
- Sideband group (REFCLK / PERST / power) visually separated from high-speed banks.
- **One permanent loud Tx↔Rx role-swap note** + explicit **RC-perspective** annotation (CEM Tx at one seat is Rx at the other; do not follow card-module naming blindly); total loud notes on this sheet ≤**3** (annotation budget).
- **Remove** hollow free-text U1–U4 “CEM MULTI-UNIT READING MAP” sidebar.
- Spread J2/J3 + banks across A3 (page composer); do not leave the encyclopedia corner-packed.
- Keep stock `Bus_PCI_Express_x16` — **do not** swap incomplete `PCIe_CEM_x16_MU_x8elec`.
- No overlapping stacked free-text on pin rows; **0** `P3: orthogonalized` agent strings.
- Root sheet = navigation only; A/B pin rows belong on interconnect, not the root.

## Power (sheet 10) — SCH-07

- Draw dual-feed **left → right**: entry (J1 brick + J4 aux) → OR/protect → rails → PG/PERST.
- **Single** primary L→R reading map; **≤2** power-story text blocks (no duplicate banners).
- Label domains distinguishable: raw/aux 12 V, `VIN_12V`, slot 12 V, slot 3.3 V.
- Lab-readable power silk tokens (`+12V`, polarity); aux isolation called out in notes.
- **0** `P3: orthogonalized` agent strings on the customer sheet.
- Do not force USB-PD / multi-OR triad onto the J1/J4 brick+aux product.

## Hierarchy

- Customer SoT = hierarchical root + child sheets — **not** the flat archival mega-sheet.
- Sheet symbols on the root must match child filenames and titles.
- Rev B has no stub sheets: FMC1/FMC2 are populated carrier sites (`docs/FMC_CARRIER_revB.md`). Any future stub sheet must carry a clear demotion banner.
- CEM hygiene: A/B rows, CEM pin names; keepouts on Cmts/Dwgs not silk; re-type pins for backplane ERC.

## Brochure hero (gallery #1 — presentation only)

- **Allowed:** standalone A1 composite at `hardware/pcie_active_backplane_x16/brochure/50_product_brochure_A1.kicad_sch` as the gallery **hero** product story.
- **Must stay out of hierarchy:** do **not** add a sheet symbol on `00_hierarchical_root`; brochure is **not** electrical SoT / netlist / fab authority.
- Loud banner: **PRESENTATION ONLY — electrical SoT = hierarchical sheets 10 / 20 / 25**.
- Region map ~30 / 45 / 25: power L→R · RC↔EP bank stubs + Tx↔Rx (RC-perspective) · REFCLK/PERST callouts.
- Mandatory callouts: Tx→Rx cross · AC-cap on TX · REFCLK 100 MHz HCSL (no multi-drop) · PERST# · +12V/+3.3V/GND · permanent NOT ELECTRICAL SoT stamp.
- Diagrammatic CEM silhouettes / bank stubs OK; **no** incomplete MU CEM; **no** hollow U1–U4 reading map; **no** ADT/R33*/CPR clone.
- Gallery: hero PNG/PDF = brochure; `sch_00_root` = hierarchy map (not product story).
- MCP on brochure only: cosmetic ≥80 + `sch_visual_qa` + content-bbox export QA. **Deny** as brochure pass: `project_quality_gate*`, connectivity_gate, pcb_transfer, hier ERC on brochure. Hier root ERC must remain **0**.
- Citations: `docs/research/BROCHURE_SCHEMATIC_SOURCES.md`; skill `pcie-backplane-brochure-drawing`; agent `brochure-schematic-drafter`.

## Mandatory MCP visual excellence loop (not CLI-only)

CLI export / brand OCR is an adjunct — **not** a substitute for MCP loops.

1. `kicad_set_project` with the sheet under edit — **absolute path to the named child** (`mcp-sch-score-filter`). Ignore flat archival mega-sch for customer SoT scores.  
2. `sch_cosmetic_score` — target ≥80 (stretch 85); fix worst category first.  
3. Cosmetic fixers (`sch_align_to_grid`, `sch_straighten_wires`, `sch_resolve_label_overlaps`, …): require `connectivity_preserved=true` before `apply=true`.  
4. `sch_render_png` / `sch_render_visual_diff` when available → re-score.  
5. `sch_visual_qa` — no blocking overlap / off-sheet (or waived with cite) — **SCH-04/05**.  
6. Hierarchical `run_erc` on `00_hierarchical_root` — **0 errors** — **SCH-11**.  
7. Export PDF/PNG; `schematic-export-qa` PASS (brand ban clean).

Do **not** claim SI/lab PASS or CEM cert from drawing polish.

## Before export

1. Hierarchical ERC on customer root (0 errors for release intent).  
2. MCP `sch_visual_qa` + `sch_cosmetic_score` gates met (or `no_change` residuals listed).  
3. Export PDF/PNG with fit-to-page / proper paper; reject blanks.  
4. Export QA must reject OCR/filename banners containing banned brands.  
5. Do **not** claim SI/lab PASS or CEM cert from drawing polish.

## Related

- `docs/research/VISUAL_EXCELLENCE_SOURCES.md` — citations + SCH-*/PCB-* checklist
- `docs/research/BROCHURE_SCHEMATIC_SOURCES.md` — brochure peer + standards index
- `docs/PCB_LAYOUT_CONSTRAINTS.md` — copper / silk / SI documentation
- `agent/skills/pcie-backplane-schematic-drawing/SKILL.md`
- `agent/skills/pcie-backplane-brochure-drawing/SKILL.md`
- `agent/skills/pcie-backplane-pcb-silk/SKILL.md`
- `agent/skills/sch-a3-page-composer/SKILL.md`
- `agent/skills/sch-pin-encyclopedia-layout/SKILL.md`
- `agent/skills/sch-annotation-budget/SKILL.md`
- `agent/skills/mcp-sch-score-filter/SKILL.md`
- `agent/agents/schematic-industrial-drafter.md`
- `agent/agents/sch-page-composer.md`
- `agent/agents/brochure-schematic-drafter.md`
- `agent/rules/schematic-export-qa.mdc`
