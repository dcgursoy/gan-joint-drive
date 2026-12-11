"""Free spots for a footprint on the top side: python freespots3.py dump X0 Y0 X1 Y1 cw ch "pads" [skip refs]
pads = "dx,dy,w,h;..." in rot-0 frame; tries rot 0 and 90. Courtyards (Mech 15) must not overlap; pads keep 0.2 from top copper."""
import sys, math, os
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree
STEP = float(os.environ.get("STEP", "0.25"))
dump = sys.argv[1]; X0, Y0, X1, Y1 = map(float, sys.argv[2:6]); CW, CH = map(float, sys.argv[6:8])
PADS = [tuple(map(float, p.split(","))) for p in sys.argv[8].split(";") if p]
skip = set(sys.argv[9:])
rows = [l.rstrip("\n").split("|") for l in open(dump, encoding="utf-8")][1:]
import collections as _c
_seg = _c.defaultdict(list)
for _l in open(os.environ.get("BODIES", "bodies.txt"), encoding="utf-8"):
    _f = _l.rstrip("\n").split("|")
    if _f[0] == "C" and _f[2] == "B" and _f[1] not in skip:
        _x1, _y1, _x2, _y2 = map(float, _f[3].split(","))
        _seg[_f[1]].append(LineString([(_x1, _y1), (_x2, _y2)]))
court = []
for _ref, _ss in _seg.items():
    _ps = list(polygonize(unary_union(_ss)))
    court.append(unary_union(_ps) if _ps else unary_union(_ss).envelope)
MOVED = {}
for _m in os.environ.get("MOVED", "").split(";"):
    if _m: _r, _dx, _dy = _m.split(","); MOVED[_r] = (float(_dx), float(_dy))
skip_pts = [Point(float(r[5]), float(r[6])) for r in rows if r[0] == "pad" and r[3] in skip]

cu = []
for r in rows:
    if r[0] == "pad" and r[1] in ("Bottom Layer", "Multi Layer") and r[3] not in skip:
        x, y, w, h, rot = float(r[5]), float(r[6]), float(r[9]), float(r[10]), float(r[11] or 0)
        if abs(rot - 90) < 1 or abs(rot - 270) < 1: w, h = h, w
        cu.append(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2))
    elif r[0] == "via":
        cu.append(Point(float(r[5]), float(r[6])).buffer(float(r[9]) / 2))
    elif r[0] == "track" and r[1] == "Bottom Layer":
        cu.append(LineString([(float(r[5]), float(r[6])), (float(r[7]), float(r[8]))]).buffer(float(r[9]) / 2))
    elif r[0] == "region" and r[1] == "Keep Out Layer":
        pts = [tuple(map(float, p.split(","))) for p in r[-1].strip(";").split(";") if p]
        if len(pts) >= 3: cu.append(Polygon(pts).buffer(0))
    elif r[0] in ("poly", "region") and r[1] == "Bottom Layer" and r[2] and r[2] != "GND":
        pts = [tuple(map(float, p.split(","))) for p in r[-1].strip(";").split(";") if p]
        if len(pts) >= 3: cu.append(Polygon(pts).buffer(0))
tc, tu = STRtree(court), STRtree(cu)
hits = []
y = Y0
while y <= Y1:
    x = X0
    while x <= X1:
        for rot in (0, 90):
            cw, ch = (CW, CH) if rot == 0 else (CH, CW)
            cy = box(x - cw / 2, y - ch / 2, x + cw / 2, y + ch / 2)
            if math.hypot(abs(x) + cw / 2, abs(y) + ch / 2) > 36.3:
                continue
            if any(court[i].intersects(cy) and court[i].intersection(cy).area > 1e-4 for i in tc.query(cy)):
                continue
            pads = []
            for dx, dy, w, h in PADS:
                if rot == 90: dx, dy, w, h = -dy, dx, h, w
                pads.append(box(x + dx - w / 2, y + dy - h / 2, x + dx + w / 2, y + dy + h / 2))
            pz = unary_union(pads).buffer(0.2)
            if any(cu[i].intersects(pz) for i in tu.query(pz)):
                continue
            hits.append((round(x, 2), round(y, 2), rot))
        x += STEP
    y += STEP
print(len(hits))
from collections import defaultdict
cl = defaultdict(list)
for h in hits:
    cl[(round(h[0] / 2) * 2, round(h[1] / 2) * 2, h[2])].append(h)
for k in sorted(cl, key=lambda k: -len(cl[k]))[:40]:
    v = cl[k]; print(k, len(v), v[len(v) // 2])
