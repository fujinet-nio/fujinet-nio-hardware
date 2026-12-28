"""Run with KiCad 10 pcbnew. Read-only review of ER15 J1. Never creates order files."""
from pathlib import Path
import csv, hashlib, collections, json, pcbnew as k
base=Path(__file__).resolve().parents[2]/'trials'
out=base/'er-16'
pcb=next((base/'er-15/j1-trial').glob('*.kicad_pcb'))
assert hashlib.sha256(pcb.read_bytes()).hexdigest()=='6d0bb993d35f7b0c55bff5e8c5fc2d1833f78163a2aef64205c1b7f304bb39c7'
board=k.LoadBoard(str(pcb))
vias=collections.Counter((v.GetDrillValue(),v.GetWidth(k.F_Cu)) for v in board.GetTracks() if isinstance(v,k.PCB_VIA))
assert vias=={(200000,450000):916,(300000,600000):4},vias
fp={f.GetReference():f for f in board.GetFootprints()}
rows=list(csv.DictReader((out/'kicad.csv').open()))
assert len(rows)==len({r['Refs'] for r in rows})==210 and len(fp)==214
assert set(fp)-{r['Refs'] for r in rows}==set('H1 H2 H3 H4'.split())
prices=json.loads((out/'prices.json').read_text())
allow={2:1.50,12:.50,31:.30,34:2.50,51:.35,53:.70,54:.35,55:.70,57:.70,62:.60,66:.25,67:.40,69:.65,70:1.20,73:.45}
assert set(allow)=={i for i,p in enumerate(prices) if 'tiers' not in p}
special=dict(U20=0,C113=25,C117=26,J2=75,J20=73,J31=73,J60=74,J40=77,C39=66,R24=49,C100=61,C7=69,C8=70)
values={'10k':40,'100k':41,'1k':42,'22k':43,'133k':44,'4.7k':45,'27':46,'22':47,'33':48,'887k':50,'24.9k':51,'34.4k':53,'681R':54,'67.5k':55,'102k':56,'312k':57,'100n':59,'1u':60,'10n':62,'100p':63,'15p':64,'4.7u':65,'10u':67,'1n':68,'3.3n':71,'2N7002':36}
values.update({d['p']:i for i,d in enumerate(prices)})
groups=collections.defaultdict(list)
sites={}
for row in rows:
    r,v=row['Refs'],row['Value']
    f=fp[r]
    assert f.GetValue()==v and f.GetFPID().GetLibItemName()==row['Footprint'].split(':')[-1] and not row['DNP'] and row['Qty']=='1',r
    if r in ('J130','J131','J132'): continue
    sites[r]=len({tuple(p.GetPosition()) for p in f.Pads() if p.IsOnLayer(k.F_Paste)})
    assert not any(p.IsOnLayer(k.B_Paste) for p in f.Pads())
    key=v.removeprefix('HOLD ').split()[0]
    i=special.get(r,72 if r.startswith('SW') else values.get(key))
    if '0.1%' in v and key in ('10k','100k'): i=52 if key=='10k' else 58
    assert i is not None,(r,v)
    groups[i].append(r)
assert set(groups)==set(range(76))|{77}
assert {r for r,n in sites.items() if not n}==set('SW1 SW2 SW3 SW4 J2 J20 J31 J40 J60'.split())
assert len(sites)==207
groups[76]=['mode shunt','spare shunt']
def basket(i,n):
    tiers=prices[i].get('tiers',{'1':allow.get(i)})
    need=len(groups[i])*n
    return min((round(max(need,int(q))*u,5), max(need,int(q))) for q,u in tiers.items() if int(q)<=max(10,2*need))
hard={0,1,2,5,8,16}
totals={}
with (out/'budget.csv').open('w',newline='') as h:
    w=csv.writer(h)
    w.writerow('refs|KiCad values|footprints|budget search key only|scope|status|indexed stock snapshot|per board|paste centres|buy for one|GBP ex VAT one|buy for two|GBP ex VAT two|source'.split('|'))
    for i,refs in sorted(groups.items()):
        d=prices[i] if i<77 else {'p':'ED86BGFBK'}
        scope='edge' if i==77 else 'manual' if i>=72 else 'hard' if i in hard else 'other SMT'
        status={10:'H01 HOLD',26:'P02 HOLD',32:'M01 HOLD',53:'P01 HOLD',52:'P01 check R103',77:'M02 separate allowance'}.get(i,'check')
        w.writerow([' '.join(refs), ' / '.join(sorted({fp[r].GetValue() for r in refs if r in fp})), ' / '.join(sorted({str(fp[r].GetFPID().GetLibItemName()) for r in refs if r in fp})), d['p'] if i not in allow else 'TBD',scope,status+(' / allowance' if i in allow else ''),d.get('stock','unknown'),len(refs),sum(sites.get(r,0) for r in refs),*(list(basket(i,1)[::-1])+list(basket(i,2)[::-1]) if i<77 else [1,'separate',2,'separate']),d.get('url','')])
for n in (1,2):
    totals[n]=[round(sum(basket(i,n)[0] for i in ids),4) for ids in [range(77),allow,hard,range(72),range(72,77)]]
joints=[sum(sites[r] for i in ids for r in groups[i]) for ids in (hard,range(72))]
print('all, allowance subset, hard, all SMT, manual excl J40',totals,'paste centres',joints)
(out/'model.json').write_text(json.dumps(dict(baskets=totals,centres=joints),indent=2)+'\n')
