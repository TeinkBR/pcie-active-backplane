# TeinkBR PCIe Active Backplane

Dual-slot **Mode B** powered PCIe backplane with **Gen3×16 interconnect intent**, fixed RC/EP silk roles, and isolated aux 12 V feed.

This board is a **lab carrier / fixture**: protected external power, short CEM interconnect, REFCLK/PERST sideband, and probe points. It is **not** a cable riser clone and **not** a certified CEM adapter.

## Design previews

### 3D view

![Rev B 3D view](docs/images/rev-b/3d-view.png)

### PCB layout

![Rev B PCB layout](docs/images/rev-b/pcb-layout.png)

## Who it is for

Hardware and FPGA engineers who need a powered dual-CEM fixture to:

- Run a **KU15P-class** FPGA carrier as **Root Complex (RC)** against a CEM ×8/×16 **Endpoint (EP)**
- Mate camera / CoaXPress **frame-grabber** class EP cards (vendor examples optional; any CEM ×8/×16 card that fits the EP silk role)
- Cold-mate cards, apply brick + optional aux 12 V, then bring up REFCLK → PERST → link enumerate

## What’s in the box

| Item | Path |
|------|------|
| KiCad 9 project (hierarchical sheets + 4-layer PCB) | `hardware/pcie_active_backplane_x16/` |
| JLCPCB-oriented Gerbers + drill | `gerbers/` |
| Schematic / board visualization | `viz/` |
| GitHub gallery (cover + engineering + mirrors) | `gallery/` |
| Pipeline v3 artifacts (semantics, parity, IVS) | `docs/pipeline/` |
| Usage, architecture, bring-up, power | `docs/` |
| Agent drawing skills / export QA | `agent/` |

## Quick start

1. Read [`docs/USAGE.md`](docs/USAGE.md) — roles, Tx↔Rx, cold-mate, FPGA/card classes  
2. Power tree: [`docs/POWER.md`](docs/POWER.md)  
3. Lab sequence: [`docs/BRINGUP.md`](docs/BRINGUP.md)  
4. Open CAD: `hardware/pcie_active_backplane_x16/` (SoT PCB `*_4layer.kicad_pcb`)  
5. Previews: [`viz/README.md`](viz/README.md) — SoT sheets hierarchical 10/20/25; architecture cover under `gallery/00_cover/`  
6. GitHub browse mirror: [`gallery/`](gallery/) — industrial package: cover [`gallery/00_cover/teinkbr_architecture_overview.svg`](gallery/00_cover/teinkbr_architecture_overview.svg), engineering [`gallery/engineering/`](gallery/engineering/), README [`gallery/README.md`](gallery/README.md)

## Roles (fixed silk)

| Silk | Connector | Role |
|------|-----------|------|
| RC | J2 | Root Complex edge / carrier seat |
| EP | J3 | CEM ×16 slot (×8 cards mate; upper lanes unused by that card) |

Lane map uses **Tx↔Rx crossover** between J2 and J3. Roles are **not** strap-swappable.

## Residuals (read before fab)

1. **HS `tracks_crossing` on lanes 0–15** — **cleared** (uncrossed B.Cu TX jogs). DRC **shorting_items = 0**. Five residual `tracks_crossing` remain on **power** nets only (`VIN_*` / `AUX_*` / `SLOT_RC_3V3` / buck FB) — **waived**, not HS.  
2. **Silk** — `silk_over_copper` **0** on publish legends; Dwgs debug markers stripped. Off-board H1/J1/J2/J3 `pcb_visual_qa` WARN **waived** (CEM/edge FP). See `viz/reports/pcb_silk_phase2.md`.  
3. **Standalone sheet ERC noise** — hierarchical ERC is **0**; opening child sheets alone still reports pin/label noise out of hierarchy context.  
4. **Cosmetic scores (customer sheets)** — sheet 10 **97**, sheet 20 **100**; both `sch_visual_qa` PASS. Archival flat mega-sheet WARN is out of scope.  
5. **No SI/lab PASS claims** — Gen3×16 is design intent only. Length/skew: `viz/reports/lane_length_skew.md`. Full `project_quality_gate` PASS is **not** claimed — see `viz/reports/visual_excellence_phase3.md`.

## Closed vs prior publish

- Lanes **8–15 copper** J2↔J3 routed (matched 0–7 length ≈12.44 mm)
- Aux **12 V PCB path** J4→F2→D3→U6→`VIN_12V` copper complete
- Hierarchical ERC driven to **0**
- Visual excellence Phase 2–3: sheet cosmetics, silk hygiene, export QA PASS, stackup/IO note in `viz/reports/stackup.md`

## Non-goals

Cable-riser clone topologies, PCI-SIG CEM certification, Gen4, hot-plug, bidirectional EP↔RC strap fabric.

## For contributors / agents

Schematic and silk drawing constraints live in:

- [`docs/SCHEMATIC_DRAWING_CONSTRAINTS.md`](docs/SCHEMATIC_DRAWING_CONSTRAINTS.md)
- [`docs/research/BROCHURE_SCHEMATIC_SOURCES.md`](docs/research/BROCHURE_SCHEMATIC_SOURCES.md)
- [`agent/skills/pcie-backplane-schematic-drawing/SKILL.md`](agent/skills/pcie-backplane-schematic-drawing/SKILL.md)
- [`agent/skills/pcie-backplane-brochure-drawing/SKILL.md`](agent/skills/pcie-backplane-brochure-drawing/SKILL.md)
- [`agent/skills/pcie-backplane-pcb-silk/SKILL.md`](agent/skills/pcie-backplane-pcb-silk/SKILL.md)
- [`agent/agents/schematic-industrial-drafter.md`](agent/agents/schematic-industrial-drafter.md)
- [`agent/agents/brochure-schematic-drafter.md`](agent/agents/brochure-schematic-drafter.md)
- [`agent/rules/schematic-export-qa.mdc`](agent/rules/schematic-export-qa.mdc)

## License

MIT — see `LICENSE`. Hardware files are for evaluation and bring-up. No PCI-SIG certification, SI PASS, or hot-plug claims.
