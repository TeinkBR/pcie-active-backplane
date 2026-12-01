#!/usr/bin/env python3
"""E4: route the 32 PCIe lane pairs (run with KiCad's Python) and write reports/revB/lane_report.{md,csv}.

  * J2 TX -> J3 RX on L1 (F.Cu): straight across the inter-slot gap with one 45-degree +2 mm jog.
  * J3 TX -> J2 RX on L6 (B.Cu): nested U-routes, lanes 0-6 around the pin-1 end, 7-15 around the pin-82 end.
No vias. Width/gap 0.136/0.127 mm (85 ohm, JLC calculator). The inner-row member of each pair is ~4 mm longer
(same polarity is on the inner row at both ends); rectangular meanders on the shorter member cancel the skew,
split between two straight runs. Refuses to run if lane tracks already exist (rebuild with build_all.sh).
"""
import csv
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lanegeom as L  # noqa: E402

PCB = os.path.join(os.path.dirname(HERE), 'pcie_active_backplane_x16.kicad_pcb')
REP = os.path.join(os.path.dirname(HERE), '..', '..', 'reports', 'revB')
CLR = 0.2                                   # pad-to-track clearance used for the escape geometry
DX = 1.0 - L.D                              # converge/diverge offset between the pin x and the coupled line
CH = 1.0                                    # centre-line corner chamfer
T_BUMP = 0.35                               # meander step
A_MAX = 1.0                                 # max meander amplitude (lanes are >= 4 mm apart)


def mm(v):
    return pcbnew.FromMM(v)


def plen(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def chamfer(pts, c=CH):
    out = [pts[0]]
    for a, b, n in zip(pts, pts[1:], pts[2:]):
        u1 = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))
        u2 = ((n[0] - b[0]) / math.dist(b, n), (n[1] - b[1]) / math.dist(b, n))
        if abs(u1[0] * u2[1] - u1[1] * u2[0]) < 1e-9:
            out.append(b)
            continue
        out += [(b[0] - u1[0] * c, b[1] - u1[1] * c), (b[0] + u2[0] * c, b[1] + u2[1] * c)]
    return out + [pts[-1]]


def offset(pts, off):
    """Offset polyline by `off` along n = (-uy, ux); joints by line intersection."""
    segs = []
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b)
        u = ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
        n = (-u[1], u[0])
        segs.append(((a[0] + n[0] * off, a[1] + n[1] * off), (b[0] + n[0] * off, b[1] + n[1] * off), u))
    out = [segs[0][0]]
    for (a1, b1, u1), (a2, b2, u2) in zip(segs, segs[1:]):
        den = u1[0] * u2[1] - u1[1] * u2[0]
        if abs(den) < 1e-9:
            out.append(b1)
            continue
        t = ((a2[0] - a1[0]) * u2[1] - (a2[1] - a1[1]) * u2[0]) / den
        out.append((a1[0] + u1[0] * t, a1[1] + u1[1] * t))
    return out + [segs[-1][1]]


def meander(pts, y_from, y_to, extra, outward):
    """Insert rectangular bumps on the vertical (down-going) segment of `pts` that spans y_from..y_to."""
    if extra <= 1e-4:
        return pts
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        if abs(a[0] - b[0]) < 1e-6 and a[1] <= y_from + 1e-6 and b[1] >= y_to - 1e-6:
            x = a[0]
            avail = y_to - y_from
            m = max(1, math.ceil(extra / (2 * A_MAX)))       # fewest bumps -> least uncoupled length
            if m * 2 * T_BUMP > avail:
                raise SystemExit(f'meander needs {m} bumps, window only {avail:.2f} mm at x={x:.2f}')
            amp = extra / (2 * m)
            ins = []
            for k in range(m):
                y0 = y_from + k * 2 * T_BUMP
                ins += [(x, y0), (x + outward * amp, y0), (x + outward * amp, y0 + T_BUMP), (x, y0 + T_BUMP)]
            return pts[:i + 1] + ins + pts[i + 1:]
    raise SystemExit(f'no straight vertical run {y_from:.2f}-{y_to:.2f} for meander')


def lane_paths(n):
    """Return dict: {'L1': (P_pts, N_pts, runs), 'L6': (...)}; runs = two (y_from, y_to) windows for meanders."""
    tp, rp = L.lane_pins(n)
    xl = L.px(tp)
    xc = xl + L.D / 2
    out = {}
    # ---------- L1: J2 side B (TX) -> J3 side A (RX), travelling +y
    fe2 = L.YJ2 + 3.25 + L.PAD_R + CLR
    fe3 = L.YJ3 - 3.25 - L.PAD_R - CLR
    ycs, yce = fe2 + DX, fe3 - DX
    yj1 = (ycs + yce) / 2 - 1.0
    cl = [(xc, ycs), (xc, yj1), (xc + 2, yj1 + 2), (xc + 2, yce)]
    P = [(xl, L.YJ2 + L.row_dy('B', tp))] + offset(cl, L.D / 2) + [(xl + 2, L.YJ3 + L.row_dy('A', rp))]
    N = ([(xl + 1, L.YJ2 + L.row_dy('B', tp + 1)), (xl + 1, fe2)] + offset(cl, -L.D / 2) +
         [(xl + 3, fe3), (xl + 3, L.YJ3 + L.row_dy('A', rp + 1))])
    out['L1'] = (P, N, [(ycs + 0.5, yj1 - 0.5), (yj1 + 2.5, yce - 0.5)])
    # ---------- L6: J3 side B (TX) -> U -> J2 side A (RX)
    k = L.corridor_k(n)
    fe3b = L.YJ3 + 3.25 + L.PAD_R + CLR
    fe2a = L.YJ2 - 3.25 - L.PAD_R - CLR
    ys, ye = fe3b + DX, fe2a - DX
    yh1, yh2 = L.Y_BELOW0 + k * L.PITCH, L.Y_ABOVE0 - k * L.PITCH
    xv = L.X_LEFT0 - k * L.PITCH if n in L.LEFT else L.X_RIGHT0 + k * L.PITCH
    cl6 = chamfer([(xc, ys), (xc, yh1), (xv, yh1), (xv, yh2), (xc + 2, yh2), (xc + 2, ye)])
    P6 = [(xl, L.YJ3 + L.row_dy('B', tp))] + offset(cl6, L.D / 2) + [(xl + 2, L.YJ2 + L.row_dy('A', rp))]
    N6 = ([(xl + 1, L.YJ3 + L.row_dy('B', tp + 1)), (xl + 1, fe3b)] + offset(cl6, -L.D / 2) +
          [(xl + 3, fe2a), (xl + 3, L.YJ2 + L.row_dy('A', rp + 1))])
    # meander windows: the J3-side escape (going +y) and, for the J2 side (going +y into J2), its vertical run
    out['L6'] = (P6, N6, [(ys + 0.4, yh1 - CH - 0.4 - L.PITCH), (yh2 + CH + 0.4 + L.PITCH, ye - 0.4)])
    return out


def compensate(P, N, runs):
    lp, ln = plen(P), plen(N)
    short, outward = (P, -1) if lp < ln else (N, +1)
    extra = abs(lp - ln)
    half = extra / 2
    s2 = meander(short, runs[0][0], runs[0][1], half, outward)
    s2 = meander(s2, runs[1][0], runs[1][1], extra - half, outward)
    return (s2, N) if short is P else (P, s2)


def main():
    b = pcbnew.LoadBoard(PCB)
    lane_nets = {f'/{s}2{o}_L{n}_{pn}' for s, o in (('RC', 'EP'), ('EP', 'RC')) for n in range(16) for pn in 'PN'}
    if any(t.GetNetname() in lane_nets for t in b.GetTracks()):
        sys.exit('lane tracks already present; rebuild the board with build_all.sh first')
    rows = []
    for n in range(16):
        paths = lane_paths(n)
        for layer, (dirn, lid) in (('L1', ('RC2EP', pcbnew.F_Cu)), ('L6', ('EP2RC', pcbnew.B_Cu))):
            P, N, runs = paths[layer]
            P, N = compensate(P, N, runs)
            for pts, pol in ((P, 'P'), (N, 'N')):
                net = b.FindNet(f'/{dirn}_L{n}_{pol}')
                assert net is not None, f'/{dirn}_L{n}_{pol}'
                for a, c in zip(pts, pts[1:]):
                    if math.dist(a, c) < 1e-4:
                        continue
                    t = pcbnew.PCB_TRACK(b)
                    t.SetStart(pcbnew.VECTOR2I(mm(a[0]), mm(a[1])))
                    t.SetEnd(pcbnew.VECTOR2I(mm(c[0]), mm(c[1])))
                    t.SetWidth(mm(L.W))
                    t.SetLayer(lid)
                    t.SetNet(net)
                    b.Add(t)
            lp, ln = plen(P), plen(N)
            rows.append({'direction': f'{dirn} ({"J2 TX->J3 RX" if dirn == "RC2EP" else "J3 TX->J2 RX"})',
                         'lane': n, 'layer': layer, 'route': 'straight' if layer == 'L1' else
                         ('U around pin-1 end' if n in L.LEFT else 'U around pin-82 end'),
                         'len_P_mm': round(lp, 3), 'len_N_mm': round(ln, 3), 'skew_mm': round(abs(lp - ln), 3)})
    b.Save(PCB)
    os.makedirs(REP, exist_ok=True)
    with open(os.path.join(REP, 'lane_report_geometry.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for lay in ('L1', 'L6'):
        r = [x for x in rows if x['layer'] == lay]
        print(f'{lay}: {len(r)} pairs, length {min(x["len_P_mm"] for x in r):.1f}-{max(x["len_P_mm"] for x in r):.1f} mm, '
              f'max intra-pair skew {max(x["skew_mm"] for x in r):.3f} mm')


if __name__ == '__main__':
    main()
