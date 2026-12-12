"""D-068: full-DRC clean-up. J301 (TC2030) contact-field keep-out cleared (NRST via + L6 approach moved east,
J301-5's GND via out of the pad, SWCLK enters pad 4 from the west); dead stubs and four one-layer VBUS vias removed;
PWM_W's L6 tail trimmed."""
TASKS = [
    ("delete", "NRST", "L6", (20.15, 19.85, 21.5, 21.2)),
    ("delvia", "NRST", 21.45, 21.15),
    ("delvia", "GND", 21.635, 22.7701),
    ("delete", "SWCLK", "L1", (19.15, 20.15, 20.2, 21.2)),
    ("delete", "VBUS", "L1", (-15.9, -13.05, -14.75, -12.95)),
    ("delvia", "VBUS", -6.1999, -0.95),
    ("delvia", "VBUS", -6.1999, -0.1501),
    ("delvia", "VBUS", -6.1999, 0.65),
    ("delvia", "VBUS", -5.8999, 1.4),
    ("delete", "NRST", "L3", (14.35, 0.5, 14.45, 0.75)),
    ("delete", "ADC_NTC_BRD", "L1", (29.55, 3.1, 29.65, 3.36)),
    ("delete", "PWM_W", "L6", (13.7, 7.1, 15.9, 9.3)),
    ("trk", "PWM_W", "L6", [(13.75, 9.25), (15.55, 7.45), (15.55, 7.35)], 0.15),
    ("trk", "NRST", "L6", [(20.2, 19.9), (21.9, 19.9), (22.2, 20.2), (22.2, 21.5)], 0.15),
    ("via", "NRST", 22.2, 21.5, 0.45),
    ("trk", "NRST", "L1", [(21.635, 21.5), (22.2, 21.5)], 0.15),
    ("trk", "GND", "L1", [(21.635, 22.77), (22.2, 22.77)], 0.3),
    ("via", "GND", 22.2, 22.77, 0.55),
    ("trk", "SWCLK", "L1", [(19.2, 20.2), (19.9, 20.9), (19.9, 21.3), (20.1, 21.5)], 0.15),
]
