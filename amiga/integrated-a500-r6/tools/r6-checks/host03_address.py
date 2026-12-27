"""Verify the 23 host-side address nets and list remaining internal joins."""
from pathlib import Path
import json,sys
import pcbnew as k
from r6 import sha,require

def audit(board,report):
    proof=json.loads(report.read_text())
    require(sha(board)==proof['candidate_sha256'],'wrong report')
    b=k.LoadBoard(str(board))
    pads={}
    for f in b.GetFootprints():
        for p in f.Pads():
            pads.setdefault(p.GetNetname(),[]).append(f.GetReference()+'.'+p.GetNumber())
    pins=[29,27,26,24,21,23,28,30,32,34,36,38,39,41,43,45,47,52,54,56,58,57,59]
    result={}
    for i,pin in enumerate(pins,1):
        n='/A500 socket and input buffers/AMIGA_A'+str(i)
        expected=[f'J40.{pin}',f'U{40+(i-1)//8}.{2+(i-1)%8}']
        require(sorted(pads[n])==expected and n not in proof['remaining'],n+' unexpected endpoints or open')
        result[n]=dict(pads=expected,opens=0)
    return dict(host=result,internal={n:dict(pads=sorted(pads[n]),opens=c) for n,c in proof['remaining'].items() if n.startswith('/Z_A') and n[4:].isdigit()})

if __name__=='__main__':
    print(json.dumps(audit(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
