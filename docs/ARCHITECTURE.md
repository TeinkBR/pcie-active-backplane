# Architecture — TeinkBR PCIe Active Backplane

**CAD:** `hardware/pcie_active_backplane_x16/`  
**SoT PCB:** `*_4layer.kicad_pcb`  
**Rev intent:** Gen3×16 interconnect · Mode B power · fixed RC/EP silk

## Purpose

Provide a **lab backplane / fixture** with:

1. Protected external 12 V entry (brick + isolated aux)  
2. Independent protected slot power for RC (J2) and EP (J3)  
3. Short controlled PCIe interconnect (lanes 0–15 + REFCLK + PERST# + sideband)  
4. Probe-friendly debug test points  
5. Optional FMC expansion sheet (not required for basic RC↔EP)

## Topology

```text
External 12 V (J1 brick) ──┐
                           ├─ VIN_12V ── U1/U2 load switches ── per-slot 12 V / 3V3 bucks
Optional aux 12 V (J4) ────┘              (isolated OR — no uncontrolled paralleling)

J2 RC silk  ←── Tx↔Rx lanes 0–15 + REFCLK + PERST# ──→  J3 EP CEM ×16
```

## Mode B power tree

| Domain | Function |
|--------|----------|
| `VIN_12V` | Common 12 V after brick/aux OR |
| `SLOT_RC_12V` / `SLOT_EP_12V` | Per-slot 12 V via TPS22810-class switches |
| `SLOT_RC_3V3` / `SLOT_EP_3V3` | Per-slot 3.3 V via on-board bucks (CEM source) |

See [`POWER.md`](POWER.md).

## REFCLK / PERST

- REFCLK: HCSL-class path on dedicated sheet; continuity RC↔EP required before enumerate  
- PERST#: deassert after rails stable (CEM timing class; verify on bench)  
- Sideband: SMBus/JTAG presence is limited / debug-oriented — not a full cable-riser map

## Lane map summary

| Item | Choice |
|------|--------|
| Link | Gen3 ×16 **intent** J2↔J3 lanes 0–15 |
| Polarity | Tx↔Rx crossover between seats |
| Roles | Fixed silk **RC=J2 / EP=J3** — no bidirectional strap |
| ×8 EP cards | Mate; lanes 8–15 unused by that card |

## Hierarchical sheets

| Sheet | File |
|-------|------|
| Root (rev B) | `pcie_active_backplane_x16.kicad_sch` |
| Power input (EPS-8, ideal diode, two 20 A branches) | `sheets/power_input.kicad_sch` |
| Slot power (×2: RC, EP) | `sheets/slot_power.kicad_sch` |
| REFCLK + PERST# | `sheets/clock_reset.kicad_sch` |
| PCIe x16 slot (×2: J2 RC, J3 EP) | `sheets/pcie_slot.kicad_sch` |
| Sideband / UI / mechanical | `sheets/sideband_ui.kicad_sch` |
| FMC power (×2) | `sheets/fmc_power.kicad_sch` |
| FMC carrier + breakout (×2, **populated**) | `sheets/fmc_carrier.kicad_sch` (see `docs/FMC_CARRIER_revB.md`) |

Rev B schematics are generated from `tools_revb/design.py`. The rev A flat sheet and the old hierarchy are archived in `hardware/pcie_active_backplane_x16/archive/revA/` and are not part of the design.

## Drawing / copper constraints

- Schematic: [`SCHEMATIC_DRAWING_CONSTRAINTS.md`](SCHEMATIC_DRAWING_CONSTRAINTS.md) (copper-allowed when commissioned; brand ban; peer adopt list)  
- PCB silk / SI: [`PCB_LAYOUT_CONSTRAINTS.md`](PCB_LAYOUT_CONSTRAINTS.md)

## Non-claims

No CEM cert · no Gen4 · no hot-plug · no invented lab SI PASS.
