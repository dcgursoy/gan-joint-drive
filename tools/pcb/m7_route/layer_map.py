"""One layer's obstacles over an area: that layer's tracks, pours (filled), pads on it, all vias; plus the rat lines
of chosen nets. usage: python layer_map.py LAYER x0 y0 x1 y1 out.png [nets,comma,separated]"""
import sys, json, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import LineString, Point, box
from shapely.affinity import rotate
Lname, x0, y0, x1, y1, out = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6]
import os; SC = float(os.environ.get("SC", "0.42"))
nets = sys.argv[7].split(",") if len(sys.argv) > 7 else []
LAY = {"L1": "Top Layer", "L3": "Mid Layer 2", "L5": "Mid Layer 4", "L6": "Bottom Layer"}[Lname]
rows = [l.rstrip("\n").split("|") for l in open(os.environ.get("DUMP", "board_full.psv"), encoding="utf-8")][1:]
fig, ax = plt.subplots(figsize=((x1 - x0) * SC + 2, (y1 - y0) * SC + 1))
for r in rows:
    k, L = r[0], r[1]
    if k == "poly" and L == LAY:
        pts = [tuple(map(float, p.split(","))) for p in r[-1].split(";") if p]
        xs, ys = zip(*(pts + pts[:1])); ax.fill(xs, ys, color="#e74c3c" if r[2] in ("VBUS", "VBUS_FILT", "VIN_RAW", "VBUS_IN", "SRC_PROT") or r[2].startswith(("PH_", "SW_")) else "#95a5a6", alpha=0.35, lw=0.5)
        ax.text(sum(xs) / len(xs), sum(ys) / len(ys), r[2][:10], fontsize=6, clip_on=True)
    elif k == "region" and r[4] == "1" and L == LAY:
        pts = [tuple(map(float, p.split(","))) for p in r[-1].split(";") if p]
        xs, ys = zip(*(pts + pts[:1])); ax.fill(xs, ys, color="orange", alpha=0.25, lw=0)
    elif k == "track" and L == LAY:
        g = LineString([(float(r[5]), float(r[6])), (float(r[7]), float(r[8]))])
        xs, ys = g.buffer(float(r[9]) / 2, 4).exterior.xy; ax.fill(xs, ys, color="#2c3e50", alpha=0.7, lw=0)
        if g.length > 2: ax.text(*g.interpolate(0.5, normalized=True).coords[0], r[2][:8], fontsize=5, color="blue", clip_on=True)
    elif k == "pad" and (L == LAY or L == "Multi Layer"):
        x, y, w, h = float(r[5]), float(r[6]), float(r[9]), float(r[10])
        g = rotate(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), float(r[11]), origin=(x, y))
        xs, ys = g.exterior.xy; ax.fill(xs, ys, color="#7f8c8d", alpha=0.8, lw=0)
        if (x0 <= x <= x1 and y0 <= y <= y1 and (x1 - x0) < 30): ax.text(x, y, f"{r[3]}-{r[4]}\n{r[2][:7]}", fontsize=4.5, ha="center", va="center")
    elif k == "via":
        ax.plot(float(r[5]), float(r[6]), "o", ms=2.2, color="k")
    elif k == "comp" and LAY == "Top Layer":
        ax.text(float(r[5]), float(r[6]), r[3], fontsize=5, color="purple", clip_on=True)
pads = {f"{r[3]}-{r[4]}": (float(r[5]), float(r[6])) for r in rows if r[0] == "pad"}
op = json.load(open("open_nets.json"))
cm = plt.get_cmap("tab10")
for i, n in enumerate(nets):
    pts = [[pads[p] for p in piece] for piece in op.get(n, [])]
    if not pts: continue
    done = [pts[0][0]]
    for piece in pts[1:]:
        q = min(((a, b) for a in done for b in piece), key=lambda ab: math.dist(*ab))
        ax.plot([q[0][0], q[1][0]], [q[0][1], q[1][1]], color=cm(i % 10), lw=1.5); done += piece
    ax.text(pts[0][0][0], pts[0][0][1], n, fontsize=7, color=cm(i % 10), clip_on=True)
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.grid(True, lw=0.3)
ax.set_title(Lname); fig.savefig(out, dpi=80, bbox_inches="tight"); print(out)
