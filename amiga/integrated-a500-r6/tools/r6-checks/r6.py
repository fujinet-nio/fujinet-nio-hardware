#!/usr/bin/python3
"""R6 trial 01 local experiment. Writes only new, isolated directories."""
import argparse, collections, hashlib, json, math, os, pathlib, re, shutil, subprocess, tempfile
import pcbnew as k
P=pathlib.Path
BASE='integrated-a500-r5'
N='/Protected USB input/VBUS_LIMITED'
VIA=k.PCB_VIA
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(ok,msg):
    if not ok:raise SystemExit("STOP: "+msg)
def save(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def pcb(d):return d/(BASE+'.kicad_pcb')
def correction(d):
    b=k.LoadBoard(str(pcb(d)))
    require(sha(pcb(d))=="994a2ca86f55076a0a93a2bdfbfef6e5ae2480f98aa787d4084f0cf061de9989","Wrong input. Use the exact Trial 01 checked-project board from commit 79264627.")
    g='/GND'
    n='/Protected USB input/VBUS_LIMITED'
    remove=[(14.7625,95.95),(14.725,95.95),(14.7625,96.409022),(15.753478,97.4),(12.1,97.125),(12.1,97.375),(11.9,97.575)]
    def vec(p):return k.VECTOR2I(*(round(x*1e6) for x in p))
    for t in list(b.GetTracks()):
     if t.GetNetname()==n or (t.GetNetname()==g and any(tuple(t.GetStart())==tuple(vec(p)) or tuple(t.GetEnd())==tuple(vec(p)) for p in remove)):b.Remove(t)
    def path(net,w,*points):
     for p,q in zip(points,points[1:]):
      t=k.PCB_TRACK(b);t.SetStart(vec(p));t.SetEnd(vec(q));t.SetLayer(k.F_Cu);t.SetWidth(round(w*1e6));t.SetNet(b.FindNet(net));b.Add(t)
    def via(x,y):
     v=k.PCB_VIA(b);v.SetPosition(vec((x,y)));v.SetWidth(450000);v.SetDrill(200000);v.SetLayerPair(k.F_Cu,k.B_Cu);v.SetNet(b.FindNet(g));b.Add(v)
    path(g,.25,(9.65,97.575),(12.25,97.575));via(12.25,97.575)
    path(g,.25,(16.1625,97.4),(15.05,97.4));via(15.05,97.4)
    path(g,.25,(14,95.225),(14.85,95.225));via(14.85,95.225)
    path(n,.6,(10.78,96.905),(11.5,96.905),(11.63,96.775),(14,96.775))
    path(n,.45,(14,96.775),(14.9,96.775),(14.925,96.75),(15.4,96.75))
    path(n,.35,(15.4,96.75),(16.1625,96.75))
    k.SaveBoard(str(pcb(d)),b)
def catalog(d,report):
    b=k.LoadBoard(str(pcb(d)))
    b.BuildConnectivity()
    b.GetConnectivity().RecalculateRatsnest()
    counts=b.GetConnectivity().GetUnconnectedCount(False)
    data=json.loads(report.read_text())
    require(not data['schematic_parity'],'schematic parity')
    require(counts==len(data['unconnected_items']),'truncated unconnected list')
    opens=collections.Counter()
    for u in data['unconnected_items']:
        names={s for i in u['items'] for s in re.findall(r'\[([^\]]+)\]',i['description'])}
        require(len(names)==1,'ambiguous open')
        opens[names.pop()]+=1
    drc=collections.Counter(str((v['type'],v['severity'],sorted(i['uuid'] for i in v['items']))) for v in data['violations'])
    fp=sorted((f.m_Uuid.AsString(),f.GetReference(),f.GetValue(),tuple(f.GetPosition()),f.GetOrientationDegrees(),f.GetLayer(),f.IsLocked(), sorted((p.GetNumber(),p.GetNetname(),tuple(p.GetPosition()),tuple(p.GetSize())) for p in f.Pads())) for f in b.GetFootprints())
    zones=sorted((z.GetNetname(),z.GetLayerSet().FmtBin(),z.Outline().Format()) for z in b.Zones())
    edge=sorted((i.GetShapeStr(),tuple(i.GetStart()),tuple(i.GetEnd())) for i in b.GetDrawings() if i.GetLayer()==k.Edge_Cuts)
    paste=[p for f in b.GetFootprints() for p in f.Pads() if p.IsOnLayer(k.F_Paste) or p.IsOnLayer(k.B_Paste)]
    copper=collections.Counter()
    limited=0
    length=res=0.
    for t in b.GetTracks():
        via=isinstance(t,VIA)
        if via:
            require(t.GetViaType()==k.VIATYPE_THROUGH,'special via')
            require(not any(p.HitTest(t.GetPosition(),t.GetDrillValue()//2) for p in paste),'drill in paste screen')
            geom=(t.GetDrillValue(),t.GetWidth(k.F_Cu),t.GetWidth(k.B_Cu))
        else:
            require(t.GetClass()=='PCB_TRACK','unsupported arc')
            require(t.GetLayer() in (k.F_Cu,k.B_Cu) or t.GetNetname()=='/GND','inner signal')
            geom=(t.GetWidth(),)
        copper[(t.GetNetname(),t.GetClass(),t.GetLayer(),tuple(t.GetStart()),tuple(t.GetEnd()),geom,t.IsLocked())]+=1
        if t.GetNetname()==N:
            if via:limited+=1
            else:
                length+=t.GetLength()/1e6
                res+=t.GetLength()/t.GetWidth()*.01724/.035
    return (fp,zones,edge),copper,drc,opens,dict(joins=counts,opens=opens,findings=collections.Counter(v['type'] for v in data['violations']),VBUS_LIMITED=dict(mm=round(length,4),vias=limited,nominal_trace_milliohm=round(res,2)))
def drc(d,out):
    subprocess.run(['kicad-cli','pcb','drc','--refill-zones','--schematic-parity','--format','json','-o',str(out),str(pcb(d))],check=True)
    return catalog(d,out)
def guard(a,b,targets,probe):
    structure,old,issues,opens,_=a
    structure2,new,issues2,opens2,_=b
    require(structure==structure2,'placement, pad, outline or zone change')
    require(not issues2-issues,'new or displaced DRC findings')
    require(not opens2-opens,'new opens by net')
    require(all(t[0] in targets for t in new-old),'added copper outside scope')
    if probe:
        require(opens==opens2 and all(t[0] in targets for t in old-new),'unexpected probe change')
    else:
        require(not old-new,'existing track/via geometry changed')
        require(sum(opens2.values())<sum(opens.values()),'no progress')
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=['probe','audit','stage'])
    ap.add_argument('source',type=P,help='KiCad project directory')
    ap.add_argument('--net',action='append',default=[],help='ordinary signal only, exact hierarchical name')
    args=ap.parse_args()
    src=args.source.resolve()
    require(pcb(src).is_file(),'missing project')
    require(not any(f.is_symlink() for f in src.rglob('*')),'project contains symlinks')
    root=P(tempfile.mkdtemp(prefix='r6-check-',dir=str(src.parent)))
    print('Local output:',root,flush=True)
    original=root/'input'
    shutil.copytree(src,original)
    before=drc(original,root/'before.json')
    save(root/'before-summary.json',before[-1])
    if args.action=='audit':return
    d=root/'candidate'
    shutil.copytree(original,d)
    probe=args.action=='probe'
    targets={N,'/GND'} if probe else set(args.net)
    if probe:
        import sys
        subprocess.run([sys.executable,"-c","import r6,sys; r6.correction(r6.P(sys.argv[1]))",str(d)],cwd=P(__file__).resolve().parent,check=True,stdout=subprocess.DEVNULL)
    else:
        require(targets and targets<=set(before[3]),'specify open nets')
        allowed=set(json.loads((P(__file__).parent/'ordinary.json').read_text()))
        require(targets<=allowed,'outside Trial 01 bus/control list')
        cmd=['kelvin','pcb','autoroute',str(pcb(d))]
        for n in sorted(targets):cmd+=['--net',n]
        cmd+=['--check','full','--json','--max-seconds','180']
        save(root/'command.json',cmd)
        with (root/'stdout.json').open('w') as out,(root/'stderr.log').open('w') as err:
            subprocess.run(cmd,stdout=out,stderr=err,check=True)
    for f in original.rglob('*'):
        if f.is_file() and f.suffix in ('.kicad_sch','.kicad_pro','.kicad_dru'):
            require(sha(f)==sha(d/f.relative_to(original)),f.name+' changed')
    def stack(path):
        t=pcb(path).read_text()
        s=t.index('(stackup')
        return re.sub(r'\s+','',t[s:t.index('(pad_to_mask_clearance',s)])
    require(stack(original)==stack(d),'stackup changed or reformatted')
    after=drc(d,root/'after.json')
    guard(before,after,targets,probe)
    save(root/'review.json',dict(before=before[-1],after=after[-1],action=args.action,review_required=True))
    print('Comparison passed. Review only. No automatic transfer.',after[-1]['VBUS_LIMITED'])
if __name__=='__main__':main()
