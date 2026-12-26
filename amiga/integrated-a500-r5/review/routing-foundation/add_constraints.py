#!/usr/bin/python3
"""Add named routing reservations using native KiCad geometry/API only.

Never moves a footprint or writes routing. Run once on the unrouted candidate.
"""
import json
import sys
from pathlib import Path
import pcbnew as k

HERE = Path(__file__).resolve().parent
PCB = HERE / 'candidate/integrated-a500-r5.kicad_pcb'
b = k.LoadBoard(str(PCB))
if '--replace' in sys.argv:
    for z in list(b.Zones()):
        if z.GetIsRuleArea() and z.GetZoneName().startswith('R5_'):
            b.Delete(z)
assert not any(z.GetIsRuleArea() and z.GetZoneName().startswith('R5_') for z in b.Zones())
fps = {f.GetReference(): f for f in b.GetFootprints()}
manifest = []
rules = ['(version 1)', '''
(rule "USB controlled F.Cu width"
 (condition "A.hasNetclass('USB90_F_In1')")
 (constraint track_width (min 0.195mm) (opt 0.20mm) (max 0.205mm))
 (constraint diff_pair_gap (min 0.145mm) (opt 0.15mm) (max 0.155mm)))
(rule "USB stay on front over In1"
 (condition "A.hasNetclass('USB90_F_In1') && A.Layer != 'F.Cu'")
 (constraint disallow track))
(rule "USB no layer transitions in this pass"
 (condition "A.hasNetclass('USB90_F_In1')")
 (constraint disallow via))
(rule "RP USB routing targets"
 (condition "A.NetName == '/RP_DP' || A.NetName == '/RP_DN'")
 (constraint diff_pair_uncoupled (max 8mm))
 (constraint skew (max 2mm)))
(rule "In1 continuous ground reference"
 (condition "A.Layer == 'In1.Cu' && A.NetName != '/GND'")
 (constraint disallow track zone))
(rule "USB isolated microstrip environment"
 (condition "A.hasNetclass('USB90_F_In1') && A.Type == 'Track' && B.Type != 'Pad' && !AB.isCoupledDiffPair()")
 (constraint clearance (min 0.6mm)))
''']


def rect(box):
    x1, y1, x2, y2 = box
    p = k.SHAPE_POLY_SET(); p.NewOutline()
    for x,y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]:
        p.Append(k.FromMM(x),k.FromMM(y))
    return p


def area(name, poly, condition, description, block='track via'):
    z=k.ZONE(b);z.SetIsRuleArea(True);z.SetLayer(k.F_Cu);z.SetZoneName(name)
    for setter in [z.SetDoNotAllowTracks,z.SetDoNotAllowVias,z.SetDoNotAllowPads,
                   z.SetDoNotAllowFootprints,z.SetDoNotAllowZoneFills]:setter(False)
    z.SetOutline(poly)
    poly.thisown=False  # ZONE owns this C++ pointer after SetOutline.
    b.Add(z)
    if condition:
        rules.append(f'''(rule "{name}"
 (condition "({condition}) && A.intersectsArea('{name}')")
 (constraint disallow {block}))''')
    manifest.append({'name':name,'purpose':description,'condition':condition})


# Union of reviewed corridors, with explicit local mux and resistor fan-out.
boxes=[[23,36.5,25,74],[23,36.5,43.4,38.5],[40.4,37.5,43.4,48.3],
       [23,70,33.2,78.3]]
allowed=rect(boxes[0])
for box in boxes[1:]:allowed.BooleanAdd(rect(box))
forbidden=rect([-6,3.5,105,120.5]);forbidden.BooleanSubtract(allowed)
area('R5_RP_USB_OUTSIDE',forbidden,"A.NetName == '/RP_DP' || A.NetName == '/RP_DN'",
     'RP mux-to-resistor pair must remain within the corridor union')
trunk=rect([23,36.5,25,70])
for box in boxes[1:3]:trunk.BooleanAdd(rect(box))
area('R5_USB_TRUNK_PRIORITY',trunk,"!A.hasNetclass('USB90_F_In1') && A.NetName != '/GND'",
     'Reserve the narrow trunk for USB; exclude foreign vias through its reference plane')

# Local fan-out exceptions: geometrically bounded, no global relaxation.
for name,box in [('R5_RP_USB_MUX_FANOUT',[26.5,73.2,33.2,78.3]),
                 ('R5_RP_USB_R_FANOUT',[40.4,45.2,43.4,48.3])]:
    area(name,rect(box),'','Short local pad fan-out; 0.20 mm preferred width')
    rules.append(f'''(rule "{name} geometry"
 (condition "A.hasNetclass('USB90_F_In1') && A.enclosedByArea('{name}')")
 (constraint track_width (min 0.15mm) (opt 0.20mm) (max 0.205mm))
 (constraint clearance (min 0.125mm))
 (constraint diff_pair_gap (min 0.125mm) (opt 0.15mm) (max 2mm)))''')

# Reserve the full via diameter plus clearance, and the ground pad-to-via access.
sites=json.loads((HERE/'ground-via-reservations.json').read_text())
for i,(ref,site) in enumerate(sites.items()):
    x,y=site['via_xy_mm'];radius=site['diameter_mm']/2+.125
    poly=rect([x-radius,y-radius,x+radius,y+radius])
    fp=fps.get(ref)
    if fp:
        gp=[p for p in fp.Pads() if p.GetNetname()=='/GND']
        if gp:
            p=min(gp,key=lambda p:(k.ToMM(p.GetPosition())[0]-x)**2+(k.ToMM(p.GetPosition())[1]-y)**2)
            px,py=k.ToMM(p.GetPosition())
            poly.BooleanAdd(rect([min(px,x)-.2,min(py,y)-.2,max(px,x)+.2,max(py,y)+.2]))
    area(f'R5_GND_{i:03d}',poly,"A.NetName != '/GND'",f'{ref}: approved ground-via/access reservation')


def cluster(name,refs):
    pads=[p for ref in refs for p in fps[ref].Pads()]
    nets=sorted({p.GetNetname() for p in pads if p.GetNetname() and not p.GetNetname().startswith('unconnected-')})
    points=[k.ToMM(p.GetPosition()) for p in pads]
    box=[min(x for x,y in points)-.5,min(y for x,y in points)-.5,
         max(x for x,y in points)+.5,max(y for x,y in points)+.5]
    condition=' && '.join(f"A.NetName != '{n}'" for n in nets)
    area(name,rect(box),condition,'Owned local power/control cell: '+', '.join(refs))
    manifest[-1].update({'refs':refs,'owned_nets':nets,'box_mm':box})


cluster('R5_RP_REGULATOR',['L20','R24','C23','C24','C25'])
cluster('R5_RP_CRYSTAL',['Y20','C21','C22','R21'])
cluster('R5_MAIN_BUCK',['U5','L1','C7','C8','C117'])
for g in b.Groups():
    if any(t in g.GetName() for t in ['Bus hold-up','Host supply','Host supervisor',
                                     'Bus supervisor','Main supervisor','Hardware disable']):
        refs=sorted(x.GetReference() for x in g.GetItems() if isinstance(x,k.FOOTPRINT))
        cluster('R5_'+g.GetName().split(': ')[1].split(' -')[0].replace(' ','_').replace('-','_'),refs)

for z in b.Zones():
    if not z.GetIsRuleArea() and z.GetLayer()==k.In1_Cu:
        z.SetZoneName('R5_GND_REFERENCE');z.SetLocalClearance(k.FromMM(.25))
k.SaveBoard(str(PCB),b)
PCB.with_suffix('.kicad_dru').write_text('\n\n'.join(rules)+'\n')
project=PCB.with_suffix('.kicad_pro');j=json.loads(project.read_text())
for c in j['net_settings']['classes']:
    if c['name']=='USB90_F_In1':
        c.update(diff_pair_width=.20,diff_pair_gap=.15,diff_pair_via_gap=.15)
project.write_text(json.dumps(j,indent=2)+'\n')
(HERE/'constraints.json').write_text(json.dumps({'corridor_boxes_mm':boxes,'areas':manifest},indent=2)+'\n')
print('Added',len(manifest),'named routing reservations; footprint geometry untouched')
