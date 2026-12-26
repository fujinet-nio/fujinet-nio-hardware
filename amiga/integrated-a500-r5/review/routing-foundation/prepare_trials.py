#!/usr/bin/python3
"""Create disposable routing inputs; native rule-area flags encode trial scope.

The permanent net-specific custom rules remain authoritative. During the selected
RP pair trial, equivalent track/via flags also give both engines hard obstacles.
No footprint or track geometry is changed.
"""
from pathlib import Path
import json
import shutil
import pcbnew as k

HERE=Path(__file__).resolve().parent
manifest=json.loads((HERE/'constraints.json').read_text())
masked=[x['name'] for x in manifest['areas'] if x['condition'] and x['name']!='R5_USB_TRUNK_PRIORITY']
for engine in ['pns','krt']:
    dest=HERE/engine
    shutil.copytree(HERE/'candidate',dest,ignore=shutil.ignore_patterns('*.kicad_prl'))
    p=dest/'integrated-a500-r5.kicad_pcb';b=k.LoadBoard(str(p))
    assert len(list(b.GetTracks()))==0
    for z in b.Zones():
        if z.GetZoneName() in masked:
            z.SetDoNotAllowTracks(True);z.SetDoNotAllowVias(True)
    k.SaveBoard(str(p),b)
    for suffix in ['.kicad_pro','.kicad_dru','.kicad_sch']:
        shutil.copy2(dest/('integrated-a500-r5'+suffix),dest/('routed'+suffix))
(HERE/'trial-keepout-mask.json').write_text(json.dumps(masked,indent=2)+'\n')
shutil.copy2(HERE/'pns-trial.pns',HERE/'pns/trial.pns')
print('Prepared two trial inputs with',len(masked),'equivalent hard reservations')
