import sys,json,pcbnew as k
from pathlib import Path
b=k.LoadBoard(sys.argv[1])
out=Path(sys.argv[2])
def xy(p):return [round(i/1e6,5) for i in p]
nets='SD_CLK SD_CLK_CARD SD_CS SD_MOSI SD_MISO SD_DAT1 SD_DAT2 Z_AS_N WAIT_SINK GUARD_OK_RAW HOST_SENSE MAIN_SENSE BUS_SENSE'.split()
tracks=[[t.GetNetname().split('/')[-1],int(t.GetLayer()==k.B_Cu),xy(t.GetStart()),xy(t.GetEnd())] for t in b.GetTracks() if t.GetNetname().split('/')[-1] in nets and not isinstance(t,k.PCB_VIA)]
refs='U30 R36 R37 R41 J30 U60 U90 U91 R116 U92 U64 U42 U20 U93 U71'.split()
pts={f.GetReference():xy(f.GetPosition()) for f in b.GetFootprints() if f.GetReference() in refs}
(out/'plot.json').write_text(json.dumps(dict(pts=pts,tracks=tracks)))
print(pts)
