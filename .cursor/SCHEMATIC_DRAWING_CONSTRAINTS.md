# Schematic Drawing Constraints — TeinkBR PCIe Active Backplane

Human-readable checklist for industrial hierarchical CEM ×16 sheets. Agents must follow this and the export QA rule before publishing PNG/PDF.

**Edit scope:** When commissioned, **connectivity and copper edits are allowed**. After any such edit: hierarchical ERC shorts = 0, DRC shorting_items = 0 (PCB), and export QA PASS are required before publish.

## Brand ban (hard — public surfaces)

Do **not** place these on public silk, title blocks, sheet banners, or net *display* names for publish:

| Banned | Public substitute |
|--------|-------------------|
| MatriQ / matriq_* product strings | TeinkBR / `pcie_active_backplane_x16` |
| ADT, R33* | Omit (no cable-riser branding) |
| AXKU15 (legacy RC card alias) | `RC` / `SLOT_RC_*` |
| FireBird / Firebird (legacy EP card alias) | `EP` / `SLOT_EP_*` |

Internal aliases map **AXKU15 → RC (J2)** and **FireBird → EP (J3)**. Skip proprietary cable-riser IP and wrong topologies (Gen2×4 switch/FPC as netlist template, un-audited power_out pin types, forced USB-PD/multi-OR onto J1/J4).

## Peer patterns adopted (open hardware)

| # | Adopt |
|---|--------|
| 1 | RC/EP identity everywhere — same legend in sch text + PCB silk |
| 2 | One loud Tx↔Rx role-swap note on interconnect + near RC seat |
| 3 | SI rules as product docs — Z0 / skew / stub policy in `docs/` + Dwgs |
| 4 | Function-named hierarchy — root = navigation; A/B pin rows on interconnect |
| 5 | Power L→R — entry → OR/protect → rails → PG/PERST |
| 6 | Impedance-named netclasses (e.g. `85Ohm-diff_PCIe`) + DRC skew/gap awareness |
| 7 | Lane bus naming banks `PCIe_x16.Ln.TX±/RX±` |
| 8 | CEM hygiene — A/B rows, CEM names, keepouts on Cmts/Dwgs not silk |
| 9 | Lab-readable power silk — short tokens, polarity, rev |
| 10 | Gallery — hero + IO map + stackup + sch PDF; short README |

**Skip:** proprietary cable-riser artwork; openPCIE Gen2×4 switch/FPC as netlist template; un-audited `power_out` pin types; forced USB-PD/multi-OR onto J1/J4; heavy EMS video dumps in customer README.

## Paper and frame

- Use a consistent paper size (A3 or A2 for dense interconnect; A4 only for sparse sheets).
- Keep **all** symbols, wires, net labels, and notes **inside** the drawing frame with ≥5 mm margin from the border.
- Title block: company **TeinkBR**, product **PCIe Active Backplane**, sheet name, revision, date.
- Revision history table on interconnect sheets when space allows.
- No off-frame content.

## Connector / pin presentation (sheet 20)

- CEM ×16 bodies: present **A-row and B-row** clearly; pin numbers readable (pin encyclopedia density).
- Place **net labels at pins** (not only at a distant bus stub).
- Group lanes in banks (0–3, 4–7, 8–11, 12–15) with consistent vertical pitch; lane bus style `PCIe_x16.Ln.TX±/RX±` where practical.
- Sideband group (REFCLK / PERST / power) visually separated from high-speed banks.
- **One permanent loud Tx↔Rx role-swap note** on interconnect and near the RC seat (CEM Tx at one seat is Rx at the other).
- No overlapping stacked free-text on pin rows.
- Root sheet = navigation only; A/B pin rows belong on interconnect, not the root.

## Power (sheet 10)

- Draw dual-feed **left → right**: entry (J1 brick + J4 aux) → OR/protect → rails → PG/PERST.
- Lab-readable power silk tokens (`+12V`, polarity); aux isolation called out in notes.
- Do not force USB-PD / multi-OR triad onto the J1/J4 brick+aux product.

## Hierarchy

- Customer SoT = hierarchical root + child sheets — **not** the flat archival mega-sheet.
- Sheet symbols on the root must match child filenames and titles.
- Future / stub sheets (e.g. FMC) carry a clear demotion banner.
- CEM hygiene: A/B rows, CEM pin names; keepouts on Cmts/Dwgs not silk; re-type pins for backplane ERC.

## Before export

1. Hierarchical ERC on customer root (expect 0 shorts for release intent).  
2. Visual QA: no off-page overflow, blank hierarchy, or stacked overlaps.  
3. Export PDF/PNG with fit-to-page / proper paper; reject blanks.  
4. Export QA must reject OCR/filename banners containing banned brands.  
5. Do **not** claim SI/lab PASS or CEM cert from drawing polish.

## Related

- `docs/PCB_LAYOUT_CONSTRAINTS.md` — copper / silk / SI documentation
- `agent/skills/pcie-backplane-schematic-drawing/SKILL.md`
- `agent/skills/pcie-backplane-pcb-silk/SKILL.md`
- `agent/agents/schematic-industrial-drafter.md`
- `agent/rules/schematic-export-qa.mdc`
