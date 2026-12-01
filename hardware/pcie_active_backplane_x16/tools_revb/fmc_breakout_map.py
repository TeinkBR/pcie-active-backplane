#!/usr/bin/env python3
"""Write the FMC breakout header map (header pin -> FMC signal -> FMC connector pin) from design.py.

Outputs reports/revB/fmc_breakout_map.csv (used for silk labels in Phase E) and prints a check summary.
Identical for FMC1 and FMC2 (same sheet design); designators per site come from the netlist.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D                      # noqa: E402
from fmc_hpc_pins import FMC_HPC        # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'reports', 'revB', 'fmc_breakout_map.csv')


def main():
    sheet = D.SHEETS['fmc_carrier']
    fmc = next(c for c in sheet.comps if c.sym == D.FMC)
    net2fmcpin = {}
    for pin, net in fmc.pins.items():
        if net:
            net2fmcpin.setdefault(net, []).append(pin)
    headers = [c for c in sheet.comps if c.sym == D.HDR2x50]
    rows, seen = [], set()
    for h, comp in enumerate(headers, start=1):
        for pin in sorted(comp.pins, key=int):
            net = comp.pins[pin]
            fpins = '' if net == 'GND' else ' '.join(net2fmcpin.get(net, []))
            if net != 'GND':
                assert fpins, f'{net} has no FMC pin'
                assert net not in seen, f'{net} broken out twice'
                seen.add(net)
            rows.append({'header': f'FMC_BRK{h}', 'pin': int(pin), 'signal': net, 'fmc_pin': fpins,
                         'row': 'odd' if int(pin) % 2 else 'even'})
    expected = {n for base in D.BREAKOUT_PAIRS for n in D._pair_nets(base)}
    assert seen == expected, (len(seen), len(expected))
    # every pair sits on consecutive pins (P, N) followed by a GND
    for r0, r1, r2 in zip(rows, rows[1:], rows[2:]):
        if r0['signal'].endswith('_P') and r0['signal'] != 'GND':
            assert r1['signal'] == r0['signal'][:-2] + '_N' and r2['signal'] == 'GND', (r0, r1, r2)
    nc = sorted(n for n in set(FMC_HPC.values()) if n.startswith(('DP', 'GBTCLK')))
    with open(OUT, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['header', 'pin', 'row', 'signal', 'fmc_pin'])
        w.writeheader()
        w.writerows(rows)
    print(f'{len(headers)} headers, {len(rows)} pins, {len(seen) // 2} pairs broken out (P,N,GND), '
          f'{sum(r["signal"] == "GND" for r in rows)} GND pins; not connected: {len(nc)} DP/GBTCLK nets')


if __name__ == '__main__':
    main()
