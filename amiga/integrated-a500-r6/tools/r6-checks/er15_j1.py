"""Unapproved trial. No rule edits. Generate separately from the silk-only copy."""
import sys,hashlib,re,shutil,json
from pathlib import Path
src,d,lib=map(Path,sys.argv[1:])
shutil.copytree(src,d,ignore=shutil.ignore_patterns('*.kicad_prl','~*','*.lck','*-backups','*.bak','fp-info-cache'))
old='Connector_USB:'+lib.stem
name='USB4105_R6_chamfer_trial'
new='candidate:'+name
def relief(s):
 for pad,side in [('A1','right'),('B12','right'),('A12','left'),('B1','left')]:
  i=s.index(f'(pad "{pad}" smd roundrect')
  j=s.index('(uuid ',i)
  a=s[i:j]
  assert '(size 0.6 1.15)' in a and '(roundrect_rratio 0.25)' in a
  indent=a.split('\n')[-1]
  a=a.replace('(roundrect_rratio 0.25)',f'(roundrect_rratio 0.25)\n{indent}(chamfer_ratio 0.5)\n{indent}(chamfer bottom_{side})')
  s=s[:i]+a+s[j:]
 return s
f=next(d.glob('*.kicad_pcb'))
s=f.read_text()
assert s.count(old)==1
i=s.index('(footprint "'+old+'"')
j=s.index('\n\t)',i)
f.write_text(s[:i]+relief(s[i:j].replace(old,new))+s[j:])
(d/'candidate.pretty'/(name+'.kicad_mod')).write_text(relief(lib.read_text().replace('(footprint "'+lib.stem+'"','(footprint "'+name+'"')))
u=d/'usb.kicad_sch'
assert u.read_text().count(old)==1
u.write_text(u.read_text().replace(old,new))
