"""Generic two-terminal and one-terminal symbols, drawn in the style of the
reviewer's existing library (arch2_bionic_arm_Main.SCHLIB): thin lines, pin
names and numbers hidden, electrical ends on the 100 mil grid.

Pin-number conventions (the Phase 4 footprints are drawn to match):
  diode, Schottky, LED: 1 = cathode (K), 2 = anode (A)
  polarised capacitor:  1 = positive, 2 = negative
"""

from core import Pin, Symbol


def two_pin(name, desc, des, graphics, n1="1", n2="2", name1="1", name2="2"):
    pins = [Pin(n1, name1, "Passive", -100, 0, "L", 100, False, False),
            Pin(n2, name2, "Passive", 100, 0, "R", 100, False, False)]
    return Symbol(name, desc, des, pins, graphics)


ZIGZAG = "polyline|1|1|100|0|60|0|50|-20|30|20|10|-20|-10|20|-30|-20|-50|20|-60|0|-100|0"

RES = two_pin("RES", "Resistor, generic (value, size and MPN set per instance)", "R?", [ZIGZAG])

CAP = two_pin("CAP", "Capacitor, non-polarised, generic (value, voltage, dielectric, size and MPN per instance)",
              "C?", ["line|1|1|-20|80|-20|-80", "line|1|1|20|80|20|-80",
                     "line|1|1|-100|0|-20|0", "line|1|1|20|0|100|0"])

CAP_POL = two_pin("CAP_POL", "Capacitor, polarised (pin 1 positive)", "C?",
                  ["line|1|1|-20|80|-20|-80",
                   "polyline|1|1|35|80|22|40|18|0|22|-40|35|-80",
                   "line|1|1|-100|0|-20|0", "line|1|1|18|0|100|0",
                   "line|1|1|-75|60|-45|60", "line|1|1|-60|75|-60|45"],
                  name1="+", name2="-")

IND = two_pin("IND", "Inductor, generic", "L?",
              ["arc|1|1|-75|0|25|0|180", "arc|1|1|-25|0|25|0|180",
               "arc|1|1|25|0|25|0|180", "arc|1|1|75|0|25|0|180"])

FB = two_pin("FB", "Ferrite bead", "FB?",
             ["rectangle|1|1|1|-60|30|60|-30", "line|1|1|-100|0|-60|0", "line|1|1|60|0|100|0"])

D = two_pin("DIODE", "Diode (pin 1 cathode, pin 2 anode)", "D?",
            ["polygon|1|1|0|-40|40|-40|-40|40|0", "line|1|1|40|40|40|-40",
             "line|1|1|-100|0|-40|0", "line|1|1|40|0|100|0"],
            n1="2", n2="1", name1="A", name2="K")

D_SCHOTTKY = two_pin("DIODE_SCHOTTKY", "Schottky diode (pin 1 cathode, pin 2 anode)", "D?",
                     ["polygon|1|1|0|-40|40|-40|-40|40|0",
                      "polyline|1|1|25|25|25|40|40|40|40|-40|55|-40|55|-25",
                      "line|1|1|-100|0|-40|0", "line|1|1|40|0|100|0"],
                     n1="2", n2="1", name1="A", name2="K")

TVS_BI = two_pin("TVS_BIDIR", "Bidirectional TVS diode", "D?",
                 ["polygon|1|1|0|-60|40|-60|-40|0|0", "polygon|1|1|0|60|40|60|-40|0|0",
                  "polyline|1|1|-15|40|0|40|0|-40|15|-40",
                  "line|1|1|-100|0|-60|0", "line|1|1|60|0|100|0"])

LED = two_pin("LED", "LED (pin 1 cathode, pin 2 anode)", "D?",
              ["polygon|1|1|0|-40|40|-40|-40|40|0", "line|1|1|40|40|40|-40",
               "line|1|1|-100|0|-40|0", "line|1|1|40|0|100|0",
               "line|1|1|0|50|25|85", "polyline|1|1|10|85|25|85|25|70",
               "line|1|1|30|50|55|85", "polyline|1|1|40|85|55|85|55|70"],
              n1="2", n2="1", name1="A", name2="K")

NTC = two_pin("NTC", "NTC thermistor", "RT?",
              [ZIGZAG, "polyline|1|1|-70|-50|-40|-50|60|50", "label|1|65|35|t"])


def one_pin(name, desc, des, graphics):
    return Symbol(name, desc, des, [Pin("1", "1", "Passive", 0, 0, "D", 100, False, False)],
                  graphics)


TP = one_pin("TP", "Test point (bare pad)", "TP?", ["ellipse|1|1|0|0|30|30|30"])

PAD = one_pin("WIRE_PAD", "Plated hole for soldering a wire directly", "J?",
              ["ellipse|1|1|0|0|40|40|40", "ellipse|1|1|0|0|40|18|18"])

# 4-terminal (Kelvin) shunt. The manufacturer gives no terminal numbers (Vishay doc 30189);
# this project defines 1/2 = force (current) pads, 3/4 = sense pads, with 3 next to 1 and
# 4 next to 2. The Phase 4 footprint is drawn to this numbering.
SHUNT4 = Symbol(
    "SHUNT_4T", "Current-sense resistor, 4-terminal Kelvin (1/2 force, 3/4 sense)", "R?",
    [Pin("1", "F1", "Passive", -100, 0, "L", 100, False, False),
     Pin("2", "F2", "Passive", 100, 0, "R", 100, False, False),
     Pin("3", "S1", "Passive", -100, -40, "D", 160, False, False),
     Pin("4", "S2", "Passive", 100, -40, "D", 160, False, False)],
    ["rectangle|1|1|0|-60|25|60|-25", "line|1|1|-100|0|-60|0", "line|1|1|60|0|100|0",
     "line|1|1|-100|0|-100|-40", "line|1|1|100|0|100|-40"])

GENERIC = [RES, CAP, CAP_POL, IND, FB, D, D_SCHOTTKY, TVS_BI, LED, NTC, TP, PAD, SHUNT4]


import core as _core  # noqa: E402
_core.TP_SYMBOL[:] = [TP]
