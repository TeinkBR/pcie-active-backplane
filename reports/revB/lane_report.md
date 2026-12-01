# PCIe lane report (rev B, from the routed copper)

Generated from `tools_revb/route_lanes.py` geometry (`lane_report_geometry.csv`) and checked by KiCad DRC (`drc_phaseE4.json`).
Lengths are pad-centre to pad-centre track length. Routing: 85 Ω differential, 0.136 mm width / 0.127 mm gap (JLC calculator, JLC061611-3313A), no vias.

| Direction | Lane | Layer | Route | P (mm) | N (mm) | Intra-pair skew (mm) |
|---|---|---|---|---|---|---|
| RC2EP (J2 TX->J3 RX) | 0 | L1 | straight | 39.58 | 39.58 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 0 | L6 | U around pin-1 end | 120.84 | 120.84 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 1 | L1 | straight | 38.97 | 38.97 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 1 | L6 | U around pin-1 end | 133.29 | 133.29 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 2 | L1 | straight | 38.97 | 38.97 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 2 | L6 | U around pin-1 end | 146.09 | 146.09 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 3 | L1 | straight | 38.97 | 38.97 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 3 | L6 | U around pin-1 end | 158.89 | 158.89 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 4 | L1 | straight | 38.97 | 38.97 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 4 | L6 | U around pin-1 end | 175.69 | 175.69 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 5 | L1 | straight | 38.97 | 38.97 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 5 | L6 | U around pin-1 end | 188.49 | 188.49 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 6 | L1 | straight | 38.97 | 38.97 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 6 | L6 | U around pin-1 end | 201.29 | 201.29 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 7 | L1 | straight | 38.97 | 38.97 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 7 | L6 | U around pin-82 end | 198.71 | 198.71 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 8 | L1 | straight | 39.58 | 39.58 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 8 | L6 | U around pin-82 end | 182.77 | 182.77 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 9 | L1 | straight | 39.58 | 39.58 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 9 | L6 | U around pin-82 end | 169.97 | 169.97 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 10 | L1 | straight | 39.58 | 39.58 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 10 | L6 | U around pin-82 end | 157.17 | 157.17 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 11 | L1 | straight | 39.58 | 39.58 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 11 | L6 | U around pin-82 end | 144.37 | 144.37 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 12 | L1 | straight | 39.58 | 39.58 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 12 | L6 | U around pin-82 end | 131.57 | 131.57 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 13 | L1 | straight | 39.58 | 39.58 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 13 | L6 | U around pin-82 end | 118.77 | 118.77 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 14 | L1 | straight | 39.58 | 39.58 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 14 | L6 | U around pin-82 end | 105.97 | 105.97 | 0.000 |
| RC2EP (J2 TX->J3 RX) | 15 | L1 | straight | 39.58 | 39.58 | 0.000 |
| EP2RC (J3 TX->J2 RX) | 15 | L6 | U around pin-82 end | 93.17 | 93.17 | 0.000 |

## Summary

- J2 TX → J3 RX (L1): 39.0-39.6 mm; lane-to-lane spread 0.6 mm.
- J3 TX → J2 RX (L6, split U): 93.2-201.3 mm; lane-to-lane spread 108.1 mm (≈0.70 ns at ~6.5 ps/mm). This is well inside PCIe receiver lane deskew.
- Longest lane used by the x8 FireBird (lanes 0-7, L6): 201.3 mm.
- Intra-pair skew: 0.000 mm by construction (meanders on the shorter member). KiCad DRC skew check (≤ 0.13 mm, within pairs): **PASS** for all 32 pairs.
- Uncoupled length (KiCad): see the deviation note below.

## Deviation: uncoupled length
The prompt asked for ≤ 3 mm uncoupled length. That is not achievable with the through-hole CEM slot:
- At each connector the inner-row member must travel ~2 mm past the outer row, between the outer pins, before it can converge to the 0.127 mm gap. That is ~3.5 mm per end, ~7 mm per pair.
- The same polarity is on the inner row at both ends, so ~4 mm of meander on the other member is needed to bring skew to 0, and that wire is uncoupled too.
Measured after routing (KiCad DRC): L1 7.1-8.5 mm, L6 6.9-10.0 mm per pair. The DRC rule is set to 10.5 mm with this justification; the only alternative would be a press-fit/SMT slot or accepting skew.

## Not claimed
These are geometric results only. No impedance coupon, TDR or eye measurement exists yet; the SI claim remains "designed to 85 Ω rules".
