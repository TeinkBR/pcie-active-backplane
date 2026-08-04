# Bring-up — TeinkBR PCIe Active Backplane

Concise lab sequence. **No SI/lab PASS claims** — stages gate mechanical/power/sideband readiness only.

**Hardware:** `hardware/pcie_active_backplane_x16/`

---

## Stage A — Power only (no FPGA enum)

**Power OFF.** Bench unpowered.

| Step | Check | Criterion |
|------|-------|-----------|
| A1 | Shorts | No short `VIN_12V` → GND; no short between RC/EP 12 V domains |
| A2 | GND continuity | < 0.5 Ω entry → both zones |
| A3 | Fuse / eFuse | Correct rating; not blown |
| A4 | Reverse-polarity path | Diode/MOSFET OR orientation sane |

**Power ON** (cards unpowered or not installed — **entry only**).

| Step | Check | Criterion |
|------|-------|-----------|
| A5 | `TP12V_IN` / entry | 12 V ±5% |
| A6 | Per-slot 12 V TPs | Present; no collapse under light load |
| A7 | Per-slot 3.3 V | 3.3 V ±5% if generated on backplane |
| A8 | Power-good | PG asserts per design |

**Abort:** smoke, hot fuse, rail > ±10%, backfeed between domains.

---

## Stage B — Sideband (REFCLK / PERST#)

**Preconditions:** Stage A OK; RC programmed or ready with REFCLK constraints.

| Step | Tool | Probe | Criterion |
|------|------|-------|-----------|
| B1 | DMM | REFCLK continuity RC↔EP | < 2 Ω |
| B2 | DMM | PERST# continuity | < 2 Ω |
| B3 | Scope | REFCLK TP | ~100 MHz class; not dead |
| B4 | Scope | PERST TP | Deassert (high) after 12 V stable (CEM timing class) |
| B5 | DMM | Slot 12 V / 3.3 V at EP | In spec |

**Does not prove:** lane SI, Gen2/Gen3 training, camera/data path.

---

## Stage C — PCIe enumerate (class example)

**Preconditions:** Stage B OK; data links (camera, etc.) disconnected if unused.

| Step | Action | Criterion |
|------|--------|-----------|
| C1 | Mate RC + EP (cold) | Mechanically seated to silk roles |
| C2 | Aux PEG / brick | Apply only if card requires per pinmap |
| C3 | Program RC bitstream | KU15P-class RC image |
| C4 | Wait ≥30 s | Observe card LEDs / host `lspci` |
| C5 | Enum gate | EP appears or card link LEDs indicate train |

| Outcome | Next |
|---------|------|
| Enum OK | Application / camera phases per your closed-loop plan |
| No link | Lane polarity, PERST timing, EP power, RC bitstream |

---

## Lab log template

```text
Date:
Backplane rev:
Stage A: OK/FAIL — notes:
Stage B: OK/FAIL — REFCLK MHz, PERST ms:
Stage C: OK/FAIL — enum evidence:
Bitstream:
Aux/PEG used: Y/N
```

Save logs under `hardware/pcie_active_backplane_x16/reports/bringup_YYYYMMDD.md`.
