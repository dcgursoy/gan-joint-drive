"""D-064 b: VBUS_MID. R217 (VBUS divider top) moves beside R218 (it sat 37 mm away), now that R625 is gone; its VBUS pad
takes a via to the VBUS planes in the DC-link band's south strip."""
A5 = ["L1", "L3", "L5", "L6"]
R08 = lambda n1, n2: [("1", n1, -1.05, 0, 0.9, 1.2), ("2", n2, 1.05, 0, 0.9, 1.2)]
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    ("move", "R217", 26.4, -12.1, 0, R08("VBUS_MID", "VBUS")),
    ("join", "VBUS_MID", ["L1"], 0.3, 0.55),
    ("via_pad", "VBUS", "R217-2", 0.55),
]
