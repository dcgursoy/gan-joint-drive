"""D-065 s2 (trial): MOT_NTC hand-laid from R628-1 straight up to J603-1 once the +3V3 L1 loop between them is ripped;
+3V3 re-joined after."""
A5 = ["L1", "L3", "L5", "L6"]
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    ("delete", "+3V3", "L1", (28.6, -8.7, 32.1, -3.45)),
    ("trk", "MOT_NTC", "L1", [(30.4, -6.8), (30.4, -5.6), (30.23, -5.43), (30.23, -3.38)], 0.15),
    ("join", "+3V3", A5, 0.3, 0.55),
]
