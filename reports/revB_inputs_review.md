# Rev B input review (2026-12-01)

Searched: this worktree (including the new `rev-b-inputs/`), `~/Downloads/Cursor/MatriQ_PCIe_Active_Backplane_Engineering_Report/`, `~/Downloads/Cursor/matriq-pcie-active-backplane/` and `~/Downloads/Cursor/matriq-pcie-rc-ep/` (including `vendor/` and the `PCIexpress-KiCad` library in `docs/phase6_pcb/research/`), plus a disk-wide search for FMC carrier layouts.

The vendor PDFs in `rev-b-inputs/` are **not committed**, because the Samtec note's terms forbid redistribution. Only derived numbers are recorded here.

## 1. PCIe x16 slot: resolved (see update)

| Source | What it is | Usable for the land pattern? |
|---|---|---|
| `rev-b-inputs/slot/vendor/TE_2-1761465-4_product_data.pdf` | TE **2-1761465-4: right-angle** x16, 9.4 mm high, 19.6 mm wide | **No.** The card lies parallel to the board, which is the wrong part for vertical slots at 40.64 mm pitch. |
| `rev-b-inputs/slot/vendor/TE_PCIe_card_edge_catalog.pdf` | TE family catalog. Vertical 1612163-x (plastic posts) / 1775800/1-x (metal hold-downs): A = 89, C = 73.15, N = 70 mm for 164 pos; 11.65 / 14.5 mm REF to key; 7.2 mm body depth; 11 mm height | **No.** Body and post dimensions only. It has no hole rows, row spacing or drill sizes ("request customer drawing"). |
| `PCIexpress-KiCad/.../PCIexpress_x16.kicad_mod` (CERN OHL) | Card-edge gold fingers (add-in card side) | No. This is the same mistake as rev A. |

**Resolved (update, same day).** I downloaded the FCI/Amphenol customer drawing **10018783, Rev Y** (released, printed Feb 23 2017) from the Wayback Machine. Amphenol's own site returns 403 to scripts. The copy is web.archive.org 20190610035125, `portal.fciconnect.com/Comergent/fci/drawing/10018783.pdf`, kept as `rev-b-inputs/slot/vendor/Amphenol_FCI_10018783_drawing_revY.pdf`, sha256 `8d7d20c3…d990`.

**Part: Amphenol/FCI 10018783-10203TLF.** Decoded with the drawing's product-number code (sheet 6):
- 1 = black housing
- 0 = twin plastic pegs, H = 4.4
- 2 = terminal plating option
- 0 = tail D 2.30 (+0.25/−0.13) for a 1.56 ± 0.10 mm PCB
- 3 = 164 positions
- T = soft tray; LF = lead-free

Vertical, through-hole, x16. **Before ordering, confirm the suffix against stock.** A 1.6 mm board meets the 1.56 ± 0.10 tail option.

Recommended footprint (sheet 4), all in mm, viewed from the component side, A side above the centerline, I/O panel toward pin 1:

| Feature | Value |
|---|---|
| Signal holes | **Ø0.70 ± 0.08** finished, position tol. Ø0.10 Ⓜ to Y/Z |
| Peg holes (datum Z and second peg) | **Ø2.35 ± 0.05**, 2×, on the horizontal axis (note 3: the axis is the line through both Ø2.35 centers). NPTH, since the pegs are plastic. |
| Rows | 4. **Inner rows at ±1.25** from the peg axis; **outer rows at ±3.25** (inner-to-outer 2.00) |
| Row assignment | **Odd pins in the inner rows, even pins in the outer rows**, on both sides. A side above the axis, B side below. |
| Pitch along the slot | 1.00 (pins alternate inner/outer); same-row pitch 2.00 |
| x of pin n (from A1/B1) | n ≤ 11: **x = n − 1** (A1 at 0, A11 at 10.00). n ≥ 12: **x = n + 1** (A12 at 13.00, A82 at 83.00) |
| Key | Peg 1 center is **1.65 past pin 11** (x = 11.65) and **1.35 before pin 12**, so pin 11 to pin 12 is 3.00 |
| Peg 2 | DIM C = **73.15** from peg 1, so x = 84.80 (1.80 past pin 82) |
| x16 table row | N = 70, A = 71.65, B (body length) = 89.00, C = 73.15, E = 70.00 |
| Pin A1 mark | square annular ring |
| Body (sheet 1) | 89.00 long, 7.60 wide (5.10 ± 0.15 + key side), 11.25 max high, tails 3.40 |

Pad size is not given; I'll choose it. Ø1.10 mm round gives a 0.20 mm annular ring and leaves 0.90 mm between same-row pads. That fits one 0.10-0.15 mm escape trace with 0.15 mm clearance on each side, which is the inner-row escape the prompt describes.

## 2. TPS25982 (RGE0024M): resolved

From `TPS25982_SLVSEI3D.pdf` (Rev. D, May 2026), pages 5-6 and 55-57:

- Pinout matches the prompt exactly: IN 1/2/3/16 + pad 25; GND 4/5/14 + pad 26; EN/UVLO 6; ITIMER 7; ILIM 8; IMON 9; RETRY_DLY 10; NRETRY 11; LDSTRT 12; PG 13; dVdt 15; OUT 17-24.
- Body 4.0 × 4.0 mm (3.9-4.1), 0.5 mm pitch, 0.8-1.0 mm high.
- Land pattern (example board layout):
  - 24 pads of 0.575 × 0.24 mm, R0.05. The (3.825) dimension is **centre-to-centre of opposite pad rows**, so pad centres sit at ±1.9125 mm. This corrects an earlier note that said ±1.625; the pads extend 0.2 mm beyond the 4.0 mm body.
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

**Decision (user, 2026-12-01): three 2×50 1.27 mm headers per site** (300 pins: 252 for P/N/GND triplets, plus 48 spare, used as extra GND and power-sense pins). KiCad 9 has no stock 2×50 1.27 mm header (max 2×40), so Phase B generates `PinHeader_2x50_P1.27mm_Vertical` in the project library with the same geometry as the stock 2×40 (pad size and pitch copied from the stock 2×40 file). **Part: Samtec FTS-150-01-L-D** (through-hole, 2×50, 1.27 mm pitch and row spacing, 0.41 mm square tails, 2.29 mm tail). Samtec print FTS rev CJ: 2-50 positions per row are orderable. DigiKey SAM1156-50-ND had 1,748 in stock at about $7.93. Mate: Samtec FFSD 2×50 ribbon cable assembly (user decision; see section 7). Footprint: **Samtec recommended PCB layout Rev N: Ø0.71 mm hole**, 1.27 × 1.27 mm grid (see section 7). Pad size is our choice, because Samtec gives none: **Ø1.05 mm round, pin 1 square** → 0.17 mm annular ring and 0.22 mm copper gap, both within JLC 6-layer capability. The 0.71 mm hole clears the 0.58 mm diagonal of the 0.41 mm square tail. Checked sources: KiCad library (no 2×50), FMCHUB/iamelectronic pages and the EEVblog thread (no 1.27 mm header named; they use pad arrays and 2.54 mm 20-pin headers).

## 4. FMC carrier connector and standoffs: resolved (see update)

- `ASP-134602-01_drawing_revJ.pdf` references **SEAM-40** (male), so it is the **mezzanine-side** plug. The carrier needs **ASP-134486-01** (SEAF, female), which is the stock KiCad footprint the prompt names. **Rev A used the -134602-01 footprint on the carrier, which is wrong.** Both stock footprints have 400 pads plus 2 NPTH alignment holes.
- `Samtec_VITA57_standoff_application_note.pdf` gives standoff hardware: JSOM, VITA 57.1 ASP-198471-01 (8.5 mm stack) / -02 (10 mm stack), M2.5 / M3 / #4-40, press-fit hole Ø4.32-4.58 mm in a 1.57 mm board. It **does not give standoff positions** relative to the connector.

**Standoff positions: resolved (update, same day)** from two open-source FMCHUB designs (WTFPL), both stating "positions per ANSI/VITA 57.1 single width, commercial grade". Both were read directly from their Altium `.PcbDoc` files; Altium units ÷ 10 = mm.
- `FMCHUB/FMC_HPC_HEIGHT_EXTENDER`: carrier ASP-134486-01 and mezzanine ASP-134488-01 on the same pin grid. Its mechanical PDF dimensions Ø2.70 PTH holes 3.00 mm from the 69 mm edges, 10.90 mm from the board edge.
- `FMCHUB/FMC_SINGLE_LPC_BREAKOUT` rev C: the full module board (regions 2 + 3).

Coordinates are relative to the **HPC pin-field center** (midway between A1 and K40). +x is toward row A, −x toward row K; y runs along the connector, position 1 at −y.

| Feature | x | y | Hole | Agreement |
|---|---|---|---|---|
| Connector-end standoffs (2×) | **−2.000** | **−31.500 / +31.500** | Ø2.70 PTH (M2.5) | Both boards agree to 0.001 mm; mech PDF agrees (63.00 apart, 3.00 from edges) |
| Front-side standoffs (2×) | **−56.600** | **−29.000 / +27.550** | Ø2.70 PTH | LPC breakout only; **asymmetric in y by 1.45 mm**. Use it, but treat it as second-source. |
| Carrier connector pegs (ASP-134486-01) | 0 / +3.048 | +27.19 / −27.19 | Ø1.27 NPTH | Matches the stock KiCad footprint exactly, which validates its orientation |
| Module outline, regions 2 + 3 | −62.40 … +16.40 | ±34.50 | 78.80 × 69.00 | LPC breakout board outline |

**Conflict with the prompt:** the prompt's mezzanine keep-out of 69 × 76.5 mm is smaller than the 78.80 × 69 mm board that FMCHUB says excludes region 1 (front panel). The prompt's figure also has no reference to the connector. I'll draw the keep-out as **x −62.40 … +16.40, y ±34.50** (78.8 × 69 mm), plus a further front allowance of region 1, set conservatively at 6 mm and labelled as such. It will be checked again when a VITA 57.1 drawing is available.

Hardware: M2.5 standoffs, 10 mm stack (matches the ASP-134486-01 10 mm mated height). Samtec JSOM VITA 57.1 variants are ASP-198471-01 (8.5 mm) / -02 (10 mm). The press-fit JSOM needs Ø4.32-4.58 holes instead; Ø2.70 PTH suits ordinary threaded M2.5 standoffs.

## 5. Other

- `fmc_hpc_pins.py` was generated, as above.
- FireBird power (repo datasheet): 3.3 V 0.4 A and 12 V 0.92 A typ from the slot, plus up to 68 W PoCXP on an 8-way PEG.

## 6. FireBird endpoint facts (FireBird Hardware Manual v1.5, 06-Apr-2018)

Source: `as-fbd-linux-ham_0v020500` package in `~/Downloads/MatriQ/MatriQ-hardware/DCAM-API_for_Linux_v4.0.6328/api/driver/firebird/`, `docs/FireBird_Hardware_Manual.pdf`. Your photo shows four BNCs and an 8-way PEG, which matches **AS-FBD-4xCXP6-2PE8**.

- **Link: PCIe Gen2 x8** (5 GT/s), section 2 / J6 "PCI Express x8 connector … Gen2". It fits the x16 slot, and its x8 PRSNT2# is B48, which the tied PRSNT2# net detects.
  - **Consequence:** with the FireBird as endpoint, the link trains at **Gen2 x8 at best**, not Gen3 x16. The backplane is still designed and routed for Gen3 x16 (all 16 lanes) so that a x16 Gen3 endpoint can use it later. Bring-up acceptance with the FireBird is "Gen2 x8". Gen3 x16 can only be shown with an x16 Gen3 endpoint, or by an FPGA-to-FPGA loopback through IBERT.
- **PoCXP power (J13, section 12):** about 70 W at 12 V for four cameras (each camera ≤13 W, ≤17 W per port at 24 V). 8-way PEG pinout, viewed into J13: 1-3 = +12 V, 5/7/8 = GND, 4/6 = NC. A 6-way PEG plug aligns with the upper six ways. The manual's example 6-way mating part is Molex 0455590002.
  - Board-side aux output: **2×3 Mini-Fit PCIe-keyed header**, 1-3 = +12 V, 4-6 = GND, behind its own TPS25982 (EN shared with the slot), so POWER switches it too. Cable: 6-pin PEG female-to-female, straight-through; verify pin 1 to pin 1 before use.
- Slot draw: 3.3 V 0.4 A, 12 V 0.92 A typical (datasheet, section 5 above).

## 7. Open input requests (blocked downloads; the user fetches them)

Rule from 2026-12-01: blocked downloads are requested from the user instead of worked around. Two earlier lookups were blocked:

| Needed for | File | URL | Save to | Then |
|---|---|---|---|---|
| ~~Slot footprint cross-check~~ **Done (2026-12-01)** | Amphenol drawing 10018783 **Rev AA** (ECN ELX-DG-59366, 02/07/26), supplied by the user from amphenol-cs.com | — | `rev-b-inputs/slot/vendor/Amphenol_10018783_drawing_revAA.pdf` | Recommended footprint (sheet 4) and x16 table (sheet 6: N 70, A 71.65, B 89.00, C 73.15, E 70.00) are **identical to Rev Y**, as is the part-number decoder. **New in Rev AA, note 7b:** the 10018783 series supports **wave soldering only**; reflow/pin-in-paste needs the AFCI **10108777** series instead. |
| ~~2×50 header drill size~~ **Done (2026-12-01)** | Samtec "Recommended PCB layout for FTS-1XX-XX-XX-DX-XX", **Rev N** (ECN-229757, 6/10/2014), supplied by the user | — | `rev-b-inputs/fmc/vendor/Samtec_FTS-1XX-XX-XX-DX-XX-FOOTPRINT_revN.pdf` | Fig 1 (FTS-1XX-XX-XX-D, through-hole): **hole Ø0.71 mm (.028") typ**, 1.27 mm pitch, 1.27 mm row spacing, length (No. of pos × 1.27) − 1.27, symmetric about the centerline. No pad size is given. **This replaces KiCad's 0.65 mm drill.** |

Also supplied by the user: Amphenol product spec GS-12-233 Rev H (performance only, no PCB layout); 164-position slot 3D models (IGES, Creo, STEP `s164p-c.stp`) in `rev-b-inputs/slot/vendor/3d/` for Phase H; Samtec product specification for CLP/FTSH/FTS Rev B (test data only, **no footprint or hole size**; section 2.1 points to the product pages for footprints). So the Samtec recommended PCB layout is **still missing**.

User-supplied Samtec prints, checked 2026-12-01:
- **Double-row print FTS-1XX-XX-XX-XX-XX-X-XX Rev CL** (4 sheets).
  - Confirms: 02-50 positions per row; pitch (No. of pos × 1.27) ±0.25; row spacing 1.27; tail 0.41 mm square; -01 tail 2.29 mm; -D = double-row through-hole.
  - Its only land data is the -DV SMT pad (sheet 1, fig 2 / table 4). There is **no through-hole hole/pad recommendation.**
- Single-row print FTS-1XX-XX-X-SX Rev AE: not applicable (single row).
- Catalog page F-226: 3.4 A per pin (2 pins powered); lead style -01 (3.05 mm post) mates with **FFSD** ribbon cable, -02 with FLE, -03 with CLP.
  - The earlier socket suggestion CLP-150-02-L-D therefore needs a **-03** header, not -01. FTS-150-01-L-D is right if the breakout is cabled with FFSD ribbon; the lead style follows the chosen mate.
  - **Decision (user, 2026-12-01): FFSD ribbon cable mating, so the header stays FTS-150-01-L-D (-01, 3.05 mm post).** The CLP socket suggestion is withdrawn. Mating cables are Samtec FFSD 2×50 1.27 mm assemblies, length and ends ordered per use. Footprint unchanged.

Until then, Phase B builds both footprints from the numbers above and marks them "pending vendor cross-check".

## 8. 9DBL0242 clock buffer (Renesas 9DBL02x2/04x2/06x1/08x1C datasheet, from renesas.com)

Saved as `rev-b-inputs/clock/vendor/Renesas_9DBL02x2-08x1C_datasheet.pdf`.

- **Orderable part: 9DBL0242CKILF** (tray) / CKILFT (reel). **9DBL0242BKILF is listed as obsolete**, so the design was changed to CKILF. Renesas notes that its timing business moved to SiTime; documents stay on renesas.com through late 2026.
- 24-pin pinout (9DBL02x2 column) matches the symbol: FB_DNC 1/2, CLK_IN 4/5, vOE0# 15, vOE1# 19, CKPWRGD_PD# 22 (internal 120 kΩ pull-up), HIBW_BYPM_LOBW# 24, EPAD 25 = GND.
- **9DBL0x4x = integrated 100 Ω output terminations** (0x5x = 85 Ω). This matches the REFCLK_100 netclass, with no external output resistors.
- **HIBW_BYPM_LOBW# is internally biased to VDD/2 (bypass)**. The two 10 kΩ strap resistors are now **DNP options**: fit to 3V3 for HIBW, or to GND for LOBW.
- Input requirements: V_CROSS 150-900 mV, V_SWING ≥ 300 mV differential, slew 0.4-8 V/ns. An HCSL oscillator with 33 Ω series and 49.9 Ω shunt resistors meets this; LVDS (1.2 V common mode) would not.
- **Package: NLG24P3** (datasheet p.29, Rev.06 May 2025): 4.0 × 4.0 × 0.9 mm, 0.5 pitch, **EP 2.60 × 2.60**. Recommended land: 0.25 × 0.55 mm pads (rows 3.20 inner / 4.30 outer), 0.30 mm EP-to-pad gap. The stock KiCad footprint's 0.825 mm pads differ, so a vendor-exact footprint was built. (The NLG24P4 drawing found by search, with EP 2.50, is a different variant and is not used.)
