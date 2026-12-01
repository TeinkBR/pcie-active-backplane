#!/usr/bin/env python3
"""Generate the rev B hierarchical schematic from design.py.

Writes (relative to the KiCad project folder):
  pcie_active_backplane_x16.kicad_sch   root sheet (sheet symbols, sheet pins, wires, labels)
  sheets/<name>.kicad_sch               one file per sheet design (reused sheets share a file)
  symbols/revb.kicad_sym, sym-lib-table project symbol library (identical to the lib_symbols cache)
Every symbol pin gets exactly one of: a net label at its end, a GND symbol, or a no-connect flag.
"""
import math
import os
import sys
import uuid
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design as D          # noqa: E402
import symlib as S          # noqa: E402
from sexp import Sym, dump  # noqa: E402

PRJ = os.path.dirname(HERE)
PROJECT = 'pcie_active_backplane_x16'
NS = uuid.UUID('6b1f3c1e-0000-4000-8000-00000000b00b')
ROOT_UUID = str(uuid.uuid5(NS, 'root'))
DATE = '2026-12-01'
PAPERS = [('A4', 297, 210), ('A3', 420, 297), ('A2', 594, 420), ('A1', 841, 594), ('A0', 1189, 841)]
CH = 1.05          # approx. label character width at 1.27 mm text
G = 1.27


def uid(*k):
    return str(uuid.uuid5(NS, '/'.join(map(str, k))))


def snap(v, g=G):
    return round(v / g) * g


def font(justify=None, hide=False, size=1.27):
    e = [Sym('effects'), [Sym('font'), [Sym('size'), size, size]]]
    if justify:
        e.append([Sym('justify')] + [Sym(j) for j in justify.split()])
    if hide:
        e.append([Sym('hide'), Sym('yes')])
    return e


def prop(k, v, x, y, hide=False, justify=None, ang=0):
    return [Sym('property'), k, v, [Sym('at'), round(x, 4), round(y, 4), ang], font(justify, hide)]


OUT_DIR = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}     # pin angle -> outward (screen)
LBL_ANG = {(-1, 0): 180, (1, 0): 0, (0, -1): 90, (0, 1): 270}
GND_ROT = {(0, 1): 0, (0, -1): 180, (1, 0): 90, (-1, 0): 270}


class Placed:
    """One symbol unit on a sheet plus the annotations hanging off its pins."""

    def __init__(self, ci, comp, unit, ports):
        self.ci, self.comp, self.unit = ci, comp, unit
        sym = D.SYMBOLS[comp.sym]
        self.pins = [p for p in S.pins_of(sym) if p[0] in (0, unit)]
        bx0, by0, bx1, by1 = S.bbox(sym, unit)
        self.body = (bx0, -by1, bx1, -by0)          # screen coords
        self.ann = []                                # (kind, net, x, y, dir)
        xs, ys = [self.body[0], self.body[2]], [self.body[1], self.body[3]]
        side_pins = False
        for _, num, _, _, px, py, ang in self.pins:
            if num not in comp.pins:
                raise KeyError(f'{comp.sym} {comp.value}: pin {num} unassigned')
            net = comp.pins[num]
            x, y = px, -py
            d = OUT_DIR[ang % 360]
            side_pins |= d[1] == 0
            if net is None:
                kind, ln = 'nc', 1.0
            elif net == 'GND':
                kind, ln = 'gnd', 4.0
            else:
                kind = 'hier' if net in ports else 'label'
                ln = len(net) * CH + (3.0 if kind == 'hier' else 1.0)
            self.ann.append((kind, net, x, y, d))
            xs.append(x + d[0] * ln); ys.append(y + d[1] * ln)
            xs.append(x); ys.append(y)
            if d[0] == 0:
                xs += [x - 1.5, x + 1.5]
            else:
                ys += [y - 1.5, y + 1.5]
        self.side_pins = side_pins
        tl = max(len(comp.value), 6) * CH
        if side_pins:
            ys += [min(ys) - 2.6, max(ys) + 2.6]
        else:
            xs.append(self.body[2] + 1.5 + tl)
        self.ext = (min(xs), min(ys), max(xs), max(ys))
        self.w, self.h = self.ext[2] - self.ext[0], self.ext[3] - self.ext[1]


def layout(sheet):
    items = []
    for ci, comp in enumerate(sheet.comps):
        nu = S.n_units(D.SYMBOLS[comp.sym])
        units = sorted({p[0] for p in S.pins_of(D.SYMBOLS[comp.sym])} - {0}) or [1]
        for u in units if nu > 1 else [1]:
            items.append(Placed(ci, comp, u, sheet.ports))
    gap = 5.08
    for name, pw, ph in PAPERS[1:]:
        x0, y0, xmax, ymax = 15.0, 15.0, pw - 15.0, ph - 45.0
        cx, cy, rowh, ok = x0, y0, 0.0, True
        for it in items:
            if cx + it.w > xmax and cx > x0:
                cx, cy, rowh = x0, cy + rowh + gap, 0.0
            if it.w > xmax - x0:
                ok = False
                break
            it.origin = (snap(cx - it.ext[0] + G), snap(cy - it.ext[1] + G))
            cx += it.w + gap
            rowh = max(rowh, it.h)
        if ok and cy + rowh <= ymax:
            return name, items
    raise RuntimeError(f'{sheet.name}: does not fit on A0')


def placed_symbol(lib_name, x, y, unit, ref_paths, props, pins, rot=0, dnp=False, in_bom=True, on_board=True,
                  key=''):
    node = [Sym('symbol'), [Sym('lib_id'), f'{S.LIB}:{lib_name}'], [Sym('at'), round(x, 4), round(y, 4), rot],
            [Sym('unit'), unit], [Sym('exclude_from_sim'), Sym('no')], [Sym('in_bom'), Sym('yes' if in_bom else 'no')],
            [Sym('on_board'), Sym('yes' if on_board else 'no')], [Sym('dnp'), Sym('yes' if dnp else 'no')],
            [Sym('uuid'), uid('sym', key)]] + props
    node += [[Sym('pin'), p, [Sym('uuid'), uid('pin', key, p)]] for p in pins]
    node.append([Sym('instances'), [Sym('project'), PROJECT] + [
        [Sym('path'), path, [Sym('reference'), ref], [Sym('unit'), unit]] for path, ref in ref_paths]])
    return node


def label(kind, net, x, y, d, key, shape='bidirectional'):
    ang = LBL_ANG[d]
    just = 'left' if ang in (0, 90) else 'right'
    if kind == 'hier':
        return [Sym('hierarchical_label'), net, [Sym('shape'), Sym(shape)], [Sym('at'), round(x, 4), round(y, 4), ang],
                [Sym('fields_autoplaced'), Sym('yes')], font(just), [Sym('uuid'), uid('lbl', key)]]
    return [Sym('label'), net, [Sym('at'), round(x, 4), round(y, 4), ang], [Sym('fields_autoplaced'), Sym('yes')],
            font(just + ' bottom'), [Sym('uuid'), uid('lbl', key)]]


def title_block(title, page_note=''):
    tb = [Sym('title_block'), [Sym('title'), title], [Sym('date'), DATE], [Sym('rev'), 'B'],
          [Sym('company'), 'TeinkBR'],
          [Sym('comment'), 1, 'PCIe x16 active backplane rev B: J2 = Root Complex (AXKU15), J3 = Endpoint (FireBird)'],
          [Sym('comment'), 2, 'Generated by tools_revb/gen_sch.py from tools_revb/design.py; edit the source, not this file']]
    if page_note:
        tb.append([Sym('comment'), 3, page_note])
    return tb


def lib_symbols(names):
    out = [Sym('lib_symbols')]
    for n in sorted(names):
        import copy
        s = copy.deepcopy(D.SYMBOLS[n])
        s[1] = f'{S.LIB}:{n}'
        out.append(s)
    return out


def main():
    # ---- references: per instance, in INSTANCES order
    counters = Counter()
    inst_uuid = {inst: uid('sheet', inst) for inst, _, _ in D.INSTANCES}
    inst_path = {inst: f'/{ROOT_UUID}/{inst_uuid[inst]}' for inst in inst_uuid}
    by_sheet = defaultdict(list)
    for inst, sh, _ in D.INSTANCES:
        by_sheet[sh].append(inst)
    refs = {}
    reserved = set()
    for inst, sh, _ in D.INSTANCES:
        for ci, comp in enumerate(D.SHEETS[sh].comps):
            if inst in comp.fixed:
                refs[(inst, ci)] = comp.fixed[inst]
                assert comp.fixed[inst] not in reserved, comp.fixed[inst]
                reserved.add(comp.fixed[inst])
    for inst, sh, _ in D.INSTANCES:
        for ci, comp in enumerate(D.SHEETS[sh].comps):
            if (inst, ci) in refs:
                continue
            counters[comp.ref] += 1
            while f'{comp.ref}{counters[comp.ref]}' in reserved:
                counters[comp.ref] += 1
            refs[(inst, ci)] = f'{comp.ref}{counters[comp.ref]}'

    used_syms = set(D.SYMBOLS)
    os.makedirs(os.path.join(PRJ, 'sheets'), exist_ok=True)
    os.makedirs(os.path.join(PRJ, 'symbols'), exist_ok=True)
    pwr_count = Counter()
    page_of = {}
    for pg, (inst, _, _) in enumerate(D.INSTANCES, start=2):
        page_of[inst] = str(pg)

    for sh_name, insts in by_sheet.items():
        sheet = D.SHEETS[sh_name]
        paper, items = layout(sheet)
        body = []
        gnd_k = 0
        for it in items:
            ox, oy = it.origin
            comp, ci = it.comp, it.ci
            key = f'{sh_name}/{ci}/{it.unit}'
            props = []
            bx0, by0, bx1, by1 = (ox + it.body[0], oy + it.body[1], ox + it.body[2], oy + it.body[3])
            if it.side_pins:
                props.append(prop('Reference', refs[(insts[0], ci)], (bx0 + bx1) / 2, it.ext[1] + oy + 1.3, justify=None))
                props.append(prop('Value', comp.value, (bx0 + bx1) / 2, it.ext[3] + oy - 1.0))
            else:
                props.append(prop('Reference', refs[(insts[0], ci)], bx1 + 1.5, (by0 + by1) / 2 - 1.0, justify='left'))
                props.append(prop('Value', comp.value, bx1 + 1.5, (by0 + by1) / 2 + 1.5, justify='left'))
            fp = comp.fp or [p for p in D.SYMBOLS[comp.sym] if isinstance(p, list) and p[:2] == [Sym('property'), 'Footprint']][0][2]
            props += [prop('Footprint', fp, ox, oy, hide=True), prop('Datasheet', '', ox, oy, hide=True),
                      prop('Description', '', ox, oy, hide=True)]
            if comp.ref not in ('#PWR', '#FLG'):
                props += [prop('MPN', comp.mpn, ox, oy, hide=True), prop('LCSC', '', ox, oy, hide=True)]
            if comp.note:
                props.append(prop('Note', comp.note, ox, oy, hide=True))
            is_mech = comp.sym in (D.MH, D.FID, D.TP)   # bare pads/holes: not BOM items (matches footprint attrs)
            body.append(placed_symbol(
                comp.sym, ox, oy, it.unit, [(inst_path[i], refs[(i, ci)]) for i in insts], props,
                [p[1] for p in it.pins], dnp=comp.dnp, in_bom=not (is_mech or comp.ref in ('#PWR', '#FLG')),
                key=key))
            for k, (kind, net, x, y, d) in enumerate(it.ann):
                ax, ay = round(ox + x, 4), round(oy + y, 4)
                akey = f'{key}/{k}'
                if kind == 'nc':
                    body.append([Sym('no_connect'), [Sym('at'), ax, ay], [Sym('uuid'), uid('nc', akey)]])
                elif kind == 'gnd':
                    gnd_k += 1
                    gref = []
                    for i in insts:
                        pwr_count[i] += 1
                    gref = [(inst_path[i], f'#PWR{page_of[i]}{gnd_k:03d}') for i in insts]
                    body.append(placed_symbol(D.GNDSYM, ax, ay, 1, gref, [
                        prop('Reference', '#PWR', ax, ay, hide=True), prop('Value', 'GND', ax + d[0] * 3, ay + d[1] * 4.5, hide=d[1] == 0),
                        prop('Footprint', '', ax, ay, hide=True), prop('Datasheet', '', ax, ay, hide=True),
                        prop('Description', '', ax, ay, hide=True)], ['1'], rot=GND_ROT[d], key=f'gnd/{akey}'))
                else:
                    body.append(label(kind, net, ax, ay, d, akey, sheet.ports.get(net, 'bidirectional')))
        doc = [Sym('kicad_sch'), [Sym('version'), 20250114], [Sym('generator'), 'eeschema'],
               [Sym('generator_version'), '9.0'], [Sym('uuid'), uid('file', sh_name)], [Sym('paper'), paper],
               title_block(sheet.title, f'Sheet design "{sh_name}", instances: {", ".join(insts)}'),
               lib_symbols({it.comp.sym for it in items} | ({D.GNDSYM} if gnd_k else set()))] + body + \
            [[Sym('embedded_fonts'), Sym('no')]]
        with open(os.path.join(PRJ, sheet.file), 'w') as f:
            f.write(dump(doc) + '\n')
        print(f'{sheet.file}: {paper}, {len(items)} symbol units, instances {insts}')

    write_root(inst_uuid, page_of)
    S.write_lib(os.path.join(PRJ, 'symbols', 'revb.kicad_sym'),
                [D.SYMBOLS[n] for n in sorted(used_syms)])
    with open(os.path.join(PRJ, 'sym-lib-table'), 'w') as f:
        f.write('(sym_lib_table\n\t(version 7)\n\t(lib (name "revb") (type "KiCad") '
                '(uri "${KIPRJMOD}/symbols/revb.kicad_sym") (options "") (descr "Rev B project symbols"))\n)\n')


ROOT_COLUMNS = [['power_input', 'clock_reset', 'sideband_ui'],
                ['slot_power_RC', 'slot_power_EP', 'fmc_power_1', 'fmc_power_2'],
                ['slot_J2_RC'], ['slot_J3_EP'], ['fmc_carrier_1', 'fmc_carrier_2']]


def write_root(inst_uuid, page_of):
    body = []
    inst = {i: (sh, m) for i, sh, m in D.INSTANCES}
    x = 20.32
    gnd_k = 0
    used = set()
    max_y = 0
    for col in ROOT_COLUMNS:
        y = 30.48
        colw = 0
        for name in col:
            sh, mapping = inst[name]
            sheet = D.SHEETS[sh]
            ports = list(sheet.ports)
            w = 50.8
            h = (len(ports) + 1) * 2.54
            su = inst_uuid[name]
            node = [Sym('sheet'), [Sym('at'), x, y], [Sym('size'), w, h], [Sym('exclude_from_sim'), Sym('no')],
                    [Sym('in_bom'), Sym('yes')], [Sym('on_board'), Sym('yes')], [Sym('dnp'), Sym('no')],
                    [Sym('fields_autoplaced'), Sym('yes')], [Sym('stroke'), [Sym('width'), 0.1524], [Sym('type'), Sym('solid')]],
                    [Sym('fill'), [Sym('color'), 0, 0, 0, 0.0]], [Sym('uuid'), su],
                    prop('Sheetname', name, x, y - 0.7, justify='left bottom'),
                    prop('Sheetfile', sheet.file, x, y + h + 0.6, justify='left top')]
            lab_w = 0
            for k, port in enumerate(ports):
                py = y + (k + 1) * 2.54
                node.append([Sym('pin'), port, Sym(sheet.ports[port]), [Sym('at'), x + w, py, 0],
                             [Sym('uuid'), uid('spin', name, port)], font('right')])
                net = mapping[port]
                x2 = x + w + 5.08
                body.append([Sym('wire'), [Sym('pts'), [Sym('xy'), x + w, py], [Sym('xy'), x2, py]],
                             [Sym('stroke'), [Sym('width'), 0], [Sym('type'), Sym('default')]],
                             [Sym('uuid'), uid('rw', name, port)]])
                if net == 'GND':
                    gnd_k += 1
                    body.append(placed_symbol(D.GNDSYM, x2, py, 1, [(f'/{ROOT_UUID}', f'#PWR0{gnd_k:03d}')], [
                        prop('Reference', '#PWR', x2, py, hide=True), prop('Value', 'GND', x2 + 3, py + 1.5, hide=True),
                        prop('Footprint', '', x2, py, hide=True), prop('Datasheet', '', x2, py, hide=True),
                        prop('Description', '', x2, py, hide=True)], ['1'], rot=90, key=f'rootgnd/{name}/{port}'))
                    used.add(D.GNDSYM)
                else:
                    body.append(label('label', net, x2, py, (1, 0), f'root/{name}/{port}'))
                lab_w = max(lab_w, len(net) * CH + 8)
            node.append([Sym('instances'), [Sym('project'), PROJECT,
                                            [Sym('path'), f'/{ROOT_UUID}', [Sym('page'), page_of[name]]]]])
            body.append(node)
            colw = max(colw, w + 5.08 + lab_w)
            y += h + 12.7
        max_y = max(max_y, y)
        x = snap(x + colw + 12.7, 2.54)
    notes = '\n'.join([
        'Rev B notes',
        '- The hierarchical schematic is the single source of truth (the flat rev A sheet is archived in archive/revA).',
        '- FMC1/FMC2 are populated VITA 57.1 HPC carrier sites with powered breakout to 3x 2x50 1.27 mm headers each (no longer "future only").',
        '- FMC DP0-9 and GBTCLK0/1 are not connected: headers cannot carry multi-gigabit lanes.',
        '- Lanes cross over J2 TX -> J3 RX and J3 TX -> J2 RX. No AC caps on the backplane (TX caps are on the cards).',
        '- J3 FireBird CXP-6 is a PCIe Gen2 x8 card: with it the link trains at Gen2 x8 at best. The board is designed for Gen3 x16.',
        '- SI claim: designed to 85 ohm PCIe rules; no measured eye.'])
    body.append([Sym('text'), notes, [Sym('exclude_from_sim'), Sym('no')], [Sym('at'), 20.32, max_y + 5, 0],
                 font('left bottom'), [Sym('uuid'), uid('rootnote')]])
    width = x + 20
    paper = next(n for n, pw, ph in PAPERS if pw >= width and ph >= max_y + 55)
    doc = [Sym('kicad_sch'), [Sym('version'), 20250114], [Sym('generator'), 'eeschema'],
           [Sym('generator_version'), '9.0'], [Sym('uuid'), ROOT_UUID], [Sym('paper'), paper],
           title_block('PCIe x16 active backplane rev B: system root'), lib_symbols(used)] + body + [
        [Sym('sheet_instances'), [Sym('path'), '/', [Sym('page'), '1']]], [Sym('embedded_fonts'), Sym('no')]]
    with open(os.path.join(PRJ, f'{PROJECT}.kicad_sch'), 'w') as f:
        f.write(dump(doc) + '\n')
    print(f'{PROJECT}.kicad_sch: root on {paper}, {len(D.INSTANCES)} sheet instances')


if __name__ == '__main__':
    main()
