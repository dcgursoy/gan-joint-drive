"""D-061 n7b (trial, option a): the LAN9252's three indicator LEDs (D401-D403), their resistors (R408, R411, R412) and the
E2PSIZE pull-up R407 leave the board; the EEPROM pull-ups R413/R414 move into the pocket east of U401 (D403's spot and
the free spot beside it)."""
A5 = ["L1", "L3", "L5", "L6"]
W = 0.15
R04 = lambda n1, n2: [("1", n1, -0.5, 0, 0.5, 0.6), ("2", n2, 0.5, 0, 0.5, 0.6)]
OFF = lambda ref, n1, n2, k: ("move", ref, 100.0 + 3 * k, 100.0, 0, R04(n1, n2))
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    ("delete", "LINK1_A", "L3", (14.0, 16.7, 18.0, 17.0)), ("delvia", "LINK1_A", 14.15, 16.85), ("delvia", "LINK1_A", 17.85, 16.85),
    ("delete", "LINK1_A", "L1", (13.6, 14.0, 23.8, 17.0)),
    ("delete", "GND", "L1", (13.15, 15.45, 13.8, 15.55)), ("delvia", "GND", 13.2, 15.5),
    ("delete", "+3V3", "L1", (22.4, 15.4, 24.7, 16.2)), ("delvia", "+3V3", 24.9, 16.25),
    OFF("R407", "RUNLED_N", "+3V3", 0), OFF("R408", "RUNLED_N", "RUN_K", 1), OFF("R411", "LINK0", "LINK0_A", 2),
    OFF("R412", "LINK1", "LINK1_A", 3), OFF("D401", "RUN_K", "+3V3", 4), OFF("D402", "GND", "LINK0_A", 5), OFF("D403", "GND", "LINK1_A", 6),
    ("move", "R413", 13.75, 16.3, 90, R04("EE_SDA", "+3V3")),
    ("move", "R414", 15.6, 16.2, 180, R04("EE_SCL", "+3V3")),
    ("via_pad", "+3V3", "R413-2", 0.45),
    ("trk", "+3V3", "L1", [(15.1, 16.2), (14.5, 16.8), (13.75, 16.8)], 0.3),
    ("join", "EE_SDA", A5, W, 0.45),
    ("join", "EE_SCL", A5, W, 0.45),
]
