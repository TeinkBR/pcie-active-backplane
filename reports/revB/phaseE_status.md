# Phase E status (board setup, placement, routing) — in progress

Rebuild everything with `hardware/pcie_active_backplane_x16/tools_revb/build_all.sh` (run from the project folder). It runs footprints → schematic → ERC/netlist → board → setup → placement → lane routing and stops on the first failure.

## Done
| Step | Result | Commit |
|---|---|---|
| E1 board from netlist | 333 footprints, 687 nets, schematic parity 0 | `4d755cf` |
| E2 stackup + rules | JLC061611-3313A (1.637 mm, ENIG); PCIE_85 0.136/0.127, REFCLK/FMC_100 0.111/0.203 (JLC calculator, signed in); JLC 6-layer minimums | `89c595a` |
| E3 placement | 250 × 205 mm; slots at 40.64 mm pitch; FMC sites with VITA standoffs; passives clustered around their ICs; L6 corridors kept free of THT/vias | `66b1b18`, `18e5009` |
| E4 PCIe lanes | 32 pairs, no vias. L1 39.0-39.6 mm; L6 split U (0-6 left, 7-15 right) 93-201 mm; skew 0; DRC lane-clean. Uncoupled 7-10 mm (3 mm is not achievable with the THT slot; rule 10.5 mm, see `lane_report.md`) | `ca2f3d4` |
| Floorplan fix | J2 slot power moved to top-left above J2's power-pin end; power entry top-right | this commit |
| Freerouting | native CLI v2.5.0 (macOS arm64), SHA-256 verified, in git-ignored `rev-b-inputs/tools/vendor/freerouting-cli/` | — |

## Next (E5-E7)
1. **Power-entry compaction**: fix J1 → Q1/LM74700 → TVS/bulk → F1/F2 in a short row at the top-right, so the 24.6 A entry path is a few cm of pour.
2. **Planes / pours**:
   - L2 and L5: solid GND over the whole board.
   - L3 (12 V class):
     - VIN_12V entry pour.
     - VIN_SLOT strip from F1 to U1 (top-left) and U2 (right area).
     - RC_12V strip from U1 down to J2 pins 1-3 (band above J2, x 12-45).
     - EP_12V strip from U2 through the inter-slot gap band (y 67-96) to J3 pins 1-3.
   - L4 (3.3 V + low speed):
     - VIN_AUX strip from F2 to the aux eFuses, the AON buck and both FMC side columns, along the board edges.
     - RC_3V3 (band above J2).
     - EP_3V3 (gap band).
     - 3V3_AON (clock gap).
     - FMC 3V3/VADJ local pours in each FMC column.
   - Check copper current with IPC-2152 (1 oz inner) and report the numbers.
3. **E6 autorouting**: lock the lane tracks, export Specctra DSN, run Freerouting CLI (`-de … -do … .ses -mp …`), import the SES, and check REFCLK (L1 per the split-route decision) and the FMC_100 pairs.
4. **E7 cleanup**:
   - GND stitching: 5 mm grid near high-speed, 10 mm elsewhere, plus along the U-routes.
   - Fill zones (pcbnew ZONE_FILLER; kicad-cli 9.0.4 has no `--refill-zones`).
   - Silk cleanup.
   - DRC to 0 errors / 0 unconnected / 0 parity.

## Open items for the user
- Bracket-rail M3 holes are at the slot centrelines; the CEM bracket offset is unconfirmed.
- The FMC front standoff pair is single-source (one FMCHUB board).
- The uncoupled-length deviation (above).
