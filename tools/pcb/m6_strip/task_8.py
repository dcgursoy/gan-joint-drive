"""M6 (8/n): GND for C427 (RX-B centre-tap cap) and C419 (pin 64's cap): both GND pads sit in the via shadow of the
port-B L3 lanes, so they reach existing GND vias on L1 instead of getting their own."""
TASKS = [
    ("connect", "GND", ["C427-1", "C403-1"], ["L1"], 0.25),
    ("connect", "GND", ["C419-1", "Y401-2"], ["L1"], 0.25),
]
