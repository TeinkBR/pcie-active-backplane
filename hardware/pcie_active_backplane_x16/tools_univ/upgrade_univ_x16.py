#!/usr/bin/env python3
"""Upgrade forked matriq_univ_pcie_x16 SKU: footprint, sch 10/20, PCB copper, identity."""
from __future__ import annotations

import re
import shutil
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHEETS = ROOT / "sheets"
FP_DIR = ROOT / "footprints" / "martriq.pretty"
STOCK_X16 = Path(
    "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/"
    "Connector_PCBEdge.pretty/BUS_PCIexpress_x16.kicad_mod"
)
PCB = ROOT / "matriq_univ_pcie_x16_4layer.kicad_pcb"

# CEM lane map: lane -> (PETp, PETn, PERp, PERn) pin numbers
LANE_PINS = {
    0: ("B14", "B15", "A16", "A17"),
    1: ("B19", "B20", "A21", "A22"),
    2: ("B23", "B24", "A25", "A26"),
    3: ("B27", "B28", "A29", "A30"),
    4: ("B33", "B34", "A35", "A36"),
    5: ("B37", "B38", "A39", "A40"),
    6: ("B41", "B42", "A43", "A44"),
    7: ("B45", "B46", "A47", "A48"),
    8: ("B50", "B51", "A52", "A53"),
    9: ("B54", "B55", "A56", "A57"),
    10: ("B58", "B59", "A60", "A61"),
    11: ("B62", "B63", "A64", "A65"),
    12: ("B66", "B67", "A68", "A69"),
    13: ("B70", "B71", "A72", "A73"),
    14: ("B74", "B75", "A76", "A77"),
    15: ("B78", "B79", "A80", "A81"),
}


def uid() -> str:
    return str(uuid.uuid4())


def make_x16_footprint() -> Path:
    text = STOCK_X16.read_text()
    text = text.replace('footprint "BUS_PCIexpress_x16"', 'footprint "AXKU15_PCIe_Edge_x16"', 1)
    text = text.replace(
        '(property "Value" "BUS_PCIexpress_x16"',
        '(property "Value" "AXKU15_PCIe_Edge_x16"',
        1,
    )
    # refresh pad uuids to avoid collisions with other copies
    def _ru(m: re.Match) -> str:
        return f'(uuid "{uid()}")'

    text = re.sub(r'\(uuid "[^"]+"\)', _ru, text)
    out = FP_DIR / "AXKU15_PCIe_Edge_x16.kicad_mod"
    out.write_text(text)
    return out


def _label_block(name: str, x: float, y: float, angle: float) -> str:
    return f"""\t(label "{name}"
\t\t(at {x:g} {y:g} {angle:g})
\t\t(effects
\t\t\t(font
\t\t\t\t(size 1.27 1.27)
\t\t\t)
\t\t\t(justify {"right" if abs(angle - 180) < 1 else "left"})
\t\t)
\t\t(uuid "{uid()}")
\t)
"""


def _text_block(text: str, x: float, y: float, size: float = 1.27) -> str:
    return f"""\t(text "{text}"
\t\t(exclude_from_sim no)
\t\t(at {x:g} {y:g} 0)
\t\t(effects
\t\t\t(font
\t\t\t\t(size {size:g} {size:g})
\t\t\t)
\t\t\t(justify left)
\t\t)
\t\t(uuid "{uid()}")
\t)
"""


def upgrade_sheet20() -> None:
    path = SHEETS / "20_pcie_interconnect.kicad_sch"
    sch = path.read_text()

    # Title / identity
    sch = sch.replace(
        '(title "20 — PCIe Gen3×8 · CEM multi-unit reading map")',
        '(title "20 — PCIe Gen3×16 · ADT-style dual CEM pin map (RC↔EP)")',
    )
    sch = re.sub(
        r'\(date "[^"]*"\)',
        '(date "2026-08-04")',
        sch,
        count=1,
    )
    if "(rev " in sch:
        sch = re.sub(r'\(rev "[^"]*"\)', '(rev "U16.1")', sch, count=1)
    else:
        sch = sch.replace(
            "(title_block\n",
            '(title_block\n\t\t(rev "U16.1")\n',
            1,
        )

    # Comments
    sch = sch.replace(
        "J2 RC edge ×8 · J3 EP CEM×16 mech / ×8 elec — stock body + MU map",
        "J2 RC edge ×16 · J3 EP CEM×16 · lanes 0–15 Tx↔Rx — ADT pin-row language (no cable J1–J6)",
    )
    sch = sch.replace(
        "Gen3×8 intent only (lanes 8–15 unused)",
        "Gen3×16 intent — lanes 0–15 wired; FireBird×8 still mates (8–15 unused by that card)",
    )
    sch = sch.replace("PCIe Gen3 ×8 INTERCONNECT", "PCIe Gen3 ×16 INTERCONNECT (Universal SKU)")

    # J2: swap x8 instance to x16 library + footprint; keep uuid
    sch = sch.replace(
        '(lib_id "Connector:Bus_PCI_Express_x8")\n\t\t(at 59.69 49.53 0)',
        '(lib_id "Connector:Bus_PCI_Express_x16")\n\t\t(at 59.69 31.75 0)',
        1,
    )
    # Only the J2 footprint property near AXKU15_EDGE
    sch = sch.replace(
        '(property "Value" "AXKU15_EDGE"',
        '(property "Value" "RC_EDGE_x16"',
        1,
    )
    sch = sch.replace(
        '(property "Footprint" "martriq:AXKU15_PCIe_Edge_x8"',
        '(property "Footprint" "martriq:AXKU15_PCIe_Edge_x16"',
        1,
    )

    # Reposition existing lane0–7 labels to x16 pin absolute coords (J2 at 59.69,31.75)
    j2x, j2y = 59.69, 31.75
    j3_m = re.search(
        r'\(lib_id "Connector:Bus_PCI_Express_x16"\n\t\t\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)',
        sch,
    )
    # After J2 swap there are two x16 instances; find J3 by Reference nearby
    j3_at = re.search(
        r'\(lib_id "Connector:Bus_PCI_Express_x16"\n\t\t\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)\n'
        r'(?:.*\n){0,30}?\t\t\(property "Reference" "J3"',
        sch,
    )
    if j3_at:
        j3x, j3y = float(j3_at.group(1)), float(j3_at.group(2))
    else:
        j3x, j3y = 174.71, 74.93

    # Relative pin Y from x16 symbol (PET left / PER right)
    rel = {}
    for lane, (petp, petn, perp, pern) in LANE_PINS.items():
        # decode from known map — PET at -15.24, PER at +15.24; Y from lane index pattern
        # Use embedded formula matching symbol: lane0 PET y=17.78, step -5.08 per lane group with gaps
        pass

    # Explicit relative Y for PET/PER from earlier extraction
    pet_y = {
        0: 17.78,
        1: 12.7,
        2: 7.62,
        3: 2.54,
        4: -2.54,
        5: -7.62,
        6: -12.7,
        7: -17.78,
        8: -22.86,
        9: -27.94,
        10: -33.02,
        11: -38.1,
        12: -43.18,
        13: -48.26,
        14: -53.34,
        15: -58.42,
    }
    # N is 2.54 below P
    def move_label(sch_text: str, name: str, x: float, y: float, angle: float) -> str:
        pat = rf'\(label "{re.escape(name)}"\n\t\t\(at [-\d.]+ [-\d.]+ [-\d.]+\)'
        repl = f'(label "{name}"\n\t\t(at {x:g} {y:g} {angle:g})'
        new_text, n = re.subn(pat, repl, sch_text, count=1)
        if n != 1:
            raise RuntimeError(f"label move failed for {name}")
        return new_text

    for lane in range(8):
        yp = j2y + pet_y[lane]
        yn = yp - 2.54
        # TX labels on J2 PET (left)
        sch = move_label(sch, f"PCIE_TX{lane}_P", j2x - 15.24, yp, 180)
        sch = move_label(sch, f"PCIE_TX{lane}_N", j2x - 15.24, yn, 180)
        # RX labels historically on right of interconnect toward J3 PET for EP→RC
        # Keep RX labels at J3 PET left side for readability (same nets)
        sch = move_label(sch, f"PCIE_RX{lane}_P", j3x - 15.24, j3y + pet_y[lane], 180)
        sch = move_label(sch, f"PCIE_RX{lane}_N", j3x - 15.24, j3y + pet_y[lane] - 2.54, 180)

    # REFCLK / PERST near J2
    sch = move_label(sch, "PCIE_REFCLK_P", j2x - 15.24, j2y + 40.64, 180)
    sch = move_label(sch, "PCIE_REFCLK_N", j2x - 15.24, j2y + 38.1, 180)
    sch = move_label(sch, "PCIE_PERST_N", j2x + 15.24, j2y + 38.1, 0)

    # Append lane 8–15 labels + ADT presentation texts before sheet_instances
    extras = []
    for lane in range(8, 16):
        yp = j2y + pet_y[lane]
        yn = yp - 2.54
        extras.append(_label_block(f"PCIE_TX{lane}_P", j2x - 15.24, yp, 180))
        extras.append(_label_block(f"PCIE_TX{lane}_N", j2x - 15.24, yn, 180))
        extras.append(_label_block(f"PCIE_RX{lane}_P", j3x - 15.24, j3y + pet_y[lane], 180))
        extras.append(_label_block(f"PCIE_RX{lane}_N", j3x - 15.24, j3y + pet_y[lane] - 2.54, 180))
        # Mirror PER labels on opposite connector for ADT density
        extras.append(_label_block(f"PCIE_TX{lane}_P", j3x + 15.24, j3y + pet_y[lane], 0))
        extras.append(_label_block(f"PCIE_TX{lane}_N", j3x + 15.24, j3y + pet_y[lane] - 2.54, 0))
        extras.append(_label_block(f"PCIE_RX{lane}_P", j2x + 15.24, yp, 0))
        extras.append(_label_block(f"PCIE_RX{lane}_N", j2x + 15.24, yn, 0))

    extras.append(
        _text_block(
            "ADT-style: full CEM A1–A82 / B1–B82 bodies · red/net labels at lane pins · NO cable headers J1–J6",
            10.16,
            10.16,
            1.5,
        )
    )
    extras.append(
        _text_block(
            "REV U16.1 | 2026-08-04 | MatriQ Universal PCIe Backplane | Gen3×16 intent | cold-mate | no CEM cert claim",
            10.16,
            14.0,
            1.27,
        )
    )
    extras.append(
        _text_block(
            "Lane banks: 0–7 (legacy FireBird path) + 8–15 (universal ×16) | Fixed roles: J2=RC silk · J3=EP silk | Tx↔Rx crossover",
            10.16,
            17.78,
            1.27,
        )
    )
    extras.append(
        _text_block(
            "Sidebands: REFCLK± A13/A14 · PERST# A11 · PRSNT/SMBus/JTAG/WAKE per CEM body (NC unless labeled) · +12V/+3.3V/+3.3Vaux power fingers",
            10.16,
            21.59,
            1.27,
        )
    )

    # Also label lanes 0-7 on PER sides for ADT density
    for lane in range(8):
        yp = j2y + pet_y[lane]
        yn = yp - 2.54
        extras.append(_label_block(f"PCIE_TX{lane}_P", j3x + 15.24, j3y + pet_y[lane], 0))
        extras.append(_label_block(f"PCIE_TX{lane}_N", j3x + 15.24, j3y + pet_y[lane] - 2.54, 0))
        extras.append(_label_block(f"PCIE_RX{lane}_P", j2x + 15.24, yp, 0))
        extras.append(_label_block(f"PCIE_RX{lane}_N", j2x + 15.24, yn, 0))

    marker = "\t(sheet_instances"
    if marker not in sch:
        marker = "\t(embedded_fonts"
    sch = sch.replace(marker, "".join(extras) + marker, 1)

    # Ensure J2 pin uuid list includes high pins — append missing pin uuid entries before instances of J2
    # Find J2 symbol block end (instances ...) and inject pin refs for 50-82
    j2_block = re.search(
        r'\(symbol\n\t\t\(lib_id "Connector:Bus_PCI_Express_x16"\n\t\t\(at 59\.69 31\.75 0\).*?\n\t\t\(instances',
        sch,
        re.S,
    )
    if j2_block:
        block = j2_block.group(0)
        existing = set(re.findall(r'\(pin "([^"]+)"', block))
        inject = []
        for side in ("A", "B"):
            for n in range(1, 83):
                p = f"{side}{n}"
                if p not in existing:
                    inject.append(f'\t\t(pin "{p}"\n\t\t\t(uuid "{uid()}")\n\t\t)\n')
        if inject:
            block2 = block.replace("\t\t(instances", "".join(inject) + "\t\t(instances", 1)
            sch = sch.replace(block, block2, 1)

    path.write_text(sch)
    print("sheet20 upgraded")


def upgrade_sheet10() -> None:
    """Add aux 12V floppy-class input with fuse + Schottky OR + load-switch annotation."""
    path = SHEETS / "10_power_entry.kicad_sch"
    sch = path.read_text()
    sch = sch.replace(
        '(title "10 — POWER INPUT & SLOT POWER")',
        '(title "10 — POWER INPUT & SLOT POWER · dual-feed 12V (brick + aux)")',
    )
    if "U16.1" not in sch:
        sch = re.sub(r'\(rev "[^"]*"\)', '(rev "U16.1")', sch, count=1) if "(rev " in sch else sch.replace(
            "(title_block\n", '(title_block\n\t\t(rev "U16.1")\n', 1
        )

    # Embed minimal Conn_01x04 + reuse existing Fuse/D_Schottky/TPS22810 from lib if present
    # Add instance symbols + labels as adjunct block (global labels into VIN_12V via OR diode)
    if 'Reference" "J4"' in sch:
        print("sheet10 already has J4")
        path.write_text(sch)
        return

    # Ensure Connector:Conn_01x04_Pin is available — use sch_add via later MCP if missing;
    # here inject a compact power-entry annotation + hierarchical labels using wires to VIN_12V
    # by placing components that mirror existing lib_ids already in file.
    if '(symbol "Connector:Conn_01x04_Pin"' not in sch:
        # Pull symbol from KiCad lib
        lib = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/Connector.kicad_sym").read_text()
        m = re.search(r'\(symbol "Conn_01x04_Pin"[\s\S]*?\n\t\)\n(?=\t\(symbol |\Z)', lib)
        if not m:
            raise RuntimeError("Conn_01x04_Pin not found")
        sym = m.group(0)
        # nest into lib_symbols as Connector:Conn_01x04_Pin
        sym = sym.replace('(symbol "Conn_01x04_Pin"', '(symbol "Connector:Conn_01x04_Pin"', 1)
        sym = "\t\t" + sym.replace("\n", "\n\t\t").rstrip() + "\n"
        sch = sch.replace("\t(lib_symbols\n", "\t(lib_symbols\n" + sym, 1)

    block = f"""\t(symbol
\t\t(lib_id "Connector:Conn_01x04_Pin")
\t\t(at 25.4 140.97 0)
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(dnp no)
\t\t(uuid "{uid()}")
\t\t(property "Reference" "J4"
\t\t\t(at 25.4 127.0 0)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Value" "AUX_12V_FLOPPY"
\t\t\t(at 25.4 129.54 0)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Footprint" "Connector_Molex:Molex_KK-254_AE-6410-04A_1x04_P2.54mm_Vertical"
\t\t\t(at 25.4 140.97 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(pin "1" (uuid "{uid()}"))
\t\t(pin "2" (uuid "{uid()}"))
\t\t(pin "3" (uuid "{uid()}"))
\t\t(pin "4" (uuid "{uid()}"))
\t\t(instances
\t\t\t(project ""
\t\t\t\t(path "/"
\t\t\t\t\t(reference "J4")
\t\t\t\t\t(unit 1)
\t\t\t\t)
\t\t\t)
\t\t)
\t)
\t(symbol
\t\t(lib_id "Device:Fuse")
\t\t(at 48.26 135.89 0)
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(dnp no)
\t\t(uuid "{uid()}")
\t\t(property "Reference" "F2"
\t\t\t(at 48.26 129.54 0)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Value" "10A_AUX"
\t\t\t(at 48.26 132.08 0)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Footprint" "Fuse:Fuse_1206_3216Metric"
\t\t\t(at 48.26 135.89 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(pin "1" (uuid "{uid()}"))
\t\t(pin "2" (uuid "{uid()}"))
\t\t(instances
\t\t\t(project ""
\t\t\t\t(path "/"
\t\t\t\t\t(reference "F2")
\t\t\t\t\t(unit 1)
\t\t\t\t)
\t\t\t)
\t\t)
\t)
\t(symbol
\t\t(lib_id "Device:D_Schottky")
\t\t(at 71.12 135.89 0)
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(dnp no)
\t\t(uuid "{uid()}")
\t\t(property "Reference" "D3"
\t\t\t(at 71.12 129.54 0)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Value" "OR_AUX_SS34"
\t\t\t(at 71.12 132.08 0)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Footprint" "Diode_SMD:D_SMC"
\t\t\t(at 71.12 135.89 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(pin "1" (uuid "{uid()}"))
\t\t(pin "2" (uuid "{uid()}"))
\t\t(instances
\t\t\t(project ""
\t\t\t\t(path "/"
\t\t\t\t\t(reference "D3")
\t\t\t\t\t(unit 1)
\t\t\t\t)
\t\t\t)
\t\t)
\t)
\t(symbol
\t\t(lib_id "Power_Management:TPS22810DBV")
\t\t(at 99.06 135.89 0)
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(dnp no)
\t\t(uuid "{uid()}")
\t\t(property "Reference" "U6"
\t\t\t(at 99.06 124.46 0)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Value" "TPS22810_AUX"
\t\t\t(at 99.06 127.0 0)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Footprint" "Package_TO_SOT_SMD:SOT-23-6"
\t\t\t(at 99.06 135.89 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(instances
\t\t\t(project ""
\t\t\t\t(path "/"
\t\t\t\t\t(reference "U6")
\t\t\t\t\t(unit 1)
\t\t\t\t)
\t\t\t)
\t\t)
\t)
\t(label "VIN_AUX_12V"
\t\t(at 38.1 135.89 0)
\t\t(effects (font (size 1.27 1.27)) (justify left))
\t\t(uuid "{uid()}")
\t)
\t(label "VIN_12V"
\t\t(at 116.84 135.89 0)
\t\t(effects (font (size 1.27 1.27)) (justify left))
\t\t(uuid "{uid()}")
\t)
\t(label "GND"
\t\t(at 25.4 148.59 0)
\t\t(effects (font (size 1.27 1.27)) (justify left))
\t\t(uuid "{uid()}")
\t)
\t(wire (pts (xy 30.48 135.89) (xy 43.18 135.89)) (stroke (width 0) (type default)) (uuid "{uid()}"))
\t(wire (pts (xy 53.34 135.89) (xy 66.04 135.89)) (stroke (width 0) (type default)) (uuid "{uid()}"))
\t(wire (pts (xy 76.2 135.89) (xy 88.9 135.89)) (stroke (width 0) (type default)) (uuid "{uid()}"))
\t(wire (pts (xy 109.22 135.89) (xy 116.84 135.89)) (stroke (width 0) (type default)) (uuid "{uid()}"))
{_text_block("AUX 12V dual-feed (ADT CN2-class): J4 floppy 2.54×4 → F2 → D3 Schottky OR → U6 TPS22810 isolate → VIN_12V. Do NOT parallel host ATX without FET.", 10.16, 116.84, 1.27)}
{_text_block("Primary remains J1 brick Mode B. Local 3.3 V still from U4/U5 bucks (not ATX 3.3 feed-through).", 10.16, 120.65, 1.27)}
{_text_block("J4 pin map: 1=+12V · 2=GND · 3=GND · 4=3.3Vaux NC/measure-first (UK-05).", 10.16, 124.46, 1.27)}
"""
    marker = "\t(sheet_instances"
    if marker not in sch:
        marker = "\t(embedded_fonts"
    sch = sch.replace(marker, block + marker, 1)
    path.write_text(sch)
    print("sheet10 upgraded")


def upgrade_root_and_pro() -> None:
    for name in [
        "00_hierarchical_root.kicad_sch",
        "00_top_block.kicad_sch",
        "25_refclk_hcsl.kicad_sch",
        "30_debug_testpoints.kicad_sch",
    ]:
        p = SHEETS / name
        if not p.exists():
            continue
        t = p.read_text()
        t2 = t.replace("Gen3×8", "Gen3×16").replace("Gen3 x8", "Gen3 x16")
        t2 = t2.replace("FireBird backplane", "Universal PCIe Backplane")
        if t2 != t:
            p.write_text(t2)
    for pro in [
        ROOT / "matriq_univ_pcie_x16_4layer.kicad_pro",
        ROOT / "matriq_univ_pcie_x16.kicad_pro",
    ]:
        if not pro.exists():
            continue
        t = pro.read_text()
        t = t.replace("axku15_firebird_backplane_4layer", "matriq_univ_pcie_x16_4layer")
        t = t.replace("axku15_firebird_backplane", "matriq_univ_pcie_x16")
        # add netclass patterns for lanes 8-15 if 0-7 exist
        if "PCIE_TX7" in t and "PCIE_TX8" not in t:
            t = t.replace("PCIE_TX7*", "PCIE_TX7*\\nPCIE_TX8*\\nPCIE_TX9*\\nPCIE_TX1*")
            # safer: append nets in net_settings if present
        pro.write_text(t)
    readme = ROOT / "README_UNIV_X16.md"
    readme.write_text(
        """# MatriQ Universal PCIe Backplane (×16 SKU)

Fork of FireBird×8 commercial_completion. Legacy fab pin `ed41676f…` untouched.

- Gen3×16 intent, lanes 0–15, fixed RC(J2)/EP(J3) Tx↔Rx
- Mode B brick + isolated aux 12 V (J4)
- ADT schematic language on sheet 20 (not cable riser)
- No CEM certification / measured SI claims in this package
"""
    )
    print("identity updated")


def upgrade_pcb() -> None:
    import pcbnew

    board = pcbnew.LoadBoard(str(PCB))
    # Replace J2 footprint
    j2 = next(fp for fp in board.GetFootprints() if fp.GetReference() == "J2")
    io = pcbnew.PCB_IO_MGR.PluginFind(pcbnew.PCB_IO_MGR.KICAD_SEXP)
    fp_path = str(FP_DIR / "AXKU15_PCIe_Edge_x16.kicad_mod")
    newfp = io.FootprintLoad(str(FP_DIR), "AXKU15_PCIe_Edge_x16")
    if newfp is None:
        # FootprintLoad library path variant
        newfp = pcbnew.FootprintLoad(str(FP_DIR), "AXKU15_PCIe_Edge_x16")
    if newfp is None:
        raise RuntimeError("failed to load AXKU15_PCIe_Edge_x16")

    pos = j2.GetPosition()
    orient = j2.GetOrientation()
    ref = j2.GetReference()
    # Preserve nets on common pads
    old_nets = {p.GetNumber(): p.GetNetname() for p in j2.Pads()}
    board.Remove(j2)
    newfp.SetReference(ref)
    newfp.SetValue("RC_EDGE_x16")
    newfp.SetPosition(pos)
    newfp.SetOrientation(orient)
    board.Add(newfp)

    # Ensure nets exist
    def ensure_net(name: str):
        ni = board.FindNet(name)
        if ni is None or ni.GetNetCode() <= 0:
            # KiCad 9 API
            ni = pcbnew.NETINFO_ITEM(board, name)
            board.Add(ni)
        return board.FindNet(name)

    gnd = ensure_net("GND")
    for lane in range(16):
        ensure_net(f"PCIE_TX{lane}_P")
        ensure_net(f"PCIE_TX{lane}_N")
        ensure_net(f"PCIE_RX{lane}_P")
        ensure_net(f"PCIE_RX{lane}_N")

    j2 = next(fp for fp in board.GetFootprints() if fp.GetReference() == "J2")
    j3 = next(fp for fp in board.GetFootprints() if fp.GetReference() == "J3")

    # Assign nets: Tx↔Rx crossover
    for lane, (petp, petn, perp, pern) in LANE_PINS.items():
        txp, txn = f"PCIE_TX{lane}_P", f"PCIE_TX{lane}_N"
        rxp, rxn = f"PCIE_RX{lane}_P", f"PCIE_RX{lane}_N"
        mapping = [
            (j2, petp, txp),
            (j2, petn, txn),
            (j2, perp, rxp),
            (j2, pern, rxn),
            (j3, perp, txp),
            (j3, pern, txn),
            (j3, petp, rxp),
            (j3, petn, rxn),
        ]
        for fp, padnum, netname in mapping:
            pad = fp.FindPadByNumber(padnum)
            if pad is None:
                print("missing pad", fp.GetReference(), padnum)
                continue
            pad.SetNet(ensure_net(netname))

    # GND remaining power-return fingers on new J2 pads if unnamed
    for pad in j2.Pads():
        if not pad.GetNetname():
            # leave power pads for later; GND-named pattern: many CEM GND
            n = pad.GetNumber()
            # Heuristic: odd spacer pads often GND on CEM — assign from J3 twin
            j3pad = j3.FindPadByNumber(n)
            if j3pad and j3pad.GetNetname() == "GND":
                pad.SetNet(gnd)
            elif j3pad and j3pad.GetNetname():
                pad.SetNet(ensure_net(j3pad.GetNetname()))

    # Restore any old nets that weren't in lane map
    for pad in j2.Pads():
        n = pad.GetNumber()
        if (not pad.GetNetname()) and n in old_nets and old_nets[n]:
            pad.SetNet(ensure_net(old_nets[n]))

    # Route lanes 8-15 by cloning TX0/RX0 topology with pad Y
    def clone_pair(template_net: str, new_net: str, y_start_pad, y_end_pad, start_fp_x, end_fp_x):
        """Clone track/via skeleton from template_net, remapping Y and net."""
        tmpl = []
        for t in board.GetTracks():
            if t.GetNetname() == template_net:
                tmpl.append(t)
        if not tmpl:
            print("no template", template_net)
            return 0
        # Compute Y remap: template uses two Y values typically (B and A finger)
        ys = set()
        for t in tmpl:
            if t.GetClass() == "PCB_VIA":
                ys.add(t.GetPosition().y)
            else:
                ys.add(t.GetStart().y)
                ys.add(t.GetEnd().y)
        ys = sorted(ys)
        if len(ys) < 1:
            return 0
        # Map min(ys)->y_start_pad, max(ys)->y_end_pad (or single)
        y0, y1 = ys[0], ys[-1]

        def map_y(y):
            if y1 == y0:
                return y_start_pad
            # linear map
            tnorm = (y - y0) / (y1 - y0)
            return int(round(y_start_pad + tnorm * (y_end_pad - y_start_pad)))

        netitem = ensure_net(new_net)
        added = 0
        for t in tmpl:
            if t.GetClass() == "PCB_VIA":
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(t.GetPosition().x, map_y(t.GetPosition().y)))
                v.SetWidth(t.GetWidthVia(pcbnew.F_Cu) if hasattr(t, "GetWidthVia") else 600000)
                try:
                    v.SetWidth(600000)
                except Exception:
                    pass
                v.SetDrill(300000)
                v.SetNet(netitem)
                try:
                    v.SetLayerPair(pcbnew.F_Cu, pcbnew.In1_Cu)
                except Exception:
                    v.SetLayerPair(0, 2)
                board.Add(v)
                added += 1
            else:
                tr = pcbnew.PCB_TRACK(board)
                tr.SetStart(pcbnew.VECTOR2I(t.GetStart().x, map_y(t.GetStart().y)))
                tr.SetEnd(pcbnew.VECTOR2I(t.GetEnd().x, map_y(t.GetEnd().y)))
                tr.SetWidth(t.GetWidth())
                tr.SetLayer(t.GetLayer())
                tr.SetNet(netitem)
                board.Add(tr)
                added += 1
        return added

    # Simpler direct route for lanes 8-15 using measured pattern constants
    F_CU = pcbnew.F_Cu
    IN1 = pcbnew.In1_Cu
    VIA_X = 27800000
    JOG_X = 28300000
    MID_X = 32200000

    def add_via(x, y, net):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(x, y))
        v.SetDrill(300000)
        try:
            v.SetWidth(600000)
        except TypeError:
            pass
        v.SetNet(net)
        v.SetLayerPair(F_CU, IN1)
        board.Add(v)

    def add_trk(x1, y1, x2, y2, layer, net, w=200000):
        tr = pcbnew.PCB_TRACK(board)
        tr.SetStart(pcbnew.VECTOR2I(int(x1), int(y1)))
        tr.SetEnd(pcbnew.VECTOR2I(int(x2), int(y2)))
        tr.SetWidth(w)
        tr.SetLayer(layer)
        tr.SetNet(net)
        board.Add(tr)

    routed = 0
    for lane in range(8, 16):
        petp, petn, perp, pern = LANE_PINS[lane]
        for p_pin, n_pin, net_p, net_n, kind in [
            (petp, petn, f"PCIE_TX{lane}_P", f"PCIE_TX{lane}_N", "TX"),
            (petp, petn, f"PCIE_RX{lane}_P", f"PCIE_RX{lane}_N", "RX"),
        ]:
            pass
        # TX: J2 PET -> J3 PER
        for diff, j2pad, j3pad, netname in [
            ("P", petp, perp, f"PCIE_TX{lane}_P"),
            ("N", petn, pern, f"PCIE_TX{lane}_N"),
        ]:
            p2 = j2.FindPadByNumber(j2pad)
            p3 = j3.FindPadByNumber(j3pad)
            if not p2 or not p3:
                continue
            yb, ya = p2.GetPosition().y, p3.GetPosition().y
            x2, x3 = p2.GetPosition().x, p3.GetPosition().x
            net = ensure_net(netname)
            add_trk(x2, yb, VIA_X, yb, F_CU, net)
            add_via(VIA_X, yb, net)
            add_trk(VIA_X, yb, JOG_X, yb, IN1, net)
            add_trk(JOG_X, yb, JOG_X, ya, IN1, net)
            add_trk(JOG_X, ya, MID_X, ya, IN1, net)
            add_trk(MID_X, ya, x3, ya, IN1, net)
            routed += 1
        # RX: J3 PET -> J2 PER
        for diff, j3pad, j2pad, netname in [
            ("P", petp, perp, f"PCIE_RX{lane}_P"),
            ("N", petn, pern, f"PCIE_RX{lane}_N"),
        ]:
            p3 = j3.FindPadByNumber(j3pad)
            p2 = j2.FindPadByNumber(j2pad)
            if not p2 or not p3:
                continue
            yb, ya = p3.GetPosition().y, p2.GetPosition().y
            x3, x2 = p3.GetPosition().x, p2.GetPosition().x
            net = ensure_net(netname)
            add_trk(x3, yb, MID_X, yb, F_CU, net)
            add_trk(MID_X, yb, JOG_X + 2000000, yb, F_CU, net)
            add_trk(JOG_X + 2000000, yb, JOG_X + 2000000, ya, F_CU, net)
            add_trk(JOG_X + 2000000, ya, VIA_X, ya, F_CU, net)
            add_via(VIA_X, ya, net)
            add_trk(VIA_X, ya, x2, ya, IN1, net)
            routed += 1

    # Place aux connector J4 near J1 if absent
    refs = {fp.GetReference() for fp in board.GetFootprints()}
    if "J4" not in refs:
        j1 = next(fp for fp in board.GetFootprints() if fp.GetReference() == "J1")
        aux = pcbnew.FootprintLoad(
            str(
                Path(
                    "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/Connector_Molex.pretty"
                )
            ),
            "Molex_KK-254_AE-6410-04A_1x04_P2.54mm_Vertical",
        )
        if aux:
            aux.SetReference("J4")
            aux.SetValue("AUX_12V_FLOPPY")
            aux.SetPosition(
                pcbnew.VECTOR2I(j1.GetPosition().x + 8000000, j1.GetPosition().y + 8000000)
            )
            # nets on pins
            # pin1 +12 -> VIN_AUX via future; connect pin1 to new net, OR later
            board.Add(aux)
            j4 = next(fp for fp in board.GetFootprints() if fp.GetReference() == "J4")
            ensure_net("VIN_AUX_12V")
            p1 = j4.FindPadByNumber("1")
            if p1:
                p1.SetNet(ensure_net("VIN_AUX_12V"))
            for pn in ("2", "3"):
                p = j4.FindPadByNumber(pn)
                if p:
                    p.SetNet(gnd)
            print("placed J4 aux")
        else:
            print("WARN: could not load Molex KK footprint for J4")

    # Silk identity
    for dr in board.GetDrawings():
        if dr.GetClass() == "PCB_TEXT":
            s = dr.GetText()
            if "Gen3" in s or "×8" in s or "x8" in s:
                dr.SetText(s.replace("×8", "×16").replace("x8", "x16").replace("Gen3×8", "Gen3×16"))

    pcbnew.Refresh() if hasattr(pcbnew, "Refresh") else None
    board.Save(str(PCB))
    print(f"pcb upgraded; routed diff pairs segments count≈{routed}")


def main():
    fp = make_x16_footprint()
    print("footprint", fp)
    upgrade_sheet20()
    upgrade_sheet10()
    upgrade_root_and_pro()
    upgrade_pcb()
    print("DONE")


if __name__ == "__main__":
    main()
