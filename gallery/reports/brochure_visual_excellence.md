# Brochure visual excellence (2026-08-04)

- Artifact: `hardware/pcie_active_backplane_x16/brochure/50_product_brochure_A1.kicad_sch` (A1, PRESENTATION ONLY)
- Isolated project: `brochure/brochure_product_A1.kicad_pro` (excludes archival flat mega-sch)
- `sch_cosmetic_score`: **100** (PASS)
- `sch_visual_qa`: **PASS**
- Export QA: **PASS** (`viz/reports/export_qa.txt`) — brochure SVG exported with `--exclude-drawing-sheet` because KiCad default A1 worksheet strokes overflow MediaBox ~16 mm (content itself inset-clean)
- Hier ERC on `00_hierarchical_root`: **0** (unchanged; brochure not linked)
- Hero: `viz/img/sch_brochure_product.png`, `viz/pdf/brochure_product_A1.pdf`
