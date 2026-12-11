exec(open("task_s1b.py", encoding="utf-8").read())
W = 0.15
TASKS += [
    # U205 escapes. West: AMP_U via; TH_LO runs up the 0.9 mm between L601's pad and both comparators to U206-2
    ("via", "AMP_U", 2.85, -3.45, 0.45), ("trk", "AMP_U", "L1", [(3.6, -3.3), (3.15, -3.3), (2.85, -3.45)], W),
    ("trk", "TH_LO", "L1", [(3.6, -2.3), (2.95, -2.3), (2.95, 1.9), (3.6, 1.9)], W),
    ("via", "TH_LO", 2.85, -2.45, 0.45),
    # bottom: TH_HI and TH_LO drop to staggered vias, AMP_V's corner to its own
    ("trk", "TH_HI", "L1", [(4.75, -3.95), (4.75, -4.625)], W), ("via", "TH_HI", 4.75, -4.625, 0.45),
    ("trk", "TH_LO", "L1", [(5.25, -3.95), (5.25, -4.6), (5.35, -4.7), (5.35, -4.975)], W), ("via", "TH_LO", 5.35, -4.975, 0.45),
    ("trk", "AMP_V", "L1", [(6.4, -3.95), (6.4, -4.625)], W), ("via", "AMP_V", 6.4, -4.625, 0.45),
    # east: TH_HI (pin 11) up beside the column to a via clear of C209
    ("trk", "TH_HI", "L1", [(6.4, -2.3), (6.95, -2.3), (6.95, -1.4), (7.0, -1.3)], W), ("via", "TH_HI", 7.0, -1.3, 0.45),
    # local joins under U205
    ("connect", "TH_LO", ["via (2.85,-2.45)", "pt:3.5,-3.1,L6", "pt:5.35,-3.55,L6", "via (5.35,-4.975)"], ["L6"], W),
    ("connect", "TH_HI", ["via (4.75,-4.625)", "via (7.0,-1.3)"], ["L3"], W),
    # C211 (TH_HI filter) by a via half in its pad, joined on L6
    ("via", "TH_HI", 7.6, 1.6, 0.45),
    ("connect", "TH_HI", ["via (7.6,1.6)", "via (7.0,-1.3)"], ["L6"], W),
]
