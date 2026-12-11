import sys, csv
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.geometry import Polygon, box
from shapely import affinity
psv=sys.argv[1]; X0,Y0,X1,Y1=map(float,sys.argv[2:6]); out=sys.argv[6]
rows=[r for r in csv.DictReader(open(psv),delimiter='|')]
LAY=[("Top Layer","L1"),("Mid Layer 2","L3"),("Bottom Layer","L6")]
B=box(X0,Y0,X1,Y1)
for (lay,ln) in LAY:
    fig,ax=plt.subplots(figsize=(24,24*(Y1-Y0)/(X1-X0)+0.6))
    for r in rows:
        k=r['kind']
        if k=='poly' and r['layer']==lay and r['net'] not in ('GND',):
            P=[tuple(map(float,p.split(','))) for p in r['extra'].strip(';').split(';') if p]
            g=Polygon(P).buffer(0)
            if g.intersects(B):
                gi=g.intersection(B)
                for gg in getattr(gi,'geoms',[gi]):
                    if hasattr(gg,'exterior'): xs,ys=gg.exterior.xy; ax.fill(xs,ys,color='khaki',alpha=.5)
        if k=='pad' and r['layer'] in (lay,'Multi Layer'):
            x,y,w,h,rot=float(r['x1']),float(r['y1']),float(r['w']),float(r['h']),float(r['rot'] or 0)
            if X0-1<x<X1+1 and Y0-1<y<Y1+1:
                p=affinity.rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),rot,origin=(x,y)); xs,ys=p.exterior.xy
                ax.fill(xs,ys,color='salmon',alpha=.8); ax.text(x,y,f"{r['owner']}{r['name']}\n{r['net'][:9]}",fontsize=5,ha='center',va='center')
        if k=='via':
            x,y=float(r['x1']),float(r['y1'])
            if X0-1<x<X1+1 and Y0-1<y<Y1+1: ax.add_patch(plt.Circle((x,y),float(r['w'])/2,color='dimgray')); ax.text(x,y,r['net'][:8],fontsize=4.5,color='w',ha='center',va='center')
        if k=='track' and r['layer']==lay:
            x1,y1,x2,y2=map(float,(r['x1'],r['y1'],r['x2'],r['y2']))
            if B.intersects(box(min(x1,x2),min(y1,y2),max(x1,x2)+1e-3,max(y1,y2)+1e-3)):
                ax.plot([x1,x2],[y1,y2],color='tab:blue',lw=float(r['w'])*72*24/(X1-X0)*0.95,solid_capstyle='round',alpha=.7)
                ax.text((x1+x2)/2,(y1+y2)/2,r['net'][:9],fontsize=5,color='navy')
    ax.set_xlim(X0,X1); ax.set_ylim(Y0,Y1); ax.set_aspect('equal'); ax.set_title(ln)
    ax.set_xticks([X0+i*0.5 for i in range(int((X1-X0)/0.5)+1)],minor=True); ax.set_yticks([Y0+i*0.5 for i in range(int((Y1-Y0)/0.5)+1)],minor=True)
    ax.grid(which='both',alpha=.25)
    plt.tight_layout(); plt.savefig(out.replace('.png','_'+ln+'.png'),dpi=60); plt.close(fig)
