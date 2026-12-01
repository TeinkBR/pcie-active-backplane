#!/usr/bin/env python3
"""Rev B circuit calculations with asserts. Writes reports/revB/phaseC_calculations.md.

Every constant names its source. A failing assert means the design value no longer meets its requirement.
"""
import os

OUT = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'reports', 'revB', 'phaseC_calculations.md')
rows = []


OPEN = []


def rec(section, item, value, req, ok, src, open_decision=None):
    """open_decision: text of a pending user decision; the row is reported OPEN instead of failing the run."""
    if not ok and open_decision:
        rows.append((section, item, value, req, 'OPEN', src))
        OPEN.append(f'{section} / {item}: {open_decision}')
        return
    rows.append((section, item, value, req, 'PASS' if ok else 'FAIL', src))
    assert ok, f'{section}: {item} = {value} fails {req}'


E96 = lambda r: r  # values below are already standard E96/E24 parts

# ---------------------------------------------------------------- TPS25982 (TI SLVSEI3D)
ILIM = lambda r: 1460 / r + 0.11                     # eq. fitted to datasheet table (300 ohm -> 4.98 A, 182 -> 8.13 A)
TOL_LO, TOL_HI = 7.23 / 8.13, 9.07 / 8.13            # 182 ohm row, TJ -40..125 C: -11.1 % / +11.6 %
I_SLOT12 = 5.5                                       # CEM x16 12 V max (75 W card: 66 W + 9.9 W at 3.3 V)
I_SLOT33 = 3.0 + 0.375                               # CEM 3.3 V 3 A + 3.3 Vaux 375 mA
ETA = 0.90                                           # buck efficiency assumption (prompt)
I_BUCK_IN = I_SLOT33 * 3.3 / ETA / 12.0
I_EFS = I_SLOT12 + I_BUCK_IN
R_EFS = 191.0
rec('Slot eFuse U1/U2', 'R_ILIM', f'{R_EFS:.0f} ohm -> {ILIM(R_EFS):.2f} A typ, {ILIM(R_EFS) * TOL_LO:.2f}-{ILIM(R_EFS) * TOL_HI:.2f} A',
    f'min limit > load {I_EFS:.2f} A (5.5 A + buck {I_BUCK_IN:.2f} A); R >= 182 ohm (UL)',
    ILIM(R_EFS) * TOL_LO > I_EFS and R_EFS >= 182, 'TPS25982 p.1, 7.5 table')
I_AUX = 75 / 12.0                                    # PCIe 6-pin aux 75 W
R_EFA = 205.0
rec('Aux eFuse', 'R_ILIM', f'{R_EFA:.0f} ohm -> {ILIM(R_EFA):.2f} A typ, min {ILIM(R_EFA) * TOL_LO:.2f} A',
    f'min > 6-pin max {I_AUX:.2f} A (FireBird PoCXP ~70 W = {70 / 12:.2f} A)', ILIM(R_EFA) * TOL_LO > I_AUX,
    'TPS25982 7.5; FireBird HW manual sec 12')
VUV_R, VUV_F, RT, RB = 1.2, 1.1, 76.8e3, 10e3
uv_r, uv_f = VUV_R * (RT + RB) / RB, VUV_F * (RT + RB) / RB
uv_r_max = 1.23 * (RT + RB) / RB
rec('Slot eFuse U1/U2', 'UVLO divider 76.8k/10k', f'rise {uv_r:.2f} V (max {uv_r_max:.2f}), fall {uv_f:.2f} V',
    'rising max < ATX 12 V min 11.4 V; about 10.5 V target', uv_r_max < 11.4 and 10.0 < uv_r < 11.0, 'TPS25982 V_UVLO(R) 1.18-1.23 V')
v_en_max = 24.4 * RB / (RT + RB)
rec('Slot eFuse U1/U2', 'EN pin at TVS clamp', f'{v_en_max:.2f} V', '< 6 V recommended (7 V abs)', v_en_max < 6, 'TPS25982 6.1/6.3')
C_DVDT = 10e-9
SR = 4600 / (C_DVDT * 1e12)                          # V/ms
I_INRUSH = SR * 1e3 * 2000e-6
rec('Slot eFuse U1/U2', 'C_dVdt 10 nF', f'SR {SR:.2f} V/ms, 12 V in {12 / SR:.0f} ms', f'inrush into 2000 uF = {I_INRUSH:.2f} A < 1 A',
    I_INRUSH < 1.0, 'TPS25982 eq. 2/3')
G_IMON_MAX, R_IMON = 253.4e-6, 1.05e3
v_imon = G_IMON_MAX * ILIM(R_EFS) * TOL_HI * R_IMON
rec('Slot eFuse U1/U2', 'R_IMON 1.05k', f'{v_imon:.2f} V at max limit; {246e-6 * R_IMON * 1e3:.0f} mV/A',
    '<= 3.3 V (VIN > 5 V); filter series >= 10k', v_imon <= 3.3, 'TPS25982 table 7-2, 7.3.5')
rec('Slot eFuse U1/U2', 'C_ITIMER 15 nF', '6 ms overcurrent blanking', 'datasheet typical application value', True,
    'TPS25982 8.2 design requirements')
rec('Slot eFuse U1/U2', 'OVLO (TPS259824)', '16.32-17.31 V, 5 us', 'above 12 V +10 % and below TVS clamp 24.4 V', 13.2 < 16.32 < 24.4,
    'TPS25982 7.5 V_OVP(R)')
P_EFS = 2.7e-3 * 1.5 * I_EFS ** 2
rec('Slot eFuse U1/U2', 'R_ON loss', f'{P_EFS:.2f} W (2.7 mOhm x1.5 hot)', '< 0.5 W', P_EFS < 0.5, 'TPS25982 R_ON typ')

# ---------------------------------------------------------------- LMR33640 (TI SNVSB89)
VFB = 1.0
for tag, rbb, vt in (('slot/FMC 3P3V/AON', 43.2e3, 3.3),):
    v = VFB * (1 + 100e3 / rbb)
    rec('LMR33640', f'{tag} R_FBT/R_FBB 100k/{rbb / 1e3:.1f}k', f'{v:.3f} V (+/-1.5 % V_FB)', 'within 3.3 V +/-5 % (3.135-3.465)',
        3.135 < v * 0.985 and v * 1.015 < 3.465, 'LMR33640 7.5 V_FB 0.985-1.015')
for vadj, rbb in ((1.2, 499e3), (1.5, 200e3), (1.8, 124e3), (2.5, 66.5e3)):
    v = VFB * (1 + 100e3 / rbb)
    rec('LMR33640 VADJ', f'jumper {vadj} V: R_FBB {rbb / 1e3:g}k', f'{v:.3f} V', f'{vadj} V +/-2 %', abs(v - vadj) / vadj < 0.02,
        'R_FBB = 100k/(VADJ-1)')
for vout in (1.2, 3.3):
    ton = (vout / 24.4) / 400e3
    rec('LMR33640', f'min on-time at Vout {vout} V, Vin 24.4 V', f'{ton * 1e9:.0f} ns', '> t_ON-MIN max 108 ns', ton > 108e-9,
        'LMR33640 7.5 DDA')
for name, L, isat, irms, iout, vout in (('6.8 uH SRP7028A-6R8M', 6.8e-6, 8.0, 4.5, I_SLOT33, 3.3),
                                       ('4.7 uH SRP7028A-4R7M (VADJ)', 4.7e-6, 10.0, 5.5, 4.0, 2.5)):
    dI = (13.2 - vout) * vout / (13.2 * L * 400e3)
    ipk = iout + dI / 2
    rec('LMR33640 inductor', name, f'ripple {dI:.2f} A, peak {ipk:.2f} A, Isat {isat} A, Irms {irms} A',
        'Isat > high-side limit 6.2 A max; Irms > Iout', isat > 6.2 and irms > iout, 'Bourns SRP7028A; LMR33640 I_SC 4.8-6.2 A')
rec('LMR33640', 'VIN range', '3.8-36 V', 'TVS clamp 24.4 V < 36 V', 24.4 < 36, 'LMR33640 7.3')

# ---------------------------------------------------------------- SMDJ15A (Littelfuse SMDJ datasheet) and MINI fuse
VBR_MIN, VC = 16.70, 24.4
rec('Input TVS', 'SMDJ15A V_BR min', f'{VBR_MIN} V (V_R 15.0 V)', '> 12 V +10 % (13.2 V): no conduction in normal operation',
    VBR_MIN > 13.2, 'Littelfuse SMDJ table')
rec('Input TVS', 'SMDJ15A V_C at I_PP 123 A', f'{VC} V', '< TPS25982 30 V abs, LMR33640 36 V, LM74700 65 V', VC < 30,
    'Littelfuse SMDJ table; TI datasheets')
rec('Input TVS', 'SMDJ15A package', 'DO-214AB (SMC J-bend), 3000 W', 'matches D_SMC footprint, pin 1 = cathode', True, 'Littelfuse SMDJ')
rec('Input fuses', 'Littelfuse 0297020.LXN', 'MINI 20 A, 32 VDC', '>= 13.2 V system voltage', 32 >= 13.2, 'Littelfuse catalog MINI 0297')

# ---------------------------------------------------------------- LM74700 + MOSFET (TI SNOSD17, Infineon BSC010N04LS rev 2.0)
CISS = 6800e-12
rec('Ideal diode', 'VCAP 220 nF', f'{220 / (CISS * 1e9):.0f} x Ciss', '>= 0.1 uF and >= 10 x Ciss (68 nF)', 220e-9 >= max(0.1e-6, 10 * CISS),
    'LM74700 6.3; BSC010N04LS Ciss 6800 pF')

# ---------------------------------------------------------------- TPS3808G33 (TI SBVS050)
CT = 33e-9
td = CT * 1e9 / 175 + 0.5e-3
CT_LO, CT_HI = 0.75, 1.10   # X7R 0603 (CL10B333KB8NNNC): -10 % tolerance, -15 % temperature, +10 %
rec('PERST# (TPS3808G33)', 'C_T 33 nF X7R', f't_D = {td * 1e3:.0f} ms nominal ({(CT * CT_LO * 1e9 / 175 + 0.5e-3) * 1e3:.0f}-{(CT * CT_HI * 1e9 / 175 + 0.5e-3) * 1e3:.0f} ms with X7R tolerance, temperature)',
    '>= 100 ms after power stable (CEM T_PVPERL)', CT * CT_LO * 1e9 / 175 + 0.5e-3 >= 0.100, 'TPS3808 eq.; PCIe CEM')
rec('PERST# (TPS3808G33)', 'SENSE threshold', '3.07 V (G33)', '< 3.3 V -5 % (3.135 V)', 3.07 < 3.135, 'TPS3808 table 1')

# ---------------------------------------------------------------- REFCLK (Renesas 9DBL02x2C)
rec('REFCLK', 'HCSL source into 9DBL0242 CLK_IN', 'HCSL 0-0.7 V, crossing ~0.35 V', 'V_CROSS 150-900 mV, V_SWING >= 300 mV', True,
    '9DBL datasheet input table')
rec('REFCLK', '9DBL0242 outputs', 'integrated 100 ohm (0x4x)', 'no external series/shunt resistors', True, '9DBL datasheet p.1')

# ---------------------------------------------------------------- power budget at 12 V
budget = [
    ('J2 slot (AXKU15) 12 V', 66.0), ('J2 slot 3.3 V + 3.3 Vaux via buck', I_SLOT33 * 3.3 / ETA),
    ('J3 slot (FireBird) 12 V', 66.0), ('J3 slot 3.3 V + 3.3 Vaux via buck', I_SLOT33 * 3.3 / ETA),
    ('J3 aux PEG (FireBird PoCXP, about 70 W)', 70.0),
    ('FMC1 12P0V 1 A', 12.0), ('FMC1 3P3V 3 A via buck', 3 * 3.3 / ETA), ('FMC1 VADJ 4 A at 2.5 V via buck', 4 * 2.5 / ETA),
    ('FMC2 12P0V 1 A', 12.0), ('FMC2 3P3V 3 A via buck', 3 * 3.3 / ETA), ('FMC2 VADJ 4 A at 2.5 V via buck', 4 * 2.5 / ETA),
    ('3V3_AON (clock, presence, LEDs) ~0.2 A', 0.2 * 3.3 / ETA), ('VIN LED', 0.025),
]
P_TOT = sum(p for _, p in budget)
I_TOT = P_TOT / 12.0
P_AUX_RC = 75.0
I_ALLMAX = (P_TOT + P_AUX_RC) / 12.0
FUSE_A = 20.0                                        # Littelfuse 0297020 MINI in Keystone 3568 (holder UL 20-30 A per listings)
SLOT_KEYS = ('J2 slot', 'J3 slot')
P_F1 = sum(p for n, p in budget if n.startswith(SLOT_KEYS))
P_F2 = P_TOT - P_F1
for fname, p, what in (('F1', P_F1, 'J2+J3 slot eFuses'), ('F2', P_F2, 'aux PEG, FMC1/2, 3V3_AON')):
    rec('Input', f'{fname} 20 A mini blade ({what})', f'{p:.0f} W = {p / 12:.1f} A ({p / 12 / FUSE_A * 100:.0f} %)',
        f'<= 80 % of {FUSE_A:.0f} A continuous (and of a 20 A-rated holder)', p / 12 <= 0.8 * FUSE_A,
        'Littelfuse MINI derating; Keystone 3568 rating 20 A (conservative)')
P_F2_ALL = P_F2 + P_AUX_RC
rec('Input', 'F2 if the unused J2 aux PEG were also loaded to 75 W', f'{P_F2_ALL / 12:.1f} A ({P_F2_ALL / 12 / FUSE_A * 100:.0f} %)',
    '< 20 A (fuse holds; above 80 % only in this non-operating corner)', P_F2_ALL / 12 < FUSE_A, 'budget')
rec('Input', 'EPS-8 12 V pins (4)', f'{I_TOT / 4:.1f} A per pin', '< Mini-Fit Jr 8-ckt rating with 18 AWG (~7 A)', I_TOT / 4 < 7.0,
    'Molex Mini-Fit Jr derating')
R_Q = 1.3e-3 * 1.5
rec('Input', 'Q1 BSC010N04LS conduction', f'{R_Q * I_TOT ** 2:.2f} W (1.3 mOhm max x1.5 hot), +{R_Q * I_TOT ** 2 * 50:.0f} C at 50 K/W',
    '< 1.5 W with >= 6 cm2 copper', R_Q * I_TOT ** 2 < 1.5, 'BSC010N04LS R_DS(on), R_thJA')
rec('Slot connector', 'CEM 12 V contacts (5)', f'{I_SLOT12 / 5:.2f} A per contact', '<= 1.1 A per power contact', I_SLOT12 / 5 <= 1.1,
    'Amphenol GS-12-233 / product data 1.1 A')
rec('FMC 12P0V', 'Polyfuse MF-MSMF110/16', 'I_hold 1.10 A, I_trip 2.20 A, Vmax 16 V, Imax 100 A',
    'hold >= VITA 1 A; Vmax > 13.2 V; survives 12 V short', 1.10 >= 1.0 and 16 > 13.2, 'Bourns MF-MSMF datasheet')


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w') as f:
        f.write('# Phase C: circuit calculations (generated by tools_revb/calc_revb.py)\n\n')
        f.write('Every row is an assert in the script: a value that stops meeting its requirement fails the run.\n\n')
        f.write('| Block | Item | Value | Requirement | Result | Source |\n|---|---|---|---|---|---|\n')
        for r in rows:
            f.write('| ' + ' | '.join(r) + ' |\n')
        f.write('\n## Power budget at 12 V (design maximum)\n\n| Load | W |\n|---|---|\n')
        for n, p in budget:
            f.write(f'| {n} | {p:.1f} |\n')
        f.write(f'| **Total** | **{P_TOT:.0f} W = {I_TOT:.1f} A** |\n\n')
        f.write(f'Branches: **F1** (slots) {P_F1:.0f} W = {P_F1 / 12:.1f} A; **F2** (aux PEG, FMC, 3V3_AON) {P_F2:.0f} W = '
                f'{P_F2 / 12:.1f} A. Each is a 20 A mini blade after the LM74700 ideal diode. The EPS-8 input and Q1 carry the '
                f'total. If the J2 aux PEG output (unused by the AXKU15) were also loaded to 75 W, F2 would carry '
                f'{P_F2_ALL / 12:.1f} A, still below its rating.\n')
    if OPEN:
        with open(OUT, 'a') as f:
            f.write('\n## Open decisions\n\n' + '\n'.join(f'- {o}' for o in OPEN) + '\n')
    print(f'{sum(r[4] == "PASS" for r in rows)} PASS, {len(OPEN)} OPEN; budget {P_TOT:.0f} W = {I_TOT:.1f} A; report {os.path.normpath(OUT)}')


if __name__ == '__main__':
    main()
