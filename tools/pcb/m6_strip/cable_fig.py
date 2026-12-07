"""Figure: the EtherCAT cable side after M6 (10/n) - L1 and L6 copper of both ports, drawn from a board dump.

Usage (project folder):  uv run --with shapely --with matplotlib tools/pcb/m6_strip/cable_fig.py <dump.csv> <out.png>
"""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.affinity import rotate
from shapely.geometry import LineString, Point, box

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import zone_keepouts as ZK  # noqa: E402  (zones and openings, the same data the keep-outs come from)

dump, out = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(dump, encoding="utf-8")))
ISO = ("ECAT_", "TXA_", "RXA_", "TXB_", "RXB_", "BS_")
C_L1, C_L6, C_PAD, C_ISO_PAD, C_ZONE = "#c0392b", "#2471a3", "#b3b3b3", "#e5c07b", "#f3e9d2"

fig, axs = plt.subplots(2, 1, figsize=(13, 9.2))
for ax, (x0, x1), title in zip(axs, ((2.0, 19.6), (-19.6, -2.0)), ("Port A (IN, J401)", "Port B (OUT, J402)")):
    y0, y1 = 18.6, 28.2
    for z in ZK.zones:
        xs, ys = z.exterior.xy
        ax.fill(xs, ys, color=C_ZONE, lw=0, zorder=0)
    for g in getattr(ZK.open_l6, "geoms", [ZK.open_l6]):
        xs, ys = g.exterior.xy
        ax.plot(xs, ys, color=C_L6, lw=0.6, ls="--", zorder=1)
    for r in rows:
        k = r["kind"]
        if k == "pad" and r["layer"] in ("Top Layer", "Multi Layer"):
            x, y = float(r["x1"]), float(r["y1"])
            if not (x0 - 1 < x < x1 + 1 and y0 - 1 < y < y1 + 1):
                continue
            g = rotate(box(x - float(r["w"]) / 2, y - float(r["h"]) / 2, x + float(r["w"]) / 2, y + float(r["h"]) / 2),
                       float(r["rot"]), origin=(x, y))
            xs, ys = g.exterior.xy
            ax.fill(xs, ys, color=C_ISO_PAD if r["net"].startswith(ISO) else C_PAD, lw=0, zorder=2)
        elif k == "track" and r["layer"] in ("Top Layer", "Bottom Layer"):
            a, b = (float(r["x1"]), float(r["y1"])), (float(r["x2"]), float(r["y2"]))
            if not any(x0 - 1 < p[0] < x1 + 1 and y0 - 1 < p[1] < y1 + 1 for p in (a, b)):
                continue
            g = LineString([a, b]).buffer(float(r["w"]) / 2, 8)
            xs, ys = g.exterior.xy
            top = r["layer"] == "Top Layer"
            ax.fill(xs, ys, color=C_L1 if top else C_L6, alpha=0.9 if top else 0.75, lw=0, zorder=4 if top else 3)
        elif k == "via":
            x, y = float(r["x1"]), float(r["y1"])
            if x0 - 1 < x < x1 + 1 and y0 - 1 < y < y1 + 1:
                xs, ys = Point(x, y).buffer(float(r["w"]) / 2, 16).exterior.xy
                ax.fill(xs, ys, color="#555555", lw=0, zorder=5)
        elif k == "comp" and r["layer"] == "Top Layer":
            x, y = float(r["x1"]), float(r["y1"])
            if x0 < x < x1 and y0 < y < y1 and r["owner"][:1] in "TLJRC":
                ax.text(x, y + (2.6 if r["owner"][0] == "T" else 0.0) - (0.1 if r["owner"][0] == "J" else 0.0),
                        r["owner"], fontsize=7, ha="center", va="center", color="#333333", zorder=6)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal")
    ax.set_title(title, fontsize=10, loc="left")
    ax.set_xlabel("x (mm)", fontsize=8); ax.set_ylabel("y (mm)", fontsize=8); ax.tick_params(labelsize=7)
handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (C_L1, C_L6, C_ISO_PAD, C_PAD, C_ZONE)]
fig.legend(handles, ["L1 copper", "L6 copper", "cable-side pad", "other pad",
                     "cable-side zone (L2-L6 voided; dashed: openings)"], loc="lower center", ncol=5, fontsize=8, frameon=False)
fig.suptitle("EtherCAT cable side: transformer -> choke -> connector pairs on L1; Bob-Smith network crossing on L6",
             fontsize=11)
fig.tight_layout(rect=(0, 0.04, 1, 0.97))
fig.savefig(out, dpi=200)
print("figure ->", out)
