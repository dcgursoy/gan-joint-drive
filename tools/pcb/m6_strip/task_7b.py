"""M6 (7/n) fix-up: the TXPA stub's L6 detour kept 0.03 mm from zone A's corner (rule 0.15) and its L6->L1 via
1.975 mm from T402-6 (ISO, rule 2.0). Shift the diagonal and the via east; re-size TXNA's bump to keep the pair matched
(TXPA 30.471 / TXNA 30.471 mm)."""
TASKS = [
    ("delete", "TXPA", "L6", (12.6, 17.6, 18.2, 22.2)),
    ("delvia", "TXPA", 18.0, 22.0),
    ("delete", "TXPA", "L1", (17.8, 21.9, 18.1, 26.98)),
    ("delete", "TXNA", "L1", (18.8, 21.9, 19.4, 26.1)),
    ("trk", "TXPA", "L6", [(12.75, 17.75), (12.95, 17.95), (16.1, 17.95), (18.05, 19.9), (18.05, 22.0)], 0.15),
    ("via", "TXPA", 18.05, 22.0, 0.45),
    ("trk", "TXPA", "L1", [(18.05, 22.0), (17.9, 22.15), (17.9, 26.9)], 0.15),
    ("trk", "TXNA", "L1", [(19.25, 22.05), (19.25, 23.0), (18.884, 23.0), (18.884, 23.5), (19.25, 23.5), (19.25, 26.0)], 0.15),
]
