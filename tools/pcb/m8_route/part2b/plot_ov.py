import csv, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import LineString, Point, box
dump, x0, y0, x1, y1, out = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6]
hide = set(sys.argv[7].split(",")) if len(sys.argv) > 7 else set()
rows = [r for r in csv.DictReader(open(dump, encoding="utf-8"), delimiter="|")]
col = {"Top Layer": "#d62728", "Mid Layer 2": "#2ca02c", "Bottom Layer": "#1f77b4"}
fig, ax = plt.subplots(figsize=(13, 13 * (y1 - y0) / (x1 - x0)))
B = box(x0 - 1, y0 - 1, x1 + 1, y1 + 1)
for r in rows:
    k, L, n = r["kind"], r["layer"], r["net"]
    if n in hide: continue
    if k == "track" and L in col:
        g = LineString([(float(r["x1"]), float(r["y1"])), (float(r["x2"]), float(r["y2"]))]).buffer(float(r["w"]) / 2)
        if g.intersects(B):
            xs, ys = g.exterior.xy; ax.fill(xs, ys, color=col[L], alpha=0.45, lw=0)
            if L != "Top Layer" or True:
                c = g.centroid
    elif k == "via":
        g = Point(float(r["x1"]), float(r["y1"])).buffer(float(r["w"]) / 2)
        if g.intersects(B):
            xs, ys = g.exterior.xy; ax.fill(xs, ys, color="k", alpha=0.55, lw=0)
            ax.text(float(r["x1"]), float(r["y1"]), n[:7], fontsize=5, ha="center", color="w")
    elif k == "pad" and L in ("Top Layer", "Multi Layer"):
        x, y, w, h, rot = float(r["x1"]), float(r["y1"]), float(r["w"] or 0), float(r["h"] or 0), float(r["rot"] or 0)
        if abs(rot - 90) < 1 or abs(rot - 270) < 1: w, h = h, w
        g = box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        if g.intersects(B):
            xs, ys = g.exterior.xy; ax.fill(xs, ys, color="#ff9896", alpha=0.6, lw=0)
            ax.text(x, y, f"{r['owner']}-{r['name']}\n{n[:9]}", fontsize=5, ha="center", va="center")
for r in rows:
    if r["kind"] == "track" and r["layer"] in col and r["net"] not in hide:
        a = LineString([(float(r["x1"]), float(r["y1"])), (float(r["x2"]), float(r["y2"]))])
        if a.intersects(B) and a.length > 1.2:
            c = a.interpolate(0.5, normalized=True); ax.text(c.x, c.y, r["net"][:8], fontsize=5, color=col[r["layer"]])
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.grid(alpha=0.3)
ax.set_title("L1 red, L3 green, L6 blue")
plt.savefig(out, dpi=110, bbox_inches="tight"); print("ok", out)
