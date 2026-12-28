"""Build only into a new folder. Source is the original ER11 release of the trial."""
import sys,hashlib,shutil,json,difflib
from pathlib import Path
src,out=map(Path,sys.argv[1:])
def board(p): return next(p.glob('*.kicad_pcb'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(board(src))=='dcac52dfe420949615c8411a18c4c8924783ded0cb413c402b62426732fa8b02'
assert not out.exists()
out.mkdir(parents=True)
d=out/'candidate'
shutil.copytree(src,d,ignore=shutil.ignore_patterns('*.kicad_prl','~*','*.lck','*-backups','*.bak','fp-info-cache'))
changes={
 'R37':('esp','CAT16-4702F4LF','CAT16-1002F4LF'),
 'R41':('esp','47k','10k'),
 'R102':('input','37.4k 0.1%','34.4k 0.1% 25ppm/K'),
 'R103':('input','10k 0.1%','10k 0.1% 25ppm/K'),
 'C117':('guard','220u 6.3V 6SVPC220M','100u 16V 16SVPC100M'),
 **{r:('guard','MIC2790H-04VD6-TR','HOLD MIC2790N-04VD6-TR') for r in ('U60','U90','U91')}}
diff=[]
for f in [board(d),d/'Phase1.kicad_sym']+[d/(k+'.kicad_sch') for k in ('input','guard','control','esp')]:
    old=s=f.read_text()
    for ref,(sheet,a,b) in changes.items():
        if f!=board(d) and f.name!=sheet+'.kicad_sch':continue
        i=s.index(f'(property "Reference" "{ref}"')
        j=s.index('(property "Value"',i)
        v=f'(property "Value" "{a}"'
        assert s.startswith(v,j),ref
        s=s[:j]+s[j:].replace(v,f'(property "Value" "{b}"',1)
    if f.name in ('Phase1.kicad_sym','guard.kicad_sch'):
        s=s.replace('MIC2790H','MIC2790_OD_REVIEW')
    if f.name=='input.kicad_sch':
        assert 'OVLO nominal 5.688V' in s
        s=s.replace('OVLO nominal 5.688V','OVLO nominal 5.328V')
    if f.name=='control.kicad_sch':
        a='Host monitor: 0.405V x 11 = 4.455V nominal trip; CT open = 20ms release delay. No host supply drawn for operation.'
        assert s.count(a)==1
        s=s.replace(a,'Host monitor 4.48 V nominal falling. CT 100 pF, release typ 1.05 ms. Amiga 5 V feeds 3V3_BUS via U95/D4/U96.')
    assert s!=old and 'MIC2790H' not in s
    f.write_text(s)
    diff.extend(difflib.unified_diff(old.splitlines(True),s.splitlines(True),'a/'+f.name,'b/'+f.name))
# Independently compare all bytes except the eight specified footprint value spans.
def normalise(data,which):
    for ref,vals in changes.items():
        start=data.index(f'(property "Reference" "{ref}"'.encode())
        j=data.index(b'(property "Value"',start)
        token=f'(property "Value" "{vals[which]}"'.encode()
        assert data.startswith(token,j)
        data=data[:j]+data[j+len(token):]
    return data
assert normalise(board(src).read_bytes(),1)==normalise(board(d).read_bytes(),2)
(out/'values.diff').write_text(''.join(diff))
(out/'changes.json').write_text(json.dumps(dict(source=digest(board(src)),trial=digest(board(d)),pcb_identical_except_values=True,changes=changes),indent=2)+'\n')
