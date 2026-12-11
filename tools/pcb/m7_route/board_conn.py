"""Board-wide offline connectivity from board_full.psv (dump_board.pas): for every net, union-find the copper that
touches on a shared layer (pads, tracks, arcs, vias, fills, net regions, pour outlines). Prints the nets in more
than one piece with the pads of each piece; writes open_nets.json.
usage: python board_conn.py [dump.psv]"""
import json, math, sys
from collections import defaultdict
from shapely.geometry import LineString, Point, Polygon, box
from shapely.affinity import rotate
from shapely.strtree import STRtree

LAY = {"Top Layer": "L1", "Mid Layer 1": "L2", "Mid Layer 2": "L3", "Mid Layer 3": "L4", "Mid Layer 4": "L5",
       "Bottom Layer": "L6"}
ALL = {"L1", "L2", "L3", "L4", "L5", "L6"}


def load(path):
    rows = [l.rstrip("\n").split("|") for l in open(path, encoding="utf-8")][1:]
    objs = []   # (kind, layers, net, label, geom)
    for r in rows:
        k, layer, net = r[0], r[1], r[2]
        f = lambda i: float(r[i])
        if k == "pad":
            lays = ALL if layer == "Multi Layer" else ({LAY[layer]} if layer in LAY else set())
            if not lays:
                continue
            x, y, w, h = f(5), f(6), f(9), f(10)
            if w <= 0 or h <= 0:
                continue
            g = rotate(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), f(11), origin=(x, y))
            objs.append(("pad", lays, net, f"{r[3]}-{r[4]}", g))
        elif k == "via":
            objs.append(("via", ALL, net, f"via({r[5]},{r[6]})", Point(f(5), f(6)).buffer(f(9) / 2, 16)))
        elif k == "track" and layer in LAY:
            g = LineString([(f(5), f(6)), (f(7), f(8))]).buffer(max(f(9), 0.01) / 2, 8)
            objs.append(("track", {LAY[layer]}, net, f"trk {LAY[layer]}", g))
        elif k == "arc" and layer in LAY:
            cx, cy, a0, a1, w, rad = f(5), f(6), f(7), f(8), f(9), f(10)
            if a1 < a0:
                a1 += 360
            n = max(4, int((a1 - a0) / 10))
            pts = [(cx + rad * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                    cy + rad * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
            objs.append(("arc", {LAY[layer]}, net, f"arc {LAY[layer]}", LineString(pts).buffer(w / 2, 8)))
        elif k == "fill" and layer in LAY:
            objs.append(("fill", {LAY[layer]}, net, "fill", box(min(f(5), f(7)), min(f(6), f(8)), max(f(5), f(7)), max(f(6), f(8)))))
        elif k in ("region", "poly") and layer in LAY and net and (k == "poly" or r[4] == "0"):
            pts = [tuple(map(float, p.split(","))) for p in r[-1].split(";") if p]
            if len(pts) >= 3:
                g = Polygon(pts).buffer(0)
                objs.append((k, {LAY[layer]}, net, f"{k} {r[4] if k == 'poly' else ''} {LAY[layer]}", g))
    return objs


def pieces(objs):
    bynet = defaultdict(list)
    for o in objs:
        if o[2]:
            bynet[o[2]].append(o)
    out = {}
    for net, items in bynet.items():
        parent = list(range(len(items)))

        def fnd(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        tree = STRtree([o[4] for o in items])
        for i, a in enumerate(items):
            for j in tree.query(a[4]):
                j = int(j)
                if j <= i:
                    continue
                b = items[j]
                if (a[1] & b[1]) and a[4].intersects(b[4]):
                    parent[fnd(i)] = fnd(j)
        groups = defaultdict(list)
        for i, o in enumerate(items):
            groups[fnd(i)].append(o)
        pads = [sorted(o[3] for o in g if o[0] == "pad") for g in groups.values()]
        pads = [p for p in pads if p]     # copper with no pad (stubs) does not count as a piece to join
        if len(pads) > 1:
            out[net] = pads
    return out


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "board_full.psv"
    objs = load(path)
    op = pieces(objs)
    json.dump(op, open("open_nets.json", "w"), indent=0)
    print(len(op), "nets open")
    for net, ps in sorted(op.items()):
        print(f"{net}: {len(ps)} pieces: " + " | ".join(",".join(p) for p in ps)[:300])
