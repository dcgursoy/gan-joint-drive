"""Task runner for the M6 LAN9252 supply copper over lan_plan + maze.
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
import lan_plan as LP
from lan_plan import objs, via, trk, check, PLAN, ZONES, gap_needed, part
from maze import Grid, blocked_masks, astar, simplify

LAYERS = ["L1", "L3", "L5", "L6"]
objs.append(("track", {"L1", "L3", "L5", "L6"}, "__KEEPOUT__", "J301", box(19.9, 19.7, 22.1, 23.3), "J301 keep-out"))
objs.append(("track", {"L1"}, "__KEEPOUT__", "U401", box(-4.0, 9.5, 4.0, 17.5), "U401 body"))
BASE = len(objs)
REGIONS = []


def find(term, net):
    if term.startswith("pt:"):
        x, y, L = term[3:].split(",")
        return ("pt", {L}, net, "", Point(float(x), float(y)).buffer(0.12, 8), term)
    for o in objs:
        if o[0] == "pad" and o[5].rstrip("*") == term:
            return o
        if o[0] == "via" and term.startswith("via") and o[5].endswith(term[3:]) and o[2] == net:
            return o
    raise KeyError(term)


def grid_for(geoms, margin=2.5):
    b = unary_union(geoms).bounds
    return Grid((b[0] - margin, b[1] - margin, b[2] + margin, b[3] + margin), 0.05)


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
    g = grid_for([o[4]], 1.5)
    _, vb = blocked_masks(g, objs, ZONES, gap_needed, net, 0.2, d, layers=LAYERS)
    i, j = g.idx(c.x, c.y)
    if not vb[i, j]:
        via(net, round(c.x, 4), round(c.y, 4), d, 0.2 if d < 0.5 else 0.3)
        return ("in pad", c.x, c.y)
    # nearest via spot reachable on L1 from the pad
    tb, vb = blocked_masks(g, objs, ZONES, gap_needed, net, 0.3, d, layers=LAYERS)
    tm = {L: np.zeros((g.nx, g.ny), bool) for L in LAYERS}
    tm["L1"] = ~vb & ~tb["L1"]
    src = [("L1", int(a), int(b)) for a, b in np.argwhere(g.mask(o[4]) & ~tb["L1"])]
    p = astar(g, tb, np.ones_like(vb), src, tm, layers=LAYERS)
    if p is None:
        return None
    L, i, j = p[-1]
    x, y = g.pt(i, j)
    add_path(net, p, g, 0.3, d)
    via(net, round(x, 4), round(y, 4), d, 0.2 if d < 0.5 else 0.3)
    return ("beside", x, y)


def connect(net, terms, layers, w, vd=0.45):
    t0 = find(terms[0], net)
    tree = [(t0[4], set(t0[1]))]          # copper known connected: (geometry, the layers it is on)
    log = []
    for t in terms[1:]:
        to = find(t, net)
        g = grid_for([gm for gm, _ in tree] + [to[4]])
        tb, vb = blocked_masks(g, objs, ZONES, gap_needed, net, w, vd, layers=LAYERS, allowed_layers=layers)
        src = []
        for geom, gl in tree:
            m = g.mask(geom)
            for L in gl & set(layers):
                src += [(L, int(a), int(b)) for a, b in np.argwhere(m & ~tb[L])[::2]]
        tm = {L: np.zeros((g.nx, g.ny), bool) for L in LAYERS}
        for L in to[1] & set(layers):
            tm[L] = g.mask(to[4].buffer(-0.03)) & ~tb[L]
        p = astar(g, tb, vb, src, tm, layers=LAYERS)
        if p is None:
            log.append((t, "NO PATH"))
            continue
        n0 = len(objs)
        segs = add_path(net, p, g, w, vd)
        tree += [(o[4], set(o[1])) for o in objs[n0:]]
        if to[0] != "pt":                 # a waypoint is a target, not copper
            tree.append((to[4], set(to[1])))
        log.append((t, round(sum(math.dist(a, b) for s in segs if s[0] == "trk" for a, b in zip(s[2], s[2][1:])), 2),
                    sum(1 for s in segs if s[0] == "via")))
    return log


ns = {}
exec(open(sys.argv[1], encoding="utf-8").read(), ns)
for t in ns["TASKS"]:
    if t[0] == "move":
        _, ref, x, y, rot, pads = t
        objs[:] = [o for o in objs if not (o[0] == "pad" and o[3] == ref)]
        BASE = len(objs)
        part(ref, x, y, rot, pads)
        print("moved", ref)
    elif t[0] == "via_pad":
        print("via", t[2], via_pad(t[1], t[2], t[3]))
    elif t[0] == "connect":
        print("connect", t[1], connect(t[1], t[2], t[3], t[4]))
    elif t[0] == "region":
        REGIONS.append(t)
        poly = Polygon(t[3])
        objs.append(("pour", {t[2]}, t[1], "", poly, f"pour {t[1]}"))
bad = check(BASE)
for b in sorted(bad)[:25]:
    print("VIOL", b)
print(len(bad), "violations")
if "gen" in sys.argv:
    from gen_pas import generate
    out = sys.argv[sys.argv.index("gen") + 1]
    print("script:", generate(PLAN, out))
    json.dump([[r[1], r[2], r[3]] for r in REGIONS], open(out + ".regions.json", "w"))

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
