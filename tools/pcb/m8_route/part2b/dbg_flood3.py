import sys
import numpy as np
from collections import deque
import board_plan as LP
from board_plan import objs, ZONES, gap_needed
from maze import Grid, blocked_masks
for o in list(objs):
    pass
PADNET = {}
objs[:] = [(o[0], o[1], PADNET.get(o[5].rstrip("*"), o[2])) + o[3:] if o[0] == "pad" else o for o in objs]
from shapely.geometry import box
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
net=sys.argv[1]; src_pad=sys.argv[2]; X0,Y0,X1,Y1=map(float,sys.argv[3:7])
g=Grid((X0,Y0,X1,Y1),0.05)
L=["L1","L3","L6"]
tb,vb=blocked_masks(g,objs,ZONES,gap_needed,net,0.15,0.45,layers=L)
seen={l:np.zeros((g.nx,g.ny),bool) for l in L}
q=deque()
for o in objs:
    if (o[0]=="pad" and o[5].rstrip("*")==src_pad) or (o[0]=="via" and o[2]==net and src_pad=="VIA") or (o[0] in ("via","track") and o[2]==net and src_pad=="ALL"):
        m=g.mask(o[4].buffer(-0.02))
        for l in o[1]:
            if l in L:
                for a,b in np.argwhere(m & ~tb[l]): seen[l][a,b]=True; q.append((l,a,b))
        print("src",o[5],{l:int((m & ~tb[l]).sum()) for l in o[1] if l in L})
while q:
    l,a,b=q.popleft()
    for da,db in ((1,0),(-1,0),(0,1),(0,-1)):
        A,B=a+da,b+db
        if 0<=A<g.nx and 0<=B<g.ny and not tb[l][A,B] and not seen[l][A,B]:
            seen[l][A,B]=True; q.append((l,A,B))
    if not vb[a,b]:
        for l2 in L:
            if not seen[l2][a,b] and not tb[l2][a,b]:
                seen[l2][a,b]=True; q.append((l2,a,b))
fig,ax=plt.subplots(1,3,figsize=(24,8))
for k,l in enumerate(L):
    img=np.zeros((g.ny,g.nx,3)); img[...,0]=tb[l].T*0.6; img[...,1]=seen[l].T*1.0; img[...,2]=(~vb).T*0.3
    ax[k].imshow(img,origin="lower",extent=(X0,X1,Y0,Y1)); ax[k].set_title(l+" green=reachable red=blocked blue=via ok"); ax[k].grid(True,alpha=.3)
plt.tight_layout(); plt.savefig(sys.argv[7],dpi=70)
for l in L:
    ys,xs=np.nonzero(seen[l].T); print(l,"reach x",round(X0+xs.min()*0.05,2),round(X0+xs.max()*0.05,2),"y",round(Y0+ys.min()*0.05,2),round(Y0+ys.max()*0.05,2))
