"""M8 (1/n): the digital nets (EtherCAT SPI and interrupts, EEPROM, straps, LEDs, debug, U601's low-voltage pins),
then the lone supply and GND pads (plane vias, or a short link where no plane is under them), and CHASSIS."""
import board_plan as BP
from shapely.geometry import Point
S = ["L1", "L3", "L6"]
W = 0.15
DIGITAL = ["ECAT_SCK", "ECAT_MOSI", "ECAT_MISO", "ECAT_CS_N", "ECAT_IRQ", "ECAT_SYNC0", "ECAT_SYNC1",
           "EE_SCL", "EE_SDA", "LAN_A1", "LAN_GP0", "LAN_GP1", "LAN_GP2", "LAN_GP3", "LAN_GP4", "LAN_GP5", "LAN_GP6",
           "LAN_GP9", "LAN_GP11", "LAN_GP12", "LAN_GP13", "LAN_GP14", "LAN_GP15", "OSC_OE",
           "LINK0", "LINK1", "LINK0_A", "LINK1_A", "RUNLED_N", "RUN_K",
           "LED_STATUS_N", "LED_FAULT_N", "LED_ECAT_ERR_N", "NetD301_2", "NetD302_2", "NetD303_2", "LED_PWR_A",
           "UART_RX", "UART_TX", "SWCLK", "SWDIO", "SPARE_PA2", "SPARE_PB15",
           "EN_UV", "OV_SNS", "INP_TPS", "ISCP", "TMR", "PWR_FLT_GD", "PWR_FLT_N", "PG3", "PG5"]
P3V3 = BP.POURS[("+3V3", "L5")][0]
LONE_3V3 = ["TP606-1", "R625-2", "R614-2", "R607-2", "R501-2", "R414-2", "R413-2", "R407-2", "R404-2", "R403-2",
            "R402-2", "R304-1", "R303-1", "R302-1", "J301-1", "D401-2"]
LONE_GND = ["R410-1", "R409-1", "C215-1", "Y301-2", "Y301-4", "TP609-1", "RT601-1", "RN404-8", "RN404-7", "RN403-8",
            "RN403-7", "RN403-6", "RN403-5", "RN401-8", "RN401-7", "RN401-6", "RN401-5", "R406-1", "R405-1", "R306-2",
            "R301-2", "R219-1", "R215-1", "R211-1", "J603-2", "J301-5", "D602-1", "D403-1", "D402-1", "C619-1",
            "C618-1", "C423-1", "C312-1", "C311-1", "C310-1", "C309-1", "C308-1", "C307-1", "C306-1", "C304-1",
            "C214-1", "C213-1", "C212-1", "C211-1", "C208-1", "C207-1", "C206-1", "C205-1"]


def pad_xy(term):
    for o in BP.objs:
        if o[0] == "pad" and o[5].rstrip("*") == term:
            c = o[4].centroid
            return c.x, c.y
    raise KeyError(term)


supply, via_ed = [], []
for t in LONE_3V3:          # a via into the L5 +3V3 plane where the pad is over it (or within 3 mm), else a link
    x, y = pad_xy(t)
    if P3V3.buffer(-0.5).distance(Point(x, y)) < 3.0:
        supply.append(("via_in", "+3V3", t, 0.45, P3V3.buffer(-0.5)))
        via_ed.append(t)
# the model has no L5 plane, so pads given a plane via above still look apart: skip them in the join
supply.append(("join", "+3V3", S, 0.3, 0.45, tuple(via_ed)))
TASKS = (
    [("join", n, S, W) for n in DIGITAL]
    + supply
    + [("join", "+3V3A", S, 0.3), ("join", "+5V", S, 0.3)]
    + [("via_pad", "GND", t, 0.55) for t in LONE_GND]
    + [("trk", "CHASSIS", "L1", [(0.85, 26.5), (0.85, 25.0)], 0.5),
       ("trk", "CHASSIS", "L1", [(-0.85, 26.5), (-0.85, 25.0)], 0.5)]
)
