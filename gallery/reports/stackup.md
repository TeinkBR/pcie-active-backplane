# Stackup & IO map — TeinkBR PCIe Active Backplane ×16

**Board:** `pcie_active_backplane_x16_4layer.kicad_pcb`  
**Rev context:** sheet 20 `2.2-visual`; power sheet `2.1-teinkbr-x16`  
**Constraint #10 (gallery):** hero + IO map + stackup + sch PDF — this note.

## Stackup (4-layer, 1.6 mm)

KiCad board `general.thickness` = **1.6 mm**. No embedded dielectric stackup object in the PCB file (MCP `pcb_get_stackup` unavailable) — document the **design-intent** layer roles used for routing:

| Layer | KiCad name | Role (intent) |
|-------|------------|---------------|
| L1 | `F.Cu` | Top signal / component / some power |
| L2 | `In1.Cu` | Plane / return (inner 1) |
| L3 | `In2.Cu` | Plane / return (inner 2) |
| L4 | `B.Cu` | Bottom signal (HS TX jogs cleared) |

**Fab:** JLCPCB-oriented Gerbers under `gerbers/pcie_active_backplane_x16/`. Controlled-Z / coupon verification is **not** claimed this round — Gen3×16 is design intent only. See `viz/reports/lane_length_skew.md` for length/skew notes.

## Short IO map

| Ref | Silk / name | Function |
|-----|-------------|----------|
| **J1** | 12 V INPUT (brick) | Primary regulated ≥90–120 W brick into OR/protect |
| **J4** | Aux 12 V | Optional isolated aux feed into `VIN_12V` |
| **J2** | **RC** | Root Complex / carrier CEM seat |
| **J3** | **EP** | Endpoint CEM ×16 slot (×8 cards mate; upper lanes unused) |
| **H1** | Mount | Board-edge mechanical (off-board WARN waived) |

**Sideband:** REFCLK HCSL (sheet 25), PERST#, PG — see hierarchy root navigation.  
**Power domains (sheet 10):** raw/aux 12 V → `VIN_12V` → slot 12 V / slot 3.3 V (`SLOT_RC_*` / `SLOT_EP_*`).  
**HS:** lanes 0–15 with **Tx↔Rx crossover**, nets annotated from **host (RC) perspective**.

## Non-claims

No SI/lab PASS, CEM cert, or full `project_quality_gate` PASS this publish.
