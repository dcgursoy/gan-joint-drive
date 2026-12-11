"""Sheet 03: STM32G474CET6 controller, clock, debug, status LEDs, driver enable.

Pin plan: docs/design_log.md D-015 (37 of 38 I/Os used; PA2 and PB15 spare on
test pads). Decoupling per ST DS12288 Rev 6 Fig. 16 and AN5093 Rev 2 sec. 7.4.
HSE load caps: CL1 = CL2 = 2 x (8 pF - Cstray); 10 pF assumes about 3 pF stray
(P3 report: gm_crit 0.56 mA/V vs 1.5 mA/V limit; no series resistor).
Driver enable: FAULT_N is the LMG1210 EN net. 100k pull-down keeps the drivers
off while the MCU is in reset; DRV_EN drives it high through 3.3k so any
comparator (open-drain, <= 1 mA) can still pull it low.
"""

from core import Part, Sheet
from symbols_generic import CAP, RES, LED, TP
from symbols_ic import STM32G474, XTAL4, TC2030

PATH = r"C:\Users\Public\Documents\Altium\GaN_Joint_Drive\03_Controller.SchDoc"
POWER = {"+3V3": "bar", "+3V3A": "bar", "GND": "power_ground"}
PORTS = ["PWM_U", "PWM_V", "PWM_W", "BRAKE_PWM", "FAULT_N",
         "ADC_IU", "ADC_IV", "ADC_IW", "ADC_IBUS", "ADC_VBUS", "ADC_NTC_BRD", "ADC_NTC_MOT",
         "ECAT_SCK", "ECAT_MOSI", "ECAT_MISO", "ECAT_CS_N", "ECAT_IRQ", "ECAT_SYNC0",
         "ECAT_SYNC1", "ECAT_RST_N", "ENC_SCK", "ENC_MOSI", "ENC_MISO", "ENC_CS_N"]
IO = {n: "output" for n in ("PWM_U", "PWM_V", "PWM_W", "BRAKE_PWM", "ECAT_SCK", "ECAT_MOSI",
                            "ECAT_CS_N", "ECAT_RST_N", "ENC_SCK", "ENC_MOSI", "ENC_CS_N")}
IO.update({n: "input" for n in PORTS if n not in IO})
IO["FAULT_N"] = "bidirectional"
IO["ECAT_RST_N"] = "bidirectional"  # LAN9252 RST# is also an open-drain output during POR (P4)

PIN_PLAN = {  # pin name -> net (D-015)
    "PA0": "ADC_IU", "PA1": "ADC_IV", "PB1": "ADC_IW", "PB12": "ADC_IBUS", "PA3": "ADC_VBUS",
    "PB0": "ADC_NTC_BRD", "PB2": "ADC_NTC_MOT",
    "PA8": "PWM_W", "PA9": "PWM_V", "PA10": "PWM_U", "PA11": "BRAKE_PWM",  # D-049: U and W swapped (lane order)
    "PB10": "FAULT_N", "PA12": "DRV_EN",
    # D-055: the two SPI buses swapped pins. ECAT on SPI3 (AF6) on the west edge, facing the
    # LAN9252; the encoder on SPI1 (AF5) on the south-east corner.
    "PA4": "ENC_CS_N", "PA5": "ENC_SCK", "PA6": "ENC_MISO", "PA7": "ENC_MOSI",
    "PB13": "ECAT_IRQ", "PB7": "ECAT_SYNC0", "PB6": "ECAT_SYNC1", "PB14": "ECAT_RST_N",
    "PB3": "ECAT_SCK", "PB4": "ECAT_MISO", "PB5": "ECAT_MOSI", "PA15": "ECAT_CS_N",
    "PA13": "SWDIO", "PA14": "SWCLK", "PB9": "UART_TX", "PB11": "UART_RX",
    "PC13": "LED_STATUS_N", "PC14-OSC32_IN": "LED_FAULT_N", "PC15-OSC32_OUT": "LED_ECAT_ERR_N",
    "PB8-BOOT0": "BOOT0", "PA2": "SPARE_PA2", "PB15": "SPARE_PB15",
}


def vcap(ref, x, y, value, desc, top, bottom="GND"):
    return Part(ref, CAP, x, y, 90, value, {"Description": desc}, {"2": top, "1": bottom}, stub=100)


def res(ref, x, y, value, desc, a, b, rot=0):
    return Part(ref, RES, x, y, rot, value, {"Description": desc}, {"1": a, "2": b}, stub=100)


def tp(ref, x, y, net):
    return Part(ref, TP, x, y, 90, "TP", {"Description": "Test pad 1.0 mm"}, {"1": net}, stub=100)


def build():
    s = Sheet(PATH, POWER, PORTS, IO)
    nets = {name: net for name, net in PIN_PLAN.items()}
    nets.update({"VDD": "+3V3", "VSS": "GND", "VBAT": "+3V3", "VDDA": "+3V3A", "VREF+": "+3V3A",
                 "VSSA": "GND", "PG10-NRST": "NRST", "PF0-OSC_IN": "OSC_IN", "PF1-OSC_OUT": "OSC_OUT"})
    s.add(Part("U301", STM32G474, 7000, 14600, 0, "STM32G474CET6",
               {"Manufacturer": "STMicroelectronics", "Manufacturer Part Number": "STM32G474CET6",
                "Description": "MCU Cortex-M4F 170 MHz 512 KB, HRTIM, LQFP48"}, nets))
    # decoupling (DS12288 Fig. 16: 100 nF per VDD + 4.7 uF; VDDA 1 uF + 10 nF -> 100 nF per AN5093;
    # VREF+ 1 uF + 100 nF; VBAT tied to VDD with 100 nF per AN5093)
    x = 1200
    for i, (val, desc, rail) in enumerate([
            ("100nF", "CAP 100nF 16V X7R 0402 (VDD pin 24)", "+3V3"),
            ("100nF", "CAP 100nF 16V X7R 0402 (VDD pin 36)", "+3V3"),
            ("100nF", "CAP 100nF 16V X7R 0402 (VDD pin 48)", "+3V3"),
            ("4.7uF", "CAP 4.7uF 10V X7R 0603 (VDD bulk)", "+3V3"),
            ("100nF", "CAP 100nF 16V X7R 0402 (VBAT)", "+3V3"),
            ("1uF", "CAP 1uF 10V X7R 0402 (VDDA)", "+3V3A"),
            ("100nF", "CAP 100nF 16V X7R 0402 (VDDA)", "+3V3A"),
            ("1uF", "CAP 1uF 10V X7R 0402 (VREF+)", "+3V3A"),
            ("100nF", "CAP 100nF 16V X7R 0402 (VREF+)", "+3V3A")]):
        s.add(vcap(f"C{301 + i}", x + i * 600, 15600, val, desc, rail))
    # reset, boot
    s.add(vcap("C310", 1200, 12400, "100nF", "CAP 100nF 16V X7R 0402 (NRST)", "NRST"))
    s.add(res("R301", 1200, 11000, "10k", "RES 10k 1% 0402 (BOOT0 pull-down: boot from Flash)",
              "BOOT0", "GND", rot=90))
    s.add(tp("TP301", 1800, 11400, "BOOT0"))
    # HSE crystal 24 MHz
    s.add(Part("Y301", XTAL4, 2800, 9400, 0, "24MHz",
               {"Manufacturer": "NDK", "Manufacturer Part Number": "NX2016SA-24M-EXS00A-CS08664",
                "Description": "Crystal 24 MHz 8 pF 2016"},
               {"1": "OSC_IN", "3": "OSC_OUT", "2": "GND"}, stub=100))
    s.add(vcap("C311", 2200, 8600, "10pF", "CAP 10pF 50V C0G 0402 (HSE load)", "OSC_IN"))
    s.add(vcap("C312", 3400, 8600, "10pF", "CAP 10pF 50V C0G 0402 (HSE load)", "OSC_OUT"))
    # SWD (Tag-Connect TC2030-NL, pads only). SWO pad left open: PB3 is the ECAT SCK (D-055).
    s.add(Part("J301", TC2030, 2000, 6800, 0, "TC2030-NL",
               {"Manufacturer": "Tag-Connect", "Manufacturer Part Number": "TC2030-IDC-NL (footprint only)",
                "Description": "SWD programming pads"},
               {"1": "+3V3", "2": "SWDIO", "3": "NRST", "4": "SWCLK", "5": "GND", "6": None}))
    # status LEDs: sink-only PC13..15 (3 mA max), active low, ~1.2 mA
    for i, (net, col, name) in enumerate([("LED_STATUS_N", "Green", "STATUS"),
                                          ("LED_FAULT_N", "Red", "FAULT"),
                                          ("LED_ECAT_ERR_N", "Red", "ECAT ERR")]):
        y = 5200 - i * 700
        s.add(res(f"R{302 + i}", 13200, y, "1k", "RES 1k 1% 0402 (LED)", "+3V3", f"=LED{i}_A"))
        s.add(Part(f"D{301 + i}", LED, 13600, y, 0, col,
                   {"Description": f"LED {col} 0603, {name}"}, {"2": f"=LED{i}_A", "1": net}, stub=100))
    # driver enable network
    s.add(res("R305", 13200, 8400, "3.3k", "RES 3.3k 1% 0402 (DRV_EN to EN net)", "DRV_EN", "FAULT_N"))
    s.add(res("R306", 15000, 7900, "100k", "RES 100k 1% 0402 (EN default low)", "FAULT_N", "GND", rot=90))
    # test pads: UART, SPI buses, spares
    # D-055: TP304-307 carry the encoder bus (east rim, by its new MCU pins), TP308-311 the ECAT bus
    for i, net in enumerate(["UART_TX", "UART_RX", "ENC_SCK", "ENC_MOSI", "ENC_MISO", "ENC_CS_N",
                             "ECAT_SCK", "ECAT_MOSI", "ECAT_MISO", "ECAT_CS_N", "SPARE_PA2", "SPARE_PB15"]):
        s.add(tp(f"TP{302 + i}", 17400, 14400 - i * 300, net))
    # signals used more than once on this sheet (MCU pin + test pad or resistor): one port
    # each, wired to a net label, in free space; the MCU pins and test pads carry labels
    s.port_row(["ECAT_SCK", "ECAT_MOSI", "ECAT_MISO", "ECAT_CS_N", "ENC_SCK", "ENC_MOSI",
                "ENC_MISO", "ENC_CS_N", "FAULT_N"], 11800, 14000, "R")
    return s
