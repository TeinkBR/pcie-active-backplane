# Power Tree — Universal ×16 SKU (fork)

**Date:** 2026-08-04  
**SKU:** `matriq_univ_pcie_x16`  
**Legacy SoT:** [`POWER_TREE.md`](POWER_TREE.md) (FireBird×8 / Mode B brick)

## Dual-feed 12 V

```text
J1 brick 12V ──► F1 ──► D1 ──┐
                              ├──► VIN_12V ──► U1/U2 TPS22810 ──► SLOT_12V_* ──► U4/U5 ──► SLOT_3V3_*
J4 aux floppy ──► F2 ──► D3 OR ┘         ▲
                    └──► U6 TPS22810 isolate (sch)
```

| Input | Ref | Isolation | Notes |
|-------|-----|-----------|-------|
| Primary brick | J1 | F1 + D1 (legacy) | Mode B ≥90–120 W regulated |
| Aux ADT-class | J4 Molex KK 2.54×4 | F2 + Schottky D3 OR + U6 load-switch (sch) | Pin1=+12V, 2/3=GND, 4=3.3Vaux **NC / measure-first** (UK-05) |

**Rule:** Do not parallel host ATX 12 V without FET/load-switch isolation.

## Slot rails

Unchanged dual-domain architecture: `SLOT_12V/3V3_AXKU15` (RC/J2) and `SLOT_12V/3V3_FIREBIRD` (EP/J3). Local 3.3 V from bucks — not ATX 3.3 feed-through.

## PCB residual

J4 footprint placed; series copper for F2/D3/U6 into `VIN_12V` is **residual** on this CAM revision.
