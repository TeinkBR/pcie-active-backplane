# JLCPCB 6-layer 1.6 mm stackup: JLC061611-3313A

Source: jlcpcb.com impedance calculator, API `selectPageImpedanceDefaultTemplate`, read on 2026-12-01 with Rigid / 6 layers / 1.6 mm / inner 1 oz / outer 1 oz. This is the first of 39 templates returned; JLC says the first is recommended as lowest cost and quickest. Material: Nan Ya NP-155F.

| # | Layer | Material | Thickness (mm) | Dk | Use in rev B |
|---|---|---|---|---|---|
| 1 | **L1** | Cu 1 oz (finished) | 0.035 | | Signal: J2→J3 lanes, parts |
| | | Prepreg 3313 RC57 % 4.2 mil | **0.092** | **4.10** | |
| 2 | **L2** | Cu (core 1/1 oz) | 0.030 | | Solid GND |
| | | Core 0.13 mm | 0.130 | 4.17 | |
| 3 | **L3** | Cu (core 1/1 oz) | 0.030 | | 12 V pours |
| | | Prepreg 1080 RC67 % 3.3 mil | 0.069 | 3.91 | |
| | | Bare core 0.9 mm H/H, copper etched off | 0.865 | 4.55 | |
| | | Prepreg 1080 RC67 % 3.3 mil | 0.069 | 3.91 | |
| 4 | **L4** | Cu (core 1/1 oz) | 0.030 | | 3.3 V pours + low-speed |
| | | Core 0.13 mm | 0.130 | 4.17 | |
| 5 | **L5** | Cu (core 1/1 oz) | 0.030 | | Solid GND |
| | | Prepreg 3313 RC57 % 4.2 mil | **0.092** | **4.10** | |
| 6 | **L6** | Cu 1 oz (finished) | 0.035 | | Signal: J3→J2 lanes, REFCLK |

The layers sum to 1.637 mm before mask.

Notes:
- L1 and L6 are microstrip over a 0.092 mm (3.6 mil) prepreg to solid GND (L2/L5), so the impedance traces are narrow.
- L3 and L4 are about 1.0 mm apart. The 12 V and 3.3 V planes therefore have little mutual capacitance, which is fine: L2 and L5 are the reference planes.
- The impedance **widths** come from the calculator's `calc` endpoint. It returned `body: null` while not signed in, so the widths are still pending a signed-in run.

## JLCPCB impedance calculator results (signed in, 2026-12-01)

Settings: Rigid, 6 layers, 1.6 mm, inner 1 oz, outer 1 oz, unit mil, type "Differential Pair (Non coplanar)" (with solder mask). Stackup JLC061611-3313A (calculator: "Special / finished thickness 1.64 mm ±10 %").

| Netclass | Target | Signal layer | Ref plane | Trace width | Gap | Width / gap (mm) |
|---|---|---|---|---|---|---|
| PCIE_85 | 85 Ω diff | L1 | L2 | **5.34 mil** | **5.00 mil** | 0.136 / 0.127 |
| PCIE_85 | 85 Ω diff | L6 | L5 | **5.34 mil** | **5.00 mil** | 0.136 / 0.127 |
| REFCLK_100, FMC_100 | 100 Ω diff | L1 | L2 | **4.36 mil** | **8.00 mil** | 0.111 / 0.203 |
| REFCLK_100, FMC_100 | 100 Ω diff | L6 | L5 | **4.36 mil** | **8.00 mil** | 0.111 / 0.203 |

100 Ω at a 5 mil gap would need 3.43 mil traces, below JLC's 3.5 mil (0.09 mm) minimum, so the 100 Ω classes use an 8 mil gap. Order these impedances as "controlled impedance, stackup JLC061611-3313A" (Phase G README).
