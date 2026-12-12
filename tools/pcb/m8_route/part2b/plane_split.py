import csv, sys, math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
rows=[r for r in csv.DictReader(open(sys.argv[1]),delimiter='|')]
extra=[l.strip().split('|') for l in open(sys.argv[2]) if l.startswith('T|') and '|L5|' in l] if len(sys.argv)>2 else []
outline=None; obst=[]
CL=0.25
for r in rows:
    pts=None
    if r['kind'] in ('poly','region'):
        P=[tuple(map(float,p.split(','))) for p in r['extra'].strip(';').split(';') if p]
        if len(P)>=3: pts=Polygon(P).buffer(0)
    if r['kind']=='poly' and r['layer']=='Mid Layer 4':
        if r['net']=='+3V3': outline=pts if outline is None else outline.union(pts)
        else: obst.append(pts.buffer(CL))
    elif r['kind']=='region' and r['layer']=='Mid Layer 4' and r['name']=='1': obst.append(pts)
    elif r['kind']=='track' and r['layer']=='Mid Layer 4' and r['net']!='+3V3':
        obst.append(LineString([(float(r['x1']),float(r['y1'])),(float(r['x2']),float(r['y2']))]).buffer(float(r['w'])/2+CL))
    elif r['kind']=='via' and r['net']!='+3V3':
        obst.append(Point(float(r['x1']),float(r['y1'])).buffer(float(r['w'])/2+CL))
    elif r['kind']=='pad' and r['layer']=='Multi Layer' and r['net']!='+3V3' and float(r['hole'] or 0)>0:
        obst.append(Point(float(r['x1']),float(r['y1'])).buffer(max(float(r['w']),float(r['h']))/2+CL))
base=outline.difference(unary_union(obst))
def comps(g):
    gs=list(getattr(g,'geoms',[g])); gs=[x for x in gs if x.area>1.0]
    return sorted(gs,key=lambda x:-x.area)
print('before:',[round(x.area,1) for x in comps(base)])
if extra:
    cut=unary_union([LineString([(float(p[3]),float(p[4])),(float(p[5]),float(p[6]))]).buffer(float(p[7])/2+CL) for p in extra if p[1]!='+3V3'])
    after=comps(base.difference(cut))
    print('after:',[round(x.area,1) for x in after])
    for x in after[1:]: print('  piece bounds',[round(v,1) for v in x.bounds])
if extra:
    pieces=after
    vias=[(r['x1'],r['y1']) for r in rows if r['kind']=='via' and r['net']=='+3V3']
    for i,pc in enumerate(pieces):
        n=sum(1 for x,y in vias if pc.buffer(0.3).contains(Point(float(x),float(y))))
        print('piece',i,'area',round(pc.area,1),'+3V3 vias',n)
    slot=cut
    cross=set()
    for r in rows:
        if r['kind']=='track' and r['layer']=='Bottom Layer':
            g=LineString([(float(r['x1']),float(r['y1'])),(float(r['x2']),float(r['y2']))])
            if g.intersects(slot): cross.add(r['net'])
    print('L6 nets over the slot:',sorted(cross))
