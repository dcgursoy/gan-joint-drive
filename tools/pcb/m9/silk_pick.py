"""Pick a conflict-free set of designator options (boxes >= 10.1 mil apart). Input: JSON {des: {"len": text_len_mils, "opts": [[n,x,y,rot],...]}};
fixed: list of [x,y,w,h] boxes already on the board. Most-constrained first, then a repair pass."""
import json, sys, itertools
D=json.load(open(sys.argv[1])); fixed=json.load(open(sys.argv[2])) if len(sys.argv)>2 else []
H=46.7; GAP=10.1
def box(L,x,y,r):
    w,h=(L,H) if r%180==0 else (H,L)
    return (x-w/2,y-h/2,x+w/2,y+h/2)
def clash(a,b):
    dx=max(a[0]-b[2],b[0]-a[2],0); dy=max(a[1]-b[3],b[1]-a[3],0)
    return (dx*dx+dy*dy)**0.5 < GAP and not (dx>=GAP or dy>=GAP)
fb=[(x-w/2,y-h/2,x+w/2,y+h/2) for x,y,w,h in fixed]
order=sorted(D,key=lambda d:(len(D[d]['opts']),d))
best=None
import random
for trial in range(400):
    o=order[:] if trial==0 else sorted(order,key=lambda d:(len(D[d]['opts'])+random.random()*2))
    chosen={}
    for d in o:
        for n,x,y,r in D[d]['opts']:
            b=box(D[d]['len'],x,y,r)
            if any(clash(b,f) for f in fb): continue
            if all(not clash(b,box(D[e]['len'],*c[1:])) for e,c in chosen.items()):
                chosen[d]=(n,x,y,r); break
    if best is None or len(chosen)>len(best): best=chosen
print(len(best),'of',len(D))
print(json.dumps([{"designator":d,"x":c[1],"y":c[2],"rotation":c[3],"visible":True,"height":40,"stroke_width":6.7} for d,c in sorted(best.items())]))
print('unplaced',sorted(set(D)-set(best)))
