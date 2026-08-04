# FPGA Net Cross-Reference — Schematic ↔ Vivado XDC

**Source XDC:** [`AXKU15_RC_RTL/constraints/axku15_pcie.xdc`](../../../AXKU15_RC_RTL/constraints/axku15_pcie.xdc)  
**Use:** KiCad net labels on sheet `20_pcie_interconnect.kicad_sch` **must** match the **Backplane net label** column below.

---

## Sideband

| Backplane net label | XDC port | FPGA pin | XDC constraint |
|---------------------|----------|----------|----------------|
| `PCIE_REFCLK_P` | `pcie_ref_clk_clk_p` | U12 | `create_clock -period 10.000` (100 MHz) |
| `PCIE_REFCLK_N` | `pcie_ref_clk_clk_n` | U11 | Differential pair |
| `PCIE_PERST_N` | `pcie_perstn` | AP10 | LVCMOS18, SLOW, DRIVE 8; **RC output** |

**Do not use** AA12/AA11 for REFCLK — that is MGTREFCLK0_229 (wrong quad; Vivado Place 30-739).

---

## Data lanes (x8)

RC **TX** → EP **RX** and RC **RX** ← EP **TX**. On the backplane schematic, label pairs as PCIe standard:

| Lane | RC TX (FPGA → link) | RC RX (link → FPGA) |
|------|------------------------|----------------------|
| 0 | `PCIE_TX0_P/N` → `H6/H5` | `PCIE_RX0_P/N` ← `H2/H1` |
| 1 | `PCIE_TX1_P/N` → `J8/J7` | `PCIE_RX1_P/N` ← `J4/J3` |
| 2 | `PCIE_TX2_P/N` → `K6/K5` | `PCIE_RX2_P/N` ← `K2/K1` |
| 3 | `PCIE_TX3_P/N` → `L8/L7` | `PCIE_RX3_P/N` ← `L4/L3` |
| 4 | `PCIE_TX4_P/N` → `M6/M5` | `PCIE_RX4_P/N` ← `M2/M1` |
| 5 | `PCIE_TX5_P/N` → `N8/N7` | `PCIE_RX5_P/N` ← `N4/N3` |
| 6 | `PCIE_TX6_P/N` → `P6/P5` | `PCIE_RX6_P/N` ← `P2/P1` |
| 7 | `PCIE_TX7_P/N` → `R8/R7` | `PCIE_RX7_P/N` ← `R4/R3` |

**MGT quads:** Lanes 0–3 MGT231; lanes 4–7 MGT230 (per XDC comments).

**IOSTANDARD:** Do not assign LVCMOS/etc. on MGT ports in Vivado — GT terminals reject it.

---

## Schematic ↔ PCB net class mapping

| KiCad net class | Nets | DRC preset (`martriq-backplane.yaml`) |
|-----------------|------|----------------------------------------|
| `PCIe_TX` | `PCIE_TX0_*` … `PCIE_TX7_*` | 85 Ω diff, 0.12 mm / 0.15 mm gap |
| `PCIe_RX` | `PCIE_RX0_*` … `PCIE_RX7_*` | Same |
| `REFCLK` | `PCIE_REFCLK_P/N` | Same |
| `Sideband` | `PCIE_PERST_N`, `PCIE_PRSNT1_N` | Single-ended, keep short |

---

## Topology reminder

```text
AXKU15 FPGA (RC)                    FireBird (EP 10EE:0600)
  TX[n] ───────────────────────────►  RX[n]
  RX[n] ◄───────────────────────────  TX[n]
  PERST# ──────────────────────────►  PERST#
  REFCLK ◄── (100 MHz source) ───►  REFCLK
```

On a **Root Complex** carrier, REFCLK is typically **sourced into the RC slot** from a clock oscillator on the carrier or backplane. Confirm Alinx AXKU15 REFCLK source direction in vendor schematic before adding a new oscillator on the backplane.

---

## LED / software gates (not backplane nets)

Silicon validation uses carrier LEDs — no KiCad nets:

| LED | RTL meaning |
|-----|-------------|
| D7 | `user_lnk_up` |
| D11 | `enum_done` |
| D8 | Heartbeat |

CSR: `0x40010114` — see [`RISER_BENCH.md`](../../../docs/axku15/pcie/RISER_BENCH.md).

---

## Audit checklist (for `martriq-kicad-pcie-constraint-auditor`)

- [x] Every `PCIE_TXn_*` / `PCIE_RXn_*` label in schematic matches this table
- [x] REFCLK labels are U12/U11 side at AXKU15 — not AR32/AT32 (DDR refclk)
- [x] PERST# direction: out from AXKU15 zone, in to FireBird zone
- [x] No Ethernet/QSFP nets mixed into PCIe sheet
- [x] Netlist export cross-checked after ERC pass (rev 0.3 — see `netlist_xdc_audit.md`)
