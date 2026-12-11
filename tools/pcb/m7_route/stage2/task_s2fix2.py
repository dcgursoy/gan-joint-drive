"""M7 stage 2 fix: the L5 runs of ADC_IBUS (which split P3V3_L5) and AMP_V are re-routed with the +3V3 plane as an L5
track obstacle (L5_OBST=+3V3)."""
A5 = ["L1", "L3", "L5", "L6"]
W = 0.15
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    # AMP_V: U205-9 -> R202-1
    ("delete", "AMP_V", "L1", (6.35, -3.55, 6.65, -3.25)), ("delete", "AMP_V", "L5", (6.5, -3.6, 8.4, 0.1)),
    ("delete", "AMP_V", "L1", (7.65, -0.6, 8.35, 0.1)),
    ("delvia", "AMP_V", 6.6, -3.5), ("delvia", "AMP_V", 8.3, 0.05),
    # ADC_IBUS: R204-2 -> C208-2 (all of it)
    ("delete", "ADC_IBUS", "L5", (-19.0, 6.6, 14.3, 16.6)), ("delete", "ADC_IBUS", "L1", (-19.0, 6.6, -18.85, 6.75)),
    ("delete", "ADC_IBUS", "L1", (14.2, 13.8, 14.45, 14.05)),
    ("delvia", "ADC_IBUS", -18.9, 6.7), ("delvia", "ADC_IBUS", 14.25, 14.0),
    ("connect", "AMP_V", ["U205-9", "R202-1"], A5, W),
    ("connect", "ADC_IBUS", ["R204-2", "C208-2"], A5, W),
]
