"""M7 stage 1 rework (D-047/D-048), shared by the stage task files.
- TLV9024 channel swap (SNOSDA3H Table 4-3 pin roles: IN+ 4/6/8/11, IN- 2/5/7/9; outputs wired-OR):
  U205 ch1 = U low window (IN- TH_LO, IN+ AMP_U), ch2 = U high (IN- AMP_U, IN+ TH_HI), ch3 = V low, ch4 = V high;
  U206 ch1 = bus OC (IN- AMP_IBUS, IN+ TH_IBUS), ch2 = bus OV (IN- VBUS_SNS, IN+ TH_OV), ch3 = W low, ch4 = W high.
  Each AMP pair lands on adjacent corner pins; U206's AMP_W corner and TH_HI face C211 and the east.
- U205 0.45 mm north (a via row under its bottom pins, above the band), U206 0.15 mm north (a via row between them).
- the +3V3 ring and trunk on L3 round U205, its vias and stubs go: +3V3 comes from the L5 plane (now under them).
- the +3V3A west link on L3 (y -8.4 across the band) goes: U204's feed drops down the west edge instead."""
QFN = [("1", -1.4, 0.75, 0.6, 0.24), ("2", -1.4, 0.25, 0.6, 0.24), ("3", -1.4, -0.25, 0.6, 0.24), ("4", -1.4, -0.75, 0.6, 0.24),
       ("5", -0.75, -1.4, 0.24, 0.6), ("6", -0.25, -1.4, 0.24, 0.6), ("7", 0.25, -1.4, 0.24, 0.6), ("8", 0.75, -1.4, 0.24, 0.6),
       ("9", 1.4, -0.75, 0.6, 0.24), ("10", 1.4, -0.25, 0.6, 0.24), ("11", 1.4, 0.25, 0.6, 0.24), ("12", 1.4, 0.75, 0.6, 0.24),
       ("13", 0.75, 1.4, 0.24, 0.6), ("14", 0.25, 1.4, 0.24, 0.6), ("15", -0.25, 1.4, 0.24, 0.6), ("16", -0.75, 1.4, 0.24, 0.6),
       ("17", 0.0, 0.0, 1.68, 1.68)]
NETS_U205 = {"1": "+3V3", "2": "TH_LO", "3": "GND", "4": "AMP_U", "5": "AMP_U", "6": "TH_HI", "7": "TH_LO", "8": "AMP_V",
             "9": "AMP_V", "10": "GND", "11": "TH_HI", "12": "GND", "13": "FAULT_N", "14": "FAULT_N", "15": "FAULT_N",
             "16": "FAULT_N", "17": "GND"}
NETS_U206 = {"1": "+3V3", "2": "AMP_IBUS", "3": "GND", "4": "TH_IBUS", "5": "VBUS_SNS", "6": "TH_OV", "7": "TH_LO", "8": "AMP_W",
             "9": "AMP_W", "10": "GND", "11": "TH_HI", "12": "GND", "13": "FAULT_N", "14": "FAULT_N", "15": "FAULT_N",
             "16": "FAULT_N", "17": "GND"}
U205_AT, U206_AT = (5.0, -2.55), (5.0, 1.65)
pads = lambda nets: [(n, nets[n], dx, dy, w, h) for n, dx, dy, w, h in QFN]

REWORK = [
    # +3V3 ring/trunk on L3 round U205 (to FB601-1 and R216-1; their vias stay), U206's feed to C210, stubs, vias
    ("delete", "+3V3", "L3", (2.5, -14.9, 7.8, -0.7)),
    ("delete", "+3V3", "L3", (2.6, 2.4, 5.5, 4.5)),
    ("delete", "+3V3", "L1", (2.5, -3.1, 3.9, -1.9)),
    ("delete", "+3V3", "L1", (6.6, -2.1, 7.9, -0.7)),
    ("delete", "+3V3", "L1", (2.6, 1.9, 3.9, 3.1)),
    ("delete", "+3V3", "L6", (2.6, -4.25, 3.1, -2.5)),
    ("delete", "+3V3", "L6", (3.9, -2.2, 7.2, -0.7)),
    ("delvia", "+3V3", 2.85, -2.75), ("delvia", "+3V3", 6.9, -1.0), ("delvia", "+3V3", 2.95, 2.75),
    # the comparators' own stubs and vias (re-made below for the new positions)
    ("delete", "GND", "L1", (3.3, -3.6, 6.7, -1.9)), ("delete", "FAULT_N", "L1", (2.9, -1.9, 6.1, -0.65)),
    ("delete", "GND", "L1", (3.3, 0.9, 6.7, 2.6)), ("delete", "FAULT_N", "L1", (3.9, 2.6, 6.9, 3.75)),
    ("delvia", "GND", 4.6, -3.0), ("delvia", "GND", 5.4, -3.0), ("delvia", "FAULT_N", 3.2, -0.95),
    ("delvia", "GND", 4.6, 1.5), ("delvia", "GND", 5.4, 1.5), ("delvia", "FAULT_N", 6.6, 3.45),
    # +3V3A west link across the band
    ("delete", "+3V3A", "L3", (-14.4, -12.8, 5.25, -8.1)),
    ("move", "U205", U205_AT[0], U205_AT[1], 0, pads(NETS_U205)),
    ("move", "U206", U206_AT[0], U206_AT[1], 0, pads(NETS_U206)),
]
