"""Whole-board map from board_full.psv: L1 copper/pads, L3 and L6 tracks, pour outlines, part labels."""
import sys, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import box, LineString, Polygon
from shapely.affinity import rotate
x0, y0, x1, y1 = [float(v) for v in sys.argv[1:5]]
out = sys.argv[5]
rows = [l.rstrip("\n").split("|") for l in open("board_full.psv", encoding="utf-8")][1:]
fig, ax = plt.subplots(figsize=(22 * (x1 - x0) / max(x1 - x0, y1 - y0) + 2, 22 * (y1 - y0) / max(x1 - x0, y1 - y0) + 1))
col = {"Top Layer": "#c0392b", "Mid Layer 2": "#27ae60", "Bottom Layer": "#2471a3", "Mid Layer 4": "#8e44ad"}
for r in rows:
    k, layer = r[0], r[1]
    if k == "poly" and layer in ("Top Layer", "Bottom Layer", "Mid Layer 2"):
        pts = [tuple(map(float, p.split(","))) for p in r[-1].split(";") if p]
        xs, ys = zip(*(pts + pts[:1])); ax.fill(xs, ys, color=col[layer], alpha=0.12, lw=0.5)
        ax.text(sum(xs) / len(xs), sum(ys) / len(ys), r[4], fontsize=5, color=col[layer], alpha=0.7)
    elif k == "track" and layer in col:
        g = LineString([(float(r[5]), float(r[6])), (float(r[7]), float(r[8]))]).buffer(float(r[9]) / 2, 4)
        xs, ys = g.exterior.xy; ax.fill(xs, ys, color=col[layer], alpha=0.6, lw=0)
    elif k == "pad" and layer in ("Top Layer", "Multi Layer", "Bottom Layer"):
        x, y, w, h = float(r[5]), float(r[6]), float(r[9]), float(r[10])
        g = rotate(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), float(r[11]), origin=(x, y))
        xs, ys = g.exterior.xy; ax.fill(xs, ys, color="#888" if layer != "Bottom Layer" else "#5dade2", alpha=0.8, lw=0)
    elif k == "via":
        ax.plot(float(r[5]), float(r[6]), "o", ms=2, color="k")
    elif k == "comp":
        ax.text(float(r[5]), float(r[6]), r[3], fontsize=6, ha="center", va="center", color="#000",
                bbox=dict(boxstyle="round,pad=0.05", fc="yellow", alpha=0.5, lw=0))
c = plt.Circle((0, 0), 37, fill=False, lw=1); ax.add_patch(c)
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.grid(True, lw=0.2)
fig.savefig(out, dpi=110, bbox_inches="tight"); print(out)
