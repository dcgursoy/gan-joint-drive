"""Board-wide task runner (M7/M8) over board_plan + maze (from the M6 lan_route.py).
A task file (python) defines TASKS = [...] with:
  ("move", ref, x, y, rot, [(name, net, dx, dy, w, h), ...])   replace a part's pads in the model
  ("via_pad", net, "C407-2", d)        via in (or right beside) the pad
  ("connect", net, ["U401-6", "C407-2"], ["L1"], w)   join the terminals in order (each to the tree so far)
  ("region", net, layer, [(x, y), ...])   a pour on that layer (model + gen as place_polygon_pour)
Usage: python lan_route.py taskfile.py [gen out.pas]"""
import sys, math, json
import numpy as np
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
import board_plan as LP
from board_plan import objs, via, trk, check, PLAN, ZONES, gap_needed, part, OPEN_VIA, OPEN_L6
from shapely.geometry import LineString as _LS
from maze import Grid, blocked_masks, astar, simplify

LAYERS = ["L1", "L3", "L5", "L6"]
objs.append(("track", {"L1"}, "__KEEPOUT__", "U401", box(-3.2, 10.3, 3.2, 16.7), "U401 exposed pad area"))
BASE = len(objs)
REGIONS = []
DELETES = []
RENETS = []
DELVIAS = []
MOVES = []


def find(term, net):
    if term.startswith("pt:"):
        x, y, L = term[3:].split(",")
        return ("pt", {L}, net, "", Point(float(x), float(y)).buffer(0.02, 8), term)   # one grid cell
    for o in objs:
        if o[0] == "pad" and o[5].rstrip("*") == term:
            return o
        if o[0] == "via" and term.startswith("via") and o[5].endswith(term[3:]) and o[2] == net:
            return o
    raise KeyError(term)


def grid_for(geoms, margin=2.5):
    b = unary_union(geoms).bounds
    q = lambda v, f: round(f((v) / 0.05) * 0.05, 4)      # grid on 0.05 mm multiples, so waypoints are cells
    return Grid((q(b[0] - margin, math.floor), q(b[1] - margin, math.floor), q(b[2] + margin, math.ceil), q(b[3] + margin, math.ceil)), 0.05)


def add_path(net, path, g, w, vd):
    segs = simplify(g, path)
    for s in segs:
        if s[0] == "trk":
            trk(net, s[1], s[2], w if s[1] != "L3" else max(w, 0.1445))
        else:
            via(net, s[1], s[2], vd, 0.2 if vd < 0.5 else 0.3)
    return segs


def via_pad(net, term, d):
    o = find(term, net)
    c = o[4].centroid
    g = grid_for([o[4]], 3.0)
    _, vb = blocked_masks(g, objs, ZONES, gap_needed, net, 0.2, d, layers=LAYERS)
    i, j = g.idx(c.x, c.y)
    if not vb[i, j]:
        via(net, round(c.x, 4), round(c.y, 4), d, 0.2 if d < 0.5 else 0.3)
        return ("in pad", c.x, c.y)
    # nearest via spot reachable on L1 from the pad
    tb, vb = blocked_masks(g, objs, ZONES, gap_needed, net, 0.3, d, layers=LAYERS)
    tm = {L: np.zeros((g.nx, g.ny), bool) for L in LAYERS}
    tm["L1"] = ~vb & ~tb["L1"]
    src = [("L1", int(a), int(b), 4.0 * math.dist(g.pt(int(a), int(b)), (c.x, c.y))) for a, b in np.argwhere(g.mask(o[4]) & ~tb["L1"])]
    p = astar(g, tb, np.ones_like(vb), src, tm, layers=LAYERS)
    if p is None:
        return None
    L, i, j = p[-1]
    x, y = g.pt(i, j)
    add_path(net, p, g, 0.3, d)
    via(net, round(x, 4), round(y, 4), d, 0.2 if d < 0.5 else 0.3)
    return ("beside", x, y)


def via_in(net, term, d, region, w=0.3):
    """A via for a pad inside a plane outline (region, shapely): in the pad if the pad's centre is inside and
    legal, else at the nearest legal spot inside the region reachable on L1 from the pad."""
    o = find(term, net)
    c = o[4].centroid
    g = grid_for([o[4], region.intersection(o[4].centroid.buffer(8.0))], 1.0)
    tb, vb = blocked_masks(g, objs, ZONES, gap_needed, net, w, d, layers=LAYERS)
    inside = g.mask(region.buffer(-0.05))
    i, j = g.idx(c.x, c.y)
    if 0 <= i < g.nx and 0 <= j < g.ny and inside[i, j] and not vb[i, j]:
        via(net, round(c.x, 4), round(c.y, 4), d, 0.2 if d < 0.5 else 0.3)
        return ("in pad", round(c.x, 3), round(c.y, 3))
    tm = {L: np.zeros((g.nx, g.ny), bool) for L in LAYERS}
    tm["L1"] = ~vb & ~tb["L1"] & inside
    src = [("L1", int(a), int(b), 4.0 * math.dist(g.pt(int(a), int(b)), (c.x, c.y))) for a, b in np.argwhere(g.mask(o[4]) & ~tb["L1"])]
    p = astar(g, tb, np.ones_like(vb), src, tm, layers=LAYERS)
    if p is None:
        return None
    L, i, j = p[-1]
    x, y = g.pt(i, j)
    segs = add_path(net, p, g, w, d)
    via(net, round(x, 4), round(y, 4), d, 0.2 if d < 0.5 else 0.3)
    return ("beside", round(x, 3), round(y, 3), round(sum(math.dist(a, b) for s in segs if s[0] == "trk" for a, b in zip(s[2], s[2][1:])), 2))


def connect(net, terms, layers, w, vd=0.45):
    t0 = find(terms[0], net)
    tree = [(t0[4], set(t0[1]))]          # copper known connected: (geometry, the layers it is on)
    pad_idx = {0} if t0[0] in ("pad", "via") else set()      # pads and vias are left from their centre
    log = []
    last_pt = None
    for t in terms[1:]:
        to = find(t, net)
        g = grid_for([gm for gm, _ in tree] + [to[4]], 4.0)
        tb, vb = blocked_masks(g, objs, ZONES, gap_needed, net, w, vd, layers=LAYERS, allowed_layers=layers)
        src = []
        for k, (geom, gl) in enumerate([last_pt] if last_pt else tree):
            m = g.mask(geom)
            is_pad = (k in pad_idx) and not last_pt
            c = geom.centroid
            for L in gl & set(layers):
                cells = np.argwhere(m & ~tb[L])
                if is_pad:                    # leave a pad from its centre line: start cost 4x the offset
                    src += [(L, int(a), int(b), 4.0 * math.dist(g.pt(int(a), int(b)), (c.x, c.y))) for a, b in cells]
                else:
                    src += [(L, int(a), int(b)) for a, b in cells[::2]]
        tm = {L: np.zeros((g.nx, g.ny), bool) for L in LAYERS}
        for L in to[1] & set(layers):
            tm[L] = g.mask(to[4] if to[0] == "pt" else to[4].buffer(-0.03)) & ~tb[L]
        p = astar(g, tb, vb, src, tm, layers=LAYERS)
        if p is None:
            log.append((t, "NO PATH"))
            continue
        n0 = len(objs)
        segs = add_path(net, p, g, w, vd)
        tree += [(o[4], set(o[1])) for o in objs[n0:]]
        if to[0] != "pt":                 # a waypoint is a target, not copper
            if to[0] in ("pad", "via"):
                pad_idx.add(len(tree))
            tree.append((to[4], set(to[1])))
            last_pt = None
        else:
            last_pt = (to[4], set(to[1]))
        log.append((t, round(sum(math.dist(a, b) for s in segs if s[0] == "trk" for a, b in zip(s[2], s[2][1:])), 2),
                    sum(1 for s in segs if s[0] == "via")))
    return log



def _pieces_of(net):
    """Copper pieces of net holding a pad, as lists of objs indices. Same-net pour outlines (LP.POURS, incl. the L5
    planes that are not obstacles) join the copper they touch but are not returned."""
    items = [k for k, o in enumerate(objs) if o[2] == net and o[0] in ("pad", "via", "track")]
    geo = [objs[k][4] for k in items] + [g for (n, L), gs in LP.POURS.items() if n == net for g in gs]
    lay = [objs[k][1] for k in items] + [{L} for (n, L), gs in LP.POURS.items() if n == net for g in gs]
    idx = list(items) + [-1 - i for i in range(len(geo) - len(items))]
    parent = list(range(len(geo)))
    def f(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    from shapely.strtree import STRtree as _T
    tr = _T(geo)
    for a in range(len(geo)):
        for b in tr.query(geo[a]):
            b = int(b)
            if b > a and (lay[a] & lay[b]) and geo[a].intersects(geo[b]):
                parent[f(a)] = f(b)
    groups = {}
    for a in range(len(geo)):
        if idx[a] >= 0:
            groups.setdefault(f(a), []).append(idx[a])
    return [g for g in groups.values() if any(objs[k][0] == "pad" for k in g)]


def join(net, layers, w, vd=0.45, margin=3.0, skip=()):
    """Join every copper piece of net that holds a pad, nearest pair of pieces first (Prim). Each step routes from
    the tree's copper near the target to any copper of the target piece. Returns a log."""
    log = []
    for _ in range(60):
        ps = [p for p in _pieces_of(net) if not any(objs[k][0] == "pad" and objs[k][5].rstrip("*") in skip for k in p)]
        if len(ps) < 2:
            break
        # the piece with most pads is the tree; join the nearest other piece to it
        tree = max(ps, key=lambda p: sum(objs[k][0] == "pad" for k in p))
        tg = unary_union([objs[k][4] for k in tree])
        others = sorted([p for p in ps if p is not tree], key=lambda p: unary_union([objs[k][4] for k in p]).distance(tg))
        done = False
        for tgt in others:
            tgt_geom = unary_union([objs[k][4] for k in tgt])
            near = sorted(tree, key=lambda k: objs[k][4].distance(tgt_geom))[:12]
            for mg in (margin, margin + 4.0) + ((None,) if WHOLE_BOARD else ()):
                if mg is None:            # last try: the whole board on a 0.1 mm grid
                    g = Grid((-37.0, -37.0, 37.0, 37.0), 0.1)
                else:
                    g = grid_for([objs[k][4] for k in near[:1]] + [tgt_geom], mg)
                tb, vb = blocked_masks(g, objs, ZONES, gap_needed, net, w, vd, layers=LAYERS, allowed_layers=layers)
                src = []
                for k in tree:
                    o = objs[k]
                    if not o[4].intersects(box(g.x0, g.y0, g.x1, g.y1)):
                        continue
                    m = g.mask(o[4].buffer(-0.02) if o[0] == "pad" else o[4])
                    c = o[4].centroid
                    for L in o[1] & set(layers):
                        cells = np.argwhere(m & ~tb[L])
                        if o[0] in ("pad", "via"):
                            src += [(L, int(a), int(b), 3.0 * math.dist(g.pt(int(a), int(b)), (c.x, c.y))) for a, b in cells]
                        else:
                            src += [(L, int(a), int(b)) for a, b in cells[::2]]
                    if o[0] == "via":      # a via can also be left on any routing layer
                        for L in set(layers) - o[1]:
                            pass
                tm = {L: np.zeros((g.nx, g.ny), bool) for L in LAYERS}
                for k in tgt:
                    o = objs[k]
                    for L in o[1] & set(layers):
                        tm[L] |= g.mask(o[4].buffer(-0.03) if o[0] == "pad" else o[4]) & ~tb[L]
                if not src or not any(m.any() for m in tm.values()):
                    continue
                p = astar(g, tb, vb, src, tm, layers=LAYERS)
                if p is None:
                    continue
                segs = add_path(net, p, g, w, vd)
                ln = round(sum(math.dist(a, b) for s in segs if s[0] == "trk" for a, b in zip(s[2], s[2][1:])), 2)
                nv = sum(1 for s in segs if s[0] == "via")
                log.append((sorted(objs[k][5].rstrip("*") for k in tgt if objs[k][0] == "pad")[:3], ln, nv))
                done = True
                break
            if done:
                break
            log.append((sorted(objs[k][5].rstrip("*") for k in tgt if objs[k][0] == "pad")[:3], "NO PATH"))
        if not done:
            break
    return log

import os as _os
WHOLE_BOARD = _os.environ.get("WHOLE_BOARD") == "1"   # the slow 0.1 mm whole-board retry, off by default
OPENINGS = []
ns = {}
exec(open(sys.argv[1], encoding="utf-8").read(), ns)
for t in ns["TASKS"]:
    if t[0] == "move":
        _, ref, x, y, rot, pads = t[:6]
        side = t[6] if len(t) > 6 else "L1"           # "L6": the part goes to the bottom side
        gone = [k for k, o in enumerate(objs) if o[0] == "pad" and o[3] == ref]
        BASE -= sum(1 for k in gone if k < BASE)       # BASE stays on the first new object
        objs[:] = [o for k, o in enumerate(objs) if k not in gone]
        part(ref, x, y, rot, pads, side)
        MOVES.append((ref, x, y, rot))
        print("moved", ref)
    elif t[0] == "delete":
        _, net, lay, bx = t
        bb = box(*bx)
        before = len(objs)
        def _in(o):       # as apply_plan.pas judges it: both centre-line ends inside the box (dump tracks carry them)
            if "@" in o[5]:
                x1, y1, x2, y2 = map(float, o[5].split("@")[1].split(","))
                return all(bx[0] <= x <= bx[2] and bx[1] <= y <= bx[3] for x, y in ((x1, y1), (x2, y2)))
            return bb.contains(o[4])
        gone = [k for k, o in enumerate(objs) if o[0] == "track" and o[2] == net and o[1] == {lay} and _in(o)]
        if any(objs[k][5].startswith("TRK*") for k in gone):
            print("WARNING: delete removes planned copper (still in PLAN):", [objs[k][5] for k in gone if objs[k][5].startswith("TRK*")])
        BASE -= sum(1 for k in gone if k < BASE)       # BASE stays on the first new object
        objs[:] = [o for k, o in enumerate(objs) if k not in gone]
        DELETES.append((net, lay, bx))
        print("deleted", before - len(objs), net, lay)
    elif t[0] == "delvia":
        _, net, x, y = t
        gone = [k for k, o in enumerate(objs) if o[0] == "via" and o[2] == net and o[4].centroid.distance(Point(x, y)) < 0.01]
        if any(objs[k][5].startswith("VIA*") for k in gone):
            print("WARNING: delvia removes a planned via (still in PLAN):", net, x, y)
        BASE -= sum(1 for k in gone if k < BASE)
        objs[:] = [o for k, o in enumerate(objs) if k not in gone]
        DELVIAS.append((net, x, y))
        print("deleted via", net, x, y, len(gone))
    elif t[0] == "renet":
        _, n_from, n_to, bx = t
        bb = box(*bx)
        k = 0
        for idx, o in enumerate(objs):
            if o[0] in ("track", "via") and o[2] == n_from and bb.contains(o[4]):
                objs[idx] = (o[0], o[1], n_to) + o[3:]
                k += 1
        RENETS.append((n_from, n_to, bx))
        print("renet", k, n_from, "->", n_to)
    elif t[0] == "keepout":               # ("keepout", name, ["L1", ...], (x1, y1, x2, y2)): planner-only obstacle
        _, name, lays, bx = t
        objs.insert(0, ("track", set(lays), "__KEEPOUT__", name, box(*bx), f"{name} keep-out"))
        BASE += 1
        print("keep-out", name)
    elif t[0] == "delpad":                # ("delpad", net, x, y): a free pad (a test point, no component) leaves the model
        _, net, x, y = t
        gone = [k for k, o in enumerate(objs) if o[0] == "pad" and o[2] == net and not o[3] and o[4].centroid.distance(Point(x, y)) < 0.05]
        BASE -= sum(1 for k in gone if k < BASE)
        objs[:] = [o for k, o in enumerate(objs) if k not in gone]
        print("delpad", net, x, y, len(gone))
    elif t[0] == "padnet":                # ("padnet", "U301-30", "PWM_W"): a pin's net changes (schematic swap)
        _, term, newnet = t
        for idx, o in enumerate(objs):
            if o[0] == "pad" and o[5].rstrip("*") == term:
                objs[idx] = (o[0], o[1], newnet) + o[3:]
        print("padnet", term, newnet)
    elif t[0] == "tkeepout":              # ("tkeepout", name, ["L5"], box): tracks only (vias may pass)
        _, name, lays, bx = t
        objs.insert(0, ("pour_t", set(lays), "__KEEPOUT__", name, box(*bx), f"{name} track keep-out"))
        BASE += 1
        print("track keep-out", name)
    elif t[0] == "drop_keepout":
        gone = [k for k, o in enumerate(objs) if o[2] == "__KEEPOUT__" and o[3] == t[1]]
        BASE -= sum(1 for k in gone if k < BASE)      # keep BASE on the first new object
        objs[:] = [o for k, o in enumerate(objs) if k not in gone]
        print("dropped keep-out", t[1])
    elif t[0] == "trk":                   # hand-placed copper (exact; check() still judges it)
        _, net, lay, pts, w = t
        trk(net, lay, pts, w)
        print("trk", net, lay, len(pts) - 1, "segments")
    elif t[0] == "via":
        _, net, x, y, d = t
        via(net, x, y, d, 0.2 if d < 0.5 else 0.3)
        print("via", net, x, y)
    elif t[0] == "via_in":
        print("via_in", t[2], via_in(t[1], t[2], t[3], t[4]))
    elif t[0] == "via_pad":
        print("via", t[2], via_pad(t[1], t[2], t[3]))
    elif t[0] == "join":                  # ("join", net, layers, w[, vd[, skip]])
        r = join(t[1], t[2], t[3], *(t[4:5] or [0.45]), skip=(t[5] if len(t) > 5 else ()))
        print("join", t[1], r)
    elif t[0] == "connect":
        print("connect", t[1], connect(t[1], t[2], t[3], t[4]))
    elif t[0] == "open_via":              # ("open_via", x, y, half): square opening in the L2-L6 zone keep-outs
        OPEN_VIA.append(box(t[1] - t[3], t[2] - t[3], t[1] + t[3], t[2] + t[3]))
        OPENINGS.append(("via", t[1:]))
    elif t[0] == "open_l6":               # ("open_l6", [pts], half): channel in the L6 zone keep-out along a path
        OPEN_L6.append(_LS(t[1]).buffer(t[2], cap_style=2, join_style=2))
        OPENINGS.append(("l6", t[1:]))
    elif t[0] == "region":
        REGIONS.append(t)                 # an Altium pour: it clears round other nets, so it is no obstacle here
bad = check(BASE)
for b in sorted(bad)[:25]:
    print("VIOL", b)
print(len(bad), "violations")
if "gen" in sys.argv:
    from gen_pas import generate
    out = sys.argv[sys.argv.index("gen") + 1]
    print("script:", generate(PLAN, out, DELETES, RENETS, MOVES, DELVIAS))
    json.dump([[r[1], r[2], r[3]] for r in REGIONS], open(out + ".regions.json", "w"))
    json.dump(OPENINGS, open(out + ".openings.json", "w"))
    # the same copper as a plan file for apply_plan.pas (T: track, V: via, D: delete tracks in a box, X: delete via, M: move)
    with open(out[:-4] + ".plan.txt", "w", encoding="utf-8") as fp:
        for d in DELETES:
            fp.write(f"D|{d[0]}|{d[1]}|{d[2][0]}|{d[2][1]}|{d[2][2]}|{d[2][3]}\n")
        for d in DELVIAS:
            fp.write(f"X|{d[0]}|{d[1]}|{d[2]}\n")
        for m in MOVES:
            fp.write(f"M|{m[0]}|{m[1]}|{m[2]}|{m[3]}\n")
        for e in PLAN:
            if e[0] == "trk":
                for a, b in zip(e[3], e[3][1:]):
                    fp.write(f"T|{e[1]}|{e[2]}|{a[0]}|{a[1]}|{b[0]}|{b[1]}|{e[4]}\n")
            else:
                fp.write(f"V|{e[1]}|{e[2]}|{e[3]}|{e[4]}|{e[5]}\n")
    print("plan:", out[:-4] + ".plan.txt")

if "plot" in sys.argv:
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    k = sys.argv.index("plot")
    x0, y0, x1, y1 = [float(v) for v in sys.argv[k + 1:k + 5]]
    fig, axs = plt.subplots(1, 2, figsize=(26, 13 * (y1 - y0) / (x1 - x0) + 1))
    for ax, L in zip(axs, ["L1", "L6"]):
        for idx, o in enumerate(objs):
            if L not in o[1] or o[4].geom_type != "Polygon" or not o[4].intersects(box(x0, y0, x1, y1)):
                continue
            new = idx >= BASE
            c = {"pad": "gray", "via": "purple" if new else "black", "track": ("tab:red" if new else "tab:blue"), "pour": "pink"}[o[0]]
            if o[2] == "__KEEPOUT__":
                c = "orange"
            xs, ys = o[4].exterior.xy
            ax.fill(xs, ys, color=c, alpha=0.8 if new else 0.35, lw=0)
            if o[0] == "pad" and o[2] and L == "L1":
                ax.text(o[4].centroid.x, o[4].centroid.y, o[5].rstrip("*") + "\n" + o[2], fontsize=3.5, ha="center", va="center")
            if new and o[0] == "track":
                ax.text(o[4].centroid.x, o[4].centroid.y, o[2], fontsize=4, color="darkred")
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.grid(True, lw=0.2); ax.set_title(L)
    fig.savefig("lan_plan.png", dpi=95, bbox_inches="tight")
    print("plotted")

if "plot4" in sys.argv:
    import plot4
    k = sys.argv.index("plot4")
    x0, y0, x1, y1 = [float(v) for v in sys.argv[k + 1:k + 5]]
    plot4.plot(objs, x0, y0, x1, y1, sys.argv[k + 5], [(r[1], r[2], r[3]) for r in REGIONS], base=BASE)

if "regions_check" in sys.argv:
    from shapely.geometry import Point as _P
    regs = {}
    for r in REGIONS:
        regs.setdefault(r[1], []).append(Polygon(r[3]))
    for net in regs:
        inside, outside = [], []
        for o in objs:
            if o[0] == "via" and o[2] == net:
                c = o[4].centroid
                (inside if any(pg.contains(_P(c.x, c.y)) for pg in regs[net]) else outside).append((round(c.x, 2), round(c.y, 2)))
        print(net, "vias inside", len(inside), "| OUTSIDE:", [v for v in outside if -20 < v[0] < 25 and 12 < v[1] < 31])
