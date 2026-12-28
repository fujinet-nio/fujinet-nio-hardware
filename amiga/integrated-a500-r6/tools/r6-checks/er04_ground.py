"""Verify the two short ground links, their vias and the adjacent filled zones."""
import json,sys,pcbnew as k
from r6 import require
def check(path):
    b=k.LoadBoard(path)
    b.BuildConnectivity()
    conn=b.GetConnectivity()
    result={}
    for ref,num,x,y in [('U93','4',78.55,20.75),('R115','2',76.35,22.625)]:
        pad=b.FindFootprintByReference(ref).FindPadByNumber(num)
        require(pad.GetNetname()=='/GND',ref)
        pos=(round(x*1e6),round(y*1e6))
        tracks=[t for t in conn.GetConnectedTracks(pad) if not isinstance(t,k.PCB_VIA)
                and t.GetLayer()==k.F_Cu and t.GetNetname()=='/GND'
                and {tuple(t.GetStart()),tuple(t.GetEnd())}=={tuple(pad.GetPosition()),pos}]
        require(len(tracks)==1,'direct ground trace '+ref)
        vias=[t for t in b.GetTracks() if isinstance(t,k.PCB_VIA)
              and tuple(t.GetPosition())==pos and t.GetNetname()=='/GND']
        require(len(vias)==1 and vias[0].GetViaType()==k.VIATYPE_THROUGH,'ground via '+ref)
        hits=[]
        for layer in (k.In1_Cu,k.In2_Cu):
            hits.append(any(z.GetNetname()=='/GND' and z.IsOnLayer(layer) and
                z.HitTestFilledArea(layer,vias[0].GetPosition()) for z in b.Zones()))
        require(all(hits),'missing ground fill '+ref)
        result[ref+'.'+num]=dict(via_mm=[x,y],trace_mm=tracks[0].GetLength()/1e6,
                                width_mm=tracks[0].GetWidth()/1e6,inner_ground=hits)
    return result
if __name__=='__main__':print(json.dumps(check(sys.argv[1]),indent=2))
