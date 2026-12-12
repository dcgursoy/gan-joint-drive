"""Bus copper (Phase 5, M5, D-035) as data: L1/L5/L6 pour outlines and via lists, in mils from
the board origin, for the Altium placement tools (place_polygon_pour, place_vias).

The bus path: J601 -> TVS -> Q601/Q602 -> R613 -> VBUS_FILT (C606, L601 pad 1) -> L601 ->
VBUS (L601 pad 2) -> DC-link row. The front end (VIN_RAW, SRC_PROT, VBUS_IN) is drawn by hand
(M5 1/n). This file draws what follows L601:

  * VBUS_FILT_L1  C606's VBUS_FILT pad and L601's input pad joined on L1, with a via field
                  under C606's body (the L6/L5 path from R613 joins here, Q-017)
  * VBUS_L1_FEED  L601's output pad, the copper under L601's body, and the crescent left of
                  the encoder pocket. L601 sits over the motor-side pocket (r = 5.5 mm), whose
                  L6 holds the encoder and its routing, so no through via may go within
                  r = 6.0 mm of the centre: the VBUS vias go in the crescent between the pocket,
                  L601's input pad and the GND_CAPS band
  * VBUS_L6, VBUS_L5  one pour each under the DC-link row and the crescent (C-009: L1 + L6 + L5)
  * vias up into the L1 VBUS band in the 0.62 mm gaps between the bus caps' VBUS pads, and one
    in each tongue between the HF caps' VBUS pads

Run:  uv run tools/pcb/bus_copper.py   -> tools/pcb/bus_copper.json
"""

import json
import math
from pathlib import Path

MIL = 1 / 0.0254
OUT = Path(__file__).with_name("bus_copper.json")
VIA_D, VIA_H = 0.6, 0.3
POCKET_KEEP = 6.0          # no through via inside this radius (encoder pocket on L6, r 5.5 + margin)
PITCH = 0.8                # via centre spacing (0.5 mm between holes)


def mil(pts):
    return [[round(x * MIL, 2), round(y * MIL, 2)] for x, y in pts]


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xc = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if xc > x:
                inside = not inside
    return inside


def rect_dist(px, py, r):
    x0, y0, x1, y1 = r
    dx = max(x0 - px, 0.0, px - x1)
    dy = max(y0 - py, 0.0, py - y1)
    return math.hypot(dx, dy)


def pack(poly, obstacles, keep_out_r=None, entries=None, existing=()):
    """Greedy via packing inside poly (via circle fully inside), nearest the entries first.
    obstacles: list of (rect, gap) with gap = required copper gap from the via's edge."""
    r = VIA_D / 2
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    cands = []
    x = min(xs)
    while x <= max(xs) + 1e-9:
        y = min(ys)
        while y <= max(ys) + 1e-9:
            ok = all(point_in_poly(x + r * math.cos(a), y + r * math.sin(a), poly)
                     for a in [2 * math.pi * k / 16 for k in range(16)])
            if ok and keep_out_r is not None and math.hypot(x, y) < keep_out_r:
                ok = False
            if ok and any(rect_dist(x, y, rc) < r + g - 1e-9 for rc, g in obstacles):
                ok = False
            if ok:
                d = min(math.hypot(x - ex, y - ey) for ex, ey in entries) if entries else 0.0
                cands.append((round(d, 4), round(x, 3), round(y, 3)))
            y += 0.05
        x += 0.05
    cands.sort()
    out = []
    for _, px, py in cands:
        if all(math.hypot(px - qx, py - qy) >= PITCH - 1e-9 for qx, qy in out + list(existing)):
            out.append((px, py))
    return out


# --- parts (from the placed board, 2026-12-07) ---
L601_P1 = (-9.18, -1.35, -6.78, 2.35)      # VBUS_FILT
L601_P2 = (0.02, -1.35, 2.42, 2.35)        # VBUS
C606_P1 = (-14.50, -1.00, -10.00, 1.00)    # VBUS_FILT
C606_P2 = (-23.20, -1.00, -18.70, 1.00)    # GND
HV = 0.25                                  # HV copper to anything (GJD_Clr_HV_a/b)

# VBUS_FILT on L1: C606 pad 1 + L601 pad 1 + under C606's body between its pads
VBUS_FILT_L1 = [(-18.45, -4.6), (-9.75, -4.6), (-9.75, -1.6), (-6.78, -1.6), (-6.78, 5.6),
                (-18.45, 5.6)]
# VBUS on L1: L601 pad 2, under L601's body (0.25 from its input pad), the crescent below
VBUS_FEED_L1 = [(2.3, 2.35), (-6.53, 2.35), (-6.53, -1.6), (-9.4, -1.6), (-9.4, -5.45),
                (2.3, -5.45)]
# VBUS on L6 and L5: the crescent and the whole DC-link strip down to above the drivers
# (y -15.0); a notch keeps clear of the encoder pocket (r 5.6, polygonised; vias stay at r >= 6.0)
def vbus_inner():
    pts = [(-9.4, -1.6), (-9.4, -5.45)]
    # pocket arc from angle 225 deg to 315 deg around the centre is left out: go round it
    arc = []
    for k in range(0, 13):
        a = math.radians(200 + k * (340 - 200) / 12)
        arc.append((round(5.6 * math.cos(a), 3), round(5.6 * math.sin(a), 3)))
    # keep only arc points below y = -1.6
    arc = [p for p in arc if p[1] <= -1.6]
    pts = [(-9.4, -1.6), (arc[0][0], -1.6)] + arc + [(arc[-1][0], -1.6), (9.4, -1.6),
           (9.4, -5.45), (30.0, -5.45), (30.0, -15.0), (-30.0, -15.0), (-30.0, -5.45),
           (-9.4, -5.45)]
    return pts


# --- VBUS_FILT from the bus shunt R613 (D-036, Q-017 b): R613's sense pads sit under its force
# pads, so VBUS_FILT leaves its pad 2 on the east side (a neck), turns south past the bus amp U204
# (moved west) and C204, and joins C606/L601. L6 and L5 carry it in parallel, joined by vias in the
# pad, along the channel and under C606's body.
R613_P2 = (-11.74, 11.88, -10.15, 14.93)
R613_SENSE = [(-13.85, 10.68, -12.25, 11.48), (-11.74, 10.68, -10.15, 11.48)]
VBUS_FILT_CH_L1 = [(-10.15, 14.95), (-8.55, 14.95), (-8.55, 5.6), (-11.6, 5.6), (-11.6, 9.75),
                   (-12.6, 9.75), (-12.6, 10.43), (-9.9, 10.43), (-9.9, 11.73), (-10.15, 11.73)]
VBUS_FILT_INNER = [(-18.45, -4.6), (-9.75, -4.6), (-9.75, -1.6), (-6.9, -1.6), (-6.9, 14.95),
                   (-11.9, 14.95), (-11.9, 10.3), (-18.45, 10.3)]
# other-net copper beside the channel: the N sense escape (via + stub), C204, its vias, and the
# ISNS_BUS_N run on L3 (y 10.15, 0.2 wide) under the channel's west lobe: the vias go through it
FILT_OBST = R613_SENSE + [(-11.2, 9.9, -10.7, 11.48), (-12.52, 7.2, -11.87, 8.6),
                          (-12.45, 6.5, -11.95, 7.0), (-12.45, 8.85, -11.95, 9.35),
                          (-16.35, 10.05, -10.85, 10.25)]


def r613_inpad():
    return [(x, y) for x in (-11.35, -10.55) for y in (12.3, 13.1, 13.9, 14.6)]


def main():
    data = {"pours": [], "vias": {}}
    data["pours"].append({"name": "VBUS_FILT_L1", "net": "VBUS_FILT", "layer": "L1_TOP",
                          "outline": mil(VBUS_FILT_L1)})
    data["pours"].append({"name": "VBUS_FEED_L1", "net": "VBUS", "layer": "L1_TOP",
                          "outline": mil(VBUS_FEED_L1)})
    inner = vbus_inner()
    data["pours"].append({"name": "VBUS_L6", "net": "VBUS", "layer": "L6_BOT", "outline": mil(inner)})
    data["pours"].append({"name": "VBUS_L5", "net": "VBUS", "layer": "L5_PWR", "outline": mil(inner)})
    # VBUS vias in the crescent (outside r 6.0), clear of L601's input pad
    crescent = [(-9.4, -1.6), (-6.53, -1.6), (-6.53, 2.35), (0.0, 2.35), (0.0, -5.45), (-9.4, -5.45)]
    data["vias"]["vbus_crescent"] = mil(pack(crescent, [(L601_P1, HV)], keep_out_r=POCKET_KEEP,
                                             entries=[(-6.5, -1.6)]))
    # VBUS_FILT: channel on L1, L6/L5 pours, vias at both ends and along the channel
    data["pours"].append({"name": "VBUS_FILT_CH_L1", "net": "VBUS_FILT", "layer": "L1_TOP",
                          "outline": mil(VBUS_FILT_CH_L1)})
    data["pours"].append({"name": "VBUS_FILT_L6", "net": "VBUS_FILT", "layer": "L6_BOT",
                          "outline": mil(VBUS_FILT_INNER)})
    data["pours"].append({"name": "VBUS_FILT_L5", "net": "VBUS_FILT", "layer": "L5_PWR",
                          "outline": mil(VBUS_FILT_INNER)})
    inpad = r613_inpad()
    ch = pack(VBUS_FILT_CH_L1, [(rc, HV) for rc in FILT_OBST] + [(R613_P2, 0.05)],
              entries=[(-10.15, 13.4)], existing=inpad)
    data["vias"]["vbus_filt_r613"] = mil(inpad + ch)
    c606 = pack(VBUS_FILT_L1, [(C606_P2, HV), (C606_P1, 0.05), (L601_P1, 0.05)],
                keep_out_r=POCKET_KEEP, entries=[(-10.0, 0.0)])[:28]
    data["vias"]["vbus_filt_c606"] = mil(c606)
    # DC-link: one via in each gap between adjacent bus caps' VBUS pads, one per tongue
    gaps = [((k - 8) * 3.32, -10.075) for k in range(17)]
    tongues = [(X, -12.95) for X in (-18.0, 0.0, 18.0)]
    data["vias"]["vbus_dclink"] = mil(gaps + tongues)
    # ... and one in the middle of each bus cap's VBUS pad (2.7 x 1.35 mm; via in pad, filled and
    # capped like the HF caps' GND vias, D-032). The 20 above alone fall short of C-011 at the
    # bus's 21 A (D-035). Not in the HF caps' VBUS pads or the drain bars: their L2/L4 antipads
    # would cut the hot loop's return under the tongue
    data["vias"]["vbus_cap_inpad"] = mil([((k - 8.5) * 3.32, -10.075) for k in range(18)])
    data["via_mils"] = {"diameter": round(VIA_D * MIL, 3), "hole": round(VIA_H * MIL, 3)}
    OUT.write_text(json.dumps(data, indent=1), encoding="utf-8")
    print({k: len(v) for k, v in data["vias"].items()}, "->", OUT.name)


if __name__ == "__main__":
    main()
