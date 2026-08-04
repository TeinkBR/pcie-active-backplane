# ALINX Demo Document Delta — MartriQ RC vs `example/01_demo_document`

**Date:** 2026-07-09  
**Agent:** [`martriq-alinx-demo-doc-auditor`](../../.cursor/agents/martriq-alinx-demo-doc-auditor.md)  
**Scope:** Compare-only audit; **do not merge** vendor XDMA demo into MartriQ FireBird RC path.

---

## Folder inventory

| Path | Content | Backplane value |
|------|---------|-----------------|
| `实验教程/` | 24 PDF lab manuals | PCIe speed lab useful for host-side DMA flow |
| `demo/pcie_test_ddr/` | Vivado x16 Gen3 XDMA + DDR4 | Reference BD topology only |
| `demo/xilinx PCIe驱动相关资料/` | Xilinx Windows/Linux driver sources | Host-as-RC driver install patterns |
| *(absent)* | `硬件资料/`, schematics, mechanical | **No** edge pinout or power budgets |

---

## Safe to reuse

| Asset | Use |
|-------|-----|
| [`实验教程/PCIe速度测试例程.pdf`](../../../example/01_demo_document/实验教程/PCIe速度测试例程.pdf) | ALINX lab flow: test-signing, driver install, Qt `pciespeed` host app |
| [`demo/pcie_test_ddr/`](../../../example/01_demo_document/demo/pcie_test_ddr/) | Block Design structure, XDMA IP settings reference |
| LED names in vendor XDC | D8 `user_lnk_up`, D7 calib — **names align** with MartriQ enum gates (verify pin balls differ) |
| Driver pack under `demo/xilinx PCIe驱动相关资料/` | Official Xilinx PCIe driver sources for Windows host experiments |

---

## Do not copy into MartriQ RC

| Vendor demo | MartriQ RC | Risk if merged |
|-------------|------------|----------------|
| XDMA **endpoint** `10EE:903F` | RC + FireBird EP `10EE:0600` | Wrong topology; host sees wrong device class |
| REFCLK **AA12/AA11** | REFCLK **U12/U11** | Vivado Place 30-739 (wrong MGT quad) |
| x16 lanes (all 16) | x8 lanes 0–7 | Pin mismatch vs [`axku15_pcie.xdc`](../../../AXKU15_RC_RTL/constraints/axku15_pcie.xdc) |
| Part `xcku5p-ffvb676` in vendor XCI | `xcku15p-ffve1517` on AXKU15 | Wrong package pin map |
| PERST as input `PCIe_rst_n` | PERST# **output** AP10 | Direction inversion on backplane |

---

## Conflict table (verified 2026-07-09)

| Signal | ALINX `pcie_test_ddr` | MartriQ `axku15_pcie.xdc` | Verdict |
|--------|----------------------|---------------------------|---------|
| REFCLK+ | AA12 | U12 | **CONFLICT** — use MartriQ |
| REFCLK− | AA11 | U11 | **CONFLICT** |
| PERST# | AP10 (`PCIe_rst_n`) | AP10 (`pcie_perstn`) | Pin **matches**; direction differs (EP vs RC) |
| Lane 0 RX | H2/H1 | H2/H1 | Match (compare-only) |
| VID:DID | 10EE:903F | N/A (RC) | EP-only |
| Gen | Gen3 x16 | Gen3 x8 RC | FireBird is **Gen2 EP** — train to Gen2 on link |

Source files:
- Vendor: `example/01_demo_document/demo/pcie_test_ddr/.../PCIe_xdma_0_0.xci`, `ku5p_PCIe.xdc`, `xilinx_xdma_pcie_x0y0.xdc`
- MartriQ: [`AXKU15_RC_RTL/constraints/axku15_pcie.xdc`](../../../AXKU15_RC_RTL/constraints/axku15_pcie.xdc)

---

## PCIe lab manual notes (`PCIe速度测试例程.pdf`)

- Lab describes **x16 XDMA** on AXKU15 with PC slot providing REFCLK.
- Manual text says **x8 connector** on board silk; shipped demo is **x16** — reconcile with ALINX Table 15 + MartriQ XDC, not PDF alone.
- Requires Windows test-signing + Xilinx driver + `pciespeed` GUI.

---

## Missing for KiCad backplane (not in demo folder)

- CEM edge finger map, FireBird mechanical, J13 PEG pinout
- Slot 12 V / 3.3 V current budget
- FireBird / CXP / ORCA documentation

See [`FIREBIRD_CXP_PINMAP.md`](../../../docs/firebird/FIREBIRD_CXP_PINMAP.md) and [`PINMAP.md`](PINMAP.md).

---

## Revision history

| Date | Change |
|------|--------|
| 2026-07-09 | Wave 0 initial audit from plan `demo_doc_firebird_orchestration` |
