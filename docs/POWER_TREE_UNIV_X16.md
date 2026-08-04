# Power Tree — Universal ×16 SKU (fork)

**Date:** 2026-08-04  
**SKU:** `matriq_univ_pcie_x16`  
**Legacy Mode B tree:** [`POWER_TREE.md`](POWER_TREE.md) (FireBird×8 fab pin — unchanged)

---

## 1. Tree (dual-feed entry)

```text
J1 Barrel (+12 V brick, primary)
 └─ F1 10 A ── D1 SS34 ──┐
                         ├─ VIN_12V
J4 Aux CN2-class (+12 V) ┘
 └─ VIN_12V_AUX ── F2/D3 Schottky (or TPS22810-class) OR into VIN_12V
      **No uncontrolled paralleling of brick and ATX/aux**

VIN_12V
 ├─ U1 TPS22810 ── SLOT_12V_AXKU15 (RC / J2) ── U4 buck ── SLOT_3V3_AXKU15
 └─ U2 TPS22810 ── SLOT_12V_FIREBIRD (EP / J3) ── U5 buck ── SLOT_3V3_FIREBIRD
```

Local 3.3 V remains on-board bucks (CEM source). Aux path is **12 V entry only**.

---

## 2. Roles

| Input | Role |
|-------|------|
| J1 | Primary regulated brick (≥90–120 W class recommend) |
| J4 | Optional aux 12 V (ADT CN2-class header); isolated OR into `VIN_12V` |
| U1/U2 | Per-slot 12 V load switches |
| U4/U5 | Per-slot 3.3 V bucks — **do not remove** |

---

## 3. Non-claims

- Not hot-plug  
- Not ATX 3.3 V feed-through as primary CEM rail  
- No paralleling hosts without FET/ideal-diode isolation  
