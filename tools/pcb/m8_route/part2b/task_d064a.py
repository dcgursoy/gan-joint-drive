"""D-064 a: J301-1's +3V3 feed restored (cut in D-062); the power LED (R626, D602) moves beside the +5V copper at TP605;
LED_ECAT_ERR_N to D303 (the MCU's south-east corner is open since D-061)."""
A5 = ["L1", "L3", "L5", "L6"]
W = 0.15
R04 = lambda n1, n2: [("1", n1, -0.5, 0, 0.5, 0.6), ("2", n2, 0.5, 0, 0.5, 0.6)]
LED = lambda n1, n2: [("1", n1, -0.8, 0, 0.8, 0.8), ("2", n2, 0.8, 0, 0.8, 0.8)]
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    ("trk", "+3V3", "L1", [(21.1, 15.55), (21.3, 15.75), (22.2, 15.75), (22.55, 16.1), (24.9, 16.1), (24.9, 16.25)], 0.3),
    ("move", "D602", 32.4, -12.2, 90, LED("GND", "LED_PWR_A")),
    ("move", "R626", 31.2, -12.0, 90, R04("LED_PWR_A", "+5V")),
    ("join", "LED_PWR_A", A5, W, 0.45),
    ("join", "+5V", A5, 0.3, 0.55),
    ("via_pad", "GND", "D602-1", 0.45),
    ("join", "LED_ECAT_ERR_N", A5, W, 0.45),
]
