import collections, csv, sys
from shapely.geometry import LineString, box, Point
from shapely.ops import polygonize, unary_union
from shapely.affinity import translate
from shapely.strtree import STRtree
segs=collections.defaultdict(list); side={}; hw={}
for l in open('court4.txt'):
    k,ref,s,v=l.strip().split('|'); side[ref]=s
    x1,y1,x2,y2,w=map(float,v.split(',')); segs[ref].append(LineString([(x1,y1),(x2,y2)])); hw[ref]=w/2
cy={r:unary_union(list(polygonize(unary_union(s)))).buffer(hw[r],join_style=2) for r,s in segs.items()}
rows=[r for r in csv.DictReader(open('board_m9a.psv',encoding='utf-8'),delimiter='|')]
pads=collections.defaultdict(list); cu=[]; ends=collections.defaultdict(list)
comp={r['owner']:(float(r['x1']),float(r['y1']),float(r['rot'] or 0)) for r in rows if r['kind']=='comp'}
for r in rows:
    k=r['kind']
    try: x1,y1=float(r['x1']),float(r['y1'])
    except: continue
    if k=='pad':
        w,h=float(r['w']),float(r['h'])
        if round(float(r['rot'] or 0))%180==90: w,h=h,w
        g=box(x1-w/2,y1-h/2,x1+w/2,y1+h/2)
        if r['owner']: pads[r['owner']].append((g,r['net'],r['layer']))
        if r['layer'] in ('Top Layer','Multi Layer'): cu.append((g,r['net'],r['owner']))
    elif k=='via': cu.append((Point(x1,y1).buffer(float(r['w'])/2),r['net'],''))
    elif k=='track' and r['layer']=='Top Layer':
        x2,y2=float(r['x2']),float(r['y2'])
        cu.append((LineString([(x1,y1),(x2,y2)]).buffer(float(r['w'])/2),r['net'],''))
        ends[r['net']].append(Point(x1,y1)); ends[r['net']].append(Point(x2,y2))
t=STRtree([c[0] for c in cu])
MOVED={}
def check(ref,dx,dy,mingap):
    g=translate(cy[ref],dx,dy)
    for o,h in cy.items():
        if o==ref or side[o]!=side[ref]: continue
        if o in MOVED: h=translate(h,*MOVED[o])
        if g.intersection(h).area>1e-3: return 'court overlap '+o
        if mingap>0 and g.distance(h)<mingap-1e-6: return 'court gap '+o
    for pg,pn,pl in pads[ref]:
        if pl not in ('Top Layer','Multi Layer'): continue
        z=translate(pg,dx,dy)
        for i in t.query(z.buffer(0.2)):
            g2,n2,own=cu[i]
            if own==ref or n2==pn: continue
            if z.distance(g2)<0.15-1e-9: return f'copper {n2} {z.distance(g2):.3f}'
        # every track end that touched the old pad must stay inside the new one
        for e in ends[pn]:
            if pg.buffer(1e-4).contains(e) and not z.buffer(1e-4).contains(e): return f'track end {pn} leaves pad'
    return ''
def try_set(ref,dx,dy):
    for mg in (0.02,0.0):
        r=check(ref,dx,dy,mg)
        if not r: return mg
    return None
# fixed case: C303 back, C305 down 0.05
x,y,_=comp['C303']; MOVED['C303']=(6.85-x,6.65-y)
MOVED['C305']=(0,-0.05)
for r in ('C303','C305'): print(r,'fixed move',MOVED[r],'->',check(r,*MOVED[r],0.0) or 'ok')
pairs=[('U301','Y301',(0,-1)),('R626','D602',(1,0)),('U206','C210',(0,1)),('C415','C413',(1,0)),('R624','C209',(-1,0)),('R401','C416',(-1,0))]
for a,b,d in pairs:
    best=None
    rng=[i/100 for i in range(2,41)] if b=='Y301' else [i/100 for i in range(2,13)]
    for want in (0.02,0.0):
        for ref,sg in ((b,1),(a,-1)):
            bx,by=MOVED.get(ref,(0,0))
            for s in rng:
                dx,dy=bx+sg*d[0]*s, by+sg*d[1]*s
                r=check(ref,dx,dy,want)
                if b=='Y301' and ref=='Y301' and want==0.0 and s in (0.25,0.27,0.3,0.35): print('   Y301',s,r)
                if not r:
                    cand=(s,ref,dx,dy)
                    if best is None or cand<best: best=cand
                    break
        if best: best=(-want,)+best[0:]; break
    if best:
        _,s,ref,dx,dy=best; MOVED[ref]=(dx,dy); print(a,b,'->',ref,round(dx,3),round(dy,3),'min gap',-best[0])
    else: print(a,b,'NO FIX')
for ref,(dx,dy) in MOVED.items():
    x,y,rot=comp[ref]; print(f"M|{ref}|{x+dx:.4f}|{y+dy:.4f}|{rot:g}")
