# AXKU15 + FireBird Backplane — Architecture (v1.0)

**Status:** v1.0 2026-07-09 (Gemini feedback fix pass)  
**Project:** `hardware/matriq_univ_pcie_x16/`  
**Orchestrator:** [`martriq-kicad-backplane-orchestrator`](../../../.cursor/agents/martriq-kicad-backplane-orchestrator.md)

---

## Purpose

Replace the fragile **passive PCIe x16 female–female riser** with a **lab carrier/backplane** that provides:

1. **Protected external 12 V power entry** (single PSU, common ground)
2. **Independent protected slot power** for AXKU15 (RC) and FireBird (EP)
3. **Short, controlled PCIe Gen3 interconnect** (lanes + REFCLK + PERST# + sideband)
4. **FMC1/FMC2 HPC mezzanine** on AXKU15 branch (v1)
5. **Probe-friendly debug test points**

This is **not** a microcontroller board. It is **power + interconnect + fixture** only.

---

## v1 scope (IN)

| Zone | Function |
|------|----------|
| **Power entry** | 10 A fuse, Schottky RPP, **TPS22810** 12 V / 6 A per slot, **TPS54302** 3.3 V buck per slot |
| **Zone A — AXKU15** | `Bus_PCI_Express_x8` edge / `martriq:AXKU15_PCIe_Edge_x8` |
| **Zone B — FireBird** | `Bus_PCI_Express_x16` CEM / `martriq:PCIe_CEM_x16_Slot` |
| **PCIe link** | Direct J2↔J3 x8 lanes, REFCLK, PERST# (no pin-header stubs) |
| **FMC** | Samtec ASP-134602-01 HPC ×2 on AXKU15 side — sheet 41 |
| **Debug** | TP1–TP8: 12 V, dual 3.3 V, REFCLK, PERST#, GND |

## v1 scope (OUT)

| Item | Notes |
|------|-------|
| **QSFP28 / CMAC** | FPGA-side only |
| **Host PC PCIe** | JTAG + optional RJ45/QSFP |
| **FireBird J13 PEG** | DNP until Active Silicon pinout confirmed |

---

## Topology

```text
External 12 V PSU
       │
  [F1 10A / Schottky / TPS22810 ×2]
       ├──────────────────┬──────────────────┐
       ▼                  ▼                  ▼
  Zone A AXKU15      Zone B FireBird      Debug TP
  + FMC1/FMC2        (CEM x16 slot)
       │                  │
       └──── PCIe x8 ─────┘
            REFCLK, PERST#, GND
```

**Mode B (unchanged):** FireBird is **always** on AXKU15 fabric — never in host PC slot.

---

## Power domains (v1)

| Domain | Backplane part | Rating |
|--------|----------------|--------|
| SLOT_12V_AXKU15 | U1 TPS22810 | 12–18 V, 6 A |
| SLOT_12V_FIREBIRD | U2 TPS22810 | 12–18 V, 6 A |
| SLOT_3V3_AXKU15 | U4 TPS54302 | 3 A |
| SLOT_3V3_FIREBIRD | U5 TPS54302 | 3 A |

**P0 fix (v0.3):** TPS2051 (6.5 V max) removed — was wired to 12 V.

---

## Hierarchical schematic sheets

| Sheet | File | Status |
|-------|------|--------|
| Hierarchical root | `sheets/00_hierarchical_root.kicad_sch` | Sheet instances 10/20/30/41 |
| Power entry | `sheets/10_power_entry.kicad_sch` | v1 TPS22810 + TPS54302 |
| PCIe interconnect | `sheets/20_pcie_interconnect.kicad_sch` | Bus_PCI_Express J2/J3 |
| Debug test points | `sheets/30_debug_testpoints.kicad_sch` | TP1–TP8 |
| FMC expansion | `sheets/41_fmc_expansion.kicad_sch` | FMC1/FMC2 HPC |
| Flat (PCB pipeline) | `matriq_univ_pcie_x16.kicad_sch` | MCP netlist source |

---

## Validation ladder

1. Toolchain doctor PASS
2. ERC clean on all sheets + flat root
3. DRC clean after J2↔J3 routing
4. SPICE v1 PASS — `reports/spice_power_v1.json`
5. Hyperlynx/ADS SI sign-off — **required before fab**
6. Bring-up Stages A–C — [`BRINGUP.md`](BRINGUP.md)

---

## Related docs

- [`reports/gemini_feedback_review_20260709.md`](../reports/gemini_feedback_review_20260709.md)
- [`PINMAP.md`](PINMAP.md)
- [`FPGA_NET_CROSSREF.md`](FPGA_NET_CROSSREF.md)
