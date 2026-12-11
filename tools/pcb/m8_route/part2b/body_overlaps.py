import collections
from shapely.geometry import Polygon, LineString, box
from shapely.ops import polygonize, unary_union
bodies=collections.defaultdict(list); cy=collections.defaultdict(list); side={}
for l in open('bodies.txt',encoding='utf-8'):
    f=l.rstrip('\n').split('|')
    if f[0]=='B':
        pts=[tuple(map(float,p.split(','))) for p in f[4].strip(';').split(';') if p]
        if len(pts)>=3: bodies[f[1]].append(Polygon(pts).buffer(0)); side[f[1]]=f[2]
    elif f[0]=='C':
        x1,y1,x2,y2=map(float,f[3].split(',')); cy[f[1]].append(LineString([(x1,y1),(x2,y2)])); side[f[1]]=f[2]
court={}
for r,segs in cy.items():
    ps=list(polygonize(unary_union(segs)))
    court[r]=unary_union(ps) if ps else unary_union(segs).envelope
refs=sorted(side)
def ov(a,b):
    return a.intersection(b).area
outB=[]; outC=[]
for i,a in enumerate(refs):
    for b in refs[i+1:]:
        if side[a]!=side[b]: continue
        if a in bodies and b in bodies:
            A=unary_union(bodies[a]); Bg=unary_union(bodies[b])
            if A.intersects(Bg):
                ar=ov(A,Bg)
                if ar>1e-4: outB.append((round(ar,3),a,b,[round(v,2) for v in A.intersection(Bg).bounds]))
        if a in court and b in court and court[a].intersects(court[b]):
            ar=ov(court[a],court[b])
            if ar>1e-4: outC.append((round(ar,3),a,b,[round(v,2) for v in court[a].intersection(court[b]).bounds]))
print('BODY overlaps',len(outB))
for o in sorted(outB,key=lambda t:-t[0]): print(' ',o)
print('COURTYARD overlaps',len(outC))
for o in sorted(outC,key=lambda t:-t[0]): print(' ',o)
