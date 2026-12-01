#!/bin/sh
# Rev B full rebuild: footprints -> schematic -> ERC/netlist -> board -> setup -> placement. Run from the project folder.
set -e
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
R=../../reports/revB
python3 tools_revb/gen_fp.py >/dev/null
python3 tools_revb/gen_sch.py >/dev/null
python3 tools_revb/calc_revb.py
python3 tools_revb/fmc_breakout_map.py
$K sch erc --severity-all --format json -o $R/erc_build.json pcie_active_backplane_x16.kicad_sch 2>&1 | grep Found
$K sch export netlist -o $R/netlist_build.net pcie_active_backplane_x16.kicad_sch >/dev/null 2>&1
python3 tools_revb/check_netlist.py $R/netlist_build.net | tail -1
$KPY tools_revb/gen_pcb.py $R/netlist_build.net --force 2>&1 | grep board
python3 tools_revb/setup_board.py
$KPY tools_revb/place_pcb.py 2>&1 | grep -v traits
