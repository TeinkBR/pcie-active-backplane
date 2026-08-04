# Design Review Loop — Rework Pass

**Date:** 2026-08-04  
**Agent:** `kicad-design-review` (created this pass)  
**SoT:** `hardware/pcie_active_backplane_x16/`  
**Hard stop:** ERC0 + customer-sheet visual PASS + documented residuals (not full `project_quality_gate` PASS)

---

## Before → after (this pass)

| Gate / check | Before (baseline / phase3) | After rework pass | Delta |
|--------------|----------------------------|-------------------|-------|
| Hier `run_erc` | PASS — 0 | PASS — 0 (MCP + CLI) | Held |
| Sheet 10 cosmetic | 97 (phase3) | **97** (filter archival) | Held |
| Sheet 20 cosmetic | 100 | **100** | Held |
| Sheet 10 `sch_visual_qa` | PASS | **PASS** | Held |
| Sheet 20 `sch_visual_qa` | PASS | **PASS** | Held |
| `pcb_visual_qa` | WARN (CEM off-board) | WARN (H1/J1/J2/J3) | Held — waiver |
| `pcb_score_placement` | 0/100 | 0/100 | Held — out of scope |
| `run_drc` | ~121; silk_over_copper fixed in phase3 | ~119; no silk_over_copper; power tracks_crossing=5 | Held residuals |
| `schematic_connectivity_gate` | BLOCKED (false missing-child) | **BLOCKED** (same) | Tooling — waived |
| Connectivity with experimental `sheets/sheets/` mirrors | n/a | Temporarily BLOCKED→FAIL then **ERC ~580** | **Reverted** — do not ship |
| Basename Sheetfile experiment | n/a | ERC ~580 | **Reverted** |
| `pcb_transfer_quality_gate` | BLOCKED | BLOCKED (hier root) / FAIL if children forced | Tooling — do not sync |
| `project_quality_gate` | BLOCKED | BLOCKED/FAIL | Aspirational — stop cleanly |
| `sch_render_png` | often failed | FAIL (CairoSVG/Pillow); CLI SVG OK | Documented fallback |
| Brand / export QA | PASS | Not re-exported (no CAD publish change) | Held |

**CAD net:** no customer-sheet or PCB content edits this pass (experiments reverted). Hier ERC remains **0**.

---

## Loop actions taken

1. Created `kicad-design-review` subagent (publish `.cursor/agents/`, `agent/agents/`, monorepo `.cursor/agents/`).  
2. Bound project with absolute paths; reproduced relative-path `$HOME` bug.  
3. Ran blocking gates: quality gate / report, connectivity, transfer, placement score/report, sch/pcb visual QA, cosmetic scores, ERC, DRC.  
4. Highest-severity **tooling** blocker = connectivity false-BLOCK. Safe layout experiments (root basenames, `sheets/sheets/` mirrors) unblocked MCP but **broke ERC** → fully reverted.  
5. Confirmed customer sheets still meet visual excellence bar (10: 97+PASS, 20: 100+PASS).  
6. Documented intentional waivers; stopped without chasing full gate PASS or SI claims.

---

## Intentional waivers (unchanged)

- Power-only `tracks_crossing` (5) — HS lanes 0–15 clean  
- Off-board CEM/slot footprints H1/J1/J2/J3  
- Annular / via_diameter / clearance residual classes  
- Archival flat mega-sheet cosmetic WARN  
- `schematic_connectivity_gate` false missing-child while hier ERC = 0  
- Placement score 0 / footprint parity H1–H4 mechanical  
- No SI / CEM / measured-eye PASS

---

## Did the rework improve any gate?

| Improved? | Detail |
|-----------|--------|
| **Process / tooling clarity** | Yes — absolute bind recipe, archival filter, render fallback, forbidden mirror/basename “fixes” |
| **Customer visual / ERC hard stop** | Already PASS post–phase 3; **held**, not further improved |
| **`project_quality_gate` / connectivity** | No durable PASS — false-BLOCK remains without breaking ERC |
| **CAD quality** | No net CAD change this pass |

---

## Evidence

- Analysis: `viz/reports/mcp_failure_analysis.md`  
- Prior: `viz/reports/design_review_baseline.md`, `viz/reports/visual_excellence_phase3.md`  
- MCP ERC: `hardware/pcie_active_backplane_x16/.kicad-mcp/erc_report.json` (0)  
- CLI ERC: `.kicad-mcp/erc_clean.json` (0)  
- Agent: `.cursor/agents/kicad-design-review.md`

---

*End rework — stop cleanly at ERC0 + visual PASS + documented MCP residuals.*
