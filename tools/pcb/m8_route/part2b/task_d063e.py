"""D-063 e (trial): encoder pads hand-laid. SCK from its L1 run through a via at (-1.35, 4.58); MISO and MOSI from the existing
ECAT vias on L6 into two lanes under the encoder body (MISO y 1.85, MOSI y 1.5, MOSI loops west round MISO's via);
CS through a via at (-1.95, 4.5). AMP_IBUS's L1 run past U501 is re-routed after. CS then joins PB7 with L5 allowed."""
A5 = ["L1", "L3", "L5", "L6"]
W = 0.15
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    ("padnet", "U501-2", "ECAT_SCK"), ("padnet", "U501-3", "ECAT_MISO"), ("padnet", "U501-4", "ECAT_MOSI"),
    ("padnet", "U301-12", ""), ("padnet", "U301-13", ""), ("padnet", "U301-14", ""), ("padnet", "U301-15", ""),
    ("padnet", "U301-44", "ENC_CS_N"),
    ("delete", "AMP_IBUS", "L1", (-3.1, 1.8, 3.7, 4.6)),
    ("trk", "ECAT_SCK", "L1", [(-1.35, 5.05), (-1.35, 4.58)], W),
    ("via", "ECAT_SCK", -1.35, 4.58, 0.45),
    ("trk", "ECAT_SCK", "L6", [(-1.35, 4.58), (-1.3, 3.6)], W),
    ("trk", "ECAT_MISO", "L6", [(-3.2, 3.35), (-3.2, 2.1), (-2.95, 1.85), (-0.9, 1.85), (-0.65, 2.1)], W),
    ("trk", "ECAT_MOSI", "L6", [(-2.55, 3.4), (-2.55, 3.9), (-3.75, 3.9), (-3.75, 1.5), (-0.25, 1.5), (0.0, 1.75), (0.0, 2.15)], W),
    ("via", "ENC_CS_N", -1.95, 4.5, 0.45),
    ("trk", "ENC_CS_N", "L6", [(-1.95, 4.5), (-1.95, 3.6)], W),
    ("join", "AMP_IBUS", A5, W, 0.45),
    ("join", "ENC_CS_N", A5, W, 0.45, ("R501-1",)),
]
