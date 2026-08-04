# Industrial viz — MatriQ Universal PCIe ×16

**SKU:** MatriQ Universal PCIe Backplane (`matriq_univ_pcie_x16`)  
**CAM zip:** `../univ_x16_cam/jlcpcb_univ_x16.zip`  
**CAM SHA-256:** `55f70dba09da4334e8f98666bc8ed1e4827c439e90be326436f4ba6bd1e52173`  
**Legacy FireBird×8 fab pin (untouched):** `ed41676f21838bd9537a752669b22ca2a90bca612d7ee814ec5b112e64378ae1`

## Gallery

| Path | Content |
|------|---------|
| `pdf/` | Hierarchical + sheet 10/20 customer PDFs |
| `img/20_pcie_interconnect.png` | ADT-style interconnect sheet |
| `img/10_power_entry.png` | Dual-feed power sheet |
| `img/pcb_*.png` | Board copper/silk views |
| `img/jlc_preview_*.png` / `easyeda_preview_*.png` | EasyEDA/JLC Gerber **mirrors** (not CAD SoT) |
| `svg/` | Vector sources |

## Non-claims

- No PCI-SIG CEM certification  
- No measured Gen3×16 eye/BER / lab PASS  
- L5 bring-up remains HOLD until lab on **new** univ boards  
- EasyEDA images are one-way visual mirrors only  

## Residuals (honest)

- Lanes **8–15**: pad netlist + Tx↔Rx assign on J2/J3; **copper routes not finalized** (ratsnest residual — auto-route in corridor created shorts; stripped to keep DRC shorts=0)  
- Aux 12 V (J4): schematic dual-feed path + PCB footprint placed; full copper of F2/D3/U6 to `VIN_12V` still residual  
- Hier ERC not yet 0 (unused CEM pins / aux pin connectivity); DRC **shorts=0**
