TASKS = [
    # VDD33BIAS: down from its via, east at y 17.2 to C420, down the east side to FB403 and C404
    ("connect", "VDD33BIAS", ["via (-0.75,18.85)", "pt:-0.75,17.2,L6", "pt:6.9,17.2,L6", "C420-2"], ["L1", "L6"], 0.3),
    ("connect", "VDD33BIAS", ["C420-2", "pt:7.8,16.5,L6", "pt:7.8,12.4,L6", "FB403-2"], ["L1", "L6"], 0.3),
    ("connect", "VDD33BIAS", ["FB403-2", "pt:7.8,11.4,L6", "pt:7.8,8.3,L6", "C404-2"], ["L1", "L6"], 0.3),
    # VDD12TX: pins joined above BIAS's via; east branch at y 17.9 to C416; west branch to C417;
    # C416 to FB404's output and C405 on L1
    ("connect", "VDD12TX", ["via (0.25,19.55)", "via (-1.0,19.45)"], ["L6"], 0.3),
    ("connect", "VDD12TX", ["via (0.25,19.55)", "pt:0.25,17.9,L6", "pt:6.3,17.9,L6", "C416-2"], ["L1", "L6"], 0.3),
    ("connect", "VDD12TX", ["via (-1.0,19.45)", "pt:-1.2,18.3,L6", "C417-2"], ["L1", "L6"], 0.2),
    ("connect", "VDD12TX", ["C416-2", "FB404-2"], ["L1", "L6"], 0.3),
    ("connect", "VDD12TX", ["FB404-2", "C405-2"], ["L1", "L6"], 0.3),
    ("connect", "OSCVDD12", ["U401-3", "C421-2"], ["L1", "L6"], 0.3),
    ("via_pad", "GND", "C416-1", 0.55),
    ("via_pad", "GND", "C417-1", 0.55),
    ("via_pad", "GND", "C405-1", 0.55),
    ("via_pad", "GND", "C420-1", 0.55),
    ("via_pad", "GND", "C404-1", 0.55),
    ("via_pad", "GND", "C421-1", 0.55),
]
