exec(open("task_s1b.py", encoding="utf-8").read())      # rework + EP/stubs + supplies (s1r, s1b)
W = 0.15
R0402 = lambda n1, n2: [("1", n1, -0.5, 0.0, 0.5, 0.6), ("2", n2, 0.5, 0.0, 0.5, 0.6)]
C0402 = lambda n1, n2: [("1", n1, -0.425, 0.0, 0.45, 0.55), ("2", n2, 0.425, 0.0, 0.45, 0.55)]
# U206's +3V3 via moves off the west corridor (AMP_IBUS uses it)
TASKS = [t for t in TASKS if not (t[0] == "trk" and t[1] == "AMP_W" and t[3][0] == (X6 - 1.4, Y6 - 0.75))]
TASKS = [t for t in TASKS if not (t[0] == "via_in" and t[2] == "C209-2")]     # C209 moves; its via is placed below
TASKS = [t for t in TASKS if not (t[0] in ("via", "trk") and t[1] == "+3V3" and ((t[0] == "via" and (t[2], t[3]) == (2.95, 2.75)) or (t[0] == "trk" and t[3][0] == (3.6, 2.4))))]
TASKS += [
    ("via", "+3V3", 3.35, 3.45, 0.45), ("trk", "+3V3", "L1", [(3.6, 2.4), (3.35, 2.65), (3.35, 3.45)], 0.3),
    # U603's remote-sense line: L3 -> L6 (opens the band's north edge below the regulator)
    ("delete", "+3V3", "L3", (8.6, -5.6, 16.5, -3.3)),
    ("trk", "+3V3", "L6", [(16.225, -3.55), (16.225, -4.3), (15.775, -4.75), (9.4, -4.75), (8.85, -4.2)], 0.3),
    # C209 0.3 mm east (room for TH_HI's via by U205-11); its GND stub follows
    ("delete", "GND", "L1", (7.3, -2.9, 8.9, -2.2)),
    ("move", "C209", 7.9, -2.25, 90, C0402("GND", "+3V3")),
    ("trk", "GND", "L1", [(7.6, -2.675), (8.575, -2.675), (8.85, -2.4)], 0.25), ("via", "+3V3", 7.9, -1.825, 0.45),
    # C213 (TH_IBUS filter) beside R213, its divider partner
    # the two lower divider halves swap places (TH_IBUS leaves U206 on the west, TH_OV in the middle), each with its
    # filter cap beside it: R213+C213 north-west, R215+C214 north
    ("move", "R213", 1.5, 7.1, 90, R0402("GND", "TH_IBUS")), ("move", "R215", 4.65, 5.5, 0, R0402("GND", "TH_OV")),
    ("move", "C213", 2.85, 6.3, 0, C0402("GND", "TH_IBUS")), ("move", "C214", 4.65, 6.35, 0, C0402("GND", "TH_OV")),
    # ---- U205
    ("via", "AMP_U", 2.85, -3.45, 0.45), ("trk", "AMP_U", "L1", [(3.6, -3.3), (3.15, -3.3), (2.85, -3.45)], W),
    ("trk", "TH_LO", "L1", [(3.6, -2.3), (2.95, -2.3), (2.95, -2.45)], W), ("via", "TH_LO", 2.85, -2.45, 0.45),
    ("trk", "TH_HI", "L1", [(4.75, -3.95), (4.75, -4.625)], W), ("via", "TH_HI", 4.75, -4.625, 0.45),
    ("trk", "TH_LO", "L1", [(5.25, -3.95), (5.25, -4.6), (5.35, -4.7), (5.35, -4.975)], W), ("via", "TH_LO", 5.35, -4.975, 0.45),
    ("trk", "AMP_V", "L1", [(6.4, -3.95), (6.4, -4.625)], W), ("via", "AMP_V", 6.4, -4.625, 0.45),
    # TH_HI: U205-11 and U206-11 share an L1 line up the east side (C211 already on U206-11); a via at its foot
    ("trk", "TH_HI", "L1", [(6.4, -2.3), (7.0, -2.3), (7.0, 1.9), (6.4, 1.9)], W), ("via", "TH_HI", 7.05, -2.3, 0.45),
    ("connect", "TH_HI", ["U206-11", "C211-2"], ["L1"], W),
    # ---- U206 window vias (y -0.43: clear of U205's FAULT_N row, U206's bottom row and VBUS_FILT on L3)
    ("trk", "TH_IBUS", "L1", [(3.6, 0.9), (2.95, 0.9), (2.95, -0.3), (2.9, -0.43)], W), ("via", "TH_IBUS", 2.9, -0.43, 0.45),
    ("trk", "VBUS_SNS", "L1", [(4.25, 0.25), (4.25, 0.0), (3.85, -0.4), (3.85, -0.43)], W), ("via", "VBUS_SNS", 3.85, -0.43, 0.45),
    ("trk", "TH_OV", "L1", [(4.75, 0.25), (4.75, -0.2), (4.55, -0.43)], W), ("via", "TH_OV", 4.55, -0.43, 0.45),
    ("trk", "TH_LO", "L1", [(5.25, 0.25), (5.25, -0.35), (5.2, -0.43)], W), ("via", "TH_LO", 5.2, -0.43, 0.45),
    ("trk", "FAULT_N", "L1", [(5.75, -1.15), (5.85, -1.0), (5.85, -0.43)], 0.2), ("via", "FAULT_N", 5.85, -0.43, 0.45),
    ("trk", "AMP_W", "L1", [(5.75, 0.25), (6.4, 0.25), (6.4, 0.9)], W),
    ("trk", "AMP_W", "L1", [(6.4, 0.25), (6.5, 0.15), (6.5, -0.43)], W), ("via", "AMP_W", 6.5, -0.43, 0.45),
    ("via", "FAULT_N", 6.6, 3.45, 0.45), ("trk", "FAULT_N", "L1", [(5.75, 3.05), (6.15, 3.45), (6.6, 3.45)], 0.2),
    # ---- local joins
    ("connect", "TH_LO", ["via (2.85,-2.45)", "pt:3.5,-3.1,L6", "pt:3.6,-4.5,L6", "pt:4.2,-5.1,L6", "via (5.35,-4.975)"], ["L6"], W),
    ("connect", "TH_HI", ["via (4.75,-4.625)", "via (7.05,-2.3)"], ["L3"], W),
    ("connect", "TH_LO", ["via (5.2,-0.43)", "pt:6.0,-1.2,L6", "pt:6.0,-3.0,L6", "via (5.35,-4.975)"], ["L6"], W),
    ("connect", "FAULT_N", ["via (5.85,-0.43)", "via (6.6,3.45)"], ["L6"], 0.2),
    # ---- exits east on L3 under the window vias, then south into the band below the regulator
    ("connect", "AMP_W", ["via (6.5,-0.43)", "pt:11.45,-0.5,L3", "pt:11.45,-6.2,L3"], ["L3"], W),
    ("connect", "TH_OV", ["via (4.55,-0.43)", "pt:4.55,-0.9,L3", "pt:11.1,-0.9,L3", "pt:11.1,-6.2,L3"], ["L3"], W),
    ("connect", "VBUS_SNS", ["via (3.85,-0.43)", "pt:4.2,-0.8,L3", "pt:4.2,-1.25,L3", "pt:9.6,-1.25,L3", "pt:9.6,-6.2,L3"], ["L3"], W),
    # ---- north: AMP_IBUS up the west corridor; TH_IBUS and TH_OV to their dividers' lower halves
    ("connect", "AMP_IBUS", ["U206-2", "pt:2.9,3.15,L1", "pt:-3.0,4.5,L3"], ["L1", "L3"], W),
    ("connect", "TH_IBUS", ["via (2.9,-0.43)", "C213-2", "R213-2"], ["L1", "L6"], W),
    ("connect", "TH_OV", ["via (4.55,-0.43)", "R215-2", "C214-2"], ["L1", "L6"], W),
    ("connect", "TH_LO", ["C212-2", "via (5.2,-0.43)"], ["L1", "L3", "L6"], W),
]
