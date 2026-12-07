# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "matplotlib"]
# ///
"""Stackup and design-rule calculations (Phase 3: C-009, C-010, C-011).

Inputs: the JLCPCB JLC061621-3313 build and capabilities, read 2026-12-06
(docs/part_verification/phase3/F1_jlcpcb_fab.md), and the requirements
(PWR-3/4/5 currents, ECAT-4 impedance).

C-009  Copper for the high-current paths
       IPC-2221 conductor-sizing relation I = k * dT^0.44 * A^0.725 (A in mil^2,
       k = 0.048 external, 0.024 internal). It is the classic, conservative
       chart fit. IPC-2152 supersedes it and usually allows more current, but
       it was not available to me (paywalled). Using IPC-2221 errs on the safe
       side.
       The 2 s overload is checked adiabatically: all I^2R heat stays in the
       copper. That ignores spreading into the laminate and planes, so it is
       pessimistic too.
C-010  Closed-form cross-check of JLCPCB's 100 ohm differential stripline
       (IPC-2141 offset stripline plus the edge-coupled correction). These
       formulas are good to about +/-10 %, so they confirm the order only. The
       design value is JLCPCB's own solver.
C-011  Via current capacity and the clearance table behind the rules.

Run from the project folder:
  uv run analysis/stackup_rules.py
"""

from math import exp, log, pi, sqrt
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

OUT = Path(__file__).resolve().parent.parent / "docs" / "figures"

# ---------------------------------------------------------------- stackup
# (name, kind, thickness mm, Dk or None, role)
STACK = [
    ("L1 Top", "Cu 2 oz", 0.070, None, "Parts, power-stage pours (VBUS, SW, GND), phase/bus paths, EtherCAT cable side"),
    ("PP 3313", "prepreg", 0.092, 4.1, None),
    ("L2", "Cu 1 oz", 0.030, None, "Solid GND: power-loop return 0.092 mm under L1"),
    ("Core", "core", 0.450, 4.6, None),
    ("L3", "Cu 1 oz", 0.030, None, "Signals: 100 ohm EtherCAT PHY-side pairs (stripline), SPI, analog"),
    ("PP 2116 x2", "prepreg", 0.218, 4.16, None),
    ("L4", "Cu 1 oz", 0.030, None, "Solid GND: reference for L3 and L5"),
    ("Core", "core", 0.450, 4.6, None),
    ("L5", "Cu 1 oz", 0.030, None, "Power: VBUS and supply pours, parallel phase/bus copper"),
    ("PP 3313", "prepreg", 0.092, 4.1, None),
    ("L6 Bottom", "Cu 2 oz", 0.070, None, "Gap-pad face: heat-spreading copper, phase/bus paths, encoder"),
]

RHO20 = 1.724e-8      # ohm m, annealed copper at 20 C
ALPHA = 0.00393       # 1/K
CV = 3.45e6           # J/(m^3 K), volumetric heat capacity of copper
MM2_TO_MIL2 = 1550.0031


def ipc2221_dt(i, area_mm2, external):
    """Temperature rise from the IPC-2221 relation."""
    k = 0.048 if external else 0.024
    a = area_mm2 * MM2_TO_MIL2
    return (i / (k * a ** 0.725)) ** (1 / 0.44)


def ipc2221_i(dt, area_mm2, external):
    k = 0.048 if external else 0.024
    return k * dt ** 0.44 * (area_mm2 * MM2_TO_MIL2) ** 0.725


def path_split(width_mm, layers):
    """Current share per layer for parallel copper of one width (same length):
    proportional to cross-section."""
    areas = [width_mm * t for _, t, _ in layers]
    tot = sum(areas)
    return areas, [a / tot for a in areas], tot


def c009():
    print("C-009  copper for the high-current paths (IPC-2221, conservative)")
    t_out, t_in = 0.070, 0.030
    layers = [("L1", t_out, True), ("L6", t_out, True), ("L5", t_in, False)]
    cases = [("phase, stall DC (PWR-4)", 28.3), ("bus, continuous", 21.0)]
    rows = []
    for w in (3.0, 4.0, 5.0, 6.0, 8.0):
        areas, share, tot = path_split(w, layers)
        line = [f"w = {w:.0f} mm, A = {tot:.3f} mm^2"]
        for label, i in cases:
            dts = [ipc2221_dt(i * s, a, ext) for (n, _, ext), a, s in zip(layers, areas, share)]
            line.append(f"{label}: dT L1/L6 {dts[0]:.1f} C, L5 {dts[2]:.1f} C")
        # 2 s overload, 56.6 A DC in one phase (PWR-5), adiabatic
        j = 56.6 / (tot * 1e-6)
        rho = RHO20 * (1 + ALPHA * (100 - 20))       # copper already at ~100 C
        dt2 = j * j * rho * 2.0 / CV
        line.append(f"overload 56.6 A x 2 s adiabatic dT {dt2:.0f} K")
        # resistance and loss per 10 mm of path at 28.3 A, 100 C
        r10 = rho * 0.010 / (tot * 1e-6)
        line.append(f"R per 10 mm {r10 * 1e3:.3f} mOhm, {28.3 ** 2 * r10:.2f} W at 28.3 A")
        rows.append((w, dts, dt2))
        print("   " + "; ".join(line))
    print("   -> design width for phase and bus paths: >= 6 mm on L1 and L6, plus L5 where free"
          " (2 s overload <= 40 K adiabatic; continuous dT <= 7 C outer)")
    return rows


def c010():
    print("C-010  100 ohm differential stripline on L3 (closed-form cross-check)")
    w, s, t = 0.1445, 0.2032, 0.030           # JLCPCB result, mm
    h_near, h_far = 0.218, 0.450              # L3 to L4 (prepreg), L3 to L2 (core)
    er = (4.16 * h_near + 4.6 * h_far) / (h_near + h_far)   # thickness-weighted, rough
    b = h_near + h_far + t
    z0 = 80 / sqrt(er) * log(1.9 * (2 * h_near + t) / (0.8 * w + t)) * (1 - h_near / (4 * b))
    zd = 2 * z0 * (1 - 0.374 * exp(-2.9 * s / b))
    print(f"   er_eff ~ {er:.2f}, Z0 ~ {z0:.1f} ohm, Zdiff ~ {zd:.1f} ohm "
          f"(JLCPCB solver: 100 ohm; closed form good to ~10 %)")
    return z0, zd


def c011():
    print("C-011  via current capacity (IPC-2221 internal relation on the barrel)")
    plating = 0.018                           # mm, JLCPCB average hole plating
    out = []
    for d in (0.25, 0.30, 0.40):
        a = pi * (d + plating) * plating      # barrel cross-section, mm^2
        i20 = ipc2221_i(20, a, external=False)
        r = RHO20 * 1.56e-3 / (a * 1e-6)
        out.append((d, a, i20, r))
        print(f"   drill {d:.2f} mm: barrel {a:.4f} mm^2, {i20:.2f} A at dT 20 C, "
              f"{r * 1e3:.2f} mOhm through 1.56 mm")
    n = 28.3 / out[1][2]
    print(f"   -> 0.30 mm vias: >= {n:.0f} per layer change at 28.3 A (use >= 32, i.e. 2 per amp)")
    print("   Clearance basis, IPC-2221B Table 6-1, 51-100 V row (secondary-source values, UNVERIFIED):")
    print("     B1 internal 0.1 mm | B2 external uncoated 0.6 mm | B4 external, permanent polymer")
    print("     coating (solder mask) 0.13 mm | A6 external component lead uncoated 0.5 mm")
    return out


def figure():
    fig, ax = plt.subplots(figsize=(11, 5.2))
    y = 0.0
    scale = {"Cu 2 oz": 0.16, "Cu 1 oz": 0.10, "prepreg": None, "core": None}
    blocks = []
    for name, kind, th, dk, role in reversed(STACK):
        h = th * 2.2 if kind.startswith("Cu") else th * 2.2
        h = max(h, 0.10)
        color = {"Cu 2 oz": "#c8742e", "Cu 1 oz": "#d9955a", "prepreg": "#b9d7a8", "core": "#7fb069"}[kind]
        ax.add_patch(Rectangle((0, y), 4.0, h, facecolor=color, edgecolor="#444", lw=0.6))
        label = f"{name}  {kind}  {th * 1000:.0f} um" if kind.startswith("Cu") else \
            f"{name}  {th:.3f} mm  Dk {dk}"
        ax.text(0.08, y + h / 2, label, va="center", fontsize=8.5,
                color="black" if not kind.startswith("Cu") else "white", weight="bold" if kind.startswith("Cu") else None)
        if role:
            ax.text(4.15, y + h / 2, role, va="center", fontsize=8.5)
        blocks.append((name, y, h))
        y += h
    total = sum(r[2] for r in STACK)
    ax.set_xlim(0, 11)
    ax.set_ylim(-0.42, y + 0.35)
    ax.axis("off")
    ax.set_title(f"GaN Joint Drive Rev A stackup: JLCPCB JLC061621-3313, 6 layers, "
                 f"{total:.3f} mm (1.56 mm finished), 2 oz outer / 1 oz inner", fontsize=10)
    ax.text(0, -0.13, "Top = outer face (parts). Bottom = motor-side face on the gap pad. "
            "Thicknesses not to scale for copper.\n"
            "100 ohm diff on L3: 0.145 mm / 0.203 mm (JLCPCB solver). "
            "L2-L6 voided under the EtherCAT cable side (D-022).", fontsize=8, color="#333", va="top")
    OUT.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUT / "p3_stackup.png", dpi=170)
    print(f"figure -> {OUT / 'p3_stackup.png'}")


if __name__ == "__main__":
    c009()
    c010()
    c011()
    figure()
