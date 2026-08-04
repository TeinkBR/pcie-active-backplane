# Design Intent — Universal ×16 SKU (fork)

**Date:** 2026-08-04  
**Board SoT:** `matriq_univ_pcie_x16_4layer.kicad_pcb`  
**Legacy fab pin preserved:** `ed41676f…` (`jlcpcb_commercial_completion.zip`)

## Product

MatriQ **Universal PCIe Backplane** — dual CEM ×16 slots, Gen3×16 interconnect intent, fixed RC/EP roles, Mode B powered (brick + isolated aux 12 V). Any ×16 FPGA card may sit in RC or EP silk role; FireBird ×8 still mates in ×16 EP (lanes 8–15 unused by that card).

## Blocks

| Block | Intent |
|-------|--------|
| Power | Mode B brick J1 + aux J4 OR-isolated into `VIN_12V`; dual TPS22810 + dual bucks |
| PCIe | J2×16 ↔ J3×16; lanes **0–15** Tx↔Rx; common REFCLK; PERST cold-mate |
| Roles | Silk J2=RC, J3=EP — not bidirectional strap fabric |
| Style | ADT R33VF **schematic language** on sheet 20 (pin rows / net labels / rev) — **not** cable J1–J6 |

## Non-goals

CEM cert, Gen4, hot-plug, fake SI PASS, destroying FireBird×8 commercial pin.
