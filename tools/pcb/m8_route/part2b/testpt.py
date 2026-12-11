"""testpt.py: one test point per net, no parts (D-060). Tries, in order:
 A) a free 0.6 mm round pad on L1, centred on one of the net's L1 tracks (needs only L1 clear);
 B) one of the net's existing vias, untented on top (needs no body over it);
 C) a free 0.6 mm L1 pad within 2 mm of one of the net's L1 pads, joined by a 0.15 L1 stub.
Every candidate keeps clear of component bodies (Mech 13 outlines + 0.1), the board edge, and other test points.
Args: nets out_plan body_file. Output lines: P|net|x|y|0.6 (free pad), U|net|x|y (untent via), T|... (stub)."""
import sys, math, collections
import board_plan as LP
from board_plan import objs, gap_needed
from shapely.geometry import Point, LineString
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree
nets = sys.argv[1].split(","); out = sys.argv[2]; body_file = sys.argv[3]
D = 0.6
seg = collections.defaultdict(list)
for l in open(body_file, encoding="utf-8"):
    f = l.rstrip("\n").split("|")
    if f[0] == "C" and f[2] == "T":
        x1, y1, x2, y2 = map(float, f[3].split(","))
        seg[f[1]].append(LineString([(x1, y1), (x2, y2)]))
bodies = []
for s in seg.values():
    ps = list(polygonize(unary_union(s)))
    bodies.append(unary_union(ps) if ps else unary_union(s).convex_hull)
btree = STRtree(bodies)
l1 = [o for o in objs if "L1" in o[1]]
ltree = STRtree([o[4] for o in l1])
placed = []
def body_free(pt, r):
    return not any(bodies[int(i)].intersects(pt.buffer(r + 0.1)) for i in btree.query(pt.buffer(r + 0.1)))
def l1_slack(geom, net, extra):
    probe = ("track", set(), net, "", None, "")
    s = 9.0
    for i in ltree.query(geom.buffer(2.0)):
        o = l1[int(i)]
        if o[2] == net and net:
            continue
        if o[0] in ("pour_t", "pour_v"):
            continue
        s = min(s, o[4].distance(geom) - gap_needed(o, probe) - extra)
        if s < 0:
            return s
    for q, qn in placed:
        if qn != net:
            s = min(s, Point(q).distance(geom) - D - 0.15)
    return s
lines = []
for net in nets:
    found = None
    # A) on an L1 track
    best = None
    for o in objs:
        if o[2] == net and o[0] == "track" and o[1] == {"L1"} and "@" in o[5]:
            x1, y1, x2, y2 = map(float, o[5].split("@")[1].split(","))
            n = max(1, int(math.hypot(x2 - x1, y2 - y1) / 0.05))
            for k in range(n + 1):
                p = (x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n); pt = Point(p)
                if math.hypot(*p) > 36.0 or not body_free(pt, D / 2):
                    continue
                s = l1_slack(pt, net, D / 2)
                if s >= 0 and (best is None or s > best[0]):
                    best = (s, p)
    if best:
        found = ("P", best[1], best[0], None)
    # B) an existing via, untented
    if not found:
        for o in objs:
            if o[2] == net and o[0] == "via":
                c = o[4].centroid
                r = math.sqrt(o[4].area / math.pi)
                if body_free(c, r):
                    found = ("U", (c.x, c.y), 0.0, None); break
    # C) near an L1 pad with a stub
    if not found:
        best = None
        for o in objs:
            if o[2] == net and o[0] == "pad" and "L1" in o[1]:
                c = o[4].centroid
                for dx in [i * 0.05 for i in range(-40, 41)]:
                    for dy in [i * 0.05 for i in range(-40, 41)]:
                        if not 0.6 <= math.hypot(dx, dy) <= 2.0:
                            continue
                        p = (round(c.x + dx, 3), round(c.y + dy, 3)); pt = Point(p)
                        if not body_free(pt, D / 2):
                            continue
                        st = LineString([(c.x, c.y), p])
                        s = min(l1_slack(pt, net, D / 2), l1_slack(st, net, 0.075))
                        if s >= 0 and (best is None or s - 0.05 * math.hypot(dx, dy) > best[0]):
                            best = (s - 0.05 * math.hypot(dx, dy), p, st)
        if best:
            found = ("P", best[1], best[0], best[2])
    if not found:
        print(net, "NO TEST POINT"); continue
    kind, p, s, st = found
    placed.append((p, net))
    if kind == "P":
        lines.append(f"P|{net}|{p[0]:.3f}|{p[1]:.3f}|{D}")
    else:
        lines.append(f"U|{net}|{p[0]:.4f}|{p[1]:.4f}")
    if st is not None:
        (ax, ay), (bx, by) = st.coords[0], st.coords[1]
        lines.append(f"T|{net}|L1|{ax:.3f}|{ay:.3f}|{bx:.3f}|{by:.3f}|0.15")
    print(net, {"P": "L1 pad", "U": "untented via"}[kind], (round(p[0], 3), round(p[1], 3)), "slack", round(s, 3), "stub" if st else "")
open(out, "w").write("\n".join(lines) + "\n")
print("wrote", out, len(lines))
