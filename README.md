# TeinkBR PCIe Active Backplane

<<<<<<< HEAD
Dual-slot **Mode B** powered PCIe backplane SKU with **Gen3×16** interconnect intent, and isolated aux 12 V feed.
=======
Dual-slot **Mode B** powered PCIe backplane with **Gen3×16 interconnect intent**, fixed RC/EP silk roles, and isolated aux 12 V feed.
>>>>>>> b781ea6 (Publish TeinkBR-branded docs, agent pack, and KiCad-validated viz.)

This board is a **lab carrier / fixture**: protected external power, short CEM interconnect, REFCLK/PERST sideband, and probe points. It is **not** a cable riser clone and **not** a certified CEM adapter.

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
| Usage, architecture, bring-up, power | `docs/` |
| Agent drawing skills / export QA | `agent/` |

## Quick start

1. Read [`docs/USAGE.md`](docs/USAGE.md) — roles, Tx↔Rx, cold-mate, FPGA/card classes  
2. Power tree: [`docs/POWER.md`](docs/POWER.md)  
3. Lab sequence: [`docs/BRINGUP.md`](docs/BRINGUP.md)  
4. Open CAD: `hardware/pcie_active_backplane_x16/` (SoT PCB `*_4layer.kicad_pcb`)  
5. Previews: [`viz/README.md`](viz/README.md) — KiCad-authoritative board + sheet renders  

## Roles (fixed silk)

| Silk | Connector | Role |
|------|-----------|------|
| RC | J2 | Root Complex edge / carrier seat |
| EP | J3 | CEM ×16 slot (×8 cards mate; upper lanes unused by that card) |

Lane map uses **Tx↔Rx crossover** between J2 and J3. Roles are **not** strap-swappable.

## Residuals (read before fab)

1. **Paired `tracks_crossing` on lanes 0–15** — same P/N jog class as prior ×8 fab; DRC **shorting_items = 0**. Not an SI/lab qualification.  
2. **Standalone sheet ERC noise** — hierarchical ERC is **0**; opening child sheets alone still reports pin/label noise out of hierarchy context.  
3. **No SI/lab PASS claims** — Gen3×16 is design intent only.

<<<<<<< HEAD
## Closed vs prior publish

- Lanes **8–15 copper** J2↔J3 routed (matched 0–7 length ≈12.44 mm)
- Aux **12 V PCB path** J4→F2→D3→U6→`VIN_12V` copper complete
- Hierarchical ERC driven to **0**

=======
## Non-goals

Cable-riser clone topologies, PCI-SIG CEM certification, Gen4, hot-plug, bidirectional EP↔RC strap fabric.
>>>>>>> b781ea6 (Publish TeinkBR-branded docs, agent pack, and KiCad-validated viz.)

## For contributors / agents

<<<<<<< HEAD
Engineering publish from TeinkBR. See `docs/` for audit trail.
=======
Schematic and silk drawing constraints live in:

- [`docs/SCHEMATIC_DRAWING_CONSTRAINTS.md`](docs/SCHEMATIC_DRAWING_CONSTRAINTS.md)
- [`agent/skills/pcie-backplane-schematic-drawing/SKILL.md`](agent/skills/pcie-backplane-schematic-drawing/SKILL.md)
- [`agent/skills/pcie-backplane-pcb-silk/SKILL.md`](agent/skills/pcie-backplane-pcb-silk/SKILL.md)
- [`agent/agents/schematic-industrial-drafter.md`](agent/agents/schematic-industrial-drafter.md)
- [`agent/rules/schematic-export-qa.mdc`](agent/rules/schematic-export-qa.mdc)

## License

MIT — see `LICENSE`. Hardware files are for evaluation and bring-up. No PCI-SIG certification, SI PASS, or hot-plug claims.
>>>>>>> b781ea6 (Publish TeinkBR-branded docs, agent pack, and KiCad-validated viz.)
