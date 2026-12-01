#!/usr/bin/env python3
"""Generate the rev B footprint library footprints/revb.pretty and envelope models in footprints/revb.3dshapes.

Every dimension below cites its source; see reports/revB_inputs_review.md for the drawings.
Footprint coordinates: KiCad convention (x right, y down, mm), top (component side) view.
"""
import math
import os
import re
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.dirname(HERE)
LIBDIR = os.path.join(PRJ, 'footprints', 'revb.pretty')
MODDIR = os.path.join(PRJ, 'footprints', 'revb.3dshapes')
STOCK = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints'
NS = uuid.UUID('6b1f3c1e-0000-4000-8000-0000000f0070')
MODEL_LOCAL = '${KIPRJMOD}/footprints/revb.3dshapes/'


def uid(*k):
    return str(uuid.uuid5(NS, '/'.join(map(str, k))))


def f(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


class FP:
    def __init__(self, name, descr, tags, attr):
        self.name, self.items = name, []
        self.head = [f'(footprint "{name}"', '\t(version 20241229)', '\t(generator "revb_gen_fp")',
                     '\t(generator_version "9.0")', '\t(layer "F.Cu")', f'\t(descr "{descr}")', f'\t(tags "{tags}")']
        self.attr = attr
        self.n = 0

    def _u(self):
        self.n += 1
        return uid(self.name, self.n)

    def text(self, kind, val, x, y, layer, hide=False):
        h = '\n\t\t\t(hide yes)' if hide else ''
        self.items.append(
            f'\t(property "{kind}" "{val}"\n\t\t(at {f(x)} {f(y)} 0)\n\t\t(layer "{layer}")\n\t\t(uuid "{self._u()}")\n'
            f'\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1 1)\n\t\t\t\t(thickness 0.15)\n\t\t\t){h}\n\t\t)\n\t)')

    def line(self, x0, y0, x1, y1, layer, w):
        self.items.append(f'\t(fp_line\n\t\t(start {f(x0)} {f(y0)})\n\t\t(end {f(x1)} {f(y1)})\n\t\t(stroke\n\t\t\t(width {f(w)})\n'
                          f'\t\t\t(type solid)\n\t\t)\n\t\t(layer "{layer}")\n\t\t(uuid "{self._u()}")\n\t)')

    def rect(self, x0, y0, x1, y1, layer, w):
        self.items.append(f'\t(fp_rect\n\t\t(start {f(x0)} {f(y0)})\n\t\t(end {f(x1)} {f(y1)})\n\t\t(stroke\n\t\t\t(width {f(w)})\n'
                          f'\t\t\t(type solid)\n\t\t)\n\t\t(fill no)\n\t\t(layer "{layer}")\n\t\t(uuid "{self._u()}")\n\t)')

    def circle(self, x, y, r, layer, w, fill=False):
        self.items.append(f'\t(fp_circle\n\t\t(center {f(x)} {f(y)})\n\t\t(end {f(x + r)} {f(y)})\n\t\t(stroke\n\t\t\t(width {f(w)})\n'
                          f'\t\t\t(type solid)\n\t\t)\n\t\t(fill {"yes" if fill else "no"})\n\t\t(layer "{layer}")\n\t\t(uuid "{self._u()}")\n\t)')

    def pad(self, num, kind, shape, x, y, w, h, drill=None, layers=None, rratio=None, paste_ratio=None, extra=''):
        if layers is None:
            layers = '"*.Cu" "*.Mask"' if kind in ('thru_hole', 'np_thru_hole') else '"F.Cu" "F.Mask" "F.Paste"'
        s = f'\t(pad "{num}" {kind} {shape}\n\t\t(at {f(x)} {f(y)})\n\t\t(size {f(w)} {f(h)})'
        if drill is not None:
            s += f'\n\t\t(drill {f(drill)})'
        s += f'\n\t\t(layers {layers})'
        if rratio is not None:
            s += f'\n\t\t(roundrect_rratio {f(rratio)})'
        if paste_ratio is not None:
            s += f'\n\t\t(solder_paste_margin_ratio {f(paste_ratio)})'
        if kind == 'thru_hole':
            s += '\n\t\t(remove_unused_layers no)'
        s += extra + f'\n\t\t(uuid "{self._u()}")\n\t)'
        self.items.append(s)

    def model(self, path, off=(0, 0, 0), rot=(0, 0, 0)):
        self.items.append(f'\t(model "{path}"\n\t\t(offset\n\t\t\t(xyz {f(off[0])} {f(off[1])} {f(off[2])})\n\t\t)\n'
                          f'\t\t(scale\n\t\t\t(xyz 1 1 1)\n\t\t)\n\t\t(rotate\n\t\t\t(xyz {f(rot[0])} {f(rot[1])} {f(rot[2])})\n\t\t)\n\t)')

    def write(self):
        props = [i for i in self.items if i.startswith('\t(property')]
        rest = [i for i in self.items if not i.startswith('\t(property') and not i.startswith('\t(model')]
        models = [i for i in self.items if i.startswith('\t(model')]
        body = '\n'.join(self.head + props + [f'\t(attr {self.attr})'] + rest + ['\t(embedded_fonts no)'] + models) + '\n)\n'
        with open(os.path.join(LIBDIR, self.name + '.kicad_mod'), 'w') as fh:
            fh.write(body)
        return self.name


def std_texts(fp, ref_y, val_y, x=0):
    fp.text('Reference', 'REF**', x, ref_y, 'F.SilkS')
    fp.text('Value', fp.name, x, val_y, 'F.Fab')
    fp.text('Footprint', '', 0, 0, 'F.Fab', hide=True)
    fp.text('Datasheet', '', 0, 0, 'F.Fab', hide=True)
    fp.text('Description', '', 0, 0, 'F.Fab', hide=True)
    fp.items.append(f'\t(fp_text user "${{REFERENCE}}"\n\t\t(at {f(x)} {f((ref_y + val_y) / 2)} 0)\n\t\t(layer "F.Fab")\n'
                    f'\t\t(uuid "{fp._u()}")\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1 1)\n\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)')


# ------------------------------------------------------------------------------------------ PCIe x16 slot
def pcie_slot():
    """Amphenol/FCI 10018783 Rev AA (= Rev Y), sheet 4 recommended footprint, x16 row of the sheet 6 table.

    Origin: A1 column (x) on the peg axis (y). A side above the axis (y < 0), B side below.
    Odd pins in the inner rows (|y| = 1.25), even pins in the outer rows (|y| = 3.25).
    x(pin n) = n - 1 for n <= 11, n + 1 for n >= 12 (key: pin 11 -> peg 1.65, peg -> pin 12 1.35).
    Pegs: Ø2.35 +/-0.05 NPTH at x = 11.65 (datum Z) and 11.65 + 73.15 (DIM C) = 84.80.
    Body (sheet 1 / STEP): 89.00 long, 14.50 from the left end to the key -> x -2.85 .. 86.15; 8.8 wide.
    """
    fp = FP('PCIe_x16_Slot_THT_Amphenol_10018783-10203TLF',
            'PCI Express x16 vertical card-edge slot, 164 pos, 1.00 mm pitch, through-hole, twin plastic pegs. '
            'Amphenol/FCI 10018783-10203TLF, drawing 10018783 Rev AA sheet 4 recommended footprint. '
            'Wave solder only (Rev AA note 7b).', 'PCIe CEM x16 slot 10018783', 'through_hole')
    std_texts(fp, -6.5, 6.5, 42)
    PAD, DRILL = 1.10, 0.70
    for side, sgn in (('A', -1), ('B', 1)):
        for n in range(1, 83):
            x = n - 1 if n <= 11 else n + 1
            y = sgn * (1.25 if n % 2 else 3.25)
            shape = 'rect' if (side, n) == ('A', 1) else 'circle'
            fp.pad(f'{side}{n}', 'thru_hole', shape, x, y, PAD, PAD, drill=DRILL)
    for x in (11.65, 11.65 + 73.15):
        fp.pad('', 'np_thru_hole', 'circle', x, 0, 2.35, 2.35, drill=2.35)
    bx0, bx1, by = 11.65 - 14.50, 11.65 - 14.50 + 89.00, 4.40
    fp.rect(bx0, -by, bx1, by, 'F.Fab', 0.1)
    fp.line(bx0, -by + 1.0, bx0 + 1.0, -by, 'F.Fab', 0.1)            # pin-1 end chamfer mark
    s = 0.12
    fp.rect(bx0 - s, -by - s, bx1 + s, by + s, 'F.SilkS', 0.12)
    fp.circle(-1.0, -5.2, 0.25, 'F.SilkS', 0.12, fill=True)          # A1 dot, outside the body
    cy = 5.10 + 0.5                                                  # STEP extends to 5.1 on one side; cover both
    fp.rect(bx0 - 0.5, -cy, bx1 + 0.5, cy, 'F.CrtYd', 0.05)
    # Amphenol STEP: origin at peg 1 (key) on the seating plane, x along the slot, model y = height.
    fp.model('${KIPRJMOD}/../../rev-b-inputs/slot/vendor/3d/164p-c.stp', off=(11.65, 0, 0), rot=(-90, 0, 0))
    return fp.write()


# ------------------------------------------------------------------------------------------ TPS25982
def qfn_perimeter(fp, n_side, pitch, span, plen, pwid, rratio):
    """Pads numbered CCW from pin 1 at top-left: left column top->bottom, bottom row left->right, right column
    bottom->top, top row right->left. span = centre-to-centre distance of opposite pad rows."""
    c = span / 2
    off = [(-(n_side - 1) / 2 + i) * pitch for i in range(n_side)]
    num = 1
    for y in off:
        fp.pad(str(num), 'smd', 'roundrect', -c, y, plen, pwid, rratio=rratio); num += 1
    for x in off:
        fp.pad(str(num), 'smd', 'roundrect', x, c, pwid, plen, rratio=rratio); num += 1
    for y in reversed(off):
        fp.pad(str(num), 'smd', 'roundrect', c, y, plen, pwid, rratio=rratio); num += 1
    for x in reversed(off):
        fp.pad(str(num), 'smd', 'roundrect', x, -c, pwid, plen, rratio=rratio); num += 1


def qfn_graphics(fp, body, courtyard, pad_reach):
    h = body / 2
    fp.line(-h + 0.6, -h, h, -h, 'F.Fab', 0.1)
    fp.line(h, -h, h, h, 'F.Fab', 0.1)
    fp.line(h, h, -h, h, 'F.Fab', 0.1)
    fp.line(-h, h, -h, -h + 0.6, 'F.Fab', 0.1)
    fp.line(-h, -h + 0.6, -h + 0.6, -h, 'F.Fab', 0.1)
    s, k = h + 0.11, pad_reach + 0.25
    for sx in (-1, 1):
        for sy in (-1, 1):
            if (sx, sy) == (-1, -1):
                continue
            fp.line(sx * s, sy * s, sx * k, sy * s, 'F.SilkS', 0.12)
            fp.line(sx * s, sy * s, sx * s, sy * k, 'F.SilkS', 0.12)
    fp.line(-s, -s, -k, -s, 'F.SilkS', 0.12)
    fp.circle(-courtyard + 0.35, -courtyard + 0.35, 0.15, 'F.SilkS', 0.12, fill=True)
    fp.rect(-courtyard, -courtyard, courtyard, courtyard, 'F.CrtYd', 0.05)


def tps25982():
    """TI SLVSEI3D (May 2026) p.56 example board layout RGE0024M: 24x 0.575 x 0.24 R0.05 pads, (3.825) centre
    span, 0.5 pitch. Pad 25 = IN, 2.7 x 1.45 centred 0.625 toward pins 1-3/19-24; pad 26 = GND, 2.7 x 0.85
    centred 0.925 toward pins 4-6/7-12; 0.4 gap. Thermal vias kept inside each pad (vias under paste must be
    plugged or tented, TI note 5)."""
    fp = FP('TI_RGE0024M_VQFN-24-2EP_4x4mm_P0.5mm',
            'TI RGE0024M VQFN-24 4x4 mm 0.5 mm pitch, split exposed pad (25 = IN, 26 = GND), TPS25982. '
            'TI SLVSEI3D example board layout; thermal vias must be filled/plugged', 'VQFN-24 RGE TPS25982', 'smd')
    std_texts(fp, -3.4, 3.4)
    qfn_perimeter(fp, 6, 0.5, 3.825, 0.575, 0.24, 0.05 / 0.24)
    via = dict(drill=0.25, layers='"*.Cu"')
    fp.pad('25', 'smd', 'rect', 0, -0.625, 2.7, 1.45, paste_ratio=-0.2)
    for x in (-1.1, 0, 1.1):
        for y in (-1.0, -0.2):
            fp.pad('25', 'thru_hole', 'circle', x, y, 0.45, 0.45, **via)
    fp.pad('26', 'smd', 'rect', 0, 0.925, 2.7, 0.85, paste_ratio=-0.2)
    for x in (-1.1, 0, 1.1):
        fp.pad('26', 'thru_hole', 'circle', x, 0.925, 0.45, 0.45, **via)
    qfn_graphics(fp, 4.0, 2.75, 3.825 / 2 + 0.575 / 2)
    fp.model('${KICAD9_3DMODEL_DIR}/Package_DFN_QFN.3dshapes/QFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm.step')
    return fp.write()


def renesas_nlg24p3():
    """Renesas 9DBL02x2/04x2/06x1/08x1C datasheet, POD NLG24P3 Rev.06 (May 2025) recommended land pattern
    (NSMD): 0.25 wide pads, 0.5 pitch, rows 3.20 inner / 4.30 outer (-> 0.55 long at 1.875 centre),
    EP 2.60 x 2.60 (0.30 to the pad rows). EPAD = GND."""
    fp = FP('Renesas_NLG24P3_VQFN-24-1EP_4x4mm_P0.5mm_EP2.6x2.6mm',
            'Renesas NLG24P3 24-VFQFPN 4x4x0.9 mm 0.5 mm pitch, EP 2.6 mm (9DBL0242CKILF). '
            'Renesas POD NLG24P3 Rev.06 recommended land pattern', 'VFQFPN-24 NLG24P3 9DBL0242', 'smd')
    std_texts(fp, -3.4, 3.4)
    qfn_perimeter(fp, 6, 0.5, (3.20 + 4.30) / 2, (4.30 - 3.20) / 2, 0.25, 0.2)
    fp.pad('25', 'smd', 'rect', 0, 0, 2.6, 2.6, paste_ratio=-0.25)
    for x in (-0.8, 0, 0.8):
        for y in (-0.8, 0, 0.8):
            fp.pad('25', 'thru_hole', 'circle', x, y, 0.45, 0.45, drill=0.25, layers='"*.Cu"')
    qfn_graphics(fp, 4.0, 2.65, 4.30 / 2)
    fp.model('${KICAD9_3DMODEL_DIR}/Package_DFN_QFN.3dshapes/QFN-24-1EP_4x4mm_P0.5mm_EP2.6x2.6mm.step')
    return fp.write()


# ------------------------------------------------------------------------------------------ 2x50 header
def header_2x50():
    """Samtec FTS-150-01-L-D. Recommended PCB layout FTS-1XX-XX-XX-DX-XX Rev N fig 1: Ø0.71 holes, 1.27 pitch,
    1.27 row spacing. Pad size not specified by Samtec: Ø1.05 (0.17 ring, 0.22 gap). Pin 1 square.
    Numbering as the Samtec print and KiCad 2xNN headers: odd pins x = 0, even x = 1.27, step 1.27 in y.
    Body (print rev CL): 3.43 wide, No. of pos x 1.27 = 63.5 long."""
    fp = FP('PinHeader_2x50_P1.27mm_Vertical',
            'Through hole straight pin header, 2x50, 1.27 mm pitch, double rows. Samtec FTS-150-01-L-D; '
            'holes per Samtec recommended PCB layout FTS-1XX-XX-XX-DX-XX Rev N (0.71 mm)', 'Samtec FTS 2x50 1.27mm',
            'through_hole')
    std_texts(fp, -2.0, 64.6, 0.635)
    for i in range(50):
        fp.pad(str(2 * i + 1), 'thru_hole', 'rect' if i == 0 else 'circle', 0, i * 1.27, 1.05, 1.05, drill=0.71)
        fp.pad(str(2 * i + 2), 'thru_hole', 'circle', 1.27, i * 1.27, 1.05, 1.05, drill=0.71)
    x0, x1, y0, y1 = 0.635 - 3.43 / 2, 0.635 + 3.43 / 2, -0.635, 62.865
    fp.line(x0 + 0.6, y0, x1, y0, 'F.Fab', 0.1)
    fp.line(x1, y0, x1, y1, 'F.Fab', 0.1)
    fp.line(x1, y1, x0, y1, 'F.Fab', 0.1)
    fp.line(x0, y1, x0, y0 + 0.6, 'F.Fab', 0.1)
    fp.line(x0, y0 + 0.6, x0 + 0.6, y0, 'F.Fab', 0.1)
    s = 0.11
    fp.rect(x0 - s, y0 - s, x1 + s, y1 + s, 'F.SilkS', 0.12)
    fp.line(x0 - 0.5, y0 - s, x0 - 0.5, 0.6, 'F.SilkS', 0.12)       # pin-1 marker bar
    fp.rect(x0 - 0.8, y0 - 0.5, x1 + 0.5, y1 + 0.5, 'F.CrtYd', 0.05)
    m = '${KICAD9_3DMODEL_DIR}/Connector_PinHeader_1.27mm.3dshapes/PinHeader_2x25_P1.27mm_Vertical.step'
    fp.model(m)
    fp.model(m, off=(0, -25 * 1.27, 0))                              # KiCad model y is up: -31.75 = 25 rows down
    return fp.write()


def fmc_standoff():
    """VITA 57.1 M2.5 standoff hole at the FMC connector ends: centre 31.5 mm from the HPC pin-field centre, connector
    body (stock F.Fab) ends at 29.27 mm, leaving 2.23 mm radius. Plated Ø2.70 hole (GND), Ø4.2 pad, courtyard
    r = 2.15 mm. Spacer base must be round and <= Ø4.3 mm (stated in docs/FMC_CARRIER_revB.md)."""
    fp = FP('MountingHole_2.7mm_M2.5_FMC_Standoff', 'VITA 57.1 FMC standoff hole, M2.5, plated Ø2.70, pad Ø4.2; '
            'spacer base <= Ø4.3 mm', 'mounting hole FMC standoff M2.5', 'through_hole exclude_from_bom')
    std_texts(fp, -3.2, 3.2)
    fp.pad('1', 'thru_hole', 'circle', 0, 0, 4.2, 4.2, drill=2.7)
    fp.circle(0, 0, 2.0, 'F.Fab', 0.1)
    fp.circle(0, 0, 2.15, 'F.CrtYd', 0.05)
    fp.circle(0, 0, 2.2, 'Cmts.User', 0.1)
    return fp.write()


# ------------------------------------------------------------------------------------------ envelope STEP
def step_boxes(path, boxes, name):
    """Minimal AP214 STEP with one MANIFOLD_SOLID_BREP per axis-aligned box (x0,y0,z0,x1,y1,z1), model coords
    (KiCad: x right, y up, z up from the board)."""
    ents = []

    def add(s):
        ents.append(s)
        return f'#{len(ents)}'
    origin = add("CARTESIAN_POINT('',(0.,0.,0.))")
    dz, dx = add("DIRECTION('',(0.,0.,1.))"), add("DIRECTION('',(1.,0.,0.))")
    ax0 = add(f"AXIS2_PLACEMENT_3D('',{origin},{dz},{dx})")
    solids = []
    for b in boxes:
        x0, y0, z0, x1, y1, z1 = b
        P = {}
        for i, x in enumerate((x0, x1)):
            for j, y in enumerate((y0, y1)):
                for k, z in enumerate((z0, z1)):
                    p = add(f"CARTESIAN_POINT('',({x:.4f},{y:.4f},{z:.4f}))")
                    P[(i, j, k)] = add(f"VERTEX_POINT('',{p})")
        coords = {}
        for key in P:
            i, j, k = key
            coords[key] = ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k])
        edges = {}

        def edge(a, b):
            if (a, b) in edges:
                return edges[(a, b)], True
            if (b, a) in edges:
                return edges[(b, a)], False
            pa, pb = coords[a], coords[b]
            d = tuple(pb[t] - pa[t] for t in range(3))
            ln = math.sqrt(sum(v * v for v in d))
            pt = add(f"CARTESIAN_POINT('',({pa[0]:.4f},{pa[1]:.4f},{pa[2]:.4f}))")
            dr = add(f"DIRECTION('',({d[0] / ln:.6f},{d[1] / ln:.6f},{d[2] / ln:.6f}))")
            vec = add(f"VECTOR('',{dr},1.)")
            line = add(f"LINE('',{pt},{vec})")
            e = add(f"EDGE_CURVE('',{P[a]},{P[b]},{line},.T.)")
            edges[(a, b)] = e
            return e, True
        faces = []
        # each face: 4 corners in CCW order seen from outside, normal, ref direction
        fdefs = [
            ([(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)], (0, 0, -1), (1, 0, 0), (x0, y0, z0)),
            ([(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], (0, 0, 1), (1, 0, 0), (x0, y0, z1)),
            ([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], (0, -1, 0), (1, 0, 0), (x0, y0, z0)),
            ([(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)], (0, 1, 0), (1, 0, 0), (x0, y1, z0)),
            ([(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)], (-1, 0, 0), (0, 1, 0), (x0, y0, z0)),
            ([(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], (1, 0, 0), (0, 1, 0), (x1, y0, z0)),
        ]
        for corners, n, r, org in fdefs:
            oes = []
            for i in range(4):
                e, same = edge(corners[i], corners[(i + 1) % 4])
                oes.append(add(f"ORIENTED_EDGE('',*,*,{e},{'.T.' if same else '.F.'})"))
            loop = add(f"EDGE_LOOP('',({','.join(oes)}))")
            fb = add(f"FACE_OUTER_BOUND('',{loop},.T.)")
            po = add(f"CARTESIAN_POINT('',({org[0]:.4f},{org[1]:.4f},{org[2]:.4f}))")
            pn = add(f"DIRECTION('',({n[0]}.,{n[1]}.,{n[2]}.))")
            pr = add(f"DIRECTION('',({r[0]}.,{r[1]}.,{r[2]}.))")
            a3 = add(f"AXIS2_PLACEMENT_3D('',{po},{pn},{pr})")
            pl = add(f"PLANE('',{a3})")
            faces.append(add(f"ADVANCED_FACE('',({fb}),{pl},.T.)"))
        shell = add(f"CLOSED_SHELL('',({','.join(faces)}))")
        solids.append(add(f"MANIFOLD_SOLID_BREP('{name}',{shell})"))
    lu = add("( LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.) )")
    au = add("( NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.) )")
    su = add("( NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT() )")
    unc = add(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-07),{lu},'distance_accuracy_value','')")
    ctx = add(f"( GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({unc})) "
              f"GLOBAL_UNIT_ASSIGNED_CONTEXT(({lu},{au},{su})) REPRESENTATION_CONTEXT('','') )")
    rep = add(f"ADVANCED_BREP_SHAPE_REPRESENTATION('{name}',({ax0},{','.join(solids)}),{ctx})")
    appctx = add("APPLICATION_CONTEXT('automotive_design')")
    add(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,{appctx})")
    pctx = add(f"PRODUCT_CONTEXT('',{appctx},'mechanical')")
    prod = add(f"PRODUCT('{name}','{name}','',({pctx}))")
    pdfw = add(f"PRODUCT_DEFINITION_FORMATION('','',{prod})")
    pdctx = add(f"PRODUCT_DEFINITION_CONTEXT('part definition',{appctx},'design')")
    pd = add(f"PRODUCT_DEFINITION('design','',{pdfw},{pdctx})")
    pds = add(f"PRODUCT_DEFINITION_SHAPE('','',{pd})")
    add(f"SHAPE_DEFINITION_REPRESENTATION({pds},{rep})")
    with open(path, 'w') as fh:
        fh.write("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('envelope model generated by revb gen_fp.py'),'2;1');\n"
                 f"FILE_NAME('{name}.step','2026-12-01T00:00:00',(''),(''),'revb_gen_fp','revb_gen_fp','');\n"
                 "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n")
        for i, e in enumerate(ents, 1):
            fh.write(f'#{i}={e};\n')
        fh.write('ENDSEC;\nEND-ISO-10303-21;\n')


# Stock footprints whose 3D model files are missing from the KiCad 9.0.4 install: copy them into revb with an
# envelope model. Height = nominal body height above the board (source in comment), outline = the stock F.Fab.
ENVELOPES = {
    'Connector_Molex/Molex_Mini-Fit_Jr_5566-08A_2x04_P4.20mm_Vertical': (9.6, 'approximate; replace with Molex model'),
    'Connector_Molex/Molex_Mini-Fit_Jr_5566-06A_2x03_P4.20mm_Vertical': (9.6, 'approximate; replace with Molex model'),
    'Connector_Samtec/Samtec_FMC_ASP-134486-01_10x40_P1.27mm_Vertical': (7.5, 'approximate; replace with Samtec model'),
    'Fuse/Fuse_1812_4532Metric': (1.4, 'Bourns MF-MSMF110 nominal'),
    'Inductor_SMD/L_Bourns_SRP7028A_7.3x6.6mm': (2.8, 'Bourns SRP7028A: 2.8 mm max height'),
    'Package_SO/Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm_ThermalVias': (1.55, 'TI DDA (HSOIC-8) 1.55 mm nominal'),
}


def fab_bbox(text):
    xs, ys = [], []
    for m in re.finditer(r'\((fp_line|fp_rect|fp_poly|fp_circle|fp_arc)(.*?)\(layer "F\.Fab"\)', text, re.S):
        for x, y in re.findall(r'\((?:start|end|xy|center|mid) ([-\d.]+) ([-\d.]+)\)', m.group(2)):
            xs.append(float(x)); ys.append(float(y))
    return min(xs), min(ys), max(xs), max(ys)


def envelope_copies():
    out = []
    for key, (h, note) in ENVELOPES.items():
        lib, name = key.split('/')
        text = open(f'{STOCK}/{lib}.pretty/{name}.kicad_mod').read()
        x0, y0, x1, y1 = fab_bbox(text)
        step = os.path.join(MODDIR, name + '.step')
        step_boxes(step, [(x0, -y1, 0, x1, -y0, h)], name)          # model y = -footprint y
        text = re.sub(r'\(model "[^"]+"', f'(model "{MODEL_LOCAL}{name}.step"', text)
        text = text.replace('(descr "', f'(descr "rev B copy with envelope 3D model ({note}). ', 1)
        with open(os.path.join(LIBDIR, name + '.kicad_mod'), 'w') as fh:
            fh.write(text)
        out.append(name)
    return out


# VITA 57.1 single-width mezzanine geometry for the carrier connector, in the stock ASP-134486-01 footprint frame
# (origin = HPC pin-field centre, +x toward position 40, +y toward row K). Source: FMCHUB FMC_HPC_HEIGHT_EXTENDER and
# FMC_SINGLE_LPC_BREAKOUT rev C Altium boards (WTFPL), mapped by named pins/rows (see reports/revB_inputs_review.md s.4).
FMC_STANDOFFS = [(-31.5, 2.0), (31.5, 2.0), (-29.0, 56.6), (27.55, 56.6)]     # Ø2.70 PTH, M2.5
FMC_ENVELOPE = (-34.5, -16.4, 34.5, 62.4)                                       # regions 2+3, 69 x 78.8 mm
FMC_REGION1 = 6.0                                                               # conservative front allowance (ours)


def fmc_site_graphics():
    name = 'Samtec_FMC_ASP-134486-01_10x40_P1.27mm_Vertical'
    path = os.path.join(LIBDIR, name + '.kicad_mod')
    text = open(path).read()
    g = FP(name, '', '', '')
    x0, y0, x1, y1 = FMC_ENVELOPE
    g.rect(x0, y0, x1, y1, 'Dwgs.User', 0.15)
    g.rect(x0, y1, x1, y1 + FMC_REGION1, 'Dwgs.User', 0.1)
    for x, y in FMC_STANDOFFS:
        g.circle(x, y, 1.35, 'Dwgs.User', 0.1)
        g.line(x - 2, y, x + 2, y, 'Dwgs.User', 0.05)
        g.line(x, y - 2, x, y + 2, 'Dwgs.User', 0.05)
    for i, (txt, y) in enumerate((('VITA 57.1 single-width mezzanine envelope (regions 2+3, 69 x 78.8 mm)', y1 - 2),
                                  ('+6 mm region-1 allowance (conservative, not from VITA)', y1 + 3),
                                  ('Standoffs: M2.5, Ø2.70 PTH, 10 mm stack', y1 - 5))):
        g.items.append(f'\t(fp_text user "{txt}"\n\t\t(at 0 {f(y)} 0)\n\t\t(layer "Dwgs.User")\n\t\t(uuid "{g._u()}")\n'
                       f'\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1 1)\n\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)')
    marker = '\t(embedded_fonts no)'
    assert marker in text and 'VITA 57.1 single-width' not in text
    text = text.replace(marker, '\n'.join(g.items) + '\n' + marker, 1)
    with open(path, 'w') as fh:
        fh.write(text)


def main():
    os.makedirs(LIBDIR, exist_ok=True)
    os.makedirs(MODDIR, exist_ok=True)
    made = [pcie_slot(), tps25982(), renesas_nlg24p3(), header_2x50(), fmc_standoff()] + envelope_copies()
    fmc_site_graphics()
    for m in made:
        print('revb:' + m)


if __name__ == '__main__':
    main()
