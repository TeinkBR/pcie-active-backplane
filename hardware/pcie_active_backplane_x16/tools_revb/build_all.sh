#!/bin/bash
# Rev B full rebuild: footprints -> schematic -> ERC/netlist -> board -> setup -> placement -> lane routing.
# Run from the KiCad project folder. Stops at the first failing step (KiCad's Python prints a harmless wxApp
# assert, so its steps are judged by their own success line, not by exit status alone).
set -eo pipefail
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
R=../../reports/revB
LOG=$(mktemp)

kpy() {   # kpy <expected success text> <script> [args...]
    local want="$1"; shift
    $KPY "$@" >"$LOG" 2>&1 || true
    grep -v 'traits' "$LOG" || true
    grep -q "$want" "$LOG" || { echo "FAILED: $*"; exit 1; }
}

python3 tools_revb/gen_fp.py >/dev/null
python3 tools_revb/gen_sch.py >/dev/null
python3 tools_revb/calc_revb.py
python3 tools_revb/fmc_breakout_map.py
$K sch erc --severity-all --format json -o $R/erc_build.json pcie_active_backplane_x16.kicad_sch 2>&1 | grep Found
$K sch export netlist -o $R/netlist_build.net pcie_active_backplane_x16.kicad_sch >/dev/null 2>&1
python3 tools_revb/check_netlist.py $R/netlist_build.net | tail -1
kpy 'board: 333 footprints' tools_revb/gen_pcb.py $R/netlist_build.net --force
python3 tools_revb/setup_board.py
kpy 'placed 333 footprints' tools_revb/place_pcb.py
kpy 'L6: 16 pairs' tools_revb/route_lanes.py
kpy 'filled' tools_revb/pour_pcb.py
echo "build OK"
