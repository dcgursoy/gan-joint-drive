"""testvia.py: place one unmasked test via (0.6/0.3) per net on the net's own copper (D-060).
Env as board_route (BOARD_DUMP, L5_OBST, L5_FULL). Args: nets (comma list) out_plan court_file.
A candidate via must clear every other-net object on every layer (board_plan.gap_needed, pours that only block tracks
excepted), the ISO zones, hole-to-hole 0.254 against every via, and lie outside every top-side courtyard (probe access).
Candidates: points every 0.05 mm along the net's tracks (any layer: the barrel connects), or, for a net that is only a
pad, points within 1.5 mm of the pad joined by an L1 stub (0.15) that must clear L1. Best = largest slack."""
import sys, math, collections
import board_plan as LP
from board_plan import objs, gap_needed, ZONES
from shapely.geometry import Point, LineString
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree
nets = sys.argv[1].split(","); out = sys.argv[2]; court_file = sys.argv[3]
D, H = 0.6, 0.3
seg = collections.defaultdict(list)
for l in open(court_file, encoding="utf-8"):
    f = l.rstrip("\n").split("|")
    if f[0] == "C" and f[2] == "T":
        x1, y1, x2, y2 = map(float, f[3].split(","))
        seg[f[1]].append(LineString([(x1, y1), (x2, y2)]))
courts = [unary_union(list(polygonize(unary_union(s)))) for s in seg.values()]
courts = [c for c in courts if not c.is_empty]
ctree = STRtree(courts)
geo = [o[4] for o in objs]
otree = STRtree(geo)
placed = []
def slack_of(p, net, stub=None):
    probe = ("track", set(), net, "", None, "")
    s = 9.0
    pt = Point(p)
    for i in otree.query(pt.buffer(2.0)):
        o = objs[int(i)]
        if o[2] == net and net:
            continue
        if o[0] == "pour_t":
            continue
        g = gap_needed(o, probe)
        s = min(s, o[4].distance(pt) - g - D / 2)
        if stub is not None and "L1" in o[1] and o[0] != "pour_v":
            s = min(s, o[4].distance(stub) - g - 0.075)
        if s < 0:
            return s
    for o in objs:
        if o[0] == "via" and o[4].distance(pt) < 1.5:
            d_o = 2 * math.sqrt(o[4].area / math.pi); h_o = 0.3 if d_o >= 0.545 else (0.25 if d_o >= 0.495 else 0.2)
            s = min(s, o[4].centroid.distance(pt) - (0.26 + h_o / 2 + H / 2))
    for q, qn in placed:
        s = min(s, Point(q).distance(pt) - (0.26 + H) if qn == net else Point(q).distance(pt) - D - 0.15)
    for z in ZONES:
        s = min(s, z.distance(pt) - 0.15 - D / 2)
    for i in ctree.query(pt.buffer(D / 2)):
        if courts[int(i)].intersects(pt.buffer(D / 2)):
            return -1
    if math.hypot(*p) > 36.3:
        return -1
    return s
lines = []
for net in nets:
    best = None
    tracks = [o for o in objs if o[2] == net and o[0] == "track" and "@" in o[5]]
    cands = []
    for o in tracks:
        x1, y1, x2, y2 = map(float, o[5].split("@")[1].split(","))
        n = max(1, int(math.hypot(x2 - x1, y2 - y1) / 0.05))
        cands += [((x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n), None) for k in range(n + 1)]
    if not cands:
        pads = [o for o in objs if o[2] == net and o[0] == "pad" and "L1" in o[1]]
        for o in pads:
            c = o[4].centroid
            for dx in [i * 0.05 for i in range(-30, 31)]:
                for dy in [i * 0.05 for i in range(-30, 31)]:
                    p = (round(c.x + dx, 3), round(c.y + dy, 3))
                    if 0.45 <= math.hypot(dx, dy) <= 1.5:
                        cands.append((p, LineString([(c.x, c.y), p])))
    for p, st in cands:
        s = slack_of(p, net, st)
        if s >= 0 and (best is None or s > best[0]):
            best = (s, p, st)
    if best is None:
        print(net, "NO SPOT", len(cands), "candidates")
        continue
    s, p, st = best
    placed.append((p, net))
    lines.append(f"V|{net}|{p[0]:.3f}|{p[1]:.3f}|{D}|{H}")
    if st is not None:
        (ax, ay), (bx, by) = st.coords[0], st.coords[1]
        lines.append(f"T|{net}|L1|{ax:.3f}|{ay:.3f}|{bx:.3f}|{by:.3f}|0.15")
    print(net, "test via", (round(p[0], 3), round(p[1], 3)), "slack", round(s, 3), "stub" if st else "on track")
open(out, "w").write("\n".join(lines) + "\n")
print("wrote", out, len(lines))
