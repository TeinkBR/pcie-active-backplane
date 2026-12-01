#!/usr/bin/env python3
"""E5: copper pours (run with KiCad's Python). Adds zones and fills them.

  * L2 (In1.Cu) and L5 (In4.Cu): solid GND over the whole board (reference planes for L1/L6 lanes).
  * Power entry on L3 + L4 (both layers in parallel for the 24.6 A path): VIN_RAW (EPS -> Q1 source) and
    VIN_12V (Q1 drain -> bulk -> F1/F2 inputs).
Refuses to add zones twice (rebuild with build_all.sh).
"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(os.path.dirname(HERE), 'pcie_active_backplane_x16.kicad_pcb')
W, H = 250.0, 205.0
EDGE = 0.5


def mm(v):
    return pcbnew.FromMM(v)


def zone(b, net, layer, pts, prio=0, clearance=0.3, min_w=0.25, thermal=True):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer)
    z.SetNet(b.FindNet(net))
    ol = z.Outline()
    ol.NewOutline()
    for x, y in pts:
        ol.Append(mm(x), mm(y))
    z.SetAssignedPriority(prio)
    z.SetLocalClearance(mm(clearance))
    z.SetMinThickness(mm(min_w))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL if thermal else pcbnew.ZONE_CONNECTION_FULL)
    z.SetThermalReliefGap(mm(0.3))
    z.SetThermalReliefSpokeWidth(mm(0.5))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z)
    return z


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def main():
    b = pcbnew.LoadBoard(PCB)
    if len(list(b.Zones())) > 0:
        sys.exit('zones already present; rebuild with build_all.sh first')
    full = rect(EDGE, EDGE, W - EDGE, H - EDGE)
    zone(b, 'GND', pcbnew.In1_Cu, full, prio=0, clearance=0.25)
    zone(b, 'GND', pcbnew.In4_Cu, full, prio=0, clearance=0.25)
    # power entry (24.6 A): both inner power layers, solid connection to the big THT pads
    for lay in (pcbnew.In2_Cu, pcbnew.In3_Cu):
        zone(b, '/power_input/VIN_RAW', lay, rect(207.5, 1.0, 239.0, 23.5), prio=20, thermal=False)
        zone(b, '/power_input/VIN_12V', lay, rect(146.0, 1.0, 207.0, 32.0), prio=20, thermal=False)
    filler = pcbnew.ZONE_FILLER(b)
    filler.Fill(b.Zones())
    b.Save(PCB)
    print(f'zones: {len(list(b.Zones()))} filled')


if __name__ == '__main__':
    main()
