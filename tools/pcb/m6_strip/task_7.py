"""M6 (7/n): VDD33TXRX1/2 mini-planes on L5 (carved out of P3V3_L5), their caps, the CT pads, the pull-ups' pads 2.
RC614955: each PHY supply goes from +3V3 through its bead into a mini-plane; caps short to the plane.

Port A: U401 pin 51's via (2.75, 18.75, from 2/n) is boxed in on L1 (TXNA/ECAT_CS_N/TXPA escapes), L3 (lanes) and
L6 (TXNA stub, VDD12TX lane): only L5 reaches it. FB401's +3V3 input via sat in the one pocket between pin 51 and the
rest of the net, so FB401 turns 180 deg: its output pad faces pin 51, the pocket via becomes VDD33TXRX1, and the +3V3
input via moves east of the bead, fed by a P3V3 finger; the plane bridges north of that via."""
from shapely.geometry import box, Polygon
from shapely.ops import unary_union

N1, N2 = "VDD33TXRX1", "VDD33TXRX2"
NOTCH_A = box(8.9, 16.0, 10.0, 19.15)                 # P3V3 finger to FB401's input via (finger = notch less 0.3)
PLANE_A = unary_union([box(2.3, 17.4, 24.3, 19.6),    # band below the cable-side void (L5 keeps 0.2 from y 19.8)
                       box(6.2, 14.6, 6.9, 17.4),     # tab down to C418 (pin 51's cap)
                       box(17.9, 19.6, 19.6, 30.3)]   # corridor between zone A and J301 to R420/R421
                      ).difference(NOTCH_A)
PLANE_B = unary_union([box(-19.7, 17.95, -3.4, 19.6),     # band from pin 64's via west
                       box(-13.45, 16.85, -11.95, 17.95),  # tab south of the port-B L3 lanes for FB402/C427/C403
                       box(-19.7, 19.6, -17.75, 27.8)])    # corridor west of zone B to R440-R443
P3V3_OLD = Polygon([(-6.5, -1.25), (9.65, -1.25), (9.65, -5.2), (24.5, -5.2), (24.5, 19.5), (-17.4, 19.5), (-17.4, 15.25), (-6.5, 15.25)])
P3V3_NEW = P3V3_OLD.difference(unary_union([PLANE_A, PLANE_B]).buffer(0.3, join_style=2)).simplify(0.001)
FINGER = box(9.25, 17.2, 9.65, 18.85)
for g in (PLANE_A, PLANE_B, P3V3_NEW):
    assert g.geom_type == "Polygon" and not g.interiors, g.geom_type

FB_PADS = [("1", "+3V3", -0.675, 0.0, 0.65, 0.7), ("2", N1, 0.675, 0.0, 0.65, 0.7)]
TASKS = [
    # ---- port A ----
    ("move", "FB401", 8.5, 18.45, 180, FB_PADS),
    ("renet", "+3V3", N1, (7.55, 18.2, 8.15, 19.1)),  # 6/n's stub + pocket via now hang off the bead's output
    ("via_in", "+3V3", "FB401-1", 0.45, FINGER),
    # T402-5 (RX-A centre tap) was fenced in by the TXPA pull-up stub (3/n) along y 19.65 under its pad: the stub
    # now drops to L6 at (12.75, 17.75), passes south and east of TXNA's L6 run and via, and comes back up
    # north-west of TXNA's L1 diagonal at (18.0, 22.0). +0.79 mm on TXPA; TXNA gets a 0.29 mm bump to match.
    ("delete", "TXPA", "L1", (12.2, 17.2, 18.0, 27.0)),
    ("trk", "TXPA", "L1", [(12.3, 17.3), (12.75, 17.75)], 0.15),
    ("via", "TXPA", 12.75, 17.75, 0.45),
    ("trk", "TXPA", "L6", [(12.75, 17.75), (12.95, 17.95), (15.9, 17.95), (18.0, 20.05), (18.0, 22.0)], 0.15),
    ("via", "TXPA", 18.0, 22.0, 0.45),
    ("trk", "TXPA", "L1", [(18.0, 22.0), (17.9, 22.1), (17.9, 26.9)], 0.15),
    ("delete", "TXNA", "L1", (19.1, 21.9, 19.4, 26.1)),
    ("trk", "TXNA", "L1", [(19.25, 22.05), (19.25, 23.0), (18.96, 23.0), (18.96, 23.5), (19.25, 23.5), (19.25, 26.0)], 0.15),
    ("via_in", N1, "C402-2", 0.45, PLANE_A),
    ("via_in", N1, "C425-2", 0.45, PLANE_A),
    ("via_in", N1, "T401-5", 0.45, PLANE_A),
    ("connect", N1, ["T402-5", "C425-2"], ["L1"], 0.3),
    ("via_in", N1, "C418-2", 0.45, PLANE_A),
    ("via_in", N1, "R422-2", 0.45, PLANE_A),
    ("via_in", N1, "R423-2", 0.45, PLANE_A),
    ("via_in", N1, "R420-2", 0.45, PLANE_A),
    ("via_in", N1, "R421-2", 0.45, PLANE_A),
    ("via_pad", "GND", "C402-1", 0.55), ("via_pad", "GND", "C425-1", 0.55), ("via_pad", "GND", "C418-1", 0.55),
    # ---- port B ----
    ("connect", N2, ["FB402-2", "C427-2"], ["L1"], 0.3),
    ("connect", N2, ["C419-2", "C427-2"], ["L1"], 0.3),
    ("via_in", N2, "FB402-2", 0.45, PLANE_B),         # the bead's output straight into the plane's tab
    ("via_in", N2, "C403-2", 0.45, PLANE_B),
    # C427-1 and C419-1 (GND) sit in the via shadow of the port-B L3 lanes (no via at y 17.35-18.65) and are boxed
    # in on L1 (TXPB stub, the C422 +3V3 trace, the bead/cap links): left open here, the two caps get re-placed next
    ("via_in", N2, "T404-5", 0.45, PLANE_B),
    ("via_in", N2, "R440-2", 0.45, PLANE_B),
    ("via_in", N2, "R441-2", 0.45, PLANE_B),
    ("via_in", N2, "R442-2", 0.45, PLANE_B),
    ("via_in", N2, "R443-2", 0.45, PLANE_B),
    ("via_pad", "GND", "C403-1", 0.55),
    # ---- the pours: outlines for place_polygon_pour (Altium pours clear round other nets: no obstacle here) ----
    ("region", N1, "L5", list(PLANE_A.exterior.coords)[:-1]),
    ("region", N2, "L5", list(PLANE_B.exterior.coords)[:-1]),
    ("region", "+3V3", "L5", list(P3V3_NEW.exterior.coords)[:-1]),
]
