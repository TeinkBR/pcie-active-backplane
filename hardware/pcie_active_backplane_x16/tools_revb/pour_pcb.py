#!/usr/bin/env python3
"""E5: copper pours and power via farms (run with KiCad's Python). Adds zones, vias, then fills.

  * L2 (In1.Cu) and L5 (In4.Cu): solid GND over the whole board (reference planes for L1/L6 lanes).
  * Inner power pours on L3/L4 and L1 pin pours + via farms at the eFuses: see power_spec.py.
Refuses to add zones twice (rebuild with build_all.sh).
"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import power_spec as PS  # noqa: E402
from lanegeom import corridor_rects  # noqa: E402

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


def union(rects):
    """Merge same-net rectangles into outlines (overlapping same-net zones are a DRC error)."""
    ps = pcbnew.SHAPE_POLY_SET()
    for x0, y0, x1, y1 in rects:
        o = ps.NewOutline()
        for x, y in rect(x0, y0, x1, y1):
            ps.Append(mm(x), mm(y), o)
    ps.Simplify()
    out = []
    for i in range(ps.OutlineCount()):
        ol = ps.Outline(i)
        out.append([(pcbnew.ToMM(ol.CPoint(k).x), pcbnew.ToMM(ol.CPoint(k).y)) for k in range(ol.PointCount())])
    return out


def check_inner_spacing():
    """Different nets on one inner layer must not overlap (closer than PS.GAP)."""
    items = [(n, lay, r) for n, lay, rs in PS.INNER for r in rs]
    for i, (n1, l1, a) in enumerate(items):
        for n2, l2, c in items[i + 1:]:
            if l1 != l2 or n1 == n2:
                continue
            if a[0] < c[2] + PS.GAP and c[0] < a[2] + PS.GAP and a[1] < c[3] + PS.GAP and c[1] < a[3] + PS.GAP:
                sys.exit(f'power_spec overlap on {l1}: {n1} {a} vs {n2} {c}')


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    qx, qy = ax + t * dx - px, ay + t * dy - py
    return (qx * qx + qy * qy) ** 0.5


def via_farms(b):
    clr = 0.25
    vr = PS.VIA_D / 2
    keep = corridor_rects(margin=0.3)
    pads = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            on_f = p.IsOnLayer(pcbnew.F_Cu)
            tht = p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
            if not (on_f or tht):
                continue
            bb = p.GetBoundingBox()
            pads.append((p.GetNetname(), pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()),
                         pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom())))
    tracks = [(t.GetNetname(), pcbnew.ToMM(t.GetStart().x), pcbnew.ToMM(t.GetStart().y), pcbnew.ToMM(t.GetEnd().x),
               pcbnew.ToMM(t.GetEnd().y), pcbnew.ToMM(t.GetWidth()) / 2) for t in b.GetTracks()]
    placed = []
    report = []
    for net, pour, vrect, layer in PS.PIN_POURS:
        lay_rects = [r for n, lay, rs in PS.INNER if n == net and lay == layer for r in rs]
        n_ok = 0
        x0, y0, x1, y1 = vrect
        y = y0 + vr
        while y <= y1 - vr + 1e-6:
            x = x0 + vr
            while x <= x1 - vr + 1e-6:
                ok = any(r[0] + vr + 0.3 <= x <= r[2] - vr - 0.3 and r[1] + vr + 0.3 <= y <= r[3] - vr - 0.3
                         for r in lay_rects)
                ok = ok and not any(k[0] <= x <= k[2] and k[1] <= y <= k[3] for k in keep)
                if ok:
                    for pn, a, c, d, e in pads:
                        if pn == net:
                            continue
                        dx = max(a - x, 0, x - d)
                        dy = max(c - y, 0, y - e)
                        if (dx * dx + dy * dy) ** 0.5 < vr + clr:
                            ok = False
                            break
                if ok:
                    ok = all(tn == net or seg_dist(x, y, ax, ay, bx, by) >= vr + clr + hw
                             for tn, ax, ay, bx, by, hw in tracks)
                if ok:
                    ok = all((x - qx) ** 2 + (y - qy) ** 2 >= (PS.VIA_PITCH - 0.01) ** 2 for qx, qy, _ in placed)
                if ok:
                    v = pcbnew.PCB_VIA(b)
                    v.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
                    v.SetWidth(mm(PS.VIA_D))
                    v.SetDrill(mm(PS.VIA_DRILL))
                    v.SetNet(b.FindNet(net))
                    b.Add(v)
                    placed.append((x, y, net))
                    n_ok += 1
                x += PS.VIA_PITCH
            y += PS.VIA_PITCH
        report.append((net, vrect, n_ok))
    return report


def main():
    b = pcbnew.LoadBoard(PCB)
    if len(list(b.Zones())) > 0:
        sys.exit('zones already present; rebuild with build_all.sh first')
    check_inner_spacing()
    for n, _, _ in PS.INNER:
        if b.FindNet(n) is None:
            sys.exit(f'net not found: {n}')
    full = rect(EDGE, EDGE, W - EDGE, H - EDGE)
    zone(b, 'GND', pcbnew.In1_Cu, full, prio=0, clearance=0.25)
    zone(b, 'GND', pcbnew.In4_Cu, full, prio=0, clearance=0.25)
    lid = {PS.L3: pcbnew.In2_Cu, PS.L4: pcbnew.In3_Cu}
    for net, lay, rects in PS.INNER:
        for outline in union(rects):
            zone(b, net, lid[lay], outline, prio=20, thermal=False)
    for i, (net, pour, _, _) in enumerate(PS.PIN_POURS):
        zone(b, net, pcbnew.F_Cu, rect(*pour), prio=30 + i, thermal=False, clearance=0.25)
    for net, vrect, n in via_farms(b):
        print(f'via farm {net.split("/")[-1]:10s} {vrect}: {n} vias')
    filler = pcbnew.ZONE_FILLER(b)
    filler.Fill(b.Zones())
    b.Save(PCB)
    print(f'zones: {len(list(b.Zones()))} filled')


if __name__ == '__main__':
    main()
