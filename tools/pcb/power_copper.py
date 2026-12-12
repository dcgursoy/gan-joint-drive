"""Power-stage copper (Phase 5, M2) as data: L1 pour outlines and via lists, in mils from the
board origin, for the Altium placement tools (place_polygon_pour, place_vias).

Per phase (X = -18, 0, 18; EPC2367 Fig. 13 "inner vertical" layout, design log D-030/D-032):
  * VBUS_L1  one pour: a band over the 18 bus caps' VBUS pads, with a tongue per phase down to
             the high-side drain-bar tops (the HF caps' VBUS pads sit in the tongue)
  * SW_x     the switch-node strip between the FETs (HS source bars leave at their bottom
             ends, LS drain bars enter at their top ends), continuing right over the shunt's
             SW pad
  * PH_x     the shunt's phase pad, down the reserved channel (D-031), over the wire pad
  * GND_LS_x the low-side source-bar ends and the reserved via field below them
  * GND_CAPS one band over the bus caps' GND pads
Vias (0.6/0.3 mm, GJD_Via_Power; GND):
  * a grid in each low-side GND field (0.9 mm pitch)
  * one in each HF cap's GND pad (via in pad: filled and capped, D-032)
  * one in each gap between bus caps' GND pads, and one beyond each end of the row

Run:  uv run tools/pcb/power_copper.py   -> tools/pcb/power_copper.json
"""

import json
from pathlib import Path

MIL = 1 / 0.0254
OUT = Path(__file__).with_name("power_copper.json")

PHASES = {"U": -18.0, "V": 0.0, "W": 18.0}
# reserved regions (placement.POWER_KEEPOUTS): output channel, GND field
CHANNEL = {"U": (-12.3, -24.3, -8.2, -19.2), "V": (5.7, -24.3, 9.8, -19.2), "W": (20.3, -24.65, 24.9, -19.2)}
FIELD = {"U": (-20.6, -27.6, -16.9, -22.95), "V": (-2.6, -25.8, 1.1, -22.95), "W": (15.35, -27.6, 18.1, -22.95)}
# (V's bottom edge was -25.5 in M2; -25.8 keeps 0.27 mm from D603's VBUS pad, M3)
# shunt phase pad (F2) and wire pad extents, from the placed board (2026-12-07)
F2 = {"U": (-13.0, -11.3), "V": (5.0, 6.7), "W": (23.0, 24.7)}           # x range; y -19.2..-16.1
WIRE = {"U": (-12.1, -28.7, -7.8, -24.3), "V": (5.9, -28.7, 10.2, -24.3), "W": (18.4, -29.1, 22.6, -24.65)}
SHUNT_F1_RIGHT = {"U": -13.5, "V": 4.5, "W": 22.5}                        # SW strip right edge

VIA_D, VIA_H = 0.6, 0.3
PITCH = 0.9


def mil(pts):
    return [[round(x * MIL, 2), round(y * MIL, 2)] for x, y in pts]


def vbus_band():
    pts = [(-29.8, -9.2), (29.8, -9.2), (29.8, -10.95)]
    for ph in ("W", "V", "U"):
        X = PHASES[ph]
        pts += [(X + 2.0, -10.95), (X + 2.0, -14.2), (X - 2.0, -14.2), (X - 2.0, -10.95)]
    pts += [(-29.8, -10.95)]
    return pts


def sw_strip(ph):
    X = PHASES[ph]
    r = SHUNT_F1_RIGHT[ph]
    return [(X - 2.0, -16.1), (r, -16.1), (r, -19.2), (X - 2.0, -19.2)]


def ph_path(ph):
    f0, f1 = F2[ph]
    c0, cy0, c1, cy1 = CHANNEL[ph]
    w0, wy0, w1, wy1 = WIRE[ph]
    # F2 pad, then the channel, then the wire pad; walked clockwise from the top left. Each
    # step is horizontal or vertical, whichever side of the channel the pads lie on (phase W's
    # wire pad sits left of its shunt, U's and V's right of it).
    pts = [(f0, -16.1), (f1, -16.1), (f1, -19.2)]
    if c1 != f1:
        pts.append((c1, -19.2))
    pts.append((c1, cy0))
    if w1 != c1:
        pts.append((w1, cy0))
    pts += [(w1, wy0), (w0, wy0)]
    if w0 != c0:
        pts.append((w0, cy0))
    pts.append((c0, cy0))
    if c0 != f0:
        pts += [(c0, -19.2), (f0, -19.2)]
    return pts


def ph_l6(ph):
    """The output channel and wire pad on L6, in parallel with L1 (C-009). The shunt pad is
    on L1 only, so vias in the channel join the two layers; the wire pad is plated through."""
    c0, cy0, c1, cy1 = CHANNEL[ph]
    w0, wy0, w1, wy1 = WIRE[ph]
    pts = [(c0, -19.2), (c1, -19.2), (c1, cy0)]
    if w1 != c1:
        pts.append((w1, cy0))
    pts += [(w1, wy0), (w0, wy0)]
    if w0 != c0:
        pts.append((w0, cy0))
    pts.append((c0, cy0))
    return pts


# PH vias in each channel, clear of the shunt's Kelvin sense pads (U and V: pad 4 at the
# channel's top left; W: both sense pads sit in the channel, so the first 2.1 mm below them is
# left free for their escape vias, M3)
PH_VIAS = {"U": ([-10.7, -9.8, -8.9], [-19.9, -20.8, -21.7, -22.6, -23.5]),
           "V": ([7.25, 8.15, 9.05], [-19.9, -20.8, -21.7, -22.6, -23.5]),
           "W": ([20.75, 21.65, 22.55, 23.45, 24.35], [-21.7, -22.6, -23.5])}


# Phase W's field ends at x = 18.1 (its wire pad J141 below the FETs on the right), left of
# the FET's right source bar (pad 4). Under the bars the band to y = -23.0 is all clearance
# around the SW pads (3 and 5): the pour broke there and left pad 4 without GND (found in M3,
# D-033). So W's band goes down to y = -24.0 (J141's exposed-pad clearance, 0.6 mm, starts
# below that) as far right as the FETs, with two vias under the right half.
BAND_BOTTOM = {"U": -23.0, "V": -23.0, "W": -24.0}
# Phase V's field is boxed in (its amplifier right, the bus diode D603 below, the driver parts
# left) and held only 9 vias. Its left side, under the DLH resistor's GND via and up to the
# band under the FETs, is free: the field takes it (M3, C-011).
FIELD_LEFT = {"V": (-4.6, -25.8, -2.6, -22.3)}


def gnd_ls(ph):
    X = PHASES[ph]
    fx0, fy0, fx1, fy1 = FIELD[ph]
    b = BAND_BOTTOM[ph]
    pts = [(X - 2.0, -22.3), (X + 2.0, -22.3), (X + 2.0, b), (fx1, b), (fx1, fy0)]
    if ph in FIELD_LEFT:                   # the lobe reaches the band's top edge: close there
        lx0 = FIELD_LEFT[ph][0]
        return pts + [(lx0, fy0), (lx0, -22.3)]
    return pts + [(fx0, fy0), (fx0, -23.0), (X - 2.0, -23.0)]


# Low-side GND vias (C-011: at least 20 per phase, M3). Packed greedily at 0.8 mm (0.5 mm
# between holes) over the band under the FETs and the field, nearest the source bars' bottom
# ends first, where the current enters. Kept 0.25 mm from the SW pads (3, 5) and 0.1 mm of
# mask web from the GND pads (2, 4); GND vias of the gate-drive template count for spacing.
PITCH_MIN = 0.80
EPC_PADS = {"2": (-1.925, -22.675, -0.933, -20.285), "3": (-0.726, -22.675, -0.105, -18.825),
            "4": (0.105, -22.675, 0.726, -18.825), "5": (0.933, -22.675, 1.925, -18.825)}


def _rect_dist(px, py, r):
    x0, y0, x1, y1 = r
    dx = max(x0 - px, 0.0, px - x1)
    dy = max(y0 - py, 0.0, py - y1)
    return (dx * dx + dy * dy) ** 0.5


def gnd_via_sites(ph):
    import math
    X = PHASES[ph]
    yl = -20.75                                    # low-side FET centre
    rects = [(X - 2.0, BAND_BOTTOM[ph], X + 2.0, -22.3), FIELD[ph]] +         ([FIELD_LEFT[ph]] if ph in FIELD_LEFT else [])
    pads = {k: (X + a, b - yl + yl, X + c, d - yl + yl) for k, (a, b, c, d) in EPC_PADS.items()}
    keep = [(X - 2.35, -20.7), (X - 3.95, -23.05), (X - 7.45, -23.05)]   # template GND vias
    # the phase wire pads (round, 4.0 mm) keep 0.6 mm to everything (D-021)
    wires = [(-9.97, -26.6), (8.03, -26.6), (20.5, -27.0)]
    entries = [(X - 1.43, -22.675), (X + 0.415, -22.675)]
    r = VIA_D / 2

    def inside(px, py):
        for k in range(16):
            a = 2 * math.pi * k / 16
            qx, qy = px + r * math.cos(a), py + r * math.sin(a)
            if not any(x0 - 1e-9 <= qx <= x1 + 1e-9 and y0 - 1e-9 <= qy <= y1 + 1e-9
                       for x0, y0, x1, y1 in rects):
                return False
        return True
    xs0 = min(x0 for x0, _, _, _ in rects)
    xs1 = max(x1 for _, _, x1, _ in rects)
    ys0 = min(y0 for _, y0, _, _ in rects)
    ys1 = max(y1 for _, _, _, y1 in rects)
    cands = []
    nx, ny = int(round((xs1 - xs0) / 0.05)), int(round((ys1 - ys0) / 0.05))
    for i in range(nx + 1):
        for j in range(ny + 1):
            px, py = round(xs0 + 0.05 * i, 3), round(ys0 + 0.05 * j, 3)
            if not inside(px, py):
                continue
            if any(_rect_dist(px, py, pads[k]) < r + 0.25 - 1e-9 for k in ("3", "5")):
                continue
            if any(_rect_dist(px, py, pads[k]) < r + 0.10 - 1e-9 for k in ("2", "4")):
                continue
            if any(math.hypot(px - wx, py - wy) < 2.0 + 0.6 + r + 0.02 for wx, wy in wires):
                continue
            d = min(math.hypot(px - ex, py - ey) for ex, ey in entries)
            cands.append((round(d, 4), px, py))
    cands.sort()
    out = []
    for _, px, py in cands:
        if all(math.hypot(px - qx, py - qy) >= PITCH_MIN - 1e-9 for qx, qy in out + keep):
            out.append((px, py))
    return out


def field_vias(ph):
    fx0, fy0, fx1, fy1 = FIELD[ph]
    out = []
    y = -23.4
    while y - VIA_D / 2 >= fy0 - 1e-9:
        x = fx0 + 0.3 + VIA_D / 2
        while x + VIA_D / 2 <= fx1 - 0.3 + 1e-9:
            out.append((round(x, 3), round(y, 3)))
            x += PITCH
        y -= PITCH
    return out


def hf_cap_vias():
    # GND pads of the two HF caps per phase at (X -/+ 1.0, -11.55)
    return [(X + dx, -11.55) for X in PHASES.values() for dx in (-1.0, 1.0)]


def cap_row_vias():
    # one more beyond the left end of the row; the right end is taken by R629 (motor NTC filter)
    xs = [(k - 8) * 3.32 for k in range(17)] + [-30.15]
    return [(round(x, 3), -6.925) for x in sorted(xs)]


def main():
    data = {"pours": [], "vias": {}}
    data["pours"].append({"name": "VBUS_L1", "net": "VBUS", "layer": "L1_TOP", "outline": mil(vbus_band())})
    data["pours"].append({"name": "GND_CAPS", "net": "GND", "layer": "L1_TOP",
                          "outline": mil([(-30.6, -5.7), (30.6, -5.7), (30.6, -8.9), (-30.6, -8.9)])})
    for ph in PHASES:
        data["pours"].append({"name": f"SW_{ph}", "net": f"SW_{ph}", "layer": "L1_TOP", "outline": mil(sw_strip(ph))})
        data["pours"].append({"name": f"PH_{ph}", "net": f"PH_{ph}", "layer": "L1_TOP", "outline": mil(ph_path(ph))})
        data["pours"].append({"name": f"GND_LS_{ph}", "net": "GND", "layer": "L1_TOP", "outline": mil(gnd_ls(ph))})
        data["vias"][f"field_{ph}"] = mil(gnd_via_sites(ph))
        data["pours"].append({"name": f"PH_{ph}_L6", "net": f"PH_{ph}", "layer": "L6_BOT", "outline": mil(ph_l6(ph))})
        xs, ys = PH_VIAS[ph]
        data["ph_vias"] = data.get("ph_vias", {})
        data["ph_vias"][ph] = mil([(x, y) for y in ys for x in xs])
    data["vias"]["hf_caps"] = mil(hf_cap_vias())
    data["vias"]["cap_row"] = mil(cap_row_vias())
    # 3 decimals: 11.81 mil is 0.29997 mm, under the 0.30 mm minimum of GJD_Via_Power (M3)
    data["via_mils"] = {"diameter": round(VIA_D * MIL, 3), "hole": round(VIA_H * MIL, 3)}
    OUT.write_text(json.dumps(data, indent=1), encoding="utf-8")
    n = {k: len(v) for k, v in data["vias"].items()}
    print(f"{len(data['pours'])} pours, vias {n} -> {OUT.name}")


if __name__ == "__main__":
    main()
