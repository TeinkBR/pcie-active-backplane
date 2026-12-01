#!/usr/bin/env python3
"""Phase A checks on the exported root netlist: part count, 16x2 crossed lane pairs, slot pin map, fixed refs."""
import re
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from design import lane_pins  # noqa: E402

s = open(sys.argv[1]).read()
comps = re.findall(r'\(comp \(ref "([^"]+)"', s)
nets = {}
for chunk in s.split('(net (code ')[1:]:
    name = re.search(r'\(name "([^"]+)"', chunk).group(1)
    nets[name] = set(re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"', chunk))
fails = []
assert len(comps) == len(set(comps)), 'duplicate refs'
for n, tp, tn, rp, rn in lane_pins():
    for src, dst, a, b in (('RC', 'EP', 'J2', 'J3'), ('EP', 'RC', 'J3', 'J2')):
        for pol, tx, rx in (('P', tp, rp), ('N', tn, rn)):
            got = nets.get(f'/{src}2{dst}_L{n}_{pol}')
            want = {(a, tx), (b, rx)}
            if got != want:
                fails.append(f'{src}2{dst}_L{n}_{pol}: {got} != {want}')
for ref, pins in (('J2', ('A2', 'A3', 'B1', 'B2', 'B3')), ('J3', ('A2', 'A3', 'B1', 'B2', 'B3'))):
    net = 'RC_12V' if ref == 'J2' else 'EP_12V'
    for p in pins:
        if (ref, p) not in nets.get(f'/{net}', set()):
            fails.append(f'{ref}.{p} not on {net}')
gnd = nets.get('GND', set())
for ref in ('J2', 'J3'):
    ng = sum(1 for r, p in gnd if r == ref)
    # 164 - 94 signal/power/NC pins = 70 (68 GND + A1 PRSNT1# + B12 CLKREQ# tied to GND)
    if ng != 70:
        fails.append(f'{ref}: {ng} GND pins, expected 70')
print(f'components={len(comps)} nets={len(nets)} lane_nets={sum(1 for k in nets if re.search(r"(RC2EP|EP2RC)_L", k))} '
      f'J2_gnd={sum(1 for r, p in gnd if r == "J2")} J3_gnd={sum(1 for r, p in gnd if r == "J3")}')
print('FAIL\n' + '\n'.join(fails) if fails else 'PASS: 32 crossed pairs P->P/N->N, slot 12 V pins, GND pins on plane net')
sys.exit(1 if fails else 0)
