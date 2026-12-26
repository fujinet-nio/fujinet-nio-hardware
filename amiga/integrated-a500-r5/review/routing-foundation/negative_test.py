#!/usr/bin/python3
"""Import previously rejected copper into a disposable constraint-check board.

No new routing is constructed. Native KiCad owns copying and serialization.
"""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import pcbnew as k

HERE = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(prefix='r5-negative-') as td:
    dest = Path(td)/'candidate'
    shutil.copytree(HERE/'candidate', dest)
    pcb = dest/'integrated-a500-r5.kicad_pcb'
    b = k.LoadBoard(str(pcb))
    old = k.LoadBoard(str(HERE.parent/'krt-trial/candidate/routed.kicad_pcb'))
    names = dict(json.loads((HERE/'net-renames.json').read_text()))
    for track in old.GetTracks():
        net = names.get(track.GetNetname(), track.GetNetname())
        if net not in ['/RP_DP', '/RP_DN']:
            continue
        copied = track.Duplicate()
        copied.SetNet(b.FindNet(net))
        b.Add(copied)
    k.SaveBoard(str(pcb), b)
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--format', 'json', '--all-track-errors',
                    '-o', str(HERE/'verification/negative-drc.json'), str(pcb)], check=True)
