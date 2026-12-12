import sys, csv
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.geometry import Polygon, box
from shapely import affinity
X0,Y0,X1,Y1=map(float,sys.argv[2:6]); lay=sys.argv[7] if len(sys.argv)>7 else "Top Layer"
rows=[r for r in csv.DictReader(open(sys.argv[1]),delimiter='|')]
fig,ax=plt.subplots(figsize=(14,14*(Y1-Y0)/(X1-X0)))
B=box(X0,Y0,X1,Y1)
cols={}
for r in rows:
    if r['kind']=='poly' and r['layer']==lay:
        P=[tuple(map(float,p.split(','))) for p in r['extra'].strip(';').split(';') if p]
        g=Polygon(P).buffer(0)
        if g.intersects(B):
            xs,ys=g.exterior.xy; ax.plot(xs,ys,lw=2); ax.text(*g.intersection(B).representative_point().coords[0],r['name'],fontsize=9,color='k')
    if r['kind']=='pad' and r['layer'] in (lay,'Multi Layer'):
        x,y,w,h,rot=float(r['x1']),float(r['y1']),float(r['w']),float(r['h']),float(r['rot'] or 0)
        if X0<x<X1 and Y0<y<Y1:
            p=affinity.rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),rot,origin=(x,y)); xs,ys=p.exterior.xy
            ax.fill(xs,ys,color='salmon',alpha=.6); ax.text(x,y,f"{r['owner']}-{r['name']}\n{r['net']}",fontsize=6,ha='center')
    if r['kind']=='via':
        x,y=float(r['x1']),float(r['y1'])
        if X0<x<X1 and Y0<y<Y1: ax.add_patch(plt.Circle((x,y),float(r['w'])/2,color='gray')); ax.text(x,y,r['net'],fontsize=5,color='w',ha='center')
    if r['kind']=='track' and r['layer']==lay:
        x1,y1,x2,y2=map(float,(r['x1'],r['y1'],r['x2'],r['y2']))
        if B.intersects(box(min(x1,x2),min(y1,y2),max(x1,x2)+1e-3,max(y1,y2)+1e-3)): ax.plot([x1,x2],[y1,y2],color='r',lw=max(1,float(r['w'])*20),alpha=.5)
ax.set_xlim(X0,X1); ax.set_ylim(Y0,Y1); ax.set_aspect('equal'); ax.grid(alpha=.3); plt.savefig(sys.argv[6],dpi=60,bbox_inches='tight')
