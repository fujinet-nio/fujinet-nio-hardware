"""Read-only length, spacing, pin and ground-fill screen for USB PC 01."""
import pcbnew as k,sys,json,math
from usb_pc import P,M,LP,LM,G,NETS

def inspect(path,source):
    old=k.LoadBoard(source)
    ids={t.m_Uuid.AsString() for t in old.GetTracks()}
    b=k.LoadBoard(path)
    via=lambda t:isinstance(t,k.PCB_VIA)
    tracks=list(b.GetTracks())
    pair={P:M,M:P,LP:LM,LM:LP}
    vias=[t for t in tracks if via(t) and t.GetNetname() in NETS]
    ground=[t for t in tracks if via(t) and t.GetNetname()==G]
    zones={l:[z for z in b.Zones() if z.GetNetname()==G and z.IsOnLayer(l)] for l in (k.In1_Cu,k.In2_Cu)}
    assert all(zones.values())
    def mm(pt):return tuple(i/1e6 for i in pt)
    result={}
    for n in NETS:
        ts=[t for t in tracks if not via(t) and t.GetNetname()==n and t.m_Uuid.AsString() not in ids]
        assert ts and all(t.GetWidth()==200000 for t in ts)
        total=nom=outside=far=0.
        for t in ts:
            layer=t.GetLayer()
            plane=k.In1_Cu if layer==k.F_Cu else k.In2_Cu
            assert all(z.HasFilledPolysForLayer(plane) for z in zones[plane])
            x,y=mm(t.GetStart());u,v=mm(t.GetEnd())
            L=math.hypot(u-x,v-y)
            dx,dy=(u-x)/L,(v-y)/L
            lines=[]
            for q in tracks:
                if via(q) or q.GetLayer()!=layer or q.GetNetname()!=pair[n]:continue
                a,c=mm(q.GetStart());e,f=mm(q.GetEnd())
                if abs((e-a)*dy-(f-c)*dx)>1.e-5:continue
                if abs(abs((a-x)*dy-(c-y)*dx)-.35)>.005:continue
                lines.append(sorted(((a-x)*dx+(c-y)*dy,(e-x)*dx+(f-y)*dy)))
            steps=math.ceil(L/.02)
            for i in range(steps):
                s=L*(i+.5)/steps
                point=(x+s*dx,y+s*dy)
                total+=L/steps
                if any(l<=s<=r for l,r in lines):nom+=L/steps
                pos=k.VECTOR2I(*(round(z*1e6) for z in point))
                if not any(z.HitTestFilledArea(plane,pos) for z in zones[plane]):
                    outside+=L/steps
                    if all(math.dist(point,mm(j.GetPosition()))>.8 for j in vias):far+=L/steps
        result[n]=dict(length_mm=round(total,3),nominal_parallel_mm=round(nom,3),outside_ground_mm=round(outside,3),outside_ground_away_from_usb_vias_mm=round(far,3),
          nearest_ground_via_mm=[round(min(math.dist(mm(j.GetPosition()),mm(g.GetPosition())) for g in ground),3) for j in vias if j.GetNetname()==n])
    pads={}
    for f in b.GetFootprints():
        for pad in f.Pads():
            name=pad.GetNetname()
            if name.endswith(('_DP','_DM')):pads.setdefault(name,{})[f.GetReference()+'.'+pad.GetNumber()]=mm(pad.GetPosition())
    assert len(pads)==12
    return dict(metrics=result,usb_pads_mm=pads)
if __name__=='__main__':print(json.dumps(inspect(*sys.argv[1:]),indent=2))
