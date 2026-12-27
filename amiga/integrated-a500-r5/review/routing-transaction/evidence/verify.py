import pcbnew as p,json,hashlib,collections,os
from pathlib import Path
r=Path('repos/fujinet-nio-hardware/amiga/integrated-a500-r5/review/routing-transaction');c=r/'candidate';results={}
def snapshot(path):
 b=p.LoadBoard(str(path));ts={}
 for t in b.GetTracks():
  via=isinstance(t,p.PCB_VIA);ts[t.m_Uuid.AsString()]=[str(t.GetNetname()),b.GetLayerName(t.GetLayer()),p.ToMM(t.GetStart().x),p.ToMM(t.GetStart().y),p.ToMM(t.GetEnd().x),p.ToMM(t.GetEnd().y),p.ToMM(t.GetWidth(p.F_Cu) if via else t.GetWidth()),via]
 return ts
base=snapshot(c/'integrated-a500-r5.kicad_pcb')
for name,expected in [('control',0),('explicit-commit',2),('patched-explicit',2),('patched-follow',2),('patched-cancel',0),('guard-committed',1)]:
 s=snapshot(c/f'{name}.kicad_pcb');new=[v for k,v in s.items() if k not in base];changed=[k for k in base if s.get(k)!=base[k]];assert len(new)==expected and not changed,(name,len(new),len(changed));results[name]={'saved_items':len(s),'added_items':new,'changed_or_removed_input_items':changed,'sha256':hashlib.sha256((c/f'{name}.kicad_pcb').read_bytes()).hexdigest()}
expected=sorted(results['explicit-commit']['added_items']);assert expected==sorted(results['patched-explicit']['added_items'])==sorted(results['patched-follow']['added_items']);assert not (c/'must-not-exist.kicad_pcb').exists()
results['input_items']=len(base);results['pending_save_rejected']=True
for name in ['control','explicit-commit']:
 j=json.loads((r/'evidence'/f'{name}-drc.json').read_text());results[name]['unconnected']=len(j['unconnected_items']);results[name]['raw_parity_findings']=len(j['schematic_parity']);results[name]['drc']=dict(collections.Counter(v['type'] for v in j['violations']))
results['binary_sha256']=hashlib.sha256(Path('repos/fujinet-nio-hardware/.local-tools/pns/build/qa/tools/pns/pns_drive').read_bytes()).hexdigest();(r/'evidence/comparison.json').write_text(json.dumps(results,indent=2));print({k:v['saved_items'] for k,v in results.items() if isinstance(v,dict)},flush=True);os._exit(0)
