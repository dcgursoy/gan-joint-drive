"""Free spots for an R0402 (courtyard 1.95 x 1.05, pads 0.5 x 0.6 at +-0.5) on the top side of a board dump."""
import sys
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree
dump = sys.argv[1]; X0, Y0, X1, Y1 = map(float, sys.argv[2:6]); skip = set(sys.argv[6:])
rows = [l.rstrip("\n").split("|") for l in open(dump, encoding="utf-8")][1:]
segs = [LineString([(float(r[5]), float(r[6])), (float(r[7]), float(r[8]))]) for r in rows if r[0] == "track" and r[1] == "Mechanical Layer 15"]
court = list(polygonize(unary_union(segs)))
# drop the courtyards of the parts being moved (their pad centres)
skip_pts = [Point(float(r[5]), float(r[6])) for r in rows if r[0] == "pad" and r[3] in skip]
court = [c for c in court if not any(c.contains(p) for p in skip_pts)]
cu = []
for r in rows:
    if r[0] == "pad" and r[1] in ("Top Layer", "Multi Layer") and r[3] not in skip:
        x, y, w, h, rot = float(r[5]), float(r[6]), float(r[9]), float(r[10]), float(r[11] or 0)
        if abs(rot - 90) < 1 or abs(rot - 270) < 1: w, h = h, w
        cu.append(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2))
    elif r[0] == "via":
        cu.append(Point(float(r[5]), float(r[6])).buffer(float(r[9]) / 2))
    elif r[0] == "track" and r[1] == "Top Layer":
        cu.append(LineString([(float(r[5]), float(r[6])), (float(r[7]), float(r[8]))]).buffer(float(r[9]) / 2))
    elif r[0] in ("poly", "region") and r[1] == "Top Layer" and r[2]:
        pts = [tuple(map(float, p.split(","))) for p in r[-1].strip(";").split(";") if p]
        if len(pts) >= 3: cu.append(Polygon(pts).buffer(0))
tc, tu = STRtree(court), STRtree(cu)
hits = []
y = Y0
while y <= Y1:
    x = X0
    while x <= X1:
        for rot in (0, 90):
            cw, ch = (1.95, 1.05) if rot == 0 else (1.05, 1.95)
            cy = box(x - cw / 2, y - ch / 2, x + cw / 2, y + ch / 2)
            if any(court[i].intersects(cy) and court[i].intersection(cy).area > 1e-4 for i in tc.query(cy)):
                continue
            pads = [box(x + dx - 0.25, y - 0.3, x + dx + 0.25, y + 0.3) for dx in (-0.5, 0.5)] if rot == 0 else \
                   [box(x - 0.3, y + dy - 0.25, x + 0.3, y + dy + 0.25) for dy in (-0.5, 0.5)]
            pz = unary_union(pads).buffer(0.2)
            if any(cu[i].intersects(pz) for i in tu.query(pz)):
                continue
            hits.append((round(x, 2), round(y, 2), rot))
        x += 0.1
    y += 0.1
print(len(hits))
# cluster
from collections import defaultdict
cl = defaultdict(list)
for h in hits:
    cl[(round(h[0]), round(h[1]), h[2])].append(h)
for k in sorted(cl):
    v = cl[k]; print(k, len(v), v[len(v) // 2])
