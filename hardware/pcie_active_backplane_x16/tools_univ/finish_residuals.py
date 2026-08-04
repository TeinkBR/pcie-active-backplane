#!/usr/bin/env python3
"""Finish univ x16 residuals: lanes 8-15 copper, aux 12V PCB, sheet ERC hygiene."""
from __future__ import annotations

import re
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PCB = ROOT / "pcie_active_backplane_x16_4layer.kicad_pcb"
SHEET20 = ROOT / "sheets" / "20_pcie_interconnect.kicad_sch"
SHEET10 = ROOT / "sheets" / "10_power_entry.kicad_sch"
ROOT_SCH = ROOT / "sheets" / "00_hierarchical_root.kicad_sch"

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

# Relative Y of PETp from x16 symbol origin (KiCad Connector:Bus_PCI_Express_x16)
PET_Y = {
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


def uid() -> str:
    return str(uuid.uuid4())


def mm(x: float) -> int:
    return int(round(x * 1_000_000))


def finish_pcb() -> None:
    import pcbnew

    def load():
        return pcbnew.LoadBoard(str(PCB))

    def ensure_net(board, name: str):
        ni = board.FindNet(name)
        if ni is None or ni.GetNetCode() <= 0:
            board.Add(pcbnew.NETINFO_ITEM(board, name))
            ni = board.FindNet(name)
        return ni

    def track_at(tracks, i):
        t = tracks[i]
        if hasattr(t, "GetNetname"):
            return t
        via = pcbnew.Cast_to_PCB_VIA(t)
        if via is not None:
            return via
        return pcbnew.Cast_to_PCB_TRACK(t)

    # Phase A: strip lane 8–15 copper only (no other Remove — keeps SWIG containers healthy)
    board = load()
    kill = {f"PCIE_{k}{l}_{pn}" for l in range(8, 16) for k in ("TX", "RX") for pn in ("P", "N")}
    to_remove = []
    tracks = board.Tracks()
    for i in range(tracks.size()):
        t = track_at(tracks, i)
        if t is not None and t.GetNetname() in kill:
            to_remove.append(t)
    for t in to_remove:
        board.Remove(t)
    board.Save(str(PCB))
    print(f"stripped lane8-15 copper items: {len(to_remove)}")

    # Phase B: J4 dedupe / park + residual text (reload)
    board = load()
    fps0 = list(board.GetFootprints())
    j4s = [fp for fp in fps0 if fp.GetReference() == "J4"]
    if len(j4s) > 1:
        j4s_sorted = sorted(
            j4s, key=lambda f: (0 if "Molex" in f.GetFPIDAsString() else 1, f.GetPosition().y)
        )
        j4 = j4s_sorted[0]
        for fp in j4s_sorted[1:]:
            board.Remove(fp)
    else:
        j4 = j4s[0] if j4s else None

    if j4 is not None:
        j4.SetPosition(pcbnew.VECTOR2I(mm(-4.0), mm(8.0)))
        j4.SetReference("J4")
        j4.SetValue("AUX_12V_FLOPPY")
        for p in j4.Pads():
            n = p.GetNumber()
            if n == "1":
                p.SetNet(ensure_net(board, "VIN_12V_AUX"))
            elif n in ("2", "3"):
                p.SetNet(ensure_net(board, "GND"))
            else:
                try:
                    p.SetNetCode(0)
                except Exception:
                    pass

    for d in list(board.GetDrawings()):
        if d.GetClass() == "PCB_TEXT" and "ROUTING RESIDUAL" in d.GetText():
            board.Remove(d)
    board.Save(str(PCB))
    print("J4 parked / residual text cleared")

    # Phase C: route + aux (reload)
    board = load()

    def net(name: str):
        return ensure_net(board, name)

    fps0 = list(board.GetFootprints())
    j2 = next(fp for fp in fps0 if fp.GetReference() == "J2")
    j3 = next(fp for fp in fps0 if fp.GetReference() == "J3")
    j4 = next((fp for fp in fps0 if fp.GetReference() == "J4"), None)

    # Re-assert pad nets Tx↔Rx
    for lane, (petp, petn, perp, pern) in LANE_PINS.items():
        mapping = [
            (j2, petp, f"PCIE_TX{lane}_P"),
            (j2, petn, f"PCIE_TX{lane}_N"),
            (j2, perp, f"PCIE_RX{lane}_P"),
            (j2, pern, f"PCIE_RX{lane}_N"),
            (j3, perp, f"PCIE_TX{lane}_P"),
            (j3, pern, f"PCIE_TX{lane}_N"),
            (j3, petp, f"PCIE_RX{lane}_P"),
            (j3, petn, f"PCIE_RX{lane}_N"),
        ]
        for fp, padnum, netname in mapping:
            pad = fp.FindPadByNumber(padnum)
            if pad:
                pad.SetNet(net(netname))

    W = 200_000  # 0.2 mm
    VIA_DRILL = 300_000
    VIA_SIZE = 600_000
    # Separated via columns so P/N vertical jogs never cross
    VIA_XP = 27.6
    VIA_XN = 28.8

    def add_track(x1, y1, x2, y2, layer, netname):
        tr = pcbnew.PCB_TRACK(board)
        tr.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1)))
        tr.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
        tr.SetWidth(W)
        tr.SetLayer(layer)
        tr.SetNet(net(netname))
        board.Add(tr)

    def add_via(x, y, netname):
        via = pcbnew.PCB_VIA(board)
        via.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        via.SetDrill(VIA_DRILL)
        try:
            via.SetWidth(VIA_SIZE)
        except TypeError:
            via.SetFrontWidth(VIA_SIZE)
        via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        via.SetNet(net(netname))
        board.Add(via)

    def route_tx(lane: int):
        """J2 PET -> J3 PER on F stub + B vertical-first (non-crossing)."""
        petp, petn, perp, pern = LANE_PINS[lane]
        j2p = j2.FindPadByNumber(petp).GetPosition()
        j2n = j2.FindPadByNumber(petn).GetPosition()
        j3p = j3.FindPadByNumber(perp).GetPosition()
        j3n = j3.FindPadByNumber(pern).GetPosition()
        yp, yn = j2p.y / 1e6, j2n.y / 1e6
        ydp, ydn = j3p.y / 1e6, j3n.y / 1e6
        x2, x3 = j2p.x / 1e6, j3p.x / 1e6
        # P
        np_, nn = f"PCIE_TX{lane}_P", f"PCIE_TX{lane}_N"
        add_track(x2, yp, VIA_XP, yp, pcbnew.F_Cu, np_)
        add_via(VIA_XP, yp, np_)
        add_track(VIA_XP, yp, VIA_XP, ydp, pcbnew.B_Cu, np_)
        add_track(VIA_XP, ydp, x3, ydp, pcbnew.B_Cu, np_)
        # N
        add_track(x2, yn, VIA_XN, yn, pcbnew.F_Cu, nn)
        add_via(VIA_XN, yn, nn)
        add_track(VIA_XN, yn, VIA_XN, ydn, pcbnew.B_Cu, nn)
        add_track(VIA_XN, ydn, x3, ydn, pcbnew.B_Cu, nn)

    def route_rx(lane: int):
        """J2 PER -> J3 PET on B stub + F vertical-first (non-crossing)."""
        petp, petn, perp, pern = LANE_PINS[lane]
        j2p = j2.FindPadByNumber(perp).GetPosition()
        j2n = j2.FindPadByNumber(pern).GetPosition()
        j3p = j3.FindPadByNumber(petp).GetPosition()
        j3n = j3.FindPadByNumber(petn).GetPosition()
        ysp, ysn = j2p.y / 1e6, j2n.y / 1e6
        ydp, ydn = j3p.y / 1e6, j3n.y / 1e6
        x2, x3 = j2p.x / 1e6, j3p.x / 1e6
        np_, nn = f"PCIE_RX{lane}_P", f"PCIE_RX{lane}_N"
        # P
        add_track(x2, ysp, VIA_XP, ysp, pcbnew.B_Cu, np_)
        add_via(VIA_XP, ysp, np_)
        add_track(VIA_XP, ysp, VIA_XP, ydp, pcbnew.F_Cu, np_)
        add_track(VIA_XP, ydp, x3, ydp, pcbnew.F_Cu, np_)
        # N
        add_track(x2, ysn, VIA_XN, ysn, pcbnew.B_Cu, nn)
        add_via(VIA_XN, ysn, nn)
        add_track(VIA_XN, ysn, VIA_XN, ydn, pcbnew.F_Cu, nn)
        add_track(VIA_XN, ydn, x3, ydn, pcbnew.F_Cu, nn)

    for lane in range(8, 16):
        route_tx(lane)
        route_rx(lane)
    print("routed lanes 8-15 non-crossing")

    # --- place F2 / D3 / U6 if missing ---
    refs = {fp.GetReference(): fp for fp in list(board.GetFootprints())}
    refs["J2"] = j2
    refs["J3"] = j3
    if j4 is not None:
        refs["J4"] = j4
    fp_roots = [
        Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"),
        ROOT / "footprints",
    ]

    def load_fp(lib_nickname: str, fp_name: str):
        # Try Plugin footprint load from pretty dirs
        for root in fp_roots:
            pretty = None
            if lib_nickname == "Fuse":
                pretty = root / "Fuse.pretty"
            elif lib_nickname == "Diode_SMD":
                pretty = root / "Diode_SMD.pretty"
            elif lib_nickname == "Package_TO_SOT_SMD":
                pretty = root / "Package_TO_SOT_SMD.pretty"
            elif lib_nickname == "martriq":
                pretty = ROOT / "footprints" / "martriq.pretty"
            if pretty and pretty.exists():
                fp = pcbnew.FootprintLoad(str(pretty), fp_name)
                if fp:
                    return fp
        return None

    def place(ref, lib, name, x, y, value):
        if ref in refs:
            return refs[ref]
        fp = load_fp(lib, name)
        if fp is None:
            print("WARN cannot load", lib, name)
            return None
        fp.SetReference(ref)
        fp.SetValue(value)
        fp.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        board.Add(fp)
        refs[ref] = fp
        return fp

    f2 = place("F2", "Fuse", "Fuse_1206_3216Metric", 2.0, 8.0, "10A_AUX")
    d3 = place("D3", "Diode_SMD", "D_SOD-123", 8.0, 8.0, "OR_AUX_SS34")
    u6 = place("U6", "Package_TO_SOT_SMD", "SOT-23-6", 14.0, 8.0, "TPS22810_AUX")

    # Net assign + copper: J4.1 -> F2.1 -> F2.2 -> D3.2(anode) -> D3.1(cathode) -> U6.1 -> U6.6 -> VIN_12V
    # Also U6.2 GND, U6.3 EN tied to VIN via short (enable)
    if j4 and f2 and d3 and u6:
        net("VIN_12V_AUX")
        net("AUX_F2_OUT")
        net("AUX_OR_OUT")
        net("VIN_12V")
        net("GND")

        j4.FindPadByNumber("1").SetNet(net("VIN_12V_AUX"))
        f2.FindPadByNumber("1").SetNet(net("VIN_12V_AUX"))
        f2.FindPadByNumber("2").SetNet(net("AUX_F2_OUT"))
        # D1 convention: pad1=cathode(VIN), pad2=anode(RAW)
        d3.FindPadByNumber("2").SetNet(net("AUX_F2_OUT"))
        d3.FindPadByNumber("1").SetNet(net("AUX_OR_OUT"))
        u6.FindPadByNumber("1").SetNet(net("AUX_OR_OUT"))
        u6.FindPadByNumber("6").SetNet(net("VIN_12V"))
        u6.FindPadByNumber("2").SetNet(net("GND"))
        u6.FindPadByNumber("3").SetNet(net("AUX_OR_OUT"))  # EN tied high to VIN_aux_or

        def pad_xy(fp, num):
            p = fp.FindPadByNumber(num)
            return p.GetPosition().x / 1e6, p.GetPosition().y / 1e6

        # Wide power traces 0.5mm
        def add_pwr(x1, y1, x2, y2, netname):
            tr = pcbnew.PCB_TRACK(board)
            tr.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1)))
            tr.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
            tr.SetWidth(500_000)
            tr.SetLayer(pcbnew.F_Cu)
            tr.SetNet(net(netname))
            board.Add(tr)

        # Clear any prior VIN_12V track that crossed VIN_RAW near aux zone if we add careful stubs
        x, y = pad_xy(j4, "1")
        x2, y2 = pad_xy(f2, "1")
        add_pwr(x, y, x, y2, "VIN_12V_AUX")
        add_pwr(x, y2, x2, y2, "VIN_12V_AUX")
        x1, y1 = pad_xy(f2, "2")
        x2, y2 = pad_xy(d3, "2")
        add_pwr(x1, y1, x2, y2, "AUX_F2_OUT")
        x1, y1 = pad_xy(d3, "1")
        x2, y2 = pad_xy(u6, "1")
        add_pwr(x1, y1, x2, y2, "AUX_OR_OUT")
        # EN
        x1, y1 = pad_xy(u6, "1")
        x3, y3 = pad_xy(u6, "3")
        add_pwr(x1, y1, x3, y3, "AUX_OR_OUT")
        # VOUT to VIN_12V bus — stub toward F1/D1 VIN node at ~(11.5,12)
        x6, y6 = pad_xy(u6, "6")
        add_pwr(x6, y6, x6, 12.0, "VIN_12V")
        add_pwr(x6, 12.0, 11.5, 12.0, "VIN_12V")
        # GND
        xg, yg = pad_xy(u6, "2")
        xj, yj = pad_xy(j4, "2")
        add_pwr(xg, yg, xg, yj, "GND")
        add_pwr(xg, yj, xj, yj, "GND")
        print("aux 12V copper placed")
    else:
        print("WARN aux placement incomplete", bool(j4), bool(f2), bool(d3), bool(u6))

    board.Save(str(PCB))
    print("PCB saved", PCB)


def _strip_labels(sch: str, prefixes: list[str]) -> str:
    # Remove full label blocks for given name prefixes
    pat = re.compile(
        r"\t\(label \"(?:"
        + "|".join(re.escape(p) for p in prefixes)
        + r")[^\"]*\"\n"
        r"\t\t\(at [^\n]+\n"
        r"(?:\t\t\(effects\n(?:\t.*\n)*?\t\t\)\n)?"
        r"\t\t\(uuid \"[^\"]+\"\)\n"
        r"\t\)\n",
        re.M,
    )
    return pat.sub("", sch)


def _label(name: str, x: float, y: float, angle: float = 0) -> str:
    just = "right" if abs(angle - 180) < 1 else "left"
    return (
        f'\t(label "{name}"\n'
        f"\t\t(at {x:g} {y:g} {angle:g})\n"
        f"\t\t(effects\n"
        f"\t\t\t(font\n"
        f"\t\t\t\t(size 1.27 1.27)\n"
        f"\t\t\t)\n"
        f"\t\t\t(justify {just})\n"
        f"\t\t)\n"
        f'\t\t(uuid "{uid()}")\n'
        f"\t)\n"
    )


def _wire(x1, y1, x2, y2) -> str:
    return (
        f"\t(wire\n"
        f"\t\t(pts\n"
        f"\t\t\t(xy {x1:g} {y1:g}) (xy {x2:g} {y2:g})\n"
        f"\t\t)\n"
        f"\t\t(stroke\n"
        f"\t\t\t(width 0)\n"
        f"\t\t\t(type default)\n"
        f"\t\t)\n"
        f'\t\t(uuid "{uid()}")\n'
        f"\t)\n"
    )


def _nc(x, y) -> str:
    return (
        f"\t(no_connect\n"
        f"\t\t(at {x:g} {y:g})\n"
        f'\t\t(uuid "{uid()}")\n'
        f"\t)\n"
    )


def finish_sheet20() -> None:
    sch = SHEET20.read_text()
    # Strip ALL PCIE_TX/RX labels (including catastrophic dups)
    sch = _strip_labels(sch, ["PCIE_TX", "PCIE_RX"])
    # Also strip existing no_connects we may re-add (none today)

    # Find J2 / J3 origins
    j2m = re.search(
        r'\(lib_id "Connector:Bus_PCI_Express_x16"\n\t\t\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)\n'
        r"(?:.*\n){0,40}?\t\t\(property \"Reference\" \"J2\"",
        sch,
    )
    if not j2m:
        # J2 may still be first x16 after upgrade
        j2m = re.search(
            r'\(lib_id "Connector:Bus_PCI_Express_x16"\n\t\t\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)',
            sch,
        )
    j3m = re.search(
        r'\(lib_id "Connector:Bus_PCI_Express_x16"\n\t\t\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)\n'
        r"(?:.*\n){0,40}?\t\t\(property \"Reference\" \"J3\"",
        sch,
    )
    j2x, j2y = (float(j2m.group(1)), float(j2m.group(2))) if j2m else (59.69, 31.75)
    j3x, j3y = (float(j3m.group(1)), float(j3m.group(2))) if j3m else (174.71, 74.93)

    # Pin body at ±15.24; pin length 3.81 → tip
    PIN_BODY = 15.24
    PIN_LEN = 3.81
    blocks: list[str] = []

    for lane in range(16):
        yp = j2y + PET_Y[lane]
        yn = yp - 2.54
        y3p = j3y + PET_Y[lane]
        y3n = y3p - 2.54
        # J2 PET left tip: TX labels + wire from tip to label
        tip_l = j2x - PIN_BODY - PIN_LEN
        lab_l = tip_l - 2.54
        for name, y in [(f"PCIE_TX{lane}_P", yp), (f"PCIE_TX{lane}_N", yn)]:
            blocks.append(_wire(tip_l, y, lab_l, y))
            blocks.append(_label(name, lab_l, y, 180))
        # J2 PER right tip: RX (PERp/n sit 2.54 mm below PET group origin → +2.54 from PET_Y)
        tip_r = j2x + PIN_BODY + PIN_LEN
        lab_r = tip_r + 2.54
        yper_p = yp + 2.54
        yper_n = yn + 2.54
        for name, y in [(f"PCIE_RX{lane}_P", yper_p), (f"PCIE_RX{lane}_N", yper_n)]:
            blocks.append(_wire(tip_r, y, lab_r, y))
            blocks.append(_label(name, lab_r, y, 0))

        # J3: PET left = RX (EP receives), PER right = TX
        tip3_l = j3x - PIN_BODY - PIN_LEN
        lab3_l = tip3_l - 2.54
        for name, y in [(f"PCIE_RX{lane}_P", y3p), (f"PCIE_RX{lane}_N", y3n)]:
            blocks.append(_wire(tip3_l, y, lab3_l, y))
            # Same net already labeled on J2 — use local label again (OK in KiCad for same sheet)
            blocks.append(_label(name, lab3_l, y, 180))
        tip3_r = j3x + PIN_BODY + PIN_LEN
        lab3_r = tip3_r + 2.54
        y3per_p = y3p + 2.54
        y3per_n = y3n + 2.54
        for name, y in [(f"PCIE_TX{lane}_P", y3per_p), (f"PCIE_TX{lane}_N", y3per_n)]:
            blocks.append(_wire(tip3_r, y, lab3_r, y))
            blocks.append(_label(name, lab3_r, y, 0))

    # No-connects on unused sideband / RSVD / JTAG / SMB / WAKE / PRSNT for J2+J3
    # Extract pin (number, name, x, y) relative from embedded symbol once
    idx = sch.find('(symbol "Connector:Bus_PCI_Express_x16"')
    chunk = sch[idx : idx + 150000] if idx >= 0 else ""
    pins = []
    for m in re.finditer(
        r"\(pin \w+ line\n\t+\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)\n"
        r"(?:.*\n){0,30}?\t+\(name \"([^\"]+)\"\n"
        r"(?:.*\n){0,15}?\t+\(number \"([^\"]+)\"",
        chunk,
    ):
        pins.append((m.group(5), m.group(4), float(m.group(1)), float(m.group(2))))

    used_nums = set()
    for petp, petn, perp, pern in LANE_PINS.values():
        used_nums.update([petp, petn, perp, pern])
    # Keep power / refclk / perst connected via existing labels — don't NC these
    keep_names = {
        "+12V",
        "+3.3V",
        "+3.3Vaux",
        "GND",
        "REFCLK+",
        "REFCLK-",
        "~{PERST}",
        "PERST#",
        "TCK",
        "TDI",
        "TDO",
        "TMS",
        "TRST#",
    }
    # Actually JTAG/SMB/WAKE/PRSNT should be NC per product intent
    nc_names_sub = ("SMCLK", "SMDAT", "WAKE", "PRSNT", "JTAG", "RSVD", "TCK", "TDI", "TDO", "TMS", "TRST")

    for num, name, px, py in pins:
        if num in used_nums:
            continue
        if name in ("+12V", "+3.3V", "GND", "REFCLK+", "REFCLK-", "~{PERST}"):
            continue
        if name == "+3.3Vaux" or any(s in name for s in nc_names_sub) or name.startswith("RSVD"):
            for ox, oy in ((j2x, j2y), (j3x, j3y)):
                # pin tip
                if px < 0:
                    tx = ox + px - PIN_LEN
                else:
                    tx = ox + px + PIN_LEN
                ty = oy + py
                blocks.append(_nc(tx, ty))

    marker = "\t(sheet_instances"
    if marker not in sch:
        marker = "\t(embedded_fonts"
    sch = sch.replace(marker, "".join(blocks) + marker, 1)
    SHEET20.write_text(sch)
    print("sheet20 cleaned: unique lane labels+wires+NCs")


def finish_sheet10() -> None:
    """Ensure real aux chain symbols exist with wires into VIN_12V."""
    sch = SHEET10.read_text()
    if '(property "Reference" "J4"' in sch and '(property "Reference" "F2"' in sch:
        print("sheet10 already has J4/F2")
        return

    # Embed Conn_01x04 if needed
    if '(symbol "Connector:Conn_01x04_Pin"' not in sch:
        lib = Path(
            "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/Connector.kicad_sym"
        ).read_text()
        m = re.search(r'\(symbol "Conn_01x04_Pin"[\s\S]*?\n\t\)\n(?=\t\(symbol |\Z)', lib)
        if not m:
            raise RuntimeError("Conn_01x04_Pin missing")
        sym = m.group(0).replace('(symbol "Conn_01x04_Pin"', '(symbol "Connector:Conn_01x04_Pin"', 1)
        sym = "\t\t" + sym.replace("\n", "\n\t\t").rstrip() + "\n"
        sch = sch.replace("\t(lib_symbols\n", "\t(lib_symbols\n" + sym, 1)

    # Remove prior dangling VIN_AUX labels if any from partial upgrade
    for name in ("VIN_AUX_12V",):
        sch = re.sub(
            rf'\t\(label "{name}"\n\t\t\(at [^\n]+\n\t\t\(effects[^\)]*\)[^\)]*\)\n\t\t\(uuid "[^"]+"\)\n\t\)\n',
            "",
            sch,
        )

    y = 140.97
    block = f"""\t(symbol
\t\t(lib_id "Connector:Conn_01x04_Pin")
\t\t(at 25.4 {y:g} 0)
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
\t\t\t(at 25.4 {y:g} 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(pin "1" (uuid "{uid()}"))
\t\t(pin "2" (uuid "{uid()}"))
\t\t(pin "3" (uuid "{uid()}"))
\t\t(pin "4" (uuid "{uid()}"))
\t\t(instances (project "" (path "/" (reference "J4") (unit 1))))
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
\t\t(instances (project "" (path "/" (reference "F2") (unit 1))))
\t)
\t(symbol
\t\t(lib_id "Device:D_Schottky")
\t\t(at 71.12 135.89 270)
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
\t\t(property "Footprint" "Diode_SMD:D_SOD-123"
\t\t\t(at 71.12 135.89 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(pin "1" (uuid "{uid()}"))
\t\t(pin "2" (uuid "{uid()}"))
\t\t(instances (project "" (path "/" (reference "D3") (unit 1))))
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
\t\t(pin "1" (uuid "{uid()}"))
\t\t(pin "2" (uuid "{uid()}"))
\t\t(pin "3" (uuid "{uid()}"))
\t\t(pin "4" (uuid "{uid()}"))
\t\t(pin "5" (uuid "{uid()}"))
\t\t(pin "6" (uuid "{uid()}"))
\t\t(instances (project "" (path "/" (reference "U6") (unit 1))))
\t)
\t(label "VIN_12V_AUX"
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
{_wire(30.48, 135.89, 43.18, 135.89)}
{_wire(53.34, 135.89, 66.04, 135.89)}
{_wire(76.2, 135.89, 88.9, 135.89)}
{_wire(109.22, 135.89, 116.84, 135.89)}
{_wire(25.4, 148.59, 25.4, 145.0)}
{_nc(30.48, 143.51)}
"""
    # NC on J4 pin4 (~3.3Vaux) — approximate tip
    marker = "\t(sheet_instances"
    if marker not in sch:
        marker = "\t(embedded_fonts"
    # Avoid duplicating if J4 already injected without F2
    if '(property "Reference" "J4"' in sch:
        # only inject F2/D3/U6 block without J4 — simplify: skip if J4 present
        print("sheet10 has partial J4; rewriting aux section not attempted beyond append F2")
    sch = sch.replace(marker, block + marker, 1)
    SHEET10.write_text(sch)
    print("sheet10 aux chain appended")


def finish_root_labels() -> None:
    """Convert mistaken net-labels used as titles into text (ERC dangling)."""
    if not ROOT_SCH.exists():
        return
    sch = ROOT_SCH.read_text()
    # Convert specific dangling labels to text blocks
    for bad in (
        "Rev 2.0-univ-x16 | 20260804 | Universal dual-x16 fork",
        "ADT-style Gen3x16 · RC=J2 EP=J3 · Tx-Rx · lanes 0-15",
    ):
        pat = re.compile(
            rf'\t\(label "{re.escape(bad)}"\n'
            rf"\t\t\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)\n"
            rf"\t\t\(effects\n(?:\t.*\n)*?\t\t\)\n"
            rf'\t\t\(uuid "[^"]+"\)\n'
            rf"\t\)\n"
        )

        def repl(m: re.Match) -> str:
            x, y = m.group(1), m.group(2)
            return (
                f'\t(text "{bad}"\n'
                f"\t\t(exclude_from_sim no)\n"
                f"\t\t(at {x} {y} 0)\n"
                f"\t\t(effects (font (size 1.27 1.27)) (justify left))\n"
                f'\t\t(uuid "{uid()}")\n'
                f"\t)\n"
            )

        sch, n = pat.subn(repl, sch)
        print(f"root label->text '{bad[:24]}…' count={n}")
    ROOT_SCH.write_text(sch)


def main() -> None:
    finish_pcb()
    finish_sheet20()
    finish_sheet10()
    finish_root_labels()


if __name__ == "__main__":
    main()
