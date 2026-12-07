"""Plot the lan_plan model on L1/L3/L5/L6 for a box: python plot4.py x0 y0 x1 y1 out.png [extra.json]
extra.json: {"polys": [[name, layer, [[x,y],...]], ...]} drawn as outlines (candidate pours)."""
import sys, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import box, Polygon
import lan_plan as LP

P3V3 = [(-6.5, -1.25), (9.65, -1.25), (9.65, -5.2), (24.5, -5.2), (24.5, 19.5), (-17.4, 19.5), (-17.4, 15.25), (-6.5, 15.25)]
NETC = {"+3V3": "tab:red", "GND": "black", "VDD33TXRX1": "tab:green", "VDD33TXRX2": "tab:green"}


def plot(objs, x0, y0, x1, y1, out, polys=(), base=None):
  fig, axs = plt.subplots(2, 2, figsize=(24, 24 * (y1 - y0) / (x1 - x0) + 2))
  bb = box(x0, y0, x1, y1)
  for ax, L in zip(axs.flat, ["L1", "L3", "L5", "L6"]):
      for k_o, o in enumerate(objs):
          if L not in o[1] or not o[4].intersects(bb) or o[4].geom_type != "Polygon":
              continue
          c = NETC.get(o[2], "tab:blue")
          if o[0] == "pour":
              c = "pink"
          if base is not None and k_o >= base and o[0] in ("track", "via"):
            c = "magenta" if o[0] == "via" else "darkviolet"
          xs, ys = o[4].exterior.xy
          ax.fill(xs, ys, color=c, alpha=0.25 if o[0] == "pour" else (0.55 if o[0] != "pad" else 0.35), lw=0)
          if o[0] == "pad" and L == "L1":
              ax.text(o[4].centroid.x, o[4].centroid.y, o[5].rstrip("*") + "\n" + o[2], fontsize=4, ha="center", va="center")
          if o[0] == "via" and o[2] in NETC:
              ax.text(o[4].centroid.x, o[4].centroid.y, o[2][:6], fontsize=3.5, ha="center", va="center", color="white")
      for z in LP.ZONES:
          if L != "L1":
              xs, ys = z.exterior.xy
              ax.fill(xs, ys, color="orange", alpha=0.15, lw=0)
      if L == "L5":
          xs, ys = Polygon(P3V3).exterior.xy
          ax.plot(xs, ys, color="tab:red", lw=1)
      for name, lay, pts in polys:
          if lay == L:
              xs, ys = Polygon(pts).exterior.xy
              ax.plot(xs, ys, color="tab:green", lw=1.5)
              ax.text(pts[0][0], pts[0][1], name, fontsize=7, color="darkgreen")
      ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.grid(True, lw=0.2); ax.set_title(L)
  fig.savefig(out, dpi=80, bbox_inches="tight")
  print("plotted", out)


if __name__ == "__main__":
    x0, y0, x1, y1 = [float(v) for v in sys.argv[1:5]]
    extra = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else {"polys": []}
    plot(LP.objs, x0, y0, x1, y1, sys.argv[5], extra["polys"])
