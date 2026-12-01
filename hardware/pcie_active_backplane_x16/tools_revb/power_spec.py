"""E5c power distribution: inner-layer power pours, L1 pin pours and via farms (pure data, used by pour_pcb.py).

Rectangles are (x0, y0, x1, y1) in mm, board frame. Rects of the same net may overlap (they fill as one copper
area). Rects of different nets on one layer must be at least GAP apart; pour_pcb.py asserts this.

Currents are from reports/revB/phaseC_calculations.md:
  VIN_SLOT 13.1 A (F1 -> both slot eFuses), RC_12V / EP_12V 6.5 A each (5.5 A slot + 3.3 V buck input),
  RC_3V3 / EP_3V3 3 A, AUX_12V (PEG 6-pin) 6.25 A max, VIN_AUX 11.6 A total out of F2
  (EP aux PEG 5.8 A, each FMC site ~3.4 A at 12 V), FMC 3P3V 3 A, FMC VADJ 4 A.

Layer use (stackup L1..L6 = F.Cu, In1..In4, B.Cu):
  L2, L5  solid GND.
  L3      VIN_12V/VIN_RAW entry; VIN_SLOT (top band to U1, drop + band to U2); EP_12V (U2 -> inter-slot gap ->
          J3 pins 1-3); RC_3V3 (buck -> J2 3.3 V pins); FMC VADJ bands.
  L4      VIN_12V/VIN_RAW entry; VIN_AUX (F2 -> U10, U11, FMC columns via the band below J3); RC_12V (U1 -> J2);
          EP_3V3 (buck -> gap -> J3); AUX_12V for both PEG headers; FMC 3P3V bands.
"""
GAP = 0.4

L3, L4 = 'In2.Cu', 'In3.Cu'

N_RAW = '/power_input/VIN_RAW'
N_12V = '/power_input/VIN_12V'

# (net, layer, [rects])
INNER = [
    # power entry, both layers in parallel (24.6 A)
    (N_RAW, L3, [(207.5, 1.0, 239.0, 23.5)]),
    (N_RAW, L4, [(207.5, 1.0, 239.0, 23.5)]),
    (N_12V, L3, [(159.5, 1.0, 207.0, 32.0)]),
    (N_12V, L4, [(159.5, 1.0, 207.0, 32.0)]),
    # ---------------- L3 ----------------
    ('/VIN_SLOT', L3, [(14.0, 1.0, 159.0, 16.0),          # F1 pin 2 -> west along the top to U1 (15 mm wide)
                       (136.0, 1.0, 149.5, 44.0),         # drop beside F2 (F2 pins are VIN_AUX, on L4)
                       (136.0, 34.0, 174.4, 44.0),        # band east to U2
                       (168.0, 34.0, 174.4, 53.0)]),      # tongue at U2's VIN pins
    ('/EP_12V', L3, [(175.4, 40.5, 186.0, 62.0),          # north/east of U2 (its output pins face north)
                     (120.0, 54.0, 186.0, 62.0),
                     (120.0, 46.0, 167.0, 62.0),          # U5 buck input
                     (120.0, 46.0, 134.0, 96.0),          # down beside J2's right end
                     (26.0, 69.0, 134.0, 96.0),           # inter-slot gap band (27 mm)
                     (26.0, 96.0, 34.5, 107.5)]),         # tongue over J3 12 V pins A2/A3/B1-B3 (x 30-32)
    ('/RC_3V3', L3, [(37.0, 17.0, 60.0, 57.0),            # buck (U4/L2) side -> J2
                     (35.5, 55.0, 40.5, 66.5)]),          # tongue over J2 3.3 V pins (x 37-39)
    ('/FMC1_VADJ', L3, [(14.0, 121.6, 95.0, 128.0), (14.0, 121.6, 30.0, 170.0), (88.5, 121.6, 92.0, 137.0)]),
    ('/FMC2_VADJ', L3, [(172.0, 121.6, 248.0, 128.0), (214.0, 121.6, 248.0, 170.0), (182.5, 121.6, 186.5, 137.0)]),
    # ---------------- L4 ----------------
    ('/VIN_AUX', L4, [(37.0, 17.0, 159.0, 40.0),          # F2 pin 2 -> west to U10 / AON buck
                      (35.8, 11.0, 39.6, 17.0),           # tongue at U10's VIN pins
                      (146.0, 17.0, 159.0, 44.0),
                      (146.0, 33.0, 206.0, 44.0),         # east to U11 and the right-hand trunk
                      (183.6, 44.0, 187.2, 53.0),         # tongue at U11's VIN pins
                      (196.0, 33.0, 206.0, 121.0),        # trunk down
                      (1.0, 108.0, 249.0, 121.0),         # band below J3, across the board
                      (1.0, 108.0, 14.0, 172.0),          # FMC1 column (F3, FMC1 bucks)
                      (236.0, 108.0, 249.0, 165.0)]),     # FMC2 column (F4, FMC2 bucks)
    ('/RC_12V', L4, [(14.0, 1.0, 35.0, 57.0),             # U1 -> J2 (21 mm wide)
                     (27.0, 57.0, 34.5, 66.5)]),          # tongue over J2 12 V pins
    ('/slot_power_RC/AUX_12V', L4, [(40.0, 1.0, 100.0, 12.0)]),           # U10 -> J7 (PEG 6-pin)
    ('/slot_power_EP/AUX_12V', L4, [(152.5, 45.0, 183.0, 62.0),           # U11 -> J8
                                    (152.5, 54.0, 195.2, 62.0),
                                    (187.7, 44.4, 195.2, 62.0)]),        # under U11, 7.5 mm wide
    ('/EP_3V3', L4, [(134.0, 46.0, 152.0, 96.0),          # buck (U5/L3) side, down
                     (12.0, 69.0, 152.0, 96.0),           # inter-slot gap band
                     (35.5, 96.0, 40.5, 107.5)]),         # tongue over J3 3.3 V pins
    ('/FMC1_3V3', L4, [(15.0, 121.6, 95.0, 128.0), (15.0, 121.6, 30.0, 165.0), (84.0, 121.6, 92.0, 132.0)]),
    ('/FMC2_3V3', L4, [(172.0, 121.6, 235.0, 128.0), (214.0, 121.6, 235.0, 170.0), (172.0, 121.6, 186.5, 132.0)]),
]

# L1 pours at the SMD eFuse pins and the via farms that tie them to the inner pours.
# (net, L1 pour rect, via rect, inner layer the vias must land on)
PIN_POURS = [
    # U1 (RC slot eFuse): VIN on the west side + exposed pad, output on the north/east sides
    ('/VIN_SLOT', (13.5, 7.0, 20.4, 15.0), (14.0, 7.5, 19.0, 14.5), L3),
    ('/RC_12V', (20.3, 3.0, 28.5, 9.45), (23.8, 3.5, 28.0, 8.4), L4),
    ('/RC_12V', (23.3, 3.0, 28.5, 10.45), (25.0, 8.4, 28.0, 10.0), L4),
    # U2 (EP slot eFuse)
    ('/VIN_SLOT', (170.0, 44.5, 176.1, 53.0), (170.5, 45.0, 174.0, 52.5), L3),
    ('/EP_12V', (176.0, 40.0, 181.6, 47.6), (176.4, 40.5, 181.2, 45.6), L3),
    ('/EP_12V', (179.2, 40.0, 182.0, 48.6), (181.2, 40.5, 182.0, 48.2), L3),
    # U10 (RC aux eFuse): VIN west, AUX_12V north
    ('/VIN_AUX', (35.9, 11.0, 40.5, 17.0), (36.3, 11.4, 39.2, 16.6), L4),
    ('/slot_power_RC/AUX_12V', (40.4, 7.0, 47.0, 12.95), (40.8, 7.4, 46.6, 11.6), L4),
    # U11 (EP aux eFuse): VIN west, AUX_12V north-east
    ('/VIN_AUX', (183.8, 44.5, 188.6, 53.0), (184.0, 44.8, 186.9, 52.6), L4),
    ('/slot_power_EP/AUX_12V', (188.6, 41.5, 195.0, 47.6), (192.8, 44.8, 194.8, 47.4), L4),
    ('/slot_power_EP/AUX_12V', (192.5, 41.5, 195.0, 48.6), (192.8, 47.4, 194.8, 48.4), L4),
]

VIA_D, VIA_DRILL, VIA_PITCH = 0.6, 0.3, 1.0
