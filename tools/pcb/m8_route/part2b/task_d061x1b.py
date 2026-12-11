"""D-061 x1b: crystal only. Y301 turns 180 deg and C311/C312 swap places, so OSC_IN (PF0) drops straight to its cap and
crystal pad instead of running 9.3 mm under the MCU and out of its south-east corner; OSC_OUT goes round the crystal's
east side; NRST's south via moves. No other copper is touched."""
A5 = ["L1", "L3", "L5", "L6"]
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    ("delete", "OSC_IN", "L1", (12.7, -1.4, 17.9, 3.3)),
    ("delete", "OSC_OUT", "L1", (12.7, -0.35, 15.45, 1.8)),
    ("delete", "NRST", "L1", (13.7, 0.6, 14.45, 1.8)), ("delvia", "NRST", 14.4, 0.7),
    ("delete", "NRST", "L3", (14.5, 0.7, 16.4, 4.85)),
    ("move", "Y301", 15.9499, -1.0, 270, [("1", "OSC_IN", -0.675, -0.525, 0.85, 0.75), ("2", "GND", 0.675, -0.525, 0.85, 0.75),
                                          ("3", "OSC_OUT", 0.675, 0.525, 0.85, 0.75), ("4", "GND", -0.675, 0.525, 0.85, 0.75)]),
    ("move", "C311", 12.1999, -0.1999, 0, [("1", "GND", -0.425, 0, 0.45, 0.55), ("2", "OSC_IN", 0.425, 0, 0.45, 0.55)]),
    ("move", "C312", 18.0, -1.7, 90, [("1", "GND", -0.425, 0, 0.45, 0.55), ("2", "OSC_OUT", 0.425, 0, 0.45, 0.55)]),
    ("delete", "LED_FAULT_N", "L6", (15.2, 0.7, 16.7, 2.2)), ("delete", "LED_FAULT_N", "L3", (16.5, 0.7, 20.8, 0.9)),
    ("delvia", "LED_FAULT_N", 16.6, 0.8),
    ("keepout", "MCU_BODY_L1", ["L1"], (12.9, 2.45, 17.1, 9.4)),
    ("join", "OSC_IN", ["L1"], 0.15, 0.45),
    ("join", "OSC_OUT", ["L1"], 0.15, 0.45),
    ("drop_keepout", "MCU_BODY_L1"),
    ("join", "NRST", A5, 0.15, 0.45),
    ("join", "LED_FAULT_N", A5, 0.15, 0.45),
]
