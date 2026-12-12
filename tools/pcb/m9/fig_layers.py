"""Phase 5 figure: the four routing layers from a board dump, coloured by net type."""
import sys, math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle
from matplotlib.lines import Line2D
rows=[l.rstrip('\n').split('|') for l in open(sys.argv[1],encoding='utf-8')][1:]
POWER=('VBUS','VIN_RAW','VBUS_IN','SRC_PROT','PH_','SW_','VBUS_FILT')
SUP=('+3V3','+3V3A','+5V','VDD','VCC','+12V','VDDCR','VDD12TX','VDD33')
def cat(n):
    if not n: return None
    if n=='GND': return 'gnd'
    if n.startswith(POWER): return 'power'
    if n.startswith(SUP): return 'supply'
    if n.startswith(('ECAT_IN','ECAT_OUT','TXP','TXN','RXP','RXN','TXA','TXB','RXA','RXB')): return 'ecat'
    return 'signal'
COL={'power':'#D9682B','gnd':'#8C8C8C','supply':'#3F9A4E','ecat':'#2F6DB5','signal':'#7B4FB0'}
LAB={'power':'power (VBUS, phases, input)','gnd':'GND','supply':'logic supplies','ecat':'EtherCAT pairs','signal':'signals'}
LAY=[('Top Layer','L1 top'),('Mid Layer 2','L3 signal'),('Mid Layer 4','L5 power planes + hops'),('Bottom Layer','L6 bottom')]
fig,axs=plt.subplots(2,2,figsize=(13,13))
for ax,(lay,title) in zip(axs.flat,LAY):
    ax.add_patch(Circle((0,0),37,fill=True,fc='#FAFAF7',ec='#333',lw=1.2,zorder=0))
    for r in rows:
        if r[0]=='poly' and r[1]==lay:
            pts=[tuple(map(float,p.split(','))) for p in r[-1].strip(';').split(';') if p]
            c=cat(r[2]) or 'signal'
            ax.add_patch(MPoly(pts,closed=True,fc=COL[c],ec=COL[c],alpha=0.18,lw=0.6,zorder=1))
    for r in rows:
        if r[0]=='track' and r[1]==lay and r[2]:
            c=cat(r[2]); w=float(r[9])
            ax.plot([float(r[5]),float(r[7])],[float(r[6]),float(r[8])],color=COL[c],lw=max(0.35,w*4.2),solid_capstyle='round',zorder=3)
        elif r[0]=='pad' and (r[1]==lay or r[1]=='Multi Layer'):
            x,y,w,h=float(r[5]),float(r[6]),float(r[9]),float(r[10]); rot=float(r[11] or 0)
            if round(rot)%180==90: w,h=h,w
            c=cat(r[2])
            if c is None:
                ax.add_patch(Circle((x,y),max(w,h)/2,fc='white',ec='#555',lw=0.8,zorder=4)); continue
            ax.add_patch(Rectangle((x-w/2,y-h/2),w,h,fc=COL[c],ec='none',alpha=0.85,zorder=4))
    for r in rows:
        if r[0]=='via':
            c=cat(r[2]) or 'signal'
            ax.add_patch(Circle((float(r[5]),float(r[6])),float(r[9])/2,fc='white',ec=COL[c],lw=0.6,zorder=5))
    ax.set_xlim(-38,38); ax.set_ylim(-38,38); ax.set_aspect('equal'); ax.set_title(title,fontsize=13)
    ax.set_xticks([-30,-15,0,15,30]); ax.set_yticks([-30,-15,0,15,30]); ax.tick_params(labelsize=8)
    ax.grid(alpha=0.15)
h=[Line2D([0],[0],color=COL[k],lw=4,label=LAB[k]) for k in ('power','gnd','supply','ecat','signal')]
fig.legend(handles=h,loc='lower center',ncol=5,fontsize=11,frameon=False)
fig.suptitle('GaN joint drive Rev A - routed layers (L2, L4 are solid GND planes); mm, board origin at centre',fontsize=13)
plt.tight_layout(rect=(0,0.03,1,0.97)); plt.savefig(sys.argv[2],dpi=130)
