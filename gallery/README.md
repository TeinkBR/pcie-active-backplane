# Gallery — TeinkBR industrial package (Pipeline v3)

**Product:** TeinkBR PCIe Active Backplane Gen3×16  
**CAD SoT:** `hardware/pcie_active_backplane_x16/` — hierarchical `sheets/*` + `*_4layer.kicad_pcb`  
**Render SoT:** [`viz/`](../viz/) — this `gallery/` tree is a **full synced customer mirror** for GitHub browsing (not a symlink).

## Cover (architecture hero)

| Role | Path |
|------|------|
| **Cover / product architecture** | [`00_cover/teinkbr_architecture_overview.svg`](00_cover/teinkbr_architecture_overview.svg) |
| PNG mirror (GitHub) | [`img/teinkbr_architecture_overview.png`](img/teinkbr_architecture_overview.png) |

Cover = TeinkBR-real topology only: **HOST/RC (J2) ↔ Gen3×16 ↔ EP (J3)** with side channels Power (J1/J4), REFCLK (Y1), PERST#. **No** QSFP / DDR / FPGA fabric.

## Engineering (SoT sheets)

| Sheet | Role | SVG | PNG |
|-------|------|-----|-----|
| 10 | Power entry | [`engineering/sheet10_power.svg`](engineering/sheet10_power.svg) | [`img/sch_10_power.png`](img/sch_10_power.png) |
| 20 | PCIe interconnect | [`engineering/sheet20_pcie.svg`](engineering/sheet20_pcie.svg) | [`img/sch_20_pcie.png`](img/sch_20_pcie.png) |
| 25 | REFCLK HCSL | [`engineering/sheet25_refclk.svg`](engineering/sheet25_refclk.svg) | [`img/sch_25_refclk.png`](img/sch_25_refclk.png) |

## Commercial

| Artifact | Path |
|----------|------|
| Product architecture (brochure layer) | [`commercial/teinkbr_product_architecture.svg`](commercial/teinkbr_product_architecture.svg) |

May alias or enrich the cover with copy from `docs/pipeline/brochure_text.md`. Still TeinkBR-real; not a separate invented product.

## Navigation (demoted)

[`img/sch_00_root.png`](img/sch_00_root.png) — **hierarchy navigation only**, not the product story. Prefer the architecture cover above.

Legacy A1 presentation composite [`img/sch_brochure_product.png`](img/sch_brochure_product.png) / [`pdf/brochure_product_A1.pdf`](pdf/brochure_product_A1.pdf) remains for archival browse; **cover hero is now** `00_cover/teinkbr_architecture_overview.svg`.

## SoT sheet index

| Sheet | File | Story |
|-------|------|-------|
| 00 | `sheets/00_hierarchical_root.kicad_sch` | Hierarchy navigation |
| 10 | `sheets/10_power_entry.kicad_sch` | Power entry → `SLOT_*` rails |
| 20 | `sheets/20_pcie_interconnect.kicad_sch` | J2 ↔ Gen3×16 ↔ J3 + PERST# |
| 25 | `sheets/25_refclk_hcsl.kicad_sch` | 100 MHz HCSL REFCLK (Y1) |
| 30 | `sheets/30_debug_testpoints.kicad_sch` | Debug probes |
| 41 | `sheets/41_fmc_expansion.kicad_sch` | FMC stub — not in fab |

## How to view (mirrors)

1. **Cover hero:** [`00_cover/teinkbr_architecture_overview.svg`](00_cover/teinkbr_architecture_overview.svg)
2. Engineering SoT SVGs: [`engineering/`](engineering/)
3. Schematics PDF (correct paper per sheet): [`pdf/per_sheet/`](pdf/per_sheet/) — A4 root/debug/FMC; **A3** `10` / `20` / `25`
4. Multipage bundle: [`pdf/customer_sheets.pdf`](pdf/customer_sheets.pdf) (= [`hierarchical_full.pdf`](pdf/hierarchical_full.pdf)) — **mixed A4+A3**
5. PNG gallery: [`img/`](img/)
6. Integrity: [`SHA256SUMS`](SHA256SUMS)
7. Export QA: [`reports/export_qa.txt`](reports/export_qa.txt) must read **EXPORT_QA PASS**

## Pipeline artifacts

Parity and release notes live under [`docs/pipeline/`](../docs/pipeline/) (`parity_report.md`, `release_notes_v3.md`, `visual_metrics.json`).

## Board previews

Board images are **KiCad-authoritative** layer/composite renders (top, bottom, silk). They are not EasyEDA/JLC online viewer captures.

## Non-claims

- No PCI-SIG CEM certification
- No measured Gen3/Gen4 eye / BER / SI PASS
- No hot-plug
- No QSFP / DDR / on-board FPGA datapath
