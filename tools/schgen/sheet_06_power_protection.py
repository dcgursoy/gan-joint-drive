"""Sheet 06: input protection, bus sensing shunt, bulk + filter, supplies,
temperature inputs, brake chopper (DNP).

Values: P5 verification report (TI SNVSBB3A LM5163, SLVSDV6C TPS62821,
SLUSEZ1B TPS48000-Q1, Infineon ISC022N10NM6 Rev 2.1, Littelfuse SMDJ60CA,
Wurth 7443330047, TDK SPM7054VC-470M-D, Murata DFE201610E-R47M, BLM18KG601SN1D),
TI SLUSBQ0C (UCC27517A). Design log D-012, D-017, D-018, C-008.

Drawing: the power path and every local node are drawn as wires (pins with a
'~' net get no stub; Sheet.wire/tap join them). Net labels are used only for
nets that run to another block of this sheet, ports for nets that leave it.
"""

from core import Part, Sheet
from symbols_generic import CAP, CAP_POL, RES, IND, FB, TVS_BI, D_SCHOTTKY, LED, NTC, TP, PAD, SHUNT4
from symbols_ic import TPS48000, NMOS_TSON8, LM5163, TPS62821, UCC27517A, EPC2367, CONN_GH2

PATH = r"C:\Users\Public\Documents\Altium\GaN_Joint_Drive\06_Power_Protection.SchDoc"
POWER = {"VBUS": "bar", "+5V": "bar", "+3V3": "bar", "+3V3A": "bar", "GND": "power_ground"}
PORTS = ["ISNS_BUS_P", "ISNS_BUS_N", "ADC_NTC_BRD", "ADC_NTC_MOT", "BRAKE_PWM"]
IO = {"ISNS_BUS_P": "output", "ISNS_BUS_N": "output", "ADC_NTC_BRD": "output",
      "ADC_NTC_MOT": "output", "BRAKE_PWM": "input"}
DNP = {"Fitted": "DNP (brake chopper option, D-004)"}


def cap(ref, value, desc, extra=None):
    return dict(ref=ref, sym=CAP, value=value, params={"Description": desc, **(extra or {})})


def res(ref, value, desc, extra=None):
    return dict(ref=ref, sym=RES, value=value, params={"Description": desc, **(extra or {})})


def vpart(s, spec, x, y, top, bottom, rot=90, stub=100):
    """A two-pin part standing vertically: pin 2 on top, pin 1 below (rotation 90)."""
    return s.add(Part(spec["ref"], spec["sym"], x, y, rot, spec["value"], spec["params"],
                      {"2": top, "1": bottom}, stub=stub))


def hpart(s, spec, x, y, left, right, stub=100):
    return s.add(Part(spec["ref"], spec["sym"], x, y, 0, spec["value"], spec["params"],
                      {"1": left, "2": right}, stub=stub))


def build():
    s = Sheet(PATH, POWER, PORTS, IO)

    # ================= A: input power path, rail at y = 14800 =================
    y = 14800
    s.add(Part("J601", PAD, 800, y, 90, "VIN+", {"Description": "48 V input wire, plated hole for AWG14"},
               {"1": "~VIN_RAW"}))
    s.add(Part("J602", PAD, 800, 13800, 90, "VIN-", {"Description": "Input ground wire, plated hole for AWG14"},
               {"1": "~GND"}))
    s.add(Part("D601", TVS_BI, 1700, 14300, 90, "SMDJ60CA",
               {"Manufacturer": "Littelfuse", "Manufacturer Part Number": "SMDJ60CA",
                "Description": "TVS 3 kW bidirectional, VRWM 60 V, VC 96.8 V @ 31 A (fallback SMCJ60CA)"},
               {"2": "~VIN_RAW", "1": "~GND"}))
    fet = {"Manufacturer": "Infineon", "Manufacturer Part Number": "ISC022N10NM6ATMA1"}
    s.add(Part("Q601", NMOS_TSON8, 3600, 14700, 90, "ISC022N10NM6",
               {**fet, "Description": "100 V 2.24 mOhm, input FET (blocks reverse polarity)"},
               {"5": "~VIN_RAW", "1": "~SRC_PROT", "4": "G_Q601"}))
    s.add(Part("Q602", NMOS_TSON8, 4600, 14900, 270, "ISC022N10NM6",
               {**fet, "Description": "100 V 2.24 mOhm, back-to-back FET (inrush, bidirectional when on)"},
               {"5": "~VBUS_IN", "1": "~SRC_PROT", "4": "G_Q602"}))
    s.add(Part("R613", SHUNT4, 5800, y, 0, "1m",
               {"Manufacturer": "Vishay Dale", "Manufacturer Part Number": "WSK12161L000FEA",
                "Description": "Bus shunt 1 mOhm 1% 3 W 4-terminal 1216"},
               {"1": "~VBUS_IN", "2": "~VBUS_FILT", "3": "~ISNS_BUS_P", "4": "~ISNS_BUS_N"}))
    s.add(Part("C606", CAP_POL, 8200, 14300, 270, "22uF 100V",
               {"Manufacturer": "Wurth Elektronik", "Manufacturer Part Number": "875575957003",
                "Description": "Hybrid polymer 22 uF 100 V 10x10.5 mm, 1.5 A ripple (bulk, damping)"},
               {"1": "~VBUS_FILT", "2": "GND"}, stub=100))
    s.add(Part("L601", IND, 9200, y, 0, "0.47uH",
               {"Manufacturer": "Wurth Elektronik", "Manufacturer Part Number": "7443330047",
                "Description": "Input filter 0.47 uH 1.85 mOhm 31.3 A (C-002)"},
               {"1": "~VBUS_FILT", "2": "~VBUS"}))
    # VIN_RAW: J601 - D601 - TP602 - tap - Q601 drain
    s.wire(s.end("J601", "1"), (1700, y), (2400, y), (2900, y), s.end("Q601", "5"))
    s.wire(s.end("D601", "2"), (1700, y))
    s.junction(1700, y)
    s.tp_on("TP602", 2400, y, "VIN_RAW", "Test pad 1.0 mm, VIN_RAW")
    s.tap("VIN_RAW", 2900, y, "D", 200)
    # ground return J602 - D601
    s.wire(s.end("J602", "1"), (1700, 13800))
    s.wire(s.end("D601", "1"), (1700, 13800))
    s.label("GND", 1700, 13800, "D")
    # SRC_PROT between the FETs, VBUS_IN to the shunt
    s.wire(s.end("Q601", "1"), (4100, y), s.end("Q602", "1"))
    s.tap("SRC_PROT", 4100, y, "D", 200)
    s.wire(s.end("Q602", "5"), s.end("R613", "1"))
    # Kelvin sense to the ports
    s.wire(s.end("R613", "4"), (5900, 14300), (6300, 14300))
    s.label("ISNS_BUS_N", 6300, 14300, "R")
    s.wire(s.end("R613", "3"), (5700, 14000), (6300, 14000))
    s.label("ISNS_BUS_P", 6300, 14000, "R")
    # VBUS_FILT: shunt - tap - C606 - L601
    s.wire(s.end("R613", "2"), (7600, y), (8200, y), s.end("L601", "1"))
    s.tap("VBUS_FILT", 7600, y, "D", 200)
    s.wire(s.end("C606", "1"), (8200, y))
    s.junction(8200, y)
    # VBUS out
    s.wire(s.end("L601", "2"), (9900, y), (10500, y))
    s.tp_on("TP601", 9900, y, "VBUS", "Test pad 1.0 mm, VBUS")
    s.label("VBUS", 10500, y, "R")

    # ================= B: TPS48000-Q1 smart high-side driver =================
    s.add(Part("U601", TPS48000, 5600, 12800, 0, "TPS48000QDGXRQ1",
               {"Manufacturer": "Texas Instruments", "Manufacturer Part Number": "TPS48000QDGXRQ1",
                "Description": "Smart high-side driver: reverse polarity, inrush, short circuit"},
               {"20": "VS_TPS", "1": "EN_UV", "2": "OV_SNS", "3": "INP_TPS", "8": "ISCP", "9": "TMR",
                "7": "GND", "10": "GND", "6": "GND", "11": None, "19": None,
                "18": "VIN_RAW", "17": "SRC_PROT", "12": "BST_TPS", "15": "PU_TPS", "14": "GATE_PROT",
                "13": "SRC_PROT", "5": "PWR_FLT_N", "4": "PWR_FLT_GD"}))
    # VS: 100 R series + 100 nF
    hpart(s, res("R601", "100", "RES 100R 1% 0603 (VS series)"), 1400, 12700, "VIN_RAW", "~VS_TPS")
    vpart(s, cap("C601", "100nF", "CAP 100nF 100V X7R 0805 (VS)"), 2000, 12300, "~VS_TPS", "GND")
    s.wire(s.end("R601", "2"), (2000, 12700), (2400, 12700))
    s.wire(s.end("C601", "2"), (2000, 12700))
    s.junction(2000, 12700)
    s.label("VS_TPS", 2400, 12700, "R")
    # EN/UVLO and OV ladder, INP divider
    s.vchain(3000, 12500,
           [res("R602", "475k", "RES 475k 1% 0805 >=100 V (UVLO/OV top)"),
            res("R603", "49.9k", "RES 49.9k 1% 0402 (UVLO/OV mid)"),
            res("R604", "9.53k", "RES 9.53k 1% 0402 (OV bottom: opens > 65.6 V)")],
           ["VIN_RAW", "EN_UV", "OV_SNS", "GND"])
    s.vchain(3800, 12500,
           [res("R605", "300k", "RES 300k 1% 0805 >=100 V (INP top)"),
            res("R606", "100k", "RES 100k 1% 0402 (INP bottom)")],
           ["VIN_RAW", "INP_TPS", "GND"])
    vpart(s, res("R608", "140k", "RES 140k 1% 0402 (ISCP: 75-237 A via Q601 VDS)"), 4400, 10400, "ISCP", "GND")
    vpart(s, cap("C602", "3.9nF", "CAP 3.9nF 50V C0G 0402 (TMR: 49 us, 88 ms retry)"), 4900, 10400, "TMR", "GND")
    # BST and SRC capacitors
    vpart(s, cap("C603", "330nF", "CAP 330nF 50V X7R 0603 (BST-SRC)"), 8600, 12500, "BST_TPS", "SRC_PROT")
    vpart(s, cap("C604", "22nF", "CAP 22nF 100V X7R 0603 (SRC, ROC minimum)"), 9200, 11700, "SRC_PROT", "GND")
    # gate network: PU -> R609 -> GATE_PROT bus -> R611/R612 to the gates, R610 + C605 slew
    hpart(s, res("R609", "100k", "RES 100k 1% 0402 (PU to gate: inrush slew)"), 10200, 12900, "PU_TPS", "~GATE_PROT")
    hpart(s, res("R611", "0", "RES 0R 0402 (Q601 gate)"), 11200, 12300, "~GATE_PROT", "G_Q601")
    hpart(s, res("R612", "0", "RES 0R 0402 (Q602 gate)"), 11200, 11900, "~GATE_PROT", "G_Q602")
    hpart(s, res("R610", "10", "RES 10R 1% 0402 (gate RC)"), 11200, 11500, "~GATE_PROT", "~RC_G")
    vpart(s, cap("C605", "8.2nF", "CAP 8.2nF 250V X7R 0805 (gate slew, 0.5 A inrush)"), 11800, 11100, "~RC_G", "GND")
    s.wire(s.end("R609", "2"), (10600, 12900), (10600, 12700), (10600, 12300), (10600, 11900), (10600, 11500),
           s.end("R610", "1"))
    s.tap("GATE_PROT", 10600, 12700, "R", 300)
    s.wire((10600, 12300), s.end("R611", "1"))
    s.junction(10600, 12300)
    s.wire((10600, 11900), s.end("R612", "1"))
    s.junction(10600, 11900)
    s.wire(s.end("R610", "2"), (11800, 11500), s.end("C605", "2"))
    # fault pull-ups with test pads
    for ref, tpref, x, net, desc in (("R607", "TP603", 7600, "PWR_FLT_N", "RES 10k 1% 0402 (FLT pull-up)"),
                                     ("R614", "TP604", 8800, "PWR_FLT_GD", "RES 10k 1% 0402 (FLT_GD pull-up)")):
        vpart(s, res(ref, "10k", desc), x, 10900, "+3V3", "~" + net)
        s.add(Part(tpref, TP, x + 300, 10600, 270, "TP", {"Description": f"Test pad 1.0 mm, {net}"},
                   {"1": "~" + net}))
        s.wire(s.end(ref, "1"), (x, 10600), (x, 10400))
        s.wire((x, 10600), s.end(tpref, "1"))
        s.junction(x, 10600)
        s.label(net, x, 10400, "D")

    # ================= C: LM5163 48 V -> 5 V =================
    s.add(Part("U602", LM5163, 3600, 8200, 0, "LM5163DDAR",
               {"Manufacturer": "Texas Instruments", "Manufacturer Part Number": "LM5163DDAR",
                "Description": "100 V 0.5 A COT buck, 502 kHz (LM5164 drop-in)"},
               {"2": "VBUS", "3": "EN5", "4": "RON5", "1": "GND", "EP": "GND",
                "7": "BST5", "8": "~SW5", "5": "FB5", "6": "PG5"}))
    tdk_cin = {"Manufacturer": "TDK", "Manufacturer Part Number": "CGA6N3X7R2A225K230AB"}
    vpart(s, cap("C607", "2.2uF", "CAP 2.2uF 100V X7R 1210 (CIN)", tdk_cin), 1000, 8800, "~VBUS", "GND")
    vpart(s, cap("C608", "2.2uF", "CAP 2.2uF 100V X7R 1210 (CIN)", tdk_cin), 1500, 8800, "~VBUS", "GND")
    s.wire(s.end("C607", "2"), (1000, 9200), (1500, 9200), (2000, 9200))
    s.wire(s.end("C608", "2"), (1500, 9200))
    s.junction(1500, 9200)
    s.label("VBUS", 2000, 9200, "R")  # D-050: LM5163 input on VBUS (was VBUS_FILT)
    s.vchain(2000, 7600,
           [res("R615", "1M", "RES 1M 1% 0805 (EN/UVLO top: on at 10.6 V)"),
            res("R616", "165k", "RES 165k 1% 0402 (EN/UVLO bottom)")],
           ["VBUS", "EN5", "GND"])
    vpart(s, res("R617", "24.9k", "RES 24.9k 1% 0402 (RON: 502 kHz)"), 2800, 6900, "RON5", "GND")
    # switch node, bootstrap cap, inductor
    vpart(s, cap("C609", "2.2nF", "CAP 2.2nF 50V X7R 0402 (BST, required)"), 5600, 8500, "BST5", "~SW5")
    hpart(s, dict(ref="L602", sym=IND, value="47uH",
                  params={"Manufacturer": "TDK", "Manufacturer Part Number": "SPM7054VC-470M-D",
                          "Description": "47 uH 5.2 A sat 186 mOhm 80 V shielded"}), 6400, 8000, "~SW5", "~+5V")
    vpart(s, res("R620", "383k", "RES 383k 1% 0805 >=100 V (ripple RA)"), 5800, 7600, "~SW5", "~RA5")
    s.wire(s.end("U602", "8"), (5600, 8000), (5800, 8000), s.end("L602", "1"))
    s.wire(s.end("C609", "1"), (5600, 8000))
    s.junction(5600, 8000)
    s.wire(s.end("R620", "2"), (5800, 8000))
    s.junction(5800, 8000)
    # +5V output rail, Type 3 ripple injection (RA SW->node, CA node->VOUT, CB node->FB), FB divider
    vpart(s, cap("C611", "1nF", "CAP 1nF 50V X7R 0402 (ripple CA)"), 7000, 7600, "~+5V", "~RA5")
    hpart(s, cap("C622", "56pF", "CAP 56pF 50V C0G 0402 (ripple CB)"), 7400, 7300, "~RA5", "~FB5")
    vpart(s, res("R618", "453k", "RES 453k 1% 0402 (FB top)"), 7800, 7600, "~+5V", "~FB5")
    vpart(s, res("R619", "143k", "RES 143k 1% 0402 (FB bottom: 5.00 V)"), 7800, 6800, "~FB5", "GND")
    vpart(s, cap("C610", "22uF", "CAP 22uF 16V X7R 1210 (COUT)"), 8600, 7600, "~+5V", "GND")
    s.wire(s.end("L602", "2"), (7000, 8000), (7800, 8000), (8600, 8000), (9000, 8000), (9400, 8000))
    for x in (7000, 7800, 8600):
        s.junction(x, 8000)
    s.wire(s.end("C611", "2"), (7000, 8000))
    s.wire(s.end("R618", "2"), (7800, 8000))
    s.wire(s.end("C610", "2"), (8600, 8000))
    s.tp_on("TP605", 9000, 8000, "+5V", "Test pad 1.0 mm, +5V")
    s.label("+5V", 9400, 8000, "R")
    s.wire(s.end("R620", "1"), (5800, 7300), (7000, 7300), s.end("C622", "1"))
    s.wire(s.end("C611", "1"), (7000, 7300))
    s.junction(7000, 7300)
    s.wire(s.end("R618", "1"), (7800, 7300), (7800, 7100), s.end("R619", "2"))
    s.wire(s.end("C622", "2"), (7800, 7300))
    s.junction(7800, 7300)
    s.tap("FB5", 7800, 7100, "R", 300)
    vpart(s, res("R622", "100k", "RES 100k 1% 0402 (PGOOD pull-up)"), 5400, 6900, "+5V", "PG5")

    # ================= D: TPS62821 5 V -> 3.3 V, +3V3A, power LED =================
    s.add(Part("U603", TPS62821, 11200, 8200, 0, "TPS62821DLCR",
               {"Manufacturer": "Texas Instruments", "Manufacturer Part Number": "TPS62821DLCR",
                "Description": "5.5 V 1 A buck, 3.3 V out, enabled by LM5163 PGOOD"},
               {"7": "~+5V", "1": "PG5", "3": "GND", "5": "GND", "4": "GND",
                "6": "~SW3", "2": "FB3", "8": None}))  # D-064: PG unused, left open (SLVSDV6 p.3, §8.3.3)
    mur10 = {"Manufacturer": "Murata", "Manufacturer Part Number": "GRM188Z71A106MA73D"}
    vpart(s, cap("C612", "10uF", "CAP 10uF 10V X7R 0603 (CIN)", mur10), 10400, 8100, "~+5V", "GND")
    s.wire(s.end("U603", "7"), (10900, 8100), (10900, 8500), (10900, 8800))
    s.wire((10900, 8500), (10400, 8500), s.end("C612", "2"))
    s.junction(10900, 8500)
    s.label("+5V", 10900, 8800, "U")
    hpart(s, dict(ref="L603", sym=IND, value="0.47uH",
                  params={"Manufacturer": "Murata", "Manufacturer Part Number": "DFE201610E-R47M=P2",
                          "Description": "0.47 uH 3.6 A 32 mOhm 2016"}), 13000, 8100, "~SW3", "~+3V3")
    s.wire(s.end("U603", "6"), s.end("L603", "1"))
    vpart(s, cap("C613", "10uF", "CAP 10uF 10V X7R 0603 (COUT)", mur10), 13600, 7700, "~+3V3", "GND")
    vpart(s, cap("C614", "10uF", "CAP 10uF 10V X7R 0603 (COUT)", mur10), 14000, 7700, "~+3V3", "GND")
    vpart(s, res("R623", "453k", "RES 453k 1% 0402 (FB top)"), 14600, 7700, "~+3V3", "~FB3")
    vpart(s, res("R624", "100k", "RES 100k 1% 0402 (FB bottom: 3.318 V)"), 14600, 6800, "~FB3", "GND")
    vpart(s, cap("C615", "120pF", "CAP 120pF 50V C0G 0603 (feed-forward)",
                 {"Manufacturer": "Murata", "Manufacturer Part Number": "GRM1885C1H121JA01D"}),
          15000, 7700, "~+3V3", "~FB3")
    # D-064: R625 (PG pull-up) removed: PG3 had no consumer; the datasheet allows PG floating when unused
    xs = [13600, 14000, 14600, 15000, 16000, 16300]
    s.wire(s.end("L603", "2"), *[(x, 8100) for x in xs], (16800, 8100))
    for x in xs:
        if x != 16000:  # tp_on places that one
            s.junction(x, 8100)
    for ref in ("C613", "C614", "R623", "C615"):
        s.wire(s.end(ref, "2"), (s.end(ref, "2")[0], 8100))
    s.tp_on("TP606", 16000, 8100, "+3V3", "Test pad 1.0 mm, +3V3")
    s.wire((16300, 8100), (16300, 8300))
    s.label("+3V3", 16300, 8300, "U")
    s.wire(s.end("R623", "1"), (14600, 7300), (14600, 7100), s.end("R624", "2"))
    s.wire(s.end("C615", "1"), (15000, 7300), (14600, 7300))
    s.junction(14600, 7300)
    s.tap("FB3", 14600, 7100, "L", 200)
    # analog rail
    s.add(Part("FB601", FB, 17000, 8100, 0, "600R@100MHz",
               {"Manufacturer": "Murata", "Manufacturer Part Number": "BLM18KG601SN1D",
                "Description": "Ferrite bead 600R 1.3 A 0603 (+3V3A for INA241, ADC, NTC)"},
               {"1": "~+3V3", "2": "~+3V3A"}))
    vpart(s, cap("C616", "4.7uF", "CAP 4.7uF 10V X7R 0603 (+3V3A)"), 17600, 7700, "~+3V3A", "GND")
    vpart(s, cap("C617", "100nF", "CAP 100nF 16V X7R 0402 (+3V3A)"), 18000, 7700, "~+3V3A", "GND")
    s.wire(s.end("FB601", "2"), (17600, 8100), (18000, 8100), (18400, 8100), (18800, 8100))
    for x in (17600, 18000):
        s.junction(x, 8100)
    s.wire(s.end("C616", "2"), (17600, 8100))
    s.wire(s.end("C617", "2"), (18000, 8100))
    s.tp_on("TP607", 18400, 8100, "+3V3A", "Test pad 1.0 mm, +3V3A")
    s.label("+3V3A", 18800, 8100, "R")
    # power LED from +5V
    vpart(s, res("R626", "1.1k", "RES 1.1k 1% 0402 (power LED)"), 20000, 7600, "+5V", "~LED_PWR_A")
    s.add(Part("D602", LED, 20000, 7000, 270, "Green",
               {"Manufacturer": "Wurth Elektronik", "Manufacturer Part Number": "150060GS75000",
                "Description": "LED green 0603, power"}, {"2": "~LED_PWR_A", "1": "GND"}, stub=100))
    s.wire(s.end("R626", "1"), s.end("D602", "2"))
    for i, ref in enumerate(("TP608", "TP609")):
        s.add(Part(ref, TP, 20600 + 400 * i, 7400, 0, "TP", {"Description": "Test pad 1.0 mm, GND"},
                   {"1": "GND"}, stub=100))

    # ================= E: temperature inputs =================
    vpart(s, res("R627", "4.7k", "RES 4.7k 0.1% 0402 (board NTC pull-up)"), 1200, 4300, "+3V3A", "~ADC_NTC_BRD")
    s.add(Part("RT601", NTC, 1200, 3700, 90, "10k NTC",
               {"Manufacturer": "Murata", "Manufacturer Part Number": "NCU15XH103F60RC",
                "Description": "NTC 10k 1% B3380 0402, next to the power stage"},
               {"2": "~ADC_NTC_BRD", "1": "GND"}, stub=100))
    vpart(s, cap("C618", "100nF", "CAP 100nF 16V X7R 0402 (NTC filter)"), 1700, 3600, "~ADC_NTC_BRD", "GND")
    s.wire(s.end("R627", "1"), (1200, 4000), s.end("RT601", "2"))
    s.wire((1200, 4000), (1700, 4000), (2300, 4000))
    s.junction(1200, 4000)
    s.wire(s.end("C618", "2"), (1700, 4000))
    s.junction(1700, 4000)
    s.label("ADC_NTC_BRD", 2300, 4000, "R")
    s.add(Part("J603", CONN_GH2, 7400, 3800, 0, "SM02B-GHS-TB",
               {"Manufacturer": "JST", "Manufacturer Part Number": "SM02B-GHS-TB(LF)(SN)",
                "Description": "Motor winding sensor (10k NTC default; PT1000/KTY84 by resistor change)"},
               {"1": "~MOT_NTC", "2": "~GND", "MP1": None, "MP2": None}))
    s.wire(s.end("J603", "2"), (6900, 3600))
    s.label("GND", 6900, 3600, "D")
    vpart(s, res("R628", "4.7k", "RES 4.7k 0.1% 0402 (motor NTC pull-up)"), 6400, 4100, "+3V3A", "~MOT_NTC")
    hpart(s, res("R629", "1k", "RES 1k 1% 0402 (ADC input protection)"), 5800, 3700, "~ADC_NTC_MOT", "~MOT_NTC")
    vpart(s, cap("C619", "100nF", "CAP 100nF 16V X7R 0402 (motor NTC filter)"), 5200, 3300, "~ADC_NTC_MOT", "GND")
    s.wire(s.end("J603", "1"), (6400, 3700), s.end("R629", "2"))
    s.wire(s.end("R628", "1"), (6400, 3700))
    s.junction(6400, 3700)
    s.wire(s.end("R629", "1"), (5200, 3700), (4600, 3700))
    s.wire(s.end("C619", "2"), (5200, 3700))
    s.junction(5200, 3700)
    s.label("ADC_NTC_MOT", 4600, 3700, "L")

    # ================= F: brake chopper, DNP (D-004, D-018) =================
    s.add(Part("U604", UCC27517A, 11000, 4200, 0, "UCC27517ADBVR",
               {"Manufacturer": "Texas Instruments", "Manufacturer Part Number": "UCC27517ADBVR",
                "Description": "DNP: 4 A low-side driver for the brake switch", **DNP},
               {"1": "~+5V", "3": "~BRAKE_PWM", "4": "GND", "2": "GND", "5": "~BRK_DRV"}))
    vpart(s, cap("C620", "100nF", "DNP: CAP 100nF 16V X7R 0402 (driver VDD)", DNP), 11200, 5000, "~+5V", "GND")
    vpart(s, cap("C621", "4.7uF", "DNP: CAP 4.7uF 10V X7R 0603 (driver VDD)", DNP), 11600, 5000, "~+5V", "GND")
    s.wire(s.end("U604", "1"), (10600, 4100), (10600, 5400), (11200, 5400), (11600, 5400))
    s.wire(s.end("C620", "2"), (11200, 5400))
    s.junction(11200, 5400)
    s.wire(s.end("C621", "2"), (11600, 5400))
    s.tap("+5V", 10600, 5400, "U", 200)
    vpart(s, res("R631", "10k", "DNP: RES 10k 1% 0402 (BRAKE_PWM pull-down: off in MCU reset)", DNP),
          10300, 3600, "~BRAKE_PWM", "GND")
    s.wire(s.end("U604", "3"), (10300, 4000), (9600, 4000))
    s.wire(s.end("R631", "2"), (10300, 4000))
    s.junction(10300, 4000)
    s.label("BRAKE_PWM", 9600, 4000, "L")
    hpart(s, res("R630", "0", "DNP: RES 0R 0402 (brake gate)", DNP), 12600, 4000, "~BRK_DRV", "~BRK_GATE")
    vpart(s, res("R632", "10k", "DNP: RES 10k 1% 0402 (brake gate pull-down)", DNP), 12900, 3600, "~BRK_GATE", "GND")
    s.add(Part("Q603", EPC2367, 13400, 4000, 0, "EPC2367",
               {"Manufacturer": "EPC", "Manufacturer Part Number": "EPC2367",
                "Description": "DNP: 100 V eGaN brake switch", **DNP},
               {"1": "~BRK_GATE", "3": "~BRAKE_SW", "2": "GND"}, stub=100))
    s.wire(s.end("U604", "5"), s.end("R630", "1"))
    s.wire(s.end("R630", "2"), (12900, 4000), s.end("Q603", "1"))
    s.wire(s.end("R632", "2"), (12900, 4000))
    s.junction(12900, 4000)
    s.add(Part("D603", D_SCHOTTKY, 14000, 5300, 90, "PDS5100",
               {"Manufacturer": "Diodes Inc", "Manufacturer Part Number": "PDS5100-13",
                "Description": "DNP: Schottky 100 V 5 A PowerDI-5, freewheel across brake resistor", **DNP},
               {"1": "~VBUS", "2": "~BRAKE_SW"}))
    s.add(Part("J604", PAD, 14900, 5700, 270, "BR+",
               {"Description": "DNP: external brake resistor +, plated hole", **DNP}, {"1": "~VBUS"}))
    s.add(Part("J605", PAD, 14900, 4800, 270, "BR-",
               {"Description": "DNP: external brake resistor -, plated hole", **DNP}, {"1": "~BRAKE_SW"}))
    s.wire(s.end("Q603", "3"), (13500, 4800), (14000, 4800), s.end("J605", "1"))
    s.wire(s.end("D603", "2"), (14000, 4800))
    s.junction(14000, 4800)
    s.wire(s.end("D603", "1"), (14000, 5700), s.end("J604", "1"))
    s.tap("VBUS", 14000, 5700, "U", 200)

    # ================= notes =================
    notes = [
        "NOTES",
        "1. Input 48 V nominal, 60 V absolute max. D601 clamps surges (VC 96.8 V at 31 A).",
        "2. Q601/Q602 back-to-back, common source, driven by U601: reverse polarity, inrush, short circuit.",
        "3. U601 thresholds: UVLO on at 11.1 V, OV off at 65.6-71.8 V (R602-R604); INP high above 8 V.",
        "4. Short circuit: Q601 VDS sensing, R608 140k = 75-237 A over the RDS(on) range; C602 timer.",
        "5. Inrush: R609/C605 gate slew limits the DC-link charge current to about 0.5 A.",
        "6. R613: 4-terminal 1 mOhm bus shunt; route S1/S2 as a Kelvin pair to the amplifier on sheet 02.",
        "7. U602: 48 V to 5.00 V, 502 kHz (R617), on above 10.6 V; Type 3 ripple injection R620/C611/C622.",
        "8. U603: 5 V to 3.318 V, enabled by U602 PGOOD. FB601 isolates +3V3A (INA241, ADC, NTC).",
        "9. RT601 sits next to the power stage. J603: motor winding sensor (10k NTC default).",
        "10. DNP: brake chopper option (D-004). Fit only with an external brake resistor on J604/J605.",
    ]
    for i, line in enumerate(notes):
        s.text(12600, 15400 - 250 * i, line)
    return s
