"""Pieces of P3V3_L5 after cutting it with other nets' L5 tracks and vias (clearance as the pour's: 0.2 mm, HV 0.3)."""
import sys
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
dump, plans = sys.argv[1], sys.argv[2:]
rows = [l.rstrip("\n").split("|") for l in open(dump, encoding="utf-8")][1:]
p3 = [Polygon([tuple(map(float, p.split(","))) for p in r[-1].strip(";").split(";")]) for r in rows if r[0] == "poly" and r[4] == "P3V3_L5"][0]
cuts = []
dels = []
for pf in plans:
    for l in open(pf):
        f = l.strip().split("|")
        if f[0] == "D" and f[2] == "L5": dels.append((f[1], tuple(map(float, f[3:7]))))
def deleted(net, x1, y1, x2, y2):
    return any(n == net and b[0] <= min(x1, x2) and max(x1, x2) <= b[2] and b[1] <= min(y1, y2) and max(y1, y2) <= b[3] for n, b in dels)
for r in rows:
    if r[0] == "track" and r[1] == "Mid Layer 4" and r[2] != "+3V3":
        x1, y1, x2, y2, w = map(float, r[5:10])
        if not deleted(r[2], x1, y1, x2, y2):
            cuts.append(LineString([(x1, y1), (x2, y2)]).buffer(w / 2 + 0.2))
    elif r[0] == "via" and r[2] != "+3V3":
        cuts.append(Point(float(r[5]), float(r[6])).buffer(float(r[9]) / 2 + 0.2))
for pf in plans:
    for l in open(pf):
        f = l.strip().split("|")
        if f[0] == "T" and f[2] == "L5" and f[1] != "+3V3":
            cuts.append(LineString([(float(f[3]), float(f[4])), (float(f[5]), float(f[6]))]).buffer(float(f[7]) / 2 + 0.2))
        elif f[0] == "V" and f[1] != "+3V3":
            cuts.append(Point(float(f[2]), float(f[3])).buffer(float(f[4]) / 2 + 0.2))
left = p3.buffer(-0.2).difference(unary_union(cuts))
parts = list(left.geoms) if left.geom_type == "MultiPolygon" else [left]
parts = sorted(parts, key=lambda g: -g.area)
print(len(parts), "pieces:", [(round(g.area, 2), [round(v, 1) for v in g.bounds]) for g in parts[:6]])
