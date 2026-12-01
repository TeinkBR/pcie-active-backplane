# Power-up sequencing check (Phase F)

![timing](sequencing_timing.svg)

The requirement is 12 V → eFuse PG → 3.3 V PG → REFCLK enabled → at least 100 ms → PERST# released. It is checked separately for each slot. The circuits are identical for J2 (RC) and J3 (EP); only the net prefixes differ (`RC_*`, `EP_*`).

## Chain, per slot
1. **12 V in.** EPS-8 (J1) feeds the LM74700 + BSC010N04LS ideal diode and the SMDJ15A + bulk capacitors, then F1 (`VIN_SLOT`) and F2 (`VIN_AUX`).
2. **Always-on clock domain** (shared by both slots). The AON LMR33640 buck (`VIN_AUX` → `3V3_AON`) runs as soon as `VIN_AUX` is up. Its PG (`AON_PG`, 10 k pull-up) drives the 9DBL0242 `CKPWRGD_PD#`. The 100 MHz HCSL oscillator's OE is pulled up to `3V3_AON`.
   - Clock outputs are stable within `T_STAB` = 1 ms max after `CKPWRGD_PD#` (Renesas 9DBL02x2 datasheet, electrical table).
   - Output enables vOE0#/vOE1# are tied low, so both REFCLKs run whenever the AON domain is good.
3. **Slot eFuse (TPS259824, U1/U2).** EN comes from the 76.8 k / 10 k UVLO divider: rising 10.42 V (≤ 10.68 V), falling 9.55 V. The POWER switch can hold EN low through the BAT54C. C_dVdt 10 nF gives 0.46 V/ms, so `SLOT_12V` takes about 26 ms to reach 12 V (inrush 0.92 A into 2000 µF). PG asserts once the FET is fully enhanced (V_OUT > V_IN − V_PGTHD), after the 120 µs de-glitch `t_PGD` (TPS25982 datasheet §7.3.6).
4. **Slot 3.3 V buck (LMR33640, U4/U5).** EN is tied to `SLOT_12V`, so it starts during the eFuse ramp, at its own VIN UVLO. Its PG output is wired-AND with the eFuse PG on the slot PG net (`RC_PG` / `EP_PG`, open drain). Slot PG is therefore high only when **both** the 12 V eFuse and the 3.3 V buck are good. The 3.3 V buck soft-start time is not on the critical path, because the PERST# timer starts at slot PG. The LMR33640 datasheet is not in `rev-b-inputs/`, so no number is quoted for it.
5. **PERST# (TPS3808G33, one per slot).** Its inputs:
   - MR is the slot PG.
   - SENSE watches the slot 3.3 V rail, threshold 3.07 V (< 3.135 V).
   - C_T is 33 nF X7R.

   The reset output releases `t_D = 189 ms` nominal (142-208 ms over X7R tolerance and temperature) after MR is high and SENSE is above threshold. Other controls:
   - The RESET button pulls both MR inputs low (BAT54C).
   - The AXKU15 can hold J3's PERST# low through `FPGA_HOLD_EP` (1 k series, ESD clamp).

## Result
| Check | Value | Requirement | Result |
|---|---|---|---|
| 12 V before eFuse PG | eFuse ramp starts above 10.42 V UVLO; PG after ~26 ms ramp + 120 µs | ordered | PASS |
| eFuse PG and 3.3 V PG before PERST# timer | wired-AND on slot PG → TPS3808 MR; SENSE on 3.3 V | both required | PASS |
| REFCLK running before PERST# release | REFCLK ≤ 1 ms after AON_PG; AON domain does not wait for slot power. PERST# ≥ 26 ms + 142 ms after 12 V | CEM T_PERST-CLK ≥ 100 µs | PASS (margin > 140 ms) |
| Power stable → PERST# | 189 ms nominal, 142 ms minimum (X7R), after slot PG | CEM T_PVPERL ≥ 100 ms | PASS |
| Per-slot independence | separate eFuse, buck, PG net, TPS3808 and C_T per slot | separate | PASS |

Notes:
- On power-down or a fault, losing slot PG (or the 3.3 V SENSE dropping below 3.07 V) asserts PERST# immediately.
- The REFCLK keeps running while one slot is off. This is allowed: CEM requires REFCLK to be valid before PERST# is released, not to start with it.
- This is a design check from schematic values. Bring-up measurements are in `docs/bringup_revB.md`.
