---
name: sch-annotation-budget
description: >-
  Cap loud schematic notes so geometry leads: ≤2 story blocks on sheet 10;
  ≤3 loud notes on sheet 20. Demote red/blue prose, couple domain labels to
  outlets, quiet commission warnings.
---

# Schematic Annotation Budget

## Purpose

Industrial sheets read **circuit first, prose second**. Cap loud callouts so MCP-passing sheets stop looking like comment boards.

## Budgets (hard)

| Sheet | Loud / story budget | Guidance |
|-------|---------------------|----------|
| **10** Power | **≤2** power-story text blocks | One L→R reading map + at most one aux/isolation note. No duplicate banners. |
| **20** Interconnect | **≤3** loud notes | (1) Tx↔Rx + RC-perspective, (2) optional SI/impedance pointer, (3) one quiet commission/status. Demote extra red warnings. |
| Root / others | Prefer navigation chrome only | No product novels on root. |

**Loud** = large font, red/bright fill, dashed callout boxes, or banners that compete with symbols at first glance.

## When to use

- Sheet 20 red commission warning dominates the pin encyclopedia
- Sheet 10 domain list floats top-right disconnected from outlets
- Duplicate L→R / power-story banners
- Audit gap: “annotation hierarchy”

## Playbook

1. Inventory text boxes / graphical notes; classify loud vs quiet.
2. Merge duplicates; delete agent residue (`P3: orthogonalized`, etc.).
3. **Sheet 10:** couple domain names to the rail/outlet they name; keep ≤2 story blocks.
4. **Sheet 20:** keep Tx↔Rx + RC-perspective; shrink/recolor commission text; max 3 loud notes.
5. Prefer net labels and bank headers over paragraphs.
6. Re-run `sch_visual_qa` — notes must stay in-frame and non-overlapping.

## Checklist

- [ ] Sheet 10: ≤2 story blocks; domains attached to outlets
- [ ] Sheet 20: ≤3 loud notes; geometry visually louder than prose
- [ ] Brand ban clean; no ADT/MatriQ/FireBird/AXKU15 display names
- [ ] Hier ERC 0; export QA PASS

## Related

- `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md` — annotation budget section
- `sch-a3-page-composer`, `sch-pin-encyclopedia-layout`
- `pcie-backplane-schematic-drawing`
