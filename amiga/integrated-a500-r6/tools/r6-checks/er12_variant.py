"""Create a disposable SD pull-up and monitor annotation variant next to ER11."""
import sys,shutil,hashlib,difflib
from pathlib import Path
src=Path(sys.argv[1]).resolve()
dest=src.parent/sys.argv[2]
assert dest.parent==src.parent and not dest.exists()
assert hashlib.sha256(next(src.glob('*.kicad_pcb')).read_bytes()).hexdigest()=='dcac52dfe420949615c8411a18c4c8924783ded0cb413c402b62426732fa8b02'
shutil.copytree(src,dest)
for f in [dest/'esp.kicad_sch',next(dest.glob('*.kicad_pcb')),dest/'control.kicad_sch']:
    old=new=f.read_text()
    if f.name.startswith('control'):
        a='Host monitor: 0.405V x 11 = 4.455V nominal trip; CT open = 20ms release delay. No host supply drawn for operation.'
        assert new.count(a)==1
        new=new.replace(a,'Host monitor 4.48 V nominal falling. CT 100 pF, release typ 1.05 ms. Amiga 5 V feeds 3V3_BUS via U95/D4/U96.')
    else:
        for ref,before,after in [('R37','CAT16-4702F4LF','CAT16-1002F4LF'),('R41','47k','10k')]:
            i=new.index(f'(property "Reference" "{ref}"')
            j=new.index('(property "Value"',i)
            a=f'(property "Value" "{before}"'
            assert new.startswith(a,j)
            new=new[:j]+new[j:].replace(a,f'(property "Value" "{after}"',1)
    f.write_text(new)
    print(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),'a/'+f.name,'b/'+f.name)),end='')
