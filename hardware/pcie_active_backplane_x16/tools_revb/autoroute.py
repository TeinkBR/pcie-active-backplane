#!/usr/bin/env python3
"""E6 autorouting with Freerouting (run with KiCad's Python).

  autoroute.py export <out.dsn>   lock every existing track/via (PCIe lanes, power via farms), export Specctra DSN
  autoroute.py import <in.ses>    import the routed session into the board and save

Freerouting itself is run between the two steps (see build notes in reports/revB/phaseE_status.md), with the
native CLI rebuilt from v2.5.0 sources (tools_revb/freerouting_fix/README.md):
  freerouting-cli -de board.dsn -do board.ses --router.autorouter.max_passes=N -mt 8
"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(os.path.dirname(HERE), 'pcie_active_backplane_x16.kicad_pcb')


def main():
    mode, path = sys.argv[1], os.path.abspath(sys.argv[2])
    b = pcbnew.LoadBoard(PCB)
    if mode == 'export':
        n = 0
        for t in b.GetTracks():
            t.SetLocked(True)
            n += 1
        for fp in b.GetFootprints():
            fp.SetLocked(True)
        b.Save(PCB)
        ok = pcbnew.ExportSpecctraDSN(b, path)
        print(f'locked {n} tracks/vias; DSN export {"ok" if ok else "FAILED"}: {path}')
    elif mode == 'import':
        before = sum(1 for t in b.GetTracks() if t.IsLocked())
        ok = pcbnew.ImportSpecctraSES(b, path)
        if not ok:
            sys.exit('SES import FAILED')
        after = list(b.GetTracks())
        locked = sum(1 for t in after if t.IsLocked())
        filler = pcbnew.ZONE_FILLER(b)
        filler.Fill(b.Zones())
        b.Save(PCB)
        print(f'SES imported: {len(after)} tracks/vias ({locked} locked, {before} before); zones refilled')
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
