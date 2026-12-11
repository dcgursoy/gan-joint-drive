"""IC and module symbols, built from the verified pin tables in
docs/part_verification/phase2/*.csv (datasheet, revision, page and table cited
in each row). Pin numbers and names are the datasheet's; only the side and
order on the symbol are drafting choices (inputs left, outputs right, supply
top, ground bottom)."""

from core import ic_symbol

I, O, IO, P, PWR, OC = "Input", "Output", "IO", "Passive", "Power", "OpenCollector"

# TI INA241, DDF (SOT-23-THIN-8). SBOSA30D Rev D, Table 5-1 p.2-3.
INA241 = ic_symbol(
    "INA241_DDF", "TI INA241 current-sense amplifier, -5 to 110 V CM, enhanced PWM rejection, SOT-23-THIN-8",
    "U?",
    left=[("6", "VS", PWR), None, ("8", "IN+", I), ("1", "IN-", I), None, ("7", "REF1", I),
          ("3", "REF2", I), None, ("2", "GND", PWR), ("4", "NC", PWR)],
    right=[None, None, ("5", "OUT", O)],
    width=800)

# TI TLV9024, RTE (WQFN-16 3x3). SNOSDA3H Rev H, Table 4-3 p.5-6.
# Exposed pad 17 must connect directly to V- (same table).
TLV9024 = ic_symbol(
    "TLV9024_RTE", "TI TLV9024 quad comparator, open-drain, WQFN-16 3x3 with exposed pad",
    "U?",
    left=[("1", "V+", PWR), None,
          ("4", "IN1+", I), ("2", "IN1-", I), None, ("6", "IN2+", I), ("5", "IN2-", I), None,
          ("8", "IN3+", I), ("7", "IN3-", I), None, ("11", "IN4+", I), ("9", "IN4-", I), None,
          ("12", "V-", PWR), ("17", "PAD", PWR), ("3", "NC", P), ("10", "NC", P)],
    right=[None, None, ("16", "OUT1", OC), None, None, ("15", "OUT2", OC), None, None,
           ("14", "OUT3", OC), None, None, ("13", "OUT4", OC)],
    width=1000)

from core import Pin, Symbol

# EPC2367 eGaN FET, 3.3 x 3.3 mm QFN. EPC datasheet v2.2 (2026-06-12), p.8 pin table:
# 1 Gate, 2 Source, 3 Drain, 4 Source, 5 Drain. Stacked pins share one electrical end.
# Kelvin source: the gate-return via goes on source pad 2 next to the gate (p.10 Fig 13);
# that is a layout rule, noted on the sheet, not a separate net.
EPC2367 = Symbol(
    "EPC2367", "EPC2367 100 V 1.5 mOhm eGaN FET, 3.3 x 3.3 mm QFN (1 G, 2/4 S, 3/5 D)", "Q?",
    [Pin("1", "G", P, -100, 0, "L", 100, False, False),
     Pin("3", "D", P, 100, 100, "U", 100, False, False),
     Pin("5", "D", P, 100, 100, "U", 100, False, False),
     Pin("2", "S", P, 100, -100, "D", 100, False, False),
     Pin("4", "S", P, 100, -100, "D", 100, False, False)],
    ["line|1|1|-100|0|-40|0", "line|1|1|-40|60|-40|-60",
     "line|1|1|-15|60|-15|25", "line|1|1|-15|15|-15|-15", "line|1|1|-15|-25|-15|-60",
     "polyline|1|1|-15|45|100|45|100|100", "polyline|1|1|-15|-45|100|-45|100|-100",
     "line|1|1|-15|0|100|0", "line|1|1|100|0|100|-45",
     "polygon|1|1|1|-15|0|25|18|25|-18", "label|1|-100|70|GaN"])  # tag clear of the designator

# TI LMG1210 half-bridge GaN driver, RVR WQFN-19 + pads 20 (VSS) and 21 (HS).
# SNOSD12D Rev D p.3. PWM mode: pin 18 = EN, pin 19 = PWM (p.15 Table 1).
_hs = [Pin(n, "HS", I, 1400, -300, "R", 200, True, False) for n in ("9", "13", "16")]
_hs[0].show_number = True
_vss = [Pin(n, "VSS", PWR, 1400, -1100, "R", 200, True, False) for n in ("3", "7")]
_vss[0].show_number = True
LMG1210 = Symbol(
    "LMG1210_RVR", "TI LMG1210 200 V half-bridge GaN driver, WQFN-19 (PWM mode)", "U?",
    [Pin("2", "VIN", I, 0, -100, "L"), Pin("4", "VDD", PWR, 0, -200, "L"),
     Pin("19", "PWM/LI", I, 0, -400, "L"), Pin("18", "EN/HI", I, 0, -500, "L"),
     Pin("5", "DHL", I, 0, -700, "L"), Pin("6", "DLH", I, 0, -800, "L"),
     Pin("12", "HB", I, 1400, -100, "R"), Pin("10", "HO", O, 1400, -200, "R"),
     *_hs, Pin("21", "EP_HS", I, 1400, -300, "R", 200, False, False),  # stacked: number hidden
     Pin("14", "NC1", I, 1400, -400, "R"), Pin("17", "BST", O, 1400, -600, "R"),
     Pin("8", "LO", O, 1400, -1000, "R"), *_vss,
     Pin("20", "EP_VSS", I, 1400, -1100, "R", 200, False, False),  # stacked: number hidden
     Pin("1", "NC", P, 0, -1000, "L"), Pin("11", "NC", P, 0, -1100, "L"),
     Pin("15", "NC", P, 0, -1200, "L")],
    ["rectangle|1|1|0|0|0|1400|-1300"])

# ST STM32G474CET6, LQFP48. DS12288 Rev 6 Table 12 (pins) / Table 13 (AF).
_gpio = ["PA0", "PA1", "PA2", "PA3", "PA4", "PA5", "PA6", "PA7", "PA8", "PA9", "PA10", "PA11",
         "PA12", "PA13", "PA14", "PA15", "PB0", "PB1", "PB2", "PB3", "PB4", "PB5", "PB6", "PB7",
         "PB8-BOOT0", "PB9", "PB10", "PB11", "PB12", "PB13", "PB14", "PB15", "PC13",
         "PC14-OSC32_IN", "PC15-OSC32_OUT"]
_stm_num = {"PA0": 8, "PA1": 9, "PA2": 10, "PA3": 11, "PA4": 12, "PA5": 13, "PA6": 14, "PA7": 15,
            "PA8": 30, "PA9": 31, "PA10": 32, "PA11": 33, "PA12": 34, "PA13": 37, "PA14": 38,
            "PA15": 39, "PB0": 16, "PB1": 17, "PB2": 18, "PB3": 40, "PB4": 41, "PB5": 42,
            "PB6": 43, "PB7": 44, "PB8-BOOT0": 45, "PB9": 46, "PB10": 22, "PB11": 25, "PB12": 26,
            "PB13": 27, "PB14": 28, "PB15": 29, "PC13": 2, "PC14-OSC32_IN": 3,
            "PC15-OSC32_OUT": 4}
_stm_pins = [Pin(str(_stm_num[n]), n, IO, 1800, -(i + 1) * 100, "R") for i, n in enumerate(_gpio)]
_vdd = [Pin(n, "VDD", PWR, 0, -100, "L", 200, True, False) for n in ("24", "36", "48")]
_vdd[0].show_number = True
_vss_m = [Pin(n, "VSS", PWR, 0, -1500, "L", 200, True, False) for n in ("23", "35", "47")]
_vss_m[0].show_number = True
_stm_pins += _vdd + _vss_m + [
    Pin("1", "VBAT", PWR, 0, -200, "L"), Pin("21", "VDDA", PWR, 0, -500, "L"),
    Pin("20", "VREF+", PWR, 0, -600, "L"), Pin("19", "VSSA", PWR, 0, -1600, "L"),
    Pin("7", "PG10-NRST", IO, 0, -800, "L"), Pin("5", "PF0-OSC_IN", IO, 0, -1000, "L"),
    Pin("6", "PF1-OSC_OUT", IO, 0, -1100, "L")]
STM32G474 = Symbol("STM32G474CET6", "ST STM32G474CET6 Cortex-M4F 170 MHz, HRTIM, LQFP48", "U?",
                   _stm_pins, ["rectangle|1|1|0|0|0|1800|-3600"])

# ams/Infineon AS5047U, TSSOP-14. Datasheet v1-01 p.3-4 (pinout identical to AS5047P v2-00).
AS5047U = ic_symbol(
    "AS5047U_TSSOP14", "AS5047U 14-bit on-axis magnetic encoder, SPI with CRC, TSSOP-14", "U?",
    left=[("11", "VDD", PWR), ("12", "VDD3V3", PWR), None, ("1", "CSn", I), ("2", "CLK", I),
          ("4", "MOSI", I), ("3", "MISO", "HiZ"), None, ("5", "TEST", P), ("13", "GND", PWR)],
    right=[None, None, None, ("7", "A", O), ("6", "B", O), ("14", "I/PWM", O), ("10", "U", O),
           ("9", "V", O), ("8", "W/PWM", O)],
    width=1000)

# NDK NX2016SA crystal: #1 and #3 crystal, #2 and #4 GND (cover). CS08664-24M spec p.4.
XTAL4 = Symbol(
    "XTAL_4P", "Crystal, 4 pads (1 and 3 crystal, 2 and 4 case ground)", "Y?",
    [Pin("1", "1", P, -100, 0, "L", 100, False, False),
     Pin("3", "3", P, 100, 0, "R", 100, False, False),
     Pin("2", "GND", P, 0, -100, "D", 100, False, False),
     Pin("4", "GND", P, 0, -100, "D", 100, False, False)],
    ["rectangle|1|1|0|-25|60|25|-60", "line|1|1|-50|50|-50|-50", "line|1|1|50|50|50|-50",
     "line|1|1|-100|0|-50|0", "line|1|1|50|0|100|0"])

# Tag-Connect TC2030 (no-legs) SWD footprint. TC2030-CTX datasheet p.1 pin map.
TC2030 = ic_symbol(
    "TC2030_NL", "Tag-Connect TC2030-NL SWD pads (no part fitted)", "J?",
    left=[("1", "VCC", PWR), ("2", "SWDIO", IO), ("3", "nRESET", IO), ("4", "SWCLK", I),
          ("5", "GND", PWR), ("6", "SWO", O)],
    right=[], width=800)

# Microchip LAN9252, 64-QFN + exposed pad 65 (VSS). DS00001909C; names cross-checked
# against schematic checklist SC471248 (0 mismatches). Pins named by their SPI-mode
# function; supply pins of one rail are stacked (each still gets its own 0.01 uF on the sheet).
def _stack(nums, name, etype, x, y, d):
    pins = [Pin(n, name, etype, x, y, d, 200, True, False) for n in nums]
    pins[0].show_number = True
    return pins


_lan = (
    _stack(["5"], "VDD33", PWR, 0, -100, "L") +
    _stack(["14", "20", "32", "37", "47"], "VDDIO", PWR, 0, -200, "L") +
    [Pin("7", "REG_EN", I, 0, -300, "L")] +
    _stack(["51"], "VDD33TXRX1", PWR, 0, -500, "L") +
    _stack(["64"], "VDD33TXRX2", PWR, 0, -600, "L") +
    _stack(["58"], "VDD33BIAS", PWR, 0, -700, "L") +
    _stack(["6"], "VDDCR", PWR, 0, -900, "L") +
    _stack(["24", "38"], "VDDCR", PWR, 0, -1000, "L") +
    _stack(["56", "59"], "VDD12TX", PWR, 0, -1100, "L") +
    _stack(["3"], "OSCVDD12", PWR, 0, -1200, "L") +
    [Pin("57", "RBIAS", I, 0, -1400, "L"),
     Pin("1", "OSCI", I, 0, -1600, "L"), Pin("2", "OSCO", O, 0, -1700, "L"),
     Pin("50", "SCS#", I, 0, -1900, "L"), Pin("19", "SCK", I, 0, -2000, "L"),
     Pin("17", "SI", I, 0, -2100, "L"), Pin("13", "SO", IO, 0, -2200, "L"),  # D-063: SO/SIO1 is bidirectional (SQI) and tri-states
     Pin("12", "SIO2", IO, 0, -2300, "L"), Pin("35", "SIO3", IO, 0, -2400, "L"),
     Pin("11", "RST#", IO, 0, -2600, "L"), Pin("44", "IRQ", O, 0, -2700, "L"),
     Pin("34", "SYNC0", O, 0, -2800, "L"), Pin("18", "SYNC1", O, 0, -2900, "L"),
     Pin("41", "TESTMODE", I, 0, -3100, "L"),
     Pin("8", "FXLOSEN", I, 0, -3200, "L"), Pin("9", "FXSDENA", I, 0, -3300, "L"),
     Pin("10", "FXSDENB", I, 0, -3400, "L")] +
    _stack(["4"], "OSCVSS", PWR, 0, -3500, "L") +
    _stack(["65"], "VSS(EP)", PWR, 0, -3600, "L") +
    [
     # right side: PHY ports, EEPROM, LEDs/straps, GPIO
     Pin("53", "TXPA", IO, 2200, -100, "R"), Pin("52", "TXNA", IO, 2200, -200, "R"),
     Pin("55", "RXPA", IO, 2200, -300, "R"), Pin("54", "RXNA", IO, 2200, -400, "R"),
     Pin("62", "TXPB", IO, 2200, -600, "R"), Pin("63", "TXNB", IO, 2200, -700, "R"),
     Pin("60", "RXPB", IO, 2200, -800, "R"), Pin("61", "RXNB", IO, 2200, -900, "R"),
     Pin("42", "EESDA", IO, 2200, -1100, "R"), Pin("43", "EESCL", O, 2200, -1200, "R"),
     Pin("45", "RUNLED/E2PSIZE", IO, 2200, -1400, "R"),
     Pin("48", "LINKACTLED0/CHIP_MODE0", IO, 2200, -1500, "R"),
     Pin("46", "LINKACTLED1/CHIP_MODE1", IO, 2200, -1600, "R")] +
    [Pin(n, f"GPIO{g}", IO, 2200, -1800 - i * 100, "R") for i, (g, n) in enumerate(
        [(0, "36"), (1, "39"), (2, "40"), (3, "49"), (4, "23"), (5, "22"), (6, "21"), (7, "16"),
         (8, "15"), (9, "33"), (10, "29"), (11, "26"), (12, "27"), (13, "28"), (14, "30"),
         (15, "31")])] +
    [Pin("25", "NF(A1)", IO, 2200, -3500, "R")])
LAN9252 = Symbol("LAN9252_QFN64", "Microchip LAN9252 2-port EtherCAT slave controller, 64-QFN, SPI PDI",
                 "U?", _lan, ["rectangle|1|1|0|0|0|2200|-3700"])

# Bourns SM453229-381N7Y LAN transformer. Datasheet REV. 02/22 p.1: W1 = 1-5-2 (CT 5),
# W2 = 6-4 / 3-7 (pins 3 and 4 shorted on the board form the CT). Dots at 1 and 6.
def _coil(x, bulge_right):
    a0, a1 = (270, 450) if bulge_right else (90, 270)
    return [f"arc|1|1|{x}|{yc}|50|{a0}|{a1}" for yc in (150, 50, -50, -150)]


XFMR = Symbol(
    "XFMR_SM453229", "Bourns SM453229-381N7Y 1:1 centre-tapped LAN transformer (W1 1-5-2, W2 6-3/4-7)",
    "T?",
    [Pin("1", "1", P, -100, 200, "L", 100, False, True),
     Pin("5", "CT1", P, -100, 0, "L", 100, False, True),
     Pin("2", "2", P, -100, -200, "L", 100, False, True),
     Pin("6", "6", P, 100, 200, "R", 100, False, True),
     Pin("3", "CT2", P, 100, 0, "R", 100, False, True),
     Pin("4", "CT2", P, 100, 0, "R", 100, False, False),
     Pin("7", "7", P, 100, -200, "R", 100, False, True)],
    _coil(-50, True) + _coil(50, False) +
    ["line|1|1|-100|200|-50|200", "line|1|1|-100|-200|-50|-200", "line|1|1|-100|0|-50|0",
     "line|1|1|100|200|50|200", "line|1|1|100|-200|50|-200", "line|1|1|100|0|50|0",
     "line|1|1|-8|180|-8|-180", "line|1|1|8|180|8|-180",
     "ellipse|1|1|1|-75|215|8|8", "ellipse|1|1|1|75|215|8|8"])

# Bourns SRF2012A-801Y common-mode choke: line 1 = 1->2, line 2 = 4->3, dots at 1 and 4.
CMC = Symbol(
    "CMC_SRF2012A", "Bourns SRF2012A-801Y common-mode choke (1-2, 4-3)", "L?",
    [Pin("1", "1", P, -100, 100, "L", 100, False, True),
     Pin("2", "2", P, 100, 100, "R", 100, False, True),
     Pin("4", "4", P, -100, -100, "L", 100, False, True),
     Pin("3", "3", P, 100, -100, "R", 100, False, True)],
    [f"arc|1|1|{xc}|100|25|0|180" for xc in (-75, -25, 25, 75)] +
    [f"arc|1|1|{xc}|-100|25|180|360" for xc in (-75, -25, 25, 75)] +
    ["line|1|1|-100|20|100|20", "line|1|1|-100|-20|100|-20",
     "ellipse|1|1|1|-90|140|8|8", "ellipse|1|1|1|-90|-60|8|8"])

# JST SM04B-GHS-TB: contacts 1-4, reinforcement tabs MP1/MP2 (mechanical only).
CONN_GH4 = ic_symbol("CONN_GH4", "JST GH 4-pin side-entry header SM04B-GHS-TB", "J?",
                     left=[("1", "1", P), ("2", "2", P), ("3", "3", P), ("4", "4", P), None,
                           ("MP1", "MP1", P), ("MP2", "MP2", P)], right=[], width=500)
CONN_GH2 = ic_symbol("CONN_GH2", "JST GH 2-pin side-entry header SM02B-GHS-TB", "J?",
                     left=[("1", "1", P), ("2", "2", P), None, ("MP1", "MP1", P),
                           ("MP2", "MP2", P)], right=[], width=500)

# Microchip 24LC32A, SOT-23-5. DS20001713P p.1: 1 SCL, 2 VSS, 3 SDA, 4 VCC, 5 WP.
EEPROM = ic_symbol("24LC32A_SOT23", "Microchip 24LC32A 32 Kbit I2C EEPROM, SOT-23-5", "U?",
                   left=[("4", "VCC", PWR), None, ("1", "SCL", I), ("3", "SDA", IO), ("5", "WP", I),
                         None, ("2", "VSS", PWR)], right=[], width=700)

# SiTime SiT1602B, 4-pin 2.0 x 1.6 (or 2.5 x 2.0). Rev 1.08 p.2: 1 OE, 2 GND, 3 OUT, 4 VDD.
OSC4 = ic_symbol("OSC_SIT1602", "SiTime SiT1602B LVCMOS oscillator (1 OE, 2 GND, 3 OUT, 4 VDD)", "Y?",
                 left=[("4", "VDD", PWR), ("1", "OE", I), None, ("2", "GND", PWR)],
                 right=[None, None, ("3", "OUT", O)], width=700)

# 4-element isolated resistor array (Yageo YC124 0804 convex): R1 1-8, R2 2-7, R3 3-6, R4 4-5.
RNET4 = Symbol(
    "RES_ARRAY4", "4 x resistor array, isolated (1-8, 2-7, 3-6, 4-5)", "RN?",
    [Pin(a, a, P, -100, -i * 100, "L", 100, False, True) for i, a in enumerate("1234")] +
    [Pin(b, b, P, 100, -i * 100, "R", 100, False, True) for i, b in enumerate("8765")],
    [g for i in range(4) for g in (f"rectangle|1|1|0|-40|{-i * 100 + 15}|40|{-i * 100 - 15}",
                                   f"line|1|1|-100|{-i * 100}|-40|{-i * 100}",
                                   f"line|1|1|40|{-i * 100}|100|{-i * 100}")])

# TI LM5163 (pin-compatible LM5164/LM5169), DDA SO PowerPAD-8. SNVSAU4D / SNVSBS7B Table 4-1:
# 1 GND, 2 VIN, 3 EN/UVLO, 4 RON, 5 FB, 6 PGOOD, 7 BST, 8 SW; EP no internal connection, to GND.
LM5163 = ic_symbol(
    "LM5163_DDA", "TI LM5163 100 V 0.5 A synchronous COT buck, SO PowerPAD-8 (LM5164/LM5169 drop-in)", "U?",
    left=[("2", "VIN", PWR), ("3", "EN/UVLO", I), ("4", "RON", I), None, ("1", "GND", PWR),
          ("EP", "EP", P)],
    right=[("7", "BST", P), ("8", "SW", P), None, ("5", "FB", I), ("6", "PGOOD", OC)],
    width=1200)

# TI TPS62821, DLC VSON-HR 2.0 x 1.5. SLVSDV6C pin table: 1 EN, 2 FB, 3 AGND, 4 NC, 5 PGND,
# 6 SW, 7 VIN, 8 PG (no exposed pad).
TPS62821 = ic_symbol(
    "TPS62821_DLC", "TI TPS62821 5.5 V 1 A synchronous buck, VSON-HR 2 x 1.5", "U?",
    left=[("7", "VIN", PWR), ("1", "EN", I), None, ("3", "AGND", PWR), ("5", "PGND", PWR),
          ("4", "NC", P)],
    right=[("6", "SW", P), None, ("2", "FB", I), ("8", "PG", OC)],
    width=1000)

# TI TPS48000-Q1, DGX VSSOP-19 (no pin 16). SLUSEZ1B Table 4-1.
TPS48000 = ic_symbol(
    "TPS48000_DGX", "TI TPS48000-Q1 3.5-95 V smart high-side FET driver, VSSOP-19", "U?",
    left=[("20", "VS", PWR), None, ("1", "EN/UVLO", I), ("2", "OV", I), ("3", "INP", I), None,
          ("8", "ISCP", I), ("9", "TMR", I), None, ("7", "CS_SEL", I), ("10", "SCP_TEST", I),
          ("6", "GND", PWR), None, ("11", "NC", P), ("19", "NC", P)],
    right=[("18", "CS+", I), ("17", "CS-", I), None, ("12", "BST", O), ("15", "PU", O),
           ("14", "PD", O), ("13", "SRC", O), None, ("5", "FLT", OC), ("4", "FLT_GD", OC)],
    width=1400)

# Infineon ISC022N10NM6, PG-TSON-8 (SuperSO8 5x6). Rev 2.1 pin table: 1-3 S, 4 G, 5-8 + pad D.
NMOS_TSON8 = Symbol(
    "NMOS_TSON8", "N-channel MOSFET, PG-TSON-8 / SuperSO8 (1-3 S, 4 G, 5-8 + pad D)", "Q?",
    [Pin("4", "G", P, -100, 0, "L", 100, False, False)] +
    [Pin(n, "D", P, 100, 100, "U", 100, False, False) for n in ("5", "6", "7", "8", "EP")] +
    [Pin(n, "S", P, 100, -100, "D", 100, False, False) for n in ("1", "2", "3")],
    ["line|1|1|-100|0|-40|0", "line|1|1|-40|60|-40|-60",
     "line|1|1|-15|60|-15|25", "line|1|1|-15|15|-15|-15", "line|1|1|-15|-25|-15|-60",
     "polyline|1|1|-15|45|100|45|100|100", "polyline|1|1|-15|-45|100|-45|100|-100",
     "line|1|1|-15|0|100|0", "line|1|1|100|0|100|-45",
     "polygon|1|1|1|-15|0|25|18|25|-18",
     "polygon|1|1|0|140|20|160|-20|120|-20", "line|1|1|120|20|160|20",
     "polyline|1|1|100|45|140|45|140|-45|100|-45"])

# TI UCC27517A, DBV SOT-23-5. SLUSBQ0C Rev C pin table: 1 VDD, 2 GND, 3 IN+, 4 IN-, 5 OUT.
UCC27517A = ic_symbol(
    "UCC27517A_DBV", "TI UCC27517A 4 A low-side gate driver, TTL/CMOS input, SOT-23-5", "U?",
    left=[("1", "VDD", PWR), ("3", "IN+", I), ("4", "IN-", I), ("2", "GND", PWR)],
    right=[None, ("5", "OUT", O)], width=800)

IC = [INA241, TLV9024, EPC2367, LMG1210, STM32G474, AS5047U, XTAL4, TC2030,
      LAN9252, XFMR, CMC, CONN_GH4, CONN_GH2, EEPROM, OSC4, RNET4,
      LM5163, TPS62821, TPS48000, NMOS_TSON8, UCC27517A]
