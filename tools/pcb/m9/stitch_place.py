"""Greedy GND stitching vias: legal cells from the router's via mask (all clearance rules, zones), outside every
courtyard and L2 void, r <= 35.5; add the cell farthest from any GND tie until every plane point is within TARGET mm.
Usage: BOARD_DUMP=... L5_OBST=+3V3 python stitch_place.py court.txt out_task.py"""
import os, sys, math, collections
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, polygonize
from scipy.spatial import cKDTree
import board_plan as LP
from board_plan import objs, ZONES, gap_needed
from maze import Grid, blocked_masks
TARGET=float(os.environ.get('TARGET','4.0')); MINSEP=float(os.environ.get('MINSEP','2.5')); VD=0.55
rows=[l.rstrip('\n').split('|') for l in open(os.environ['BOARD_DUMP'],encoding='utf-8')][1:]
ties=[(float(r[5]),float(r[6])) for r in rows if (r[0]=='via' and r[2]=='GND') or (r[0]=='pad' and r[1]=='Multi Layer' and r[2]=='GND')]
voids=[Polygon([tuple(map(float,p.split(','))) for p in r[-1].strip(';').split(';') if p]).buffer(0) for r in rows
       if r[0]=='region' and r[1]=='Mid Layer 1' and (r[4]=='1' or r[2].startswith('SW_'))]
segs=collections.defaultdict(list); hw={}
for l in open(sys.argv[1]):
    k,ref,s,v=l.strip().split('|'); x1,y1,x2,y2,w=map(float,v.split(',')); segs[ref].append(LineString([(x1,y1),(x2,y2)])); hw[ref]=w/2
courts=[unary_union(list(polygonize(unary_union(s)))).buffer(hw[r]+0.1) for r,s in segs.items()]
g=Grid((-36.0,-36.0,36.0,36.0),0.1)
_,vb=blocked_masks(g,objs,ZONES,gap_needed,'GND',0.3,VD,layers=['L1','L3','L5','L6'])
excl=unary_union(courts+[v.buffer(0.4) for v in voids])
ok=(~vb)&(~g.mask(excl))&(np.hypot(g.X,g.Y)<=35.5)
print('legal via cells:',int(ok.sum()))
# plane sample points
xs=np.arange(-36,36.01,0.5); P=np.array([(x,y) for x in xs for y in xs if math.hypot(x,y)<35.5])
VU=unary_union(voids); P=np.array([p for p in P if not VU.contains(Point(p))])
cand=np.argwhere(ok); C=np.array([g.pt(i,j) for i,j in cand])
T=list(ties); added=[]
while True:
    d,_=cKDTree(np.array(T)).query(P)
    if d.max()<=TARGET: break
    # candidate that is farthest from current ties among cells near the worst plane points
    dc,_=cKDTree(np.array(T)).query(C)
    if added:
        da,_=cKDTree(np.array(added)).query(C); dc=np.where(da<MINSEP,-1,dc)
    # score: how many plane points with d>TARGET it would bring within TARGET
    worst=P[d>TARGET]; tw=cKDTree(worst)
    best=None
    for idx in np.argsort(-dc)[:4000]:
        if dc[idx]<1.5: break
        n=len(tw.query_ball_point(C[idx],TARGET))
        if best is None or n>best[0]: best=(n,idx)
    if best is None or best[0]==0: break
    p=tuple(np.round(C[best[1]],3)); added.append(p); T.append(p)
d,_=cKDTree(np.array(T)).query(P)
print('added',len(added),'| max gap %.2f, p95 %.2f, >4 mm %.1f%%, >6 mm %.1f%%'%(d.max(),np.percentile(d,95),100*(d>4).mean(),100*(d>6).mean()))
with open(sys.argv[2],'w') as f:
    f.write('"""M9 GND stitching vias (stitch_place.py), 0.55/0.3 mm."""\nTASKS = [\n')
    for x,y in added: f.write(f'    ("via", "GND", {x}, {y}, 0.55),\n')
    f.write(']\n')
np.save('stitch_added.npy',np.array(added))
