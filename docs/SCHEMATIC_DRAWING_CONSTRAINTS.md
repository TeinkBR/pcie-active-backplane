# Schematic Drawing Constraints — TeinkBR PCIe Active Backplane

Human-readable checklist for industrial hierarchical CEM ×16 sheets. Agents must follow this and the export QA rule before publishing PNG/PDF.

## Paper and frame

- Use a consistent paper size (A3 or A2 for dense interconnect; A4 only for sparse sheets).
- Keep **all** symbols, wires, net labels, and notes **inside** the drawing frame with ≥5 mm margin from the border.
- Title block: company **TeinkBR**, product **PCIe Active Backplane**, sheet name, revision, date.
- Revision history table on interconnect sheets when space allows.

## Connector / pin presentation

- CEM ×16 bodies: present **A-row and B-row** clearly; pin numbers readable.
- Place **net labels at pins** (not only at a distant bus stub).
- Group lanes in banks (0–3, 4–7, 8–11, 12–15) with consistent vertical pitch.
- REFCLK / PERST / power pins visually separated from high-speed banks.
- No overlapping stacked free-text on pin rows.

## Hierarchy

- Customer SoT = hierarchical root + child sheets — **not** the flat archival mega-sheet.
- Sheet symbols on the root must match child filenames and titles.
- Future / stub sheets (e.g. FMC) carry a clear demotion banner.

## Before export

1. Hierarchical ERC on customer root (expect 0 for release intent).  
2. Visual QA: no off-page overflow, blank hierarchy, or stacked overlaps.  
3. Export PDF/PNG with fit-to-page / proper paper; reject blanks.  
4. Do **not** claim SI/lab PASS from drawing polish.

## Related agent pack

- `agent/skills/pcie-backplane-schematic-drawing/SKILL.md`
- `agent/skills/pcie-backplane-pcb-silk/SKILL.md`
- `agent/agents/schematic-industrial-drafter.md`
- `agent/rules/schematic-export-qa.mdc`
