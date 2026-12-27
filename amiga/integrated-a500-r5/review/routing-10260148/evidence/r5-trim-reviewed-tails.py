import pcbnew as p,os,json
from pathlib import Path
f=Path('repos/fujinet-nio-hardware/amiga/integrated-a500-r5/review/routing-10260148/candidate/integrated-a500-r5.kicad_pcb');b=p.LoadBoard(str(f));chains=[[(60.9,43.08995),(60.9,38.59896),(60.57604,38.275),(60.12396,38.275),(59.02292,39.37604),(58.51749,39.37604),(56.64449,37.50304)],[(76.25622,57.11476),(76.425,57.28355),(76.425,58.61495),(81.64863,63.83858)]];edges=[(a,z) for chain in chains for a,z in zip(chain,chain[1:])];ids={'79ddb016-4974-47d7-bc4c-da875d9db327','82253cf3-cb70-4c63-b095-a5cbba8d7a40'};removed=[]
def xy(v):return(p.ToMM(v.x),p.ToMM(v.y))
def close(a,z):return abs(a[0]-z[0])<.0001 and abs(a[1]-z[1])<.0001
for t in list(b.GetTracks()):
 if isinstance(t,p.PCB_VIA):continue
 a,z=xy(t.GetStart()),xy(t.GetEnd());uid=t.m_Uuid.AsString()
 if uid in ids or (t.GetNetname()=='/HOST_RESET_N' and any((close(a,x) and close(z,y)) or (close(a,y) and close(z,x)) for x,y in edges)):
  removed.append({'uuid':uid,'net':str(t.GetNetname()),'start':a,'end':z,'length_mm':p.ToMM(t.GetLength())});b.Remove(t)
p.SaveBoard(str(f),b);(f.parent.parent/'evidence/trimmed-tails.json').write_text(json.dumps(removed,indent=2));print('removed',len(removed),'tracks;',round(sum(x['length_mm'] for x in removed),3),'mm',flush=True);os._exit(0)
