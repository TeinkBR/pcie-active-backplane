# Design Intent — Universal ×16 SKU (fork)

**Date:** 2026-08-04 · Rev `2.0-univ-x16`  
**CAD:** `matriq_univ_pcie_x16` (sibling of FireBird×8 fab-frozen board)  
**Baseline intent:** [`../org_v3/DESIGN_INTENT.md`](../org_v3/DESIGN_INTENT.md)

| Block | Univ choice |
|-------|-------------|
| Link | Gen3 ×16 **intent** J2↔J3 lanes 0–15; FireBird×8 still mates (8–15 unused by that card) |
| J2 RC | `Bus_PCI_Express_x16` + `AXKU15_PCIe_Edge_x16` |
| J3 EP | CEM ×16 slot; full electrical interconnect |
| Roles | Fixed silk **RC=J2 / EP=J3** with Tx↔Rx — no bidirectional strap |
| Power | Mode B brick **+** J4 aux 12 V with OR/isolation — see [`POWER_TREE_UNIV_X16.md`](../org_v3/phase1/POWER_TREE_UNIV_X16.md) |
| Style | ADT **schematic language** on sheet 20 (pin rows / rev / labels) — not cable J1–J6 |
| Fab | New CAM SHA only; legacy `ed41676f…` preserved |

**Non-claims:** CEM cert · Gen4 · hot-plug · invented lab SI PASS.
