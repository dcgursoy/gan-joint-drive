"""Board map with the open nets' pads joined by rat lines (pads of each open piece, nearest pieces)."""
import json, sys, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import box, LineString, Polygon
from shapely.affinity import rotate
nets = sys.argv[2].split(",") if len(sys.argv) > 2 else None
out = sys.argv[1]
rows = [l.rstrip("\n").split("|") for l in open("board_full.psv", encoding="utf-8")][1:]
op = json.load(open("open_nets.json"))
pads = {f"{r[3]}-{r[4]}": (float(r[5]), float(r[6])) for r in rows if r[0] == "pad"}
fig, ax = plt.subplots(figsize=(20, 20))
col = {"Top Layer": "#e6b0aa", "Mid Layer 2": "#a9dfbf", "Bottom Layer": "#aed6f1", "Mid Layer 4": "#d7bde2"}
for r in rows:
    k, layer = r[0], r[1]
    if k == "poly" and layer in ("Top Layer", "Bottom Layer", "Mid Layer 2", "Mid Layer 4") and not (layer == "Mid Layer 4" and r[2] == "+3V3"):
        pts = [tuple(map(float, p.split(","))) for p in r[-1].split(";") if p]
        xs, ys = zip(*(pts + pts[:1])); ax.fill(xs, ys, color=col[layer], alpha=0.35, lw=0.3)
    elif k == "track" and layer == "Mid Layer 2":
        ax.plot([float(r[5]), float(r[7])], [float(r[6]), float(r[8])], color="#27ae60", lw=1.2, alpha=0.7)
    elif k == "pad" and layer in ("Top Layer", "Multi Layer", "Bottom Layer"):
        x, y, w, h = float(r[5]), float(r[6]), float(r[9]), float(r[10])
        g = rotate(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), float(r[11]), origin=(x, y))
        xs, ys = g.exterior.xy; ax.fill(xs, ys, color="#999", alpha=0.7, lw=0)
    elif k == "comp":
        ax.text(float(r[5]), float(r[6]), r[3], fontsize=6, ha="center", va="center", color="#000", clip_on=True)
cmap = plt.get_cmap("tab20")
for k, (net, ps) in enumerate(sorted(op.items())):
    if nets and net not in nets:
        continue
    pts = [[pads[p] for p in piece if p in pads] for piece in ps]
    done = [pts[0][0]]
    for piece in pts[1:]:
        q = min(((a, b) for a in done for b in piece), key=lambda ab: math.dist(*ab))
        ax.plot([q[0][0], q[1][0]], [q[0][1], q[1][1]], color=cmap(k % 20), lw=1.3)
        done += piece
    ax.text(pts[0][0][0], pts[0][0][1] + 0.3, net, fontsize=6, color=cmap(k % 20), clip_on=True)
ax.add_patch(plt.Circle((0, 0), 37, fill=False)); ax.set_xlim(-37, 37); ax.set_ylim(-37, 37); ax.set_aspect("equal"); ax.grid(True, lw=0.2)
fig.savefig(out, dpi=100, bbox_inches="tight"); print(out)
