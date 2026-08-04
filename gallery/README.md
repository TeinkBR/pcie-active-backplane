# Gallery — GitHub preview mirror of `viz/`

**CAD SoT:** `hardware/pcie_active_backplane_x16/` — hierarchical `sheets/*` + `*_4layer.kicad_pcb`  
**Render SoT:** [`viz/`](../viz/) — this `gallery/` tree is a **full synced customer mirror** for GitHub browsing (not a symlink).

## How to view

1. Schematics (correct paper per sheet): [`pdf/per_sheet/`](pdf/per_sheet/) — A4 root/refclk/debug/FMC; **A3** `10_power_entry` / `20_pcie_interconnect`
2. Multipage bundle: [`pdf/customer_sheets.pdf`](pdf/customer_sheets.pdf) (= [`hierarchical_full.pdf`](pdf/hierarchical_full.pdf)) — **mixed A4+A3** pages rebuilt from `per_sheet/` (not a silent A4 dump of A3 children)
3. PNG gallery: [`img/`](img/) — `sch_*.png`, KiCad board previews (`pcb_top.png`, `pcb_bottom.png`, silk)
4. Integrity: [`SHA256SUMS`](SHA256SUMS)
5. Export QA: [`reports/export_qa.txt`](reports/export_qa.txt) must read **EXPORT_QA PASS** (content-bbox)

## Board previews

Board images are **KiCad-authoritative** layer/composite renders (top, bottom, silk). They are not EasyEDA/JLC online viewer captures.

## Non-claims

- No PCI-SIG CEM certification
- No measured Gen3/Gen4 eye / BER / SI PASS
- No hot-plug
