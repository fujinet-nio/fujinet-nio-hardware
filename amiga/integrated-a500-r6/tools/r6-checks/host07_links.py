"""Verify the two separate copper networks on each address line."""
import sys,json,pcbnew as k
from r6 import require

def links(path):
    board=k.LoadBoard(path)
    board.BuildConnectivity()
    conn=board.GetConnectivity()
    result={}
    rp=[78,79,80,1,2,3,4,6,7,8,9,11,12,13,14,16,17,18,19,20,21,22,23]
    edge=[29,27,26,24,21,23,28,30,32,34,36,38,39,41,43,45,47,52,54,56,58,57,59]
    taps={19:"U66.5",20:"U64.3",21:"U66.13",22:"U66.2",23:"U66.1"}
    for i,(pin,contact) in enumerate(zip(rp,edge),1):
      bank,bit=divmod(i-1,8)
      for host in (True,False):
        if host:
            name=f"/A500 socket and input buffers/AMIGA_A{i}"
            ref,num="J40",contact
            expected={f"J40.{contact}",f"U{40+bank}.{2+bit}"}
        else:
            name=f"/Z_A{i}"
            ref,num="U20",pin
            expected={f"U20.{pin}",f"U{40+bank}.{18-bit}"}
            if i in taps:
                expected.add(taps[i])
        start=board.FindFootprintByReference(ref).FindPadByNumber(str(num))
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
        require(pads==allpads==expected,name+" unexpected or missing pads")
        result[name]=dict(connected=sorted(pads),outstanding=sorted(allpads-pads))
    return result
if __name__=='__main__':print(json.dumps(links(sys.argv[1]),indent=2))
