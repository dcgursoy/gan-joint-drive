"""Sheet 02: current sensing, bus voltage, hardware overcurrent / overvoltage.

Design values: docs/design_log.md C-005 (shunt and gain), C-006 (thresholds).
Positive current = flowing out of the half bridge into the motor (IN+ on the
switch-node side of each shunt), and into the board on the bus shunt.
"""

from core import Part, Sheet
from symbols_generic import CAP, RES, TP  # noqa: F401 (TP via Sheet.tp_on)
from symbols_ic import INA241, TLV9024

PATH = r"C:\Users\Public\Documents\Altium\GaN_Joint_Drive\02_Current_Sensing.SchDoc"
POWER = {"+3V3": "bar", "+3V3A": "bar", "GND": "power_ground", "VBUS": "bar"}
PORTS = ["ISNS_U_P", "ISNS_U_N", "ISNS_V_P", "ISNS_V_N", "ISNS_W_P", "ISNS_W_N",
         "ISNS_BUS_P", "ISNS_BUS_N", "ADC_IU", "ADC_IV", "ADC_IW", "ADC_IBUS", "ADC_VBUS",
         "FAULT_N"]
IO = {n: "input" for n in PORTS if n.startswith("ISNS")}
IO.update({n: "output" for n in PORTS if n.startswith("ADC")})
IO["FAULT_N"] = "bidirectional"


def cap(ref, x, y, value, desc, top, bottom="GND", rot=90):
    return Part(ref, CAP, x, y, rot, value, {"Description": desc}, {"2": top, "1": bottom}, stub=100)


def res(ref, x, y, value, desc, a, b, rot=0):
    return Part(ref, RES, x, y, rot, value, {"Description": desc}, {"1": a, "2": b}, stub=100)


def tp(ref, x, y, net):
    return Part(ref, TP, x, y, 90, "TP", {"Description": "Test pad 1.0 mm"}, {"1": net}, stub=100)


def build():
    s = Sheet(PATH, POWER, PORTS, IO)
    amps = [("U201", "U", "ISNS_U_P", "ISNS_U_N", "AMP_U", "ADC_IU"),
            ("U202", "V", "ISNS_V_P", "ISNS_V_N", "AMP_V", "ADC_IV"),
            ("U203", "W", "ISNS_W_P", "ISNS_W_N", "AMP_W", "ADC_IW"),
            ("U204", "BUS", "ISNS_BUS_P", "ISNS_BUS_N", "AMP_IBUS", "ADC_IBUS")]
    for i, (ref, ph, inp, inn, amp, adc) in enumerate(amps):
        x0, y0 = 2200 + i * 4800, 14800
        n = 201 + i
        s.add(Part(ref, INA241, x0, y0, 0, "INA241A1IDDFR",
                   {"Manufacturer": "Texas Instruments", "Manufacturer Part Number": "INA241A1IDDFR",
                    "Description": f"Current-sense amp 10 V/V, phase {ph}"},
                   {"8": inp, "1": inn, "7": "+3V3A", "3": "GND", "6": "+3V3A", "2": "GND",
                    "4": "GND", "5": "~" + amp}))
        s.add(cap(f"C{n}", x0 - 600, y0 + 500, "100nF", "CAP 100nF 16V X7R 0402", "+3V3A"))
        # OUT -> AMP tap (to the comparators) -> 150R isolation -> 2.2nF filter -> port
        # (C-005: ~480 kHz; INA241 max 1 nF direct load)
        s.add(Part(f"R{n}", RES, x0 + 1600, y0 - 300, 0, "150", {"Description": "RES 150R 1% 0402"},
                   {"1": "~" + amp, "2": "~" + adc}))
        s.add(cap(f"C{n + 4}", x0 + 2100, y0 - 700, "2.2nF", "CAP 2.2nF 50V C0G 0402", "~" + adc))
        yo = y0 - 300
        s.wire(s.end(ref, "5"), (x0 + 1200, yo), s.end(f"R{n}", "1"))
        s.tap(amp, x0 + 1200, yo, "D", 200)
        s.wire(s.end(f"R{n}", "2"), (x0 + 2100, yo), (x0 + 2400, yo), (x0 + 2700, yo))
        s.wire(s.end(f"C{n + 4}", "2"), (x0 + 2100, yo))
        s.junction(x0 + 2100, yo)
        # D-050: the ADC test pads TP201..TP204 are gone; probe the filter cap C{n + 4} instead
        s.label(adc, x0 + 2700, yo, "R")

    # comparators: window per phase, bus OC, bus OV. Output low = fault.
    s.add(Part("U205", TLV9024, 2200, 9600, 0, "TLV9024RTER",
               {"Manufacturer": "Texas Instruments", "Manufacturer Part Number": "TLV9024RTER",
                "Description": "Quad comparator, open-drain: phase U and V windows"},
               # D-048: channels reassigned so each AMP pair sits on adjacent corner pins (same polarities)
               {"4": "AMP_U", "2": "TH_LO", "6": "TH_HI", "5": "AMP_U",
                "8": "AMP_V", "7": "TH_LO", "11": "TH_HI", "9": "AMP_V",
                "16": "FAULT_N", "15": "FAULT_N", "14": "FAULT_N", "13": "FAULT_N",
                "1": "+3V3", "12": "GND", "17": "GND", "3": "GND", "10": "GND"}))
    s.add(Part("U206", TLV9024, 8200, 9600, 0, "TLV9024RTER",
               {"Manufacturer": "Texas Instruments", "Manufacturer Part Number": "TLV9024RTER",
                "Description": "Quad comparator, open-drain: phase W window, bus OC, bus OV"},
               # D-048: ch1 bus OC, ch2 bus OV, ch3 W low, ch4 W high
               {"4": "TH_IBUS", "2": "AMP_IBUS", "6": "TH_OV", "5": "VBUS_SNS",
                "8": "AMP_W", "7": "TH_LO", "11": "TH_HI", "9": "AMP_W",
                "16": "FAULT_N", "15": "FAULT_N", "14": "FAULT_N", "13": "FAULT_N",
                "1": "+3V3", "12": "GND", "17": "GND", "3": "GND", "10": "GND"}))
    s.add(cap("C209", 4100, 10100, "100nF", "CAP 100nF 16V X7R 0402", "+3V3"))
    s.add(cap("C210", 10100, 10100, "100nF", "CAP 100nF 16V X7R 0402", "+3V3"))
    s.add(res("R216", 13600, 9300, "4.7k", "RES 4.7k 1% 0402", "+3V3", "FAULT_N"))
    s.add(tp("TP205", 14400, 8800, "FAULT_N"))

    # threshold dividers from the analog rail (ratiometric with the INA241 zero);
    # each node: junction, filter cap hanging down, label at the end of the tap
    def node_cap(net, x, y, ref, val="100nF"):
        s.wire((x, y), (x + 400, y), (x + 700, y))
        s.junction(x, y)
        s.junction(x + 400, y)
        s.add(cap(ref, x + 400, y - 400, val, "CAP 100nF 16V X7R 0402", "~" + net))
        s.wire(s.end(ref, "2"), (x + 400, y))
        s.label(net, x + 700, y, "R")

    r = lambda ref, val, desc: dict(ref=ref, sym=RES, value=val, params={"Description": desc})
    n1, n2 = s.vchain(15400, 10400, [r("R209", "7.5k", "RES 7.5k 0.1% 0402"), r("R210", "10k", "RES 10k 0.1% 0402"),
                                     r("R211", "7.5k", "RES 7.5k 0.1% 0402")],
                      ["+3V3A", "TH_HI", "TH_LO", "GND"], pitch=1000, tap=None)
    node_cap("TH_HI", n1[1], n1[2], "C211")
    node_cap("TH_LO", n2[1], n2[2], "C212")
    (n3,) = s.vchain(17600, 10400, [r("R212", "10k", "RES 10k 0.1% 0402"), r("R213", "20k", "RES 20k 0.1% 0402")],
                     ["+3V3A", "TH_IBUS", "GND"], pitch=1000, tap=None)
    node_cap("TH_IBUS", n3[1], n3[2], "C213")
    (n4,) = s.vchain(19600, 10400, [r("R214", "2.05k", "RES 2.05k 0.1% 0402"), r("R215", "7.5k", "RES 7.5k 0.1% 0402")],
                     ["+3V3A", "TH_OV", "GND"], pitch=1000, tap=None)
    node_cap("TH_OV", n4[1], n4[2], "C214")

    # bus voltage divider: 2 x 49.9k (0805, 150 V working each) over 4.53k, VBUS on top
    _, (_, x, yb) = s.vchain(2600, 5800, [r("R217", "49.9k", "RES 49.9k 0.1% 0805 150V"),
                                          r("R218", "49.9k", "RES 49.9k 0.1% 0805 150V"),
                                          r("R219", "4.53k", "RES 4.53k 0.1% 0402")],
                             ["VBUS", "VBUS_MID", "VBUS_SNS", "GND"], pitch=1000, tap=None)
    s.add(Part("C215", CAP, x + 400, yb - 400, 90, "1nF", {"Description": "CAP 1nF 50V C0G 0402"},
               {"2": "~VBUS_SNS", "1": "GND"}, stub=100))
    s.add(Part("R220", RES, x + 1400, yb, 0, "0", {"Description": "RES 0R 0402 (VBUS_SNS to ADC)"},
               {"1": "~VBUS_SNS", "2": "~ADC_VBUS"}, stub=100))
    s.wire((x, yb), (x + 400, yb), (x + 800, yb), s.end("R220", "1"))
    s.junction(x, yb)
    s.junction(x + 400, yb)
    s.junction(x + 800, yb)
    s.wire(s.end("C215", "2"), (x + 400, yb))
    s.wire((x + 800, yb), (x + 800, yb - 400))
    s.label("VBUS_SNS", x + 800, yb - 400, "D")
    s.wire(s.end("R220", "2"), (x + 1900, yb))
    s.label("ADC_VBUS", x + 1900, yb, "R")
    return s
