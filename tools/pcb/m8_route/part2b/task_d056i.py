"""D-056i trial (SYNC1 first, SYNC0 last): as f. as e, plus TH_IBUS L6 loop under the MCU west pins removed (R212 re-joined from the south),
ADC_IBUS via moved to (-6.3,5.05) (0.25 from the VBUS_FILT L1 pour), +3V3 via (7.35,7.2), GND via (5.85,6.2),
no RST (D-057: RST# left on the LAN9252 internal POR). Was e: as d, plus a hand L1 link SYNC1 -> R406 (R406 sits in the L6 VBUS_FILT pour: L1 only),
SCK routed first. Was d: as c, plus ADC_IBUS moved south (L6 y 5.05, new via (-6.5,5.05)) to open the via band
between the VDDCR L3 pour and ADC_IBUS L6; no CS via (CS reaches pin 39 on L1). Was c: U401 SW escapes + MCU west pin access (C303/C305 turned and stacked at x 6.85, staggered vias
x 7.9/8.3 for pins 39-44) + DRV_EN detour removed; joins for the ECAT core, IRQ, RST (MCU only), DRV_EN."""
A5 = ["L1", "L3", "L5", "L6"]
W = 0.15
C04 = lambda n1, n2: [("1", n1, -0.425, 0, 0.45, 0.55), ("2", n2, 0.425, 0, 0.45, 0.55)]
SKIP = ("TP304-1", "TP305-1", "TP306-1", "TP307-1", "TP308-1", "TP309-1", "TP310-1", "TP311-1",
        "TP401-1", "TP402-1", "TP403-1", "R403-1", "C423-2", "R404-1")
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    # U401 south-west escapes
    ("trk", "ECAT_MOSI", "L1", [(-3.75, 9.05), (-3.75, 9.8), (-3.62, 9.95)], W), ("via", "ECAT_MOSI", -3.62, 9.95, 0.45),
    ("trk", "ECAT_SYNC1", "L1", [(-3.25, 9.05), (-3.25, 9.65), (-3.0, 9.9)], W), ("via", "ECAT_SYNC1", -3.0, 9.9, 0.45),
    ("trk", "ECAT_SCK", "L1", [(-2.75, 9.05), (-2.75, 9.45), (-2.3, 9.9)], W), ("via", "ECAT_SCK", -2.3, 9.9, 0.45),
    ("trk", "ECAT_MISO", "L1", [(-4.45, 11.25), (-3.6, 11.25)], W), ("via", "ECAT_MISO", -3.6, 11.25, 0.45),
    # MCU west: C303 (VDD pin 48, 100 nF) and C305 (VBAT, 100 nF) turned and stacked; their old vias and L3 link go
    ("delvia", "+3V3", 7.7549, 6.9499), ("delvia", "GND", 7.7549, 4.8499), ("delvia", "+3V3", 6.4051, 6.9499),
    ("delete", "GND", "L1", (7.6, 4.7, 7.9, 5.5)), ("delete", "+3V3", "L1", (7.6, 6.1, 7.9, 7.1)),
    ("delete", "+3V3", "L1", (6.3, 6.1, 6.5, 7.1)), ("delete", "+3V3", "L3", (6.3, 1.3, 8.5, 7.1)),
    ("move", "C303", 6.85, 6.65, 0, C04("GND", "+3V3")),
    ("move", "C305", 6.85, 5.5, 0, C04("GND", "+3V3")),
    ("trk", "+3V3", "L1", [(7.35, 5.5), (7.35, 7.2)], 0.3), ("via", "+3V3", 7.35, 7.2, 0.55),
    ("trk", "GND", "L1", [(6.425, 5.5), (6.425, 6.65), (5.85, 6.2)], 0.3), ("via", "GND", 5.85, 6.2, 0.55),
    # pins 39-44: one via each, staggered x 7.9 / 8.3, short L1 stubs
    ("via", "ECAT_SCK", 8.3, 7.25, 0.45), ("trk", "ECAT_SCK", "L1", [(8.3, 7.25), (8.9, 7.25)], W),
    ("via", "ECAT_MISO", 7.9, 6.75, 0.45), ("trk", "ECAT_MISO", "L1", [(7.9, 6.75), (8.9, 6.75)], W),
    ("via", "ECAT_MOSI", 8.3, 6.25, 0.45), ("trk", "ECAT_MOSI", "L1", [(8.3, 6.25), (8.9, 6.25)], W),
    ("via", "ECAT_SYNC1", 7.9, 5.75, 0.45), ("trk", "ECAT_SYNC1", "L1", [(7.9, 5.75), (8.9, 5.75)], W),
    ("via", "ECAT_SYNC0", 8.3, 5.25, 0.45), ("trk", "ECAT_SYNC0", "L1", [(8.3, 5.25), (8.9, 5.25)], W),
    # ADC_IBUS: the L6 run at y 6.15 and its via (-6.4,6.15) sealed the strip under U401's south side; move it to y 5.05
    ("delete", "ADC_IBUS", "L3", (-7.0, 6.0, -6.3, 6.75)), ("delvia", "ADC_IBUS", -6.4, 6.15),
    ("delete", "ADC_IBUS", "L6", (-6.5, 6.0, 0.6, 6.3)),
    ("trk", "ADC_IBUS", "L3", [(-6.9, 6.65), (-6.9, 5.65), (-6.3, 5.05)], W), ("via", "ADC_IBUS", -6.3, 5.05, 0.45),
    ("trk", "ADC_IBUS", "L6", [(-6.3, 5.05), (0.0, 5.05), (0.55, 5.6), (0.55, 6.15)], W),
    # SYNC1 -> R406-2: via south of the VDDCR L3 pour, L1 diagonal (R406 is over the L6 VBUS_FILT pour)
    ("via", "ECAT_SYNC1", -6.4, 6.3, 0.45),
    ("trk", "ECAT_SYNC1", "L1", [(-6.4, 6.3), (-6.4, 6.45), (-7.65, 7.7), (-7.9, 7.7)], W),
    # TH_IBUS: its L6 loop from R212's via (10.6,-1.4) up x 9.95 and back west at y 6.45 to C213 goes; C213/R213 already
    # reach U206-4 through the via (2.6,5.55) and L6 south, so R212's end is re-joined from the south
    ("delete", "TH_IBUS", "L6", (3.25, -1.5, 10.7, 7.1)), ("delvia", "TH_IBUS", 3.3, 6.3),
    # DRV_EN: the M7 detour north to R305 goes (the join re-routes it)
    ("delete", "DRV_EN", "L1", (11.7, 10.2, 16.6, 17.4)),
    # joins
    ("join", "ECAT_SYNC1", A5, W, 0.45, SKIP),
    ("join", "ECAT_SCK", A5, W, 0.45, SKIP),
    ("join", "ECAT_MOSI", A5, W, 0.45, SKIP),
    ("join", "ECAT_MISO", A5, W, 0.45, SKIP),
    ("join", "ECAT_CS_N", A5, W, 0.45, SKIP),
    ("join", "ECAT_IRQ", A5, W, 0.45, SKIP),
    ("join", "DRV_EN", A5, W, 0.45, SKIP),
    ("join", "TH_IBUS", A5, W, 0.45, SKIP),
    ("join", "ECAT_SYNC0", A5, W, 0.45, SKIP),
]
