"""Courtyard check on outer edges: each part's Mech-15 outline (line centres) grown by half the line width.
Lists every same-side pair closer than MIN (default 0.02 mm; negative = overlap)."""
import sys, collections, itertools
from shapely.geometry import LineString
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree
MIN=float(sys.argv[2]) if len(sys.argv)>2 else 0.02
segs=collections.defaultdict(list); side={}; hw={}
for l in open(sys.argv[1]):
    k,ref,s,v=l.strip().split('|'); side[ref]=s
    x1,y1,x2,y2,w=map(float,v.split(',')); segs[ref].append(LineString([(x1,y1),(x2,y2)])); hw[ref]=w/2
poly={r:unary_union(list(polygonize(unary_union(s)))).buffer(hw[r],join_style=2) for r,s in segs.items()}
refs=sorted(poly); t=STRtree([poly[r] for r in refs])
out=[]
for i,a in enumerate(refs):
    for j in t.query(poly[a].buffer(MIN+0.01)):
        b=refs[int(j)]
        if b<=a or side[a]!=side[b]: continue
        ov=poly[a].intersection(poly[b]).area
        d=poly[a].distance(poly[b])
        if ov>1e-6: out.append((-round(ov,4),a,b,'overlap %.4f mm2'%ov))
        elif d<MIN-1e-9: out.append((round(d,4),a,b,'gap %.4f'%d))
for o in sorted(out): print(o)
print(len(out),'pairs below',MIN)
