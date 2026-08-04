# KiCad MCP Pro — Failure Analysis (Visual Excellence Op)

**Date:** 2026-08-04  
**SoT:** `hardware/pcie_active_backplane_x16/`  
**Server:** `user-kicad-mcp-pro` (profile `agent_full`, experimental tools off)  
**Method:** Reproduce failing calls with GetMcpTools + CallMcpTool; compare to hier CLI ERC.

---

## Root-cause table

| # | Failure | Symptom | Root cause | Recommended args / layout |
|---|---------|---------|------------|---------------------------|
| 1 | Relative `kicad_set_project` paths | `Project directory does not exist` when `project_dir=hardware/...` | Paths resolved against MCP CWD / home, not the publish repo | Always pass **absolute** `project_dir`, `pcb_file`, `sch_file`, `output_dir` |
| 2 | Relative `pcb_file` / `sch_file` with abs `project_dir` | Resolves to `/Users/jingyili/pcie_….kicad_pcb` and `/Users/jingyili/sheets/00_….kicad_sch` | Relative sch/pcb are **not** joined to `project_dir`; they resolve under `$HOME` | Never use relative sch/pcb — absolute only |
| 3 | `schematic_connectivity_gate` false **BLOCKED** | Claims children missing as `10_power_entry.kicad_sch` while Sheetfile is `sheets/10_…` and hier ERC is 0 | MCP joins `dirname(hier_root) + Sheetfile` → looks under `sheets/sheets/<child>` which does not exist. KiCad resolves `sheets/…` from **project root** (ERC 0) | Keep Sheetfile as `sheets/<child>.kicad_sch`. Treat connectivity BLOCK as **tooling**. Authority = hier `run_erc` / CLI ERC |
| 4 | `sheets/sheets/` mirror “fix” | Unblocks connectivity (BLOCKED→FAIL with real page stats) but **CLI/MCP ERC → ~580** | Mirrors make KiCad load children via parent-relative `sheets/sheets/…` and break hierarchy contracts | **Do not ship** `sheets/sheets/` mirrors. Document only |
| 5 | Basename Sheetfile rewrite | Changing Sheetfile to bare basename → ERC ~580 | Breaks KiCad’s project-root path resolution for this tree | Do not rewrite Sheetfiles without ERC proof |
| 6 | Cosmetic / visual pollution | Overall `sch_cosmetic_score` ≈ **17** even when sheet 10=97 / 20=100 | Always scores archival flat `pcie_active_backplane_x16.kicad_sch` alongside active sch | Filter by **filename**. Bind `sch_file` to the absolute child for per-sheet loops |
| 7 | Missing cosmetic fixers | No `sch_align_to_grid`, `sch_fix_readability`, `pcb_fix_readability` in this profile | Tools not exported (or experimental off) | Sexpr / silk edits + re-score; never claim fixer applied |
| 8 | `sch_render_png` | Absolute `output_file` → CONFIGURATION_ERROR; relative → needs CairoSVG+Pillow | Render extras not installed in MCP env | `kicad-cli sch export svg` (+ convert). Optional: `uv sync --all-extras` on MCP host |
| 9 | `pcb_transfer_quality_gate` | BLOCKED (“no named pad nets”) on hier root; FAIL with nonsense nets when children load | Netlist extract / hierarchy naming mismatch vs PCB named nets | Do **not** auto `pcb_sync_from_schematic`. Trust PCB nets + ERC0 |
| 10 | Full `project_quality_gate` | BLOCKED/FAIL cascades from #3 + DRC residuals + placement 0 + parity (H1–H4 mechanical) | Mix of tooling BLOCK + intentional CEM/waived DRC | Hard stop: ERC0 + customer-sheet visual PASS + documented waivers — not full gate PASS |

---

## Recommended project bind (copy-paste)

```text
project_dir = /…/hardware/pcie_active_backplane_x16
pcb_file    = /…/hardware/pcie_active_backplane_x16/pcie_active_backplane_x16_4layer.kicad_pcb
sch_file    = /…/hardware/pcie_active_backplane_x16/sheets/00_hierarchical_root.kicad_sch   # ERC / gates
            | /…/sheets/10_power_entry.kicad_sch                                           # per-sheet cosmetics
            | /…/sheets/20_pcie_interconnect.kicad_sch
output_dir  = /…/hardware/pcie_active_backplane_x16/.kicad-mcp
```

Sibling `viz/` as `output_dir` was accepted in this session, but keep MCP artifacts **inside** `.kicad-mcp/` for consistency with prior agents and gitignore.

---

## Tool availability notes (this session)

| Tool | Result |
|------|--------|
| `kicad_set_project` | Works with absolute paths only |
| `run_erc` (hier root) | **PASS — 0** |
| `schematic_connectivity_gate` | **BLOCKED** (false missing-child) |
| `sch_cosmetic_score` sheet 10 / 20 | **97 / 100** (filter archival) |
| `sch_visual_qa` sheet 10 / 20 | **PASS** (empty findings on named files) |
| `sch_render_png` | FAIL (CairoSVG/Pillow) — CLI SVG OK |
| `pcb_visual_qa` | WARN (off-board H1/J1/J2/J3 — CEM waiver) |
| `pcb_score_placement` | 0/100 (CEM/placement residuals) |
| `run_drc` | ~119 violations; `silk_over_copper` absent; power `tracks_crossing`=5 waived |
| `project_quality_gate` | BLOCKED/FAIL — aspirational |
| `sch_align_to_grid` / `*_fix_readability` | **Not present** |

---

## Layout guidance for future MCP-friendly hierarchy

Long-term options (not applied this round — preserve ERC0 SoT):

1. Move hier root to **project root** and keep Sheetfile `sheets/<child>.kicad_sch` so MCP `dirname(root)+Sheetfile` resolves correctly **and** KiCad stays consistent.  
2. Or upstream MCP: resolve Sheetfile like KiCad (project-relative when path has a directory component).  
3. Until then: **waive** connectivity BLOCK; never invent junctions / sync from the suggested remediations.

---

*Evidence: this session’s MCP calls; `viz/reports/design_review_baseline.md`; `viz/reports/visual_excellence_phase3.md`.*
