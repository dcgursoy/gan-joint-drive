"""GND stitching check: L2-L4 tie density and signal-via return distance. Usage: stitch_check.py dump.psv out.png"""
import sys, math
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.strtree import STRtree
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
rows=[l.rstrip('\n').split('|') for l in open(sys.argv[1],encoding='utf-8')][1:]
gnd=[]; sig=[]
PLANES={'GND','+3V3','VBUS','VBUS_FILT','VDDCR','VDD33TXRX1','VDD33TXRX2'}
for r in rows:
    if r[0]=='via':
        p=(float(r[5]),float(r[6]))
        (gnd if r[2]=='GND' else sig).append((p,r[2]))
    elif r[0]=='pad' and r[1]=='Multi Layer' and r[2]=='GND':
        gnd.append(((float(r[5]),float(r[6])),'GND'))
# isolation voids (keep-out regions on the keep-out layer or the ECAT zones) - L2 GND absent there
voids=[]
for r in rows:
    if r[0]=='region' and r[1]=='Mid Layer 1' and (r[4]=='1' or r[2].startswith('SW_')):
        pts=[tuple(map(float,p.split(','))) for p in r[-1].strip(';').split(';') if p]
        if len(pts)>=3: voids.append(Polygon(pts).buffer(0))
G=np.array([p for p,_ in gnd])
print('GND ties (vias + PTH pads):',len(G),'| signal/other vias:',len(sig))
xs=np.arange(-36,36.01,0.5); pts=[(x,y) for x in xs for y in xs if math.hypot(x,y)<35.5]
from scipy.spatial import cKDTree
T=cKDTree(G)
P=np.array(pts); d,_=T.query(P)
inv=np.array([any(v.contains(Point(x,y)) for v in voids) for x,y in pts])
dd=d[~inv]
print('plane points:',len(dd),' max dist to GND tie %.2f mm, p95 %.2f, share >4 mm %.1f%%, >6 mm %.1f%%'%(dd.max(),np.percentile(dd,95),100*(dd>4).mean(),100*(dd>6).mean()))
# worst spots
order=np.argsort(-d*(~inv))
seen=[]
for i in order[:400]:
    p=P[i]
    if all(math.dist(p,q)>4 for q in seen): seen.append(p); print('  gap at (%.1f, %.1f): %.2f mm'%(p[0],p[1],d[i]))
    if len(seen)>=10: break
S=np.array([p for p,n in sig if n not in PLANES]); ds,_=T.query(S)
print('signal vias (non-plane nets):',len(S),' nearest GND tie: median %.2f mm, >2 mm: %d, >3 mm: %d, max %.2f'%(np.median(ds),(ds>2).sum(),(ds>3).sum(),ds.max()))
fig,ax=plt.subplots(figsize=(9,9))
sc=ax.scatter(P[~inv,0],P[~inv,1],c=d[~inv],s=9,cmap='viridis_r',vmin=0,vmax=6,marker='s')
ax.scatter(G[:,0],G[:,1],s=1.5,c='k')
bad=S[ds>3]; ax.scatter(bad[:,0],bad[:,1],s=18,facecolors='none',edgecolors='r',label='signal via >3 mm from GND')
ax.add_patch(plt.Circle((0,0),37,fill=False)); ax.set_aspect('equal'); ax.legend(loc='lower left')
plt.colorbar(sc,label='distance to nearest GND via / PTH (mm)',shrink=0.8); ax.set_title('L2-L4 GND stitching coverage')
plt.tight_layout(); plt.savefig(sys.argv[2],dpi=110)
