# Power Tree — TeinkBR PCIe Active Backplane

**CAD:** `hardware/pcie_active_backplane_x16/`  
**Mode:** Mode B — local brick (+ optional isolated aux); CEM 3.3 V from on-board bucks

---

## Tree (dual-feed entry)

```text
J1 Barrel (+12 V brick, primary)
 └─ F1 ── D1 (RPP) ──┐
                     ├─ VIN_12V
J4 Aux (+12 V) ──────┘
 └─ VIN_12V_AUX ── F2/D3 Schottky (or load-switch) OR into VIN_12V
      **No uncontrolled paralleling of brick and aux**

VIN_12V
 ├─ U1 load switch ── SLOT_12V_RC (J2) ── buck ── SLOT_3V3_RC
 └─ U2 load switch ── SLOT_12V_EP (J3) ── buck ── SLOT_3V3_EP
```

Local 3.3 V remains on-board bucks (CEM source). Aux path is **12 V entry only**.

---

## Roles

| Input / part | Role |
|--------------|------|
| J1 | Primary regulated brick (≥90–120 W class recommended) |
| J4 | Optional aux 12 V; isolated OR into `VIN_12V` |
| U1 / U2 | Per-slot 12 V load switches |
| Bucks | Per-slot 3.3 V — do not remove for CEM compliance intent |

---

## Non-claims

- Not hot-plug  
- Not ATX 3.3 V feed-through as primary CEM rail  
- No paralleling hosts without FET/ideal-diode isolation  
- No SI/lab PASS from power bring-up alone  
