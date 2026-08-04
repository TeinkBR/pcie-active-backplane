# Usage — TeinkBR PCIe Active Backplane

## What this board is

A **powered dual-CEM PCIe active backplane** for lab bring-up: two card seats, short Gen3×16-intent interconnect, Mode B local power (brick + isolated aux 12 V), REFCLK distribution, PERST#, and debug test points.

It replaces fragile passive female–female risers when you need **protected slot power** and a stable RC↔EP fixture.

## Typical use cases

1. **FPGA RC + CEM EP** — KU15P-class carrier in the RC silk seat (J2); CEM ×8/×16 EP (frame-grabber, NIC, SSD adapter, etc.) in J3.  
2. **Cold-mate power bring-up** — Mate unpowered cards, apply brick (and optional aux), verify rails, then enable PERST/REFCLK before enumerate.  
3. **Sideband debug** — Probe REFCLK / PERST / slot 12 V / 3.3 V without opening a host chassis.

## RC vs EP

| Role | Silk | Seat | Expectation |
|------|------|------|-------------|
| **RC** | J2 | Edge / carrier | Provides (or forwards) REFCLK; drives link training as Root Complex |
| **EP** | J3 | CEM ×16 slot | Endpoint card; receives REFCLK/PERST; Tx↔Rx crossed to RC |

Do **not** swap cards against silk without redesign — Tx↔Rx and power domains are fixed for Mode B.

## FPGA / card classes (examples)

| Class | Notes |
|-------|-------|
| KU15P-class RC carriers | Xilinx/AMD Kintex UltraScale+ style edge cards used as RC |
| CEM ×16 EP | Full-width endpoints; all 16 lanes wired on the backplane |
| CEM ×8 EP (incl. camera frame-grabbers) | Mate in ×16 slot; lanes 8–15 unused by that card |
| Optional vendor examples | Any CEM-compliant ×8/×16 EP — frame-grabbers, capture cards, etc. |

## Power (summary)

- **J1** — primary +12 V brick (≥90–120 W class recommended)  
- **J4** — optional aux +12 V with FET/Schottky isolation into `VIN_12V` (no uncontrolled paralleling)  
- Per-slot load switches + on-board 3.3 V bucks feed CEM rails  

Details: [`POWER.md`](POWER.md).

## Cold-mate sequence (high level)

1. Power **OFF**. Mate RC and EP mechanically.  
2. Stage A — entry rails only ([`BRINGUP.md`](BRINGUP.md)).  
3. Stage B — REFCLK / PERST continuity and timing.  
4. Stage C — program RC bitstream; wait for EP enumerate indicators / host tools.

## Non-claims

No PCI-SIG CEM certification, no measured Gen3 eye/BER/SI PASS, no hot-plug, no Gen4.
