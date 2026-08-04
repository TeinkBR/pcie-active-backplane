---
name: pcie-backplane-brochure-drawing
description: >-
  Draw the TeinkBR PCIe Active Backplane A1 gallery-hero brochure schematic
  (presentation-only, not electrical SoT). Region map power/interconnect/REFCLK,
  mandatory CEM callouts, IP fence, MCP cosmetic≥80 + visual QA + export QA.
  Never link into hierarchical root; never run project_quality_gate as brochure pass.
---

# PCIe Backplane Brochure Drawing

## Purpose

Produce a **standalone A1** brochure schematic that tells the full product story on one page for the gallery **hero**. Hierarchical sheets `10` / `20` / `25` remain electrical SoT.

**Path:** `hardware/pcie_active_backplane_x16/brochure/50_product_brochure_A1.kicad_sch`

## Hard rules

1. Banner: **PRESENTATION ONLY — electrical SoT = hierarchical sheets 10 / 20 / 25**
2. **Do not** add a sheet symbol on `00_hierarchical_root`
3. Brand: **TeinkBR** only — ban MatriQ / ADT / R33* / FireBird / AXKU15 on public surfaces
4. Diagrammatic OK; **no** incomplete MU CEM; **no** hollow U1–U4 reading map; **no** ADT/CPR Gerber clone
5. No SI/lab PASS or CEM cert language on the art

## Region map (~30 / 45 / 25)

| Region | Content |
|--------|---------|
| Left ~30% | Power L→R: J1 + J4 → protect/OR → switches → bucks → `SLOT_RC_*` / `SLOT_EP_*` |
| Center ~45% | J2 RC ↔ J3 EP bank stubs 0–15; Tx↔Rx + **RC-perspective** |
| Right ~25% | REFCLK 100 MHz HCSL Option A + PERST# + PG footnote |

## Mandatory callouts

Tx→Rx / RC-perspective · AC-cap on TX · REFCLK 100 MHz HCSL no multi-drop · PERST# · +12V/+3.3V/GND · **NOT ELECTRICAL SoT** stamp

## MCP loop (brochure only)

1. `kicad_set_project` absolute path; `output_dir` inside `.kicad-mcp/`
2. `sch_cosmetic_score` ≥ **80** (stretch **85**) or fixers `no_change` + residuals
3. `sch_visual_qa` PASS (or waived with cite)
4. Export PNG/PDF → `viz/img/sch_brochure_product.png`, `viz/pdf/brochure_product_A1.pdf`
5. Content-bbox export QA via `viz/reports/run_export_qa.py` (include brochure)
6. Re-confirm hier root ERC still **0**

**Deny as pass criteria:** `project_quality_gate*`, connectivity_gate, pcb_transfer, hier ERC on brochure.

## Related

| Artifact | Role |
|----------|------|
| `docs/research/BROCHURE_SCHEMATIC_SOURCES.md` | Peer + standards citation index |
| `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md` | Brochure hero section |
| `brochure-schematic-drafter` agent | Proactive gallery-hero drafter |
| `pcie-backplane-schematic-drawing` | Hierarchical SoT drawing skill |

## Acceptance

- A1 brochure exists; PRESENTATION banner; not linked from hier root
- Regions power + interconnect + REFCLK/PERST present; brand ban clean
- Cosmetic ≥80 + export QA content-bbox PASS
- Gallery hero points to brochure; hier ERC still 0
