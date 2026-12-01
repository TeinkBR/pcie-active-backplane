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
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.dirname(HERE)
PCB = os.path.join(PRJ, 'pcie_active_backplane_x16.kicad_pcb')
W, H = 250.0, 205.0
X0 = 30.0                       # slot pin 1 x
YJ2, YJ3 = 62.0, 62.0 + 40.64
FMC_C = {'fmc_carrier_1': (60.0, 133.0), 'fmc_carrier_2': (160.0, 133.0)}
FMC_STANDOFFS = [(-31.5, 2.0), (31.5, 2.0), (-29.0, 56.6), (27.55, 56.6)]
HDR_X = {'fmc_carrier_1': (99.0, 104.0, 109.0), 'fmc_carrier_2': (199.0, 204.0, 209.0)}
HDR_Y = 138.0
REGIONS = {                     # x0, y0, x1, y1
    'power_input': (14, 3, 118, 41),
    'slot_power_RC': (120, 3, 236, 41),
    'slot_power_EP': (134, 43, 248, 82),
    'sideband_ui': (134, 84, 238, 121),
    'slot_J2_RC': (12.5, 44, 40, 56.2),        # above J2 pin-1 end, left of the L6 corridor
    'clock_reset': (12.5, 68.2, 44, 96.4),     # inter-slot gap, near A11-A14 of both slots
    'slot_J3_EP': (12.5, 108.9, 40, 121.5),
    'fmc_carrier_1': (2, 122, 24, 203), 'fmc_power_1': (2, 122, 24, 203),
    'fmc_carrier_2': (214, 122, 248, 203), 'fmc_power_2': (214, 122, 248, 203),
}
MOUNT = [(6, 6), (W - 6, 6), (6, H - 6), (W - 6, H - 6), (6, YJ2), (6, YJ3)]   # last two: bracket rail
FIDS = [(10, 42), (117, 200), (244, 115)]
GAP = 0.6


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
    mh = sorted((f for f in by_sheet['sideband_ui'] if f.GetReference().startswith('H')), key=lambda f: f.GetReference())
    for f, (x, y) in zip(mh, MOUNT):
        put(f, x, y); fixed.add(f.GetReference())
    fids = [f for f in by_sheet['sideband_ui'] if f.GetReference().startswith('FID')]
    for f, (x, y) in zip(fids, FIDS):
        put(f, x, y); fixed.add(f.GetReference())
    shared = {}
    for inst, fps in by_sheet.items():
        rest = [f for f in fps if f.GetReference() not in fixed]
        shared.setdefault(REGIONS[inst], []).extend(rest)
    for region, fps in shared.items():
        names = sorted({sheet(f) for f in fps})
        pack(fps, region, '+'.join(names))
    b.Save(PCB)
    print(f'placed {len(ref)} footprints ({len(fixed)} fixed) on {W} x {H} mm')


if __name__ == '__main__':
    main()
