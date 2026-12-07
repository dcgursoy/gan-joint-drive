"""M6 PHY strip design (D-043), mm from the board origin. Checks every planned object against the
board dump with the board's clearance rules, plots it, and writes strip_copper.pas (one script that places it). Run: uv run --with shapely --with matplotlib python strip_design.py [plot]"""
import sys
from strip_plan import objs, part, via, trk, check, N_FIXED, PLAN

R0402 = [("1", "", -0.5, 0.0, 0.5, 0.6), ("2", "", 0.5, 0.0, 0.5, 0.6)]
def r0402(ref, x, y, rot, n1, n2):
    part(ref, x, y, rot, [("1", n1, -0.5, 0, 0.5, 0.6), ("2", n2, 0.5, 0, 0.5, 0.6)])

PW, L3W = 0.15, 0.1445
Y0 = 17.95                      # U401 top-row pad centres
# ---- parts moved into the band
r0402("R401", 0.25, 20.3, 180, "GND", "RBIAS")       # pin2 RBIAS at (-0.25,20.3), pin1 GND at (0.75,20.3)
r0402("R409", -0.1, 6.525, 0, "GND", "LINK0")
r0402("R410", -2.45, 6.525, 0, "GND", "LINK1")
# ---- PHY-side vias
for net, x, y in [("TXNB", -3.25, 19.15), ("TXPB", -2.75, 18.75), ("RXNB", -2.25, 19.15), ("RXPB", -1.75, 18.75),
                  ("RXPA", 0.75, 18.75), ("RXNA", 1.25, 19.15), ("TXNA", 2.25, 19.15)]:
    via(net, x, y)
    trk(net, "L1", [(x, Y0), (x, y)], PW)
# ---- TX-A: P on L1, N hops under it on L3
trk("TXPA", "L1", [(1.75, Y0), (1.75, 19.75), (4.48, 19.75), (4.48, 20.02)], PW)
trk("TXNA", "L3", [(2.25, 19.15), (2.0, 19.4), (2.0, 20.35)], L3W)
via("TXNA", 2.0, 20.35)
trk("TXNA", "L1", [(2.0, 20.35), (2.25, 20.1), (3.5, 20.1), (3.92, 20.52), (4.43, 20.67)], PW)
# ---- RX-A on L3 east to T402
trk("RXPA", "L3", [(0.75, 18.75), (0.75, 17.95), (11.4, 17.95), (11.4, 19.4)], L3W)
trk("RXNA", "L3", [(1.25, 19.15), (1.25, 18.3), (10.55, 18.3), (10.55, 19.4)], L3W)
via("RXNA", 10.55, 19.4); via("RXPA", 11.4, 19.4)
trk("RXNA", "L1", [(10.55, 19.4), (10.55, 20.25), (10.85, 20.55), (10.95, 20.6)], PW)
trk("RXPA", "L1", [(11.4, 19.4), (11.28, 19.6), (11.28, 20.02)], PW)
# ---- TX-B on L3 west to T403
trk("TXPB", "L3", [(-2.75, 18.75), (-2.9, 18.6), (-9.2, 18.6), (-9.2, 19.4)], L3W)
trk("TXNB", "L3", [(-3.25, 19.15), (-3.45, 18.95), (-7.9, 18.95), (-7.9, 19.4)], L3W)
via("TXNB", -7.9, 19.4); via("TXPB", -9.2, 19.4)
trk("TXNB", "L1", [(-7.9, 19.4), (-7.8, 19.5), (-7.8, 20.67), (-8.58, 20.67)], PW)
trk("TXPB", "L1", [(-9.2, 19.4), (-8.9, 19.7), (-8.9, 20.02), (-8.52, 20.02)], PW)
# ---- RX-B on L3 west to T404
trk("RXPB", "L3", [(-1.75, 18.75), (-1.75, 17.85), (-16.0, 17.85), (-16.0, 19.4)], L3W)
trk("RXNB", "L3", [(-2.25, 19.15), (-2.25, 18.2), (-14.6, 18.2), (-14.6, 19.4)], L3W)
via("RXNB", -14.6, 19.4); via("RXPB", -16.0, 19.4)
trk("RXNB", "L1", [(-14.6, 19.4), (-14.6, 20.67), (-15.38, 20.67)], PW)
trk("RXPB", "L1", [(-16.0, 19.4), (-15.7, 19.7), (-15.7, 20.02), (-15.32, 20.02)], PW)
# ---- supplies and straps in the strip
trk("VDD33TXRX2", "L1", [(-3.75, Y0), (-3.75, 18.3), (-3.9, 18.45), (-3.9, 20.0), (-4.04, 20.14), (-4.48, 20.14)], 0.25)
via("VDD33TXRX2", -3.9, 19.4)
trk("VDD12TX", "L1", [(-1.25, Y0), (-1.25, 19.2), (-1.0, 19.45)], 0.2); via("VDD12TX", -1.0, 19.45)
trk("VDD33BIAS", "L1", [(-0.75, Y0), (-0.75, 18.85)], 0.2); via("VDD33BIAS", -0.75, 18.85)
trk("RBIAS", "L1", [(-0.25, Y0), (-0.25, 20.3)], 0.25)
trk("VDD12TX", "L1", [(0.25, Y0), (0.25, 19.55)], 0.2); via("VDD12TX", 0.25, 19.55)
trk("GND", "L1", [(0.75, 20.3), (0.75, 21.3)], 0.25)
trk("VDD33TXRX1", "L1", [(2.75, Y0), (2.75, 18.75)], 0.25); via("VDD33TXRX1", 2.75, 18.75)
trk("ECAT_CS_N", "L1", [(3.25, Y0), (3.25, 19.25), (5.0, 19.25)], 0.15); via("ECAT_CS_N", 5.0, 19.4)
trk("LAN_GP3", "L1", [(3.75, Y0), (3.75, 18.75), (5.1, 18.75)], 0.15); via("LAN_GP3", 5.1, 18.75)

via("GND", -0.6, 21.6, 0.55); via("GND", 0.6, 21.6, 0.55)      # R460-1 (chassis bridge GND side)

bad = check()
for b in sorted(bad):
    print(b)
print(len(bad), "violations")
if "plot" in sys.argv:
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from shapely.geometry import box
    x0, y0, x1, y1 = [float(v) for v in sys.argv[2:6]] if len(sys.argv) > 5 else (-17, 16.5, 13, 21.5)
    fig, ax = plt.subplots(figsize=(18, 18 * (y1 - y0) / (x1 - x0) + 1))
    col = {"L1": "tab:red", "L3": "tab:blue", "L6": "tab:green"}
    for i, o in enumerate(objs):
        g = o[4]
        if not g.intersects(box(x0, y0, x1, y1)):
            continue
        if o[0] == "pad":
            c, a = ("gray", 0.5) if i < N_FIXED else ("orange", 0.7)
        elif o[0] == "via":
            c, a = ("black", 0.5) if i < N_FIXED else ("purple", 0.8)
        else:
            c, a = (col[list(o[1])[0]], 0.25 if i < N_FIXED else 0.6)
        xs, ys = g.exterior.xy
        ax.fill(xs, ys, color=c, alpha=a, lw=0)
        if o[0] == "pad" and o[2]:
            ax.text(g.centroid.x, g.centroid.y, o[5].replace('*', '') + "\n" + o[2], fontsize=4, ha="center", va="center")
    for z in [box(-17.6, 19.8, -2.6, 25), box(2.6, 19.8, 17.6, 25)]:
        xs, ys = z.exterior.xy
        ax.plot(xs, ys, "r--", lw=1)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.grid(True, lw=0.2)
    ax.set_title("strip plan: red L1, blue L3, purple new vias, orange moved-part pads, gray fixed pads")
    fig.savefig(str(__import__("pathlib").Path(__file__).with_name("strip_plan.png")), dpi=110, bbox_inches="tight")

if "gen" in sys.argv:
    from gen_pas import generate
    print("script:", generate(PLAN, "strip_copper.pas"))
