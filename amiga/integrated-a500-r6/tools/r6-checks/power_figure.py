import matplotlib.pyplot as plt
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
x=json.loads((p/'screen.json').read_text())
blue,teal,grey,red='#17334d','#00786d','#536979','#bb4622'
plt.rcParams.update({'font.size':11,'text.color':blue,'xtick.color':grey,'ytick.color':blue,'axes.spines.top':False,'axes.spines.left':False,'axes.spines.right':False,'axes.edgecolor':'#bfced4'})
f=plt.figure(figsize=(12,6.2))
f.text(.055,.905,'R6    /    Power review',size=22,weight='bold')
f.text(.055,.842,'Same copper throughout   •   Calculated ranges for the prototype   •   Ordering remains on hold',color=grey,size=12)
a=f.add_axes([.148,.31,.36,.36])
a.set(xlim=(5.06,5.87),ylim=(-.6,3.65),yticks=range(4),yticklabels=['37.4  original','34.8','34.4  trial','34.0'],xticks=[5.15,5.3,5.5,5.65,5.8])
a.axvspan(5.15,5.5,color='#def2eb')
for v,c in [(5.15,grey),(5.5,red)]:a.axvline(v,color=c,lw=1.4,ls='--')
for i,r in enumerate(['37400','34800','34400','34000']):
 u,v=x['temperature_screen'][r]['trip_V']
 a.plot([u,v],[i,i],color=[red,grey,teal,grey][i],lw=8,solid_capstyle='round')
 a.text((u+v)/2,i+.21,f'{u:.3f} – {v:.3f}',ha='center',size=9)
a.set_xlabel('Voltage at USB input  (V)')
a.tick_params(axis='y',length=0,pad=9)
f.text(.055,.741,'P01    Cut-off range by R102 (kΩ)',size=14,weight='bold')
f.text(.055,.135,'Green spans the trial target of 5.15 to 5.50 V.\nThe 34.4 kΩ choice leaves 58 mV for overshoot.\nFaster spikes still need a separate check.',size=10,linespacing=1.45)
a=f.add_axes([.651,.31,.296,.36])
for i,v in enumerate(['220','100','0']):
 d=x['C117'][v]
 a.barh(i,d['charge_A'],height=.34,color=[grey,teal,grey][i])
 a.text(d['charge_A']+.011,i,f"{d['charge_A']:.4f} A",va='center',size=10,weight='bold')
a.set(xlim=(0,.7),ylim=(-.58,2.58),yticks=range(3),yticklabels=['220 µF','100 µF','Omit'],xlabel='Ideal charging current  (A)')
a.tick_params(axis='y',length=0,pad=8)
f.text(.574,.741,'P02    Charging the 3.3 V rail',size=14,weight='bold')
f.text(.574,.135,'The 100 µF trial cuts charging current by 44%.\nIt also stores less energy for sudden load changes.\nMeasured regulator stability is still required.',size=10,linespacing=1.45)
f.savefig(p/'R6-power-review.png',dpi=155)
