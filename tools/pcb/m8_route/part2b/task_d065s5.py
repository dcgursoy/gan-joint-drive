"""D-065 s5 (trial): R627 turned 180 deg (r270) so its +3V3A pad faces south, away from the +3V3 L1 run that wraps it;
ADC_NTC_BRD re-linked to the top pad; +3V3A joined (inner layers allowed)."""
A5 = ["L1", "L3", "L5", "L6"]
R04 = lambda n1, n2: [("1", n1, -0.5, 0, 0.5, 0.6), ("2", n2, 0.5, 0, 0.5, 0.6)]
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    ("delete", "ADC_NTC_BRD", "L1", (29.55, 2.65, 30.1, 3.2)),
    ("move", "R627", 30.1501, 3.0, 270, R04("ADC_NTC_BRD", "+3V3A")),
    ("join", "ADC_NTC_BRD", ["L1"], 0.15, 0.45),
    ("join", "+3V3A", A5, 0.3, 0.55),
]
