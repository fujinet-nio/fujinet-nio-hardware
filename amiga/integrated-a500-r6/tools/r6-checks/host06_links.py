"""Walk native track/via adjacency from the RP to identify the missing branches."""
import sys,json,pcbnew as k
from r6 import require

def links(path):
    board=k.LoadBoard(path)
    board.BuildConnectivity()
    conn=board.GetConnectivity()
    result={}
    for i in range(19,24):
        name=f"/Z_A{i}"
        start=board.FindFootprintByReference("U20").FindPadByNumber(str(i))
        require(start.GetNetname()==name,"U20 pin mismatch")
        queue=[start]
        visited=set()
        pads=set()
        while queue:
            item=queue.pop()
            key=item.m_Uuid.AsString()
            if key in visited:continue
            visited.add(key)
            require(item.GetNetname()==name,"foreign copper")
            if isinstance(item,k.PAD):
                pads.add(item.GetParentFootprint().GetReference()+"."+item.GetNumber())
            queue.extend(conn.GetConnectedTracks(item))
            queue.extend(conn.GetConnectedPads(item))
        allpads={f.GetReference()+"."+p.GetNumber() for f in board.GetFootprints()
                 for p in f.Pads() if p.GetNetname()==name}
        require(pads==({f"U20.{i}",f"U42.{35-i}"}|({f"U66.{24-i}"} if i in (19,22,23) else set())) and len(allpads)==3,name+" unexpected endpoints")
        result[name]=dict(connected=sorted(pads),outstanding=sorted(allpads-pads))
    return result
if __name__=='__main__':print(json.dumps(links(sys.argv[1]),indent=2))
