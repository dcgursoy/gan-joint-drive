"""Route the eight 49.9 ohm pull-up stubs with maze.py over the stub_plan model, then check and report.
Usage: uv run --with shapely --with matplotlib --with numpy python stub_route.py [order...]"""
import sys, math, time, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from shapely.geometry import Point
import stub_plan as SP
from stub_plan import objs, via, trk, check, PLAN, ZONES, gap_needed
from maze import Grid, blocked_masks, astar, simplify

# U601's GATE_PROT north branch moves from L6 to L3 on the same path (frees L6 under R441)
moved = 0
for k, o in enumerate(objs):
    if o[0] == "track" and o[2] == "GATE_PROT" and o[1] == {"L6"}:
        objs[k] = (o[0], {"L3"}, o[2], o[3], o[4], o[5].replace("L6", "L3"))
        moved += 1
print("GATE_PROT L6 segments moved to L3:", moved)

from shapely.geometry import box as _box
# keep-outs not in the dump: J301 Tag-Connect contact field (no tracks, all layers) and U401's
# body inside its pad ring (no L1 copper or vias between the pin tips and the exposed pad)
objs.append(("track", {"L1", "L3", "L6"}, "__KEEPOUT__", "J301", _box(19.9, 19.7, 22.1, 23.3), "J301 keep-out"))
objs.append(("track", {"L1"}, "__KEEPOUT__", "U401", _box(-4.0, 9.5, 4.0, 17.5), "U401 body"))
TARGET = {"TXPB": "R440", "TXNB": "R441", "RXPB": "R442", "RXNB": "R443",
          "TXPA": "R420", "TXNA": "R421", "RXPA": "R422", "RXNA": "R423"}
WEST = (-21.8, 14.8, 0.2, 28.6)
EAST = (-0.2, 14.0, 26.6, 31.2)
order = sys.argv[1:] or ["RXNB", "RXPB", "TXNB", "TXPB", "RXNA", "RXPA", "TXNA", "TXPA"]
W, VD = 0.15, 0.45
results = {}
for net in order:
    t0 = time.time()
    bbox = WEST if net.endswith("B") else EAST
    g = Grid(bbox, 0.05)
    tpad = next(o for o in objs if o[0] == "pad" and o[3] == TARGET[net] and o[5].endswith("-1"))
    trk_block, via_block = blocked_masks(g, objs, ZONES, gap_needed, net, W, VD)
    tmask = {L: np.zeros((g.nx, g.ny), bool) for L in ("L1", "L3", "L6")}
    tmask["L1"] = g.mask(tpad[4].buffer(-0.05)) & ~trk_block["L1"]
    sources = []
    for o in objs:
        if o[2] != net or o is tpad:
            continue
        m = g.mask(o[4])
        for L in o[1]:
            if L in trk_block:
                ii = np.argwhere(m & ~trk_block[L])
                sources += [(L, int(i), int(j)) for i, j in ii[::3]]
    path = astar(g, trk_block, via_block, sources, tmask, via_cost=1.2)
    if path is None:
        print(f"{net}: NO PATH ({time.time() - t0:.1f}s, {len(sources)} sources)")
        continue
    segs = simplify(g, path)
    L = 0.0
    for s in segs:
        if s[0] == "trk":
            trk(net, s[1], s[2], W if s[1] != "L3" else 0.1445)
            L += sum(math.dist(a, b) for a, b in zip(s[2], s[2][1:]))
        else:
            via(net, s[1], s[2], VD)
    results[net] = (L, sum(1 for s in segs if s[0] == "via"), segs)
    print(f"{net}: {L:6.2f} mm, {results[net][1]} vias, start {segs[0]} ({time.time() - t0:.1f}s)")

bad = check(SP.N_FIXED)
for b in sorted(bad)[:30]:
    print("VIOL", b)
print(len(bad), "violations")
import json
json.dump({n: r[2] for n, r in results.items()}, open("stub_routes.json", "w"), indent=0)
