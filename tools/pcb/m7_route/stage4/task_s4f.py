"""M7 stage 4, trial 4 (D-049): PWM_U <-> PWM_W at the MCU (PA8 = PWM_W, PA10 = PWM_U). The lanes leave the north row
through vias inside the pin ring, run south under the MCU on L6, turn east (W outermost) and drop into the band east
of the regulator: west to east BRAKE, U, V, W."""
A5 = ["L1", "L3", "L5", "L6"]
W = 0.15
TASKS = [
    ("tkeepout", "L5_north", ["L5"], (-37, -15.3, 37, 37)),
    ("padnet", "U301-30", "PWM_W"), ("padnet", "U301-32", "PWM_U"),
    ("trk", "PWM_W", "L1", [(13.75, 9.65), (13.75, 9.25)], W), ("via", "PWM_W", 13.75, 9.25, 0.45),
    ("trk", "PWM_V", "L1", [(13.25, 9.65), (13.25, 8.65)], W), ("via", "PWM_V", 13.25, 8.65, 0.45),
    ("trk", "PWM_U", "L1", [(12.75, 9.65), (12.75, 9.25)], W), ("via", "PWM_U", 12.75, 9.25, 0.45),
    ("trk", "BRAKE_PWM", "L1", [(12.25, 9.65), (12.25, 8.65)], W), ("via", "BRAKE_PWM", 12.25, 8.65, 0.45),
    ("connect", "PWM_W", ["via (13.75,9.25)", "pt:13.75,-1.0,L6", "pt:20.0,-1.0,L6", "pt:20.0,-4.0,L6"], ["L6"], W),
    ("connect", "PWM_V", ["via (13.25,8.65)", "pt:13.25,-1.4,L6", "pt:19.6,-1.4,L6", "pt:19.6,-4.0,L6"], ["L6"], W),
    ("connect", "BRAKE_PWM", ["via (12.25,8.65)", "pt:12.25,-2.2,L6", "pt:18.8,-2.2,L6", "pt:18.8,-4.0,L6"], ["L6"], W),
    ("connect", "DRV_EN", ["U301-34", "R305-1"], ["L1", "L6"], W),
]

TASKS += [
    # switch-node regions on L2 sit 0.45 mm under L3: no stage-4 signal runs over them (planner-only)
    ("tkeepout", "S4_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S4_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S4_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    # the L6 phase pours sit 0.092 mm under L5: no stage-4 signal on L5 over them (planner-only)
    ("tkeepout", "S4_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S4_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S4_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    # AMP_W: the old lane ran 5.9 mm over SW_W; re-route it from the band strip (y -13.0, above SW_W)
    ("delete", "AMP_W", "L3", (10.4, -21.2, 14.6, -13.0)), ("delete", "AMP_W", "L6", (10.5, -26.8, 13.9, -20.8)),
    ("delvia", "AMP_W", 10.75, -21.0), ("delvia", "AMP_W", 13.65, -26.6),
    ("delete", "AMP_W", "L1", (13.5, -26.8, 14.0, -26.4)),
    # the old lane's last vertical (14.35, -11.4 .. -15.4) ran into SW_W: cut it back to y -13.0
    ("delete", "AMP_W", "L3", (14.3, -15.5, 14.4, -11.3)),
    ("trk", "AMP_W", "L3", [(14.35, -11.4), (14.35, -13.0)], W),
    ("connect", "FAULT_N", ["U141-18", "pt:9.7,-18.95,L1", "TP205-1", "R216-2"], ["L1"], 0.2),
    # AMP_W: east of SW_W (x 16.3), back west under U141 (y -18.45), down west of its pins (x 10.0) to U203
    ("connect", "AMP_W", ["pt:14.35,-13.0,L3", "pt:16.3,-13.25,L3", "pt:16.3,-18.0,L3", "pt:11.1,-18.45,L3", "pt:10.0,-19.55,L3",
                          "pt:10.0,-23.3,L3", "U203-5"], ["L1", "L3", "L5", "L6"], W),
    ("connect", "PWM_W", ["pt:20.0,-4.0,L6", "pt:20.0,-15.7,L3", "U141-19"], A5, W),
    ("connect", "FAULT_N", ["U101-18", "pt:-26.4,-18.95,L1", "U121-18", "pt:-8.6,-18.95,L1"], A5, 0.2),
    # FAULT_N, west drivers to the east group: L3 under U121's west pins, the lower slot under its +5V via (L5,
    # y -22.15), then east on L5 south of PWM_V's lane
    ("connect", "FAULT_N", ["pt:-8.6,-18.95,L1", "pt:-8.15,-20.5,L3", "pt:-4.6,-22.15,L5", "pt:-1.0,-19.0,L5", "TP205-1"], A5, 0.2),
    ("connect", "PWM_V", ["pt:19.6,-4.0,L6", "pt:19.6,-15.7,L3", "U121-19"], A5, W),
    ("connect", "BRAKE_PWM", ["pt:18.8,-4.0,L6", "U604-3", "R631-2"], A5, W),
    # PWM_U goes west from its MCU via and crosses the band west of the brake trunk
    ("connect", "PWM_U", ["via (12.75,9.25)", "U101-19"], A5, W),
    ("join", "FAULT_N", A5, 0.2),
]
