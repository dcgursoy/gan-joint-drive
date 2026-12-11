import os
"""Board-wide planner model (M7/M8, Phase 5), same interface as the M6 lan_plan.py: objs, via, trk, part, check,
gap_needed, PLAN, ZONES, OPEN_VIA, OPEN_L6. Built from a full board dump (dump_board.pas, '|' separated).
Routing layers L1, L3, L6 (L5 only for vias: its pours are planes, kept whole; L2/L4 are GND planes).
Rules modelled: default 0.15; HV vs other 0.25; exposed connector pads 0.6; ECAT_ISO 2.0 with the transformer
(1.5) and slot (0.25) exemptions and 0.15 to keep-outs; keep-out regions; board edge (copper inside r 36.5)."""
import math, os, sys
from shapely.geometry import Point, LineString, box, Polygon
from shapely.affinity import rotate
from shapely.strtree import STRtree

DUMP = os.environ.get("BOARD_DUMP", "board_full.psv")
ISO = set([f"ECAT_{d}_{x}{s}" for d in ("IN", "OUT") for x in ("TX", "RX") for s in "+-"]
          + [f"{x}{p}_{s}" for p in "AB" for x in ("TX", "RX") for s in ("CP", "CN", "CT2")] + ["BS_A", "BS_B"])
PH = ["U", "V", "W"]
HV = set(["VIN_RAW", "SRC_PROT", "VBUS_IN", "VBUS_FILT", "VBUS", "VS_TPS", "G_Q601", "G_Q602", "GATE_PROT", "PU_TPS",
          "BST_TPS", "RC_G", "SW5", "BST5", "BRAKE_SW", "VBUS_MID", "ISNS_BUS_P", "ISNS_BUS_N"]
         + [f"{n}_{p}" for p in PH for n in ("SW", "PH", "HB", "HO", "GH", "BST")]
         + [f"ISNS_{p}_{s}" for p in PH for s in ("P", "N")])
EXPOSED = {"J601", "J602", "J101", "J121", "J141", "J604", "J605"}
XFMR_NETS = {"T401": {"TXPA", "TXNA", "VDD33TXRX1"}, "T402": {"RXPA", "RXNA", "VDD33TXRX1"},
             "T403": {"TXPB", "TXNB", "VDD33TXRX2"}, "T404": {"RXPB", "RXNB", "VDD33TXRX2"}}
XFMR_CABLE = {"T401": "TXA_", "T402": "RXA_", "T403": "TXB_", "T404": "RXB_"}
LAY = {"Top Layer": "L1", "Mid Layer 2": "L3", "Mid Layer 4": "L5", "Bottom Layer": "L6"}
CU = {"L1", "L3", "L5", "L6"}
L5_OBSTACLE_POURS = {"VBUS", "VBUS_FILT"}      # HV planes on L5 stay whole: no foreign via through them
L5_OBSTACLE_POURS |= set(filter(None, os.environ.get("L5_FULL", "").split(",")))   # e.g. LAN mini-planes that a via could split
# extra L5 pours that tracks must not cut (comma list in L5_OBST, e.g. "+3V3"); vias still pass them
L5_TRACK_ONLY = set(filter(None, os.environ.get("L5_OBST", "").split(",")))
ZONES, OPEN_VIA, OPEN_L6 = [], [], []
R_EDGE = 36.5                                  # copper inside this radius (0.5 mm edge rule, 74 mm board)
POURS = {}                                     # (net, layer) -> [Polygon] (pour outlines, for via_in targets)
# M7 decision: signal vias may pass the VBUS planes on L5/L6 in the DC-link band's south strip (below VBUS_L1, above the
# half bridges), where the comparator-threshold and bus-divider resistors sit with no other via spot
VIA_STRIP = box(-29.0, -14.6, 29.0, -11.0)   # top at -11.0: the existing in-pad vias at y -11.55 (R212/R214) already sit here


def pad_shape(x, y, w, h, rot):
    return rotate(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), rot, origin=(x, y))


objs = []   # (kind, layers, net, owner, geom, label)
for line in list(open(DUMP, encoding="utf-8"))[1:]:
    r = line.rstrip("\n").split("|")
    k, layer, net = r[0], r[1], r[2]
    f = lambda i: float(r[i])
    if k == "pad":
        lays = CU if layer == "Multi Layer" else ({LAY[layer]} if layer in LAY else set())
        if lays and f(9) > 0 and f(10) > 0:
            objs.append(("pad", lays, net, r[3], pad_shape(f(5), f(6), f(9), f(10), f(11)), f"{r[3]}-{r[4]}"))
    elif k == "via":
        objs.append(("via", set(CU), net, "", Point(f(5), f(6)).buffer(f(9) / 2, 32), f"via {net} ({r[5]},{r[6]})"))
    elif k == "track" and layer in LAY:
        g = LineString([(f(5), f(6)), (f(7), f(8))]).buffer(max(f(9), 0.01) / 2, 16)
        objs.append(("track", {LAY[layer]}, net, "", g, f"trk {net} {LAY[layer]} @{f(5)},{f(6)},{f(7)},{f(8)}"))
    elif k == "arc" and layer in LAY:
        cx, cy, a0, a1, w, rad = f(5), f(6), f(7), f(8), f(9), f(10)
        if a1 < a0:
            a1 += 360
        n = max(4, int((a1 - a0) / 10))
        pts = [(cx + rad * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + rad * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        objs.append(("track", {LAY[layer]}, net, "", LineString(pts).buffer(w / 2, 8), f"arc {net} {LAY[layer]}"))
    elif k == "fill" and layer in LAY:
        objs.append(("track", {LAY[layer]}, net, "", box(min(f(5), f(7)), min(f(6), f(8)), max(f(5), f(7)), max(f(6), f(8))), f"fill {net}"))
    elif k in ("region", "poly"):
        pts = [tuple(map(float, p.split(","))) for p in r[-1].split(";") if p]
        if len(pts) < 3:
            continue
        g = Polygon(pts).buffer(0)
        if k == "region" and r[4] == "1":                       # keep-out on one copper layer
            if layer in LAY:
                objs.append(("track", {LAY[layer]}, "__KEEPOUT__", r[3], g, f"keep-out {LAY[layer]}"))
        elif k == "region" and layer == "Keep Out Layer":       # keep-out on every layer
            objs.append(("track", set(CU), "__KEEPOUT__", r[3], g, f"keep-out all ({r[3]})"))
        elif k == "region" and layer in ("Mid Layer 1", "Mid Layer 3") and net and net != "GND":
            # a fixed copper region on a GND plane layer (the switch nodes under each phase on L2): vias keep clear
            objs.append(("pour_v", {"L3"}, net, r[3], g, f"region {net} {layer} (vias)"))
        elif k == "region" and layer in LAY and net:            # copper region
            objs.append(("track", {LAY[layer]}, net, r[3], g, f"region {net} {LAY[layer]}"))
        elif k == "poly" and layer in LAY:
            POURS.setdefault((net, LAY[layer]), []).append(g)
            if net == "VBUS" and LAY[layer] in ("L5", "L6"):
                # tracks never cross the bus planes; vias may, in the south strip of the DC-link band only
                objs.append(("pour_t", {LAY[layer]}, net, "", g, f"pour {r[4]} {LAY[layer]} (tracks)"))
                objs.append(("pour_v", {LAY[layer]}, net, "", g.difference(VIA_STRIP), f"pour {r[4]} {LAY[layer]} (vias)"))
            elif net == "VBUS_FILT" and LAY[layer] in ("L5", "L6"):
                # the buck-input planes carry ~0.1 A: a signal via may pass them (its antipad pours round it)
                objs.append(("pour_t", {LAY[layer]}, net, "", g, f"pour {r[4]} {LAY[layer]} (tracks)"))
            elif LAY[layer] == "L5" and net in L5_TRACK_ONLY:
                objs.append(("pour_t", {LAY[layer]}, net, "", g, f"pour {r[4]} {LAY[layer]} (tracks)"))
            elif LAY[layer] != "L5" or net in L5_OBSTACLE_POURS:
                objs.append(("pour", {LAY[layer]}, net, "", g, f"pour {r[4]} {LAY[layer]}"))
# the board edge: a ring outside R_EDGE on every copper layer (gap 0.15 is added: conservative)
for _k in range(180):                      # in simple pieces (fast to query, plots cleanly)
    _a0, _a1 = 2 * math.pi * _k / 180, 2 * math.pi * (_k + 1) / 180
    _ri, _ro = (R_EDGE + 0.15) / math.cos(math.pi / 180), 45.0
    objs.append(("track", set(CU), "__KEEPOUT__", "EDGE", Polygon([(_ri * math.cos(_a0), _ri * math.sin(_a0)), (_ro * math.cos(_a0), _ro * math.sin(_a0)),
                 (_ro * math.cos(_a1), _ro * math.sin(_a1)), (_ri * math.cos(_a1), _ri * math.sin(_a1))]), "board edge"))
N_FIXED = len(objs)
PLAN = []


def part(ref, x, y, rot, pads, layer="L1"):
    """pads in the part's rot-0 frame as seen from the top; a bottom part (layer "L6") is mirrored in x first"""
    for name, net, dx, dy, w, h in pads:
        if layer == "L6":
            dx = -dx
        a = math.radians(rot)
        px, py = x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a)
        objs.append(("pad", {layer}, net, ref, pad_shape(px, py, w, h, rot), f"{ref}-{name}*"))


def via(net, x, y, d=0.45, hole=None):
    PLAN.append(("via", net, x, y, d, hole if hole else (0.2 if d < 0.5 else 0.3)))
    objs.append(("via", set(CU), net, "", Point(x, y).buffer(d / 2, 32), f"VIA* {net} ({x},{y})"))


def trk(net, layer, pts, w):
    PLAN.append(("trk", net, layer, pts, w))
    objs.append(("track", {layer}, net, "", LineString(pts).buffer(w / 2, 16), f"TRK* {net} {layer} {pts[0]}..{pts[-1]}"))


def gap_needed(a, b):
    na, nb = a[2], b[2]
    if na == "__KEEPOUT__" or nb == "__KEEPOUT__":
        return 0.15
    if (a[0] == "pad" and a[3] in EXPOSED) or (b[0] == "pad" and b[3] in EXPOSED):
        return 0.6
    ia, ib = na in ISO, nb in ISO
    if ia and ib:
        return 0.15
    if ia or ib:
        iso, oth = (a, b) if ia else (b, a)
        if oth[0] == "pad" and oth[3] in ("C426", "C428") and not oth[2]:
            return 0.25
        if iso[0] == "pad" and iso[3] in XFMR_NETS and oth[2] in XFMR_NETS[iso[3]]:
            return 1.5
        if oth[0] == "pad" and oth[3] in XFMR_NETS and oth[2] in XFMR_NETS[oth[3]] and iso[2].startswith(XFMR_CABLE[oth[3]]):
            return 1.5
        return 2.0
    if (na in HV) != (nb in HV):
        return 0.25
    return 0.15


def check(start=None):
    """Every object from start on against all others: rule gaps on shared layers."""
    bad = []
    start = N_FIXED if start is None else start
    geoms = [o[4] for o in objs]
    tree = STRtree(geoms)
    for i in range(start, len(objs)):
        a = objs[i]
        if a[2] == "__KEEPOUT__" or a[0] in ("pour", "pour_t", "pour_v"):
            continue
        for j in tree.query(a[4].buffer(2.1)):
            j = int(j)
            if j == i or (start <= j < i):
                continue
            b = objs[j]
            if not (a[1] & b[1]):
                continue
            if (a[2] and a[2] == b[2]) and not (a[0] == "via" and b[0] == "via"):
                continue
            if (a[0] == "via" and b[0] == "pour_t") or (a[0] != "via" and b[0] == "pour_v"):
                continue
            if a[0] == "via" and b[0] == "via":        # hole to hole, any nets: 0.254 mm between drill edges
                ha, hb = [0.3 if 2 * math.sqrt(o[4].area / math.pi) >= 0.545 else (0.25 if 2 * math.sqrt(o[4].area / math.pi) >= 0.495 else 0.2) for o in (a, b)]
                hh = a[4].centroid.distance(b[4].centroid) - (ha + hb) / 2
                if hh < 0.254 - 1e-6:
                    bad.append((round(hh, 3), 0.254, a[5] + " (hole)", b[5]))
                if a[2] and a[2] == b[2]:
                    continue
            g = gap_needed(a, b)
            d = a[4].distance(b[4])
            if d < g - 1e-6:
                bad.append((round(d, 3), g, a[5], b[5]))
    return bad
