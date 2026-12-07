"""Sheet 05: AS5047U on-axis magnetic encoder (board centre, motor-facing side).

3.3 V mode: VDD tied to VDD3V3 (AS5047U v1-01 p.11); 100 nF + 1 uF on that node
satisfies both the 3.3 V figure (100 nF) and the pin table (1 uF on VDD3V3).
TEST to GND (pin table). CSn pull-up keeps the encoder deselected while the MCU
is in reset. ABI/UVW/PWM outputs unused, left open (allowed by the pin notes).
"""

from core import Part, Sheet
from symbols_generic import CAP, RES
from symbols_ic import AS5047U

PATH = r"C:\Users\Public\Documents\Altium\GaN_Joint_Drive\05_Position_Sensing.SchDoc"
POWER = {"+3V3": "bar", "GND": "power_ground"}
PORTS = ["ENC_SCK", "ENC_MOSI", "ENC_MISO", "ENC_CS_N"]
IO = {"ENC_SCK": "input", "ENC_MOSI": "input", "ENC_MISO": "output", "ENC_CS_N": "input"}


def build():
    s = Sheet(PATH, POWER, PORTS, IO)
    s.add(Part("U501", AS5047U, 5000, 7600, 0, "AS5047U-HTSM",
               {"Manufacturer": "ams OSRAM / Infineon", "Manufacturer Part Number": "AS5047U-HTSM-TSSOP14",
                "Description": "14-bit magnetic rotary encoder, SPI with CRC, on axis"},
               {"1": "ENC_CS_N", "2": "ENC_SCK", "4": "ENC_MOSI", "3": "ENC_MISO",
                "11": "+3V3", "12": "+3V3", "13": "GND", "5": "GND",
                "7": None, "6": None, "14": None, "10": None, "9": None, "8": None}))
    s.add(Part("C501", CAP, 7300, 7900, 90, "100nF", {"Description": "CAP 100nF 16V X7R 0402"},
               {"2": "+3V3", "1": "GND"}, stub=100))
    s.add(Part("C502", CAP, 7900, 7900, 90, "1uF", {"Description": "CAP 1uF 10V X7R 0402 (VDD3V3)"},
               {"2": "+3V3", "1": "GND"}, stub=100))
    s.add(Part("R501", RES, 3200, 8800, 90, "10k", {"Description": "RES 10k 1% 0402 (CSn pull-up)"},
               {"2": "+3V3", "1": "ENC_CS_N"}, stub=100))
    return s
