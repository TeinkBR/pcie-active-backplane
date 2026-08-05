# TeinkBR brochure copy — Pipeline v3 agent 9

**Product:** TeinkBR PCIe Active Backplane Gen3×16  
**Hero:** `gallery/00_cover/teinkbr_architecture_overview.svg`  
**Manifest:** `docs/pipeline/architecture_manifest.yaml`  
**Lock:** Powered dual-slot PCIe CEM active backplane — **no** QSFP / DDR / FPGA fabric claims.

---

## Product statement

TeinkBR is a **powered dual-slot PCIe CEM Gen3×16 active backplane**: a host/root-complex seat (**J2**) and an endpoint add-in seat (**J3**) linked by on-board lane fabric with Tx↔Rx role-swap, plus dedicated **12 V power entry**, **100 MHz HCSL REFCLK**, and **PERST#** sideband. It is an interconnect and power delivery product — not an optical, memory, or FPGA datapath platform.

---

## Interface table

| Interface | Ref | Role | Sheet |
|-----------|-----|------|-------|
| Host / RC CEM ×16 | J2 | Root-complex / host seat | 20 |
| EP CEM ×16 | J3 | Endpoint add-in seat | 20 |
| PCIe Gen3×16 fabric | J2↔J3 | Lanes 0–15, Tx↔Rx role-swap | 20 |
| PERST# | PCIE_PERST_N | RC↔EP reset sideband | 20 |
| 12 V brick entry | J1 | Primary external power | 10 |
| Aux 12 V entry | J4 | Optional dual-feed aux | 10 |
| Slot rails | SLOT_RC_* / SLOT_EP_* | 12 V + 3V3 to CEM seats | 10 → 20 |
| REFCLK 100 MHz HCSL | Y1 → PCIE_REFCLK_P/N | Common clock to seats | 25 → 20 |

---

## SoT sheet index

| Sheet | File | Story |
|-------|------|-------|
| 00 | `sheets/00_hierarchical_root.kicad_sch` | Hierarchy navigation |
| 10 | `sheets/10_power_entry.kicad_sch` | Host PSU boundary → product `SLOT_*` rails |
| 20 | `sheets/20_pcie_interconnect.kicad_sch` | J2 RC → lane fabric → J3 EP + PERST# |
| 25 | `sheets/25_refclk_hcsl.kicad_sch` | CLOCK infrastructure (Y1 HCSL) |
| 30 | `sheets/30_debug_testpoints.kicad_sch` | Bring-up probes (support) |
| 41 | `sheets/41_fmc_expansion.kicad_sch` | Future FMC stub — **not in fab** |

CAD root: `hardware/pcie_active_backplane_x16/`.

---

## Engineering evidence (gallery)

| Artifact | Path |
|----------|------|
| Architecture hero | `gallery/00_cover/teinkbr_architecture_overview.svg` |
| Commercial architecture | `gallery/commercial/teinkbr_product_architecture.svg` |
| Sheet 10 SVG | `gallery/engineering/sheet10_power.svg` |
| Sheet 20 SVG | `gallery/engineering/sheet20_pcie.svg` |
| Sheet 25 SVG | `gallery/engineering/sheet25_refclk.svg` |
| Visual metrics | `docs/pipeline/visual_metrics.json` |
| Sheet reviews | `docs/pipeline/sheet{10,20,25}_review.md` |

MCP cosmetic scores (child sheets): **10 / 20 / 25 = 100**. Industrial Visual Scores (agent 6): **88.0 / 90.2 / 86.1**.

---

## Non-claims

- No QSFP28 / optical fabric  
- No DDR4 / memory datapath  
- No on-board FPGA GTY / AXI fabric  
- No PCI-SIG CEM certification, Gen4, or hot-plug claims  
- No measured eye / BER / SI PASS claims in this brochure layer  

---

## 5s / 20s / 60s read (hero)

| Time | Message |
|------|---------|
| 5s | TeinkBR dual CEM: host J2 ↔ EP J3 over Gen3×16 |
| 20s | Side channels Power (J1/J4), REFCLK (Y1), PERST# |
| 60s | Every block maps to SoT sheets 10 / 20 / 25; no invented fabrics |

*No electrical or CAD edits by this agent.*
