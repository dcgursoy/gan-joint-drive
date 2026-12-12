# /// script
# requires-python = ">=3.10"
# dependencies = ["shapely>=2", "matplotlib>=3.8", "numpy"]
# ///
"""Render the six copper layers from the released Gerbers (Phase 6 figure, D-074).

Reads the fab files with check_gerbers.Gerber (dark and clear polarity applied in file order, so pour
cut-outs come out as Altium wrote them), draws the drill hits on top, and writes
docs/figures/p6_gerber_copper.png. What is drawn is what the fab receives, not Altium's view of the board.

Usage: uv run tools/outputs/render_gerbers.py [fab folder]
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, PathPatch
from matplotlib.path import Path as MPath
from shapely.geometry import LineString, MultiPolygon, Polygon
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).parent))
from check_gerbers import FAB, STEM, Gerber, read_drill  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "figures" / "p6_gerber_copper.png"
LAYERS = [("GTL", "L1 top (2 oz): parts, power-stage pours"), ("G1", "L2 GND: power-loop return"),
          ("G2", "L3 signals: 100 Ω EtherCAT pairs"), ("G3", "L4 GND"),
          ("G4", "L5 power: VBUS, supply mini-planes"), ("GBL", "L6 bottom (2 oz): gap-pad face")]
COPPER = "#b5651d"
EDGE = "#8c8c8c"


def geom(item):
    if isinstance(item, tuple):
        x1, y1, x2, y2, w = item
        if w <= 0:
            return None
        return LineString([(x1, y1), (x2, y2)]).buffer(w / 2, 8) if (x1, y1) != (x2, y2) else \
            LineString([(x1, y1), (x1 + 1e-6, y1)]).buffer(w / 2, 8)
    return item


def compose(g: Gerber):
    result = Polygon()
    group, pol = [], None
    for p, it in g.items + [("END", None)]:
        if p != pol and group:
            u = unary_union(group)
            result = result.union(u) if pol == "D" else result.difference(u)
            group = []
        pol = p
        if it is not None:
            gg = geom(it)
            if gg is not None and not gg.is_empty:
                group.append(gg)
    return result


def polygons(shape):
    """Every Polygon inside a (Multi)Polygon or GeometryCollection; lines and points are dropped."""
    if isinstance(shape, Polygon):
        return [shape]
    return [p for g in getattr(shape, "geoms", []) for p in polygons(g)]


def to_path(shape):
    verts, codes = [], []
    for poly in polygons(shape):
        if poly.is_empty:
            continue
        for ring in [poly.exterior, *poly.interiors]:
            xy = list(ring.coords)
            verts += xy
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(xy) - 2) + [MPath.CLOSEPOLY]
    return MPath(verts, codes)


def main():
    fab = Path(sys.argv[1]) if len(sys.argv) > 1 else FAB
    holes = []
    for name in (f"{STEM}-RoundHoles-Plated.TXT", f"{STEM}-RoundHoles-NonPlated.TXT"):
        for _, (dia, hits, _) in read_drill(fab / name).items():
            holes += [(x, y, dia) for x, y in hits]
    fig, axes = plt.subplots(2, 3, figsize=(13.5, 9.4))
    for ax, (ext, title) in zip(axes.flat, LAYERS):
        shape = compose(Gerber(fab / f"{STEM}.{ext}"))
        ax.add_patch(PathPatch(to_path(shape), fc=COPPER, ec="none"))
        for x, y, d in holes:
            ax.add_patch(Circle((x, y), d / 2, fc="white", ec="none"))
        ax.add_patch(Circle((0, 0), 37.0, fill=False, ec=EDGE, lw=0.8))
        ax.set_xlim(-38, 38)
        ax.set_ylim(-38, 38)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(f"{title}\n{shape.area / (3.14159 * 37 ** 2) * 100:.0f} % copper", fontsize=10)
        print(f"{ext}: copper {shape.area:.0f} mm^2")
    fig.suptitle("GaN Joint Drive Rev A: the six copper layers as released (rendered from the Gerbers, "
                 "with every drill hit)", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(OUT, dpi=140)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
