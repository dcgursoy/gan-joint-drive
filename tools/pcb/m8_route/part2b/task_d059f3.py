"""D-059 f3 (apply): as f2 without R404 (decision pending). the clean joins from f1. R404 beside IRQ's pocket run (its +3V3 link comes later: no via spot over
the RXPA serpentine); OSC_OE; EE_SDA/EE_SCL U401<->U402 (pull-ups later); LED_STATUS/FAULT; MOT_NTC to J603; LED_PWR_A;
R501's +3V3 via."""
A5 = ["L1", "L3", "L5", "L6"]
W = 0.15
R04 = lambda n1, n2: [("1", n1, -0.5, 0, 0.5, 0.6), ("2", n2, 0.5, 0, 0.5, 0.6)]
SKIP = tuple(f"TP{n}-1" for n in (302, 303, 304, 305, 306, 307, 308, 309, 310, 311, 312, 313, 401, 403)) + \
       ("R413-1", "R414-1", "R628-1", "R407-1", "R408-1", "R411-1", "R412-1")
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    ("join", "OSC_OE", A5, W, 0.45, SKIP),
    ("join", "EE_SDA", A5, W, 0.45, SKIP),
    ("join", "EE_SCL", A5, W, 0.45, SKIP),
    ("join", "LED_STATUS_N", A5, W, 0.45, SKIP),
    ("join", "LED_FAULT_N", A5, W, 0.45, SKIP),
    ("join", "MOT_NTC", A5, W, 0.45, SKIP),
    ("join", "LED_PWR_A", A5, W, 0.45, SKIP),
    ("via_pad", "+3V3", "R501-2", 0.45),
]
