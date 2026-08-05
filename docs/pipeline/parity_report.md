# Hero parity report — Pipeline v3 agent 10

**Agent:** `hero-parity-agent`  
**Skill:** `mcp-brochure-architecture-check`  
**Date:** 2026-08-05  
**Product:** TeinkBR PCIe Active Backplane Gen3×16  
**Verdict: PASS**

---

## Inputs

| Artifact | Path |
|----------|------|
| Hero | `gallery/00_cover/teinkbr_architecture_overview.svg` |
| Commercial | `gallery/commercial/teinkbr_product_architecture.svg` |
| Semantics | `docs/pipeline/sheet_semantics.yaml` |
| Manifest | `docs/pipeline/architecture_manifest.yaml` |
| Brochure copy | `docs/pipeline/brochure_text.md` |
| Visual metrics | `docs/pipeline/visual_metrics.json` |
| Engineering SVGs | `gallery/engineering/sheet{10_power,20_pcie,25_refclk}.svg` |

---

## Check 1 — Every hero block ∈ SoT semantics

| Hero block (label) | Manifest id | Semantics evidence | Sheet | Result |
|--------------------|-------------|--------------------|-------|--------|
| HOST / RC (J2) | `host_rc_j2` | `j2_rc_cem_x16` | 20 | PASS |
| PCIe Gen3×16 | `pcie_x16_fabric` | `pcie_lanes_0_15` | 20 | PASS |
| EP add-in (J3) | `ep_j3` | `j3_ep_cem_x16` | 20 | PASS |
| Power (J1 / J4) | `power_entry` (+ `slot_power`) | `j1_brick_12v` + `j4_aux_12v` (+ `slot_rails`) | 10 | PASS |
| REFCLK (Y1) | `refclk_y1` | `y1_hcsl_100m` | 25 | PASS |
| PERST# | `perst` | `perst` / `PCIE_PERST_N` | 20 | PASS |

Hero drawn blocks: **6** (≤8). Callouts: Dual CEM seats / Powered backplane / Common REFCLK — **3** (≤3).  
Labels within budget (block titles + brand subtitle; chrome footer excluded).

**PASS**

---

## Check 2 — Invented fabric hard FAIL (QSFP / DDR / FPGA)

Scanned hero SVG, commercial SVG, brochure copy, and manifest for product-claim invention:

| Token | As product block / datapath? | Context | Result |
|-------|------------------------------|---------|--------|
| QSFP / QSFP28 | No | Non-claim only (“No QSFP…”) | PASS |
| DDR / DDR4 | No | Non-claim only | PASS |
| FPGA datapath / GTY / AXI | No | Non-claim only; README “FPGA engineers” is audience, not on-board fabric | PASS |
| Optical / remote fabric | No | Absent as topology | PASS |

Hero topology matches TeinkBR lock:

```
HOST / RC (J2) → PCIe Gen3×16 (board fabric, Tx↔Rx) → EP add-in (J3)
Side: Power (J1/J4), REFCLK (Y1), PERST#
```

**PASS** — no invented QSFP/DDR/FPGA fabric.

---

## Check 3 — Sheet coverage ≥95% for major domains (10 / 20 / 25)

Major domains required on hero: power (10), PCIe interconnect (20), REFCLK (25).

| Domain | Sheet | Represented on hero? |
|--------|-------|----------------------|
| Power entry / slot rails | 10 | Yes — Power (J1 / J4) |
| PCIe interconnect + PERST | 20 | Yes — HOST/RC, fabric, EP, PERST# |
| REFCLK HCSL | 25 | Yes — REFCLK (Y1) |

Coverage: **3 / 3 = 100%** (≥95%).

Engineering SVG presence for those sheets:

| Sheet | Gallery engineering SVG | Present |
|-------|-------------------------|---------|
| 10 | `gallery/engineering/sheet10_power.svg` | Yes |
| 20 | `gallery/engineering/sheet20_pcie.svg` | Yes |
| 25 | `gallery/engineering/sheet25_refclk.svg` | Yes |

IVS (agent 6): sheet10 **88.0**, sheet20 **90.2**, sheet25 **86.1**. MCP cosmetic all **100**.

**PASS**

---

## Check 4 — Flows evidenced

| Hero relation | Semantics / manifest flow | Result |
|---------------|---------------------------|--------|
| J2 → fabric → J3 | `pcie_gen3_x16_tx_rx_swap` | PASS |
| Power side channel | J1/J4 → SLOT_* → seats | PASS |
| REFCLK side channel | Y1 → PCIE_REFCLK_* → J2/J3 | PASS |
| PERST# side channel | `PCIE_PERST_N` J2↔J3 | PASS |

**PASS**

---

## Summary

| Gate | Result |
|------|--------|
| Every hero block in SoT | PASS |
| No invented QSFP/DDR/FPGA | PASS |
| Domain coverage 10/20/25 ≥95% | PASS (100%) |
| Annotation budget | PASS |
| Flows evidenced | PASS |
| **Overall** | **PASS** |

Parity **PASS** — release-agent (11) may publish.
