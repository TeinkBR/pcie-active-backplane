#!/usr/bin/env python3
"""E1: build pcie_active_backplane_x16.kicad_pcb from the exported root netlist (run with KiCad's Python).

  KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
  $KPY tools_revb/gen_pcb.py <netlist.net>

Creates a 6-layer board, loads every footprint from its library, sets reference/value/fields and the schematic
link (KIID path = sheet tstamps + symbol tstamp, so DRC schematic parity works) and assigns every pad's net.
Footprints are parked in a grid; placement is done by place_pcb.py (E3). An existing board is not overwritten
unless --force is given, because later stages (placement, routing) edit it.
"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sexp import parse, find, find1  # noqa: E402

PRJ = os.path.dirname(HERE)
STOCK = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints'
OUT = os.path.join(PRJ, 'pcie_active_backplane_x16.kicad_pcb')
LAYER_NAMES = {pcbnew.F_Cu: 'L1_SIG_TOP', pcbnew.In1_Cu: 'L2_GND', pcbnew.In2_Cu: 'L3_12V',
               pcbnew.In3_Cu: 'L4_3V3_LS', pcbnew.In4_Cu: 'L5_GND', pcbnew.B_Cu: 'L6_SIG_BOT'}


def libpath(nick):
    return os.path.join(PRJ, 'footprints', 'revb.pretty') if nick == 'revb' else os.path.join(STOCK, nick + '.pretty')


def mm(v):
    return pcbnew.FromMM(v)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if os.path.exists(OUT) and '--force' not in sys.argv:
        sys.exit(f'{OUT} exists; pass --force to rebuild from scratch')
    net = parse(open(args[0]).read())
    comps = find1(net, 'components')
    nets = find1(net, 'nets')

    b = pcbnew.BOARD()
    b.SetCopperLayerCount(6)
    for lid, name in LAYER_NAMES.items():
        b.SetLayerName(lid, name)
    # GND planes are power layers (Specctra 'power': the autorouter never routes signals on them);
    # L3/L4 carry pours plus some low-speed routing (mixed)
    for lid in (pcbnew.In1_Cu, pcbnew.In4_Cu):
        b.SetLayerType(lid, pcbnew.LT_POWER)
    for lid in (pcbnew.In2_Cu, pcbnew.In3_Cu):
        b.SetLayerType(lid, pcbnew.LT_MIXED)
    tb = b.GetTitleBlock()
    tb.SetTitle('PCIe x16 active backplane')
    tb.SetRevision('B')
    tb.SetDate('2026-12-01')
    tb.SetCompany('TeinkBR')
    tb.SetComment(0, 'J2 = Root Complex (AXKU15), J3 = Endpoint (FireBird); 6-layer 1.6 mm JLCPCB impedance-controlled, ENIG')

    netinfo = {}
    for n in find(nets, 'net'):
        name = find1(n, 'name')[1]
        ni = pcbnew.NETINFO_ITEM(b, name)
        b.Add(ni)
        netinfo[name] = ni
    pad_net = {}
    for n in find(nets, 'net'):
        name = find1(n, 'name')[1]
        for node in find(n, 'node'):
            pad_net[(find1(node, 'ref')[1], str(find1(node, 'pin')[1]))] = name

    x, y, rowh = 0.0, -150.0, 0.0
    count = 0
    for c in find(comps, 'comp'):
        ref = find1(c, 'ref')[1]
        val = find1(c, 'value')[1]
        nick, fpname = find1(c, 'footprint')[1].split(':', 1)
        fp = pcbnew.FootprintLoad(libpath(nick), fpname)
        if fp is None:
            raise SystemExit(f'{ref}: footprint {nick}:{fpname} not found')
        fp.SetFPID(pcbnew.LIB_ID(nick, fpname))
        fp.SetReference(ref)
        fp.SetValue(val)
        sp = find1(c, 'sheetpath')
        sheet_ts = find1(sp, 'tstamps')[1]
        sym_ts = find1(c, 'tstamps')[1]
        fp.SetPath(pcbnew.KIID_PATH(sheet_ts + sym_ts))
        for p in find(c, 'property'):
            k, v = find1(p, 'name')[1], (find1(p, 'value') or [None, ''])[1]
            if k in ('MPN', 'LCSC', 'Note', 'Sheetname', 'Sheetfile') and v is not None:
                fp.SetField(k, v)
                fld = fp.GetFieldByName(k)
                if fld:
                    fld.SetVisible(False)
        if find1(c, 'property') is not None and any(find1(p, 'name')[1] == 'dnp' for p in find(c, 'property')):
            fp.SetDNP(True)
        for pad in fp.Pads():
            nn = pad_net.get((ref, pad.GetNumber()))
            if nn:
                pad.SetNet(netinfo[nn])
        bb = fp.GetBoundingBox(False)
        w, h = pcbnew.ToMM(bb.GetWidth()) + 2, pcbnew.ToMM(bb.GetHeight()) + 2
        if x + w > 600:
            x, y, rowh = 0.0, y - rowh, 0.0
        fp.SetPosition(pcbnew.VECTOR2I(mm(x + w / 2), mm(y - h / 2)))
        x += w
        rowh = max(rowh, h)
        b.Add(fp)
        count += 1

    # temporary outline (E3 sets the final one)
    pts = [(0, 0), (250, 0), (250, 200), (0, 200)]
    for i in range(4):
        s = pcbnew.PCB_SHAPE(b)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        s.SetStart(pcbnew.VECTOR2I(mm(pts[i][0]), mm(pts[i][1])))
        s.SetEnd(pcbnew.VECTOR2I(mm(pts[(i + 1) % 4][0]), mm(pts[(i + 1) % 4][1])))
        b.Add(s)
    b.Save(OUT)
    print(f'board: {count} footprints, {len(netinfo)} nets -> {OUT}')


if __name__ == '__main__':
    main()
