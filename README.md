# MatriQ PCIe Active Backplane (Universal ×16)

Dual-slot **Mode B** powered PCIe backplane SKU with **Gen3×16** interconnect intent, ADT-style schematic language, and isolated aux 12 V feed.

## Identity

| Item | Value |
|------|-------|
| SKU | MatriQ Universal PCIe Backplane |
| CAD | `hardware/matriq_univ_pcie_x16/` |
| CAM zip | `gerbers/jlcpcb_univ_x16.zip` |
| CAM SHA-256 | `55f70dba09da4334e8f98666bc8ed1e4827c439e90be326436f4ba6bd1e52173` |
| Roles | J2 = RC silk · J3 = EP silk · Tx↔Rx crossover |
| Legacy FireBird×8 fab pin | `ed41676f…` (separate commercial pack — **not** replaced) |

## What’s in the box

- KiCad 9 project (hierarchical sheets + 4-layer PCB)
- JLCPCB-oriented Gerbers + drill
- Industrial viz gallery (`viz/`) including EasyEDA/JLC **mirror** previews
- Gap audit + design/power intent docs

## Residuals (read before fab)

1. **Lanes 8–15 copper** — nets and pads assigned on J2×16/J3×16; routes not finalized (DRC shorts held at 0 by leaving ratsnest).
2. **Aux 12 V PCB copper** — J4 placed; F2/D3/U6 series path to `VIN_12V` is schematic-first.
3. **ERC** — hierarchical ERC not clean-zero (unused CEM pins / aux connectivity); treat as engineering residual.
4. **No SI/lab PASS claims** — Gen3×16 is design intent only.

## Non-goals

Cable-riser clone (ADT J1–J6), CEM certification, Gen4, hot-plug, bidirectional EP↔RC strap fabric.

## License / provenance

Engineering publish from MatriQ / TeinkBR Mode B programme. See `docs/` for audit trail.
