---
name: sch-industrial-layout-rules
description: >-
  A3 industrial layout targets for TeinkBR sheets 10/20/25: critical area,
  whitespace, connector edge, Industrial Visual Score weights. Reuse a3/pin/annotation skills.
---

# Industrial Layout Rules (TeinkBR A3)

## Purpose

Shared composition targets for layout agents 3–5 and scoring agent 6.

## When to use

- `sheet20-layout-agent`, `sheet10-layout-agent`, `sideband-agent`, `svg-audit-agent`
- Alongside `sch-a3-page-composer`, `sch-pin-encyclopedia-layout`, `sch-annotation-budget`, `mcp-sch-score-filter`

## Area budget (A3 engineering sheets)

| Region | Target |
|--------|--------|
| Critical block area | ≥65% of content ink |
| Whitespace | 15–30% |
| Connector edge band | ~10% |
| Title/footer chrome | ~5% |

## Industrial Visual Score

```
IVS = 0.40*topology + 0.30*grouping + 0.20*annotation + 0.10*whitespace
```

Record in `visual_metrics.json`. MCP `sch_cosmetic_score` ≥80 still required.

## Sheet-specific

- **20:** L→R RC (J2) → lane encyclopedia → EP (J3); Tx↔Rx note; no MU CEM
- **10:** L→R dual-feed host boundary → protection → bucks → `SLOT_*`
- **25:** Infrastructure band (CLOCK/power notes/RESET pointer); no PCIe pin edits

## Hard bans

- Invented QSFP/DDR/FPGA fabric annotation
- Connectivity churn unless commissioned
- Foreign-sheet edits
