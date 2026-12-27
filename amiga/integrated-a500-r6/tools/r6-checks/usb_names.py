#!/usr/bin/python3
"""Copy-only USB net alias test. No routing, no edits to source files."""
from r6 import *
import sys
src=P(sys.argv[1]).resolve()
require(sha(pcb(src))=="994a2ca86f55076a0a93a2bdfbfef6e5ae2480f98aa787d4084f0cf061de9989","Expected Trial 01 checked project")
require(not any(p.is_symlink() for p in src.rglob('*')),'project contains symlinks')
root=P(tempfile.mkdtemp(prefix="r6-usb-names-",dir=str(src.parent)))
d=root/'candidate'
print('Local output',root,flush=True)
shutil.copytree(src,d)
names=['ESP_USB','RP_USB','PC','ESP','RP','LINK']
plan={}
for path in d.iterdir():
    if path.suffix not in ['.kicad_pcb','.kicad_sch','.kicad_pro']:continue
    orig=path.read_bytes()
    changes=[]
    for prefix in names:
        a=(prefix+'_DM"').encode()
        z=(prefix+'_DN"').encode()
        # Only rename exact short labels or final components of hierarchical names.
        for leader in [b'"',b'/']:
            require(leader+z not in orig,'alias collision')
            if leader+a in orig:changes.append((leader+a,leader+z))
    work=orig
    for a,z in changes:work=work.replace(a,z)
    back=work
    for a,z in changes:back=back.replace(z,a)
    require(back==orig,'round trip failed')
    if changes:path.write_bytes(work)
    plan[path.name]=len(changes)
classes=json.loads((d/(BASE+'.kicad_pro')).read_text())['net_settings']['netclass_assignments']
pairs={s:s[:-1]+'N' for s in classes if s.endswith('_DP')}
require(len(pairs)==6 and all(classes[s]==classes.get(q)==['USB90_F_In1'] for s,q in pairs.items()),'pair class mismatch')
def pinmap(board):
    b=k.LoadBoard(str(board))
    return {(f.GetReference(),p.m_Uuid.AsString(),p.GetNumber()):str(p.GetNetname()) for f in b.GetFootprints() for p in f.Pads()}
before=pinmap(pcb(src))
after=pinmap(pcb(d))
aliases={q[:-1]+'M':q for q in pairs.values()}
require({p:aliases.get(n,n) for p,n in before.items()}==after,'unexpected pad change')
require(set(aliases.values())<=set(after.values()),'missing net')
result=drc(d,root/'drc.json')
save(root/'usb-check.json',dict(pairs=pairs,changed_files=[p for p in plan if plan[p]],pads_checked=len(before),parity=0,summary=result[-1]))
print(result[-1]['joins'],len(pairs),len(before))
