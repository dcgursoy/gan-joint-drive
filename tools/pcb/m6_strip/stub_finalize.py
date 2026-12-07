"""Rebuild the chosen stub routes, add meanders so each pair's total length matches, check, and write the
script (GATE_PROT branch L6 -> L3 plus the stubs). Run with shapely/numpy/matplotlib."""
import json, math, csv, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import stub_plan as SP
from stub_plan import objs, via, trk, check, PLAN
from shapely.geometry import box as _box, LineString

for k, o in enumerate(objs):
    if o[0] == "track" and o[2] == "GATE_PROT" and o[1] == {"L6"}:
        objs[k] = (o[0], {"L3"}, o[2], o[3], o[4], o[5])
objs.append(("track", {"L1", "L3", "L6"}, "__KEEPOUT__", "J301", _box(19.9, 19.7, 22.1, 23.3), "J301 keep-out"))
objs.append(("track", {"L1"}, "__KEEPOUT__", "U401", _box(-4.0, 9.5, 4.0, 17.5), "U401 body"))
BASE = len(objs)

routes = json.load(open("stub_routes_best.json"))
W = {"L1": 0.15, "L3": 0.1445, "L6": 0.15}
EXTRA = {"RXPA": 7.05, "TXNB": 0.72, "RXNB": 1.10}     # from the length report (target within 0.2)


def meander(p0, p1, extra, amp, side, pitch=0.6):
    """Rectangular meander on the straight p0->p1 adding about `extra` mm, centred on the segment."""
    L = math.dist(p0, p1)
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    nx, ny = -uy * side, ux * side
    n = math.ceil(extra / (2 * amp))
    amp_eff = extra / (2 * n)
    run = n * pitch
    if run > L - 0.4:
        return None
    s0 = (L - run) / 2
    pts = [p0]
    for c in range(n):
        a = s0 + c * pitch
        b = a + pitch / 2
        P = lambda s, h: (round(p0[0] + ux * s + nx * h, 4), round(p0[1] + uy * s + ny * h, 4))
        pts += [P(a, 0), P(a, amp_eff), P(b, amp_eff), P(b, 0)]
    pts.append(p1)
    return pts


def place(net, segs):
    for s in segs:
        if s[0] == "trk":
            trk(net, s[1], [tuple(p) for p in s[2]], W[s[1]])
        else:
            via(net, s[1], s[2], 0.45)


for net, segs in routes.items():
    if net not in EXTRA:
        place(net, segs)
for net, extra in EXTRA.items():
    segs = routes[net]
    done = False
    cands = []
    for si, s in enumerate(segs):
        if s[0] != "trk":
            continue
        for k, (a, b) in enumerate(zip(s[2], s[2][1:])):
            cands.append((math.dist(a, b), si, k))
    for _, si, k in sorted(cands, reverse=True):
        for amp in (0.6, 0.45, 0.35, 0.3):
            for side in (1, -1):
                s = segs[si]
                a, b = s[2][k], s[2][k + 1]
                m = meander(tuple(a), tuple(b), extra, amp, side)
                if m is None:
                    continue
                new = [list(x) for x in segs]
                new[si] = ["trk", s[1], s[2][:k] + [list(p) for p in m] + s[2][k + 2:]]
                n0, p0 = len(objs), len(PLAN)
                place(net, new)
                if not check(n0):
                    routes[net] = new
                    done = True
                    print(f"{net}: meander +{extra} on {s[1]} segment {a}->{b}, amp {amp}, side {side}")
                    break
                del objs[n0:]
                del PLAN[p0:]
            if done:
                break
        if done:
            break
    if not done:
        print(f"{net}: NO MEANDER FIT")
        place(net, segs)

bad = check(BASE)
print(len(bad), "violations", sorted(bad)[:5])
# lengths
tot = {}
for r in csv.DictReader(open("board_dump_edges_2026-12-07.csv", encoding="utf-8")):
    if r["kind"] == "track" and r["net"] in routes and r["layer"] in ("Top Layer", "Mid Layer 2", "Bottom Layer"):
        tot[r["net"]] = tot.get(r["net"], 0) + math.dist((float(r["x1"]), float(r["y1"])), (float(r["x2"]), float(r["y2"])))
stub = {n: sum(math.dist(a, b) for s in segs if s[0] == "trk" for a, b in zip(s[2], s[2][1:])) for n, segs in routes.items()}
for p, n in (("TXPA", "TXNA"), ("RXPA", "RXNA"), ("TXPB", "TXNB"), ("RXPB", "RXNB")):
    print(f"{p}/{n}: total {tot[p] + stub[p]:6.2f}/{tot[n] + stub[n]:6.2f}  diff {tot[p] + stub[p] - tot[n] - stub[n]:+5.2f}   stubs {stub[p]:5.2f}/{stub[n]:5.2f}")
json.dump(routes, open("stub_routes_final.json", "w"), indent=0)

if "gen" in sys.argv:
    from gen_pas import generate
    gate = []   # GATE_PROT north branch: same path on L3 (the L6 copies are deleted by the script)
    for r in csv.DictReader(open("board_dump_edges_2026-12-07.csv", encoding="utf-8")):
        if r["kind"] == "track" and r["net"] == "GATE_PROT" and r["layer"] == "Bottom Layer":
            gate.append(("trk", "GATE_PROT", "L3", [(float(r["x1"]), float(r["y1"])), (float(r["x2"]), float(r["y2"]))], float(r["w"])))
    print("script:", generate(gate + PLAN, "stub_copper.pas"), "gate segments", len(gate))
