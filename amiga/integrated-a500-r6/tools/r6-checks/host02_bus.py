"""List pad membership of both data buses and cross-check their KiCad open counts."""
import sys,json
from pathlib import Path
import pcbnew as k
from r6 import require,sha

def audit(board,report):
    proof=json.loads(report.read_text())
    require(proof['candidate_sha256']==sha(board),'report does not match board')
    pcb=k.LoadBoard(str(board))
    result={}
    for i in range(16):
        for prefix in ('/Z_D','/AMIGA_D'):
            name=prefix+str(i)
            pads={f.GetReference()+'.'+p.GetNumber() for f in pcb.GetFootprints()
                  for p in f.Pads() if p.GetNetname()==name}
            refs={p.split('.')[0] for p in pads}
            expected={'U44','U46'} if i<8 else {'U45','U47'}
            expected.add('J40' if prefix=='/AMIGA_D' else 'U20')
            require(refs==expected and len(pads)==3,name+' unexpected endpoints '+str(pads))
            require(not proof['remaining'].get(name,0),name+' open')
            result[name]=dict(pads=sorted(pads),opens=0)
    return result

if __name__=='__main__':
    print(json.dumps(audit(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
