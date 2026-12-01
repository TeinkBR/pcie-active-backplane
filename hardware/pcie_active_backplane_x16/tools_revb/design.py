"""Rev B circuit description (single source of truth for the schematic generator).

Each sheet lists its ports (nets that cross the hierarchy) and its components. A component maps every
symbol pin number to a net name; None means a deliberate no-connect. 'GND' is the global ground.
Values are from the datasheets recorded in reports/revB_inputs_review.md and the rev B prompt.
"""
import re

from fmc_hpc_pins import FMC_HPC
import symlib as S

# --------------------------------------------------------------------------------------------- symbols
SYMBOLS = {}


def _add(sym):
    SYMBOLS[sym[1]] = sym
    return sym[1]


R = _add(S.stock('Device', 'R'))
C = _add(S.stock('Device', 'C'))
CP = _add(S.stock('Device', 'C_Polarized'))
L = _add(S.stock('Device', 'L'))
LED = _add(S.stock('Device', 'LED'))
FUSE = _add(S.stock('Device', 'Fuse'))
PFUSE = _add(S.stock('Device', 'Polyfuse'))
FB = _add(S.stock('Device', 'FerriteBead_Small'))
LM74700 = _add(S.stock('Power_Management', 'LM74700'))
LMR = _add(S.stock('Regulator_Switching', 'LMR33640ADDA'))
TPS3808 = _add(S.stock('Power_Supervisor', 'TPS3808DBV'))
NMOS = _add(S.stock('Transistor_FET', '2N7002'))
PMOS = _add(S.stock('Transistor_FET', 'BSS84'))
BAT54C = _add(S.stock('Diode', 'BAT54C'))
SWPUSH = _add(S.stock('Switch', 'SW_Push'))
SWSPDT = _add(S.stock('Switch', 'SW_SPDT'))
TP = _add(S.stock('Connector', 'TestPoint'))
MH = _add(S.stock('Mechanical', 'MountingHole_Pad'))
FID = _add(S.stock('Mechanical', 'Fiducial'))
C1x02 = _add(S.stock('Connector_Generic', 'Conn_01x02'))
C1x04 = _add(S.stock('Connector_Generic', 'Conn_01x04'))
C2x03 = _add(S.stock('Connector_Generic', 'Conn_02x03_Top_Bottom'))
C2x04TB = _add(S.stock('Connector_Generic', 'Conn_02x04_Top_Bottom'))
C2x04 = _add(S.stock('Connector_Generic', 'Conn_02x04_Odd_Even'))
C2x05 = _add(S.stock('Connector_Generic', 'Conn_02x05_Odd_Even'))
GNDSYM = _add(S.stock('power', 'GND'))
PWRFLAG = _add(S.stock('power', 'PWR_FLAG'))

TPS25982 = _add(S.box('TPS25982', [{
    'L': [('1', 'IN', 'power_in'), ('2', 'IN', 'power_in'), ('3', 'IN', 'power_in'), ('16', 'IN', 'power_in'),
          ('25', 'IN(EP1)', 'power_in'), None, ('6', 'EN/UVLO', 'input'), ('12', 'LDSTRT', 'input'),
          None, ('4', 'GND', 'power_in'), ('5', 'GND', 'power_in'), ('14', 'GND', 'power_in'),
          ('26', 'GND(EP2)', 'power_in')],
    'R': [('17', 'OUT', 'passive'), ('18', 'OUT', 'passive'), ('19', 'OUT', 'passive'), ('20', 'OUT', 'passive'),
          ('21', 'OUT', 'passive'), ('22', 'OUT', 'passive'), ('23', 'OUT', 'passive'), ('24', 'OUT', 'passive'),
          None, ('13', 'PG', 'open_collector'), ('9', 'IMON', 'passive'), ('8', 'ILIM', 'passive'),
          ('7', 'ITIMER', 'passive'), ('15', 'dVdt', 'passive'), ('10', 'RETRY_DLY', 'passive'),
          ('11', 'NRETRY', 'passive')]}],
    fp='revb:TI_RGE0024M_VQFN-24-2EP_4x4mm_P0.5mm', ds='https://www.ti.com/lit/ds/symlink/tps25982.pdf',
    desc='2.7-24 V 15 A eFuse, VQFN-24 RGE0024M with split exposed pad (25 = IN, 26 = GND)'))

CK9DBL = _add(S.box('9DBL0242', [{
    'L': [('4', 'CLK_IN', 'input'), ('5', 'CLK_IN#', 'input'), None, ('22', 'CKPWRGD_PD#', 'input'),
          ('15', 'vOE0#', 'input'), ('19', 'vOE1#', 'input'), ('24', 'HIBW_BYPM_LOBW#', 'input'),
          ('23', 'vSADR_tri', 'input'), ('7', 'SDATA', 'bidirectional'), ('9', 'SCLK', 'input'), None,
          ('1', 'FB_DNC', 'no_connect'), ('2', 'FB_DNC#', 'no_connect')],
    'R': [('3', 'VDDR3.3', 'power_in'), ('8', 'VDDDIG3.3', 'power_in'), ('16', 'VDDA3.3', 'power_in'),
          ('10', 'VDDO3.3', 'power_in'), ('21', 'VDDO3.3', 'power_in'), None,
          ('13', 'DIF0', 'output'), ('14', 'DIF0#', 'output'), ('17', 'DIF1', 'output'), ('18', 'DIF1#', 'output'),
          None, ('11', 'NC', 'no_connect'), ('12', 'NC', 'no_connect'), ('20', 'NC', 'no_connect'),
          ('6', 'GNDDIG', 'power_in'), ('25', 'EPAD', 'power_in')]}],
    fp='revb:Renesas_NLG24P3_VQFN-24-1EP_4x4mm_P0.5mm_EP2.6x2.6mm',
    ds='https://www.renesas.com/en/document/dst/9dbl02x2-datasheet',
    desc='2-output 3.3 V PCIe zero-delay/fanout buffer, LP-HCSL with integrated 100 ohm terminations'))

OSC = _add(S.box('Osc_Diff_OE', [{
    'L': [('1', 'OE', 'input'), ('2', 'NC', 'no_connect'), ('3', 'GND', 'power_in')],
    'R': [('6', 'VDD', 'power_in'), ('4', 'OUT', 'output'), ('5', 'OUT#', 'output')]}], ref='Y',
    fp='Oscillator:Oscillator_SMD_IDT_JS6-6_5.0x3.2mm_P1.27mm',
    desc='100 MHz differential HCSL oscillator, 3.3 V, 6-pin 5.0x3.2 mm, OE active high'))

QPWR = _add(S.box('Q_NMOS_TDSON8', [{
    'L': [('4', 'G', 'passive')], 'R': [('5', 'D', 'passive'), None, ('1', 'S', 'passive'),
                                         ('2', 'S', 'passive'), ('3', 'S', 'passive')]}], ref='Q',
    fp='Package_TO_SOT_SMD:TDSON-8-1', desc='40 V N-MOSFET, TDSON-8 (pads 1-3 S, 4 G, 5 D)'))

TVS = _add(S.box('D_TVS_Uni', [{'T': [('1', 'K', 'passive')], 'B': [('2', 'A', 'passive')]}], ref='D',
                 desc='Unidirectional TVS (pin 1 cathode)'))


def _slot_units():
    a = [(str(f'A{i}'), f'A{i}', 'passive') for i in range(1, 83)]
    b = [(str(f'B{i}'), f'B{i}', 'passive') for i in range(1, 83)]
    return [{'L': a[:41], 'R': a[41:]}, {'L': b[:41], 'R': b[41:]}]


SLOT = _add(S.box('PCIe_x16_Slot', _slot_units(), ref='J',
                  fp='revb:PCIe_x16_Slot_THT_Amphenol_10018783-10203TLF',
                  desc='PCI Express x16 CEM slot, 164 pos, vertical THT (unit 1 = side A, unit 2 = side B)'))


def _fmc_units():
    units = []
    for left, right in ('AB', 'CD', 'EF', 'GH', 'JK'):
        units.append({side: [(f'{r}{i}', f'{r}{i} {FMC_HPC[f"{r}{i}"]}', 'passive') for i in range(1, 41)]
                      for side, r in (('L', left), ('R', right))})
    return units


FMC = _add(S.box('FMC_HPC_Carrier', _fmc_units(), ref='J',
                 fp='revb:Samtec_FMC_ASP-134486-01_10x40_P1.27mm_Vertical',
                 desc='VITA 57.1 FMC HPC carrier connector (5 units: AB, CD, EF, GH, JK)'))
HDR2x50 = _add(S.box('Conn_02x50_Odd_Even', [{
    'L': [(str(2 * i + 1), f'Pin_{2 * i + 1}', 'passive') for i in range(50)],
    'R': [(str(2 * i + 2), f'Pin_{2 * i + 2}', 'passive') for i in range(50)]}], ref='J',
    fp='revb:PinHeader_2x50_P1.27mm_Vertical', desc='2x50 1.27 mm header'))

# ------------------------------------------------------------------------------------------ footprints
F0603 = {'R': 'Resistor_SMD:R_0603_1608Metric', 'C': 'Capacitor_SMD:C_0603_1608Metric'}
FP = dict(
    R='Resistor_SMD:R_0603_1608Metric', C='Capacitor_SMD:C_0603_1608Metric',
    C0805='Capacitor_SMD:C_0805_2012Metric', C1206='Capacitor_SMD:C_1206_3216Metric',
    C1210='Capacitor_SMD:C_1210_3225Metric', CP='Capacitor_SMD:CP_Elec_10x10.5',
    LED='LED_SMD:LED_0603_1608Metric', FB='Inductor_SMD:L_0805_2012Metric',
    L='revb:L_Bourns_SRP7028A_7.3x6.6mm', TP='TestPoint:TestPoint_Pad_D1.5mm',
    SOT23='Package_TO_SOT_SMD:SOT-23', SOT236='Package_TO_SOT_SMD:SOT-23-6',
    SMC='Diode_SMD:D_SMC', SOD323='Diode_SMD:D_SOD-323',
    PFUSE='revb:Fuse_1812_4532Metric', FUSE='Fuse:Fuseholder_Blade_Mini_Keystone_3568',
    EPS='revb:Molex_Mini-Fit_Jr_5566-08A_2x04_P4.20mm_Vertical',
    PEG6='revb:Molex_Mini-Fit_Jr_5566-06A_2x03_P4.20mm_Vertical',
    H1x04='Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical',
    H1x02='Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',
    H2x04_127='Connector_PinHeader_1.27mm:PinHeader_2x04_P1.27mm_Vertical',
    H2x05_127='Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical',
    H2x04='Connector_PinHeader_2.54mm:PinHeader_2x04_P2.54mm_Vertical',
    SWPUSH='Button_Switch_THT:SW_PUSH_6mm', SWSLIDE='Button_Switch_THT:SW_Slide_SPDT_Straight_CK_OS102011MS2Q',
    MH3='MountingHole:MountingHole_3.2mm_M3_Pad_Via', MH25='MountingHole:MountingHole_2.7mm_M2.5_Pad_Via',
    FID='Fiducial:Fiducial_1mm_Mask2mm',
)


class Comp:
    def __init__(self, sym, value, pins, fp='', ref=None, mpn='', dnp=False, note='', fixed=None):
        self.sym, self.value, self.pins, self.fp, self.mpn, self.dnp, self.note = sym, value, pins, fp, mpn, dnp, note
        self.fixed = fixed or {}   # {instance name: reference} for designators fixed by the spec
        self.ref = ref or {'R': 'R', 'C': 'C', 'C_Polarized': 'C', 'L': 'L', 'LED': 'D', 'Fuse': 'F',
                           'Polyfuse': 'F', 'FerriteBead_Small': 'FB', 'TestPoint': 'TP', 'MountingHole_Pad': 'H',
                           'Fiducial': 'FID', 'GND': '#PWR', 'PWR_FLAG': '#FLG'}.get(sym, None)
        if self.ref is None:
            self.ref = (S_REF.get(sym) or 'U')


S_REF = {LM74700: 'U', LMR: 'U', TPS3808: 'U', NMOS: 'Q', PMOS: 'Q', BAT54C: 'D', SWPUSH: 'SW', SWSPDT: 'SW',
         C1x02: 'J', C1x04: 'J', C2x03: 'J', C2x04TB: 'J', C2x04: 'J', C2x05: 'J', QPWR: 'Q', TVS: 'D',
         SLOT: 'J', FMC: 'J', HDR2x50: 'J', OSC: 'Y', TPS25982: 'U', CK9DBL: 'U'}


def r(a, b, val, fp=FP['R'], **k):
    return Comp(R, val, {'1': a, '2': b}, fp, **k)


def c(a, b, val, fp=FP['C'], **k):
    return Comp(C, val, {'1': a, '2': b}, fp, **k)


def tp(net, val=None):
    return Comp(TP, val or net, {'1': net}, FP['TP'])


def flag(net):
    return Comp(PWRFLAG, 'PWR_FLAG', {'1': net})


def led(anode_net, k_net, val='LED_GRN'):
    return Comp(LED, val, {'2': anode_net, '1': k_net}, FP['LED'])


def buck(vin, vout, pg, tag, l_val='6.8uH', rfbt='100k', rfbb='43.2k', n_out=4, en=None, fixed=None):
    """LMR33640ADDA, 400 kHz. V_FB = 1.0 V: R_FBB = R_FBT / (Vout - 1); 100k/43.2k -> 3.315 V."""
    sw, boot, vcc, fbn = f'{tag}_SW', f'{tag}_BOOT', f'{tag}_VCC', f'{tag}_FB'
    parts = [
        Comp(LMR, 'LMR33640ADDA', {'1': 'GND', '2': vin, '3': en or vin, '4': pg, '5': fbn, '6': vcc,
                                   '7': boot, '8': sw, '9': 'GND'}, 'revb:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm_ThermalVias',
             mpn='TI LMR33640ADDAR', fixed=fixed),
        c(vin, 'GND', '10uF 25V X7R', FP['C1206']), c(vin, 'GND', '220nF 50V'),
        c(vcc, 'GND', '1uF 16V'), c(boot, sw, '100nF 16V'),
        Comp(L, l_val, {'1': sw, '2': vout}, FP['L'], mpn={'6.8uH': 'Bourns SRP7028A-6R8M', '4.7uH': 'Bourns SRP7028A-4R7M'}[l_val]),
        r(vout, fbn, rfbt + ' 1%'),
    ]
    if rfbb:
        parts.append(r(fbn, 'GND', rfbb + ' 1%'))
    parts += [c(vout, 'GND', '22uF 10V X7R', FP['C1206']) for _ in range(n_out)]
    return parts


def efuse(vin, vout, en, pg, imon_tp, rilim, tag, fixed=None):
    """TPS259824LNRGE: I_LIM = 1460/R_ILIM + 0.11 A (slot 191 ohm -> 7.75 A typ, 6.9 A min; see calc_revb.py). C_dVdt = 4600/SR pF; 10 nF -> 0.46 V/ms, which keeps
    inrush <= 0.92 A into 2000 uF. C_ITIMER 15 nF -> 6 ms blanking (datasheet typical application)."""
    im = f'{tag}_IMON'
    return [
        Comp(TPS25982, 'TPS259824LNRGE', {
            **{p: vin for p in ('1', '2', '3', '16', '25')}, **{p: 'GND' for p in ('4', '5', '14', '26')},
            '6': en, '7': f'{tag}_ITIMER', '8': f'{tag}_ILIM', '9': im, '10': 'GND', '11': 'GND', '12': 'GND',
            '13': pg, '15': f'{tag}_DVDT', **{str(p): vout for p in range(17, 25)}}, mpn='TI TPS259824LNRGER',
             fixed=fixed),
        r(f'{tag}_ILIM', 'GND', rilim + ' 1%'), c(f'{tag}_ITIMER', 'GND', '15nF C0G'),
        c(f'{tag}_DVDT', 'GND', '10nF C0G'), r(im, 'GND', '1.05k 1%'),
        r(im, imon_tp, '10k'), c(imon_tp, 'GND', '100nF'), tp(imon_tp, imon_tp),   # TI: filter series >= 10k
        c(vin, 'GND', '10uF 25V X7R', FP['C1206']), c(vin, 'GND', '100nF 50V'),
    ]


# --------------------------------------------------------------------------------------------- sheets
class Sheet:
    def __init__(self, name, title, ports, comps):
        self.name, self.title, self.ports, self.comps = name, title, ports, comps
        self.file = f'sheets/{name}.kicad_sch'


def power_input():
    comps = [
        Comp(C2x04TB, 'EPS12V 2x4', {**{str(i): 'GND' for i in range(1, 5)}, **{str(i): 'VIN_RAW' for i in range(5, 9)}},
             FP['EPS'], ref='J', fixed={'power_input': 'J1'}, mpn='Molex 0039281083 (Mini-Fit Jr 5566-08A)',
             note='EPS12V input from ATX PSU: pins 1-4 GND, 5-8 +12 V'),
        # Reverse protection first, then two fused branches (user decision 2026-12-01: one 30 A mini blade at
        # 82 % of rating had too little margin, and PCB ATO holders are UL-rated <= 30 A).
        Comp(LM74700, 'LM74700QDBVRQ1', {'1': 'LM_VCAP', '2': 'GND', '3': 'VIN_RAW', '4': 'VIN_12V',
                                          '5': 'LM_GATE', '6': 'VIN_RAW'}, FP['SOT236'], mpn='TI LM74700QDBVRQ1'),
        c('LM_VCAP', 'VIN_RAW', '220nF 25V X7R', note='VCAP to ANODE; >= 0.1 uF and >= 10x Ciss (6.8 nF) of Q1'),
        Comp(QPWR, 'BSC010N04LS', {'1': 'VIN_RAW', '2': 'VIN_RAW', '3': 'VIN_RAW', '4': 'LM_GATE',
                                   '5': 'VIN_12V'}, ref='Q', fixed={'power_input': 'Q1'}, mpn='Infineon BSC010N04LSATMA1'),
        Comp(TVS, 'SMDJ15A', {'1': 'VIN_12V', '2': 'GND'}, FP['SMC'], mpn='Littelfuse SMDJ15A'),
        Comp(CP, '220uF 25V polymer', {'1': 'VIN_12V', '2': 'GND'}, FP['CP']),
        Comp(CP, '220uF 25V polymer', {'1': 'VIN_12V', '2': 'GND'}, FP['CP']),
        *[c('VIN_12V', 'GND', '10uF 25V X7R', FP['C1210']) for _ in range(4)],
        c('VIN_12V', 'GND', '100nF 50V'),
        # F1: both slot eFuses (2 x 6.53 A = 13.1 A, 65 %); F2: both aux PEG eFuses, FMC sites, 3V3_AON (11.6 A, 58 %)
        Comp(FUSE, '20A ATM', {'1': 'VIN_12V', '2': 'VIN_SLOT'}, FP['FUSE'], fixed={'power_input': 'F1'},
             mpn='Keystone 3568 holder + Littelfuse 0297020.LXN (MINI 20 A 32 VDC)', note='Branch: J2/J3 slot eFuses'),
        Comp(FUSE, '20A ATM', {'1': 'VIN_12V', '2': 'VIN_AUX'}, FP['FUSE'], fixed={'power_input': 'F2'},
             mpn='Keystone 3568 holder + Littelfuse 0297020.LXN (MINI 20 A 32 VDC)', note='Branch: aux PEG eFuses, FMC1/2 power, 3V3_AON'),
        c('VIN_SLOT', 'GND', '10uF 25V X7R', FP['C1210']), c('VIN_AUX', 'GND', '10uF 25V X7R', FP['C1210']),
        r('VIN_12V', 'LED_VIN_A', '4.7k'), led('LED_VIN_A', 'GND'),
        tp('VIN_12V'), tp('VIN_SLOT'), tp('VIN_AUX'), tp('GND', 'GND'),
        flag('VIN_RAW'), flag('VIN_12V'), flag('VIN_SLOT'), flag('VIN_AUX'), flag('GND'),
    ]
    return Sheet('power_input', 'Power input: EPS12V, ideal diode, TVS, bulk, two fused 20 A branches',
                 {'VIN_SLOT': 'output', 'VIN_AUX': 'output'}, comps)


def slot_power():
    """Used twice (RC = J2, EP = J3)."""
    comps = [
        # UVLO divider: 10.5 V rising -> R_top/R_bot = 10.5/1.2 - 1 = 7.75; 76.8k/10k -> 10.42 V
        r('VIN_SLOT', 'EN', '76.8k 1%'), r('EN', 'GND', '10k 1%'),
        *efuse('VIN_SLOT', 'SLOT_12V', 'EN', 'PG', 'IMON_SLOT', '191', 'EFS',
               fixed={'slot_power_RC': 'U1', 'slot_power_EP': 'U2'}),   # 7.75 A typ
        *[c('SLOT_12V', 'GND', '22uF 25V X7R', FP['C1210']) for _ in range(2)], c('SLOT_12V', 'GND', '100nF 50V'),
        # aux PEG output, switched by the same EN (POWER switch)
        *efuse('VIN_AUX', 'AUX_12V', 'EN', None, 'IMON_AUX', '205', 'EFA'),    # 7.23 A
        c('AUX_12V', 'GND', '22uF 25V X7R', FP['C1210']), c('AUX_12V', 'GND', '100nF 50V'),
        Comp(C2x03, 'PCIe 6-pin aux out', {'1': 'AUX_12V', '2': 'AUX_12V', '3': 'AUX_12V', '4': 'GND', '5': 'GND',
                                           '6': 'GND'}, FP['PEG6'], ref='J', mpn='Molex 0455580003 (PCIe 6-pin header)'),
        *buck('SLOT_12V', 'SLOT_3V3', 'PG', 'BK', fixed={'slot_power_RC': 'U4', 'slot_power_EP': 'U5'}),
        Comp(FB, '600R 2A', {'1': 'SLOT_3V3', '2': 'SLOT_3V3AUX'}, FP['FB'], mpn='Murata BLM21PG601SN1D',
             note='3.3Vaux from slot 3.3 V (375 mA max)'),
        c('SLOT_3V3AUX', 'GND', '1uF 16V'),
        r('SLOT_3V3', 'LED_PG_A', '1k'), led('LED_PG_A', 'GND'),
        tp('SLOT_12V'), tp('SLOT_3V3'), tp('AUX_12V'),
        flag('SLOT_12V'), flag('SLOT_3V3'), flag('SLOT_3V3AUX'), flag('AUX_12V'),
    ]
    return Sheet('slot_power', 'Slot power: 12 V eFuse, aux PEG eFuse, 3.3 V buck, 3.3 Vaux',
                 {'VIN_SLOT': 'input', 'VIN_AUX': 'input', 'SLOT_12V': 'output', 'SLOT_3V3': 'output', 'SLOT_3V3AUX': 'output',
                  'EN': 'bidirectional', 'PG': 'bidirectional'}, comps)


def clock_reset():
    comps = [
        *buck('VIN_AUX', '3V3_AON', 'AON_PG', 'BKA', n_out=2),
        r('AON_PG', '3V3_AON', '10k'),
        Comp(OSC, '100MHz HCSL', {'1': 'OSC_OE', '2': None, '3': 'GND', '4': 'OSC_P', '5': 'OSC_N', '6': '3V3_AON'},
             ref='Y', mpn='SiTime SiT9121 100 MHz HCSL 3.3 V 5x3.2 (ordering code in BOM)'),
        r('OSC_OE', '3V3_AON', '10k'), c('3V3_AON', 'GND', '100nF'),
        r('OSC_P', 'CLKIN_P', '33'), r('OSC_N', 'CLKIN_N', '33'),
        r('CLKIN_P', 'GND', '49.9 1%'), r('CLKIN_N', 'GND', '49.9 1%'),
        Comp(CK9DBL, '9DBL0242CKILF', {
            '1': None, '2': None, '3': 'VDDR', '4': 'CLKIN_P', '5': 'CLKIN_N', '6': 'GND', '7': 'CK_SDATA',
            '8': 'VDDD', '9': 'CK_SCLK', '10': 'VDDO', '11': None, '12': None, '13': 'REFCLK_RC_P',
            '14': 'REFCLK_RC_N', '15': 'GND', '16': 'VDDA', '17': 'REFCLK_EP_P', '18': 'REFCLK_EP_N', '19': 'GND',
            '20': None, '21': 'VDDO', '22': 'AON_PG', '23': None, '24': 'CK_BW', '25': 'GND'},
            mpn='Renesas 9DBL0242CKILF (BKILF is obsolete)'),
        r('CK_SDATA', '3V3_AON', '10k'), r('CK_SCLK', '3V3_AON', '10k'),
        r('CK_BW', '3V3_AON', '10k', dnp=True, note='Pin is internally biased to VDD/2 = bypass. Fit this alone for HIBW'),
        r('CK_BW', 'GND', '10k', dnp=True, note='Fit this alone for LOBW (PLL low bandwidth)'),
        *[x for rail in ('VDDR', 'VDDD', 'VDDA', 'VDDO') for x in (
            Comp(FB, '120R 1A', {'1': '3V3_AON', '2': rail}, FP['FB'], mpn='Murata BLM21PG121SN1D'),
            c(rail, 'GND', '100nF'), flag(rail))],
        c('VDDO', 'GND', '100nF'), c('3V3_AON', 'GND', '10uF 10V', FP['C0805']),
        flag('3V3_AON'),
        # PERST# per slot: TPS3808G33, C_T 33 nF -> t_D = 33/175 + 0.5 ms = 189 ms
        *[x for s in ('RC', 'EP') for x in (
            Comp(TPS3808, 'TPS3808G33DBVR', {'1': f'PERST_{s}_N', '2': 'GND', '3': f'{s}_PG', '4': f'{s}_CT',
                                            '5': f'{s}_3V3', '6': f'{s}_3V3'}, FP['SOT236'],
                 mpn='TI TPS3808G33DBVR'),
            c(f'{s}_CT', 'GND', '33nF 5% C0G'), c(f'{s}_3V3', 'GND', '100nF'),
            r(f'PERST_{s}_N', f'{s}_3V3', '10k'), tp(f'PERST_{s}_N'))],
        Comp(BAT54C, 'BAT54C', {'1': 'RC_PG', '2': 'EP_PG', '3': 'RESET_BTN'}, FP['SOT23'],
             note='RESET button pulls both MR nets low'),
        # FPGA hold of J3 PERST#: open-drain from AXKU15, ESD clamp, 1k series
        Comp(C1x02, 'FPGA_HOLD_EP', {'1': 'HOLD_EP', '2': 'GND'}, FP['H1x02'], ref='J'),
        Comp(TVS, 'ESD 3.3V uni', {'1': 'HOLD_EP', '2': 'GND'}, FP['SOD323'], mpn='TBD: unidirectional 3.3 V ESD diode, SOD-323 (choose in BOM phase)'),
        r('HOLD_EP', 'PERST_EP_N', '1k'),
        tp('REFCLK_RC_P'), tp('3V3_AON'),
    ]
    return Sheet('clock_reset', 'REFCLK (100 MHz HCSL -> 9DBL0242) and PERST# sequencing',
                 {'VIN_AUX': 'input', '3V3_AON': 'output', 'REFCLK_RC_P': 'output', 'REFCLK_RC_N': 'output',
                  'REFCLK_EP_P': 'output', 'REFCLK_EP_N': 'output', 'RC_3V3': 'input', 'EP_3V3': 'input',
                  'RC_PG': 'bidirectional', 'EP_PG': 'bidirectional', 'RESET_BTN': 'bidirectional',
                  'PERST_RC_N': 'output', 'PERST_EP_N': 'output'}, comps)


def lane_pins():
    """CEM x16: (lane, TXp, TXn, RXp, RXn) card-referenced pin names."""
    out = []
    for n in range(16):
        if n == 0:
            tx, rx = 14, 16
        elif n <= 3:
            tx, rx = 19 + 4 * (n - 1), 21 + 4 * (n - 1)
        elif n <= 7:
            tx, rx = 33 + 4 * (n - 4), 35 + 4 * (n - 4)
        else:
            tx, rx = 50 + 4 * (n - 8), 52 + 4 * (n - 8)
        out.append((n, f'B{tx}', f'B{tx + 1}', f'A{rx}', f'A{rx + 1}'))
    return out


def slot_pinmap():
    m = {'A1': 'GND', 'A2': 'SLOT_12V', 'A3': 'SLOT_12V', 'B1': 'SLOT_12V', 'B2': 'SLOT_12V', 'B3': 'SLOT_12V',
         'A9': 'SLOT_3V3', 'A10': 'SLOT_3V3', 'B8': 'SLOT_3V3', 'B10': 'SLOT_3V3AUX', 'A11': 'PERST_N',
         'A13': 'REFCLK_P', 'A14': 'REFCLK_N', 'B5': 'SMCLK', 'B6': 'SMDAT', 'B11': 'WAKE_N', 'B12': 'GND',
         'A5': None, 'A6': None, 'A7': None, 'A8': None, 'B9': None,
         'B17': 'PRSNT2_N', 'B31': 'PRSNT2_N', 'B48': 'PRSNT2_N', 'B81': 'PRSNT2_N',
         'A19': None, 'A32': None, 'A33': None, 'A50': None, 'B30': None, 'B82': None}
    for n, tp_, tn, rp, rn in lane_pins():
        for pin, net in ((tp_, f'TX_P{n}'), (tn, f'TX_N{n}'), (rp, f'RX_P{n}'), (rn, f'RX_N{n}')):
            assert pin not in m, pin
            m[pin] = net
    for side in 'AB':
        for i in range(1, 83):
            m.setdefault(f'{side}{i}', 'GND')
    assert len(m) == 164
    return m


def pcie_slot():
    """Used twice: slot_J2_RC (AXKU15 root complex) and slot_J3_EP (FireBird endpoint)."""
    comps = [
        Comp(SLOT, 'PCIe x16 slot', slot_pinmap(), ref='J', fixed={'slot_J2_RC': 'J2', 'slot_J3_EP': 'J3'}, mpn='Amphenol 10018783-10203TLF'),
        r('SMCLK', 'SLOT_3V3AUX', '2.2k'), r('SMDAT', 'SLOT_3V3AUX', '2.2k'), r('WAKE_N', 'SLOT_3V3AUX', '10k'),
        r('PRSNT2_N', '3V3_AON', '10k'),
        Comp(PMOS, 'BSS84', {'1': 'PRSNT2_N', '2': '3V3_AON', '3': 'PRSNT_LED'}, FP['SOT23'], mpn='Nexperia BSS84,215'),
        r('PRSNT_LED', 'PRSNT_LED_A', '1k'), led('PRSNT_LED_A', 'GND', 'LED_BLU'),
        c('SLOT_12V', 'GND', '10uF 25V X7R', FP['C1206']), c('SLOT_12V', 'GND', '100nF 50V'),
        c('SLOT_3V3', 'GND', '10uF 10V', FP['C0805']), c('SLOT_3V3', 'GND', '100nF'),
        c('SLOT_3V3AUX', 'GND', '100nF'),
    ]
    ports = {'SLOT_12V': 'input', 'SLOT_3V3': 'input', 'SLOT_3V3AUX': 'input', '3V3_AON': 'input',
             'PERST_N': 'input', 'REFCLK_P': 'input', 'REFCLK_N': 'input', 'SMCLK': 'bidirectional',
             'SMDAT': 'bidirectional', 'WAKE_N': 'bidirectional'}
    for n in range(16):
        ports.update({f'TX_P{n}': 'output', f'TX_N{n}': 'output', f'RX_P{n}': 'input', f'RX_N{n}': 'input'})
    return Sheet('pcie_slot', 'PCIe x16 CEM slot (lanes, sideband, presence)', ports, comps)


def sideband_ui():
    comps = [
        Comp(C1x04, 'SMB_RC', {'1': 'RC_SMCLK', '2': 'RC_SMDAT', '3': 'RC_WAKE_N', '4': 'GND'}, FP['H1x04'], ref='J'),
        Comp(C1x04, 'SMB_EP', {'1': 'EP_SMCLK', '2': 'EP_SMDAT', '3': 'EP_WAKE_N', '4': 'GND'}, FP['H1x04'], ref='J'),
        Comp(SWPUSH, 'RESET', {'1': 'RESET_BTN', '2': 'GND'}, FP['SWPUSH'], mpn='6 mm THT tactile'),
        Comp(SWSPDT, 'POWER', {'1': 'GND', '2': 'PWR_SW', '3': None}, FP['SWSLIDE'], mpn='C&K OS102011MS2QN1',
             note='Position A = OFF (EN pulled low through D), open = ON'),
        Comp(BAT54C, 'BAT54C', {'1': 'RC_EN', '2': 'EP_EN', '3': 'PWR_SW'}, FP['SOT23']),
        *[Comp(MH, 'M3', {'1': 'GND'}, FP['MH3']) for _ in range(6)],
        *[Comp(FID, 'FID', {}, FP['FID']) for _ in range(3)],
    ]
    return Sheet('sideband_ui', 'SMBus/WAKE headers, RESET and POWER controls, mechanical',
                 {p: 'bidirectional' for p in ('RC_SMCLK', 'RC_SMDAT', 'RC_WAKE_N', 'EP_SMCLK', 'EP_SMDAT',
                                                'EP_WAKE_N', 'RESET_BTN', 'RC_EN', 'EP_EN')}, comps)


def fmc_power():
    comps = [
        Comp(PFUSE, '1.1A hold 16V', {'1': 'VIN_AUX', '2': 'FMC_12V'}, FP['PFUSE'], mpn='Bourns MF-MSMF110/16'),
        c('FMC_12V', 'GND', '10uF 25V X7R', FP['C1206']),
        *buck('VIN_AUX', 'FMC_3V3', 'PG_C2M', 'B3V'),
        # VADJ: R_FBB = 100k/(VADJ-1) selected by jumper; no jumper -> 1.0 V (fail-safe low)
        *buck('VIN_AUX', 'FMC_VADJ', 'PG_C2M', 'BVA', l_val='4.7uH', rfbb=None),
        Comp(C2x04, 'VADJ_SEL', {'1': 'BVA_FB', '3': 'BVA_FB', '5': 'BVA_FB', '7': 'BVA_FB', '2': 'VSEL_1V2',
                                 '4': 'VSEL_1V5', '6': 'VSEL_1V8', '8': 'VSEL_2V5'}, FP['H2x04'], ref='J',
             note='Jumper 5-6 = 1.8 V default; 1-2 1.2 V, 3-4 1.5 V, 7-8 2.5 V'),
        r('VSEL_1V2', 'GND', '499k 1%'), r('VSEL_1V5', 'GND', '200k 1%'), r('VSEL_1V8', 'GND', '124k 1%'),
        r('VSEL_2V5', 'GND', '66.5k 1%'),
        r('PG_C2M', 'FMC_3V3', '10k'),
        Comp(NMOS, '2N7002', {'1': 'PG_C2M', '2': 'GND', '3': 'PGC_LED_K'}, FP['SOT23']),
        r('FMC_3V3', 'PGC_LED_A', '1k'), led('PGC_LED_A', 'PGC_LED_K'),
        r('FMC_3V3', 'FMC_3V3AUX', '0'),
        tp('FMC_12V'), tp('FMC_3V3'), tp('FMC_VADJ'),
        flag('FMC_12V'), flag('FMC_3V3'), flag('FMC_VADJ'), flag('FMC_3V3AUX'),
    ]
    return Sheet('fmc_power', 'FMC site power: 12P0V (polyfuse), 3P3V and VADJ bucks, PG_C2M',
                 {'VIN_AUX': 'input', 'FMC_12V': 'output', 'FMC_3V3': 'output', 'FMC_3V3AUX': 'output',
                  'FMC_VADJ': 'output', 'PG_C2M': 'output'}, comps)


def fmc_net(name):
    """FMC signal name -> schematic net (diff suffix last, so KiCad pairs them: HA00_P_CC -> HA00_CC_P)."""
    m = re.fullmatch(r'(.+)_([PN])_CC', name)
    return f'{m.group(1)}_CC_{m.group(2)}' if m else name


BREAKOUT_PAIRS = ([f'LA{i:02d}' for i in range(34)] + [f'HA{i:02d}' for i in range(24)]
                  + [f'HB{i:02d}' for i in range(22)] + ['CLK0_M2C', 'CLK1_M2C', 'CLK2_BIDIR', 'CLK3_BIDIR'])


def _pair_nets(base):
    names = set(FMC_HPC.values())
    cc = f'{base}_P_CC' in names
    return (fmc_net(f'{base}_P_CC' if cc else f'{base}_P'), fmc_net(f'{base}_N_CC' if cc else f'{base}_N'))


def fmc_carrier():
    sig = {'GND': 'GND', '12P0V': 'FMC_12V', '3P3V': 'FMC_3V3', 'VADJ': 'FMC_VADJ', '3P3VAUX': 'FMC_3V3AUX',
           'RES0': None}
    pm = {}
    for pin, name in FMC_HPC.items():
        if name in sig:
            pm[pin] = sig[name]
        elif name.startswith(('DP', 'GBTCLK')):
            pm[pin] = None
        else:
            pm[pin] = fmc_net(name)
    assert len(BREAKOUT_PAIRS) == 84
    comps = [Comp(FMC, 'FMC HPC carrier', pm, ref='FMC', fixed={'fmc_carrier_1': 'FMC1', 'fmc_carrier_2': 'FMC2'}, mpn='Samtec ASP-134486-01')]
    for h in range(3):
        hp = {}
        for k, base in enumerate(BREAKOUT_PAIRS[28 * h:28 * h + 28]):
            p, n = _pair_nets(base)
            hp[str(3 * k + 1)], hp[str(3 * k + 2)], hp[str(3 * k + 3)] = p, n, 'GND'
        for pin in range(85, 101):
            hp[str(pin)] = 'GND'
        comps.append(Comp(HDR2x50, f'FMC_BRK{h + 1}', hp, ref='J', mpn='Samtec FTS-150-01-L-D'))
    comps += [
        r('SCL', 'FMC_3V3', '2.2k'), r('SDA', 'FMC_3V3', '2.2k'),
        Comp(C1x04, 'FMC_I2C', {'1': 'FMC_3V3', '2': 'SCL', '3': 'SDA', '4': 'GND'}, FP['H1x04'], ref='J'),
        Comp(C2x05, 'FMC_JTAG', {'1': 'FMC_3V3', '2': 'TMS', '3': 'GND', '4': 'TCK', '5': 'GND', '6': 'TDO',
                                 '7': None, '8': 'TDI', '9': 'GND', '10': 'TRST_L'}, FP['H2x05_127'], ref='J'),
        r('TDI', 'TDO', '0', dnp=True, note='Fit to bypass the mezzanine JTAG chain'),
        r('PG_M2C', 'FMC_3V3', '10k'), r('PRSNT_M2C_L', 'FMC_3V3', '10k'),
        Comp(C2x04, 'FMC_SIDEBAND', {'1': 'PG_C2M', '2': 'PG_M2C', '3': 'PRSNT_M2C_L', '4': 'CLK_DIR',
                                     '5': 'VREF_A_M2C', '6': 'VREF_B_M2C', '7': 'VIO_B_M2C', '8': 'GND'},
             FP['H2x04_127'], ref='J'),
        Comp(NMOS, '2N7002', {'1': 'PG_M2C', '2': 'GND', '3': 'PGM_LED_K'}, FP['SOT23']),
        r('FMC_3V3', 'PGM_LED_A', '1k'), led('PGM_LED_A', 'PGM_LED_K'),
        Comp(PMOS, 'BSS84', {'1': 'PRSNT_M2C_L', '2': 'FMC_3V3', '3': 'PRS_LED'}, FP['SOT23']),
        r('PRS_LED', 'PRS_LED_A', '1k'), led('PRS_LED_A', 'GND', 'LED_BLU'),
        *[Comp(MH, 'M2.5 standoff', {'1': 'GND'}, 'revb:MountingHole_2.7mm_M2.5_FMC_Standoff') for _ in range(4)],
        *[c(rail, 'GND', '10uF', FP['C0805']) for rail in ('FMC_3V3', 'FMC_VADJ')],
        c('FMC_12V', 'GND', '100nF 50V'), c('FMC_3V3AUX', 'GND', '100nF'),
    ]
    return Sheet('fmc_carrier', 'FMC HPC carrier site with 3x 2x50 breakout headers',
                 {'FMC_12V': 'input', 'FMC_3V3': 'input', 'FMC_3V3AUX': 'input', 'FMC_VADJ': 'input',
                  'PG_C2M': 'input', 'GA0': 'input', 'GA1': 'input'}, comps)


def _fix_ga(sheet):
    for comp in sheet.comps:
        if comp.sym == FMC:
            for pin, name in FMC_HPC.items():
                if name in ('GA0', 'GA1'):
                    comp.pins[pin] = name
    return sheet


SHEETS = {s.name: s for s in (power_input(), slot_power(), clock_reset(), pcie_slot(), sideband_ui(),
                               fmc_power(), _fix_ga(fmc_carrier()))}

# ----------------------------------------------------------------------------------------------- root
# (instance name, sheet, {port: root net}); root net 'GND' ties a port to ground on the root page
INSTANCES = [
    ('power_input', 'power_input', {'VIN_SLOT': 'VIN_SLOT', 'VIN_AUX': 'VIN_AUX'}),
    ('clock_reset', 'clock_reset', {
        'VIN_AUX': 'VIN_AUX', '3V3_AON': '3V3_AON', 'REFCLK_RC_P': 'REFCLK_RC_P', 'REFCLK_RC_N': 'REFCLK_RC_N',
        'REFCLK_EP_P': 'REFCLK_EP_P', 'REFCLK_EP_N': 'REFCLK_EP_N', 'RC_3V3': 'RC_3V3', 'EP_3V3': 'EP_3V3',
        'RC_PG': 'RC_PG', 'EP_PG': 'EP_PG', 'RESET_BTN': 'RESET_BTN', 'PERST_RC_N': 'PERST_RC_N',
        'PERST_EP_N': 'PERST_EP_N'}),
    ('sideband_ui', 'sideband_ui', {p: p for p in SHEETS['sideband_ui'].ports}),
    *[(f'slot_power_{s}', 'slot_power', {'VIN_SLOT': 'VIN_SLOT', 'VIN_AUX': 'VIN_AUX', 'SLOT_12V': f'{s}_12V', 'SLOT_3V3': f'{s}_3V3',
                                         'SLOT_3V3AUX': f'{s}_3V3AUX', 'EN': f'{s}_EN', 'PG': f'{s}_PG'})
      for s in ('RC', 'EP')],
    *[(inst, 'pcie_slot', {
        'SLOT_12V': f'{s}_12V', 'SLOT_3V3': f'{s}_3V3', 'SLOT_3V3AUX': f'{s}_3V3AUX', '3V3_AON': '3V3_AON',
        'PERST_N': f'PERST_{s}_N', 'REFCLK_P': f'REFCLK_{s}_P', 'REFCLK_N': f'REFCLK_{s}_N',
        'SMCLK': f'{s}_SMCLK', 'SMDAT': f'{s}_SMDAT', 'WAKE_N': f'{s}_WAKE_N',
        **{f'TX_{pn}{n}': f'{s}2{o}_L{n}_{pn}' for n in range(16) for pn in 'PN'},
        **{f'RX_{pn}{n}': f'{o}2{s}_L{n}_{pn}' for n in range(16) for pn in 'PN'}})
      for inst, s, o in (('slot_J2_RC', 'RC', 'EP'), ('slot_J3_EP', 'EP', 'RC'))],
    *[(f'fmc_power_{i}', 'fmc_power', {'VIN_AUX': 'VIN_AUX', 'FMC_12V': f'FMC{i}_12V', 'FMC_3V3': f'FMC{i}_3V3',
                                       'FMC_3V3AUX': f'FMC{i}_3V3AUX', 'FMC_VADJ': f'FMC{i}_VADJ',
                                       'PG_C2M': f'FMC{i}_PG_C2M'}) for i in (1, 2)],
    # geographic address: site 1 = GA1 GA0 = 00, site 2 = 01
    *[(f'fmc_carrier_{i}', 'fmc_carrier', {'FMC_12V': f'FMC{i}_12V', 'FMC_3V3': f'FMC{i}_3V3',
                                           'FMC_3V3AUX': f'FMC{i}_3V3AUX', 'FMC_VADJ': f'FMC{i}_VADJ',
                                           'PG_C2M': f'FMC{i}_PG_C2M', 'GA0': 'GND' if i == 1 else 'FMC2_3V3',
                                           'GA1': 'GND'}) for i in (1, 2)],
]
