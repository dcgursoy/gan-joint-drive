"""Offline clearance check for the M6 PHY strip plan (mm, board origin).
Obstacles: pads from edge_area.csv (L1 / Multi) and existing vias/tracks; planned copper below.
Rules modelled: default 0.15; ECAT_ISO vs non-ISO 2.0 (pads and copper); planned exemption 1.5 between a
transformer's ISO pads and the copper of the nets on its chip-side pads; ISO-ISO 0.15; L2-L6 keep-out in the
cable-side zones (vias and L3 copper must not touch it, 0.15 gap); planned part pads included."""
import csv, math, sys
from shapely.geometry import Point, LineString, box, Polygon
from shapely.affinity import rotate

from pathlib import Path
S = str(Path(__file__).parent)
ISO = set([f"ECAT_{d}_{x}{s}" for d in ("IN", "OUT") for x in ("TX", "RX") for s in "+-"]
          + [f"{x}{p}_{s}" for p in "AB" for x in ("TX", "RX") for s in ("CP", "CN", "CT2")] + ["BS_A", "BS_B"])
HV = {"BRAKE_SW", "BST5", "BST_TPS", "BST_U", "BST_V", "BST_W", "GATE_PROT", "GH_U", "GH_V", "GH_W", "G_Q601", "G_Q602", "HB_U", "HB_V", "HB_W", "HO_U", "HO_V", "HO_W", "ISNS_BUS_N", "ISNS_BUS_P", "ISNS_U_N", "ISNS_U_P", "ISNS_V_N", "ISNS_V_P", "ISNS_W_N", "ISNS_W_P", "PH_U", "PH_V", "PH_W", "PU_TPS", "RC_G", "SRC_PROT", "SW5", "SW_U", "SW_V", "SW_W", "VBUS", "VBUS_FILT", "VBUS_IN", "VBUS_MID", "VIN_RAW", "VS_TPS"}
XFMR_NETS = {"T401": {"TXPA", "TXNA", "VDD33TXRX1"}, "T402": {"RXPA", "RXNA", "VDD33TXRX1"},
             "T403": {"TXPB", "TXNB", "VDD33TXRX2"}, "T404": {"RXPB", "RXNB", "VDD33TXRX2"}}
ZONES = [box(-17.6, 19.8, -2.6, 40), box(2.6, 19.8, 17.6, 40)]
MOVED = set()

def pad_shape(x, y, w, h, rot):
    return rotate(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), rot, origin=(x, y))

objs = []   # (kind, layers, net, owner, geom, label)
for r in csv.DictReader(open(f"{S}\\board_dump_edges_2026-12-07.csv", encoding="utf-8")):
    if r["kind"] == "pad" and r["layer"] in ("Top Layer", "Multi Layer") and r["owner"] not in MOVED:
        g = pad_shape(float(r["x1"]), float(r["y1"]), float(r["w"]), float(r["h"]), float(r["rot"]))
        lay = {"L1"} if r["layer"] == "Top Layer" else {"L1", "L3", "L6"}
        objs.append(("pad", lay, r["net"], r["owner"], g, f"{r['owner']}-{r['name']}"))
    elif r["kind"] == "via":
        x, y, d = float(r["x1"]), float(r["y1"]), float(r["w"])
        objs.append(("via", {"L1", "L3", "L6"}, r["net"], "", Point(x, y).buffer(d / 2, 32), f"via {r['net']} ({x},{y})"))
    elif r["kind"] == "track" and r["layer"] == "Keep-Out Layer":
        g = LineString([(float(r["x1"]), float(r["y1"])), (float(r["x2"]), float(r["y2"]))]).buffer(max(float(r["w"]), 0.01) / 2, 16)
        objs.append(("track", {"L1", "L3", "L6"}, "__KEEPOUT__", "", g, "keep-out track"))
    elif r["kind"] == "track" and r["layer"] in ("Top Layer", "Mid Layer 2", "Bottom Layer"):
        L = {"Top Layer": "L1", "Mid Layer 2": "L3", "Bottom Layer": "L6"}[r["layer"]]
        g = LineString([(float(r["x1"]), float(r["y1"])), (float(r["x2"]), float(r["y2"]))]).buffer(float(r["w"]) / 2, 16)
        objs.append(("track", {L}, r["net"], "", g, f"trk {r['net']} {L}"))
N_FIXED = len(objs)
PLAN = []   # raw planned copper for the script generator

def part(ref, x, y, rot, pads):
    """pads: [(name, net, dx, dy, w, h)] in the footprint frame."""
    for name, net, dx, dy, w, h in pads:
        a = math.radians(rot)
        px, py = x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a)
        objs.append(("pad", {"L1"}, net, ref, pad_shape(px, py, w, h, rot), f"{ref}-{name}*"))

def via(net, x, y, d=0.45, hole=None):
    PLAN.append(("via", net, x, y, d, hole if hole else (0.2 if d < 0.5 else 0.3)))
    objs.append(("via", {"L1", "L3", "L6"}, net, "", Point(x, y).buffer(d / 2, 32), f"VIA* {net} ({x},{y})"))

def trk(net, layer, pts, w):
    PLAN.append(("trk", net, layer, pts, w))
    objs.append(("track", {layer}, net, "", LineString(pts).buffer(w / 2, 16), f"TRK* {net} {layer} {pts[0]}..{pts[-1]}"))

def gap_needed(a, b):
    na, nb = a[2], b[2]
    ia, ib = na in ISO, nb in ISO
    if ia and ib:
        return 0.15
    if ia or ib:
        iso, oth = (a, b) if ia else (b, a)
        if iso[0] == "pad" and iso[3] in XFMR_NETS and oth[2] in XFMR_NETS[iso[3]]:
            return 1.5
        return 2.0
    if (na in HV) != (nb in HV):
        return 0.25
    return 0.15

def check(start=None):
    bad = []
    start = N_FIXED if start is None else start
    for i in range(start, len(objs)):
        a = objs[i]
        if a[2] == "__KEEPOUT__":
            continue
        for j in range(len(objs)):
            if j == i or (j >= start and j < i):
                continue
            b = objs[j]
            if not (a[1] & b[1]) or (a[2] and a[2] == b[2]):
                continue
            g = gap_needed(a, b)
            d = a[4].distance(b[4])
            if d < g - 1e-6:
                bad.append((round(d, 3), g, a[5], b[5]))
        if a[0] == "via" or "L3" in a[1]:
            for z in ZONES:
                d = a[4].distance(z)
                if d < 0.15 - 1e-6:
                    bad.append((round(d, 3), 0.15, a[5], "L2-L6 zone keep-out"))
    return bad
