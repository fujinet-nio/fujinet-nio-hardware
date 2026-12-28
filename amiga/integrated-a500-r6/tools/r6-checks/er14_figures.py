import sys,json
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
d=Path(sys.argv[1])
p=json.loads((d/'plot.json').read_text())
r=json.loads((d/'screen.json').read_text())['nets']
navy,teal,orange,blue='#122f48','#00796b','#c64a1b','#3558b0'
plt.rcParams.update({'text.color':navy,'font.size':11,'axes.edgecolor':'#cedbe5','xtick.color':navy,'ytick.color':navy})
def setup(n,title,sub,box):
 global f,a
 f=plt.figure(figsize=(12,6.3))
 f.text(.05,.92,'ER '+str(n)+'    /    '+title,size=20,weight='bold')
 f.text(.05,.864,sub,size=12)
 a=f.add_axes(box)
 a.set_aspect('equal')
 a.set_facecolor('#f2f6f8')
 a.tick_params(labelsize=9)
def traces(ns):
 for n,l,u,v in p['tracks']:
    if n in ns:a.plot(*zip(u,v),lw=2.2 if not l else 1.6,color=ns[n],ls='--' if l else '-')
def label(ns):
 for n in ns.split():
    a.text(*p['pts'][n],n,ha='center',va='center',fontsize=9,weight='bold',bbox=dict(fc='white',ec='#cad6de',pad=2))
def notes(x,rows,step=.135):
 for i,(h,t) in enumerate(rows):
    y=.75-i*step
    f.text(x,y,h,size=13,weight='bold',color=teal)
    f.text(x,y-.047,t,size=11,va='top',linespacing=1.36)
def finish(i):
 f.savefig(d/f'R6-ER{i}.png',dpi=160)
 plt.close(f)
setup(12,'ESP32-S3 and microSD','ER11 board coordinates in mm   •   Solid front tracks, dashed back tracks   •   Selected nets only',[.04,.09,.38,.71])
a.set(xlim=(-27,24),ylim=(71,4))
a.add_patch(Rectangle((-26.75,6),21,48,fc='#d7ece7',ec=teal,ls='--'))
a.axvline(-6,color=navy)
a.add_patch(Rectangle((-11.75,21),25.5,18,fc='white',ec=navy))
a.add_patch(Rectangle((-11.75,21),6,18,fc='#87c9b2'))
a.text(-20,30,'RF rule',ha='center',color=teal,weight='bold')
traces(dict(SD_CLK=orange,SD_CLK_CARD=orange,SD_MOSI=blue,SD_MISO=teal,SD_CS=navy))
label('U30 J30 R36 R37 R41')
notes(.46,[('Antenna  /  left edge','5.75 mm projects beyond the PCB. Check the case,\nmetalwork and LED leads in the final assembly.'),('Clock  /  orange','GPIO12 to R36 is 2.19 mm. From the 33 Ω resistor\nto J30 the track runs 32.64 mm with two vias.'),('Data and select','Blue MOSI, green MISO, navy chip select.\nThe card detect switch has no firmware connection.'),('Pull-ups  /  reviewed variant','R37 and R41 change five 47 kΩ pulls to 10 kΩ.\nNo copper or pad changes. ER11 remains unchanged.')],.177)
finish(12)
setup(13,'Three supervisors share one output net','GUARD_OK_RAW   •   66.71 mm of copper, six vias   •   Solid front, dashed back   •   Coordinates in mm',[.06,.29,.53,.51])
a.set(xlim=(24,80),ylim=(48,13))
traces({'GUARD_OK_RAW':orange,'MAIN_SENSE':blue,'BUS_SENSE':blue,'HOST_SENSE':blue})
label('U60 U90 U91 R116 U92')
f.text(.06,.20,'Orange   Shared output to U92',weight='bold',color=orange)
f.text(.06,.145,'Blue        Individual sense traces',weight='bold',color=blue)
f.text(.06,.09,'R116 pulls the shared line up to 3V3_BUS through 10 kΩ.')
notes(.62,[('U60   /   Amiga 5 V','4.480 V nominal falling trip'),('U90   /   Main 3V3','3.100 V nominal falling trip'),('U91   /   Bus 3V3','3.100 V nominal falling trip'),('Order hold','Confirm active-low open-drain outputs.\nA push-pull part could drive against\nanother supervisor during startup.')],.16)
finish(13)
setup(14,'Address strobe and wait control','ER11 stored ground fill   •   Orange dots mark selected samples outside adjacent ground, over 0.8 mm from own vias',[.04,.11,.42,.68])
a.set(xlim=(39,99),ylim=(100,13))
traces({'Z_AS_N':blue,'WAIT_SINK':teal})
for n in ('Z_AS_N','WAIT_SINK'):
 a.scatter(*list(zip(*r[n]['samples']))[:2],s=7,color=orange,zorder=3)
label('U42 U20 U64 U71 U93')
notes(.49,[('Z_AS_N  /  blue','121.57 mm across all branches, 19 vias.\n9.28 mm flagged in total.'),('WAIT_SINK  /  green','107.28 mm across all branches, 12 vias.\n1.15 mm flagged in total.'),('Priority for measurement','Check the time from J40 /AS to XRDY assertion,\nthen data setup and release under load.'),('What the dots mean','Multiple short gaps can contribute to each total.\nThis screen cannot predict signal failure.')],.174)
finish(14)
