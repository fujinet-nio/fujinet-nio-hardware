"""Check 3V3 pad membership and plane fill at both ends of removed ground links."""
import json,sys
import pcbnew as k
from r6 import require

def check(path):
    board=k.LoadBoard(path)
    board.BuildConnectivity()
    conn=board.GetConnectivity()
    start=board.FindFootprintByReference("C125").FindPadByNumber("1")
    seen=set()
    queue=[start]
    while queue:
        item=queue.pop()
        key=item.m_Uuid.AsString()
        if key in seen:continue
        seen.add(key)
        require(item.GetNetname()=="/3V3","unexpected copper")
        queue.extend(conn.GetConnectedTracks(item))
        queue.extend(conn.GetConnectedPads(item))
    expected=[p for p in board.GetPads() if p.GetNetname()=="/3V3"]
    missing=[p.GetParentFootprint().GetReference()+"."+p.GetNumber() for p in expected if p.m_Uuid.AsString() not in seen]
    require(not missing,str(missing))
    result=[]
    for x,y in [(56.8,58.8),(56.8,61.2),(55.15,53.025),(53.75,64.35),(43.225,77.02),(40.39,81.72)]:
        pt=k.VECTOR2I(round(x*1e6),round(y*1e6))
        hits=[any(z.GetNetname()=="/GND" and z.IsOnLayer(l) and z.HitTestFilledArea(l,pt) for z in board.Zones()) for l in [k.In1_Cu,k.In2_Cu]]
        require(all(hits),str((x,y,hits)))
        result.append(dict(x=x,y=y,inner_ground=hits))
    return dict(pads_reached=len(expected),missing=missing,ground=result)
if __name__=="__main__":print(json.dumps(check(sys.argv[1]),indent=2))
