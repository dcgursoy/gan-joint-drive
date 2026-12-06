# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "matplotlib"]
# ///
"""Power-stage loss and junction-temperature estimate (Phase 1, calculation C-003).

Compares three power-stage options at the same operating points:
  LMG2100R044          TI integrated half bridge (the starting choice)
  EPC2367 + LMG1210    discrete 100 V eGaN FETs with a 200 V half-bridge driver
  EPC2306 + LMG1210    the same with a smaller, cheaper FET

Loss model, per half bridge. First order, and the same for every candidate so
the comparison is fair:
  conduction  I_rms^2 * R_DS(on)(Tj). One switch conducts at any time.
  switching   f * [V * |i| * t_TR + Q_oss(V) * V]
              t_TR is the sum of both switch-node transitions. Each is taken as
              V / (25 V/ns), which TI calls "a conservative estimate"
              (LMG2100R044 datasheet SNOSDF9B, section 8.2.2.4, Eq. 5). The
              capacitive term Q_oss*V is the charge the turning-on FET pulls
              through its channel: the opposite FET's C_oss charging plus its
              own C_oss discharging.
  dead time   f * 2 * t_dt * V_SD(|i|, Tj) * |i|   (third-quadrant conduction)
  driver      gate charge and bias. Small, and dissipated in the driver, not the FETs.

Operating cases:
  rot-20    rotating, 20 A RMS sinusoid (averaged over the electrical cycle)
  stall-20  standstill, the worst phase carries 28.3 A DC (sqrt(2) * 20 A)
  rot-40    rotating, 40 A RMS (2 s overload)
  stall-40  standstill, 56.6 A DC in the worst phase (2 s overload)
Holding torque at standstill is a normal state for a robot joint, so stall is
a continuous operating case, not a fault. It puts the full current amplitude
into one half bridge as DC, which doubles that half bridge's conduction loss
compared with the rotating case.

At standstill the bridge voltage is only the winding IR drop, so every duty
cycle sits near 50 % and conduction splits about equally between the high-side
and low-side FET. The hard turn-on loss lands in the FET that takes the current
from the opposite FET's reverse conduction, and the dead-time loss lands in
the opposite FET.

Thermal model, per phase (housing is the isothermal boundary):
  Tj(FET) = T_housing + P_phase * R_shared + P_FET * R_own
  R_shared = gap pad under the phase zone + spreading in the bottom copper
  R_own    = R_thetaJB (datasheet) + via array under this package
At 2 s the overload cases use the steady-state value. The local path's time
constant is estimated at about 0.5 s, so 2 s is about 4 time constants: the
steady state is close to what is reached, slightly conservative.

Run from the project folder:
  uv run analysis/power_stage_losses.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "docs" / "figures"

VDC = 48.0
FSW = 100e3
SLEW = 25.0  # V/ns per transition, TI SNOSDF9B Eq. 5 (conservative)
T_DEAD = 15e-9  # s, dead time per edge (A-006)
T_HOUSING = 60.0  # degC (A-004)
TJ_LIMIT = 125.0  # degC, top of the operating range for all three candidates

# --------------------------------------------------------------------------
# Device data. "graph" = read off a datasheet figure, about +/-3 %.
# --------------------------------------------------------------------------
CANDIDATES = {
    "LMG2100R044": dict(
        # TI SNOSDF9B Rev B, Mar 2024
        integrated=True,  # both FETs in one package with one R_thetaJB
        rds25_typ=4.35e-3,  # mean of HS 4.4 / LS 4.3 mOhm typ, p.5 sec 5.5, 16 A
        rds25_max=5.85e-3,  # mean of HS 6.0 / LS 5.7 mOhm max, p.5
        rds_norm={25: 1.00, 75: 1.24, 100: 1.39, 125: 1.57, 150: 1.80},  # Fig 5-6 p.7, graph
        qoss=26.3e-9 + 30e-12 * 48,  # per FET at 48 V, Fig 5-4 p.7 (graph) + C_WELL 30 pF, p.6
        vsd={25: (2.14, 0.0145), 125: (2.06, 0.0262)},  # V0 + r*I fitted to Fig 5-5 p.7 (graph)
        r_thjb=6.2,  # K/W for the package, p.5 sec 5.4
        r_via=2.5,  # K/W, via array under a 5.5 x 4.5 mm package (A-005)
        p_driver=5.0 * 3e-3,  # W, VCC*I_CC: 7.5+3.5 mA at 500 kHz (p.5) scaled to 100 kHz, rounded up
        i_cont_rating="35 A at TJ = 25 C (abs max)",
        v_rating="93 V continuous, 100 V for 100 ms pulses",
    ),
    "EPC2367 + LMG1210": dict(
        # EPC2367 datasheet revised 2026-06-12; LMG1210 TI SNOSD12D
        integrated=False,
        rds25_typ=1.2e-3,  # p.1, 30 A
        rds25_max=1.5e-3,  # p.1
        rds_norm={0: 0.84, 25: 1.00, 100: 1.49, 125: 1.65, 150: 1.82},  # Fig 9 p.3, graph
        qoss=53e-9,  # at 48 V, Fig 6 p.3 (graph); table: 54 nC typ at 50 V, p.2
        vsd={25: (2.05, 0.0071), 125: (2.05, 0.0111)},  # Fig 8 p.3, graph
        r_thjb=2.4,  # K/W per FET, p.1
        r_via=4.0,  # K/W, via array under a 3.3 x 3.3 mm package (A-005)
        p_driver=12.0 * (2 * 17e-9 * FSW + 1e-3),  # LMG1210 from 12 V: 2*Qg*f + ~1 mA quiescent
        i_cont_rating="101 A at TJ < 125 C",
        v_rating="100 V continuous, 120 V repetitive transient",
    ),
    "EPC2306 + LMG1210": dict(
        # EPC2306 datasheet revised 2026-04-29
        integrated=False,
        rds25_typ=2.5e-3,  # p.1, 25 A
        rds25_max=3.1e-3,
        rds_norm={0: 0.85, 25: 1.00, 100: 1.47, 125: 1.66, 150: 1.90},  # Fig 9 p.3, graph
        qoss=43e-9,  # at 48 V, Fig 6 p.3 (graph); table 44 nC at 50 V
        vsd={25: (2.05, 0.0095), 125: (2.05, 0.0145)},  # Fig 8 p.3, graph
        r_thjb=3.0,  # K/W per FET, p.1
        r_via=3.6,  # K/W, 3 x 5 mm package (A-005)
        p_driver=12.0 * (2 * 12.3e-9 * FSW + 1e-3),
        i_cont_rating="63 A at TJ <= 125 C (electromigration limit)",
        v_rating="100 V continuous, 120 V repetitive transient",
    ),
}

# Shared thermal path per phase zone (A-005): gap pad plus bottom-copper spreading.
PAD_THICKNESS = 0.5e-3  # m, compressed
PAD_K = 5.0  # W/(m K), high-performance silicone gap pad class
PHASE_ZONE_AREA = 12e-3 * 12e-3  # m^2 of pad under one phase
R_SPREAD = 0.5  # K/W
R_SHARED = PAD_THICKNESS / (PAD_K * PHASE_ZONE_AREA) + R_SPREAD


def rds(c, tj, which):
    ts, ks = zip(*sorted(c["rds_norm"].items()))
    return c[f"rds25_{which}"] * np.interp(tj, ts, ks)


def vsd(c, i, tj):
    (v0a, ra), (v0b, rb) = c["vsd"][25], c["vsd"][125]
    w = np.clip((tj - 25) / 100, 0, 1.25)
    return (v0a + (v0b - v0a) * w) + (ra + (rb - ra) * w) * i


def phase_losses(c, case, tj, which):
    """Return (loss dict for the half bridge, hottest-FET power)."""
    kind, i_rms = case
    if kind == "rot":
        i_abs, i_sq = 2 * np.sqrt(2) / np.pi * i_rms, i_rms**2
    else:  # stall: worst phase carries the amplitude as DC
        i_abs = np.sqrt(2) * i_rms
        i_sq = i_abs**2
    t_tr = 2 * VDC / (SLEW * 1e9)
    p = {
        "conduction": i_sq * rds(c, tj, which),
        "switching": FSW * (VDC * i_abs * t_tr + c["qoss"] * VDC),
        "dead time": FSW * 2 * T_DEAD * vsd(c, i_abs, tj) * i_abs,
    }
    if c["integrated"]:
        p["driver"] = c["p_driver"]  # inside the same package
        hottest = sum(p.values())
    else:
        # Rotating: each FET takes half of everything over the cycle.
        # Stall: half the conduction, plus all the hard switching in one FET.
        if kind == "rot":
            hottest = 0.5 * sum(p.values())
        else:
            hottest = 0.5 * p["conduction"] + p["switching"]
    return p, hottest


def solve(c, case, which):
    tj = T_HOUSING + 20
    for _ in range(100):
        p, hot = phase_losses(c, case, tj, which)
        r_own = c["r_thjb"] + c["r_via"]
        tj_new = T_HOUSING + sum(p.values()) * R_SHARED + hot * r_own
        if abs(tj_new - tj) < 1e-4:
            break
        tj = 0.5 * tj + 0.5 * tj_new
    return p, hot, tj_new


CASES = {
    "rot-20": ("rot", 20.0),
    "stall-20": ("stall", 20.0),
    "rot-40": ("rot", 40.0),
    "stall-40": ("stall", 40.0),
}


def main():
    print(f"Thermal: R_shared = {R_SHARED:.2f} K/W per phase "
          f"(pad {PAD_THICKNESS * 1e3:.1f} mm, k = {PAD_K}, {PHASE_ZONE_AREA * 1e6:.0f} mm^2, "
          f"+ {R_SPREAD} spreading); housing {T_HOUSING:.0f} C\n")
    rows = []
    for name, c in CANDIDATES.items():
        print(f"== {name}   (rating: {c['i_cont_rating']}; {c['v_rating']})")
        print(f"   R_own = {c['r_thjb']} (R_thetaJB) + {c['r_via']} (vias) K/W")
        print(f"   {'case':9} {'Rds':4} {'cond':>6} {'sw':>6} {'dead':>6} {'drv':>6} "
              f"{'P_ph':>6} {'P_hot':>6} {'Tj':>6}")
        for cname, case in CASES.items():
            for which in ("typ", "max"):
                p, hot, tj = solve(c, case, which)
                flag = "  <-- over 125 C" if tj > TJ_LIMIT else ""
                print(f"   {cname:9} {which:4} {p['conduction']:6.2f} {p['switching']:6.2f} "
                      f"{p['dead time']:6.2f} {p.get('driver', c['p_driver']):6.2f} "
                      f"{sum(p.values()):6.2f} {hot:6.2f} {tj:6.1f}{flag}")
                rows.append((name, cname, which, p, hot, tj))
        print()

    # Whole-stage efficiency at the rated rotating point (3 phases, typ R_DS(on)).
    print("Stage efficiency at rot-20, 48 V, 1.0 kW output (3 half bridges, no shunts):")
    for name, c in CANDIDATES.items():
        p, _, tj = solve(c, CASES["rot-20"], "typ")
        p3 = 3 * (sum(p.values()) + (0 if c["integrated"] else c["p_driver"]))
        print(f"   {name:20} {p3:5.2f} W -> {1000 / (1000 + p3) * 100:.2f} %")

    sensitivity()
    plot(rows)


def sensitivity():
    """How much the conclusion depends on the thermal-path estimates."""
    global R_SHARED
    print("\nSensitivity of the hottest junction (max R_DS(on)) to the thermal-path estimates:")
    base_shared = R_SHARED
    for label, via_k, shared_k in (("base", 1.0, 1.0), ("vias x1.5", 1.5, 1.0),
                                   ("vias x1.5, pad+spread x2", 1.5, 2.0)):
        R_SHARED = base_shared * shared_k
        out = []
        for name, c in CANDIDATES.items():
            c2 = dict(c, r_via=c["r_via"] * via_k)
            out.append(f"{name.split()[0]}: stall-20 {solve(c2, CASES['stall-20'], 'max')[2]:5.0f} C, "
                       f"stall-40 {solve(c2, CASES['stall-40'], 'max')[2]:5.0f} C")
        print(f"   {label:26} " + " | ".join(out))
    R_SHARED = base_shared

    # The fair counter-case: the LMG2100R044 is built for top-side cooling
    # (R_thetaJC(top) = 0.7 K/W). If the power stage sat on the motor-side face
    # with its top pressed into the housing through an insulating pad, the top
    # path would be 0.7 + 0.25 mm pad at 3 W/(m K) over the 24.75 mm^2 package
    # top, in parallel with the board path.
    c = CANDIDATES["LMG2100R044"]
    r_top = 0.7 + 0.25e-3 / (3.0 * 24.75e-6)
    r_board = c["r_thjb"] + c["r_via"] + R_SHARED
    r_par = 1 / (1 / r_top + 1 / r_board)
    print(f"\nLMG2100R044 top-side cooled (counter-case): R_top = {r_top:.1f} K/W in parallel with "
          f"the board path {r_board:.1f} K/W -> {r_par:.2f} K/W")
    for cname in ("stall-20", "stall-40"):
        tj = T_HOUSING + 20
        for _ in range(100):
            p, _ = phase_losses(c, CASES[cname], tj, "max")
            tj = 0.5 * tj + 0.5 * (T_HOUSING + sum(p.values()) * r_par)
        print(f"   {cname}: P = {sum(p.values()):5.1f} W, Tj = {tj:5.0f} C")


def plot(rows):
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2))
    names = list(CANDIDATES)
    colors = {"conduction": "#c2622d", "switching": "#2f6aa6", "dead time": "#7a4aa0",
              "driver": "#9a9a9a"}
    # left: loss breakdown per half bridge, typ, for stall-20 and rot-20
    ax = axes[0]
    x = np.arange(len(names))
    for k, cname in enumerate(("rot-20", "stall-20")):
        bottom = np.zeros(len(names))
        for comp in colors:
            vals = np.array([next(r[3].get(comp, 0.0) for r in rows
                                  if r[0] == n and r[1] == cname and r[2] == "max")
                             for n in names])
            ax.bar(x + (k - 0.5) * 0.36, vals, 0.34, bottom=bottom, color=colors[comp],
                   label=comp if k == 0 else None, edgecolor="white", lw=0.5)
            bottom += vals
        for xi, b in zip(x, bottom):
            ax.text(xi + (k - 0.5) * 0.36, b + 0.1, cname, ha="center", fontsize=7,
                    rotation=90, va="bottom")
    ax.set_xticks(x, [n.replace(" + ", "\n+ ") for n in names], fontsize=8)
    ax.set_ylabel("loss per half bridge [W] (max R_DS(on))")
    ax.set_title("Loss per half bridge at 20 A RMS, 48 V, 100 kHz", fontsize=9.5)
    ax.legend(frameon=False, fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    ax.set_ylim(0, 11.5)

    # right: hottest junction for each case (max R_DS(on))
    ax = axes[1]
    cnames = list(CASES)
    w = 0.26
    pal = ["#c2622d", "#3c8a3a", "#2f6aa6"]
    for k, n in enumerate(names):
        tjs = [next(r[5] for r in rows if r[0] == n and r[1] == cn and r[2] == "max")
               for cn in cnames]
        xs = np.arange(len(cnames)) + (k - 1) * w
        ax.bar(xs, np.minimum(tjs, 255), w, color=pal[k], label=n)
        for xi, t in zip(xs, tjs):
            ax.text(xi, min(t, 255) + 3, f"{t:.0f}", ha="center", fontsize=6.5)
    ax.axhline(TJ_LIMIT, color="#b02a2a", ls="--", lw=1)
    ax.text(-0.45, TJ_LIMIT + 3, "125 C", color="#b02a2a", fontsize=8, ha="left")
    ax.axhline(T_HOUSING, color="0.5", ls=":", lw=1)
    ax.set_xticks(np.arange(len(cnames)), cnames)
    ax.set_ylabel("hottest junction [C] (max R_DS(on))")
    ax.set_title("Junction temperature, housing at 60 C, cooled through the board",
                 fontsize=9.5)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.grid(axis="y", alpha=0.3)
    ax.set_ylim(0, 275)
    fig.tight_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "p1_power_stage_losses.png", dpi=200)
    print("\nwrote", OUT / "p1_power_stage_losses.png")


if __name__ == "__main__":
    main()
