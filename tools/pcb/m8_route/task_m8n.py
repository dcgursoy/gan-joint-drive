"""M8 part 2a (D-053): U601's GND spine split (pins 6/7 and pin 10 get their own vias; the threshold parts their own), then
U601's signal pins."""
A5 = ["L1", "L3", "L5", "L6"]
W = 0.15
TASKS = [
    ("delete", "GND", "L1", (-27.2, 17.2, -24.15, 23.1)),
    ("delvia", "GND", -25.4, 18.05),
    ("trk", "GND", "L1", [(-24.2, 19.3), (-25.2, 19.3)], 0.3), ("trk", "GND", "L1", [(-24.2, 18.8), (-25.2, 18.8)], 0.3),
    ("via", "GND", -25.4, 19.05, 0.45),
    ("trk", "GND", "L1", [(-24.2, 17.3), (-25.2, 17.3)], 0.3),
    ("via", "GND", -25.4, 17.1, 0.45),
    ("via_pad", "GND", "R604-1", 0.45), ("via_pad", "GND", "R608-1", 0.45),
    ("via_pad", "GND", "R606-1", 0.45), ("via_pad", "GND", "C602-1", 0.45),
    ("connect", "PWR_FLT_N", ["U601-5", "pt:-25.45,19.8,L1", "pt:-25.45,19.8,L6", "TP603-1", "R607-1"], A5, W),
    ("connect", "INP_TPS", ["U601-3", "R606-2", "R605-1"], A5, W),
    ("connect", "OV_SNS", ["U601-2", "R603-1", "R604-2"], A5, W),
    ("connect", "EN_UV", ["U601-1", "R603-2", "R602-1"], A5, W),
    ("connect", "ISCP", ["U601-8", "R608-2"], A5, W),
    ("connect", "TMR", ["U601-9", "C602-2"], A5, W),
    ("connect", "PWR_FLT_GD", ["U601-4", "TP604-1", "R614-1"], A5, W),
    ("connect", "NetD302_2", ["R303-2", "D302-2"], A5, W),
    ("connect", "NetD301_2", ["R302-2", "D301-2"], A5, W),
    ("connect", "NetD303_2", ["R304-2", "D303-2"], A5, W),
    ("connect", "CHASSIS", ["R460-2", "C428-1", "C426-1"], ["L1"], 0.3),
    ("connect", "LINK1_A", ["R412-2", "D403-2"], A5, W),
]
