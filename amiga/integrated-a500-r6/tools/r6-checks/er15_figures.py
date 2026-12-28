import sys,json,math,csv
from pathlib import Path
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle,Circle,Polygon
p=Path(sys.argv[1])
r=json.loads((p/'mechanical.json').read_text())
holes=json.loads((p/'fit.json').read_text())['holes']
navy='#142f47';sea='#007569';rust='#b84921';gold='#db9636'
plt.rcParams.update({'font.size':11,'text.color':navy,'axes.edgecolor':'#dae3eb','xtick.color':navy,'ytick.color':navy,'svg.fonttype':'path'})
f=plt.figure(figsize=(12,5.8))
f.text(.05,.902,'ER15    /    USB-C locating holes',size=21,weight='bold')
f.text(.05,.836,'J1   •   A1 and B12 share one ground land. The opposite end is mirrored. Dimensions in mm.',size=12)
for i,(name,title,color) in enumerate([('candidate','Original footprint',rust),('j1-trial','Single corner chamfer',sea)]):
 a=f.add_axes([.05+.48*i,.244,.42,.53])
 a.set(xlim=(-.87,1.5),ylim=(79.63,78.18),aspect='equal',xticks=[],yticks=[])
 a.set_facecolor('#f0f5f7')
 a.add_patch(Circle((-.395,79.11),.575,fill=False,ls='--',lw=1.7,ec='#738fa2'))
 a.add_patch(Circle((-.395,79.11),.325,fc='white',ec=navy,lw=1.5))
 a.add_patch(Polygon(r[name]['lands']['A1'],fc=gold,ec='#93632e',lw=1.2))
 a.text(.68,78.80,'GND',ha='center',va='center',weight='bold')
 a.text(-.395,79.11,'Ø 0.65',ha='center',va='center',size=10)
 a.text(-.78,78.33,title,color=color,weight='bold',size=13)
 if i:
  u,v=.105,78.8;gap=.263303
 else:
  z=math.hypot(.65,.16);u=.255-.15*.65/z;v=78.95+.15*.16/z;gap=z-.475
 z=math.hypot(u+.395,v-79.11)
 x=-.395+.325*(u+.395)/z;y=79.11+.325*(v-79.11)/z
 a.plot([x,u],[y,v],color=color,lw=2.3,marker='o',ms=4)
 a.text(.83,79.41,f'{gap:.4f} mm gap',ha='center',size=13,color=color,weight='bold')
f.text(.05,.154,'Dashed line    /    0.25 mm required distance from the hole edge',size=12,weight='bold')
f.text(.05,.088,'Same hole, pad centre and overall pad dimensions. Confirm solder coverage and stencil before ordering.')
f.savefig(p/'R6-ER15.png',dpi=165)
# A4 scaled drawing. Each axis unit corresponds to one millimetre.
f=plt.figure(figsize=(210/25.4,297/25.4))
a=f.add_axes([0,0,1,1]);a.axis('off');a.set(xlim=(0,210),ylim=(297,0),aspect='equal')
def tx(x,y,t,sz=9,**kw):a.text(x,y,t,fontsize=sz,va='center',**kw)
def rect(x,y,w,h,col='#d8e5ed',edge=navy):
 a.add_patch(Rectangle((x+55,y+38),w,h,fc=col,ec=edge,lw=.6))
tx(17,15,'R6   /   A500 fit check',18,weight='bold')
tx(17,24,'Component side   •   Print at 100% on A4   •   Physical check only   •   No fabrication',10)
rect(-6,3.5,111,117,'#f5f8fa')
rect(-11.75,21,25.5,18)
rect(-11.75,21,6,18,'#a0d7c9')
rect(-10.525,54.575,5.4,11,'#ffe8bf')
rect(-5.125,53.575,16.15,13.85)
rect(-6.675,77.53,7.35,8.94)
for i in range(43):rect(94.916,7.835+2.54*i,9.5,1.65,'#edbd72','#ae792c')
for i,x in enumerate([27,38,51,64]):
 rect(x+.25,111.25,6,6)
 a.add_patch(Circle((x+58.25,152.25),1.6,fc='white',ec=navy,lw=.6))
 tx(x+58.25,146,'SW'+str(i+1),6,ha='center')
for ref,num,(x,y),(w,h) in holes:
 if ref.startswith('U'):continue
 a.add_patch(Circle((55+x,38+y),w/2,fc='white',ec=navy,lw=.6) if w==h else Rectangle((55+x-h/2,38+y-w/2),h,w,fc='white',ec=navy,lw=.5))
for x,y,t in [(17,68,'Antenna'),(17,98,'microSD'),(17,120,'USB-C'),(166,47,'J40 pin 1'),(166,100,'43 pairs'),(166,153,'Pin 85'),(76,45,'H1'),(137,45,'H2    '),(137,141,'SWD'),(64,140,'UART'),(55,151,'J2'),(72,146,'Arm'),(54,54,'LED headers')]:
 tx(x,y,t,7,ha='right' if t.startswith('H2') or t=='SWD' else 'left')
tx(91,89,'111 × 117 mm',11,weight='bold')
tx(91,96,'Board outline',9)
tx(91,104,'No connector body on J40 shown',7)
tx(17,174,'Check scale before using',12,weight='bold')
a.plot([17,117],[184,184],c=navy,lw=.7)
for x in range(17,118,10):a.plot([x,x],[182,186],c=navy,lw=.7)
tx(122,184,'100 mm',9)
for i,t in enumerate(['Mounting holes are Ø3.2 mm. Check the real M3 hardware on both sides.',
 'Orange shows the ejected card area and the top solder lands for the 86-way socket.',
 'The locked card projects about 0.53 mm. Leave a recess for the release stroke.',
 'The antenna extends 5.75 mm beyond the PCB. Keep metal and cables clear.',
 'Button centres, selected openings and mounting holes are shown at nominal positions.',
 'Connector body depth, plug boots, case wall thickness and vertical fit require a physical check.',
 'Switch and service labels follow the component view, with the edge connector on the right.']):
 tx(17,202+9*i,t,9)
tx(17,278,'FujiNet A500   /   ER15   /   Mechanical review only',9,weight='bold')
f.savefig(p/'R6-fit-A4.svg')
f.savefig(p/'R6-fit.png',dpi=150)
