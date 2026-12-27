import pcbnew as p,json,collections,re,math,os,csv
from pathlib import Path
r=Path(__file__).resolve().parent;b=p.LoadBoard(str(r/'checked-project/integrated-a500-r5.kicad_pcb'));d=json.loads((r/'drc.json').read_text());excluded=set(json.loads((r/'scope.json').read_text())['excluded_usb_nets']);rows=[]
def area(n):
 if n in excluded:return 'USB (excluded)'
 if n.endswith(('/RP_DVDD','/RP_LX','/RP_VREG_AVDD')):return 'RP core power'
 if 'AMIGA_' in n:return 'Host connector/buffers'
 if n.startswith('/Z_'):return 'RP bus GPIO'
 if n=='/CC2':return 'USB-C qualification'
 return 'Interlock/recovery control'
for v in d['unconnected_items']:
 n=re.search(r'\[([^]]+)\]',v['items'][0]['description'])[1];rows.append({'area':area(n),'net':n,'excluded':n in excluded,'endpoints':v['items']})
(r/'remaining-connections.json').write_text(json.dumps(rows,indent=2));groups=collections.defaultdict(collections.Counter)
for v in rows:groups[v['area']][v['net']]+=1
(r/'remaining-by-area.json').write_text(json.dumps({a:{'joins':sum(ns.values()),'nets':dict(sorted(ns.items()))} for a,ns in sorted(groups.items())},indent=2))
with (r/'remaining-connections.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['area','net','excluded','endpoint_1','x1_mm','y1_mm','endpoint_2','x2_mm','y2_mm'])
 for v in rows:
  x,y=v['endpoints'];w.writerow([v['area'],v['net'],v['excluded'],x['description'],x['pos']['x'],x['pos']['y'],y['description'],y['pos']['x'],y['pos']['y']])
stats={};vias=[t for t in b.GetTracks() if isinstance(t,p.PCB_VIA)];ground=[v for v in vias if v.GetNetname()=='/GND'];critical=lambda n:bool(re.search(r'QSPI|RP_BOOT_N|RP_X(IN|OUT)|RP_DVDD|RP_LX|BUCK|/3V3$|/3V3_BUS$|VBUS',n));refpolys={l:next(z for z in b.Zones() if z.GetNetname()=='/GND' and z.GetLayer()==l and not z.GetIsRuleArea()).GetFilledPolysList(l) for l in [p.In1_Cu,p.In2_Cu]};refstats=collections.defaultdict(lambda:{'samples':0,'missing':0,'examples_mm':[]})
for t in b.GetTracks():
 n=str(t.GetNetname())
 if not critical(n):continue
 s=stats.setdefault(n,{'track_length_mm':0,'vias':0,'width_lengths_mm':collections.Counter(),'layers':set()})
 if isinstance(t,p.PCB_VIA):s['vias']+=1;continue
 length=p.ToMM(t.GetLength());s['track_length_mm']+=length;s['width_lengths_mm'][round(p.ToMM(t.GetWidth()),4)]+=length;s['layers'].add(b.GetLayerName(t.GetLayer()))
 if not re.search(r'QSPI|RP_BOOT_N|RP_X(IN|OUT)',n) or length<.001:continue
 ref=p.In1_Cu if t.GetLayer()==p.F_Cu else p.In2_Cu
 start,end=t.GetStart(),t.GetEnd();dx,dy=p.ToMM(end.x-start.x),p.ToMM(end.y-start.y);steps=math.ceil(length/.2)
 for i in range(steps+1):
  x,y=p.ToMM(start.x)+dx*i/steps,p.ToMM(start.y)+dy*i/steps;q=p.VECTOR2I(p.FromMM(x),p.FromMM(y))
  if any(v.GetNetname()==n and (q-v.GetPosition()).EuclideanNorm()<p.FromMM(.5) for v in vias):continue
  st=refstats[n];st['samples']+=1
  if not refpolys[ref].Contains(q):
   st['missing']+=1
   if len(st['examples_mm'])<10:st['examples_mm'].append([round(x,3),round(y,3),b.GetLayerName(t.GetLayer())])
for s in stats.values():
 s['track_length_mm']=round(s['track_length_mm'],3);s['width_lengths_mm']={str(k):round(v,3) for k,v in s['width_lengths_mm'].items()};s['layers']=sorted(s['layers'])
returns=[]
for v in vias:
 if re.search(r'QSPI|RP_BOOT_N|RP_X(IN|OUT)',str(v.GetNetname())):
  dist=min((p.ToMM((v.GetPosition()-g.GetPosition()).EuclideanNorm()) for g in ground),default=None);returns.append({'net':str(v.GetNetname()),'xy_mm':[p.ToMM(v.GetPosition().x),p.ToMM(v.GetPosition().y)],'nearest_ground_via_mm':round(dist,3) if dist is not None else None})
(r/'critical-routing-metrics.json').write_text(json.dumps({'nets':stats,'reference_centerline_screen':dict(refstats),'critical_signal_via_returns':returns,'U20_region_vias':sum(50<=p.ToMM(v.GetPosition().x)<=77 and 53<=p.ToMM(v.GetPosition().y)<=89 for v in vias),'notes':['Lengths sum saved copper, not endpoint delay or skew sign-off.','Reference screen samples centerline every <=0.2 mm; excludes own-net via neighborhoods of 0.5 mm. It is not a complete return-path test.','Nearest GND PCB via excludes footprint-internal ground holes; distance alone is not a compliance limit.']},indent=2))
print('groups',{a:sum(ns.values()) for a,ns in groups.items()},flush=True);print('critical metrics',json.dumps(stats),flush=True);print('reference screen',dict(refstats),flush=True)
for v in rows:
 if v['area']=='RP core power':print('POWER OPEN',v,flush=True)
os._exit(0)
