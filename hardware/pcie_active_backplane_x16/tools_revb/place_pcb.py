#!/usr/bin/env python3
"""E3: placement (run with KiCad's Python). Edits pcie_active_backplane_x16.kicad_pcb in place.

Floorplan (mm, KiCad coordinates, y down), board 250 x 205:
  * Bracket rail strip x 0-12 on the slot pin-1 (I/O) edge; M3 holes.
  * J2 (RC) and J3 (EP) slots, same orientation, 40.64 mm pitch, pin 1 at x = 30 (A side up).
    J2 side B (TX) faces J3 side A (RX): L1 lanes cross the gap directly.
  * L6 U-route corridors (no THT parts): above J2 (y 43-57), right of the slots (x 118-132), below J3 (y 107.6-121.6).
  * Clock/reset in the inter-slot gap left of pin 14 (near A11-A14 of both slots).
  * Power entry + RC slot power along the top edge; EP slot power + UI in the right-hand area.
  * FMC1/FMC2 connectors at y 133, envelopes downward (row K side), 3 breakout headers per site beside each envelope,
    FMC power + sideband in a side column per site. Standoffs at the VITA positions from the footprint markers.
"""
import math
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lanegeom import corridor_rects  # noqa: E402

KEEPOUT = corridor_rects()

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.dirname(HERE)
PCB = os.path.join(PRJ, 'pcie_active_backplane_x16.kicad_pcb')
W, H = 250.0, 205.0
X0 = 30.0                       # slot pin 1 x
YJ2, YJ3 = 62.0, 62.0 + 40.64
FMC_C = {'fmc_carrier_1': (66.0, 133.0), 'fmc_carrier_2': (160.0, 133.0)}
FMC_STANDOFFS = [(-31.5, 2.0), (31.5, 2.0), (-29.0, 56.6), (27.55, 56.6)]
HDR_X = {'fmc_carrier_1': (105.0, 110.0, 115.0), 'fmc_carrier_2': (199.0, 204.0, 209.0)}
HDR_Y = 138.0
REGIONS = {                     # x0, y0, x1, y1
    'slot_power_RC': (14, 3, 100, 41),          # above J2's power-pin end (pins 1-11 at x 30-41)
    'power_input': (102, 3, 145.5, 41),           # small parts; the high-current row is fixed (POWER_ROW)
    'slot_power_EP': (134, 43, 248, 82),
    'sideband_ui': (134, 84, 238, 121),
    'slot_J2_RC': (12.5, 44, 40, 56.2),        # above J2 pin-1 end, left of the L6 corridor
    'clock_reset': (12.5, 68.2, 44, 96.4),     # inter-slot gap, near A11-A14 of both slots
    'slot_J3_EP': (12.5, 108.9, 40, 121.5),
    'fmc_carrier_1': (2, 122, 30, 203), 'fmc_power_1': (2, 122, 30, 203),
    'fmc_carrier_2': (214, 122, 248, 203), 'fmc_power_2': (214, 122, 248, 203),
}
MOUNT = [(6, 6), (W - 6, 6), (6, H - 6), (W - 6, H - 6), (6, YJ2), (6, YJ3)]   # last two: bracket rail
FIDS = [(10, 42), (121.5, 200), (244, 115)]
GAP = 0.6
# Power entry row, current flowing right -> left: EPS J1 -> Q1 (+LM74700 U3, VCAP C1) -> TVS D1 + bulk -> F1/F2.
# (ref: x, y, rotation). F1/F2 and Q1 are rotated 180 so their input side faces the incoming current.
POWER_ROW = {'J1': (222, 12, 0), 'Q1': (206, 9, 180), 'U3': (206, 17, 0), 'C1': (210.5, 17, 90),
             'D1': (199.5, 24, 90), 'C2': (189, 9, 0), 'C3': (189, 25, 0), 'C4': (180, 5, 90), 'C5': (180, 11, 90),
             'C6': (180, 17, 90), 'C7': (180, 23, 90), 'C8': (180, 28.5, 90), 'F1': (164, 9, 180),
             'F2': (164, 27, 180), 'C9': (148, 9, 90), 'C10': (148, 27, 90)}


def mm(v):
    return pcbnew.FromMM(v)


def crt(fp):
    fp.BuildCourtyardCaches()
    c = fp.GetCourtyard(pcbnew.F_CrtYd)
    return c.BBox() if c.OutlineCount() else fp.GetBoundingBox(False, False)


def put(fp, x, y, rot=0):
    fp.SetOrientationDegrees(rot)
    fp.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))


def sheet(fp):
    return fp.GetFieldText('Sheetname') if fp.HasFieldByName('Sheetname') else ''


PASSIVE = ('R', 'C', 'L', 'FB', 'TP')
CGAP = 0.25                     # courtyard-to-courtyard gap inside a cluster


def geom(fp):
    """Courtyard bbox and pad positions relative to the footprint origin, for rotations 0 and 90."""
    g = {}
    for rot in (0, 90):
        put(fp, 0, 0, rot)
        bb = crt(fp)
        box = (pcbnew.ToMM(bb.GetX()), pcbnew.ToMM(bb.GetY()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()))
        pads = {}
        for p in fp.Pads():
            pos = p.GetPosition()
            pads.setdefault(p.GetNetname(), (pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y)))
        g[rot] = (box, pads)
    return g


def is_passive(fp):
    ref = fp.GetReference()
    pre = ''.join(ch for ch in ref if ch.isalpha())
    n = len(fp.Pads())
    return (pre in PASSIVE and n <= 2) or (pre == 'D' and n <= 2)


def overlaps(b, others):
    return any(b[0] < o[2] + CGAP and o[0] < b[2] + CGAP and b[1] < o[3] + CGAP and o[1] < b[3] + CGAP for o in others)


def cluster_layout(anchor, members, G):
    """Place members around the anchor (anchor origin at 0,0, rot 0). Returns {fp: (x, y, rot)} and the cluster bbox."""
    abox, apads = G[anchor.GetReference()][0]
    occupied = [abox]
    place = {anchor.GetReference(): (0.0, 0.0, 0)}
    dirs = [(math.cos(a), math.sin(a)) for a in [i * math.pi / 8 for i in range(16)]]
    for m, net in members:
        tx, ty = apads.get(net, (0.0, 0.0))
        best = None
        for r in [0.4 * k for k in range(1, 60)]:
            for dx, dy in dirs:
                for rot in (0, 90):
                    box, pads = G[m.GetReference()][rot]
                    px, py = pads.get(net, (0.0, 0.0))
                    ox, oy = tx + r * dx - px, ty + r * dy - py
                    b = (box[0] + ox, box[1] + oy, box[2] + ox, box[3] + oy)
                    if not overlaps(b, occupied):
                        best = (ox, oy, rot, b)
                        break
                if best:
                    break
            if best:
                break
        ox, oy, rot, b = best
        occupied.append(b)
        place[m.GetReference()] = (ox, oy, rot)
    xs0, ys0 = min(o[0] for o in occupied), min(o[1] for o in occupied)
    xs1, ys1 = max(o[2] for o in occupied), max(o[3] for o in occupied)
    return place, (xs0, ys0, xs1, ys1)


def cluster_pack(fps, region, name, netcount):
    """Group each passive with the anchor it shares its most specific (non-GND) net with; pack the clusters."""
    G = {fp.GetReference(): geom(fp) for fp in fps}
    byref = {fp.GetReference(): fp for fp in fps}
    anchors = [f for f in fps if not is_passive(f)]
    passives = [f for f in fps if is_passive(f)]

    def nets(f):
        return {p.GetNetname() for p in f.Pads()} - {'GND', ''}

    assign, members = {}, {}
    for rnd in range(3):
        for p in passives:
            if p.GetReference() in assign:
                continue
            best = None
            for a in anchors:
                common = nets(p) & nets(a)
                for n in common:
                    w = 1.0 / netcount.get(n, 99)
                    if best is None or w > best[0]:
                        best = (w, a, n)
            if best:
                assign[p.GetReference()] = best
        left = [p for p in passives if p.GetReference() not in assign]
        if not left:
            break
        anchors += left[:1] if rnd < 2 else left            # promote an unassigned passive to anchor its group
        for p in (left[:1] if rnd < 2 else left):
            passives.remove(p)
    for pref, (w, a, n) in assign.items():
        members.setdefault(a.GetReference(), []).append((w, pref, n))
    clusters = []
    for a in anchors:
        ms = [(byref[pr], n) for w, pr, n in sorted(members.get(a.GetReference(), []), key=lambda t: -t[0])]
        place, bbox = cluster_layout(a, ms, G)
        has_hole = any(p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
                       for rf in place for p in byref[rf].Pads())
        clusters.append((place, bbox, has_hole))
    x0, y0, x1, y1 = region
    if os.environ.get('PLACE_DEBUG') == name:
        for place, (bx0, by0, bx1, by1), hole in clusters:
            print(f'  cluster {sorted(place)[:4]}.. n={len(place)} {bx1 - bx0:.1f} x {by1 - by0:.1f} holes={hole}')
        print(f'  region {x1 - x0:.1f} x {y1 - y0:.1f}; cluster area {sum((c[1][2]-c[1][0])*(c[1][3]-c[1][1]) for c in clusters):.0f}')
    orders = [lambda c: -((c[1][2] - c[1][0]) * (c[1][3] - c[1][1])), lambda c: -(c[1][3] - c[1][1]),
              lambda c: -(c[1][2] - c[1][0]), lambda c: -max(c[1][2] - c[1][0], c[1][3] - c[1][1])]
    for key in orders:
        result = try_pack(sorted(clusters, key=key), region)
        if result is not None:
            for place, spot, (bx0, by0) in result:
                for rf, (ox, oy, rot) in place.items():
                    put(byref[rf], spot[0] - bx0 + ox, spot[1] - by0 + oy, rot)
            return
    raise SystemExit(f'{name}: region {region} overflows with every packing order')


def try_pack(clusters, region):
    x0, y0, x1, y1 = region
    placed, result = [], []
    for place, (bx0, by0, bx1, by1), hole in clusters:
        w, h = bx1 - bx0, by1 - by0
        cands = sorted({(x0, y0)} | {(r[2] + GAP, r[1]) for r in placed} | {(r[0], r[3] + GAP) for r in placed} |
                       {(x0, r[3] + GAP) for r in placed} |
                       {(k[2] + GAP, y) for k in KEEPOUT for y in [y0] + [r[3] + GAP for r in placed] if x0 <= k[2] < x1},
                       key=lambda t: (round(t[1], 2), t[0]))
        spot = None
        for cx, cy in cands:
            r = (cx, cy, cx + w, cy + h)
            if hole and any(r[0] < k[2] and k[0] < r[2] and r[1] < k[3] and k[1] < r[3] for k in KEEPOUT):
                continue
            if r[2] <= x1 and r[3] <= y1 and not any(r[0] < q[2] + GAP - 1e-6 and q[0] < r[2] + GAP - 1e-6 and
                                                       r[1] < q[3] + GAP - 1e-6 and q[1] < r[3] + GAP - 1e-6 for q in placed):
                spot = r
                break
        if spot is None:
            return None
        placed.append(spot)
        result.append((place, spot, (bx0, by0)))
    return result


def pack(fps, region, name):
    x0, y0, x1, y1 = region
    cx, cy, rowh = x0, y0, 0.0
    fps = sorted(fps, key=lambda f: (-round(pcbnew.ToMM(crt(f).GetHeight()), 1), -pcbnew.ToMM(crt(f).GetWidth())))
    placed = []
    for fp in fps:
        put(fp, 0, 0)
        bb = crt(fp)
        w, h = pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())
        if w > h * 1.6 and w > (x1 - x0) * 0.5:      # tall-narrow regions: rotate long parts
            put(fp, 0, 0, 90)
            bb = crt(fp)
            w, h = pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())
        if cx + w > x1:
            cx, cy, rowh = x0, cy + rowh + GAP, 0.0
        if cy + h > y1:
            raise SystemExit(f'{name}: region {region} overflows at {fp.GetReference()}')
        ox, oy = pcbnew.ToMM(bb.GetX()), pcbnew.ToMM(bb.GetY())
        pos = fp.GetPosition()
        fp.SetPosition(pcbnew.VECTOR2I(mm(pcbnew.ToMM(pos.x) - ox + cx), mm(pcbnew.ToMM(pos.y) - oy + cy)))
        cx += w + GAP
        rowh = max(rowh, h)
        placed.append(fp.GetReference())
    return placed


def outline(b):
    """Reuse the existing Edge.Cuts segments (removing board items from Python is unsafe in KiCad 9)."""
    segs = [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
    pts = [(0, 0), (W, 0), (W, H), (0, H)]
    assert len(segs) == 4, f'expected 4 edge segments, found {len(segs)}'
    for i, sgm in enumerate(segs):
        sgm.SetShape(pcbnew.SHAPE_T_SEGMENT)
        sgm.SetStart(pcbnew.VECTOR2I(mm(pts[i][0]), mm(pts[i][1])))
        sgm.SetEnd(pcbnew.VECTOR2I(mm(pts[(i + 1) % 4][0]), mm(pts[(i + 1) % 4][1])))


def main():
    b = pcbnew.LoadBoard(PCB)
    outline(b)
    by_sheet = {}
    for fp in b.GetFootprints():
        by_sheet.setdefault(sheet(fp), []).append(fp)
    fixed = set()
    ref = {fp.GetReference(): fp for fp in b.GetFootprints()}
    put(ref['J2'], X0, YJ2); put(ref['J3'], X0, YJ3)
    fixed |= {'J2', 'J3'}
    for inst, (cx, cy) in FMC_C.items():
        fmc = next(f for f in by_sheet[inst] if f.GetReference().startswith('FMC'))
        put(fmc, cx, cy); fixed.add(fmc.GetReference())
        hdrs = sorted((f for f in by_sheet[inst] if f.GetValue().startswith('FMC_BRK')), key=lambda f: f.GetValue())
        for f, x in zip(hdrs, HDR_X[inst]):
            put(f, x, HDR_Y); fixed.add(f.GetReference())
        mhs = [f for f in by_sheet[inst] if f.GetReference().startswith('H')]
        assert len(mhs) == 4
        for f, (dx, dy) in zip(mhs, FMC_STANDOFFS):
            put(f, cx + dx, cy + dy); fixed.add(f.GetReference())
    for r, (x, y, rot) in POWER_ROW.items():
        assert sheet(ref[r]) == 'power_input', r
        put(ref[r], x, y, rot); fixed.add(r)
    mh = sorted((f for f in by_sheet['sideband_ui'] if f.GetReference().startswith('H')), key=lambda f: f.GetReference())
    for f, (x, y) in zip(mh, MOUNT):
        put(f, x, y); fixed.add(f.GetReference())
    fids = [f for f in by_sheet['sideband_ui'] if f.GetReference().startswith('FID')]
    for f, (x, y) in zip(fids, FIDS):
        put(f, x, y); fixed.add(f.GetReference())
    def region_of(inst, f):
        # The always-on 3.3 V buck (clock_reset BKA_*) lives with the power entry, not in the inter-slot gap.
        nets = {p.GetNetname() for p in f.Pads()}
        if inst == 'clock_reset' and (any(n.startswith('/clock_reset/BKA_') for n in nets) or
                                      (nets <= {'/VIN_AUX', 'GND'}) or
                                      (nets == {'/3V3_AON', 'GND'} and f.GetValue().startswith('22uF'))):
            return REGIONS['slot_power_RC']   # AON buck next to the clock gap it feeds
        return REGIONS[inst]

    shared = {}
    for inst, fps in by_sheet.items():
        for f in fps:
            if f.GetReference() not in fixed:
                shared.setdefault(region_of(inst, f), []).append(f)
    netcount = {}
    for f in b.GetFootprints():
        for p in f.Pads():
            netcount[p.GetNetname()] = netcount.get(p.GetNetname(), 0) + 1
    for region, fps in shared.items():
        names = sorted({sheet(f) for f in fps})
        cluster_pack(fps, region, '+'.join(names), netcount)
    b.Save(PCB)
    print(f'placed {len(ref)} footprints ({len(fixed)} fixed) on {W} x {H} mm')


if __name__ == '__main__':
    main()
