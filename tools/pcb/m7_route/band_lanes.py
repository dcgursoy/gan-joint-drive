"""Free L3 width across the DC-link band, per y slice: how many 0.15 mm lanes at 0.31 mm pitch fit, with and
without the supply tracks that run along the band."""
import numpy as np
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
rows = [l.rstrip("\n").split("|") for l in open("board_full.psv", encoding="utf-8")][1:]
vias, trks = [], []
for r in rows:
    if r[0] == "via":
        x, y, d = float(r[5]), float(r[6]), float(r[9])
        if -16 < y < -4.5:
            vias.append((r[2], Point(x, y).buffer(d / 2 + 0.16 + 0.075, 16)))
    if r[0] == "track" and r[1] == "Mid Layer 2":
        g = LineString([(float(r[5]), float(r[6])), (float(r[7]), float(r[8]))])
        if g.intersects(box(-31, -15.2, 31, -5.2)):
            trks.append((r[2], g.buffer(float(r[9]) / 2 + 0.16 + 0.075, 8)))
X = np.arange(-29.5, 29.5, 0.01)
def free(blocks, y):
    line = LineString([(-29.5, y), (29.5, y)])
    bl = unary_union([g for _, g in blocks if g.intersects(line)])
    fr = line.difference(bl)
    segs = list(getattr(fr, "geoms", [fr]))
    return sum(int(s.length // 0.31) + (1 if s.length >= 0.0 else 0) - (0 if s.length >= 0.0 else 0) for s in segs if s.length > 0), segs
for label, blocks in (("vias only", vias), ("vias + supply tracks", vias + trks)):
    worst = None
    for y in np.arange(-14.9, -5.5, 0.05):
        n, segs = free(blocks, y)
        if worst is None or n < worst[0]:
            worst = (n, y, [(round(s.bounds[0], 2), round(s.bounds[2], 2)) for s in segs])
    print(label, "-> fewest lanes", worst[0], "at y", round(worst[1], 2))
    print("   free intervals there:", worst[2])
print("supply tracks in band:", sorted(set(n for n, _ in trks)))
