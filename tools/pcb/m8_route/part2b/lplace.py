"""Local placer for small parts (M8 part 2b): courtyard, L1 pad clearance and via feasibility on every layer.
python lplace.py dump spec.py   (spec defines LIFT, EXTRA_VIAS, EXTRA_TRACKS, PARTS, REGION, DEL_TRACKS, DEL_VIAS)
PARTS: list of dicts {ref, fp (C0402|R0402|FB0603|RA0804), nets {pad: net}, need_via {pad: d}, anchor (x, y),
       rots [..], box (x0, y0, x1, y1)}  - placed in order, each at the best feasible spot."""
import sys, math, os
from shapely.geometry import LineString, Point, Polygon, box
from shapely.affinity import rotate as srot
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree

FP = {   # pads (name, dx, dy, w, h) at rot 0, courtyard (w, h)
    "C0402": ([("1", -0.425, 0, 0.45, 0.55), ("2", 0.425, 0, 0.45, 0.55)], (1.75, 1.15)),
    "R0402": ([("1", -0.5, 0, 0.5, 0.6), ("2", 0.5, 0, 0.5, 0.6)], (1.95, 1.05)),
    "FB0603": ([("1", -0.675, 0, 0.65, 0.7), ("2", 0.675, 0, 0.65, 0.7)], (2.45, 1.4)),
    "TP1": ([("1", 0, 0, 1.0, 1.0)], (1.5, 1.5)),
    "RA0804": ([("1", -0.75, -0.575, 0.3, 0.65), ("2", -0.25, -0.575, 0.3, 0.65), ("3", 0.25, -0.575, 0.3, 0.65),
                ("4", 0.75, -0.575, 0.3, 0.65), ("8", -0.75, 0.575, 0.3, 0.65), ("7", -0.25, 0.575, 0.3, 0.65),
                ("6", 0.25, 0.575, 0.3, 0.65), ("5", 0.75, 0.575, 0.3, 0.65)], (2.1, 1.1)),
}
CLR = 0.15
LAY = {"Top Layer": "L1", "Mid Layer 2": "L3", "Mid Layer 4": "L5", "Bottom Layer": "L6"}
dump, specf = sys.argv[1], sys.argv[2]
S = {}
exec(open(specf, encoding="utf-8").read(), S)
LIFT = set(S.get("LIFT", []))
rows = [l.rstrip("\n").split("|") for l in open(dump, encoding="utf-8")][1:]


def near(a, b, tol=0.01):
    return abs(a - b) < tol


DEL_T = S.get("DEL_TRACKS", [])      # (net, layer, x0, y0, x1, y1): both ends inside
DEL_V = S.get("DEL_VIAS", [])        # (net, x, y)
obs = {L: [] for L in ("L1", "L3", "L5", "L6")}   # (geom, net)
court = []
segs = []
for r in rows:
    k, layer, net = r[0], r[1], r[2]
    f = lambda i: float(r[i])
    if k == "track" and layer == "Mechanical Layer 15":
        segs.append(LineString([(f(5), f(6)), (f(7), f(8))]))
        continue
    if k == "pad":
        if r[3] in LIFT:
            continue
        lays = ["L1", "L3", "L5", "L6"] if layer == "Multi Layer" else ([LAY[layer]] if layer in LAY else [])
        w, h, rot = f(9), f(10), f(11) if r[11] else 0
        g = srot(box(f(5) - w / 2, f(6) - h / 2, f(5) + w / 2, f(6) + h / 2), rot, origin=(f(5), f(6)))
        for L in lays:
            obs[L].append((g, net))
    elif k == "via":
        if any(n == net and near(x, f(5)) and near(y, f(6)) for n, x, y in DEL_V):
            continue
        g = Point(f(5), f(6)).buffer(f(9) / 2)
        for L in obs:
            obs[L].append((g, net))
    elif k == "track" and layer in LAY:
        x1, y1, x2, y2 = f(5), f(6), f(7), f(8)
        if any(n == net and LAY[layer] == L and all(bx0 <= x <= bx1 and by0 <= y <= by1 for x, y in ((x1, y1), (x2, y2)))
               for n, L, bx0, by0, bx1, by1 in DEL_T):
            continue
        obs[LAY[layer]].append((LineString([(x1, y1), (x2, y2)]).buffer(max(f(9), 0.01) / 2), net))
    elif k == "region" and layer in LAY and r[4] == "1":         # keep-out on one layer
        pts = [tuple(map(float, p.split(","))) for p in r[-1].strip(";").split(";") if p]
        if len(pts) >= 3:
            obs[LAY[layer]].append((Polygon(pts).buffer(0), "__KO__"))
    elif k == "region" and layer == "Keep Out Layer":
        pts = [tuple(map(float, p.split(","))) for p in r[-1].strip(";").split(";") if p]
        if len(pts) >= 3:
            for L in obs:
                obs[L].append((Polygon(pts).buffer(0), "__KO__"))
for (net, x, y, d) in S.get("EXTRA_VIAS", []):
    for L in obs:
        obs[L].append((Point(x, y).buffer(d / 2), net))
for (net, L, pts, w) in S.get("EXTRA_TRACKS", []):
    obs[L].append((LineString(pts).buffer(w / 2), net))
for (L, poly, tag) in S.get("RESERVE", []):          # corridors kept free of vias (and of pads on L1)
    obs[L].append((Polygon(poly), "__RES__" + tag))
lift_pts = [Point(float(r[5]), float(r[6])) for r in rows if r[0] == "pad" and r[3] in LIFT]
court = [c for c in polygonize(unary_union(segs)) if not any(c.contains(p) for p in lift_pts)]
ISO = set(S.get("ISO_NETS", []))


def gap(n1, n2):
    if n1 == "__KO__" or n2 == "__KO__":
        return 0.15
    if (n1 in ISO) != (n2 in ISO):
        return 2.0
    return CLR


def trees():
    return {L: (STRtree([g for g, _ in obs[L]]), obs[L]) for L in obs}


def clear(g, net, layers, T, extra=0.0):
    for L in layers:
        tr, lst = T[L]
        for i in tr.query(g.buffer(2.1)):
            og, on = lst[int(i)]
            if on == net:
                continue
            if on.startswith("__RES__") and L != "L1":
                if g.intersects(og):
                    return False
                continue
            if on.startswith("__RES__"):
                continue
            if g.distance(og) < gap(net, on) - 1e-6 + extra:
                return False
    return True


def place(p, T, ctree, placed_court):
    pads0, (cw, ch) = FP[p["fp"]]
    best = None
    x0, y0, x1, y1 = p["box"]
    step = p.get("step", 0.05)
    ax, ay = p["anchor"]
    x = x0
    while x <= x1 + 1e-9:
        y = y0
        while y <= y1 + 1e-9:
            for rot in p.get("rots", (0, 90, 180, 270)):
                cr = srot(box(x - cw / 2, y - ch / 2, x + cw / 2, y + ch / 2), rot, origin=(x, y))
                if math.hypot(abs(x) + 1.3, abs(y) + 1.3) > 36.0:
                    continue
                bad = False
                for i in ctree.query(cr):
                    if court[int(i)].intersection(cr).area > 1e-4:
                        bad = True; break
                if bad or any(pc.intersection(cr).area > 1e-4 for pc in placed_court):
                    continue
                a = math.radians(rot)
                pads = []
                for name, dx, dy, w, h in pads0:
                    px, py = x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a)
                    g = srot(box(px - w / 2, py - h / 2, px + w / 2, py + h / 2), rot, origin=(px, py))
                    pads.append((name, px, py, g))
                ok = True
                for name, px, py, g in pads:
                    if not clear(g, p["nets"].get(name, "__NC__" + name), ["L1"], T):
                        ok = False; break
                if not ok:
                    continue
                vias = []
                for name, px, py, g in pads:
                    d = p.get("need_via", {}).get(name)
                    if not d:
                        continue
                    net = p["nets"][name]
                    found = None
                    cands = sorted(((px + ox, py + oy) for ox in [i * 0.05 for i in range(-8, 9)] for oy in [i * 0.05 for i in range(-8, 9)]),
                                   key=lambda q: math.dist(q, (px, py)))
                    for vx, vy in cands:
                        vg = Point(vx, vy).buffer(d / 2)
                        if vg.distance(g) > 0.0 and not p.get("stub_ok", True):
                            continue
                        if math.dist((vx, vy), (px, py)) > p.get("via_reach", 0.45):
                            break
                        if not clear(vg, net, ["L1", "L3", "L5", "L6"], T):
                            continue
                        if any(vg.distance(Point(qx, qy)) < 0.15 + qd / 2 - 1e-6 for qx, qy, qd, qn in vias if qn != net):
                            continue
                        # the stub (if any) must clear L1
                        if vg.distance(g) > 0 and not clear(LineString([(px, py), (vx, vy)]).buffer(0.1), net, ["L1"], T):
                            continue
                        # other pads of this part
                        if any(vg.distance(og) < 0.15 for on_, _, _, og in pads if p["nets"].get(on_, "__NC__") != net):
                            continue
                        found = (vx, vy, d, net)
                        break
                    if not found:
                        ok = False; break
                    vias.append(found)
                if not ok:
                    continue
                score = math.dist((x, y), (ax, ay)) + sum(math.dist((v[0], v[1]), (ax, ay)) * 0.0 for v in vias)
                if best is None or score < best[0]:
                    best = (score, x, y, rot, pads, vias, cr)
            y += step
        x += step
    return best


T = trees()
ctree = STRtree(court)
placed_court = []
out = []
for p in S["PARTS"]:
    b = place(p, T, ctree, placed_court)
    if b is None:
        print("NO SPOT", p["ref"])
        out.append((p["ref"], None))
        continue
    score, x, y, rot, pads, vias, cr = b
    print(f"{p['ref']} at ({x:.2f},{y:.2f}) rot {rot}  d={score:.2f}  vias {[(round(v[0],3), round(v[1],3), v[2], v[3]) for v in vias]}")
    placed_court.append(cr)
    for name, px, py, g in pads:
        obs["L1"].append((g, p["nets"].get(name, "__NC__" + name)))
    for vx, vy, d, net in vias:
        for L in obs:
            obs[L].append((Point(vx, vy).buffer(d / 2), net))
    T = trees()
    out.append((p["ref"], (round(x, 3), round(y, 3), rot, [(round(v[0], 3), round(v[1], 3), v[2], v[3]) for v in vias])))
import json
json.dump(out, open(specf + ".out.json", "w"), indent=1)
