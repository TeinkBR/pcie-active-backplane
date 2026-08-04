# MatriQ PCIe Active Backplane (Universal ×16)

Dual-slot **Mode B** powered PCIe backplane SKU with **Gen3×16** interconnect intent, ADT-style schematic language, and isolated aux 12 V feed.

## Identity

| Item | Value |
|------|-------|
| SKU | MatriQ Universal PCIe Backplane |
| CAD | `hardware/matriq_univ_pcie_x16/` |
| CAM zip | `gerbers/jlcpcb_univ_x16.zip` |
| CAM SHA-256 | `1967b2af98e0f93d4480b00778b19785d5cb900745258a4be432ac5ecd6de3b0` |
| Roles | J2 = RC silk · J3 = EP silk · Tx↔Rx crossover |
| Legacy FireBird×8 fab pin | `ed41676f…` (separate commercial pack — **not** replaced) |

## What’s in the box

- KiCad 9 project (hierarchical sheets + 4-layer PCB)
- JLCPCB-oriented Gerbers + drill
- Industrial viz gallery (`viz/`) including EasyEDA/JLC **mirror** previews
- Gap audit + design/power intent docs

## Residuals (read before fab)

1. **Paired `tracks_crossing` on lanes 0–15** — same P/N jog class as the legacy 0–7 clone; DRC **shorting_items = 0**. Not a SI/lab qualification.
2. **Standalone sheet ERC noise** — hierarchical ERC is **0**; opening child sheets alone still reports pin/label noise out of hierarchy context.
3. **No SI/lab PASS claims** — Gen3×16 is design intent only.

## Closed vs prior publish

- Lanes **8–15 copper** J2↔J3 routed (matched 0–7 length ≈12.44 mm)
- Aux **12 V PCB path** J4→F2→D3→U6→`VIN_12V` copper complete
- Hierarchical ERC driven to **0**

## Non-goals

Cable-riser clone (ADT J1–J6), CEM certification, Gen4, hot-plug, bidirectional EP↔RC strap fabric.

## License / provenance

Engineering publish from MatriQ / TeinkBR Mode B programme. See `docs/` for audit trail.
