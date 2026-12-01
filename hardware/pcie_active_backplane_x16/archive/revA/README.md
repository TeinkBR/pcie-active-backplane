# Rev A archive

Rev A design files, moved here unchanged at the start of rev B (2026-12-01). They are kept for reference only and are not part of the rev B project.

| File | What it was |
|---|---|
| `pcie_active_backplane_x16_flat.kicad_sch` | Flat "archival mega-sheet". 261 ERC violations (169 errors); missing lanes. |
| `sheets/00_hierarchical_root.kicad_sch` + children | Rev A hierarchy. The root had no sheet pins and exported a 0-part netlist. |
| `pcie_active_backplane_x16_4layer.*` | Rev A 4-layer PCB/project (119 DRC violations, 170 unconnected; see `reports/baseline/`). |

Rev B is generated from `tools_revb/design.py` by `tools_revb/gen_sch.py`.
