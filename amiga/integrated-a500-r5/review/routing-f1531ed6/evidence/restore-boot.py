import pcbnew as p,os
from pathlib import Path
f=Path('repos/fujinet-nio-hardware/amiga/integrated-a500-r5/review/routing-f1531ed6/candidate/integrated-a500-r5.kicad_pcb');b=p.LoadBoard(str(f));a=p.LoadBoard('repos/fujinet-nio-hardware/amiga/integrated-a500-r5/review/routing-2c269d3b/candidate/integrated-a500-r5.kicad_pcb');selected={'/Z_AS_N','/RP_BOOT_N'};old=list(b.GetTracks());locks={t.m_Uuid.AsString():t.IsLocked() for t in old};adds=[]
for t in a.GetTracks():
 if t.GetNetname() not in selected:continue
 u=p.Cast_to_PCB_VIA(p.Cast_to_BOARD_ITEM(t.Clone())) if isinstance(t,p.PCB_VIA) else p.Cast_to_PCB_TRACK(p.Cast_to_BOARD_ITEM(t.Clone()));u.SetLocked(locks.get(t.m_Uuid.AsString(),False));adds.append((str(t.GetNetname()),u))
for t in old:
 if t.GetNetname() in selected:b.Remove(t)
for name,t in adds:b.Add(t);t.SetNet(b.FindNet(name))
p.SaveBoard(str(f),b);print('restored baseline AS and flash chip-select copper',len(adds),flush=True);os._exit(0)
