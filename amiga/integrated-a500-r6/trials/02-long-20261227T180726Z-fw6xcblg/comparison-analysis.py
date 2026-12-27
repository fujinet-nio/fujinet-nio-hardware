import pcbnew as p,json,collections,os,hashlib,re
from pathlib import Path
root=Path(__file__).resolve().parent.parent;dirs=[root/'01-long-20261227T170611Z-saboxuhu',root/'02-long-20261227T180726Z-fw6xcblg'];out=dirs[1];data=[]
for r in dirs:
 b=p.LoadBoard(str(r/'checked-project/integrated-a500-r5.kicad_pcb'));nets=collections.defaultdict(lambda:{'length_mm':0.,'vias':0,'segments':0})
 for t in b.GetTracks():
  n=str(t.GetNetname());v=nets[n]
  if isinstance(t,p.PCB_VIA):v['vias']+=1
  else:v['length_mm']+=p.ToMM(t.GetLength());v['segments']+=1
 for v in nets.values():v['length_mm']=round(v['length_mm'],3)
 joins=collections.Counter(x['net'] for x in json.loads((r/'remaining-connections.json').read_text()))
 def kind(n):
  if re.search(r'/AMIGA_D\d+$',n):return 'host_data'
  if re.search(r'/AMIGA_A\d+$',n):return 'host_address'
  if re.search(r'/Z_D\d+$',n):return 'RP_data'
  if re.search(r'/Z_A\d+$',n):return 'RP_address'
 groups={}
 for k in ['host_data','host_address','RP_data','RP_address']:
  groups[k]={'joins':sum(v for n,v in joins.items() if kind(n)==k),'open_nets':sum(1 for n in joins if kind(n)==k),'length_mm':round(sum(v['length_mm'] for n,v in nets.items() if kind(n)==k),3),'vias':sum(v['vias'] for n,v in nets.items() if kind(n)==k)}
 data.append({'joins':dict(joins),'nets':dict(nets),'bus':groups,'total_length_mm':round(sum(v['length_mm'] for v in nets.values()),3),'via_count':sum(v['vias'] for v in nets.values())})
changes=[{'net':n,'trial01':data[0]['joins'].get(n,0),'trial02':data[1]['joins'].get(n,0)} for n in sorted(data[0]['joins'].keys()|data[1]['joins'].keys()) if data[0]['joins'].get(n,0)!=data[1]['joins'].get(n,0)]
report={'trials':data,'improved':[x for x in changes if x['trial02']<x['trial01']],'regressed':[x for x in changes if x['trial02']>x['trial01']],'limits':'Copper lengths sum all retained segments on branched and incomplete nets; fewer mm/vias can reflect missing routing. Not endpoint length, delay, or route efficiency.'}
(out/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
(out/'net-changes.md').write_text('# All changed net join counts\n\n0 means fully connected according to native DRC. Names preserve schematic hierarchy.\n\n| Net | Trial 01 | Trial 02 | Outcome |\n|---|---:|---:|---|\n'+''.join(f"| {x['net']} | {x['trial01']} | {x['trial02']} | {'Improved' if x['trial02']<x['trial01'] else 'Regressed'} |\n" for x in changes))
print(json.dumps({'bus':[x['bus'] for x in data],'totals':[(x['total_length_mm'],x['via_count']) for x in data],'improved':report['improved'],'regressed':report['regressed']},indent=2),flush=True)
# Native export-only copy: discard zone fills for legibility, without changing reviewed files.
b=p.LoadBoard(str(out/'checked-project/integrated-a500-r5.kicad_pcb'))
for z in list(b.Zones()):b.Remove(z)
p.SaveBoard('/tmp/r6-trial02-render.kicad_pcb',b)
os._exit(0)
