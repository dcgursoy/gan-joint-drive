exec(open("s1_common.py", encoding="utf-8").read())
X5, Y5 = U205_AT
X6, Y6 = U206_AT
TASKS = REWORK + [
    # exposed pads: two GND vias each, GND pins bridged in
    ("via", "GND", X5 - 0.4, Y5 - 0.3, 0.6), ("via", "GND", X5 + 0.4, Y5 - 0.3, 0.6),
    ("via", "GND", X6 - 0.4, Y6, 0.6), ("via", "GND", X6 + 0.4, Y6, 0.6),
    ("trk", "GND", "L1", [(X5 - 1.4, Y5 - 0.25), (X5 - 0.6, Y5 - 0.25)], 0.25),
    ("trk", "GND", "L1", [(X5 + 0.6, Y5 - 0.25), (X5 + 1.4, Y5 - 0.25)], 0.25),
    ("trk", "GND", "L1", [(X5 + 0.6, Y5 + 0.75), (X5 + 1.4, Y5 + 0.75)], 0.25),
    ("trk", "GND", "L1", [(X6 - 1.4, Y6 - 0.25), (X6 - 0.6, Y6 - 0.25)], 0.25),
    ("trk", "GND", "L1", [(X6 + 0.6, Y6 - 0.25), (X6 + 1.4, Y6 - 0.25)], 0.25),
    ("trk", "GND", "L1", [(X6 + 0.6, Y6 + 0.75), (X6 + 1.4, Y6 + 0.75)], 0.25),
    # FAULT_N rows tied along the pads
    ("trk", "FAULT_N", "L1", [(X5 - 0.75, Y5 + 1.4), (X5 + 0.75, Y5 + 1.4)], 0.2),
    ("trk", "FAULT_N", "L1", [(X6 - 0.75, Y6 + 1.4), (X6 + 0.75, Y6 + 1.4)], 0.2),
    # AMP pairs round their corners
    ("trk", "AMP_U", "L1", [(X5 - 1.4, Y5 - 0.75), (X5 - 1.4, Y5 - 1.4), (X5 - 0.75, Y5 - 1.4)], 0.15),
    ("trk", "AMP_V", "L1", [(X5 + 0.75, Y5 - 1.4), (X5 + 1.4, Y5 - 1.4), (X5 + 1.4, Y5 - 0.75)], 0.15),
    ("trk", "AMP_W", "L1", [(X6 - 1.4, Y6 - 0.75), (X6 - 1.4, Y6 - 1.4), (X6 - 0.75, Y6 - 1.4)], 0.15),
]
