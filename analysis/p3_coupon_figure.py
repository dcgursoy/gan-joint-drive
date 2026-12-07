# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib"]
# ///
"""Phase 3 figure: the DRC test coupons and what the DRC flagged.

Geometry comes from tools/pcb/drc_coupon.pas and drc_coupon_pads.pas (copied
below). The flagged pairs are NOT typed in: they are parsed from Altium's own
DRC reports in docs/drc/, then checked against the expected outcome of every
case. The script stops if the report and the expectation disagree.

Run from the project folder:  uv run analysis/p3_coupon_figure.py
"""

import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Rectangle

ROOT = Path(__file__).resolve().parent.parent
DRC = ROOT / "docs" / "drc"
OUT = ROOT / "docs" / "figures" / "p3_drc_coupon.png"
MIL = 0.0254

# palette: reference categorical slots 1-2 for the layers, fixed status pair
L1C, L3C = "#257de0", "#f47230"
FLAG, PASS = "#dc3c3d", "#0aac23"
INK, INK2, EDGE = "#191919", "#666666", "#999999"

# (id, net, y, x1, x2, width, layer) from drc_coupon.pas
TRACKS = [
    ("t_vbus", "VBUS", 0.0, -10, 10, 1.0, "L1"),
    ("t_gnd1", "GND", 1.0, -10, 10, 0.6, "L1"),
    ("t_3v3", "+3V3", 1.61, -10, 10, 0.3, "L1"),
    ("t_txp", "ECAT_IN_TX+", -5.0, -10, 10, 0.15, "L1"),
    ("t_gnd3", "GND", -3.275, -10, 10, 0.3, "L1"),
    ("t_txn", "ECAT_IN_TX-", -5.35, -10, 10, 0.15, "L1"),
    ("t_edge_top", "GND", 33.55, -2, 2, 0.3, "L1"),
    ("t_vbus_thin", "VBUS", 8.0, -10, 10, 0.3, "L1"),
    ("t_vbus_l3", "VBUS", -12.0, -10, 10, 0.5, "L3"),
    ("t_gnd_l3", "GND", -11.4, -10, 10, 0.3, "L3"),
    ("t_edge_bot", "GND", -33.25, -2, 2, 0.3, "L1"),
]
# case: (label, kind, objects, must flag?, rule text)
CASES = [
    ("1", "clr", ("t_vbus", "t_gnd1"), True, "HV 0.25 mm; gap 0.20"),
    ("2", "clr", ("t_gnd1", "t_3v3"), False, "default 0.15 mm; gap 0.16"),
    ("3a", "clr", ("t_gnd3", "t_txp"), True, "EtherCAT barrier 2.0 mm; gap 1.50"),
    ("3b", "clr", ("t_gnd3", "t_txn"), True, "EtherCAT barrier 2.0 mm; gap 1.85"),
    ("3c", "clr", ("t_txp", "t_txn"), False, "pair inside the barrier; gap 0.20"),
    ("4", "width", ("t_vbus",), False, "power width min 0.5; 1.0 wide"),
    ("5", "edge", ("t_edge_top",), True, "edge 0.5 mm; 0.24 from the edge"),
    ("6", "width", ("t_vbus_thin",), True, "power width min 0.5; 0.3 wide"),
    ("7", "clr", ("t_vbus_l3", "t_gnd_l3"), True, "HV on L3; gap 0.20"),
    ("8", "edge", ("t_edge_bot",), False, "edge 0.5 mm; 0.54 from the edge"),
]
# pads from drc_coupon_pads.pas: id -> (net, x, y), 0.6 x 0.6 mm on L1
PADS = {"P1": ("ECAT_IN_TX+", 0.0, 0.0), "P2": ("GND", 1.6, 0.0),
        "P3": ("ECAT_IN_TX-", 0.0, -0.9), "P4": ("GND", 0.0, 3.0)}
PAD_CASES = [("P1", "P2", True), ("P2", "P3", True), ("P1", "P3", False), ("P1", "P4", False)]
PAIR_MARK = {("P1", "P2"): (0.8, 0.2), ("P2", "P3"): (1.0, -0.65), ("P1", "P3"): (0.2, -0.45),
             ("P1", "P4"): (0.2, 1.5)}

NUM = r"(-?[\d.]+)mil"
TRK = rf"Track \({NUM},{NUM}\)\({NUM},{NUM}\) on (\w+)"


def track_id(x1, y1, x2, y2, layer):
    """Map a report track (mil) back to the coupon track."""
    y = float(y1) * MIL
    lyr = "L1" if layer.startswith("L1") else "L3"
    for tid, _, ty, a, b, _, tl in TRACKS:
        if tl == lyr and abs(ty - y) < 0.01 and abs(a - float(x1) * MIL) < 0.01:
            return tid
    raise SystemExit(f"report track not in the coupon: {x1},{y1} {layer}")


def parse_tracks(path):
    found = set()
    for line in path.read_text(encoding="latin-1").splitlines():
        if "Violation between Clearance Constraint" in line:
            m = re.findall(TRK, line)
            found.add(("clr", frozenset(track_id(*t) for t in m)))
        elif "Violation between Width Constraint" in line:
            found.add(("width", frozenset([track_id(*re.findall(TRK, line)[0])])))
        elif "Board Outline Clearance" in line and "Violation" in line:
            found.add(("edge", frozenset([track_id(*re.findall(TRK, line)[0])])))
    return found


def parse_pads(path):
    found = set()
    for line in path.read_text(encoding="latin-1").splitlines():
        if "Violation between Clearance Constraint" in line:
            found.add(frozenset(re.findall(r"Pad Free-(P\d)", line)))
    return found


def main():
    flagged = parse_tracks(DRC / "phase3_coupon_run.drc")
    pad_flagged = parse_pads(DRC / "phase3_pad_coupon_run.drc")
    bad = []
    for cid, kind, objs, must, _ in CASES:
        got = (kind, frozenset(objs)) in flagged
        if got != must:
            bad.append(cid)
    expected_keys = {(k, frozenset(o)) for _, k, o, m, _ in CASES if m}
    bad += [f"unexpected {sorted(k[1])}" for k in flagged - expected_keys]
    for a, b, must in PAD_CASES:
        if (frozenset((a, b)) in pad_flagged) != must:
            bad.append(f"{a}-{b}")
    bad += [f"unexpected pads {sorted(p)}" for p in pad_flagged
            if p not in {frozenset((a, b)) for a, b, m in PAD_CASES if m}]
    if bad:
        sys.exit(f"DRC report disagrees with the expected outcome: {bad}")
    print(f"track coupon: {len(flagged)} flagged, pad coupon: {len(pad_flagged)} flagged; all as expected")

    ys = {t[0]: t for t in TRACKS}
    fig = plt.figure(figsize=(13.5, 7.6))
    ax = fig.add_axes([0.02, 0.06, 0.50, 0.86])
    ax.set_aspect("equal")
    ax.add_patch(Circle((0, 0), 34, fill=False, ec=EDGE, lw=1.2))
    ax.add_patch(Circle((0, 0), 33.5, fill=False, ec=EDGE, lw=0.6, ls=(0, (3, 3))))
    for tid, net, y, x1, x2, w, lyr in TRACKS:
        ax.add_patch(Rectangle((x1, y - w / 2), x2 - x1, w, color=L1C if lyr == "L1" else L3C, lw=0))
    # callouts to a label column right of the board
    order = ["5", "6", "2", "1", "4", "3a", "3b", "3c", "7", "8"]
    # spread the callout points along the tracks so neighbouring cases do not overlap
    ANCHOR_X = {"4": 4.0, "1": 7.0, "2": 10.0, "3a": 4.0, "3b": 7.0, "3c": 10.0}
    by_id = {c[0]: c for c in CASES}
    col_y = {cid: 30 - i * 6.6 for i, cid in enumerate(order)}
    for cid in order:
        _, kind, objs, must, text = by_id[cid]
        t = ys[objs[0]]
        if len(objs) == 2:
            ty = (ys[objs[0]][2] + ys[objs[1]][2]) / 2
        else:
            ty = t[2]
        tx = ANCHOR_X.get(cid, t[4])
        mark, col = ("✕ flagged", FLAG) if must else ("✓ pass", PASS)
        ax.annotate("", xy=(tx, ty), xytext=(39, col_y[cid]),
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6, shrinkA=0, shrinkB=1))
        ax.plot([tx], [ty], marker="o", ms=4, color=col, zorder=5)
        ax.text(39.5, col_y[cid] + 0.9, f"{cid}  {text}", fontsize=8.6, color=INK, va="center")
        ax.text(39.5, col_y[cid] - 1.5, mark, fontsize=8.6, color=col, va="center", weight="bold")
    ax.set_xlim(-36, 72)
    ax.set_ylim(-40, 41)
    ax.axis("off")
    ax.set_title("Track coupon on the 68 mm board (L1 and L3), checked by Altium's DRC",
                 fontsize=10.5, color=INK, loc="left")
    ax.text(-35, -38.5, "Drawn to scale. The gaps (0.16 to 1.85 mm) are too small to see at board scale;\n"
            "each callout gives its value. Dashed ring: 0.5 mm edge limit.", fontsize=8, color=INK2)
    ax.legend(handles=[Line2D([], [], color=L1C, lw=5, label="L1 copper"),
                       Line2D([], [], color=L3C, lw=5, label="L3 copper"),
                       Line2D([], [], color=FLAG, marker="o", lw=0, label="DRC flagged (must)"),
                       Line2D([], [], color=PASS, marker="o", lw=0, label="DRC passed (must)")],
              loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=4, fontsize=8.5, frameon=False)

    # pad coupon panel
    bx = fig.add_axes([0.62, 0.30, 0.34, 0.58])
    bx.set_aspect("equal")
    for pid, (net, x, y) in PADS.items():
        iso = net.startswith("ECAT")
        bx.add_patch(Rectangle((x - 0.3, y - 0.3), 0.6, 0.6, color=L1C, alpha=1.0 if iso else 0.45, lw=0))
        left = pid in ("P1", "P3")
        bx.text(x - 0.38 if left else x + 0.38, y, f"{pid} {net}", fontsize=8.6, color=INK,
                ha="right" if left else "left", va="center")
    for a, b, must in PAD_CASES:
        (_, xa, ya), (_, xb, yb) = PADS[a], PADS[b]
        col = FLAG if must else PASS
        bx.plot([xa, xb], [ya, yb], color=col, lw=1.4, ls="-" if must else (0, (4, 3)))
        mx, my = PAIR_MARK[(a, b)]
        bx.text(mx, my, ("✕" if must else "✓"), color=col, fontsize=11, weight="bold",
                ha="center", va="center")
    bx.set_xlim(-3.2, 3.8)
    bx.set_ylim(-1.6, 3.8)
    bx.axis("off")
    bx.set_title("Pad coupon: barrier pads (2.0 mm)", fontsize=10.5, color=INK, loc="left")
    fig.text(0.62, 0.20,
             "Solid blue: cable-side (ECAT_ISO) pads.  Pale: GND pads.\n"
             "✕ red: pairs the DRC flagged (P1-P2 1.0 mm, P2-P3 1.24 mm).\n"
             "✓ green dashed: pairs that must pass (P1-P3 0.3 mm inside\n"
             "the barrier, P1-P4 2.4 mm).", fontsize=8.6, color=INK, va="top")
    fig.text(0.62, 0.07, "Source: docs/drc/phase3_coupon_run.drc and phase3_pad_coupon_run.drc\n"
             "(Altium DRC after reload, 2026-12-06); geometry from tools/pcb/drc_coupon*.pas.",
             fontsize=7.8, color=INK2, va="top")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=170, facecolor="white", bbox_inches="tight", pad_inches=0.25)
    print(f"figure -> {OUT}")


if __name__ == "__main__":
    main()
