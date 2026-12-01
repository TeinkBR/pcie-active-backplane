# Rev A baseline (before rev B work)

Date: 2026-12-01. Tool: `kicad-cli` 9.0.4 (`/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`, not on PATH).

## Project inventory (`hardware/pcie_active_backplane_x16/`)

| Item | File |
|---|---|
| Project (PCB) | `pcie_active_backplane_x16_4layer.kicad_pro` |
| Project (flat sch) | `pcie_active_backplane_x16.kicad_pro` |
| Flat schematic | `pcie_active_backplane_x16.kicad_sch` (rev "2.1-teinkbr-x16-archival") |
| Hierarchical root | `sheets/00_hierarchical_root.kicad_sch` |
| Child sheets | `sheets/10_power_entry`, `20_pcie_interconnect`, `25_refclk_hcsl`, `30_debug_testpoints`, `41_fmc_expansion` |
| Unreferenced sheets | `sheets/00_top_block.kicad_sch`, `sheets/40_fmc_expansion_v1_stub.kicad_sch` |
| Brochure (not a design sheet) | `brochure/50_product_brochure_A1.kicad_sch` |
| PCB | `pcie_active_backplane_x16_4layer.kicad_pcb` (4 Cu, 48 footprints, no title block, so no revision) |
| Footprint lib | `footprints/martriq.pretty` (6 footprints: RC_PCIe_Edge_x16/x8, RC_Edge_x8, PCIe_CEM_x16_Slot, EP_CEM_x8, EP_PEG_2x4) |
| Symbol lib | `symbols/PCIe_CEM_x16_MU_x8elec.kicad_sym` (no sym-lib-table) |
| Fab outputs (rev A) | `gerbers/pcie_active_backplane_x16/*` + zip, `cam/*.zip`, SHA256 files |
| Review | `viz/reports/design_review_rework.md` (read; it only covers ERC/visual gates and claims hier ERC 0) |
| Vendor docs | `hardware/.../docs/vendor/active_silicon/` (FireBird manuals) |

## Results vs expected

| Check | Expected | Measured | Match |
|---|---|---|---|
| DRC violations | 119 | 119 (32 annular, 32 via_diameter, 28 clearance, 11 copper_edge_clearance, 7 courtyards_overlap, 5 tracks_crossing, 3 invalid_outline errors; 1 via_dangling warning) | yes |
| Unconnected | 170 | 170 (GND 125, SLOT_RC_12V 9, SLOT_EP_12V 9, SLOT_RC_3V3 8, SLOT_EP_3V3 5, VIN_12V 3, others 11) | yes |
| Lane 0-7 vias | 0.2 mm / 0.3 mm drill | 32 vias at 0.2 mm pad / 0.3 mm drill | yes |
| Courtyard overlaps | 7 | 7 (TP1/F1, TP2/J2, R2/J2, J3/TP7, J2/C4, U2/C4, H1/J1) | yes |
| Malformed outline | 3 | 3, all from J2 segments on Edge.Cuts | yes |
| Filled zones | none | 3 zones, 0 filled polygons | yes |
| Flat ERC | 261 errors | **261 violations = 169 errors + 92 warnings** | **differs** |
| Hier root ERC | (not stated) | 0 violations | - |
| Root netlist | 0 parts | 0 components, 0 nets | yes |
| Flat netlist | - | 39 components, 194 nets | - |

## Differences to note

1. **`--refill-zones` does not exist in kicad-cli 9.0.4** (it arrives in a later release). DRC was run without it. For rev B, zones will be filled through KiCad's bundled Python (`pcbnew.ZONE_FILLER`) before DRC.
2. **Schematic parity could not run.** kicad-cli reports "Failed to fetch schematic netlist": the PCB project `*_4layer.kicad_pro` has no same-named schematic. So the baseline parity count is "not testable", not 0.
3. **Flat ERC is 261 violations, of which 169 are errors** (pin_not_connected 130, pin_not_driven 19, label_dangling 14, power_pin_not_driven 3, pin_to_pin 3).
4. **`fmc_hpc_pins.py` is not on this machine** (searched the home folder). Phase D needs it.
5. PCB parts differ from the rev B design: U1/U2/U4/U5/U6 are SOT-23-6 parts, L1/L2 SRN6045, Y1 is a 3.2 × 2.5 SiTime oscillator, J1 is a barrel jack, FMC1/FMC2 use `ASP-134602-01` (not `-134486-01`). Rev B replaces nearly all of them.
6. FireBird power (from `firebird_cxp6_datasheet.pdf`): typical +3.3 V 400 mA, +12 V 920 mA from the slot, plus **up to 68 W PoCXP through an 8-way PEG connector** (the prompt says 6-pin aux; a 6-pin plug mates the 8-way socket, and 68 W is within 6-pin's 75 W).
