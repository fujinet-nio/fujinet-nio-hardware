"""Local grid screen for decoder escapes. A search guide, never a DRC proof."""
import json,sys,collections
import pcbnew as k

def screen(board,ref,pin):
    pad=board.FindFootprintByReference(ref).FindPadByNumber(str(pin))
    centre=pad.GetPosition()
    net=pad.GetNetname()
    items=[t for t in list(board.GetTracks())+list(board.GetPads())
           if t.HitTest(centre,4000000)]
    front=[t for t in items if t.IsOnLayer(k.F_Cu) and t.GetNetname()!=net]
    labels=collections.Counter()
    def search(ignore):
        seen=set()
        queue=[(0,0)]
        while queue:
            x,y=queue.pop()
            if (x,y) in seen:continue
            seen.add((x,y))
            pt=k.VECTOR2I(centre.x+x*25000,centre.y+y*25000)
            hits=[t.GetNetname() for t in front if (isinstance(t,k.PAD) or t.GetNetname()!=ignore) and t.HitTest(pt,187500)]
            if hits:
                if ignore is None:labels.update(hits)
                continue
            if max(abs(x),abs(y))==80:return 'front reaches window'
            if not any((isinstance(t,k.PAD) or t.GetNetname()!=ignore) and t.HitTest(pt,350000) for t in items):
                return 'possible via'
            queue.extend((x+i,y+j) for i in (-1,0,1) for j in (-1,0,1) if i or j)
        return None
    outcome=search(None)
    changes={}
    if not outcome:
        for name in sorted(labels):
            test=search(name)
            if test:changes[name]=test
    return dict(net=net,local_exit=outcome,front_boundary=sorted(labels) if not outcome else [],
                hypothetical_track_and_via_omissions=changes)

if __name__=='__main__':
    board=k.LoadBoard(sys.argv[1])
    print(json.dumps({f'{r}.{p}':screen(board,r,p) for r,p in
                      [('U66',1),('U66',2),('U66',13),('U64',3)]},indent=2))
