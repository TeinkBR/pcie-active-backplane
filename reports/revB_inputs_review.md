# Rev B input review (2026-12-01)

Searched: this worktree (including the new `rev-b-inputs/`), `~/Downloads/Cursor/MatriQ_PCIe_Active_Backplane_Engineering_Report/`, `~/Downloads/Cursor/matriq-pcie-active-backplane/` and `~/Downloads/Cursor/matriq-pcie-rc-ep/` (including `vendor/` and the `PCIexpress-KiCad` library in `docs/phase6_pcb/research/`), plus a disk-wide search for FMC carrier layouts.

The vendor PDFs in `rev-b-inputs/` are **not committed**, because the Samtec note's terms forbid redistribution. Only derived numbers are recorded here.

## 1. PCIe x16 slot: not resolved

| Source | What it is | Usable for the land pattern? |
|---|---|---|
| `rev-b-inputs/slot/vendor/TE_2-1761465-4_product_data.pdf` | TE **2-1761465-4: right-angle** x16, 9.4 mm high, 19.6 mm wide | **No.** The card lies parallel to the board, which is the wrong part for vertical slots at 40.64 mm pitch. |
| `rev-b-inputs/slot/vendor/TE_PCIe_card_edge_catalog.pdf` | TE family catalog. Vertical 1612163-x (plastic posts) / 1775800/1-x (metal hold-downs): A = 89, C = 73.15, N = 70 mm for 164 pos; 11.65 / 14.5 mm REF to key; 7.2 mm body depth; 11 mm height | **No.** Body and post dimensions only. It has no hole rows, row spacing or drill sizes ("request customer drawing"). |
| `PCIexpress-KiCad/.../PCIexpress_x16.kicad_mod` (CERN OHL) | Card-edge gold fingers (add-in card side) | No. This is the same mistake as rev A. |

Still needed: the customer drawing / recommended PCB layout for a **vertical THT** x16 slot, for example TE 1612163-x / 1775801-x or Amphenol 10018783-10203TLF.

## 2. TPS25982 (RGE0024M): resolved

From `TPS25982_SLVSEI3D.pdf` (Rev. D, May 2026), pages 5-6 and 55-57:

- Pinout matches the prompt exactly: IN 1/2/3/16 + pad 25; GND 4/5/14 + pad 26; EN/UVLO 6; ITIMER 7; ILIM 8; IMON 9; RETRY_DLY 10; NRETRY 11; LDSTRT 12; PG 13; dVdt 15; OUT 17-24.
- Body 4.0 × 4.0 mm (3.9-4.1), 0.5 mm pitch, 0.8-1.0 mm high.
- Land pattern (example board layout):
  - 24 pads of 0.575 × 0.24 mm, R0.05. Pad-row centerline span 3.825 mm (pad centers at ±1.625 mm).
  - Pin 1 at top left. Pins 1-6 run down the left side, 7-12 along the bottom, 13-18 up the right side, 19-24 along the top, counter-clockwise.
  - **Pad 25 (IN): 2.7 × 1.45 mm, center offset +0.625 mm** toward the pin 1/24 side. 6 vias Ø0.2 on a 1.1 × 1.1 grid.
  - **Pad 26 (GND): 2.7 × 0.85 mm, center offset −0.925 mm.** 3 vias Ø0.2 at 1.1 mm pitch.
  - Gap between the two exposed pads: 0.4 mm. NSMD preferred, with 0.07 mm mask expansion.
- Current limit: datasheet points 300 Ω → 4.98 A, 182 Ω → 8.13 A, 100 Ω → 14.71 A fit **I_LIM = 1460 / R_ILIM + 0.11** (the prompt's formula). For ~7 A, use **210 Ω** (7.06 A); 205 Ω gives 7.23 A. UL listing needs R_ILIM ≥ 182 Ω.
- I_MON gain is 246 µA/A typ (238.6-253.4). The dVdt pin current is 4.6 µA typ.
- Variant for 12 V slots: **TPS259824xNRGE** (16.9 V OVLO). L = active current limiter, O = circuit breaker. TPS259827 has no OVLO.

## 3. FMC pin map: resolved (generated)

`fmc_hpc_pins.py` did not exist anywhere. I generated `hardware/pcie_active_backplane_x16/tools_revb/fmc_hpc_pins.py` from `rev-b-inputs/fmc/vendor/FMC_HPC_pinout_400.xlsx`. All four orientation sheets in the workbook agree (400 pins).

The asserts pass: 12P0V C35/C37; 3P3V C39/D36/D38/D40; VADJ E39/F40/G39/H40; 3P3VAUX D32; VIO_B_M2C J39/K40; all sideband pins as listed in the prompt; LA 34 pairs, HA 24 pairs, HB 22 pairs; DP0-9 both directions; GBTCLK0/1; CLK0-3. 159 GND pins.

**Conflict:** the breakout is 84 pairs (LA/HA/HB + 4 clocks) per site. With P, N, GND per pair that is **252 pins, but three 2×40 headers hold only 240.** Options:
- (a) four 2×40 headers per site;
- (b) three 2×50 headers (300 pins);
- (c) a GND after every pair *except* the shared row ends, which still does not fit.

Recommendation: (b) three 2×50 1.27 mm headers, or (a) if 2×40 must stay.

## 4. FMC carrier connector and standoffs: partly resolved

- `ASP-134602-01_drawing_revJ.pdf` references **SEAM-40** (male), so it is the **mezzanine-side** plug. The carrier needs **ASP-134486-01** (SEAF, female), which is the stock KiCad footprint the prompt names. **Rev A used the -134602-01 footprint on the carrier, which is wrong.** Both stock footprints have 400 pads plus 2 NPTH alignment holes.
- `Samtec_VITA57_standoff_application_note.pdf` gives standoff hardware: JSOM, VITA 57.1 ASP-198471-01 (8.5 mm stack) / -02 (10 mm stack), M2.5 / M3 / #4-40, press-fit hole Ø4.32-4.58 mm in a 1.57 mm board. It **does not give standoff positions** relative to the connector.

Still needed: the VITA 57.1 standoff X/Y positions relative to the carrier connector, from the VITA 57.1 mechanical drawing or a published carrier layout.

## 5. Other

- `fmc_hpc_pins.py` was generated, as above.
- FireBird power (repo datasheet): 3.3 V 0.4 A and 12 V 0.92 A typ from the slot, plus up to 68 W PoCXP on an 8-way PEG.
