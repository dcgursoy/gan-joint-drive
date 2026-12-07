"""M6 (10/n): the cable side of both ports, on L1, with the Bob-Smith crossings on L6 (Q-025 (a), D-045).

Pairs (0.15 mm, 0.2 mm gap where they run together): transformer pins 6/7 -> choke's west pins (P on 4, N on 1);
choke's east pins -> connector. Every pair leaves its transformer eastward and wraps round the choke's south and
west side, so N (pin 7, the choke's far pin 1) is the outer track. Out pairs: the choke's lower pin (+) passes east
of the upper pin and is the outer track to the connector's farther pin.
Centre taps: pads 3+4 (one land, footprint fixed in D-045) -> 75 ohm -> BS node -> C426/C428 pad 2. Copper on a
CT pad starts on pad 4 (y >= 22.95): pad 3 is within 2 mm of the chip-side pair's copper on pad 2.
Crossings on L6: port A TXA_CT2 (under the TX pair) and BS_A (under TX out); port B RXB_CT2 (under the RX pair
and RX out) and BS_B (under the TX pair and TX out). Each via sits in a square opening of the L2-L6 keep-out and
each L6 link in a channel of the L6 keep-out.
TX-A's and RX-B's CP carry a 0.3 mm bump under the choke (skew 0.57 -> 0.03 mm pad centre to pad centre) and leave pin 6 by a chamfer, so their corner keeps 2 mm from the next transformer's chip-side pad 2.
Also: the pin-5 (chip-side CT) links restart at their pad's lower edge (2 mm from the CP tracks leaving pin 6);
TXPA's pull-up stub moves east (2 mm from RX-A's CP at x 16.05), TXNA's bump deepens to match (+0.566 mm)."""
L1 = "L1"
W = 0.15        # pair tracks
WB = 0.3        # Bob-Smith links (WB2 where a 0.3 track has no room)
WB2 = 0.2
VB = 0.45       # Bob-Smith vias (filled; in-pad at the resistors and caps)
H_VIA, H_CH = 0.45, 0.35   # opening half-size round a via, channel half-width
R0805 = lambda n1, n2: [("1", n1, -0.85, 0.0, 0.9, 0.8), ("2", n2, 0.85, 0.0, 0.9, 0.8)]

TA_L6 = [(4.45, 23.45), (9.95, 23.45), (10.75, 24.25)]                       # TXA_CT2
BA_L6 = [(9.05, 25.7), (8.3, 26.45), (4.0, 26.45)]                           # BS_A
RB_L6 = [(-14.45, 26.15), (-9.78, 26.15), (-9.43, 25.8)]                     # RXB_CT2
BB_L6 = [(-11.13, 24.35), (-6.5, 24.35), (-4.4, 26.45), (-4.0, 26.45)]       # BS_B

TASKS = [
    # ---- port B Bob-Smith resistors: 0.1 mm north (RX-B's CP passes under R444), 0.02 mm east (RX out's + track)
    ("move", "R444", -10.28, 24.35, 0, R0805("BS_B", "TXB_CT2")),
    ("move", "R445", -10.28, 25.8, 0, R0805("BS_B", "RXB_CT2")),
    # ---- pin-5 links restart at the pad's lower edge
    ("delete", "VDD33TXRX1", "L1", (8.39, 19.24, 8.71, 20.31)),
    ("trk", "VDD33TXRX1", L1, [(8.55, 19.4), (8.55, 19.92)], 0.3),
    ("delete", "VDD33TXRX1", "L1", (15.14, 18.54, 15.46, 20.31)),
    ("trk", "VDD33TXRX1", L1, [(15.3, 18.7), (15.3, 19.92)], 0.3),
    ("delete", "VDD33TXRX2", "L1", (-4.65, 18.32, -3.76, 20.3)),
    ("trk", "VDD33TXRX2", L1, [(-4.25, 19.92), (-3.9, 19.57), (-3.9, 18.45)], 0.25),
    ("delete", "VDD33TXRX2", "L1", (-13.11, 19.24, -11.14, 20.31)),
    ("trk", "VDD33TXRX2", L1, [(-11.45, 19.92), (-12.43, 19.92), (-12.95, 19.4)], 0.3),
    # ---- TXPA stub east by 0.4 (L6 diagonal) / 0.35 (L1 run); TXNA's bump 0.649 deep (was 0.366)
    ("delete", "TXPA", "L6", (16.0, 17.85, 18.15, 22.1)),
    ("delvia", "TXPA", 18.05, 22.0),
    ("delete", "TXPA", "L1", (17.6, 21.9, 18.15, 27.15)),
    ("trk", "TXPA", "L6", [(16.1, 17.95), (16.5, 17.95), (18.45, 19.9), (18.45, 22.0)], W),
    ("via", "TXPA", 18.45, 22.0, 0.45),
    ("trk", "TXPA", L1, [(18.45, 22.0), (18.25, 22.2), (18.25, 26.55), (17.75, 27.05)], W),
    ("delete", "TXNA", "L1", (18.8, 22.9, 19.33, 23.6)),
    ("trk", "TXNA", L1, [(19.25, 23.0), (18.601, 23.0), (18.601, 23.5), (19.25, 23.5)], W),

    # ================= port A =================
    ("trk", "TXA_CN", L1, [(8.95, 22.95), (8.95, 23.2), (5.2, 23.2), (5.2, 25.512), (5.65, 25.512)], W),
    ("trk", "TXA_CP", L1, [(8.9, 22.2), (9.05, 22.2), (9.3, 22.45), (9.3, 23.55), (7.1, 23.55), (7.1, 23.85), (6.5, 23.85), (6.5, 23.55), (5.55, 23.55), (5.55, 24.5)], W),
    ("trk", "ECAT_IN_TX-", L1, [(7.98, 25.6), (7.98, 25.95), (6.75, 25.95), (6.75, 26.55), (7.98, 26.55), (7.98, 27.0)], W),
    ("trk", "ECAT_IN_TX+", L1, [(7.9, 24.587), (8.33, 24.587), (8.33, 26.5), (9.375, 26.5), (9.375, 27.0)], W),
    ("trk", "RXA_CN", L1, [(15.7, 22.95), (15.7, 23.35), (11.86, 23.35), (11.86, 25.512), (12.3, 25.512)], W),
    ("trk", "RXA_CP", L1, [(15.6, 22.165), (16.05, 22.165), (16.05, 23.7), (12.21, 23.7), (12.21, 24.5)], W),
    ("trk", "ECAT_IN_RX-", L1, [(14.65, 25.35), (14.65, 26.35), (10.625, 26.35), (10.625, 27.0)], W),
    ("trk", "ECAT_IN_RX+", L1, [(14.6, 24.587), (15.0, 24.587), (15.0, 26.7), (11.875, 26.7), (11.875, 27.0)], W),
    # Bob-Smith A
    ("trk", "RXA_CT2", L1, [(11.3, 22.95), (11.47, 23.12), (11.47, 25.5), (11.27, 25.7), (10.95, 25.7)], WB2),
    ("trk", "TXA_CT2", L1, [(4.45, 22.95), (4.45, 23.45)], WB),
    ("via", "TXA_CT2", 4.45, 23.45, VB), ("via", "TXA_CT2", 10.75, 24.25, VB),
    ("trk", "TXA_CT2", "L6", TA_L6, WB),
    ("trk", "BS_A", L1, [(9.05, 24.25), (9.05, 25.7)], WB),
    ("via", "BS_A", 9.05, 25.7, VB), ("via", "BS_A", 4.0, 26.45, VB),
    ("trk", "BS_A", "L6", BA_L6, WB),

    # ================= port B =================
    ("trk", "TXB_CN", L1, [(-4.1, 22.95), (-3.8, 22.95), (-3.8, 23.35), (-8.35, 23.35), (-8.35, 25.512), (-7.9, 25.512)], W),
    ("trk", "TXB_CP", L1, [(-4.1, 22.165), (-3.45, 22.165), (-3.45, 23.7), (-8.0, 23.7), (-8.0, 24.5)], W),
    ("trk", "ECAT_OUT_TX+", L1, [(-5.95, 24.587), (-5.2, 24.587), (-5.2, 26.8), (-8.125, 26.8), (-8.125, 27.0)], W),
    ("trk", "ECAT_OUT_TX-", L1, [(-5.55, 25.6), (-5.55, 26.45), (-6.3, 26.45), (-6.3, 26.0), (-7.0, 26.0), (-7.0, 26.45),
                                 (-9.375, 26.45), (-9.375, 27.0)], W),
    ("trk", "RXB_CN", L1, [(-10.91, 22.95), (-10.91, 23.35), (-14.98, 23.35), (-14.98, 25.512), (-14.55, 25.512)], W),
    ("trk", "RXB_CP", L1, [(-11.0, 22.2), (-10.85, 22.2), (-10.56, 22.49), (-10.56, 23.7), (-13.2, 23.7), (-13.2, 24.0), (-13.8, 24.0), (-13.8, 23.7), (-14.63, 23.7), (-14.63, 24.5)], W),
    ("trk", "ECAT_OUT_RX+", L1, [(-12.3, 24.587), (-11.83, 24.587), (-11.83, 26.5), (-10.625, 26.5), (-10.625, 27.0)], W),
    ("trk", "ECAT_OUT_RX-", L1, [(-12.18, 25.6), (-12.18, 25.95), (-13.52, 25.95), (-13.52, 26.55), (-12.18, 26.55),
                                 (-12.18, 27.0)], W),
    # Bob-Smith B
    ("trk", "TXB_CT2", L1, [(-8.75, 22.95), (-8.75, 23.55), (-9.25, 24.05)], WB),
    ("trk", "RXB_CT2", L1, [(-15.34, 22.95), (-15.34, 25.9), (-15.09, 26.15), (-14.45, 26.15)], WB2),
    ("via", "RXB_CT2", -14.45, 26.15, VB), ("via", "RXB_CT2", -9.43, 25.8, VB),
    ("trk", "RXB_CT2", "L6", RB_L6, WB),
    ("trk", "BS_B", L1, [(-11.13, 24.35), (-11.13, 25.8)], WB),
    ("via", "BS_B", -11.13, 24.35, VB), ("via", "BS_B", -4.0, 26.45, VB),
    ("trk", "BS_B", "L6", BB_L6, WB),

    # ---- keep-out openings (D-045): squares round the eight vias, channels along the four L6 links
    *[("open_via", x, y, H_VIA) for x, y in [TA_L6[0], TA_L6[-1], BA_L6[0], BA_L6[-1], RB_L6[0], RB_L6[-1], BB_L6[0], BB_L6[-1]]],
    *[("open_l6", p, H_CH) for p in (TA_L6, BA_L6, RB_L6, BB_L6)],
]
