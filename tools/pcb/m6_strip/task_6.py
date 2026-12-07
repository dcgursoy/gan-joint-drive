P3 = "+3V3"
TASKS = [
    # oscillator corner, by hand: the corridor between Y401 (bottom y 16.3) and C407/its VDDCR via (top y 15.25) takes
    # OSCVDD12 at 0.2 mm (GJD_W_LANSupply minimum) hugging Y401 and +3V3 pin 5 -> C408 at 0.3 mm, 0.17-0.19 mm gaps
    ("delete", "OSCVDD12", "L1", (-9.0, 15.7, -4.6, 16.6)),
    ("trk", "OSCVDD12", "L1", [(-4.45, 16.25), (-5.6, 16.25), (-5.82, 16.03), (-8.2, 16.03), (-8.695, 16.525), (-8.95, 16.525)], 0.2),
    ("trk", P3, "L1", [(-4.45, 15.25), (-5.25, 15.25), (-5.59, 15.59), (-7.2, 15.59), (-7.565, 15.225)], 0.3),
    ("via", P3, -7.2, 15.45, 0.45),       # C408's via to the L5 plane, on the pin-5 trace beside the cap (0.275 to VBUS_FILT L5/L6)
    ("via", "OSC_OE", -6.35, 16.75, 0.45),  # reserved: OSC_OE leaves Y401-1 boxed in on L1, drops to L6 for R402 (M7)
    # Y401's GND via between the oscillator and U401 pins 1-2; the clock runs over the oscillator's north side on L1
    ("via_pad", "GND", "Y401-2", 0.55),
    ("connect", "ECAT_CLK", ["Y401-3", "pt:-7.3,19.0,L1", "pt:-5.4,19.0,L1", "U401-1"], ["L1"], 0.2),
    # VDDIO / VDD33 pins to their caps on L1 (each cap then gets its +3V3 via to the L5 plane)
    ("connect", P3, ["U401-14", "C409-2"], ["L1"], 0.3),
    ("connect", P3, ["U401-20", "C410-2"], ["L1"], 0.3),
    ("connect", P3, ["U401-32", "C411-2"], ["L1"], 0.3),
    ("connect", P3, ["U401-37", "C412-2"], ["L1"], 0.3),
    ("connect", P3, ["U401-47", "C413-2"], ["L1"], 0.3),
    ("connect", P3, ["Y401-4", "C422-2"], ["L1"], 0.3),
    # the oscillator's clock to the LAN9252 (2 mm, on L1)
    # +3V3 vias: caps, the beads' inputs, the bulk cap, pin 7 (no cap of its own)
    ("via_pad", P3, "C409-2", 0.45), ("via_pad", P3, "C410-2", 0.45),
    ("via_pad", P3, "C411-2", 0.45), ("via_pad", P3, "C412-2", 0.45), ("via_pad", P3, "C413-2", 0.45),
    ("via_pad", P3, "C422-2", 0.45), ("via_pad", P3, "C424-2", 0.45), ("via_pad", P3, "C401-2", 0.45),
    ("via_pad", P3, "FB401-1", 0.45), ("via_pad", P3, "FB402-1", 0.45), ("via_pad", P3, "FB403-1", 0.45),
    ("via_pad", P3, "U401-7", 0.45),
    # GND: the caps' GND pads, the oscillator, U401's GND pins
    ("connect", "GND", ["C408-1", "C407-1"], ["L1"], 0.3), ("via_pad", "GND", "C409-1", 0.55), ("via_pad", "GND", "C410-1", 0.55),
    ("via_pad", "GND", "C411-1", 0.55), ("via_pad", "GND", "C412-1", 0.55), ("via_pad", "GND", "C413-1", 0.55),
    ("via_pad", "GND", "C422-1", 0.55), ("via_pad", "GND", "C424-1", 0.55), ("via_pad", "GND", "C401-1", 0.55),
    # U401's GND pins straight in to the exposed pad on L1 (under the body; the pad has 36 vias)
    ("drop_keepout", "U401"),
    ("connect", "GND", ["U401-4", "U401-65"], ["L1"], 0.25),
    ("connect", "GND", ["U401-8", "U401-65"], ["L1"], 0.25),
    ("connect", "GND", ["U401-9", "U401-65"], ["L1"], 0.25),
    ("connect", "GND", ["U401-10", "U401-65"], ["L1"], 0.25),
    ("connect", "GND", ["U401-41", "U401-65"], ["L1"], 0.25),
]
