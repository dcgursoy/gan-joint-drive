"""Sheet 01: three GaN half bridges, DC-link ceramics, inline phase shunts.

Per phase: 2 x EPC2367 + LMG1210 in PWM mode (D-014: hardware dead time and
EN shutdown), BAT46WJ bootstrap diode, 0.47 uF bootstrap cap, 0 Ohm gate
resistors (tunable), 6 x 4.7 uF 100 V 1210 + 100 nF + 10 nF 100 V 0603 at the
FETs, WSK1216 1 mOhm Kelvin shunt in series with the motor lead.
"""

from core import Part, Sheet
from symbols_generic import CAP, RES, SHUNT4, TP, PAD, D_SCHOTTKY
from symbols_ic import EPC2367, LMG1210

PATH = r"C:\Users\Public\Documents\Altium\GaN_Joint_Drive\01_Power_Stage.SchDoc"
POWER = {"VBUS": "bar", "+5V": "bar", "GND": "power_ground"}
PHASES = ["U", "V", "W"]
PORTS = [f"PWM_{p}" for p in PHASES] + ["FAULT_N"] + \
        [f"ISNS_{p}_{s}" for p in PHASES for s in ("P", "N")]
IO = {n: ("input" if n.startswith(("PWM", "FAULT")) else "output") for n in PORTS}
IO["FAULT_N"] = "bidirectional"  # wired-OR open-drain node shared with sheets 02 and 03

MPN = {
    "fet": {"Manufacturer": "EPC", "Manufacturer Part Number": "EPC2367"},
    "drv": {"Manufacturer": "Texas Instruments", "Manufacturer Part Number": "LMG1210RVRR"},
    "dbst": {"Manufacturer": "Nexperia", "Manufacturer Part Number": "BAT46WJ,115"},
    "cdc": {"Manufacturer": "Samsung", "Manufacturer Part Number": "CL32B475KCIZNWE"},
    "chf1": {"Manufacturer": "Murata", "Manufacturer Part Number": "GRM188R72A104KA35D"},
    "chf2": {"Manufacturer": "Samsung", "Manufacturer Part Number": "CL10B103KC8NNNC"},
    "shunt": {"Manufacturer": "Vishay Dale", "Manufacturer Part Number": "WSK12161L000FEA"},
}


def vcap(ref, x, y, value, desc, top, bottom="GND", extra=None):
    params = {"Description": desc, **(extra or {})}
    return Part(ref, CAP, x, y, 90, value, params, {"2": top, "1": bottom}, stub=100)


def hres(ref, x, y, value, desc, a, b):
    return Part(ref, RES, x, y, 0, value, {"Description": desc}, {"1": a, "2": b}, stub=100)


def build():
    s = Sheet(PATH, POWER, PORTS, IO)
    for k, ph in enumerate(PHASES):
        x0, y0 = 600 + k * 6900, 15800
        b = 100 + 20 * k  # designator base: U 100s, V 120s, W 140s
        sw = f"SW_{ph}"
        # ---- driver: dense pins keep net labels; dead-time resistors drawn as wires ----
        s.add(Part(f"U{b + 1}", LMG1210, x0 + 1300, y0, 0, "LMG1210RVRR",
                   {**MPN["drv"], "Description": f"Half-bridge GaN driver, phase {ph}, PWM mode"},
                   {"19": f"PWM_{ph}", "18": "FAULT_N", "5": f"~DHL_{ph}", "6": f"~DLH_{ph}",
                    "2": "+5V", "4": "+5V", "12": f"HB_{ph}", "10": f"HO_{ph}", "HS": sw, "21": sw,
                    "14": sw, "17": f"BST_{ph}", "8": f"LO_{ph}", "VSS": "GND", "20": "GND",
                    "1": None, "11": None, "15": None}))
        for ref, net, xl, yp, desc in ((f"R{b + 1}", f"DHL_{ph}", x0 + 400, y0 - 700, "RES 34.8k 1% 0402 (DHL, 15 ns)"),
                                       (f"R{b + 2}", f"DLH_{ph}", x0 + 800, y0 - 800, "RES 34.8k 1% 0402 (DLH, 15 ns)")):
            s.add(Part(ref, RES, xl, y0 - 1500, 90, "34.8k", {"Description": desc},
                       {"2": "~" + net, "1": "GND"}, stub=100))
            s.wire((x0 + 1100, yp), (xl, yp), s.end(ref, "2"))
        s.add(vcap(f"C{b + 2}", x0 + 1700, y0 - 2100, "4.7uF", "CAP 4.7uF 10V X7R 0603 (VDD, >=5x CBST)", "+5V"))
        s.add(vcap(f"C{b + 3}", x0 + 2200, y0 - 2100, "100nF", "CAP 100nF 16V X7R 0402 (VDD HF)", "+5V"))
        # ---- bootstrap: BST -> D (anode low, cathode up) -> HB node -> C -> SW ----
        s.add(Part(f"D{b + 1}", D_SCHOTTKY, x0 + 3400, y0 - 1800, 90, "BAT46WJ",
                   {**MPN["dbst"], "Description": "Schottky 100 V 250 mA SOD-323F, bootstrap"},
                   {"2": f"BST_{ph}", "1": f"~HB_{ph}"}, stub=100))
        s.add(vcap(f"C{b + 1}", x0 + 3800, y0 - 1700, "0.47uF", "CAP 0.47uF 16V X7R 0402 (bootstrap)",
                   f"~HB_{ph}", sw))
        yh = y0 - 1400
        s.wire(s.end(f"D{b + 1}", "1"), (x0 + 3400, yh), (x0 + 3800, yh), s.end(f"C{b + 1}", "2"))
        s.tap(f"HB_{ph}", x0 + 3400, yh, "L", 300)
        # ---- half bridge: VBUS -> high FET -> switch node -> low FET -> GND ----
        s.add(Part(f"Q{b + 1}", EPC2367, x0 + 5600, y0 - 500, 0, "EPC2367",
                   {**MPN["fet"], "Description": f"100 V eGaN FET, phase {ph} high side"},
                   {"1": f"~GH_{ph}", "3": "VBUS", "2": "~" + sw}))
        s.add(Part(f"Q{b + 2}", EPC2367, x0 + 5600, y0 - 1300, 0, "EPC2367",
                   {**MPN["fet"], "Description": f"100 V eGaN FET, phase {ph} low side"},
                   {"1": f"~GL_{ph}", "3": "~" + sw, "2": "GND"}))
        s.add(hres(f"R{b + 3}", x0 + 5000, y0 - 500, "0", "RES 0R 0402 (high-side gate, tune on DPT)",
                   f"HO_{ph}", f"~GH_{ph}"))
        s.add(hres(f"R{b + 4}", x0 + 5000, y0 - 1300, "0", "RES 0R 0402 (low-side gate, tune on DPT)",
                   f"LO_{ph}", f"~GL_{ph}"))
        s.wire(s.end(f"R{b + 3}", "2"), s.end(f"Q{b + 1}", "1"))
        s.wire(s.end(f"R{b + 4}", "2"), s.end(f"Q{b + 2}", "1"))
        ysw = y0 - 900
        s.wire(s.end(f"Q{b + 1}", "2"), (x0 + 5700, ysw), s.end(f"Q{b + 2}", "3"))
        s.tap(sw, x0 + 5700, ysw, "R", 400)
        # ---- DC link at the half bridge (D-006): caps between a VBUS rail and a GND rail ----
        yv, yg = y0 - 2900, y0 - 3700
        caps = [(f"C{b + 4 + i}", "4.7uF", "CAP 4.7uF 100V X7R 1210 (1.77 uF at 48 V)", MPN["cdc"]) for i in range(6)]
        caps += [(f"C{b + 10}", "100nF", "CAP 100nF 100V X7R 0603 (HF loop)", MPN["chf1"]),
                 (f"C{b + 11}", "10nF", "CAP 10nF 100V X7R 0603 (HF loop)", MPN["chf2"])]
        xs = [x0 + 600 + i * 600 for i in range(len(caps))]
        for (ref, val, desc, mpn), x in zip(caps, xs):
            s.add(vcap(ref, x, (yv + yg) // 2, val, desc, "~VBUS", "~GND", extra=mpn))
            s.wire(s.end(ref, "2"), (x, yv))
            s.wire(s.end(ref, "1"), (x, yg))
        s.wire((x0 + 300, yv), *[(x, yv) for x in xs])
        s.wire((x0 + 300, yg), *[(x, yg) for x in xs])
        for x in xs[:-1]:
            s.junction(x, yv)
            s.junction(x, yg)
        s.wire((x0 + 300, yv), (x0 + 300, yv + 200))
        s.label("VBUS", x0 + 300, yv + 200, "U")
        s.wire((x0 + 300, yg), (x0 + 300, yg - 200))
        s.label("GND", x0 + 300, yg - 200, "D")
        # ---- output: switch node -> shunt -> phase pad, test pad; Kelvin sense to the ports ----
        yo = y0 - 4800
        s.add(Part(f"R{b + 5}", SHUNT4, x0 + 1600, yo, 0, "1m",
                   {**MPN["shunt"], "Description": "Shunt 1 mOhm 1% 3 W 4-terminal 1216"},
                   {"1": "~" + sw, "2": f"~PH_{ph}", "3": f"~ISNS_{ph}_P", "4": f"~ISNS_{ph}_N"}))
        s.add(Part(f"J{b + 1}", PAD, x0 + 3300, yo, 270, f"MOTOR_{ph}",
                   {"Description": "Motor phase wire, plated hole for AWG14"}, {"1": f"~PH_{ph}"}))
        s.wire((x0 + 1000, yo), s.end(f"R{b + 5}", "1"))
        s.label(sw, x0 + 1000, yo, "L")
        s.wire(s.end(f"R{b + 5}", "2"), (x0 + 2200, yo), (x0 + 2700, yo), s.end(f"J{b + 1}", "1"))
        s.tap(f"PH_{ph}", x0 + 2200, yo, "U", 200)
        s.tp_on(f"TP{b + 1}", x0 + 2700, yo, f"PH_{ph}", f"Test pad 1.0 mm, phase {ph} voltage")
        s.wire(s.end(f"R{b + 5}", "4"), (x0 + 1700, yo - 500), (x0 + 2400, yo - 500))
        s.label(f"ISNS_{ph}_N", x0 + 2400, yo - 500, "R")
        s.wire(s.end(f"R{b + 5}", "3"), (x0 + 1500, yo - 800), (x0 + 2400, yo - 800))
        s.label(f"ISNS_{ph}_P", x0 + 2400, yo - 800, "R")
    # FAULT_N reaches all three driver EN pins: one port wired to a net label, labels at the pins
    s.port_row(["FAULT_N"], 2200, 9600, "L")
    notes = [
        "NOTES",
        "1. LMG1210 in PWM mode (D-014): EN = FAULT_N; low turns both outputs off. Dead time R101/R102 34.8k = 15 ns.",
        "2. Gate resistors R103/R104 0 R: the EPC2367 Miller ratio leaves no room for 2.2 R (false turn-on).",
        "3. Bootstrap BAT46WJ + 0.47 uF; driver VDD 4.7 uF + 100 nF at the pins.",
        "4. DC link per phase: 6 x 4.7 uF 100 V X7R 1210 + 100 nF + 10 nF across each half bridge (C-002, C-003).",
        "5. R105/R125/R145: 1 mOhm 4-terminal shunts; route S1/S2 as Kelvin pairs to the INA241s on sheet 02.",
        "6. Layout: gate return of each EPC2367 is a Kelvin via on source pad 2 next to the gate (EPC2367 Fig. 13).",
        "7. Layout: power-loop return on the first inner layer directly under the FETs and DC-link capacitors.",
    ]
    for i, line in enumerate(notes):
        s.text(1000, 8800 - 250 * i, line)
    return s
