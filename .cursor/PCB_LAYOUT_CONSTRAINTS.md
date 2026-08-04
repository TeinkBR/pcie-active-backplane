# PCB Layout Constraints — TeinkBR PCIe Active Backplane

Public copper, silk, and SI documentation rules for the dual-CEM ×16 active backplane.

**Edit scope:** Copper and schematic edits are **authorized when commissioned**. Gates before CAM/publish: DRC `shorting_items = 0`, hierarchical ERC shorts = 0, export QA PASS, length/skew report for lanes 0–15 attached.

**Hard visual bar (this op):** `pcb_visual_qa` mandatory; silk floors + `silk_over_copper` on publish legends fixed or waived; brand ban; strip Dwgs debug markers; HS `tracks_crossing` = 0 on lanes 0–15. Full `project_quality_gate` PASS and SI impedance tools are **stretch / non-blocking** — document residuals. See `docs/research/VISUAL_EXCELLENCE_SOURCES.md` (PCB-* IDs).

## Brand / identity (silk + ProjectId) — PCB-10 / PCB-11

- Public silk and Gerber ProjectId: **TeinkBR** / **PCIe Active Backplane** / basename `pcie_active_backplane_x16`.
- Seat legends: `RC` (J2) and `EP` (J3) only — never FireBird, AXKU15, MatriQ, ADT, R33* on public silk or net *display* names.
- Alias map: AXKU15 → RC (J2); FireBird → EP (J3). Match schematic legends (`SLOT_RC_*` / `SLOT_EP_*`).
- Lab-readable power silk: short tokens (`+12V`), polarity, rev — readable after fab.
- Peer adopt (silk/SI): RC/EP everywhere; impedance-named netclasses; length/skew report before CAM; gallery uses KiCad-authoritative board views only.

## Impedance / netclasses

- Prefer impedance-named netclasses (e.g. `85Ohm-diff_PCIe`) with DRC gap/skew awareness; optional `.kicad_dru`.
- Preserve Tx↔Rx class polarity across the backplane (role-swap is intentional; do not “correct” by swapping copper without schematic commission). Annotate from **host (RC) perspective**.
- Lane naming banks: `PCIe_x16.Ln.TX±/RX±` style where net names allow.
- SI tools (`si_calculate_trace_impedance`, `si_validate_length_matching`, etc.) = **stretch** this round — report only unless free wins.

## High-speed copper (lanes 0–15)

- **No HS `tracks_crossing`** on Gen3×16 differential lanes (same-layer unintended crosses). If geometry forces a residual, document a geometric waiver with rationale — do not silently ship.
- Intra-pair skew within project budget; via transitions consistent across a bank.
- Length/skew report for lanes 0–15 required before CAM regen.
- Stub policy: minimize HS stubs; document any intentional stubs in Dwgs/Cmts (not silk).

## CEM / keepout / Dwgs hygiene

- A/B rows, CEM keepouts on Cmts.User / Dwgs.User — not as silk fill.
- No silk on pads, vias, or differential pair necks.
- Aux 12 V isolation geometry must match silk callouts (J1 brick vs J4 aux).
- **Strip** publish Dwgs debug markers: `[P61]`, `TEINKBR_DWGS_APPLIED` (and similar agent stamps).

## Silk floors (PCB-02/03)

- Char height ≥ **1.0 mm** (0.8 mm absolute min); line width ≥ **0.15 mm** (JLCPCB fab floor — not an art standard).
- Target **0** `silk_over_copper` on publish legends (e.g. fix `J2 RC`) or document RefDes waive.
- Prefer legible RC/EP / `+12V` polarity over decorative density.

## Mandatory MCP visual loop (not CLI-only)

1. `kicad_set_project` with PCB path.  
2. `pcb_visual_qa` — no blocking off-board / silk-body collisions (or waived with cite) — **PCB-01/04/05**.  
3. `run_drc` — review silk classes + `shorting_items = 0`; note power `tracks_crossing` residuals.  
4. Optional: `pcb_score_placement` for placement soft warnings.  
5. After silk/Dwgs edits: re-run `pcb_visual_qa` + silk DRC; regen KiCad-authoritative silk PNG/SVG.  

CLI Gerber/SVG export QA remains an adjunct — **not** a substitute for `pcb_visual_qa`.

## CAM / board previews

- Regen Gerbers after copper cleanup; record CAM SHA.
- Board images: **KiCad-authoritative** PCB PNG/SVG only — no fake EasyEDA/JLC chrome.
- Reject empty Gerber-path previews and banned-brand OCR/filename banners.
- Power `tracks_crossing` (known ~5): **document waiver** unless low-risk fix commissioned.

## Do not claim

- CEM certification, Gen3 measured PASS, or lab SI PASS from layout polish alone.
- Full `project_quality_gate` PASS this round (residuals expected — annular/clearance/power crossings).

## Related

- `docs/research/VISUAL_EXCELLENCE_SOURCES.md`
- `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md`
- `agent/skills/pcie-backplane-pcb-silk/SKILL.md`
- `agent/rules/schematic-export-qa.mdc`
