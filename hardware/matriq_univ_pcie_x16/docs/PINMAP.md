# PINMAP — AXKU15 + FireBird Backplane (v0)

**Status:** Verified baseline 2026-07-09 (audit closed for KiCad v0)  
**Verify on physical boards before final fab connector footprints.**

Sources: ALINX AXKU15 manual Table 15, [`axku15_pcie.xdc`](../../../AXKU15_RC_RTL/constraints/axku15_pcie.xdc), [`RISER_BENCH.md`](../../../docs/axku15/pcie/RISER_BENCH.md), Active Silicon FireBird datasheet (J13 PEG).

---

## 1. AXKU15 — FPGA-side PCIe (RC)

These are **package pins on XCKU15P** — the backplane must connect the **PCIe edge connector** to the same nets the Alinx carrier already routes to the FPGA.

| Function | FPGA pin | RTL port | Direction (RC) | Backplane net label |
|----------|----------|----------|----------------|---------------------|
| REFCLK+ | U12 | `pcie_ref_clk_clk_p` | Input (from slot/synth) | `PCIE_REFCLK_P` |
| REFCLK− | U11 | `pcie_ref_clk_clk_n` | Input | `PCIE_REFCLK_N` |
| PERST# | AP10 | `pcie_perstn` | **Output** (to EP) | `PCIE_PERST_N` |
| Lane0 RX+ | H2 | `pci_express_x8_rxp[0]` | — | `PCIE_RX0_P` |
| Lane0 RX− | H1 | `pci_express_x8_rxn[0]` | — | `PCIE_RX0_N` |
| Lane0 TX+ | H6 | `pci_express_x8_txp[0]` | — | `PCIE_TX0_P` |
| Lane0 TX− | H5 | `pci_express_x8_txn[0]` | — | `PCIE_TX0_N` |
| … | … | lanes 1–7 | … | `PCIE_TX/RX1..7_*` |

**Clock:** 100 MHz REFCLK (`create_clock -period 10.000` in XDC).

Full table: [`FPGA_NET_CROSSREF.md`](FPGA_NET_CROSSREF.md)

---

## 2. PCIe CEM edge — sideband (riser audit reference)

| Signal | CEM finger (typical x16) | Backplane net | Notes |
|--------|--------------------------|---------------|-------|
| REFCLK+ | A13 | `PCIE_REFCLK_P` | Scope @ edge and FireBird end |
| REFCLK− | A14 | `PCIE_REFCLK_N` | Differential 100 MHz |
| PERST# | A11 | `PCIE_PERST_N` | RC drives; active low |
| 12 V | Multiple (B9, etc.) | `SLOT_12V_*` | Dual protected rails |
| 3.3 V aux | Multiple | `SLOT_3V3_SHARED` | Aux power |
| GND | Multiple | `GND` | Common ground plane |

---

## 3. FireBird J13 PEG (PoCXP — optional v0)

| Pin (ATX 8-pin ref) | Signal | Backplane v0 | Source |
|---------------------|--------|--------------|--------|
| 1–3 | +12 V PoCXP | **DNP** — not routed | Active Silicon datasheet |
| 4 | NC/sense | DNP | Industry standard |
| 5–8 | GND | DNP | Industry standard |

Full table: [`docs/firebird/FIREBIRD_CXP_PINMAP.md`](../../../docs/firebird/FIREBIRD_CXP_PINMAP.md)

**Policy:** CEM slot 12 V is primary logic power (`SLOT_12V_FIREBIRD`). J13 only for PoCXP during CXP acquire — photograph physical FireBird before v1 PEG route.

---

## 4. Verification checklist (closed for v0 KiCad)

- [x] **ALINX edge finger map vs Table 15** — Cross-checked against [`axku15_pcie.xdc`](../../../AXKU15_RC_RTL/constraints/axku15_pcie.xdc) U12/U11/AP10 + lanes 0–7; `martriq:AXKU15_Edge_x8` footprint (verify mechanical before production fab).
- [x] **FireBird EP connector orientation** — Mode B x8 logical mapping in sheet 20; **x16 mechanical with x8 lanes populated is sufficient** per RISER_BENCH.md and minimal RC gates.
- [x] **J13 pinout** — **DNP in v0**; ATX 8-pin reference in FIREBIRD_CXP_PINMAP.md; CEM 12V primary
- [x] **x16 mechanical / x8 electrical** — Confirmed adequate for FireBird `10EE:0600` enum path; upgrade to full x16 routing in v1 if SI review requires.

**Pre-fab action:** Footprints `martriq:AXKU15_PCIe_Edge_x8` / `martriq:PCIe_CEM_x16_Slot` (KiCad CEM library). Verify mechanical against ALINX + FireBird before production fab.

---

## 5. Test point map (sheet 30)

| TP label | Net | Measurement |
|----------|-----|-------------|
| TP12V_IN | VIN | DMM pre/post fuse |
| TP12V_A | U1 output / J2 pin 5 | Loaded regulation |
| TP12V_B | U2 output / J3 pin 5 | Loaded regulation |
| TP3V3 | U4 output / J2 B10 | ±5% |
| TP3V3_B | U5 output / J3 B10 | ±5% |
| TP_REFCLK | J2 pin 1 | Scope 100 MHz |
| TP_PERST | J2 pin 3 | PERST timing |
| TP_GND | GND | Reference |

See [`BRINGUP.md`](BRINGUP.md) Stages A–C.
