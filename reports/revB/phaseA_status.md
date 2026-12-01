# Phase A status: one source of truth (schematic)

Date: 2026-12-01. Tool: kicad-cli 9.0.4.

## What changed
- The rev A flat schematic, old hierarchical sheets and 4-layer project were moved (git mv) to `hardware/pcie_active_backplane_x16/archive/revA/`.
- The rev B schematic is generated from `tools_revb/design.py` by `tools_revb/gen_sch.py`. Root: `pcie_active_backplane_x16.kicad_sch`, matching the project name so DRC schematic parity can find it.
- Sheet designs (`sheets/`) and instances:

| Sheet file | Instances |
|---|---|
| power_input | power_input |
| clock_reset | clock_reset |
| sideband_ui | sideband_ui |
| slot_power | slot_power_RC, slot_power_EP |
| pcie_slot | slot_J2_RC, slot_J3_EP (lanes live in the slot sheet as hierarchical labels) |
| fmc_power | fmc_power_1, fmc_power_2 |
| fmc_carrier | fmc_carrier_1, fmc_carrier_2 |

- The root has real sheet pins, wires and labels, with no overlapping boxes or text (checked on a PDF render).
- Project symbol library: `symbols/revb.kicad_sym` + `sym-lib-table`. It holds stock symbols copied and flattened, plus generated TPS25982, 9DBL0242, PCIe x16 slot (2 units), FMC HPC (5 units), 2×50 header, HCSL oscillator, TDSON-8 MOSFET and unidirectional TVS.
- Fixed designators: J1 EPS input, J2 = RC slot, J3 = EP slot, F1 main fuse, U1/U2 slot eFuses, U4/U5 slot bucks, FMC1/FMC2.

## Checks
| Check | Result |
|---|---|
| ERC (root, `--severity-all`) | **0 errors**, 7 warnings (`erc_phaseA.json`, `.rpt`) |
| Root netlist | **328 parts, 686 nets** (rev A root: 0 parts) |
| Lane check (`tools_revb/check_netlist.py`) | **PASS**: 64 lane nets; J2.PETx → J3.PERx and J3.PETx → J2.PERx, P→P and N→N, for lanes 0-15 |
| Slot 12 V pins A2/A3/B1-B3 | PASS on RC_12V / EP_12V |
| Slot GND pins | 70 per slot = 68 GND + A1 PRSNT1# + B12 CLKREQ# (exact) |

## Waived warnings (7, all `footprint_link_issues`)
"The current configuration does not include the footprint library 'revb'". The three `revb` footprints (PCIe x16 THT slot, TPS25982 RGE0024M, 2×50 1.27 mm header) are built in **Phase B**, which clears these. Every other footprint name was checked against the KiCad 9 stock libraries.

## Deliberate no-connects
Slot JTAG A5-A8 and TRST# B9; RSVD A19/A32/A33/A50/B30/B82; FMC DP0-9 (C2M and M2C), GBTCLK0/1 and RES0; 9DBL0242 FB_DNC pins, NC pins and vSADR_tri (internal pull-down default); oscillator NC; aux eFuse PG; FMC JTAG header pin 7 (key).

## Engineering notes carried into later phases
- The FireBird is Gen2 x8 (see `reports/revB_inputs_review.md` section 6). Link acceptance with it is Gen2 x8.
- 9DBL0242 HIBW_BYPM_LOBW# is strapped to mid level (two 10k resistors), which selects **bypass/fanout** mode per the pin name. Confirm against the Renesas datasheet before fab. The QFN-24 4×4 footprint uses stock EP 2.6 mm; confirm the EP size against the Renesas package drawing in Phase B.
- The oscillator must be **HCSL** (an LVDS common mode of 1.2 V would violate the 9DBL's 150-900 mV crossover input spec). It has 33 Ω series and 49.9 Ω shunt resistors at the buffer input.
- The aux PEG output per slot has its own TPS25982 (7.23 A), switched by the same POWER/EN as the slot.
