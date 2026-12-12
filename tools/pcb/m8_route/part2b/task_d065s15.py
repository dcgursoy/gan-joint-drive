"""D-065 s15 (trial: PWM_W L6 wall ripped, no L5): PG5 keeping the rail sequencing. ADC_IV L3 near U603 moves from y 0.8 to 1.2 and ADC_IU's L5 run from
y 0.9 to 1.0, opening a via at (11.26, 0.5) at the top of EN's L1 corridor; R622 in the free north-east area beside the +5V
run; PG5 joined (L5 hops allowed, cost 4)."""
A5 = ["L1", "L3", "L5", "L6"]
R04 = lambda n1, n2: [("1", n1, -0.5, 0, 0.5, 0.6), ("2", n2, 0.5, 0, 0.5, 0.6)]
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    ("delete", "ADC_IV", "L3", (9.7, 0.75, 13.85, 2.25)),
    ("trk", "ADC_IV", "L3", [(9.75, 0.8), (10.15, 1.2), (12.8, 1.2), (13.85, 2.25)], 0.15),
    ("delete", "ADC_IU", "L5", (9.1, -0.95, 13.95, 2.8)),
    ("trk", "ADC_IU", "L5", [(9.15, -0.9), (11.05, 1.0), (12.15, 1.0), (13.9, 2.75)], 0.15),
    ("move", "R622", 26.9, 18.3, 90, R04("PG5", "+5V")),
    ("join", "+5V", A5, 0.3, 0.55),
    ("trk", "PG5", "L1", [(11.35, -1.75), (11.35, -0.9), (11.26, -0.81), (11.26, 0.5)], 0.15),
    ("via", "PG5", 11.26, 0.5, 0.45),
    ("delete", "PWM_W", "L6", (15.8, -1.1, 20.1, 7.2)),
    ("join", "PG5", A5, 0.15, 0.45),
    ("join", "PWM_W", A5, 0.15, 0.45),
]
