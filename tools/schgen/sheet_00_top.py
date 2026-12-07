"""Top sheet: one sheet symbol per functional block, entries matched to the
ports of each child sheet (same names and I/O types), joined by net labels.
Supply rails are not carried by entries: power ports are global in Altium.
"""

import importlib

from core import Sheet

PATH = r"C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.SchDoc"

# module, sheet name, file, x (top-left), y (top-left), width, entry side (0 left, 1 right)
BLOCKS = [
    ("sheet_01_power", "Power_Stage", "01_Power_Stage.SchDoc", 1200, 9900, 2400, 1),
    ("sheet_02_sensing", "Current_Sensing", "02_Current_Sensing.SchDoc", 1200, 7900, 2400, 1),
    ("sheet_06_power_protection", "Power_Protection", "06_Power_Protection.SchDoc", 1200, 5000, 2400, 1),
    ("sheet_03_controller", "Controller", "03_Controller.SchDoc", 7400, 9900, 2400, None),
    ("sheet_04_ethercat", "EtherCAT", "04_EtherCAT.SchDoc", 12600, 9900, 2400, 0),
    ("sheet_05_encoder", "Position_Sensing", "05_Position_Sensing.SchDoc", 12600, 8300, 2400, 0),
]
# Controller entries face the block they talk to
CTRL_RIGHT = {"ECAT_SCK", "ECAT_MOSI", "ECAT_MISO", "ECAT_CS_N", "ECAT_IRQ", "ECAT_SYNC0",
              "ECAT_SYNC1", "ECAT_RST_N", "ENC_SCK", "ENC_MOSI", "ENC_MISO", "ENC_CS_N"}


class TopSheet(Sheet):
    pass


def build():
    s = TopSheet(PATH, {})
    for mod_name, name, file, x, y, w, side in BLOCKS:
        mod = importlib.import_module(mod_name)
        ports, io = mod.PORTS, mod.IO
        if side is None:
            left = [p for p in ports if p not in CTRL_RIGHT]
            right = [p for p in ports if p in CTRL_RIGHT]
        else:
            left, right = (ports, []) if side == 0 else ([], ports)
        h = (max(len(left), len(right)) + 1) * 100
        s.extra_ops.append({"op": "sheet_symbol", "name": name, "file": file, "x": x, "y": y, "w": w, "h": h})
        for k, (lst, sd) in enumerate(((left, 0), (right, 1))):
            for i, net in enumerate(lst):
                dist = (i + 1) * 100
                s.extra_ops.append({"op": "sheet_entry", "name": net, "side": sd, "dist": dist,
                                    "io_type": io.get(net, "unspecified")})
        # stubs and labels on the top sheet join entries of the same name
        for lst, sd in ((left, 0), (right, 1)):
            for i, net in enumerate(lst):
                ey = y - (i + 1) * 100
                ex = x if sd == 0 else x + w
                tx = ex - 300 if sd == 0 else ex + 300
                s.extra_ops.append({"op": "add_wire", "points": [[ex, ey], [tx, ey]]})
                s.extra_ops.append({"op": "add_net_label", "x": tx, "y": ey, "text": net,
                                    "orientation": 0, "justification": 5 if sd == 0 else 3})
    notes = [
        "GaN JOINT DRIVE REV A: HIERARCHY",
        "48 V nominal (60 V max) three-phase GaN inverter, 20 A RMS continuous, 40 A RMS for 2 s,",
        "100 kHz PWM, EtherCAT, on-axis magnetic encoder; 68 mm round board behind the motor.",
        "Supply rails VBUS, +5V, +3V3, +3V3A and GND are global power ports, not sheet entries.",
        "Sheet entries of the same name are joined by the net labels on this sheet.",
        "Design record: docs/design_log.md (D-xxx decisions, C-xxx calculations, Q-xxx questions).",
    ]
    for i, line in enumerate(notes):
        s.text(1200, 3400 - 250 * i, line)
    return s


PORTS, IO = [], {}
