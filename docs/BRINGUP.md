# Backplane Bring-Up — Stages A / B / C

**Hardware:** Custom `matriq_univ_pcie_x16` v0  
**Handoff agents:** [`martriq-kicad-bringup-validator`](../../../.cursor/agents/martriq-kicad-bringup-validator.md) → [`axku15-pcie-riser-hardware-auditor`](../../../.cursor/agents/axku15-pcie-riser-hardware-auditor.md) → [`axku15-quick-riser-enum-bench`](../../../.cursor/agents/axku15-quick-riser-enum-bench.md)

---

## Stage A — Power only (no FPGA enum)

**Power OFF.** Bench unpowered.

| Step | Check | Pass criterion |
|------|-------|----------------|
| A1 | Shorts | No short `VIN_12V` → GND; no short between AXKU15/FireBird 12 V domains |
| A2 | Continuity GND | < 0.5 Ω entry → both zones |
| A3 | Fuse/eFuse | Correct rating; not blown |
| A4 | Reverse-polarity | Simulate with DMM diode test if Schottky/MOSFET OR-ing |

**Power ON** (no FireBird, no AXKU15, or boards unpowered from slot — **entry only**).

| Step | Check | Pass criterion |
|------|-------|----------------|
| A5 | `TP12V_IN` | 12 V ±5% |
| A6 | `TP12V_A` / `TP12V_B` | Both rails present; no collapse under 100 mA load test |
| A7 | `TP3V3` | 3.3 V ±5% if generated on backplane |
| A8 | Power-good | PG signal asserts per design |

**Abort:** smoke, hot fuse, rail > ±10%, backfeed between domains.

---

## Stage B — Sideband (REFCLK / PERST#)

**Preconditions:** Stage A PASS; AXKU15 JTAG programmed with RC bitstream using U12/U11 REFCLK ([`axku15_pcie.xdc`](../../../AXKU15_RC_RTL/constraints/axku15_pcie.xdc)).

| Step | Tool | Probe | Pass criterion |
|------|------|-------|----------------|
| B1 | DMM | REFCLK continuity edge ↔ FireBird end | < 2 Ω |
| B2 | DMM | PERST# continuity | < 2 Ω |
| B3 | Scope | `TP_REFCLK` | ~100 MHz; not dead |
| B4 | Scope | `TP_PERST` | Deassert (high) ≥100 ms after 12 V stable (CEM timing) |
| B5 | DMM | Slot 12 V / 3.3 V at FireBird end | In spec |

**Does NOT prove:** lane SI, Gen2/Gen3 training, CXP path.

---

## Stage C — PCIe enumeration (FireBird)

**Preconditions:** Stage B PASS; ORCA **OFF**; CXP disconnected.

| Step | Action | Pass criterion |
|------|--------|----------------|
| C1 | Mate FireBird on backplane (not host slot) | Mechanical seated |
| C2 | J13 PEG | Apply 12 V **only if** required per [`PINMAP.md`](PINMAP.md) |
| C3 | JTAG program | `axku15_rc.bit` or `axku15_minimal_rc.bit` |
| C4 | Wait ≥30 s | Observe LEDs |
| C5 | LED gate | D8 blink, **D7 ON**, **D11 ON** |
| C6 | Optional CSR | Read `0x40010114` via hw_axi |

| Outcome | Next |
|---------|------|
| D7+D11 PASS | CXP / camera phases per closed-loop plan |
| D7 OFF | [`axku15-pcie-riser-hardware-auditor`](../../../.cursor/agents/axku15-pcie-riser-hardware-auditor.md) — SI / lane swap |
| D7 ON, D11 OFF | PERST timing, FireBird power, RTL enum |

---

## Lab log template

```text
Date:
Backplane rev:
Stage A: PASS/FAIL — notes:
Stage B: PASS/FAIL — REFCLK MHz, PERST ms:
Stage C: PASS/FAIL — D7/D11/D8:
Bitstream:
J13 PEG used: Y/N
```

Save logs to `hardware/matriq_univ_pcie_x16/reports/bringup_YYYYMMDD.md`.
