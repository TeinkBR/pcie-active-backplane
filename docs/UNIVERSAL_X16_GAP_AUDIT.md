# Universal ×16 Gap Audit — ADT R33VF + Antmicro + MatriQ baseline

**Date:** 2026-08-04  
**SKU strategy:** Fork `matriq_univ_pcie_x16` (sibling of fab-frozen FireBird×8)  
**Legacy fab pin (DO NOT TOUCH):** `jlcpcb_commercial_completion.zip` SHA-256 `ed41676f21838bd9537a752669b22ca2a90bca612d7ee814ec5b112e64378ae1`  
**ADT style reference:** user asset `adt_r33vf_page1-….png` (schematic language only — not cable J1–J6 topology)  
**Baseline CAD:** `vendor/.../axku15_firebird_backplane/` · Gen3×8 Mode B · J2×8 edge / J3×16 mech ×8 elec

---

## 1. Verdict table

| Capability | vs ADT R33VF | vs Antmicro industrial gallery | vs MatriQ today | Verdict |
|------------|--------------|--------------------------------|-----------------|---------|
| Dual CEM ×16 pin encyclopedia (A/B rows, net labels at pins) | ADT CN1 full pin callouts | Partial (hier sheets, not pin-dense) | Sheet 20 MU reading map; J2×8 body | **missing → target** |
| Drawing frame / rev history table / grid chrome | Present on R33VF page | Title blocks + `img/` gallery | Title/rev present; no ADT rev table | **partial → target** |
| Red net-label language at connector pins | Red labels | Net labels vary | Labels exist; not ADT pin-row density | **partial → target** |
| Lane banks 0–7 and 8–15 | Full ×16 | N/A (OCuLink×4 class) | Lanes 0–7 only; 8–15 idle | **missing → target** |
| Cable headers J1–J6 / floppy-as-data path | ADT product class | N/A | Not applicable (powered backplane) | **out of scope** (correct) |
| Aux +12 V dual-feed with isolation | CN2 floppy +12 | Host/ATX lessons in CPR notes | Mode B brick J1 only | **missing → target** |
| Fixed RC=J2 / EP=J3 Tx↔Rx | Passive cable | Role docs | Fixed roles already | **encompassed** |
| Common REFCLK / PERST / PRSNT | Present | Present | Present (×8 scope) | **partial** (extend PRSNT/power fingers for ×16) |
| SMBus / JTAG presence | On ADT map | Varies | Limited / debug sheet | **partial** |
| Dual-slot local 3.3 V bucks | N/A (passive riser) | Powered riser research | Mode B U4/U5 | **encompassed** |
| Hier ERC 0 + industrial viz gallery | N/A | `img/` + PDF package | `industrial_viz_v1` | **partial** (need `industrial_viz_univ_x16`) |
| EasyEDA/JLC Gerber mirror adjunct | N/A | N/A | Executed for legacy zip | **partial** (must re-exec for new SKU) |
| `.kicad_pro` net classes / diff pairs | N/A | Multi-sheet norms | Gen3×8 classes | **partial** (extend 8–15) |
| CEM cert / Gen4 / hot-plug / measured SI PASS | Marketing elsewhere | Non-claims culture | Explicit non-claims | **encompassed** (remain non-claim) |
| Fab copper frozen pin | N/A | N/A | `ed41676f…` GO | **encompassed** (preserve via fork) |

---

## 2. Functional lens

| Topic | Baseline MatriQ | Gap for universal ×16 |
|-------|-----------------|------------------------|
| Link width | Gen3×8 freeze | Wire lanes **0–15** J2↔J3; FireBird×8 still mates (8–15 unused by that card) |
| J2 (RC) | `Bus_PCI_Express_x8` + `AXKU15_PCIe_Edge_x8` | Upgrade to ×16 symbol + ×16 mating footprint |
| J3 (EP) | `Bus_PCI_Express_x16` mech / ×8 elec | Full ×16 electrical interconnect |
| REFCLK | Common HCSL Y1 → A13/A14 | Keep; document dual-slot load risk unchanged |
| PERST# | RC→EP A11 | Keep fixed direction |
| PRSNT# | Partial CEM | Extend per ×16 finger set as required |
| Power | J1 brick → F1/D1 → dual TPS22810 → dual bucks | Add **aux 12 V** (ADT CN2-class) with FET/ideal-diode isolation — **no** uncontrolled paralleling |
| Roles | Silk J2=RC, J3=EP | Keep; no bidirectional strap fabric |

---

## 3. Style lens (ADT language ≠ ADT product)

**Adopt from ADT R33VF page:** grid frame cues, revision history table, dense A/B pin rows, net names at pins, lane grouping, power rail callouts.

**Do not adopt:** J1–J6 cable breakout, proprietary artwork/IP, floppy as PCIe data path, passive-riser-only power story.

**Adopt from Antmicro gallery norms:** hierarchical sheet split, `img/` + PDF + SHA256SUMS package, honest non-claims README.

---

## 4. `.kicad_pro` / ERC–DRC classes

| Item | Baseline | Univ action |
|------|----------|-------------|
| Hier sheets 00/10/20/25/30/41 | Present | Keep; retitle for univ SKU |
| Diff-pair net classes | Lanes 0–7 | Add 8–15 same class/rules |
| ERC | Hier **0** on viz_v1 | Must remain **0** after redraw |
| DRC shorts | **0** on fab pin | New SKU must report honestly (no fake PASS) |

---

## 5. EasyEDA gallery

Legacy: board Gerber TOP/BOTTOM mirrors in `industrial_viz_v1` **EXECUTED**; schematic EasyEDA hierarchy **not** mirrored (lossy).  
Univ: repeat Gerber-mirror path on **new** CAM zip; KiCad remains schematic SoT.

---

## 6. Execution fork pointers

| Role | Path |
|------|------|
| Legacy CAD (frozen) | `vendor/.../axku15_firebird_backplane/` |
| Univ CAD SoT | `vendor/.../matriq_univ_pcie_x16/` |
| Legacy fab zip | `docs/phase6_pcb/outputs/jlcpcb_commercial_completion.zip` |
| Univ viz | `docs/phase6_pcb/outputs/industrial_viz_univ_x16/` |
| Univ CAM | `docs/phase6_pcb/outputs/jlcpcb_univ_x16_*.zip` (new SHA) |

---

## 7. Non-goals (locked)

- Cloning ADT cable interconnect or artwork  
- CEM certification / Gen4 / hot-plug claims  
- Destroying or replacing `ed41676f…`  
- Fake bidirectional EP↔RC without strap ECO  
- Invented lab SI / enum PASS for ×16  

**Audit status:** complete — proceed Phases 1–5 on fork only.


---

## 7. Execution closeout (2026-08-04)

| Item | Status |
|------|--------|
| Gap audit published | **DONE** |
| Fork `matriq_univ_pcie_x16` | **DONE** (legacy `ed41676f…` preserved) |
| ADT-style sheet 20 PDF/PNG | **DONE** (×16 bodies + lane labels 0–15; ERC residual) |
| Sheet 10 dual-feed annotation | **DONE** (J4/F2/D3/U6 sch; PCB copper residual) |
| J2 ×16 footprint + pad nets 0–15 | **DONE** |
| Lanes 8–15 copper routes | **RESIDUAL** (ratsnest; DRC shorts kept 0) |
| New CAM SHA | **DONE** `55f70dba09da4334e8f98666bc8ed1e4827c439e90be326436f4ba6bd1e52173` |
| industrial_viz_univ_x16 + EasyEDA mirrors | **DONE** |
| L5 lab | **HOLD** |
