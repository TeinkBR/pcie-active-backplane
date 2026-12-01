#!/usr/bin/env python3
"""Copy value / MPN / LCSC / Note fields from the schematic netlist onto the existing board (run with KiCad's
Python), so a value-only schematic change does not need a full board rebuild (which would discard routing).
Refuses if any reference or footprint differs: such changes need build_all.sh.

usage: sync_values.py <netlist.net>
"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sexp import parse, find, find1  # noqa: E402

PCB = os.path.join(os.path.dirname(HERE), 'pcie_active_backplane_x16.kicad_pcb')


def main():
    net = parse(open(sys.argv[1]).read())
    comps = find1(net, 'components')
    b = pcbnew.LoadBoard(PCB)
    fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
    changed = 0
    seen = set()
    for c in find(comps, 'comp'):
        ref = find1(c, 'ref')[1]
        seen.add(ref)
        fp = fps.get(ref)
        if fp is None:
            sys.exit(f'{ref} not on board: run build_all.sh')
        want_fp = find1(c, 'footprint')[1]
        have = f'{fp.GetFPID().GetLibNickname()}:{fp.GetFPID().GetLibItemName()}'
        if want_fp != have:
            sys.exit(f'{ref}: footprint {have} -> {want_fp}: run build_all.sh')
        val = find1(c, 'value')[1]
        if fp.GetValue() != val:
            print(f'{ref}: {fp.GetValue()} -> {val}')
            fp.SetValue(val)
            changed += 1
        for p in find(c, 'property'):
            k, v = find1(p, 'name')[1], (find1(p, 'value') or [None, ''])[1]
            if k in ('MPN', 'LCSC', 'Note') and v is not None:
                fld = fp.GetFieldByName(k)
                if fld is None or fld.GetText() != v:
                    fp.SetField(k, v)
                    fp.GetFieldByName(k).SetVisible(False)
                    changed += 1
    extra = sorted(set(fps) - seen)
    if extra:
        sys.exit(f'on board but not in schematic: {extra}: run build_all.sh')
    b.Save(PCB)
    print(f'synced: {changed} value/field changes')


if __name__ == '__main__':
    main()
