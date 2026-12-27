#!/usr/bin/python3
"""Build a usb_rp review copy. The source tree is never written."""
from pathlib import Path
from collections import Counter
import argparse, shutil, subprocess, tempfile, sys, math, re
import r6
from usb_rp import G,V,NETS,SEED,P,M,A,H,FR,FE,PU,D,BD,HI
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
    require(sha(pcb(src))==SEED,'Expected usb-pc-01 candidate board')
    require(not any(f.is_symlink() for f in src.rglob('*')),'No symlinks in source')
    out=(arg.out or src.parent).resolve()
    require(not out.is_relative_to(src),'Use an output parent outside source')
    out.mkdir(parents=True,exist_ok=True)
    root=Path(tempfile.mkdtemp(prefix='usb_rp-',dir=out))
    print('Review only:',root,flush=True)
    base=root/'input'
    dest=root/'candidate'
    for d in (base,dest):
        shutil.copytree(src,d,ignore=shutil.ignore_patterns('*.kicad_prl','*.lck','~*'))
    before=r6.drc(base,root/'before.json')
    require(before[-1]['joins']==55,'Expected 55 baseline opens')
    subprocess.run([sys.executable,'-c','import usb_rp as m,sys; m.edit(m.Path(sys.argv[1]))',str(dest)],
                   check=True,cwd=Path(__file__).resolve().parent,stdout=subprocess.DEVNULL)
    subprocess.run(['kicad-cli','pcb','drc','--refill-zones','--save-board','--schematic-parity',
                    '--format','json','-o',str(root/'refill.json'),str(pcb(dest))],check=True)
    after=r6.drc(dest,root/'after.json')
    for p in base.rglob('*'):
        if p.is_file() and p.suffix in ('.kicad_sch','.kicad_pro','.kicad_dru'):
            require(sha(p)==sha(dest/p.relative_to(base)),p.name+' changed')
    require(sha(pcb(src))==SEED and stack(pcb(base))==stack(pcb(dest)),'input or stackup change')
    a,b=before[0],after[0]
    require(a[1:]==b[1:] and len(a[0])==len(b[0]),'zones, edges or footprint count')
    moves={'R22':57000000,'R23':54820000}
    require({u[1] for u,v in zip(a[0],b[0]) if u!=v}==set(moves),'unexpected placement changes')
    for u,v in zip(a[0],b[0]):
        if u==v:continue
        x=moves[u[1]]
        require(v[:3]==u[:3] and v[3:5]==((x,73000000),-90) and v[5:7]==u[5:7],'resistor identity')
        require(v[7]==[(num,n,(x,72175000 if num=='1' else 73825000),size) for num,n,pos,size in u[7]],'resistor pads')
    removed=before[2]-after[2]
    require(not after[2]-before[2] and sum(removed.values())==3 and all('silk_overlap' in k for k in removed),'unexpected DRC change')
    fixed=before[3]-after[3]
    require(fixed==Counter({P:1,M:1,A:1,H:1}) and not after[3]-before[3],'unexpected connectivity delta')

    delta=[]
    for added,removed in ((after,before),(before,after)):
        diff=added[1]-removed[1]
        require(all(not t[-1] for t in diff),'locked copper change')
        delta.append(Counter(t[0] for t in diff.elements()))
    require(set(delta[0])|set(delta[1])==set(NETS)|{G,V,FR,PU,HI,"/AMIGA_D15","/Z_CFGIN_N","/RX_HI_N","/IRQ_REQ","/BUS_READY"},'unexpected copper change')
    report=dict(source_sha256=SEED,candidate_sha256=sha(pcb(dest)),before=metrics(before[1]),after=metrics(after[1]),
                kicad=subprocess.check_output(['kicad-cli','version'],text=True).strip(),
                fixed=fixed,added_items=delta[0],removed_items=delta[1],remaining=after[3],joins=after[-1]['joins'],
                moved_mm={'R22':[57,73],'R23':[54.82,73]},drc_after=after[-1]['findings'],parity_errors=0,review_only=True)
    r6.save(root/'usb_rp-check.json',report)
    print('Passed comparison. Review only. No automatic transfer.')
if __name__=='__main__':main()
