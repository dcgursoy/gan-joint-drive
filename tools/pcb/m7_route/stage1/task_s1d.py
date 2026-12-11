exec(open("task_s1c.py", encoding="utf-8").read())
# drop the rot-0/old-assignment pieces of task_s1r/s1c that no longer fit U206's new channel order
TASKS = [t for t in TASKS if not (t[0] == "trk" and t[1] in ("AMP_W", "TH_LO") and t[3][-1] in ((X6 - 0.75, Y6 - 1.4), (3.6, 1.9)))]
TASKS = [t for t in TASKS if not (t[0] in ("via", "trk") and t[1] == "+3V3" and ((t[0] == "via" and (t[2], t[3]) == (2.95, 2.75)) or (t[0] == "trk" and t[3][0] == (3.6, 2.4))))]
TASKS += [
    ("trk", "TH_LO", "L1", [(3.6, -2.3), (2.95, -2.3), (2.95, -2.45)], W),            # U205-2 to its west via only
    ("via", "+3V3", 3.35, 3.45, 0.45), ("trk", "+3V3", "L1", [(3.6, 2.4), (3.35, 2.65), (3.35, 3.45)], 0.25),
    # U206: AMP_W round the SE corner to a via east of the window; TH_HI (pin 11) to C211 on L1
    ("trk", "AMP_W", "L1", [(X6 + 0.75, Y6 - 1.4), (X6 + 1.4, Y6 - 1.4), (X6 + 1.4, Y6 - 0.75)], W),
    ("trk", "AMP_W", "L1", [(X6 + 1.4, Y6 - 1.4), (7.0, -0.35), (7.0, -0.43)], W), ("via", "AMP_W", 7.0, -0.43, 0.45),
    ("connect", "TH_HI", ["U206-11", "C211-2"], ["L1"], W),
    # window vias (between U205's FAULT_N row and U206's bottom row, clear of VBUS_FILT on L3)
    ("trk", "VBUS_SNS", "L1", [(4.25, Y6 - 1.4), (3.95, -0.13), (3.65, -0.43)], W), ("via", "VBUS_SNS", 3.65, -0.43, 0.45),
    ("trk", "TH_OV", "L1", [(4.75, Y6 - 1.4), (4.6, -0.28), (4.4, -0.43)], W), ("via", "TH_OV", 4.4, -0.43, 0.45),
    ("trk", "TH_LO", "L1", [(5.25, Y6 - 1.4), (5.15, -0.33), (5.15, -0.43)], W), ("via", "TH_LO", 5.15, -0.43, 0.45),
    ("trk", "FAULT_N", "L1", [(5.75, Y5 + 1.4), (6.35, -0.8), (6.35, -0.43)], 0.2), ("via", "FAULT_N", 6.35, -0.43, 0.45),
    # TH_IBUS (west, pin 4) down the corridor to a via at the window's west end
    ("trk", "TH_IBUS", "L1", [(3.6, Y6 - 0.75), (2.95, Y6 - 0.75), (2.95, -0.3), (3.0, -0.43)], W), ("via", "TH_IBUS", 3.0, -0.43, 0.45),
    # joins: U206's TH_LO to U205's (L3 under the window, then down the west), FAULT_N rows (L6), C212 (L6)
    ("connect", "TH_LO", ["via (5.15,-0.43)", "via (2.85,-2.45)"], ["L3"], W),
    ("connect", "FAULT_N", ["via (6.35,-0.43)", "U206-13"], ["L6", "L1"], 0.2),
    ("connect", "TH_LO", ["C212-2", "via (5.15,-0.43)"], ["L1", "L6"], W),
]
