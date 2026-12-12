# /// script
# requires-python = ">=3.10"
# dependencies = ["shapely>=2", "matplotlib>=3.8", "numpy"]
# ///
"""Photo-style render of both board faces from the released Gerbers (portfolio figure).

Builds each face from the fab files only: outer copper (dark/clear polarity applied), the solder-mask
openings (ENIG gold where they expose copper, bare laminate elsewhere), the legend clipped at the mask
openings as a fab clips it, and every drill hit. The mask colour is illustrative (the fab notes leave it
open). Writes docs/figures/p6_board_render.png (both faces) and p6_board_render_top.png.

Usage: uv run tools/outputs/render_board.py [fab folder]
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, PathPatch
from shapely.affinity import scale as sscale
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).parent))
from check_gerbers import FAB, STEM, Gerber, read_drill  # noqa: E402
from render_gerbers import compose, to_path  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT_BOTH = ROOT / "docs" / "figures" / "p6_board_render.png"
OUT_TOP = ROOT / "docs" / "figures" / "p6_board_render_top.png"
R = 37.0
MASK = "#1f5a36"          # green mask over bare laminate
MASK_CU = "#2e7444"       # green mask over copper
LAMINATE = "#c9b98f"      # laminate seen through a mask opening with no copper
GOLD = "#d6b04c"          # ENIG
SILK = "#f4f4f0"
BG = "#ffffff"


def legend(g: Gerber):
    lines = [LineString([(a, b), (c, d)]).buffer(max(w, 0.05) / 2, 6) for a, b, c, d, w in g.draws if (a, b) != (c, d)]
    return unary_union(lines + [it for p, it in g.items if not isinstance(it, tuple)])


def face(ax, fab: Path, cu: str, mask: str, silk: str, holes, mirror: bool, slots=()):
    board = Point(0, 0).buffer(R, 256)
    copper = compose(Gerber(fab / f"{STEM}.{cu}")).intersection(board)
    openings = compose(Gerber(fab / f"{STEM}.{mask}")).intersection(board)
    gold = copper.intersection(openings)
    bare = openings.difference(copper)
    ink = legend(Gerber(fab / f"{STEM}.{silk}")).difference(openings).intersection(board)
    shapes = [(board, MASK), (copper, MASK_CU), (bare, LAMINATE), (gold, GOLD), (ink, SILK)]
    for shp, colour in shapes:
        if mirror:
            shp = sscale(shp, xfact=-1, yfact=1, origin=(0, 0))
        if not shp.is_empty:
            ax.add_patch(PathPatch(to_path(shp), fc=colour, ec="none"))
    for x, y, d in holes:
        ax.add_patch(Circle((-x if mirror else x, y), d / 2, fc=BG, ec="none"))
    for x1, y1, x2, y2, w in slots:
        sl = LineString([(x1, y1), (x2, y2)]).buffer(w / 2, 16)
        if mirror:
            sl = sscale(sl, xfact=-1, yfact=1, origin=(0, 0))
        ax.add_patch(PathPatch(to_path(sl), fc=BG, ec="none"))
    ax.add_patch(Circle((0, 0), R, fill=False, ec="#123521", lw=1.2))
    ax.set_xlim(-R - 1, R + 1)
    ax.set_ylim(-R - 1, R + 1)
    ax.set_aspect("equal")
    ax.axis("off")


def read_slots(path: Path):
    """Routed slots in Altium's Excellon (G00 start, M15, G01 end, M16): [(x1, y1, x2, y2, width)] in mm."""
    import re
    width, out, x, y, start = 0.0, [], 0.0, 0.0, None
    def conv(v):
        neg = v.startswith("-")
        v = v.lstrip("-").ljust(7, "0")
        return (-1 if neg else 1) * int(v) / 1e5 * 25.4
    for line in path.read_text().splitlines():
        m = re.match(r"T\d+F\d+S\d+C([\d.]+)", line)
        if m:
            width = float(m.group(1)) * 25.4
        m = re.fullmatch(r"(G0[01])(?:X(-?\d+))?(?:Y(-?\d+))?", line.strip())
        if m:
            x = conv(m.group(2)) if m.group(2) else x
            y = conv(m.group(3)) if m.group(3) else y
            if m.group(1) == "G00":
                start = (x, y)
            elif start:
                out.append((*start, x, y, width))
    return out


def main():
    fab = Path(sys.argv[1]) if len(sys.argv) > 1 else FAB
    holes = []
    for name in (f"{STEM}-RoundHoles-Plated.TXT", f"{STEM}-RoundHoles-NonPlated.TXT"):
        for _, (dia, hits, _) in read_drill(fab / name).items():
            holes += [(x, y, dia) for x, y in hits]
    slots = read_slots(fab / f"{STEM}-SlotHoles-NonPlated.TXT")

    fig, axes = plt.subplots(1, 2, figsize=(14, 7.2))
    face(axes[0], fab, "GTL", "GTS", "GTO", holes, mirror=False, slots=slots)
    face(axes[1], fab, "GBL", "GBS", "GBO", holes, mirror=True, slots=slots)
    axes[0].set_title("Top side", fontsize=13)
    axes[1].set_title("Motor side, seen from below", fontsize=13)
    fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.94, wspace=0.04)
    fig.savefig(OUT_BOTH, dpi=150, facecolor=BG)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 9))
    face(ax, fab, "GTL", "GTS", "GTO", holes, mirror=False, slots=slots)
    fig.tight_layout()
    fig.savefig(OUT_TOP, dpi=170, facecolor=BG)
    print("wrote", OUT_BOTH, OUT_TOP, f"({len(holes)} round holes, {len(slots)} slots: {slots})")


if __name__ == "__main__":
    main()
