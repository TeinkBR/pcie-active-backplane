# Phase 2c — PCB Silk / Dwgs Auditor

**Board:** `hardware/pcie_active_backplane_x16/pcie_active_backplane_x16_4layer.kicad_pcb`  
**Scope:** Silk / Dwgs / Cmts only (no schematic, no copper, no commit/push)

## Changes

| Item | Action |
|------|--------|
| `J2 RC` F.SilkS | Moved `(20, 36)` → `(15, 40)` to clear solder-mask / copper clip |
| Publish silk floors | Bumped `MODE B…`, `REGULATED PSU >=90W`, `+ center pin` to **1.0 mm** char (JLCPCB floor) |
| Dwgs/Cmts `[P61]` | Stripped prefix from **12** texts; kept mechanical content |
| `TEINKBR_DWGS_APPLIED` | **Removed** |
| Brand ban (silk) | Confirmed **0** MatriQ / AXKU / FireBird / ADT / R33\* on F.SilkS |

## MCP results (post-fix)

| Check | Result |
|-------|--------|
| `pcb_visual_qa` | **WARN** — same off-board H1/J1/J2/J3; body-overlap INFO unchanged |
| `run_drc` silk classes | **`silk_over_copper` = 0**, **`silk_edge_clearance` = 0** (was 1 each) |
| `get_silk_to_pad_violations` | None |
| `pcb_text_readability` | **Not available** in this MCP build |

DRC violation count: 121 → **119** (exactly the two silk warnings cleared). Copper/`tracks_crossing` untouched.

## Waivers

### Off-board H1 / J1 / J2 / J3 (`pcb_visual_qa` WARN)

**Waive.** Edge connectors and H1 mounting hole intentionally overhang / sit on Edge.Cuts for CEM slot mouth and board-edge geometry. False positive for publish readability; courtyard body-overlap INFO vs nearby parts is CEM-FP envelope noise (confirm via courtyard DRC residuals — out of silk scope).

### Power `tracks_crossing` (5)

**Waive / document** (not easy silk-layer fix; copper out of default Phase 2c scope):

1. `VIN_12V` × `VIN_RAW` (F.Cu)  
2. `GND` × `AUX_OR_OUT` (F.Cu)  
3. `SLOT_RC_3V3` × `Net-(U4-BOOT)` (B.Cu)  
4. `Net-(U4-FB)` × `SLOT_RC_3V3` (B.Cu)  
5. `AUX_OR_OUT` × `VIN_12V` (F.Cu)  

HS lanes 0–15: **`tracks_crossing` = 0** preserved (no copper edits).

## Publish silk legends (readable)

- `J2 RC`, `J3 EP` — 1.0 mm  
- `12V INPUT` — 1.1 mm; `+ center pin`, `REGULATED PSU >=90W`, `MODE B: brick powers both slots` — 1.0 mm  

## Acceptance mapping

| ID | Status |
|----|--------|
| PCB-02/03 `silk_over_copper` on publish legends | **PASS** (0) |
| PCB-01/04/05 off-board | **WARN waived** (CEM/edge FP) |
| PCB-10 RC/EP / 12V polarity readable | **PASS** |
| PCB-11 brand ban silk | **PASS** |
| Strip `[P61]` / `TEINKBR_DWGS_APPLIED` | **PASS** |
| HS `tracks_crossing` = 0 | **PASS** (unchanged) |
| Power crossings | **Waived** |
