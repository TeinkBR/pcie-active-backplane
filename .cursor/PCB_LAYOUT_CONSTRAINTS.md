# PCB Layout Constraints — TeinkBR PCIe Active Backplane

Public copper, silk, and SI documentation rules for the dual-CEM ×16 active backplane.

**Edit scope:** Copper and schematic edits are **authorized when commissioned**. Gates before CAM/publish: DRC `shorting_items = 0`, hierarchical ERC shorts = 0, export QA PASS, length/skew report for lanes 0–15 attached.

## Brand / identity (silk + ProjectId)

- Public silk and Gerber ProjectId: **TeinkBR** / **PCIe Active Backplane** / basename `pcie_active_backplane_x16`.
- Seat legends: `RC` (J2) and `EP` (J3) only — never FireBird, AXKU15, MatriQ, ADT, R33* on public silk or net *display* names.
- Alias map: AXKU15 → RC (J2); FireBird → EP (J3). Match schematic legends (`SLOT_RC_*` / `SLOT_EP_*`).
- Lab-readable power silk: short tokens (`+12V`), polarity, rev.
- Peer adopt (silk/SI): RC/EP everywhere; impedance-named netclasses; length/skew report before CAM; gallery uses KiCad-authoritative board views only.

## Impedance / netclasses

- Prefer impedance-named netclasses (e.g. `85Ohm-diff_PCIe`) with DRC gap/skew awareness; optional `.kicad_dru`.
- Preserve Tx↔Rx class polarity across the backplane (role-swap is intentional; do not “correct” by swapping copper without schematic commission).
- Lane naming banks: `PCIe_x16.Ln.TX±/RX±` style where net names allow.

## High-speed copper (lanes 0–15)

- **No HS `tracks_crossing`** on Gen3×16 differential lanes (same-layer unintended crosses). If geometry forces a residual, document a geometric waiver with rationale — do not silently ship.
- Intra-pair skew within project budget; via transitions consistent across a bank.
- Length/skew report for lanes 0–15 required before CAM regen.
- Stub policy: minimize HS stubs; document any intentional stubs in Dwgs/Cmts (not silk).

## CEM / keepout hygiene

- A/B rows, CEM keepouts on Cmts.User / Dwgs.User — not as silk fill.
- No silk on pads, vias, or differential pair necks.
- Aux 12 V isolation geometry must match silk callouts (J1 brick vs J4 aux).

## CAM / board previews

- Regen Gerbers after copper cleanup; record CAM SHA.
- Board images: **KiCad-authoritative** PCB PNG/SVG only — no fake EasyEDA/JLC chrome.
- Reject empty Gerber-path previews and banned-brand OCR/filename banners.

## Do not claim

- CEM certification, Gen3 measured PASS, or lab SI PASS from layout polish alone.

## Related

- `docs/SCHEMATIC_DRAWING_CONSTRAINTS.md`
- `agent/skills/pcie-backplane-pcb-silk/SKILL.md`
- `agent/rules/schematic-export-qa.mdc`
