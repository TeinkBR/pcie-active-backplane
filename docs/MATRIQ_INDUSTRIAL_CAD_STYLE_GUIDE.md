# MatriQ Industrial CAD Style Guide

**Date:** 2026-08-01  
**Audience:** Schematic presentation + board documentation exports  
**CAD SoT:** KiCad 9 (`sheets/*` customer PDF · `_4layer` PCB copper/CAM)  
**Companion:** [`INDUSTRIAL_VIZ_BENCHMARK.md`](INDUSTRIAL_VIZ_BENCHMARK.md) · [`SCHEMATIC_PRESENTATION_REVIEW.md`](SCHEMATIC_PRESENTATION_REVIEW.md) · Phase 6.1 report

---

## 1. Toolchain roles (locked)

| Role | Tool |
|------|------|
| CAD SoT | **KiCad 9** + MCP / `kicad-cli` |
| Gallery export | `kicad-cli` PDF/SVG/STEP + MCP `sch_visual_qa` / `pcb_visual_qa` |
| EasyEDA | **Adjunct only** — JLC/BOM hygiene or optional screenshot mirror; **no** copper SoT |
| Forbidden | Regex S-expr hacks; hollow fake hierarchy; EasyEDA dual electrical SoT; IP artwork copy |

---

## 2. Schematic presentation rubric

Score **designer presentation** (chrome). Do **not** inflate with EQ physics / lab claims.

| Rule | Pass criterion |
|------|----------------|
| Left-to-right flow | Power entry reads J1 → protect → switch → buck → slot rails |
| No overlapping free-text stacks | Deduped; stacked callouts cleared |
| No empty hierarchy | Every sheet box maps to a real child with content or honest FUTURE stub |
| Consistent title/rev | Same rev string across customer sheets; company MatriQ / TeinkBR |
| Net/power naming | Stable live names; industrial rename table is future-rev only |
| Connector hygiene | CEM symbols: prefer stock + reading map unless MU pin↔net proven |
| Customer honesty | Sheet 41 = FUTURE stub; flat sch excluded from customer PDF |

**Ignore for gate:** flat archival MCP cosmetic (~17). Prefer per-sheet hier scores + human designer pass.

---

## 3. Sheet conventions

| Sheet | Title pattern | Content duty |
|------:|---------------|--------------|
| 00 | `00 — SYSTEM OVERVIEW` | Sheet boxes + Mode B / RC↔EP callouts only |
| 10 | `10 — POWER INPUT & SLOT POWER` | L→R power story; CPR/SFF presentation callouts (no netlist edits) |
| 20 | `20 — PCIe Gen3×8 · CEM multi-unit reading map` | J2/J3 interconnect; MU map text; stock bodies until B2 proven |
| 25 | `25 — REFCLK 100 MHz HCSL Option A` | Y1 + populate-by-default series R |
| 30 | `30 — TEST POINTS / DEBUG` | Bring-up TP rack |
| 41 | `41 — FMC FUTURE STUB (NOT IN FAB)` | Stub only; no HPC forest in customer package |

---

## 4. PCB visualization / silk rules

| Layer | Use |
|-------|-----|
| F.SilkS | Sparse identity: `12V INPUT`, polarity, `REGULATED PSU >=90W`, Mode B, `J2 RC`, `J3 EP` |
| B.SilkS | Quiet (fab B silk restored from commercial pin) |
| Dwgs.User / Cmts.User | CEM keepouts, insert arrows, mounting clearance — **doc layers**; note CAM impact if ever promoted to silk |
| Copper | Frozen — no ECO for “looks more commercial” |

**CAM policy this pass:** prefer **no** Gerber regen. Silk/Dwgs edits only with explicit human OK + new fab SHA.

---

## 5. Gallery package expectations (Antmicro-class)

```text
industrial_viz_v1/
  README.md          # how to view; SoT pins; non-claims
  img/               # sch_*.png, pcb_*.png, step_iso.png
  pdf/               # hierarchical_full.pdf + per_sheet/
  svg/               # optional board/sch vectors
  step/              # STEP (+ GLB if available)
  SHA256SUMS
```

README **must not** claim: PCI-SIG CEM certification, Gen3 measured eye/BER, L5 Iin/enum PASS, or lab results not annexed.

---

## 6. B2 multi-unit CEM gate

Apply MU symbol swap **only if**:

1. Library pins map 1:1 to live nets (no hollow decorative units)  
2. Hier ERC stays **0** and meaningful  
3. Pin UUID continuity risk accepted by human  

Otherwise: **stock Connector:Bus_PCI_Express_*** + brochure reading map (Phase 6.1 skip).

---

## 7. Rubric weights (designer presentation)

Reuse presentation-review weights:

`(00×1.2 + 10×1.5 + 20×1.5 + 25×1.0 + 30×1.0 + 41×1.0) / 7.2`

**Gate:** designer presentation **≥90** (chrome only).
