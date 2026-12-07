import csv, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import box
from shapely.affinity import rotate
rows = [r for r in csv.DictReader(open("lan_area.csv", encoding="utf-8"))]
fig, axs = plt.subplots(1, 2, figsize=(22, 9))
for ax, (x0, x1) in zip(axs, ((-18, -2), (2, 18))):
    for r in rows:
        if r["kind"] == "pad" and r["layer"] in ("Top Layer", "Multi Layer"):
            x, y = float(r["x1"]), float(r["y1"])
            if not (x0 <= x <= x1 and 19.0 <= y <= 32):
                continue
            g = rotate(box(x - float(r["w"]) / 2, y - float(r["h"]) / 2, x + float(r["w"]) / 2, y + float(r["h"]) / 2), float(r["rot"]), origin=(x, y))
            xs, ys = g.exterior.xy
            iso = r["net"].startswith(("ECAT_", "TXA_", "RXA_", "TXB_", "RXB_", "BS_"))
            ax.fill(xs, ys, color="tab:orange" if iso else "tab:blue", alpha=0.5)
            ax.text(x, y, f"{r['owner']}-{r['name']}\n{r['net']}", fontsize=6, ha="center", va="center")
    ax.axhline(19.8, color="red", lw=0.8)
    ax.set_xlim(x0, x1); ax.set_ylim(19.0, 32); ax.set_aspect("equal"); ax.grid(True, lw=0.2)
fig.savefig("cable_side.png", dpi=85, bbox_inches="tight")
print("ok")
