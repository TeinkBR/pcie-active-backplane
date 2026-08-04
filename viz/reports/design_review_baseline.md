# Design Review Baseline — Visual Excellence Op

**Date:** 2026-08-04  
**SoT:** `matriq-pcie-active-backplane/hardware/pcie_active_backplane_x16/`  
**PCB:** `pcie_active_backplane_x16_4layer.kicad_pcb`  
**Sch root:** `sheets/00_hierarchical_root.kicad_sch`  
**Mode:** Report-only (no CAD edits)  
**Hard bar (this op):** cosmetic ≥80 (stretch 85); `sch_visual_qa` + `pcb_visual_qa` mandatory; hier ERC 0; brand ban; RC-perspective Tx/Rx; no incomplete MU swap. Full `project_quality_gate` PASS **not** required.

Sources: `docs/research/VISUAL_EXCELLENCE_SOURCES.md`

---

## 1. Executive verdict

| Gate | Result | Notes |
|------|--------|-------|
| Hier `run_erc` | **PASS — 0 violations** | All 6 hierarchy paths clean |
| `sch_cosmetic_score` sheet 10 | **58 / 100** — FAIL vs ≥80 | Worst: **grid** |
| `sch_cosmetic_score` sheet 20 | **18 / 100** — FAIL vs ≥80 | Worst: **readability** |
| `sch_visual_qa` sheet 10 | **WARN** | C4↔U6 symbol overlap |
| `sch_visual_qa` sheet 20 | **WARN** | Label overlaps; many off-sheet lane labels (10–15); J2 body OOB |
| `pcb_visual_qa` | **WARN** | Off-board H1/J1/J2/J3 (slot FP geometry); body-overlap INFO |
| `pcb_score_placement` | **0 / 100** | Hard fails: overlaps, outside-board, decoupling distance |
| `run_drc` | **121 violations**; `shorting_items=0` | Expected residual class |
| `schematic_connectivity_gate` | **BLOCKED (tooling)** | False missing-child; see §5 |
| `project_quality_gate` / `_report` | **BLOCKED** | Cascades from connectivity + PCB/DFM residuals |
| `project_get_next_action` | Suggests connectivity / transfer tools | Do not chase full gate PASS this round |
| SI impedance / length MCP tools | **Stretch — not run** | Non-blocking; length report already in `viz/reports/lane_length_skew.md` |

**Op acceptance gap:** Sheets 10/20 are **below** cosmetic ≥80 and have `sch_visual_qa` WARNs. Hier ERC already meets SCH-11.

---

## 2. Baseline cosmetic / visual scores (per-sheet)

MCP also pollutes each call with flat archival `pcie_active_backplane_x16.kicad_sch` (score ~17). **Ignore archival** for this op — customer SoT is hierarchical children only.

| Sheet | File | Paper | Cosmetic | Worst category | Penalties (top) | Visual QA |
|-------|------|------:|---------:|----------------|-----------------|-----------|
| 10 Power | `sheets/10_power_entry.kicad_sch` | A3 420×297 | **58** | grid | grid 24, readability 15, layout_balance 3 | WARN — C4/U6 overlap |
| 20 Interconnect | `sheets/20_pcie_interconnect.kicad_sch` | A3 420×297 | **18** | readability | readability 214, grid 24, wiring 18 | WARN — overlaps + off-sheet labels 10–15 |
| 00 Root (ref) | `sheets/00_hierarchical_root.kicad_sch` | — | **100** (from quality_gate cosmetics) | none | — | not re-scored this pass |
| Flat archival | `pcie_active_backplane_x16.kicad_sch` | A4 | **17** | readability | ignore — not customer PDF | WARN (many offsheet) |

### Sheet 10 findings (MCP)

- Symbol overlap: **C4 / U6** (~1.0 mm²)
- Off-grid labels: `VIN_12V`, `SLOT_RC_12V`, `SLOT_EP_12V`, `SLOT_RC_3V3`, `SLOT_EP_3V3`, …
- Density: all 19 symbols in one quadrant (layout_balance INFO)
- Agent string still present: `P3: orthogonalized 25 wire segment(s) — presentation only`
- ≥4 redundant L→R / dual-feed power-story text blocks (SCH-07 wants ≤2)

### Sheet 20 findings (MCP)

- Label/text overlap: `PCIE_TX0_P` ↔ `SLOT_RC_12V`
- **Off-sheet labels:** `PCIE_TX/RX10–15` ± (negative Y) — blocking readability
- Off-sheet symbol: **J2** body reported outside A3 frame
- Diagonal wires: 33+ segments (INFO)
- Hollow **CEM MULTI-UNIT READING MAP** / U3–U4 sidebar still present (remove — SCH-08/09)
- Tx↔Rx loud note **present**; explicit **“host (RC) perspective”** wording **missing**
- Agent string: `P3: orthogonalized 38 wire segment(s) — presentation only`
- Do **not** swap `PCIe_CEM_x16_MU_x8elec` (incomplete — B2 forbidden)

---

## 3. ERC / DRC / PCB visual

### ERC (hier)

```
run_erc → PASS, 0 violations
Sheets: / · Power Entry · PCIe Interconnect · Debug TPs · REFCLK HCSL · FMC FUTURE STUB
Report: hardware/.../.kicad-mcp/erc_report.json
```

### DRC (`run_drc` + prior `viz/reports/drc.json`)

| Type | Count | Op posture |
|------|------:|------------|
| annular_width | 32 | Residual — document |
| via_diameter | 32 | Residual — document |
| clearance | 28 | Residual — document |
| copper_edge_clearance | 11 | Residual — document |
| courtyards_overlap | 7 | Residual / CEM FP |
| **tracks_crossing** | **5** | Power-only — **waiver** unless easy fix |
| invalid_outline | 3 | Residual |
| via_dangling | 1 | Residual |
| silk_edge_clearance | 1 | `J2 RC` text |
| **silk_over_copper** | **1** | **`J2 RC` on F.SilkS** — PCB Silk agent |
| **shorting_items** | **0** | OK |

**Power `tracks_crossing` nets:**

1. `VIN_12V` × `VIN_RAW` (F.Cu)  
2. `GND` × `AUX_OR_OUT` (F.Cu)  
3. `SLOT_RC_3V3` × `Net-(U4-BOOT)` (B.Cu)  
4. `Net-(U4-FB)` × `SLOT_RC_3V3` (B.Cu)  
5. `AUX_OR_OUT` × `VIN_12V` (F.Cu)  

HS lanes 0–15: keep `tracks_crossing` = 0 (already met per prior refine).

### `pcb_visual_qa`

- Status: **WARN**
- Off-board: H1, J1, J2, J3 (known CEM/slot envelope geometry)
- Body-overlap INFO: J2/J3 courtyard vs nearby parts (C5/C10/L1/…) — confirm via DRC courtyards

### `pcb_score_placement`

- Score **0/100**; hard fails include outside-board connectors, courtyard-style overlaps, decoupling distance for U4/U5/U6, J4 edge distance. **Out of silk-agent scope** unless commissioned copper — document only this round.

---

## 4. Project quality gate summary

`project_quality_gate` / `project_quality_gate_report` → **BLOCKED**

| Sub-gate | Status |
|----------|--------|
| Schematic (ERC) | PASS |
| Schematic connectivity | BLOCKED (path resolution — §5) |
| Pre-sync | FAIL (cascades) |
| Schematic cosmetics | WARN (archival 17; root 100) |
| PCB | FAIL (121 DRC) |
| Placement | FAIL (score 0) |
| PCB transfer | BLOCKED (no named pad nets export under current sch binding) |
| Manufacturing (JLCPCB) | FAIL (DRC + unconnected 170) |
| Footprint parity | FAIL (PCB-only refs: D3, F2, H1–H4, J4, U6 vs scanned sch set) |

`project_get_next_action`: blocked on connectivity / transfer tooling — **do not** run `sch_add_missing_junctions` as a fake fix; children exist under `sheets/`.

---

## 5. MCP tool failures / workarounds

| Issue | Symptom | Workaround |
|-------|---------|------------|
| `output_dir` outside project | Path escapes workspace root → ERC/next_action fail | Set `output_dir` to `hardware/.../.kicad-mcp` |
| Relative `pcb_file`/`sch_file` | Resolved under `$HOME` | Pass **absolute** paths |
| `schematic_connectivity_gate` | Looks for `10_power_entry.kicad_sch` at project root; Sheetfile is `sheets/10_…` | Treat as **false BLOCKED**; hier `run_erc` proves children load |
| Cosmetic/visual QA pollution | Always scores flat archival alongside active child | Filter results to named child file only |
| SI impedance MCP | Stretch / non-blocking | Skip; use existing `lane_length_skew.md` |
| Full quality gate PASS | Not this op’s hard stop | Document residuals; stop at visual/ERC/export |

**kicad-cli adjuncts (already on disk):** `viz/reports/erc_hier.*`, `drc.json`, `export_qa.txt` PASS — useful corroboration, **not** a substitute for MCP visual loops in Phase 2+.

---

## 6. Fix queue for Phase 2 agents

### Sheet-10 Visual Excellence (`sheets/10_power_entry.kicad_sch`)

Priority → cosmetic **≥80** (stretch 85) + `sch_visual_qa` clean/waived.

1. Remove `P3: orthogonalized …` agent string (SCH-07).  
2. Collapse duplicate L→R / dual-feed banners to **≤2** power-story blocks.  
3. Fix **C4 ↔ U6** symbol overlap.  
4. `sch_align_to_grid` on off-grid rail labels (`VIN_12V`, `SLOT_*`); require `connectivity_preserved=true`.  
5. Rebalance composition (symbols crowded in one quadrant).  
6. Re-run `sch_cosmetic_score` → `sch_visual_qa` → `sch_render_png` / visual_diff.  
7. Confirm brand ban clean; title rev stays `2.1-teinkbr-x16` or bump to `2.2-visual` with root sync.

### Sheet-20 Visual Excellence (`sheets/20_pcie_interconnect.kicad_sch`)

Priority → cosmetic **≥80** + fix off-sheet lane labels.

1. Pull **lanes 10–15** labels/geometry **inside** A3 frame (major readability hit → score 18).  
2. Resolve `PCIE_TX0_P` ↔ `SLOT_RC_12V` label/text overlap; check sideband vs HS stacking.  
3. Fix J2 off-sheet / margin (≥5 mm).  
4. **Delete** hollow U1–U4 / `CEM MULTI-UNIT READING MAP` sidebar — keep stock `Bus_PCI_Express_x16` (**no MU swap**).  
5. Add **4** visible bank headers (0–3 / 4–7 / 8–11 / 12–15).  
6. Add loud **host (RC) perspective** note beside existing Tx↔Rx role-swap (SCH-08/09).  
7. Remove `P3: orthogonalized 38…` string.  
8. Orthogonalize diagonal HS wires via MCP fixers (`connectivity_preserved=true`).  
9. Loop: cosmetic ≥80 → `sch_visual_qa` → render/diff.

### PCB Silk / Dwgs (`pcie_active_backplane_x16_4layer.kicad_pcb`)

Priority → silk hygiene + `pcb_visual_qa`; copper only if low-risk.

1. Fix or waive **`silk_over_copper` / silk_edge on `J2 RC`**.  
2. Strip Dwgs debug markers: all `[P61] …` texts + `TEINKBR_DWGS_APPLIED`.  
3. Keep RC/EP / +12V polarity readable (PCB-10); brand ban (PCB-11).  
4. Re-run `pcb_visual_qa` + silk DRC classes; document off-board H1/J1/J2/J3 as CEM FP waiver if unchanged.  
5. Power `tracks_crossing` (5): **document waiver** unless trivial; do not break HS lanes 0–15.  
6. Do **not** chase placement score 0 or full quality_gate PASS.

### Integration (Phase 3 — not this agent)

- Hier ERC still 0 after edits  
- Export QA PASS + regen `viz/`  
- Optional CAM SHA if silk/copper changed  
- Capture residuals in README

---

## 7. Evidence paths

| Artifact | Path |
|----------|------|
| ERC MCP | `hardware/pcie_active_backplane_x16/.kicad-mcp/erc_report.json` |
| DRC MCP | `hardware/pcie_active_backplane_x16/.kicad-mcp/drc_report.json` |
| Prior CLI DRC/ERC | `viz/reports/drc.json`, `erc_hier.json` |
| Export QA | `viz/reports/export_qa.txt` (PASS) |
| Length/skew | `viz/reports/lane_length_skew.md` |
| This report | `viz/reports/design_review_baseline.md` |
| Citations | `docs/research/VISUAL_EXCELLENCE_SOURCES.md` |

---

*End baseline — Phase 1 Auditor complete. Hand off to parallel Phase 2 Sheet10 / Sheet20 / PCB Silk agents.*
