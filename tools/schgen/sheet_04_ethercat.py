"""Sheet 04: LAN9252 two-port EtherCAT slave, magnetics, connectors, ESI EEPROM.

Values: P4 verification report (Microchip DS00001909C, schematic checklist
SC471248, EVB-LAN9252-SPI Rev A0). Port A = EtherCAT port 0 = IN (towards the
master), port B = port 1 = OUT (DS Table 14-1).
Choices not given by a source (D-016): 10k pull-down arrays on the 14 unused
GPIO inputs without internal pull-ups; 10k pull-downs on SYNC0/1 (high-Z until
the EEPROM loads); EMC line caps (checklist: optional, DNP on the EVB) omitted
for board area; chassis net tied to GND through a 1210 0 Ohm for EMI tuning.
"""

from core import Part, Sheet
from symbols_generic import CAP, RES, FB, LED, TP
from symbols_ic import LAN9252, XFMR, CMC, CONN_GH4, EEPROM, OSC4, RNET4

PATH = r"C:\Users\Public\Documents\Altium\GaN_Joint_Drive\04_EtherCAT.SchDoc"
POWER = {"+3V3": "bar", "GND": "power_ground"}
PORTS = ["ECAT_SCK", "ECAT_MOSI", "ECAT_MISO", "ECAT_CS_N", "ECAT_IRQ", "ECAT_SYNC0",
         "ECAT_SYNC1", "ECAT_RST_N"]
IO = {"ECAT_SCK": "input", "ECAT_MOSI": "input", "ECAT_MISO": "output", "ECAT_CS_N": "input",
      "ECAT_IRQ": "output", "ECAT_SYNC0": "output", "ECAT_SYNC1": "output",
      "ECAT_RST_N": "bidirectional"}
FB_MPN = {"Manufacturer": "Murata", "Manufacturer Part Number": "BLM18EG221SN1D"}


def vcap(ref, x, y, value, desc, top, bottom="GND", extra=None):
    return Part(ref, CAP, x, y, 90, value, {"Description": desc, **(extra or {})},
                {"2": top, "1": bottom}, stub=100)


def vres(ref, x, y, value, desc, top, bottom):
    return Part(ref, RES, x, y, 90, value, {"Description": desc}, {"2": top, "1": bottom}, stub=100)


def hres(ref, x, y, value, desc, a, b):
    return Part(ref, RES, x, y, 0, value, {"Description": desc}, {"1": a, "2": b}, stub=100)


def build():
    s = Sheet(PATH, POWER, PORTS, IO)
    gp_pulled = [("0", "36"), ("1", "39"), ("2", "40"), ("3", "49"), ("4", "23"), ("5", "22"),
                 ("6", "21"), ("9", "33"), ("11", "26"), ("12", "27"), ("13", "28"),
                 ("14", "30"), ("15", "31")]
    nets = {"5": "+3V3", "VDDIO": "+3V3", "51": "VDD33TXRX1", "64": "VDD33TXRX2",
            "58": "VDD33BIAS", "6": "VDDCR", "24": "VDDCR", "56": "VDD12TX", "3": "OSCVDD12",
            "7": "+3V3", "57": "RBIAS", "41": "GND", "8": "GND", "9": "GND", "10": "GND",
            "1": "ECAT_CLK", "2": None, "4": "GND", "65": "GND",
            "50": "ECAT_CS_N", "19": "ECAT_SCK", "17": "ECAT_MOSI", "13": "ECAT_MISO",
            "12": None, "35": None, "11": "ECAT_RST_N", "44": "ECAT_IRQ",
            "34": "ECAT_SYNC0", "18": "ECAT_SYNC1",
            "53": "TXPA", "52": "TXNA", "55": "RXPA", "54": "RXNA",
            "62": "TXPB", "63": "TXNB", "60": "RXPB", "61": "RXNB",
            "42": "EE_SDA", "43": "EE_SCL", "45": "RUNLED_N", "48": "LINK0", "46": "LINK1",
            "16": None, "15": None, "29": None, "25": "LAN_A1"}
    nets.update({n: f"LAN_GP{g}" for g, n in gp_pulled})
    s.add(Part("U401", LAN9252, 7600, 12600, 0, "LAN9252I/ML",
               {"Manufacturer": "Microchip", "Manufacturer Part Number": "LAN9252I/ML",
                "Description": "2-port EtherCAT slave controller, SPI PDI, 64-QFN, -40..85 C"}, nets))

    # supply filtering (SC471248 pp.12-13): one bead per analog 3.3 V pin group, one for 1.2 V TX
    for i, (out, src) in enumerate([("VDD33TXRX1", "+3V3"), ("VDD33TXRX2", "+3V3"),
                                    ("VDD33BIAS", "+3V3"), ("VDD12TX", "VDDCR")]):
        s.add(Part(f"FB{401 + i}", FB, 2000, 12600 - i * 600, 0, "220R@100MHz",
                   {**FB_MPN, "Description": "Ferrite bead 220R 2A 0603"}, {"1": src, "2": out}, stub=100))
    caps = [("C401", "10uF", "CAP 10uF 10V X7R 0805 (3V3 feed bulk)", "+3V3"),
            ("C402", "1uF", "CAP 1uF 10V X7R 0402 (bead output)", "VDD33TXRX1"),
            ("C403", "1uF", "CAP 1uF 10V X7R 0402 (bead output)", "VDD33TXRX2"),
            ("C404", "1uF", "CAP 1uF 10V X7R 0402 (bead output)", "VDD33BIAS"),
            ("C405", "1uF", "CAP 1uF 10V X7R 0402 (bead output)", "VDD12TX"),
            ("C406", "1uF", "CAP 1uF 10V X7R 0603 low ESR (VDDCR pin 6)", "VDDCR"),
            ("C407", "470pF", "CAP 470pF 50V C0G 0402 (VDDCR pin 6)", "VDDCR")]
    pins = ["VDD33 p5", "VDDIO p14", "VDDIO p20", "VDDIO p32", "VDDIO p37", "VDDIO p47",
            "VDDCR p24", "VDDCR p38", "VDD12TX p56", "VDD12TX p59", "VDD33TXRX1 p51",
            "VDD33TXRX2 p64", "VDD33BIAS p58", "OSCVDD12 p3"]
    rails = ["+3V3"] * 6 + ["VDDCR"] * 2 + ["VDD12TX"] * 2 + ["VDD33TXRX1", "VDD33TXRX2",
                                                           "VDD33BIAS", "OSCVDD12"]
    for k, (p, r) in enumerate(zip(pins, rails)):
        caps.append((f"C{408 + k}", "10nF", f"CAP 10nF 16V X7R 0402 ({p})", r))
    for k, (ref, val, desc, rail) in enumerate(caps):
        s.add(vcap(ref, 700 + (k % 11) * 600, 14900 - (k // 11) * 1500, val, desc, rail))

    # straps, bias, clock, reset, interrupt
    s.add(vres("R401", 1000, 9600, "12.1k", "RES 12.1k 1% 0402 (RBIAS)", "RBIAS", "GND"))
    s.add(Part("Y401", OSC4, 2200, 9900, 0, "25MHz",
               {"Manufacturer": "SiTime", "Manufacturer Part Number": "SiT1602BI-71-33E-25.000000",
                "Description": "Oscillator 25 MHz 3.3 V +/-20 ppm incl. aging, -40..85 C"},
               {"4": "+3V3", "1": "OSC_OE", "2": "GND", "3": "ECAT_CLK"}))
    s.add(vcap("C422", 4300, 9700, "100nF", "CAP 100nF 16V X7R 0402 (oscillator)", "+3V3"))
    s.add(vres("R402", 4900, 9700, "10k", "RES 10k 1% 0402 (OE pull-up)", "+3V3", "OSC_OE"))
    s.add(vres("R403", 1000, 7400, "10k", "RES 10k 1% 0402 (RST# pull-up)", "+3V3", "ECAT_RST_N"))
    s.add(vcap("C423", 1600, 7400, "100nF", "CAP 100nF 16V X7R 0402 (RST#)", "ECAT_RST_N"))
    s.add(vres("R404", 2200, 7400, "10k", "RES 10k 1% 0402 (IRQ pull-up, open-drain default)", "+3V3", "ECAT_IRQ"))
    s.add(vres("R405", 2800, 7400, "10k", "RES 10k 1% 0402 (SYNC0 pull-down)", "ECAT_SYNC0", "GND"))
    s.add(vres("R406", 3400, 7400, "10k", "RES 10k 1% 0402 (SYNC1 pull-down)", "ECAT_SYNC1", "GND"))
    for i, net in enumerate(["ECAT_IRQ", "ECAT_SYNC0", "ECAT_SYNC1"]):
        s.add(Part(f"TP{401 + i}", TP, 4400, 7600 - i * 300, 90, "TP",
                   {"Description": "Test pad 1.0 mm"}, {"1": net}, stub=100))

    # straps and LEDs (EVB-LAN9252-SPI R9-R12, R3, R14; RUN active-low, links active-high).
    # Each strap node: the strap resistor from above/below, the label to the left, LED path right.
    x, y = 14600, 5600
    s.add(vres("R407", x, y + 400, "10k", "RES 10k 1% 0402 (E2PSIZE = 1: 32 Kbit EEPROM)", "+3V3", "~RUNLED_N"))
    s.add(hres("R408", x + 600, y, "270", "RES 270R 1% 0402 (RUN LED)", "~RUNLED_N", "~RUN_K"))
    s.add(Part("D401", LED, x + 1200, y, 180, "Green", {"Description": "LED green 0603, EtherCAT RUN"},
               {"2": "+3V3", "1": "~RUN_K"}, stub=100))
    s.wire(s.end("R407", "1"), (x, y))
    s.wire((x - 300, y), (x, y), s.end("R408", "1"))
    s.junction(x, y)
    s.label("RUNLED_N", x - 300, y, "L")
    s.wire(s.end("R408", "2"), s.end("D401", "1"))
    for i, net in enumerate(["LINK0", "LINK1"]):
        yy = y - 1100 - i * 1300
        s.add(vres(f"R{409 + i}", x, yy - 400, "10k", "RES 10k 1% 0402 (CHIP_MODE = 0: 2-port)", "~" + net, "GND"))
        s.add(hres(f"R{411 + i}", x + 600, yy, "1k", "RES 1k 1% 0402 (link LED)", "~" + net, f"~{net}_A"))
        s.add(Part(f"D{402 + i}", LED, x + 1200, yy, 0, "Yellow",
                   {"Description": f"LED yellow 0603, port {'A' if i == 0 else 'B'} link/activity"},
                   {"2": f"~{net}_A", "1": "~GND"}, stub=100))
        s.wire(s.end(f"R{409 + i}", "2"), (x, yy))
        s.wire((x - 300, yy), (x, yy), s.end(f"R{411 + i}", "1"))
        s.junction(x, yy)
        s.label(net, x - 300, yy, "L")
        s.wire(s.end(f"R{411 + i}", "2"), s.end(f"D{402 + i}", "2"))
        s.wire(s.end(f"D{402 + i}", "1"), (x + 1600, yy))
        s.label("GND", x + 1600, yy, "D")

    # ESI EEPROM (24LC32A, address 0x50, WP low)
    s.add(Part("U402", EEPROM, 7900, 8300, 0, "24LC32AT-I/OT",
               {"Manufacturer": "Microchip", "Manufacturer Part Number": "24LC32AT-I/OT",
                "Description": "32 Kbit I2C EEPROM, EtherCAT SII"},
               {"4": "+3V3", "1": "EE_SCL", "3": "EE_SDA", "5": "GND", "2": "GND"}))
    s.add(vcap("C424", 9700, 8300, "100nF", "CAP 100nF 16V X7R 0402 (EEPROM)", "+3V3"))
    s.add(vres("R413", 10300, 8300, "4.7k", "RES 4.7k 1% 0402 (EESDA pull-up)", "+3V3", "EE_SDA"))
    s.add(vres("R414", 10900, 8300, "4.7k", "RES 4.7k 1% 0402 (EESCL pull-up)", "+3V3", "EE_SCL"))

    # unused GPIO pull-downs, 4 x 10k arrays
    gp_nets = [f"LAN_GP{g}" for g, _ in gp_pulled] + ["LAN_A1"]
    for a in range(4):
        sl = gp_nets[a * 4:(a + 1) * 4]
        nets_a = {}
        for i, (l, r) in enumerate(zip("1234", "8765")):
            if i < len(sl):
                nets_a[l], nets_a[r] = sl[i], "GND"
            else:
                nets_a[l], nets_a[r] = None, None
        s.add(Part(f"RN{401 + a}", RNET4, 7200 + a * 1700, 5400, 0, "10k",
                   {"Manufacturer": "Yageo", "Manufacturer Part Number": "YC124-JR-0710KL",
                    "Description": "Resistor array 4 x 10k 0804 (unused GPIO pull-downs)"}, nets_a, stub=100))

    # PHY ports: A = IN (J401), B = OUT (J402)
    for k, port in enumerate("AB"):
        y0 = 15600 - k * 4400
        b = 420 + 20 * k
        rail = "VDD33TXRX1" if port == "A" else "VDD33TXRX2"
        name = "IN" if port == "A" else "OUT"
        for i, line in enumerate([f"TXP{port}", f"TXN{port}", f"RXP{port}", f"RXN{port}"]):
            s.add(vres(f"R{b + i}", 12600 + i * 600, y0 - 300, "49.9", "RES 49.9R 1% 0402 (PHY pull-up)", rail, line))
        for j, (tx, p, n) in enumerate([("TX", f"TXP{port}", f"TXN{port}"), ("RX", f"RXP{port}", f"RXN{port}")]):
            yt = y0 - 1400 - j * 1300
            t = f"T{401 + 2 * k + j}"
            s.add(Part(t, XFMR, 15600, yt, 0, "SM453229-381N7Y",
                       {"Manufacturer": "Bourns", "Manufacturer Part Number": "SM453229-381N7Y",
                        "Description": f"LAN transformer, port {port} {tx}"},
                       {"1": p, "2": n, "5": rail, "6": f"{tx}{port}_CP", "3": f"{tx}{port}_CT2",
                        "7": f"{tx}{port}_CN"}, stub=100))
            s.add(Part(f"L{401 + 2 * k + j}", CMC, 17300, yt + 100, 0, "SRF2012A-801Y",
                       {"Manufacturer": "Bourns", "Manufacturer Part Number": "SRF2012A-801Y",
                        "Description": f"Common-mode choke, port {port} {tx}"},
                       # P on line 2 (pins 4-3), N on line 1 (pins 1-2): both still enter at a dotted pin
                       # on the transformer side; this order lets the cable side route on L1 (Q-024, D-044)
                       {"4": f"{tx}{port}_CP", "3": f"ECAT_{name}_{tx}+", "1": f"{tx}{port}_CN",
                        "2": f"ECAT_{name}_{tx}-"}, stub=100))
            s.add(vres(f"R{b + 4 + j}", 16400, yt - 700, "75", "RES 75R 1% 0603 (Bob-Smith)",
                       f"{tx}{port}_CT2", f"BS_{port}"))
        s.add(vcap(f"C{425 + 2 * k}", 14500, y0 - 1600, "22nF", "CAP 22nF 50V X7R 0402 (RX centre tap)", rail))
        s.add(vcap(f"C{426 + 2 * k}", 17300, y0 - 3700, "1nF 2kV", "CAP 1nF 2kV X7R 1206 (Bob-Smith)",
                   f"BS_{port}", "CHASSIS"))
        # IN (J401) is the mirror of OUT (J402), so a straight 1:1 cable joins one board's TX to the next one's RX
        # without relying on Auto-MDIX, and port A's cable side routes on L1 (Q-024, D-044)
        if port == "A":
            pins = {"1": f"ECAT_{name}_RX+", "2": f"ECAT_{name}_RX-", "3": f"ECAT_{name}_TX+", "4": f"ECAT_{name}_TX-"}
            desc = f"EtherCAT {name}: 1 RX+, 2 RX-, 3 TX+, 4 TX- (mirror of OUT, D-044)"
        else:
            pins = {"1": f"ECAT_{name}_TX+", "2": f"ECAT_{name}_TX-", "3": f"ECAT_{name}_RX+", "4": f"ECAT_{name}_RX-"}
            desc = f"EtherCAT {name}: 1 TX+, 2 TX-, 3 RX+, 4 RX-"
        s.add(Part(f"J{401 + k}", CONN_GH4, 20200, y0 - 1200, 0, "SM04B-GHS-TB",
                   {"Manufacturer": "JST", "Manufacturer Part Number": "SM04B-GHS-TB(LF)(SN)",
                    "Description": desc},
                   dict(pins, MP1=None, MP2=None)))
    s.add(Part("R460", RES, 19400, 6400, 90, "0", {"Description": "RES 0R 1210 (CHASSIS to GND, EMI tuning)"},
               {"2": "CHASSIS", "1": "GND"}, stub=100))
    return s
