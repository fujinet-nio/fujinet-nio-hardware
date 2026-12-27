#!/usr/bin/python3
"""Build a control review copy. The source tree is never written."""
from pathlib import Path
from collections import Counter
import argparse, shutil, subprocess, tempfile, sys, math, re
import r6
from control import NETS,SEED
from r6 import require, sha, pcb

def stack(board):
    t=board.read_text()
    return re.sub(r'\s+', '', t[t.index('(stackup'):t.index('(pad_to_mask_clearance')])

def metrics(copper):
    data={}
    for n in NETS:
        rows=[r for r in copper.elements() if r[0]==n]
        data[n]={'vias':sum(r[1]=='PCB_VIA' for r in rows),
                 'mm':round(sum(math.dist(r[3],r[4]) for r in rows)/1e6,4)}
    return dict(by_net=data, vias=sum(r[1]=='PCB_VIA' for r in copper.elements()))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path)
    ap.add_argument('--out',type=Path,help='Parent of new review folder, outside source')
    arg=ap.parse_args()
    src=arg.source.resolve()
    require(sha(pcb(src))==SEED,'Expected usb-rp-01 candidate board')
    require(not any(f.is_symlink() for f in src.rglob('*')),'No symlinks in source')
    out=(arg.out or src.parent).resolve()
    require(not out.is_relative_to(src),'Use an output parent outside source')
    out.mkdir(parents=True,exist_ok=True)
    root=Path(tempfile.mkdtemp(prefix='control-',dir=out))
    print('Review only:',root,flush=True)
    base=root/'input'
    dest=root/'candidate'
    for d in (base,dest):
        shutil.copytree(src,d,ignore=shutil.ignore_patterns('*.kicad_prl','*.lck','~*'))
    before=r6.drc(base,root/'before.json')
    require(before[-1]['joins']==51,'Expected 51 baseline opens')
    subprocess.run([sys.executable,'-c','import control as m,sys; m.edit(m.Path(sys.argv[1]))',str(dest)],
                   check=True,cwd=Path(__file__).resolve().parent,stdout=subprocess.DEVNULL)
    subprocess.run(['kicad-cli','pcb','drc','--refill-zones','--save-board','--schematic-parity',
                    '--format','json','-o',str(root/'refill.json'),str(pcb(dest))],check=True)
    after=r6.drc(dest,root/'after.json')
    for p in base.rglob('*'):
        if p.is_file() and p.suffix in ('.kicad_sch','.kicad_pro','.kicad_dru'):
            require(sha(p)==sha(dest/p.relative_to(base)),p.name+' changed')
    require(sha(pcb(src))==SEED and stack(pcb(base))==stack(pcb(dest)),'input or stackup change')
    require(before[0]==after[0],'placement, edge or zone change')
    require(before[2]==after[2],'DRC identity change')
    targets={'/BUS_DISABLE','/Hardware bus interlocks/LO_ACTIVE','/Hardware bus interlocks/CYCLE_OK',
             '/Hardware bus interlocks/DATA_VALID','/USB routing and physical recovery/FLASH_ESP','/RUN_MODE'}
    fixed=before[3]-after[3]
    require(fixed==Counter(targets) and not after[3]-before[3],'unexpected connectivity delta')
    delta=[]
    for added,removed in ((after,before),(before,after)):
        diff=added[1]-removed[1]
        require(all(not t[-1] for t in diff),'locked copper change')
        delta.append(Counter(t[0] for t in diff.elements()))
    require(set(delta[0])==targets|{'/Z_READ','/Hardware bus interlocks/HI_ACTIVE'},'additions')
    require(delta[1]==Counter({'/GND':1,'/Z_READ':4,'/Hardware bus interlocks/HI_ACTIVE':3}),'removals')
    report=dict(source_sha256=SEED,candidate_sha256=sha(pcb(dest)),before=metrics(before[1]),after=metrics(after[1]),
                kicad=subprocess.check_output(['kicad-cli','version'],text=True).strip(),
                fixed=fixed,added_items=delta[0],removed_items=delta[1],remaining=after[3],joins=after[-1]['joins'],
                drc_after=after[-1]['findings'],parity_errors=0,review_only=True)
    r6.save(root/'control-check.json',report)
    print('Passed comparison. Review only. No automatic transfer.')
if __name__=='__main__':main()
