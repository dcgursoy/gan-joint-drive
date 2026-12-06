# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "matplotlib"]
# ///
"""Board-diameter feasibility study (Phase 1, calculation C-004).

Question: does everything fit on a 60 mm round board, and if not, what is the
smallest diameter that works?

Method: an area budget, not a placement.
  1. Every part on the Phase 1 parts list gets a courtyard: its land-pattern
     size from the datasheet, plus 0.25 mm on every side.
  2. Parts are grouped into blocks. Each block gets a routing/spacing factor:
     the ratio of real board area to the sum of courtyards, which accounts for
     fanout, decoupling placement, creepage and switch-node spacing. These
     factors are judgment calls, stated as A-007 in the design log, and the
     result is shown for +/-15 %.
  3. A disc never packs rectangles perfectly. A packing efficiency of 0.85 is
     applied to the usable disc area (A-007).
  4. Two build concepts are compared:
       S  "single-sided": everything on the top (outer) face except the
          encoder. The bottom face is flat for the gap pad (THM-3).
       T  "two-sided": power, input, connectors and magnetics on top. The
          digital core (MCU, LAN9252 and the parts around them) goes on the
          bottom face inside a central pocket machined in the housing, around
          the encoder. The bottom ring outside the pocket stays flat for the
          gap pad.

Run from the project folder:
  uv run analysis/board_size_study.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "docs" / "figures"
MARGIN = 0.25  # mm courtyard margin per side
EDGE = 1.0  # mm keep-out from the board edge (routing + depaneling)
PACKING = 0.85  # rectangles in a disc (A-007)

# DC-link parts (C-002 sets the final counts)
CERAMIC_1210_PER_PHASE = 6  # C-002
BULK_CAPS = [("bulk 22 uF hybrid, Wurth 875575957003, 10 x 10.5 mm", 1, 10.6, 10.6),
             ("input filter inductor 0.47 uH, >= 50 A sat (10 x 10 class, Phase 2)", 1, 10.5, 10.5)]

# (block, part, qty, w, h, source) in mm, land-pattern size before margin
P = []


def add(block, part, qty, w, h, src):
    P.append((block, part, qty, w, h, src))


PH = 3  # phases
# --- power stage, per phase x3 -------------------------------------------
add("power stage", "EPC2367 GaN FET", 2 * PH, 3.3, 3.3, "EPC2367 p.7")
add("power stage", "LMG1210 driver WQFN-19", PH, 3.0, 4.0, "SNOSD12D p.1")
add("power stage", "bootstrap diode SOD-323", PH, 2.5, 1.3, "JEDEC SOD-323 outline")
add("power stage", "0402 gate/VDD/HB passives", 7 * PH, 1.0, 0.5, "EIA 0402")
add("power stage", "0603 bootstrap cap", PH, 1.6, 0.8, "EIA 0603")
add("power stage", "1210 100 V DC-link MLCC", CERAMIC_1210_PER_PHASE * PH, 3.2, 2.5, "EIA 1210")
add("power stage", "0402 100 V HF bypass MLCC", 2 * PH, 1.0, 0.5, "EIA 0402")
add("power stage", "phase shunt WSK1216 (land)", PH, 4.4, 3.6, "Vishay WSK1216")
add("power stage", "INA241 SOT-23-THIN-8", PH, 2.9, 2.8, "SBOSA30D p.1")
add("power stage", "0402 CSA passives", 3 * PH, 1.0, 0.5, "EIA 0402")
add("power stage", "phase wire pad, AWG14 PTH", PH, 4.0, 4.0, "2.0 mm hole, 4.0 mm pad")
# --- DC input and protection -------------------------------------------------
add("input + protection", "input wire pads, AWG14 PTH", 2, 4.0, 4.0, "2.0 mm hole, 4.0 mm pad")
add("input + protection", "TVS SMDJ60CA (SMC land)", 1, 9.6, 6.2, "DO-214AB outline")
add("input + protection", "ISC022N10NM6 5x6", 2, 5.2, 6.2, "Infineon Rev 2.1")
add("input + protection", "TPS48000-Q1 VSSOP-19", 1, 5.1, 3.0, "SLUSEZ1B p.1")
add("input + protection", "0402 controller passives", 6, 1.0, 0.5, "EIA 0402")
add("input + protection", "bus shunt WSK1216 (land)", 1, 4.4, 3.6, "Vishay WSK1216")
add("input + protection", "INA241 bus", 1, 2.9, 2.8, "SBOSA30D")
add("input + protection", "0805 bus divider (100 V rule)", 2, 2.0, 1.25, "EIA 0805")
for name, q, w, h in BULK_CAPS:
    add("input + protection", name, q, w, h, "C-002")
add("input + protection", "brake chopper FET (DNP option)", 1, 5.2, 6.2, "same FET as input")
add("input + protection", "brake resistor wire pads", 2, 3.0, 3.0, "AWG18")
# --- comparators ---------------------------------------------------------------
add("comparators", "TLV9024RTER quad, WQFN-16 3x3", 2, 3.0, 3.0, "SNOSDA3H p.1")
add("comparators", "0402 threshold/pull-up/filter", 26, 1.0, 0.5, "EIA 0402")
# --- supplies ------------------------------------------------------------------
add("supplies", "LM5163/LM5164 SO PowerPAD-8", 1, 4.9, 6.0, "SNVSAU4D p.1")
add("supplies", "buck inductor, shielded 6x6", 1, 6.0, 6.0, "typical 6 x 6 mm part (C-xxx in Phase 2)")
add("supplies", "1210 100 V input caps", 2, 3.2, 2.5, "EIA 1210")
add("supplies", "0805 output caps", 2, 2.0, 1.25, "EIA 0805")
add("supplies", "0402 FB/RON/boot", 5, 1.0, 0.5, "EIA 0402")
add("supplies", "TPS62821 2x1.5", 1, 2.0, 1.5, "TI TPS62821")
add("supplies", "470 nH 2016 inductor", 1, 2.0, 1.6, "EIA 2016")
add("supplies", "0603/0402 buck passives", 5, 1.6, 0.8, "EIA 0603")
# --- MCU -----------------------------------------------------------------------
add("MCU", "STM32G474CET6 LQFP48", 1, 9.0, 9.0, "DS12288")
add("MCU", "0402 decoupling/filters", 16, 1.0, 0.5, "EIA 0402")
add("MCU", "24 MHz crystal NX2016SA", 1, 2.0, 1.6, "NDK NX2016SA")
add("MCU", "SWD Tag-Connect TC2030-NL", 1, 8.0, 4.5, "Tag-Connect (approx.)")
add("MCU", "status LEDs 0603 + R", 4, 2.6, 0.8, "EIA 0603 + 0402")
# --- EtherCAT core (LAN9252 and its local parts) -------------------------------------
add("EtherCAT core", "LAN9252I/ML VQFN-64", 1, 9.0, 9.0, "DS00001909C")
add("EtherCAT core", "0402 decoupling + 49.9 R + CT caps", 32, 1.0, 0.5, "EIA 0402")
add("EtherCAT core", "0603 ferrite beads", 3, 1.6, 0.8, "EIA 0603")
add("EtherCAT core", "25 MHz crystal 3225", 1, 3.2, 2.5, "ECS-250-12-33B")
add("EtherCAT core", "EEPROM 24LC32A SOT-23-5", 1, 2.9, 2.8, "Microchip")
# --- EtherCAT edge (magnetics + connectors) -----------------------------------------
add("EtherCAT edge", "Bourns SM453229 transformer", 4, 4.7, 3.3, "Bourns REV. 02/22")
add("EtherCAT edge", "common-mode choke 2012", 4, 2.0, 1.25, "Bourns SRF2012 (UNVERIFIED)")
add("EtherCAT edge", "Bob-Smith 75 R 0402 + 1 nF 2 kV 1206", 4, 1.0, 0.5, "EIA")
add("EtherCAT edge", "1206 2 kV caps", 2, 3.2, 1.6, "EIA 1206")
add("EtherCAT edge", "JST GH SM04B-GHS-TB", 2, 8.25, 5.4, "JST eGH p.3 (depth provisional)")
add("EtherCAT edge", "RUN/link LEDs + R", 3, 2.6, 0.8, "EIA")
# --- encoder (always bottom centre) ------------------------------------------------
add("encoder", "AS5047P TSSOP-14", 1, 5.0, 6.4, "AS5047P v2-00")
add("encoder", "0402/0603 encoder caps", 3, 1.6, 0.8, "EIA")
# --- mechanical, test, misc ---------------------------------------------------------
add("mech + test", "mounting hole M2.5, 6 mm keep-out", 3, 6.0 - 2 * MARGIN, 6.0 - 2 * MARGIN, "A-007")
add("mech + test", "test pad 1.0 mm", 26, 1.0, 1.0, "TST-1 list")
add("mech + test", "fiducial", 3, 1.5, 1.5, "")
add("mech + test", "NTC 0402 + motor-temp JST GH 2-pin", 1, 5.75, 5.4, "JST eGH")
add("mech + test", "0402 temp-sense passives", 3, 1.0, 0.5, "EIA 0402")

# Block routing/spacing factors (A-007)
FACTOR = {
    "power stage": 1.35,
    "input + protection": 1.30,
    "comparators": 1.50,
    "supplies": 1.40,
    "MCU": 1.80,
    "EtherCAT core": 1.70,
    "EtherCAT edge": 1.40,
    "encoder": 1.50,
    "mech + test": 1.00,
}

# Which face each block goes on in each concept
SIDE = {
    "S": {b: ("bottom-centre" if b == "encoder" else "top") for b in FACTOR},
    "T": {b: ("bottom-centre" if b in ("encoder", "MCU", "EtherCAT core") else "top")
          for b in FACTOR},
}


def courtyard(w, h):
    return (w + 2 * MARGIN) * (h + 2 * MARGIN)


def block_areas(scale=1.0):
    raw = {}
    for b, _, q, w, h, _ in P:
        raw[b] = raw.get(b, 0.0) + q * courtyard(w, h)
    return raw, {b: raw[b] * FACTOR[b] * scale for b in raw}


def diameter_for(area_needed):
    """Disc diameter whose usable area (minus edge keep-out) fits area_needed."""
    usable = area_needed / PACKING
    return 2 * np.sqrt(usable / np.pi) + 2 * EDGE


def main():
    raw, real = block_areas()
    print(f"{'block':20} {'courtyards':>11} {'factor':>7} {'board area':>11}")
    for b in FACTOR:
        print(f"{b:20} {raw[b]:9.0f} mm2 {FACTOR[b]:7.2f} {real[b]:9.0f} mm2")
    print(f"{'total':20} {sum(raw.values()):9.0f} mm2 {'':7} {sum(real.values()):9.0f} mm2")

    print("\nDiameter needed (packing 0.85, 1 mm edge keep-out):")
    results = {}
    for concept, desc in (("S", "single-sided (bottom = gap pad + encoder only)"),
                          ("T", "two-sided (digital core in a bottom pocket)")):
        out = []
        for k in (0.85, 1.0, 1.15):
            _, r = block_areas(k)
            top = sum(v for b, v in r.items() if SIDE[concept][b] == "top")
            bot = sum(v for b, v in r.items() if SIDE[concept][b] == "bottom-centre")
            out.append((k, top, bot, diameter_for(top), 2 * np.sqrt(bot / PACKING / np.pi)))
        results[concept] = out
        print(f"  Concept {concept}: {desc}")
        for k, top, bot, d, pocket in out:
            print(f"    factors x{k:.2f}: top {top:5.0f} mm2 -> board >= {d:4.1f} mm;"
                  f"  bottom-centre {bot:4.0f} mm2 -> pocket >= {pocket:4.1f} mm")

    disc60 = np.pi * (30 - EDGE) ** 2 * PACKING
    print(f"\nA 60 mm board offers {disc60:.0f} mm2 of packable area per face.")
    draw(real, results)
    return results


def draw(real, results):
    """Left: block areas per face for each concept. Right: packable area of a
    disc against diameter, with the area each concept needs (base and +/-15 %)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 4.6),
                                   gridspec_kw={"width_ratios": [1.15, 1]})
    col = {"power stage": "#c2622d", "input + protection": "#e0a070", "comparators": "#2f6aa6",
           "supplies": "#9a9a9a", "MCU": "#3c8a3a", "EtherCAT core": "#7a4aa0",
           "EtherCAT edge": "#b89ad0", "encoder": "#5aa0d8", "mech + test": "#cfcfcf"}
    rows = [("S: top face", "S", "top"), ("T: top face", "T", "top"),
            ("T: bottom pocket", "T", "bottom-centre")]
    for i, (label, concept, face) in enumerate(rows):
        left = 0.0
        for b in FACTOR:
            if SIDE[concept][b] != face:
                continue
            a = real[b]
            ax1.barh(i, a, left=left, color=col[b], edgecolor="white", lw=0.8,
                     label=b if i == 0 or (i == 2 and b in ("MCU", "EtherCAT core", "encoder"))
                     else None)
            if a > 150:
                ax1.text(left + a / 2, i, f"{a:.0f}", ha="center", va="center", fontsize=7)
            left += a
        ax1.text(left + 30, i, f"{left:.0f} mm²", va="center", fontsize=8)
    ax1.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax1.invert_yaxis()
    ax1.set_xlabel("board area incl. routing factor [mm²]")
    ax1.set_xlim(0, 3500)
    ax1.set_title("Area budget per face (from the Phase 1 parts list)", fontsize=9.5)
    h, l = ax1.get_legend_handles_labels()
    uniq = dict(zip(l, h))
    ax1.legend(uniq.values(), uniq.keys(), frameon=False, fontsize=7, ncol=3,
               loc="lower right")
    ax1.grid(axis="x", alpha=0.3)

    d = np.linspace(40, 80, 400)
    avail = PACKING * np.pi * (d / 2 - EDGE) ** 2
    ax2.plot(d, avail, color="#333", lw=1.6, label="packable area of one face")
    for concept, c, name in (("S", "#c2622d", "S (single-sided)"),
                             ("T", "#3c8a3a", "T (two-sided + pocket)")):
        lo, base, hi = (r[1] for r in results[concept])
        ax2.axhspan(lo, hi, color=c, alpha=0.12)
        ax2.axhline(base, color=c, lw=1.2, label=f"{name} needs {base:.0f} mm²")
        dmin = results[concept][1][3]
        ax2.plot([dmin], [base], "o", color=c)
        ax2.annotate(f"{dmin:.0f} mm", (dmin, base), textcoords="offset points",
                     xytext=(6, -12), fontsize=8, color=c)
    ax2.axvline(60, color="#b02a2a", ls="--", lw=1)
    ax2.text(60.4, 900, "60 mm target", color="#b02a2a", fontsize=8, rotation=90)
    ax2.set_xlabel("board diameter [mm]")
    ax2.set_ylabel("area [mm²]")
    ax2.set_xlim(45, 80)
    ax2.set_ylim(800, 4200)
    ax2.set_title("Smallest diameter per concept (bands: factors ±15 %)", fontsize=9.5)
    ax2.legend(frameon=False, fontsize=7.5, loc="upper left")
    ax2.grid(alpha=0.3)
    fig.tight_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "p1_board_size_study.png", dpi=200)
    print("wrote", OUT / "p1_board_size_study.png")


if __name__ == "__main__":
    main()
