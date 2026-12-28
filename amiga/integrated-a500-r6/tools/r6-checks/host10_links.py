"""Verify copper connectivity across the remaining control nets."""
import sys,json,pcbnew as k
from r6 import require

def links(path):
    board=k.LoadBoard(path)
    board.BuildConnectivity()
    conn=board.GetConnectivity()
    result={}
    for name in ['/ACK_REQ', '/Z_READ', '/Z_UDS_N']:
        pads_for_net = [pad for pad in board.GetPads() if pad.GetNetname() == name]
        require(len(pads_for_net) >= 2, name + " has too few pads")
        start = pads_for_net[0]
        require(start and start.GetNetname()==name,name+" pin mismatch")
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
        require(pads==allpads,name+" unexpected or missing pads")
        result[name]=dict(connected=sorted(pads),outstanding=sorted(allpads-pads))
    return result
if __name__=='__main__':print(json.dumps(links(sys.argv[1]),indent=2))
