"""Rev B symbol library: copies of KiCad stock symbols (flattened) plus generated custom symbols.

Every symbol ends up in `symbols/revb.kicad_sym` under the nickname `revb`, so the schematic's
lib_symbols cache and the project library are identical (no lib_symbol_issues in ERC).
"""
import copy
import os

from sexp import Sym, parse, dump, find, find1

KICAD = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/'
LIB = 'revb'
G = 2.54

_libcache = {}


def _stock_lib(lib):
    if lib not in _libcache:
        t = parse(open(KICAD + lib + '.kicad_sym').read())
        _libcache[lib] = {s[1]: s for s in find(t, 'symbol')}
    return _libcache[lib]


def stock(lib, name, newname=None):
    """Return a flattened copy of a stock symbol, renamed to newname (default: name)."""
    syms = _stock_lib(lib)
    node = copy.deepcopy(syms[name])
    ext = find1(node, 'extends')
    if ext:
        parent = stock(lib, ext[1])
        pname = parent[1]
        merged = copy.deepcopy(parent)
        merged[1] = name
        # child properties override parent ones
        cprops = {p[1]: p for p in find(node, 'property')}
        for i, e in enumerate(merged):
            if isinstance(e, list) and e and e[0] == 'property' and e[1] in cprops:
                merged[i] = cprops.pop(e[1])
        for p in cprops.values():
            merged.append(p)
        for e in merged:
            if isinstance(e, list) and e and e[0] == 'symbol':
                e[1] = name + e[1][len(pname):]
        node = merged
    if newname and newname != node[1]:
        old = node[1]
        node[1] = newname
        for e in node:
            if isinstance(e, list) and e and e[0] == 'symbol':
                e[1] = newname + e[1][len(old):]
        for p in find(node, 'property'):
            if p[1] == 'Value':
                p[2] = newname
    return node


def _font(size=1.27, hide=False, justify=None):
    eff = [Sym('effects'), [Sym('font'), [Sym('size'), size, size]]]
    if justify:
        eff.append([Sym('justify')] + [Sym(j) for j in justify.split()])
    if hide:
        eff.append([Sym('hide'), Sym('yes')])
    return eff


def _prop(key, val, x=0.0, y=0.0, hide=False):
    return [Sym('property'), key, val, [Sym('at'), x, y, 0], _font(hide=hide)]


def _pin(num, name, etype, x, y, ang, length=G, hide_name=False):
    return [Sym('pin'), Sym(etype), Sym('line'), [Sym('at'), x, y, ang], [Sym('length'), length],
            [Sym('name'), name, _font()], [Sym('number'), str(num), _font()]]


def _snap(v):
    import math
    return math.ceil(v / G - 1e-9) * G


def box(name, units, ref='U', fp='', desc='', ds='', value=None):
    """Generated rectangular symbol.

    units: list of dicts {'L': [(num, name, type)], 'R': [...], 'T': [...], 'B': [...]}; a pin entry of
    None leaves a gap. Pins sit on a 2.54 mm grid, the body is sized from the longest name.
    """
    node = [Sym('symbol'), name, [Sym('pin_numbers'), [Sym('hide'), Sym('no')]],
            [Sym('pin_names'), [Sym('offset'), 0.508]], [Sym('exclude_from_sim'), Sym('no')],
            [Sym('in_bom'), Sym('yes')], [Sym('on_board'), Sym('yes')]]
    if len(units) > 1:
        node.insert(4, [Sym('unit_name')] if False else [Sym('pin_names'), [Sym('offset'), 0.508]])
        node.pop(4)
    node += [_prop('Reference', ref, 0, 2), _prop('Value', value or name, 0, -2),
             _prop('Footprint', fp, hide=True), _prop('Datasheet', ds, hide=True),
             _prop('Description', desc, hide=True)]
    for ui, u in enumerate(units, start=1):
        L, R, T, B = (u.get(k, []) for k in 'LRTB')
        nmax = max([len(p[1]) for side in (L, R) for p in side if p] + [4])
        half_w = _snap(max(nmax * 1.27 * 0.75 + 1.5, (max(len(T), len(B), 1) * G) / 2 + G))
        nside = max(len(L), len(R), 1)
        half_h = _snap((nside + 1) * G / 2)
        sub = [Sym('symbol'), f'{name}_{ui}_1',
               [Sym('rectangle'), [Sym('start'), -half_w, half_h], [Sym('end'), half_w, -half_h],
                [Sym('stroke'), [Sym('width'), 0.254], [Sym('type'), Sym('default')]],
                [Sym('fill'), [Sym('type'), Sym('background')]]]]
        y0 = half_h - G
        for i, p in enumerate(L):
            if p:
                sub.append(_pin(p[0], p[1], p[2], -half_w - G, y0 - i * G, 0))
        for i, p in enumerate(R):
            if p:
                sub.append(_pin(p[0], p[1], p[2], half_w + G, y0 - i * G, 180))
        x0 = -(len(T) - 1) * G / 2
        for i, p in enumerate(T):
            if p:
                sub.append(_pin(p[0], p[1], p[2], x0 + i * G, half_h + G, 270))
        x0 = -(len(B) - 1) * G / 2
        for i, p in enumerate(B):
            if p:
                sub.append(_pin(p[0], p[1], p[2], x0 + i * G, -half_h - G, 90))
        node.append(sub)
    node.append([Sym('embedded_fonts'), Sym('no')])
    return node


def pins_of(sym):
    """[(unit, number, name, etype, x, y, angle)] for a flattened symbol (unit 0 = common)."""
    out = []
    base = sym[1]
    for sub in find(sym, 'symbol'):
        unit = int(sub[1][len(base) + 1:].split('_')[0])
        for p in find(sub, 'pin'):
            at = find1(p, 'at')
            out.append((unit, str(find1(p, 'number')[1]), find1(p, 'name')[1], str(p[1]),
                        float(at[1]), float(at[2]), int(float(at[3]))))
    return out


def n_units(sym):
    us = {p[0] for p in pins_of(sym)}
    return max(us) if us else 1


def bbox(sym, unit):
    """Body+pin bounding box (symbol coords, y up) for one unit."""
    xs, ys = [], []
    base = sym[1]

    def walk(x):
        for e in x:
            if isinstance(e, list) and e:
                if e[0] in ('start', 'end', 'xy', 'center', 'mid', 'at') and len(e) >= 3 \
                        and all(isinstance(v, (Sym, str)) or True for v in e[1:3]):
                    try:
                        xs.append(float(e[1])); ys.append(float(e[2]))
                    except (TypeError, ValueError):
                        pass
                if e[0] not in ('property',):
                    walk(e)
    for sub in find(sym, 'symbol'):
        u = int(sub[1][len(base) + 1:].split('_')[0])
        if u in (0, unit):
            walk(sub)
    if not xs:
        return (-1.27, -1.27, 1.27, 1.27)
    return (min(xs), min(ys), max(xs), max(ys))


def write_lib(path, syms):
    lib = [Sym('kicad_symbol_lib'), [Sym('version'), 20241209], [Sym('generator'), 'revb_gen'],
           [Sym('generator_version'), '9.0']] + list(syms)
    with open(path, 'w') as f:
        f.write(dump(lib) + '\n')
