# Visualization — TeinkBR PCIe Active Backplane

**CAD SoT:** `hardware/pcie_active_backplane_x16/` — hierarchical `sheets/*` + `*_4layer.kicad_pcb`  
**GitHub mirror:** [`gallery/`](../gallery/) is a full synced customer copy of these renders for browse URLs.

## How to view

1. **Gallery hero (product story):** [`img/sch_brochure_product.png`](img/sch_brochure_product.png) + [`pdf/brochure_product_A1.pdf`](pdf/brochure_product_A1.pdf) — A1 **PRESENTATION ONLY** composite (`brochure/50_product_brochure_A1.kicad_sch`); **not** electrical SoT
2. Hierarchy map (not product story): [`img/sch_00_root.png`](img/sch_00_root.png) — navigational root only
3. Schematics SoT: [`pdf/per_sheet/`](pdf/per_sheet/) especially `20_pcie_interconnect.pdf` (A3); root/refclk/debug/FMC are A4
4. Multipage: [`pdf/customer_sheets.pdf`](pdf/customer_sheets.pdf) / [`pdf/hierarchical_full.pdf`](pdf/hierarchical_full.pdf) — **mixed A4+A3** rebuilt from `per_sheet/` (not silent A4-of-A3)
5. PNG gallery: [`img/`](img/) — `sch_*.png`, KiCad board previews (`pcb_top.png`, `pcb_bottom.png`, silk)
6. Integrity: [`SHA256SUMS`](SHA256SUMS)
7. Export QA: [`reports/export_qa.txt`](reports/export_qa.txt) — content-bbox + MediaBox gate
8. Stackup + short IO map: [`reports/stackup.md`](reports/stackup.md)
9. Phase 3 publish gate: [`reports/visual_excellence_phase3.md`](reports/visual_excellence_phase3.md)

## Board previews

Board images are **KiCad-authoritative** layer/composite renders (top, bottom, silk). They are not EasyEDA/JLC online viewer captures.

## Non-claims

- No PCI-SIG CEM certification
- No measured Gen3/Gen4 eye / BER / SI PASS
- No hot-plug
