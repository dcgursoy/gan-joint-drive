"""C-009 check for the VBUS planes after signal vias are allowed through them (M7, south strip of the DC-link band).
For every vertical slice x across the band (x -29..29), the VBUS copper height left on L5 and on L6 after each
foreign via's clearance hole (via diameter + 2 x 0.25 mm HV clearance) and each foreign via already there.
Usage: python vbus_width.py <dump.psv> [plan.txt ...]   (plan files add the planned vias)"""
import sys
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

dump = sys.argv[1]
rows = [l.rstrip("\n").split("|") for l in open(dump, encoding="utf-8")][1:]
LAY = {"Mid Layer 4": "L5", "Bottom Layer": "L6"}
planes = {}
holes = []
for r in rows:
    if r[0] == "poly" and r[2] == "VBUS" and r[1] in LAY:
        pts = [tuple(map(float, p.split(","))) for p in r[-1].split(";") if p]
        planes[LAY[r[1]]] = Polygon(pts).buffer(0)
    elif r[0] == "via" and r[2] != "VBUS":
        holes.append(Point(float(r[5]), float(r[6])).buffer(float(r[9]) / 2 + 0.25, 24))
n_new = 0
for plan in sys.argv[2:]:
    for line in open(plan, encoding="utf-8"):
        f = line.strip().split("|")
        if f[0] == "V" and f[1] != "VBUS":
            holes.append(Point(float(f[2]), float(f[3])).buffer(float(f[4]) / 2 + 0.25, 24))
            n_new += 1
hole_u = unary_union(holes)
for L, pg in sorted(planes.items()):
    cu = pg.difference(hole_u)
    worst = (99, None)
    for i in range(0, 581):
        x = -29.0 + i * 0.1
        sl = LineString([(x, -15.2), (x, -5.2)])
        h_full = pg.intersection(sl).length
        h = cu.intersection(sl).length
        if h_full > 9.0 and h < worst[0]:
            worst = (h, x, h_full)
    print(f"{L}: narrowest band cross-section {worst[0]:.2f} mm at x {worst[1]:.1f} (plane alone {worst[2]:.2f} mm)")
print(f"{n_new} planned vias of other nets counted, {len(holes)} holes in all")
