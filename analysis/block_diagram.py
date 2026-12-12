# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib"]
# ///
"""System block diagram for docs/requirements.md (Phase 1).

Run from the project folder:
  uv run analysis/block_diagram.py
Writes docs/figures/p1_block_diagram.png and .svg (the Phase 1 proposal, kept as the record), and
docs/figures/p6_block_diagram_as_built.png and .svg (Rev A as released: 74 mm board, D-026; SYNC1 only,
D-058; LAN9252 LEDs removed, D-062; encoder on the LAN9252's SPI bus, D-063).
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parent.parent / "docs" / "figures"

# Colour per domain (muted, prints well in greyscale too)
C = {
    "power": ("#fbe3d0", "#c2622d"),  # fill, edge
    "sense": ("#dbe8f6", "#2f6aa6"),
    "ctrl": ("#dff0dc", "#3c8a3a"),
    "comms": ("#ebe0f3", "#7a4aa0"),
    "supply": ("#ececec", "#6b6b6b"),
    "ext": ("#ffffff", "#333333"),
}

# name: (x, y, w, h, domain, title, detail)
BOXES = {
    "vin": (1, 50, 10, 8, "ext", "48 V IN", "60 V abs max\none input per joint"),
    "prot": (14, 50, 13, 8, "power", "Input protection", "SMDJ60CA TVS, TPS48000\n+ 2 back-to-back FETs"),
    "ibus": (30, 50, 11, 8, "sense", "Bus current", "1 mOhm shunt\n+ INA241A1"),
    "dcl": (44, 50, 11, 8, "power", "DC link", "22 uF hybrid + 0.47 uH\n6x 4.7 uF 1210/phase"),
    "gan": (58, 50, 15, 8, "power", "3x GaN half bridge", "proposed: 2x EPC2367\n+ LMG1210 each"),
    "shunt": (76, 50, 10, 8, "sense", "Inline shunts", "3x 1 mOhm WSK1216\nKelvin sensed"),
    "motor": (89, 50, 10, 8, "ext", "BLDC motor", "U V W\n20 A RMS cont.\n40 A RMS 2 s"),
    "tree": (14, 30, 13, 13, "supply", "Power tree", "LM5163 48 V -> 5 V\n(gate drive VDD)\nTPS62821 5 V -> 3.3 V\n(MCU, LAN9252,\nINA241, encoder)"),
    "vbus": (30, 35, 11, 7, "sense", "Bus voltage", "divider -> ADC\nOV comparator"),
    "brake": (44, 35, 11, 7, "power", "Brake chopper", "optional (DNP)\next. resistor"),
    "ntc": (58, 35, 11, 7, "sense", "Temperature", "NTC at power stage\nmotor winding input"),
    "csa": (76, 35, 10, 7, "sense", "3x INA241A1", "phase current amps\nPWM rejection"),
    "ocp": (89, 35, 10, 7, "sense", "Overcurrent", "2x TLV9024 window,\nwired-OR -> BKIN"),
    "ecat_con": (1, 12, 10, 12, "ext", "EtherCAT", "IN / OUT\nJST GH 4-pin\n100 Ohm diff"),
    "mag": (14, 13, 11, 10, "comms", "Magnetics", "4x Bourns SM453229\n+ 4 CM chokes"),
    "esc": (28, 11, 15, 14, "comms", "LAN9252I/ML", "EtherCAT slave\n2 PHYs, SPI PDI\nEEPROM, 25 MHz\nRUN LED (ERR from MCU)"),
    "mcu": (48, 9, 26, 18, "ctrl", "STM32G474CET6", "170 MHz Cortex-M4F\nTIM1/HRTIM PWM, BKIN\n5x 12-bit ADC\nCOMP + DAC\nSWD, crystal, LEDs"),
    "enc": (77, 13, 11, 10, "sense", "AS5047U / P", "on-axis magnetic\n14-bit, SPI\nboard centre,\nmotor side"),
    "magnet": (91, 14, 8, 8, "ext", "Magnet", "diametric\non rotor shaft"),
}


# Rev A as built (Phase 6): only the boxes whose text changed after Phase 1
AS_BUILT_BOXES = {
    "vin": (1, 50, 10, 8, "ext", "48 V IN", "24 to 58 V\nsurvives 60 V"),
    "gan": (58, 50, 15, 8, "power", "3x GaN half bridge", "2x EPC2367\n+ LMG1210 each"),
    "esc": (28, 11, 15, 14, "comms", "LAN9252I/ML", "EtherCAT slave\n2 PHYs, SPI PDI\nEEPROM, 25 MHz\nERR LED from MCU"),
    "enc": (77, 13, 11, 10, "sense", "AS5047U", "on-axis magnetic\n14-bit SPI on\nthe LAN9252 bus\nmotor side"),
}


def box(ax, key):
    x, y, w, h, dom, title, detail = BOXES[key]
    fill, edge = C[dom]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=0.8",
                                fc=fill, ec=edge, lw=1.3))
    ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top",
            fontsize=8.6, fontweight="bold", color="#1a1a1a")
    ax.text(x + w / 2, y + h - 3.6, detail, ha="center", va="top",
            fontsize=6.6, color="#333333", linespacing=1.25)


def anchor(key, side, frac=0.5):
    x, y, w, h = BOXES[key][:4]
    return {
        "l": (x - 0.25, y + h * frac),
        "r": (x + w + 0.25, y + h * frac),
        "t": (x + w * frac, y + h + 0.25),
        "b": (x + w * frac, y - 0.25),
    }[side]


def arrow(ax, a, b, label=None, color="#444444", lw=1.2, style="-|>", both=False,
          rad=0.0, lpos=0.5, loff=(0, 0.8), fs=6.3):
    st = "<|-|>" if both else style
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=st, mutation_scale=9, color=color,
                                 lw=lw, connectionstyle=f"arc3,rad={rad}",
                                 shrinkA=0, shrinkB=0))
    if label:
        mx = a[0] + (b[0] - a[0]) * lpos + loff[0]
        my = a[1] + (b[1] - a[1]) * lpos + loff[1]
        ax.text(mx, my, label, ha="center", va="bottom", fontsize=fs, color=color)


def main(as_built=False):
    if as_built:
        BOXES.update(AS_BUILT_BOXES)
    fig, ax = plt.subplots(figsize=(13.5, 7.6))
    ax.set_xlim(-1, 101)
    ax.set_ylim(2, 63)
    ax.axis("off")

    for k in BOXES:
        box(ax, k)

    pw = "#c2622d"  # power path colour
    # main power path
    for a, b in [("vin", "prot"), ("prot", "ibus"), ("ibus", "dcl"), ("dcl", "gan"),
                 ("gan", "shunt"), ("shunt", "motor")]:
        arrow(ax, anchor(a, "r"), anchor(b, "l"), color=pw, lw=2.2)
    ax.text(50, 60.3, "48 V power path (100 V rated parts)", ha="center",
            fontsize=7.5, color=pw)

    # supply tree and brake
    arrow(ax, anchor("prot", "b"), anchor("tree", "t"), color=pw, lw=1.2)
    arrow(ax, anchor("dcl", "b"), anchor("brake", "t"), color=pw, lw=1.2)
    arrow(ax, anchor("ibus", "b"), anchor("vbus", "t"), color="#2f6aa6")

    # sensing
    sc = "#2f6aa6"
    arrow(ax, anchor("shunt", "b"), anchor("csa", "t"), "Kelvin", color=sc, loff=(1.8, 0))
    arrow(ax, anchor("csa", "r"), anchor("ocp", "l"), color=sc)
    arrow(ax, (63.5, 49.75), (63.5, 42.25), "thermal", color=sc, style="-",
          loff=(2.6, -0.6))

    # analog into the MCU
    arrow(ax, anchor("csa", "b", 0.4), (73.2, 27.25), "Ia Ib Ic", color=sc,
          lpos=0.5, loff=(3.4, -0.6))
    arrow(ax, anchor("vbus", "b"), anchor("mcu", "t", 0.1), "Vbus, Ibus", color=sc,
          lpos=0.5, loff=(-3.5, 0))
    arrow(ax, (63.5, 34.75), (63.5, 27.25), "T", color=sc, loff=(0.9, 0))
    # break input
    arrow(ax, anchor("ocp", "b"), anchor("mcu", "r", 0.82), "BKIN\n(no firmware)",
          color="#b02a2a", lw=1.6, rad=-0.25, lpos=0.5, loff=(8.6, -4.2))
    # PWM out
    arrow(ax, (71.5, 27.25), (71.5, 49.75), "6x PWM", color="#3c8a3a", lw=1.6,
          lpos=0.42, loff=(2.35, 0))
    arrow(ax, anchor("mcu", "t", 0.25), anchor("brake", "b", 0.6), "brake", color="#3c8a3a",
          lpos=0.55, loff=(2.3, 0))

    # comms
    cc = "#7a4aa0"
    arrow(ax, anchor("ecat_con", "r"), anchor("mag", "l"), color=cc, both=True)
    arrow(ax, anchor("mag", "r"), anchor("esc", "l"), color=cc, both=True)
    arrow(ax, anchor("esc", "r"), anchor("mcu", "l"), "SPI + IRQ\nSYNC1" if as_built else "SPI + IRQ\nSYNC0/1", color=cc,
          both=True, loff=(0, 0.5))
    arrow(ax, anchor("mcu", "r", 0.4), anchor("enc", "l"), None,
          color="#2f6aa6", both=True, loff=(0, 0.5))
    ax.annotate("", xy=anchor("enc", "r"), xytext=anchor("magnet", "l"),
                arrowprops=dict(arrowstyle="-", ls=(0, (2, 2)), color="#555555"))
    ax.text(89.6, 16.2, "B", ha="center", fontsize=6.3, color="#555555")

    ax.text(0, 3.0, "GaN Joint Drive Rev A: system block diagram" + (" (as built)" if as_built else " (Phase 1)"), fontsize=9,
            fontweight="bold", color="#1a1a1a")
    ax.text(100, 3.0, "74 mm round board, 6 layers, mounted behind the motor" if as_built
            else "round board, 60 to 68 mm (size study), mounted behind the motor", fontsize=7.5,
            ha="right", color="#555555")

    OUT.mkdir(parents=True, exist_ok=True)
    name = "p6_block_diagram_as_built" if as_built else "p1_block_diagram"
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight")
    fig.savefig(OUT / f"{name}.svg", bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT / f"{name}.png")


if __name__ == "__main__":
    main()
    main(as_built=True)
