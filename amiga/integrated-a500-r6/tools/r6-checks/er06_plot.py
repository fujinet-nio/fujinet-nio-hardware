import numpy as np,json,sys
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
d=Path(sys.argv[1])
f,axes=plt.subplots(1,2,figsize=(12,7.7))
f.subplots_adjust(left=.05,right=.95,top=.82,bottom=.16,wspace=.08)
f.text(.05,.93,'Amiga 500   /   R6     •     Power distribution',size=21,weight='bold',color='#142d42')
f.text(.05,.878,'ER 06     /     Estimated positive-feed drop at 20 °C. Both faces shown from above. Each panel has its own scale.',size=11)
for ax,rail,m,bounds,title in zip(axes,['3V3','RP_DVDD'],[25,3.6],[(-24,104,122,-5),(46.5,69.5,71,48)],['3.3 V    /    660 mA scenario','Core    /    150 mA split equally']):
    x,y,l,v=np.load(d/(rail+'.npz')).values()
    ax.set_facecolor('#0e2034')
    ax.set(xlim=bounds[:2],ylim=bounds[2:],xticks=[],yticks=[])
    ax.set_aspect('equal')
    ax.set_title(title,loc='left',weight='bold',pad=10)
    cm=ScalarMappable(norm=Normalize(0,m),cmap='plasma')
    ax.scatter(x,y,c=v,cmap=cm.cmap,norm=cm.norm,s=.75 if m==25 else .35,lw=0)
    if m<10:
        for n,r in json.load(open(d/'returns.json')).items():
            a,b=np.array(r['path']).T
            ax.plot(a,b,color='#64e8cc',lw=2)
            ax.scatter(a[-1],b[-1],s=35,facecolor='none',edgecolor='#64e8cc')
    labels=[(-3,39,-21,32,'ESP   24.2'),(11,60,-21,70,'SD   20.9'),(55,65,68,78,'VIN   20.2'),(36,95,5,101,'L1   0'),(61,38,70,24,'U46   24.0')] if m==25 else [(57.4,55.1,59,52,'Pin 32   3.54'),(53.1,60.2,47,63,'Pin 51   2.61'),(62.9,60.2,62,58,'Pin 10   2.20'),(55.7,68.65,49,69,'L20   0'),(56.12,65,57.6,66,'0.32 mm'),(49.225,60.4,47,54,'C38'),(66.275,60.2,65,68,'C37'),(56.2,51.225,52,50,'C39')]
    for x,y,u,w,s in labels:
        ax.annotate(s,(x,y),(u,w),color='white',fontsize=9,weight='bold',bbox=dict(fc='#0e2034',ec='none',pad=1),arrowprops=dict(arrowstyle='-',color='#bfccdc',lw=.8))
    f.colorbar(cm,ax=ax,orientation='horizontal',fraction=.035,pad=.038,aspect=40,label='Voltage drop (mV)')
f.text(.05,.035,'Mint lines show ground tracks to vias at C37, C38 and C39. Ground losses and load transients are excluded from the colour scales.',size=10)
f.savefig(d/'R6-ER06.png',dpi=170)
