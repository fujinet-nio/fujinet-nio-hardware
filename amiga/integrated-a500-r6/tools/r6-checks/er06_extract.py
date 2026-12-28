"""KiCad 10. Outer copper in mm for two R6 rails."""
import pcbnew as k,sys,hashlib,json,pathlib
path=pathlib.Path(sys.argv[1])
b=k.LoadBoard(str(path))
def xy(p):return [i/1e6 for i in p]
out=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),rails={})
for name in ('/3V3','/RP2350B and support/RP_DVDD'):
    assert not any(z.GetNetname()==name for z in b.Zones())
    data=dict(polys=[],pads={},vias=[])
    out['rails'][name.split('/')[-1]]=data
    for t in list(b.GetTracks())+list(b.GetPads()):
        if t.GetNetname()!=name:continue
        if isinstance(t,k.PCB_VIA):
            assert t.GetViaType()==k.VIATYPE_THROUGH
            data['vias'].append([*xy(t.GetPosition()),t.GetWidth(k.F_Cu)/1e6,t.GetDrillValue()/1e6])
            continue
        layer=t.GetLayer()
        assert layer in (k.F_Cu,k.B_Cu)
        if isinstance(t,k.PAD):
            if t.GetAttribute()!=k.PAD_ATTRIB_SMD:
                assert xy(t.GetDrillSize())==[1.,1.]
                data["vias"].append([*xy(t.GetPosition()),1.7,1.0])
                layer=k.F_Cu
            data['pads'][t.GetParentFootprint().GetReference()+'.'+t.GetNumber()]=[int(layer==k.B_Cu),*xy(t.GetPosition())]
        poly=k.SHAPE_POLY_SET()
        t.TransformShapeToPolygon(poly,layer,0,1000,k.ERROR_INSIDE)
        assert poly.OutlineCount()==1 and not poly.HoleCount(0)
        line=poly.Outline(0)
        data['polys'].append([int(layer==k.B_Cu),[xy(line.CPoint(i)) for i in range(line.PointCount())]])
        if isinstance(t,k.PAD) and t.GetAttribute()!=k.PAD_ATTRIB_SMD:data["polys"].append([1,data["polys"][-1][1]])
import heapq,math,collections
graph=collections.defaultdict(list)
vias=set()
for t in b.GetTracks():
    if t.GetNetname()!='/GND':continue
    a,c=tuple(t.GetStart()),tuple(t.GetEnd())
    if isinstance(t,k.PCB_VIA):vias.add(a)
    elif t.GetLayer()==k.F_Cu:
        graph[a].append(c)
        graph[c].append(a)
out['returns']={}
for ref in ('C37','C39','C38'):
    p=b.FindFootprintByReference(ref).FindPadByNumber('2')
    assert p.GetNetname()=='/GND'
    queue=[(0,[tuple(p.GetPosition())])]
    seen=set()
    while queue:
        dist,path=heapq.heappop(queue)
        pos=path[-1]
        if pos in vias:break
        if pos in seen:continue
        seen.add(pos)
        for v in graph[pos]:heapq.heappush(queue,(dist+math.dist(v,pos),path+[v]))
    else:raise ValueError(ref)
    out['returns'][ref]=dict(mm=dist/1e6,path=list(map(xy,path)),planes=[any(z.GetNetname()=='/GND' and z.IsOnLayer(l) and z.HitTestFilledArea(l,k.VECTOR2I(*pos)) for z in b.Zones()) for l in (k.In1_Cu,k.In2_Cu)])
print(json.dumps(out))
