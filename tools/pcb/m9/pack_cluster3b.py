import collections, math, csv
from shapely.geometry import LineString, box, Point
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree
segs=collections.defaultdict(list); side={}
for l in open('court3.txt'):
    k,ref,s,v=l.strip().split('|'); side[ref]=s
    if k=='C':
        x1,y1,x2,y2=map(float,v.split(',')); segs[ref].append(LineString([(x1,y1),(x2,y2)]))
cyall={r:unary_union(list(polygonize(unary_union(s)))) for r,s in segs.items() if side[r]=='T'}
# part: x0,y0,rot0, court w,h, pads [(dx,w,h,net)] in rot0 frame (pin1 at -dx)
C0402=lambda n2:[(-0.425,0.45,0.55,'GND'),(0.425,0.45,0.55,n2)]
R0402=lambda n2:[(-0.5,0.5,0.6,'GND'),(0.5,0.5,0.6,n2)]
MOV0={'C213':(2.85,6.3,0,1.75,1.15,C0402('TH_IBUS')),'C214':(4.65,6.35,0,1.75,1.15,C0402('TH_OV')),
     'R215':(4.65,5.5,0,1.95,1.05,R0402('TH_OV')),'R213':(1.5,7.1,90,1.95,1.05,R0402('TH_IBUS'))}
MOV={k:v for k,v in MOV0.items() if k!='C214'}
REMOVED={'C214'}
rows=[r for r in csv.DictReader(open('board_m8q.psv',encoding='utf-8'),delimiter='|')]
# removable stubs: L1 tracks of TH_IBUS/TH_OV in window; GND stubs listed
WIN=box(0.3,4.3,6.2,8.2)
rm_trk={((1.5,6.3,1.5,6.6)),((3.15,4.5,4.15,5.5)),((4.25,6.1,4.25,6.35))}
rm_via={(1.5,6.3),(2.425,6.3),(4.25,6.1)}
cu=[]
for r in rows:
    k=r['kind']
    try: x1,y1=float(r['x1']),float(r['y1'])
    except: continue
    if k=='pad' and r['layer'] in('Top Layer','Multi Layer') and r['owner'] not in MOV and r['owner'] not in REMOVED:
        w,h=float(r['w']),float(r['h']); 
        if round(float(r['rot'] or 0))%180==90: w,h=h,w
        cu.append((box(x1-w/2,y1-h/2,x1+w/2,y1+h/2),r['net']))
    elif k=='via':
        if (round(x1,3),round(y1,3)) in rm_via: continue
        cu.append((Point(x1,y1).buffer(float(r['w'])/2),r['net']))
    elif k=='track' and r['layer']=='Top Layer':
        x2,y2=float(r['x2']),float(r['y2'])
        g=LineString([(x1,y1),(x2,y2)])
        if r['net'] in ('TH_IBUS','TH_OV') and g.intersects(WIN): continue
        if (round(x1,4),round(y1,4),round(x2,4),round(y2,4)) in rm_trk: continue
        cu.append((g.buffer(float(r['w'])/2),r['net']))
    elif k in('poly','region') and r['layer']=='Top Layer' and r['net'] and r['net']!='GND':
        pts=[tuple(map(float,p.split(','))) for p in r['extra'].strip(';').split(';') if p] if r.get('extra') else []
cut=STRtree([c[0] for c in cu])
G=0.025; CLR=0.17
fixed=[g for r,g in cyall.items() if r not in MOV and r not in REMOVED]
t=STRtree(fixed)
def pads_at(p,x,y,rot):
    out=[]
    for dx,w,h,net in p:
        a=math.radians(rot); px=x+dx*math.cos(a); py=y+dx*math.sin(a)
        if rot%180==90: w,h=h,w
        out.append((box(px-w/2,py-h/2,px+w/2,py+h/2),net))
    return out
cand={}
for r,(x0,y0,rot0,w,h,P) in MOV.items():
    c=[]
    for rot in (0,90,180,270):
        cw,ch=(w,h) if rot%180==0 else (h,w)
        for ix in range(-50,51):
            for iy in range(-50,51):
                x=x0+ix*0.05; y=y0+iy*0.05
                b=box(x-cw/2-G/2,y-ch/2-G/2,x+cw/2+G/2,y+ch/2+G/2)
                if any(fixed[i].intersection(b).area>1e-7 for i in t.query(b)): continue
                pp=pads_at(P,x,y,rot); ok=True
                for pg,pn in pp:
                    z=pg.buffer(CLR)
                    for i in cut.query(z):
                        if cu[i][1]!=pn and cu[i][0].intersects(z): ok=False; break
                    if not ok: break
                if not ok: continue
                c.append((math.hypot(x-x0,y-y0)+(0.2 if rot%180!=rot0%180 else 0),x,y,rot,box(x-cw/2,y-ch/2,x+cw/2,y+ch/2),pp))
    c.sort(key=lambda z:z[0]); cand[r]=c[:500]
    print(r,len(c),[round(v,3) if isinstance(v,float) else v for v in c[0][:4]] if c else None)
names=list(MOV); best=[None]
def rec(i,chosen,cost):
    if best[0] and cost>=best[0][0]: return
    if i==len(names):
        best[0]=(cost,list(chosen)); return
    for cd in cand[names[i]]:
        if best[0] and cost+cd[0]>=best[0][0]: break
        if all(cd[4].distance(o[4])>=G-1e-9 and all(a.distance(b)>=CLR for a,an in cd[5] for b,bn in o[5] if an!=bn) for o in chosen):
            chosen.append(cd); rec(i+1,chosen,cost+cd[0]); chosen.pop()
rec(0,[],0)
cost,ch=best[0]
print('cost %.2f'%cost, ' | '.join(f"{n} ({cd[1]:.2f},{cd[2]:.2f}) r{cd[3]} d={cd[0]:.2f}" for n,cd in zip(names,ch)))
