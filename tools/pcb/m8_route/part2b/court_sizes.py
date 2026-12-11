import csv
from shapely.geometry import LineString, Point
from shapely.ops import polygonize, unary_union
rows=[r for r in csv.DictReader(open('board_m8b.psv'),delimiter='|')]
segs=[LineString([(float(r['x1']),float(r['y1'])),(float(r['x2']),float(r['y2']))]) for r in rows if r['kind']=='track' and r['layer']=='Mechanical Layer 15']
polys=list(polygonize(unary_union(segs)))
comps={r['owner']:r for r in rows if r['kind']=='comp'}
for ref in ['C412','C415','R405','FB403','RN401','U402','C404','C420','TP608','C416','C418','C413']:
    c=comps[ref]; p=Point(float(c['x1']),float(c['y1']))
    hits=[q for q in polys if q.contains(p)]
    hits.sort(key=lambda q:q.area)
    if hits:
        b=hits[0].bounds; print(ref,c['name'][:16],c['rot'],round(b[2]-b[0],3),round(b[3]-b[1],3))
