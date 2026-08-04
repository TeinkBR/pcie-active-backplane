# MatriQ Universal ×16 Industrial Visualization

**Date:** 2026-08-04  
**Product:** MatriQ Universal PCIe Active Backplane (dual CEM ×16, Gen3 intent)  
**CAD SoT:** `vendor/.../matriq_univ_pcie_x16/` — hierarchical `sheets/*` + `_4layer.kicad_pcb`  
**Legacy FireBird×8 fab pin (untouched):** `jlcpcb_commercial_completion.zip` SHA `ed41676f…`

---

## How to view

1. Schematics: [`pdf/per_sheet/`](pdf/per_sheet/) especially `20_pcie_interconnect.pdf`  
2. PNG gallery: [`img/`](img/) — `sch_*.png`, JLC/EasyEDA mirrors  
3. Integrity: [`SHA256SUMS`](SHA256SUMS)

---

## SoT pins

| Artifact | Pin |
|----------|-----|
| PCB | SHA-256 `f030a4068419a21b017a0d748cf6eae0673a51efd6917a48ac86661c98805080` |
| Fab zip (univ) | `jlcpcb_univ_x16_cam.zip` SHA-256 `824847af40a6c6a5f3e9d835b1773082d18c73ce9b995d1f2403fbc80d5564d9` |
| Schematic rev | `2.0-univ-x16` |
| Hier ERC | **0** (index-sheet / dual-SoT policy) |
| DRC shorts | **0** (other DRC residuals — see reports; not SI PASS) |

---

## Non-claims

- No PCI-SIG CEM certification  
- No measured Gen3/Gen4 eye / BER / SI PASS  
- No hot-plug  
- EasyEDA/JLC images are **mirror adjunct only**, not electrical SoT  

EasyEDA/JLC board Gerber mirror: **EXECUTED** — see `reports/easyeda_mirror_render_tools.txt`.
