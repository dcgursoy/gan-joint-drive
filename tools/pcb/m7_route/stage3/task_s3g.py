"""M7 stage 3 (D-051): ADC_VBUS and ADC_IV moved off L1 under the MCU's south row onto two stacked L3 lanes; the crystal, NRST,
SWD and BOOT0. The encoder SPI and ECAT_RST_N go to M8."""
A5 = ["L1", "L3", "L5", "L6"]
W = 0.15
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    # ADC_VBUS (stage 2) ran on L1 under the MCU's south pins 7-10: it goes under the body instead
    ("delete", "ADC_VBUS", "L1", (10.4, -0.5, 15.9, 1.8)),
    # ADC_IV's L3 lane (y 0.4) gives way: ADC_VBUS takes y 0.05 from a via at R220-2, ADC_IV re-routes above it
    ("delete", "ADC_IV", "L1", (8.45, -0.8, 9.4, 0.45)), ("delvia", "ADC_IV", 9.35, 0.4),
    ("delete", "ADC_IV", "L3", (9.3, 0.35, 14.8, 2.6)),
    ("connect", "ADC_VBUS", ["R220-2", "pt:10.75,0.05,L1", "pt:10.75,0.05,L3", "pt:13.0,0.05,L3", "pt:15.75,2.8,L3", "U301-11"], A5, W),
    ("connect", "ADC_IV", ["R202-2", "pt:9.35,0.4,L1", "pt:9.35,0.4,L3", "pt:9.75,0.8,L3", "pt:12.4,0.8,L3", "via (14.75,2.55)"], ["L1", "L3"], W),
    ("connect", "OSC_OUT", ["U301-6", "Y301-3"], ["L1"], W),
    ("connect", "OSC_IN", ["U301-5", "Y301-1", "C311-2"], ["L1"], W),
    ("connect", "OSC_OUT", ["Y301-3", "C312-2"], A5, W),
    ("connect", "NRST", ["U301-7", "C310-2", "J301-3"], A5, W),
    ("connect", "SWDIO", ["U301-37", "J301-2"], A5, W),
    ("connect", "SWCLK", ["U301-38", "J301-4"], A5, W),
    ("connect", "BOOT0", ["U301-45", "R301-1", "TP301-1"], A5, W),
]
