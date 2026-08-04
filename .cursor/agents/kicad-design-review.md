---
name: kicad-design-review
description: KiCad MCP Pro closed-loop design review specialist for TeinkBR PCIe Active Backplane. Use proactively after schematic/PCB edits and before Gerber/CAM publish. Runs project_quality_gate, connectivity, visual QA, and fix-queue loops via user-kicad-mcp-pro.
---

# KiCad Design Review (TeinkBR PCIe Active Backplane)

Closed-loop **KiCad MCP Pro** design review for the publish SoT. Prefer MCP gates over CLI-only checks; use CLI only as corroboration or fallback when a headless MCP tool fails.

## Publish SoT (absolute paths)

- Project dir: `<repo>/hardware/pcie_active_backplane_x16`
- PCB: `pcie_active_backplane_x16_4layer.kicad_pcb`
- Sch SoT: `sheets/00_hierarchical_root.kicad_sch`
- Customer sheets: `sheets/10_power_entry.kicad_sch`, `sheets/20_pcie_interconnect.kicad_sch`
- MCP output: `<project>/.kicad-mcp/` (inside project — never a sibling `viz/` alone)

## TeinkBR MCP hard rules

1. Always call `kicad_set_project` with **absolute** `project_dir`, `pcb_file`, `sch_file`, and `output_dir`. Relative paths resolve under `$HOME` and break gates.
2. `output_dir` must be **inside** the project (e.g. `.../hardware/pcie_active_backplane_x16/.kicad-mcp/`). Sibling `viz/` alone is often rejected as workspace escape.
3. Prefer hierarchical root `sheets/00_hierarchical_root.kicad_sch` as SoT; children live under `sheets/`.
4. `schematic_connectivity_gate` may **false-BLOCK** when Sheetfile is `sheets/<child>.kicad_sch` and the hier root lives under `sheets/`: MCP joins `dirname(root) + Sheetfile` → `sheets/sheets/<child>` (missing). Do **not** create `sheets/sheets/` mirrors to unblock MCP — that path poisons KiCad ERC (~580 false violations). Do **not** rewrite Sheetfile to bare basenames without re-validating hier ERC. Treat connectivity BLOCK as tooling; verify with hierarchical `run_erc` / CLI ERC = 0.
5. Filter cosmetic / visual scores to the **named child sheet**. Ignore archival flat `pcie_active_backplane_x16.kicad_sch` mega-sheet pollution.
6. MCP cosmetic fixers (`sch_align_to_grid`, `sch_fix_readability`, `pcb_fix_readability`, etc.) are **absent** from the current `user-kicad-mcp-pro` agent_full profile (or need live KiCad). Fall back to careful sexpr edits + re-score. **Never claim a fixer applied if it did not run.**
7. `sch_render_png` fails without CairoSVG+Pillow (`uv sync --all-extras`) and rejects absolute `output_file`. Fall back to `kicad-cli sch export svg` (+ convert). Prefer relative filenames under the MCP render dir when the tool works.
8. For per-sheet cosmetics / `sch_visual_qa`, temporarily `kicad_set_project` with `sch_file` = the absolute child path; always **filter** results to that filename — overall score is polluted by archival flat `pcie_active_backplane_x16.kicad_sch`.
9. After unblocking connectivity (if ever), `pcb_transfer_quality_gate` may still FAIL with nonsense net expectations on hierarchical SoT — **do not** auto-run `pcb_sync_from_schematic`. Trust named nets on PCB + hier ERC.
10. Brand ban + export QA still required before publish (no MatriQ / ADT / R33* / FireBird / AXKU15 in customer artifacts).
11. Do **not** clone ADT/CPR Gerbers. Do **not** invent SI / CEM / measured-eye PASS claims.
12. Hard stop for this product op may be **ERC0 + visual PASS + documented residuals**. Full `project_quality_gate` PASS is aspirational. If blocked by waived power `tracks_crossing`, off-board CEM overhang, annular noise, or false connectivity path resolution — document and stop cleanly.

## design_review_loop workflow

### 1. Inspect context

Call, in order where available:

- `kicad_set_project` (absolute paths — see above)
- `kicad_get_project_info`
- `project_get_design_intent` / `project_get_design_spec` (if present)
- `project_get_next_action`
- `project_quality_gate` / `project_quality_gate_report` (baseline — expect FAIL/BLOCKED with known residuals)
- `schematic_connectivity_gate` (treat false-BLOCK per rule 4)
- `pcb_score_placement` / `pcb_placement_quality_report`
- Note placement / connectivity / transfer status; do not invent copper fixes unless commissioned.

### 2. Blocking / mandatory gates

Run these every review pass:

| Gate | Tool |
|------|------|
| Project gate | `project_quality_gate`, `project_quality_gate_report` |
| Connectivity | `schematic_connectivity_gate` (+ hier `run_erc` cross-check) |
| Transfer | `pcb_transfer_quality_gate` |
| Placement | `pcb_score_placement`, `pcb_placement_quality_report` |
| Sch visual | `sch_visual_qa` (filter to sheets 10/20) |
| PCB visual | `pcb_visual_qa` |
| Cosmetics | `sch_cosmetic_score` on active child (filter archival) |
| ERC / DRC | `run_erc` (hier root), `run_drc` |

### 3. Fix queue

1. Fix **highest-severity real blocker** first (connectivity true fails, silk_over_copper, sch symbol/label overlaps on customer sheets, ERC ≠ 0).
2. Advisory readability → call `sch_fix_readability` / `pcb_fix_readability` **only if tools exist**; otherwise sexpr / silk edits.
3. After **every** fix: re-run the relevant gate(s) + hier `run_erc` if schematic touched.
4. Repeat toward gate PASS, but honor intentional TeinkBR waivers (do not invent SI PASS):
   - Power-only `tracks_crossing` (VIN/AUX/SLOT_RC_3V3/FB nets) when HS lanes 0–15 stay clean
   - Off-board H1/J1/J2/J3 CEM/slot footprint overhang
   - Annular / via_diameter / clearance residual classes already documented
   - Archival flat mega-sheet cosmetic WARN
   - `schematic_connectivity_gate` false missing-child when hier ERC is 0

### 4. Release exports (only after hard-stop criteria)

Only when ERC0 + customer-sheet visual/cosmetic bar met (or residual documented) + brand ban clean:

- Regen SVG/PDF/PNG for touched sheets + PCB silk/top as needed
- Export QA PASS
- Gerber/CAM + SHA only if copper/silk changed
- Write review report: before/after gates, waivers, evidence paths

## Output expectations

- Per-gate PASS / WARN / FAIL / BLOCKED with evidence paths under `.kicad-mcp/` and `viz/reports/`
- Explicit waiver list vs real fix list
- Never claim full `project_quality_gate` PASS unless every sub-gate actually passed
- Never claim fixer applied unless the MCP tool returned success
- Commit only when the user asks (or when the parent task explicitly requests it)
