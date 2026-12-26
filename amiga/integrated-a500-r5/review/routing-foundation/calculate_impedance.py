#!/usr/bin/env python3
"""Exercise the pinned external 2D solver; never writes CAD or chooses routes."""
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[3]
source=REPO/'.local-tools/pns/bridge/sim/field_solver.py'
spec=importlib.util.spec_from_file_location('field_solver',source)
f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
f.check()  # Existing analytic stripline/microstrip reference checks.
f.PP_2116=.1855;f.ER_2116=4.74;f.T_OUT=.035
f.MASK_LAM=.020;f.MASK_CU=.015;f.ER_MASK=3.8
result={'source_revision':'0e080ddfaf3833b3b4bcd2acc21182fd9bb23331',
        'width_mm':.20,'gap_mm':.15,'nominal':[], 'sensitivity':[]}
for mesh in [.005,.0025]:
    f.D=mesh
    z=f.impedance(f.microstrip(.20,.15),True)
    result['nominal'].append({'mesh_mm':mesh,'ohms':z})
f.D=.005
# Individual sensitivities, not a combined worst-case production guarantee.
for h,er,t,mask in [(.167,4.74,.035,True),(.204,4.74,.035,True),
                   (.1855,4.5,.035,True),(.1855,5,.035,True),
                   (.1855,4.74,.030,True),(.1855,4.74,.040,True),
                   (.1855,4.74,.035,False)]:
    f.PP_2116=h;f.ER_2116=er;f.T_OUT=t
    result['sensitivity'].append({'dielectric_mm':h,'er':er,'copper_mm':t,
        'mask':mask,'ohms':f.impedance(f.microstrip(.20,.15,mask=mask),True)})
assert abs(result['nominal'][0]['ohms']-result['nominal'][1]['ohms'])<1
(HERE/'impedance.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
