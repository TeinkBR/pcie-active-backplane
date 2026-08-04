# MatriQ PCIe Active Backplane

Universal dual-slot **PCIe Gen3 ×16 intent** active-powered backplane (KiCad 9).

Fixed roles: **RC = J2**, **EP = J3**, with Tx↔Rx crossover. Cold-mate only.

This repository is a **curated publish tree** for the `matriq_univ_pcie_x16` SKU fork. It does **not** replace the legacy FireBird×8 commercial fab pin (`ed41676f…`).

## Contents

| Path | What |
|------|------|
| [`hardware/matriq_univ_pcie_x16/`](hardware/matriq_univ_pcie_x16/) | KiCad project (sheets + 4-layer PCB) |
| [`cam/jlcpcb_univ_x16_cam.zip`](cam/jlcpcb_univ_x16_cam.zip) | Gerber/drill CAM pack |
| [`gallery/`](gallery/) | Industrial viz (schematic PDFs/PNGs + EasyEDA/JLC mirrors) |
| [`docs/`](docs/) | Hardware overview, power tree, bring-up, gap audit |

## Quick facts

- **SKU:** MatriQ Universal PCIe Backplane (`2.0-univ-x16`)
- **J2:** CEM ×16 RC edge footprint (`AXKU15_PCIe_Edge_x16`)
- **J3:** CEM ×16 EP slot
- **Power:** Mode B 12 V brick (J1) + aux 12 V (J4) with isolation/OR — see [`docs/POWER_TREE.md`](docs/POWER_TREE.md)
- **Hier ERC:** 0 (index-sheet dual-SoT policy)
- **DRC shorts:** 0
- **Univ CAM SHA-256:** `824847af40a6c6a5f3e9d835b1773082d18c73ce9b995d1f2403fbc80d5564d9`
- **PCB SHA-256:** `f030a4068419a21b017a0d748cf6eae0673a51efd6917a48ac86661c98805080`

## Residuals (honest)

Full production polish is **not** claimed in this publish:

1. **Lane 8–15 copper** was cloned from lane-0 geometry via pcbnew; expect length/skew / via-stack cleanup before fab for SI-critical use. DRC still reports legacy-class via diameter / annular / tracks_crossing residuals (also present on baseline ×8) plus new clearance items — **not** a SI PASS.
2. **Sheet 20** is ADT-*style* (rev banner, ×16 bodies, lane callouts). Full A1–A82/B1–B82 pin-encyclopedia density matching the ADT R33VF page is partial versus a from-scratch redraw.
3. **Aux 12 V (J4)** is on PCB + documented on sheet 10; discrete F2/D3 symbols may still need full sch netlist wiring in a follow-on ECO.
4. **Flat archival schematic** remains dual-SoT with hierarchical customer sheets (see gap audit).
5. **No CEM certification / Gen4 / hot-plug / lab enum PASS** claims.

## Non-claims

Do not treat this package as:

- PCI-SIG CEM certified  
- Measured Gen3 eye / BER  
- Hot-plug capable  
- Drop-in ADT R33VF cable riser (different product class)

## License

See [`LICENSE`](LICENSE).
