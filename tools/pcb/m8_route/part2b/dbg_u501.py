import os, sys, math
import numpy as np
from shapely.geometry import box, Point
import board_plan as LP
from board_plan import objs, ZONES, gap_needed
from maze import Grid, blocked_masks
def gone(o):
    if o[0]!='track': return False
    lab=o[5]
    if '@' not in lab: return False
    x1,y1,x2,y2=map(float,lab.split('@')[1].split(','))
    for net,lay,bx in [("TH_IBUS","L6",(2.5,-0.5,3.0,5.6)),("ECAT_MISO","L3",(-3.3,1.7,10.4,8.1)),("ECAT_MOSI","L3",(-2.6,2.5,8.5,6.3)),
                       ("FAULT_N","L3",(-11.4,2.8,4.1,4.1)),("AMP_IBUS","L1",(-3.1,1.8,3.7,4.6))]:
        if o[2]==net and o[1]=={lay} and all(bx[0]<=x<=bx[2] and bx[1]<=y<=bx[3] for x,y in ((x1,y1),(x2,y2))): return True
    return False
objs[:]=[o for o in objs if not gone(o)]
g=Grid((-4.0,1.0,4.0,7.0),0.1)
tb,vb=blocked_masks(g,objs,ZONES,gap_needed,"ENC_SCK",0.15,0.45,layers=["L1","L3","L6"])
for name,m in [("L1",tb["L1"]),("L3",tb["L3"]),("L6",tb["L6"]),("VIA",vb)]:
    print(name)
    for j in range(g.ny-1,-1,-1):
        print("%5.1f "%(g.pt(0,j)[1])+"".join("#" if m[i,j] else "." for i in range(g.nx)))
# what blocks vias at a few spots
for (x,y) in [(-1.3,4.2),(-1.3,4.4),(-0.65,4.3),(-1.95,4.3),(0.0,4.3),(-1.3,3.9)]:
    p=Point(x,y).buffer(0.225)
    hits=[(o[0],o[2],o[5][:40],round(o[4].distance(Point(x,y)),3)) for o in objs if o[4].distance(Point(x,y))<0.6 and o[2]!="ENC_SCK"]
    print((x,y),hits[:8])
