"""D-067 d: courtyard rework of the threshold cluster (D-028: courtyards may not overlap).
- C214 (TH_OV filter cap) leaves the stack for the strip between U206 and C305, in-pad vias both ends.
- C213 (r180) and R213 (TH_IBUS) re-pack north-west; R215 stays.
- ENC_CS_N's L1 dog-leg to U301-44 now runs between C214 and C305 (y 4.9); C305's own GND via
  (6.2, 4.85) goes (C305-1 keeps GND through its strap to C303-1 and C303's via).
- UART_TX's test pad moves from (7.6, 4.25) to (7.95, 3.85)."""
A3 = ["L1", "L3", "L6"]
C04 = lambda n2: [("1", "GND", -0.425, 0, 0.45, 0.55), ("2", n2, 0.425, 0, 0.45, 0.55)]
R04 = lambda n2: [("1", "GND", -0.5, 0, 0.5, 0.6), ("2", n2, 0.5, 0, 0.5, 0.6)]
TASKS = [
    ("delete", "TH_IBUS", "L1", (1.4, 5.5, 3.35, 7.65)),
    ("delete", "TH_OV", "L1", (5.1, 5.45, 5.2, 6.2)),
    ("delete", "GND", "L1", (1.45, 6.25, 1.55, 6.65)),
    ("delete", "GND", "L1", (4.2, 6.05, 4.3, 6.4)),
    ("delete", "GND", "L1", (6.15, 4.8, 6.45, 5.45)),
    ("delvia", "GND", 1.5, 6.3),
    ("delvia", "GND", 2.425, 6.3),
    ("delvia", "GND", 4.25, 6.1),
    ("delvia", "GND", 6.1999, 4.8499),
    ("delete", "ENC_CS_N", "L1", (5.4, 4.2, 9.3, 5.3)),
    ("delpad", "UART_TX", 7.6, 4.25),
    ("delete", "UART_TX", "L1", (7.5, 4.2, 9.3, 4.3)),
    ("move", "C213", 1.25, 7.7, 180, C04("TH_IBUS")),
    ("move", "R213", 1.9, 6.55, 0, R04("TH_IBUS")),
    ("move", "C214", 6.75, 4.25, 0, C04("TH_OV")),
    ("trk", "UART_TX", "L1", [(7.95, 3.85), (8.35, 4.25), (9.25, 4.25)], 0.15),
    ("trk", "UART_TX", "L1", [(7.94, 3.85), (7.96, 3.85)], 0.58),
    ("trk", "ENC_CS_N", "L1", [(5.45, 4.75), (5.6, 4.9), (7.6, 4.9), (7.95, 5.25), (9.25, 5.25)], 0.15),
    ("trk", "GND", "L1", [(1.675, 7.7), (2.625, 7.7)], 0.3),
    ("via_pad", "GND", "R213-1", 0.45),
    ("via_pad", "GND", "C214-1", 0.45),
    ("join", "TH_IBUS", ["L1"], 0.15, 0.45),
    ("via_pad", "TH_OV", "C214-2", 0.45),
    ("join", "TH_OV", ["L3", "L6"], 0.15, 0.45),
]
