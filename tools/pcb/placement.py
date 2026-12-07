# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib"]
# ///
"""Placement as data for GaN_Joint_Drive.PcbDoc (Phase 4).

Two kinds of placement:
  * MANUAL: the parts that set the layout (FETs, drivers, ICs, magnetics, connectors, power
    passives), with explicit x, y (mm from the board centre), rotation and side, chosen from
    the datasheet layout guidance (design log D-027);
  * AUTO: every other part goes to the nearest free spot to the pad it connects to on its
    anchor part (the IC pin it serves: a decoupling cap next to its VDD pin, a pull-up next to
    its signal pin). Parts are taken in order of how close they must be (ANCHOR_ORDER).

Checks on every run: no courtyard overlaps, every courtyard inside the board (radius R_LIMIT)
and outside the keep-outs (mounting holes, the encoder pocket for top/bottom rules).

Run from the project folder:  uv run tools/pcb/placement.py
Writes tools/pcb/placement.json (designator, x/y in mils from the board origin, rotation,
layer) for place_components, and docs/figures/p4_floorplan.png.
"""

import importlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools" / "schgen"))
import footprints as F  # noqa: E402

R_BOARD = 37.0
R_LIMIT = 36.4            # courtyard corners stay inside: 0.5 mm copper rule + margin
GRID = 0.05               # mm, placement grid
MIL = 1 / 0.0254

# mounting holes (D-024 footprint, 6 mm keep-out), 120 deg apart at r = 34 (Q-013)
HOLES = [(0.0, 34.0), (-29.445, -17.0), (29.445, -17.0)]     # r = 34 mm, 120 deg apart
HOLE_KEEPOUT_R = 3.0
POCKET_R = 5.5            # MEC-5: bottom parts only inside the encoder pocket
GAP = 0.02                # mm between courtyards (touching courtyards round to 0.4999 mm pad gaps)
# EtherCAT cable-side zones (D-022): the ISO copper of each port plus the 2 mm barrier. Only
# parts whose every net is cable side (CMCs, Bob-Smith resistors) may sit inside; the parts
# that straddle the barrier (transformers, Bob-Smith caps, connectors) are placed by hand.
ISO_ZONES = [(2.6, 19.8, 17.6, 36.5), (-17.6, 19.8, -2.6, 36.5)]
# ordinary (non cable-side) auto-placed parts keep out of the whole band, middle column
# included: only the hand-placed CHASSIS parts (R460, the Bob-Smith caps' CHASSIS pads) sit there
NON_ISO_KEEPOUT = (-17.6, 19.8, 17.6, 36.5)
ISO_INSET = 1.75   # cable-side-only parts stay this far inside a zone (2 mm pad gap - 0.25 courtyard)
# the mated JST GH plugs: 6.25 mm wide, 3.1 mm in front of each mating face (JST eGH.pdf via
# D_magnetics_connectors.md); no part may sit there
PLUG_KEEPOUTS = [(6.875, 32.6, 13.125, 35.6), (-13.125, 32.6, -6.875, 35.6)]   # from the connector courtyard edge

# ------------------------------------------------------------------ data
from rules import part_pin_nets  # noqa: E402


def load_parts():
    fps = {fp["footprint"]: fp for fp in F.load()}
    fmap = {}
    for line in (HERE / "footprint_map.tsv").read_text(encoding="utf-8").splitlines():
        ref, fp, sheet, how = line.split("\t")
        fmap[ref] = (fp, sheet)
    from build_sheets import ALL
    pins = {}
    for name in ALL:
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError:
            continue
        for pt in mod.build().parts:
            pins[pt.ref] = part_pin_nets(pt)
    return fps, fmap, pins


def courtyard(fp):
    xs0, ys0, xs1, ys1 = zip(*[F.pad_box(p) for p in fp["pads"]])
    bx, by = fp["body"]["x"] / 2, fp["body"]["y"] / 2
    c = F.COURTYARD
    return (min(min(xs0), -bx) - c, min(min(ys0), -by) - c, max(max(xs1), bx) + c, max(max(ys1), by) + c)


def rot_pt(x, y, rot, side="top"):
    if side == "bottom":
        x = -x                     # mirrored when flipped to the bottom
    t = math.radians(rot)
    return (x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t))


def placed_box(fp, x, y, rot, side="top"):
    x0, y0, x1, y1 = courtyard(fp)
    pts = [rot_pt(px, py, rot, side) for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    xs, ys = zip(*pts)
    return (x + min(xs), y + min(ys), x + max(xs), y + max(ys))


def pad_xy(fp, name, x, y, rot, side="top"):
    for p in fp["pads"]:
        if p["name"] == name:
            px, py = rot_pt(p["x"], p["y"], rot, side)
            return (x + px, y + py)
    return None


# ------------------------------------------------------------------ manual placement
# (x, y, rotation deg CCW, side). Coordinates in mm from the board centre, top view.
MANUAL = {}


def phase_cell(ph, X, first_cap, amp_xy):
    """One half bridge after EPC2367 Fig. 13 (design log D-027): bus caps above the
    high-side FET, high side above low side (drain stripes up, source down: the FET's native
    orientation), driver on the left so the gate loops run horizontally, the switch node
    leaving to the right into the shunt; the phase wire pad at the rim."""
    n = {"U": 0, "V": 2, "W": 4}[ph]
    q_h, q_l = f"Q1{n}1", f"Q1{n}2"
    yh, yl = -15.75, -20.2
    MANUAL[q_h] = (X, yh, 0, "top")
    MANUAL[q_l] = (X, yl, 0, "top")
    # HF loop caps right above the high-side drain, VBUS pad down (rot 270)
    MANUAL[f"C1{n + 1}0"] = (X - 1.0, -12.25, 270, "top")
    MANUAL[f"C1{n + 1}1"] = (X + 1.0, -12.25, 270, "top")
    # driver left of the FETs, outputs (bottom row) facing the FETs (rot 90)
    MANUAL[f"U1{n}1"] = (X - 6.2, (yh + yl) / 2, 90, "top")
    # inline phase shunt right of the switch node, F1 (SW) toward the FETs
    MANUAL[f"R1{n}5"] = (X + 4.75, (yh + yl) / 2, 0, "top")
    # current-sense amplifier under the shunt's sense pads (S1/S2 are the bottom pads), offset
    # left so the phase copper can leave the right force pad (F2) straight down to the wire pad
    MANUAL[f"U20{n // 2 + 1}"] = amp_xy[ph]
    # bus caps: six per phase in the shared DC-link row
    for k in range(6):
        MANUAL[f"C1{n}{4 + k}"] = (first_cap + 3.32 * k, -8.5, 270, "top")


AMP = {"U": (-14.4, -24.2, 0, "top"), "V": (3.6, -24.4, 0, "top"), "W": (16.0, -25.0, 0, "top")}
phase_cell("U", -18.0, -28.22, AMP)    # 18 caps at 3.32 mm pitch, centred: x_k = (k - 8.5) * 3.32
phase_cell("V", 0.0, -8.30, AMP)
phase_cell("W", 18.0, 11.62, AMP)
MANUAL.update({
    # phase wire pads at the rim, under each shunt
    "J101": (-10.0, -26.6, 0, "top"),
    "J121": (8.0, -26.6, 0, "top"),
    "J141": (20.5, -27.0, 0, "top"),
    # encoder on the shaft axis, motor side (MEC-3, MEC-5)
    "U501": (0.0, 0.0, 0, "bottom"),
    # input chain, left (D-027): 48 V pads at the left rim, TVS across them, back-to-back
    # FETs with their sources facing (rot 90 / 270), bus shunt, bulk capacitor
    "J601": (-33.0, 6.0, 0, "top"),
    "J602": (-33.5, 0.0, 0, "top"),
    "D601": (-27.0, 3.0, 90, "top"),
    "Q601": (-26.0, 12.8, 90, "top"),
    "Q602": (-18.8, 12.8, 270, "top"),
    "R613": (-12.0, 12.8, 0, "top"),
    "U204": (-12.0, 8.0, 0, "top"),
    "U601": (-22.0, 19.5, 0, "top"),
    "C606": (-16.6, 0.0, 0, "top"),
    # input filter inductor in the centre: VBUS drops straight onto the DC-link row below
    "L601": (-3.5, 0.5, 0, "top"),
    # EtherCAT at the top (D-022, D-027): connectors at the rim facing out (rot 180),
    # common-mode chokes, then transformers (cable side up), LAN9252 below them
    "J401": (10.0, 30.0, 180, "top"),
    "J402": (-10.0, 30.0, 180, "top"),
    # transformers 6.8 mm apart: a PHY pin of one stays >= 2 mm from a cable pin of the other
    "L401": (6.8, 25.05, 0, "top"),
    "L402": (13.4, 25.05, 0, "top"),
    "T401": (6.5, 21.5, 0, "top"),
    "T402": (13.3, 21.5, 0, "top"),
    "L403": (-6.8, 25.05, 0, "top"),
    "L404": (-13.4, 25.05, 0, "top"),
    "T403": (-6.5, 21.5, 0, "top"),
    "T404": (-13.3, 21.5, 0, "top"),
    "U401": (0.0, 13.5, 0, "top"),
    # controller and supplies, right
    "U301": (13.5, 6.0, 0, "top"),
    "J301": (26.5, 5.8, 90, "top"),
    "U602": (26.0, 13.8, 0, "top"),
    "L602": (22.25, 20.55, 0, "top"),   # outside cable-side zone A
    # window comparators between the current-sense outputs and the MCU
    "U205": (5.0, -3.0, 0, "top"),
    "U206": (5.0, 1.5, 0, "top"),
    # 3.3 V buck next to the 5 V buck that feeds it
    "U603": (21.0, 11.6, 0, "top"),
    # Bob-Smith caps straddle each cable-side zone edge: BS pad in the zone, CHASSIS pad in the
    # middle column with R460 (CHASSIS to GND), outside both zones (D-022)
    "C426": (2.4, 27.0, 0, "top"),      # pin 2 = BS_A toward zone A (+x), pin 1 = CHASSIS
    "C428": (-2.4, 27.0, 180, "top"),   # pin 2 = BS_B toward zone B (-x)
    "R460": (0.0, 23.2, 90, "top"),
    # Bob-Smith 75 ohm resistors (centre tap -> BS node): between each port's two chokes,
    # inside the cable-side zone, clear of the connector anchors
    "R424": (10.0, 24.25, 0, "top"),
    "R425": (10.0, 25.7, 0, "top"),
    "R444": (-10.0, 24.25, 0, "top"),
    "R445": (-10.0, 25.7, 0, "top"),
    # connectors at the rim facing out: motor NTC (right), brake resistor pads (bottom, DNP)
    "J603": (32.5, -2.75, 90, "top"),
    "J604": (-4.5, -32.8, 0, "top"),
    "J605": (1.5, -33.6, 0, "top"),
    "D603": (-2.35, -27.8, 0, "top"),
    "Q603": (-5.5, -22.65, 0, "top"),
})


# motor-side parts (MEC-5: only inside the encoder pocket): the sensor and its decoupling.
# R501 (CSn pull-up) needs no proximity and goes on top.
BOTTOM = {"U501", "C502"}

# ------------------------------------------------------------------ auto placement
ANCHOR_ORDER = []        # filled in main(): decoupling first, then the rest


FANOUT = {}


def anchor_target(ref, fps, fmap, pins, placed):
    """The pad this part should sit next to. Each placed part scores the nets it shares with
    this one, a net counting 1/sqrt(its pin count) (a specific net beats a board-wide rail;
    GND does not count); an IC or other active part on the same sheet scores a bonus. The
    target is the anchor's pad on the most specific shared net. Returns (x, y) or None."""
    best, score = None, 0.0
    my_nets = {n for n in pins.get(ref, {}).values() if n != "GND"}
    for other, (x, y, rot, side) in placed.items():
        shared = [(num, net) for num, net in pins.get(other, {}).items() if net in my_nets]
        if not shared:
            continue
        s = sum(1 / math.sqrt(FANOUT.get(net, 2)) for _, net in set(shared))
        if fmap[other][1] == fmap[ref][1]:
            s += 0.3
        if other[0] in "UQTLJY" and not fmap[other][0].startswith(("C0", "R0")):
            s += 0.3
        if s > score:
            num, net = min(shared, key=lambda t: FANOUT.get(t[1], 2))
            xy = pad_xy(fps[fmap[other][0]], num, x, y, rot, side)
            if xy:
                best, score = xy, s
    return best


def round_radius(fp):
    """Courtyard radius of a footprint that is one round pad, else None."""
    if len(fp["pads"]) == 1 and fp["pads"][0].get("shape") == "round":
        return fp["pads"][0]["w"] / 2 + F.COURTYARD
    return None


def fits(box, boxes, side, round_r=None, iso_ok=True, gap=GAP):
    x0, y0, x1, y1 = box
    for kx0, ky0, kx1, ky1 in PLUG_KEEPOUTS:
        if x0 < kx1 and x1 > kx0 and y0 < ky1 and y1 > ky0:
            return False
    if iso_ok == "inside":                # cable-side-only part: well inside a zone
        if not any(x0 >= zx0 + ISO_INSET and x1 <= zx1 - ISO_INSET and y0 >= zy0 + ISO_INSET
                   for zx0, zy0, zx1, zy1 in ISO_ZONES):
            return False
    elif not iso_ok:                      # ordinary part: outside the whole band
        zx0, zy0, zx1, zy1 = NON_ISO_KEEPOUT
        if x0 < zx1 and x1 > zx0 and y0 < zy1 and y1 > zy0:
            return False
    if round_r is not None:              # single round pad: check the circle, not the box
        if math.hypot((x0 + x1) / 2, (y0 + y1) / 2) + round_r > R_LIMIT:
            return False
    else:
        for cx, cy in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            if math.hypot(cx, cy) > R_LIMIT:
                return False
            if side == "bottom" and math.hypot(cx, cy) > POCKET_R:
                return False
    for hx, hy in HOLES:
        nx, ny = min(max(hx, x0), x1), min(max(hy, y0), y1)
        if math.hypot(nx - hx, ny - hy) < HOLE_KEEPOUT_R:
            return False
    for (b, s) in boxes:
        if s != side:
            continue
        if x0 < b[2] + gap and x1 > b[0] - gap and y0 < b[3] + gap and y1 > b[1] - gap:
            return False
    return True


ISO_NETS = None


def iso_only(ref, pins):
    """True when every net of the part is on the EtherCAT cable side."""
    global ISO_NETS
    if ISO_NETS is None:
        import rules
        ISO_NETS = set(rules.NET_CLASSES["ECAT_ISO"])
    nets = set(pins.get(ref, {}).values())
    return "inside" if (nets and nets <= ISO_NETS) else False


def auto_place(ref, fp, target, boxes, side="top", rmax=24.0, iso_ok=True):
    tx, ty = target
    best = None
    step = 0.25
    for ring in range(int(rmax / step)):
        r = ring * step
        n = max(1, int(2 * math.pi * r / step))
        for k in range(n):
            a = 2 * math.pi * k / n
            x = round((tx + r * math.cos(a)) / GRID) * GRID
            y = round((ty + r * math.sin(a)) / GRID) * GRID
            for rot in (0, 90):
                box = placed_box(fp, x, y, rot, side)
                if fits(box, boxes, side, round_radius(fp), iso_ok):
                    return (x, y, rot, side)
        if best:
            break
    return None


def main():
    fps, fmap, pins = load_parts()
    for nets in pins.values():
        for net in nets.values():
            FANOUT[net] = FANOUT.get(net, 0) + 1
    placed, boxes, problems = {}, [], []
    for ref, (x, y, rot, side) in MANUAL.items():
        fp = fps[fmap[ref][0]]
        box = placed_box(fp, x, y, rot, side)
        # hand-placed parts may touch exactly (the hot loop is laid out courtyard to courtyard)
        if not fits(box, boxes, side, round_radius(fp), gap=-1e-6):
            problems.append(f"MANUAL {ref} does not fit at ({x}, {y}) rot {rot}")
        placed[ref] = (x, y, rot, side)
        boxes.append((box, side))
    # parts whose distance to one pin matters most go first, in this order
    PRIORITY = ["Y301", "Y401", "C311", "C312",
                "D101", "D121", "D141", "C101", "C121", "C141",
                "R103", "R104", "R123", "R124", "R143", "R144",
                "C102", "C103", "C122", "C123", "C142", "C143",
                "U604", "R630", "R632", "C620", "C621", "C502"]
    HINT = {"U604": "Q603", "R630": "Q603", "R632": "Q603"}
    for ref in PRIORITY:
        if ref in placed or ref not in fmap:
            continue
        fp = fps[fmap[ref][0]]
        side = "bottom" if ref in BOTTOM else "top"
        if ref in HINT and HINT[ref] in placed:
            target = placed[HINT[ref]][:2]
        else:
            target = anchor_target(ref, fps, fmap, pins, placed) or (0.0, 0.0)
        spot = auto_place(ref, fp, target, boxes, side, iso_ok=iso_only(ref, pins))
        if spot:
            placed[ref] = spot
            boxes.append((placed_box(fp, *spot), spot[3]))
    rest = [r for r in fmap if r not in placed]
    # decoupling-type parts (two pins, one of them a ground/supply) first, nearest anchors
    def prio(ref):
        # big parts first (largest courtyard first), then parts on ground (decoupling)
        x0, y0, x1, y1 = courtyard(fps[fmap[ref][0]])
        area = (x1 - x0) * (y1 - y0)
        nets = set(pins.get(ref, {}).values())
        return (0 if area > 12 else 1, -area if area > 12 else 0, 0 if "GND" in nets else 1, ref)
    unplaced = []
    for ref in sorted(rest, key=prio):
        fp = fps[fmap[ref][0]]
        side = "bottom" if ref in BOTTOM else "top"
        target = anchor_target(ref, fps, fmap, pins, placed) or ((0.0, 0.0) if side == "bottom" else (0.0, 20.0))
        spot = auto_place(ref, fp, target, boxes, side, iso_ok=iso_only(ref, pins))
        if spot is None:
            unplaced.append(ref)
            continue
        placed[ref] = spot
        boxes.append((placed_box(fp, *spot), spot[3]))
    # second pass for parts with no free spot near their anchor: search wider
    retry, unplaced = unplaced, []
    for ref in retry:
        fp = fps[fmap[ref][0]]
        side = "bottom" if ref in BOTTOM else "top"
        target = anchor_target(ref, fps, fmap, pins, placed) or (0.0, 0.0)
        spot = auto_place(ref, fp, target, boxes, side, rmax=40.0, iso_ok=iso_only(ref, pins))
        if spot is None:
            unplaced.append(ref)
            continue
        placed[ref] = spot
        boxes.append((placed_box(fp, *spot), spot[3]))
    out = [{"designator": r, "x": round(x * MIL, 2), "y": round(y * MIL, 2), "rotation": rot,
            "layer": side} for r, (x, y, rot, side) in sorted(placed.items())]
    (HERE / "placement.json").write_text(json.dumps(out, indent=0), encoding="utf-8")
    for p in problems:
        print(p)
    print(f"{len(placed)} placed ({len(MANUAL)} manual), {len(unplaced)} unplaced: {unplaced[:40]}")
    figure(fps, fmap, placed)


def figure(fps, fmap, placed):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    colors = {"01_": "#d9534f", "02_": "#f0ad4e", "03_": "#5bc0de", "04_": "#5cb85c",
              "05_": "#9467bd", "06_": "#7f7f7f"}
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.add_patch(Circle((0, 0), R_BOARD, fill=False, lw=1.5, ec="#333"))
    ax.add_patch(Circle((0, 0), POCKET_R, fill=False, lw=0.8, ec="#9467bd", ls="--"))
    for hx, hy in HOLES:
        ax.add_patch(Circle((hx, hy), HOLE_KEEPOUT_R, fill=True, fc="#ddd", ec="#555"))
    for ref, (x, y, rot, side) in placed.items():
        fp = fps[fmap[ref][0]]
        x0, y0, x1, y1 = placed_box(fp, x, y, rot, side)
        col = colors.get(fmap[ref][1][:3], "#888")
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=col, ec="k" if side == "top" else "#9467bd",
                               lw=0.4, alpha=0.55 if side == "top" else 0.3))
        if (x1 - x0) * (y1 - y0) > 6:
            ax.text(x, y, ref, ha="center", va="center", fontsize=5.5)
    ax.set_xlim(-38, 38)
    ax.set_ylim(-38, 38)
    ax.set_aspect("equal")
    ax.set_title("GaN Joint Drive Rev A placement (top view; purple outline = motor side)", fontsize=10)
    out = ROOT / "docs" / "figures" / "p4_floorplan.png"
    fig.savefig(out, dpi=160, bbox_inches="tight")
    print(f"figure -> {out}")


if __name__ == "__main__":
    main()
