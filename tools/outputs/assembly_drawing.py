# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib>=3.8", "numpy"]
# ///
"""Assembly drawing GJD-ASY-A (Phase 6, D-074): every designator, including the 225 that are not on the
silkscreen (D-068), drawn inside its part's body outline.

Input: tools/outputs/board_assembly.psv, dumped from the PcbDoc by a script (components, the Mechanical 13 body
outlines, the Mechanical 15 courtyards, overlay pin-1 marks and pads), and part_params.txt for the DNP flags.
Output: Project Outputs for GaN_Joint_Drive/Outputs/Docs/GaN_Joint_Drive_RevA_Assembly.pdf (A3, vector) and a
PNG preview of the top side in docs/figures/p6_assembly_top.png.

Usage: uv run tools/outputs/assembly_drawing.py
"""
from __future__ import annotations

import collections
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Polygon, Rectangle

ROOT = Path(__file__).resolve().parents[2]
DUMP = Path(__file__).parent / "board_assembly.psv"
OUT_PDF = ROOT / "Project Outputs for GaN_Joint_Drive" / "Outputs" / "Docs" / "GaN_Joint_Drive_RevA_Assembly.pdf"
OUT_PNG = ROOT / "docs" / "figures" / "p6_assembly_top.png"
R_BOARD = 37.0
HOLES = [(29.445, -17.0), (-29.445, -17.0), (0.0, 34.0)]   # 2.7 mm NPTH mounting holes (drill file)
A3 = (420 / 25.4, 297 / 25.4)
PT_PER_MM = 72 / 25.4

INK = "#1a1a1a"
PAD = "#c9c9c9"
DNP_INK = "#9a9a9a"


def load():
    comps, trk, arcs, pads = {}, collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list)
    for line in DUMP.read_text().splitlines():
        f = line.split("|")
        if f[0] == "comp":
            comps[f[1]] = dict(x=float(f[2]), y=float(f[3]), rot=float(f[4]), layer=f[5], fp=f[6])
        elif f[0] == "trk":
            trk[(f[1], f[2])].append(tuple(map(float, f[3:8])))
        elif f[0] == "arc":
            arcs[(f[1], f[2])].append(tuple(map(float, f[3:9])))
        elif f[0] == "pad" and f[1]:
            pads[f[1]].append(dict(layer=f[2], x=float(f[3]), y=float(f[4]), w=float(f[5]), h=float(f[6]),
                                   shape=int(f[7]), rot=float(f[8]), hole=float(f[9]), name=f[10]))
    dnp = set()
    for line in (ROOT / "tools/schgen/part_params.txt").read_text(encoding="utf-8").splitlines():
        f = line.split("|")
        if len(f) >= 4 and f[2] == "Fitted" and f[3].startswith("DNP"):
            dnp.add(f[1])
    return comps, trk, arcs, pads, dnp


def body_box(des, trk, comp):
    segs = trk.get((des, "Mechanical 13")) or trk.get((des, "Mechanical 15"))
    if not segs:
        return comp["x"] - 0.5, comp["y"] - 0.5, comp["x"] + 0.5, comp["y"] + 0.5
    xs = [s[0] for s in segs] + [s[2] for s in segs]
    ys = [s[1] for s in segs] + [s[3] for s in segs]
    return min(xs), min(ys), max(xs), max(ys)


def pad_poly(p, mirror):
    w, h, a = p["w"], p["h"], math.radians(p["rot"])
    pts = []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        dx, dy = sx * w / 2, sy * h / 2
        x = p["x"] + dx * math.cos(a) - dy * math.sin(a)
        y = p["y"] + dx * math.sin(a) + dy * math.cos(a)
        pts.append((-x if mirror else x, y))
    return pts


def draw_side(ax, side, comps, trk, arcs, pads, dnp, mirror, scale=None, lim=None):
    """side: 'L1_TOP' or 'L6_BOT'. mirror: draw as seen from below (x negated)."""
    scale = scale or SCALE
    mx = (lambda x: -x) if mirror else (lambda x: x)
    ax.add_patch(Circle((0, 0), R_BOARD, fill=False, lw=0.6, ec=INK))
    for hx, hy in HOLES:
        ax.add_patch(Circle((mx(hx), hy), 1.35, fill=False, lw=0.4, ec=INK))
    pad_layer = "L1_TOP" if side == "L1_TOP" else "L6_BOT"
    overlay = "Top Overlay" if side == "L1_TOP" else "Bottom Overlay"
    for des, c in comps.items():
        if c["layer"] != side:
            continue
        is_dnp = des in dnp
        ink = DNP_INK if is_dnp else INK
        for p in pads.get(des, []):
            if p["layer"] in (pad_layer, "Multi-Layer"):
                if p["shape"] == 1 and abs(p["w"] - p["h"]) < 1e-3:
                    ax.add_patch(Circle((mx(p["x"]), p["y"]), p["w"] / 2, fc=PAD, ec="none"))
                else:
                    ax.add_patch(Polygon(pad_poly(p, mirror), closed=True, fc=PAD, ec="none"))
                if p["hole"] > 0:
                    ax.add_patch(Circle((mx(p["x"]), p["y"]), p["hole"] / 2, fc="white", ec=INK, lw=0.2))
        for x1, y1, x2, y2, w in trk.get((des, "Mechanical 13"), []):
            ax.plot([mx(x1), mx(x2)], [y1, y2], color=ink, lw=0.35, solid_capstyle="butt")
        # pin-1 marks and polarity bars from the overlay, thin
        for x1, y1, x2, y2, w in trk.get((des, overlay), []):
            ax.plot([mx(x1), mx(x2)], [y1, y2], color="#6a6a6a", lw=0.25)
        for cx, cy, r, a0, a1, w in arcs.get((des, overlay), []):
            if abs((a1 - a0) % 360) < 1e-6 or abs(a1 - a0) >= 359.9:
                ax.add_patch(Circle((mx(cx), cy), max(r, 0.08), fc="#6a6a6a", ec="none"))
        x0, y0, x1, y1 = body_box(des, trk, c)
        if mirror:
            x0, x1 = -x1, -x0
        if is_dnp:
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, hatch="////", ec=DNP_INK, lw=0))
        bw, bh = x1 - x0, y1 - y0
        vertical = bh > bw * 1.15
        long_side, short_side = (bh, bw) if vertical else (bw, bh)
        label = des + (" DNP" if is_dnp else "")
        h = min(0.75 * short_side, 0.92 * long_side / (0.62 * len(label) + 0.2), 1.6)
        h = max(h, 0.22)
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, label, ha="center", va="center", rotation=90 if vertical else 0,
                fontsize=h * PT_PER_MM * scale, color=ink, family="DejaVu Sans", fontweight="bold" if h > 0.5 else "normal")
    lim = lim or (R_BOARD + 1)
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.axis("off")


SCALE = 3.0


def page(pdf, side, title, comps, trk, arcs, pads, dnp, mirror, notes, inset=None):
    fig = plt.figure(figsize=A3)
    size = (2 * R_BOARD + 2) * SCALE / 25.4               # inches of board view
    left, bottom = 12 / 25.4, (A3[1] - size) / 2
    ax = fig.add_axes([left / A3[0], bottom / A3[1], size / A3[0], size / A3[1]])
    draw_side(ax, side, comps, trk, arcs, pads, dnp, mirror)
    # title block and notes on the right
    tx = (left + size + 10 / 25.4) / A3[0]
    fig.text(tx, 0.93, "GaN Joint Drive Rev A", fontsize=16, weight="bold", family="DejaVu Sans")
    fig.text(tx, 0.895, title, fontsize=12, family="DejaVu Sans")
    y = 0.85
    for n in notes:
        fig.text(tx, y, n, fontsize=7.2, family="DejaVu Sans", va="top", wrap=True)
        y -= 0.026 * (1 + n.count("\n"))
    tb = [("DWG NO.", "GJD-ASY-A"), ("REV", "A"), ("SCALE", f"{SCALE:g}:1 (A3)"), ("BOM", "GJD-BOM-A"),
          ("PCB", "GJD-PCB-A"), ("SCH", "GJD-SCH-A"), ("DATE", "2026-12-11"), ("SHEET", f"{pdf.get_pagecount() + 1} of 2")]
    for i, (k, v) in enumerate(tb):
        fig.text(tx, 0.16 - i * 0.017, f"{k}:", fontsize=7.5, family="DejaVu Sans", color="#555555")
        fig.text(tx + 0.07, 0.16 - i * 0.017, v, fontsize=7.5, family="DejaVu Sans", weight="bold")
    if inset:
        isc, ilim = inset                                   # scale, half-width in board mm
        isz = 2 * ilim * isc / 25.4
        axi = fig.add_axes([tx, (A3[1] - isz) / 2 / A3[1], isz / A3[0], isz / A3[1]])
        draw_side(axi, side, comps, trk, arcs, pads, dnp, mirror, scale=isc, lim=ilim)
        axi.add_patch(Circle((0, 0), 5.5, fill=False, ls="--", lw=0.5, ec="#777777"))
        fig.text(tx, (A3[1] + isz) / 2 / A3[1] + 0.01, f"Detail: encoder pocket (dashed: 11 mm pocket), {isc:g}:1",
                 fontsize=8, family="DejaVu Sans")
    pdf.savefig(fig)
    return fig


def main():
    comps, trk, arcs, pads, dnp = load()
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    top = [d for d, c in comps.items() if c["layer"] == "L1_TOP"]
    bot = [d for d, c in comps.items() if c["layer"] == "L6_BOT"]
    pad_only = sorted(d for d, c in comps.items() if c["fp"].startswith(("TP_SMD_", "WIRE_PAD_", "TAGCONNECT_")))
    dnp_l = sorted(dnp & set(comps))
    common = [
        "NOTES",
        "1. Parts and values per BOM GJD-BOM-A (GaN_Joint_Drive_RevA_BOM_full.csv);\n    placement per GaN_Joint_Drive_RevA_CPL_JLCPCB.csv.",
        "2. Every designator is shown here; only 52 are on the silkscreen (D-068).",
        f"3. Not fitted (DNP, hatched): {' '.join(dnp_l)}\n    (brake chopper option, D-004).",
        "4. Pads only, nothing to place: test pads TP*, J301 (Tag-Connect TC2030-NL),\n    J101 J121 J141 J601 J602 (AWG14 wire holes, wired at integration).",
        "5. Pin 1 / cathode marks as on the overlay (grey). LEDs: pin 1 = cathode.",
        "6. Board: 74 mm round, 6 layers, 1.6 mm. Fabrication notes: GJD-FAB-A.",
    ]
    with PdfPages(OUT_PDF) as pdf:
        f1 = page(pdf, "L1_TOP", f"Assembly drawing, top side ({len(top)} parts), view from top",
                  comps, trk, arcs, pads, dnp, False, common)
        f1.savefig(OUT_PNG, dpi=110)
        plt.close(f1)
        f2 = page(pdf, "L6_BOT", f"Assembly drawing, bottom side ({len(bot)} parts: {' '.join(sorted(bot))}),\nview from bottom (mirrored)",
                  comps, trk, arcs, pads, dnp, True,
                  common[:1] + ["1. Motor side. Only the encoder U501 and its two supply capacitors,\n    inside the 11 mm pocket on the shaft axis (D-007, MEC-3, MEC-5).",
                                "2. Height limit on this side 1.5 mm (MEC-5)."], inset=(10.0, 7.0))
        plt.close(f2)
    print(f"wrote {OUT_PDF.name}: top {len(top)} parts, bottom {len(bot)}; DNP {len(dnp_l)}; pads-only {len(pad_only)}")


if __name__ == "__main__":
    main()
