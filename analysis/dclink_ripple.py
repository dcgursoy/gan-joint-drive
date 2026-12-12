# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "matplotlib"]
# ///
"""DC-link capacitor ripple current for the GaN joint drive (Phase 1).

What it does
  1. Builds the DC-side current of a three-phase two-level inverter with
     centre-aligned SVPWM and sinusoidal phase currents.
  2. Checks the capacitor RMS current against Kolar's closed-form result
     (J. W. Kolar, S. D. Round, "Analytical calculation of the RMS current
     stress on the DC-link capacitor of voltage-PWM converter systems",
     IEE Proc. Electr. Power Appl., 2006). This is the validation step.
  3. Sweeps modulation index M and load angle phi to find the worst case.
  4. Splits the ripple between the ceramic bank, the bulk bank and the
     supply cable using each branch's impedance at every harmonic, and
     computes the bus voltage ripple.

Assumptions (also in docs/design_log.md)
  - Phase currents are ideal sinusoids: the PWM ripple in the motor
    current is ignored. That is standard for this calculation and is good
    to a few percent when the motor inductance is large enough that the
    phase ripple is small next to the RMS current.
  - The phase current is constant within one switching period.
  - Dead time and switching transitions are ignored.
  - All local ceramics act as one lumped bank. In reality each half bridge
    has its own bank, joined by the plane inductance.

Run from the project folder:
  uv run analysis/dclink_ripple.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "docs" / "figures"

# ----------------------------------------------------------------------------
# Operating point (from docs/requirements.md)
# ----------------------------------------------------------------------------
VDC = 48.0  # V, nominal bus
FSW = 100e3  # Hz, PWM frequency
F1 = 100.0  # Hz, electrical fundamental. FSW / F1 must be an integer so the
#              simulated window is exactly periodic for the FFT. The ripple
#              RMS does not depend on F1 as long as FSW >> F1.
I_RMS_CONT = 20.0  # A RMS, continuous phase current
I_RMS_PEAK = 40.0  # A RMS for 2 s (confirmed as RMS on 2026-12-06)
M_MAX = 2 / np.sqrt(3)  # SVPWM linear-range limit for M = V_phase_peak / (VDC/2)

# ----------------------------------------------------------------------------
# DC-link branch models. Every value here has a source note; the ones marked
# PLACEHOLDER are replaced once the part datasheets are verified.
# ----------------------------------------------------------------------------
BRANCHES = {
    # Lumped ceramic bank (all three half bridges)
    "ceramic": dict(C=None, ESR=None, ESL=None),
    # Lumped bulk bank
    "bulk": dict(C=None, ESR=None, ESL=None),
    # Supply cable seen from the board: 0.5 m pair, about 1 uH/m loop
    # (rule of thumb for a loose twisted pair, ASSUMPTION), 10 mOhm.
    "supply": dict(C=None, ESR=10e-3, ESL=0.5e-6),
}


# ----------------------------------------------------------------------------
# Inverter model
# ----------------------------------------------------------------------------
def svpwm_duties(m, theta):
    """Phase duties for centre-aligned SVPWM (min-max zero-sequence injection).

    m:     modulation index, V_phase_peak / (VDC/2)
    theta: array of electrical angles at the centre of each PWM period
    returns: array (3, n) of duty cycles in [0, 1]
    """
    v = np.array([np.cos(theta - k * 2 * np.pi / 3) for k in range(3)]) * m / 2
    v_off = -(v.max(axis=0) + v.min(axis=0)) / 2
    return 0.5 + v + v_off


def phase_currents(i_rms, phi, theta):
    """Sinusoidal phase currents lagging the voltage by phi."""
    i_pk = np.sqrt(2) * i_rms
    return np.array(
        [i_pk * np.cos(theta - k * 2 * np.pi / 3 - phi) for k in range(3)]
    )


def cap_rms_exact(i_rms, m, phi, n_periods=4000):
    """Capacitor RMS current from per-period moments (no time sampling).

    With centre-aligned PWM the on-intervals of the three phases are nested
    around the period centre, so the overlap of phases x and y is
    min(d_x, d_y). The per-period mean of i_dc and of i_dc^2 follow exactly.
    """
    theta = 2 * np.pi * (np.arange(n_periods) + 0.5) / n_periods
    d = svpwm_duties(m, theta)
    i = phase_currents(i_rms, phi, theta)
    mean_idc = (d * i).sum(axis=0)
    mean_idc2 = np.zeros_like(theta)
    for x in range(3):
        for y in range(3):
            mean_idc2 += np.minimum(d[x], d[y]) * i[x] * i[y]
    i_dc_avg = mean_idc.mean()
    return np.sqrt(mean_idc2.mean() - i_dc_avg**2), i_dc_avg


def cap_rms_kolar(i_rms, m, phi):
    """Kolar and Round closed form, valid for any zero-sequence injection."""
    f = 2 * m * (
        np.sqrt(3) / (4 * np.pi)
        + np.cos(phi) ** 2 * (np.sqrt(3) / np.pi - 9 * m / 16)
    )
    return i_rms * np.sqrt(f)


def idc_waveform(i_rms, m, phi, samples_per_period=400):
    """Time-sampled DC-side current over exactly one fundamental period."""
    n_periods = int(round(FSW / F1))
    theta = 2 * np.pi * (np.arange(n_periods) + 0.5) / n_periods
    d = svpwm_duties(m, theta)  # (3, n_periods)
    i = phase_currents(i_rms, phi, theta)  # (3, n_periods)
    tau = (np.arange(samples_per_period) + 0.5) / samples_per_period  # 0..1
    # switch state of each phase: high while |tau - 0.5| < d/2
    s = np.abs(tau[None, None, :] - 0.5) < d[:, :, None] / 2  # (3, n, S)
    i_dc = (s * i[:, :, None]).sum(axis=0).reshape(-1)
    dt = 1 / (FSW * samples_per_period)
    return i_dc, dt


# ----------------------------------------------------------------------------
# Branch split in the frequency domain
# ----------------------------------------------------------------------------
def branch_impedance(b, w):
    z = b["ESR"] + 1j * w * b["ESL"]
    if b["C"] is not None:
        z = z + 1 / (1j * w * b["C"])
    return z


def split_ripple(i_dc, dt, branches):
    """Return RMS current per branch and the bus voltage ripple waveform.

    The inverter is a current sink drawing i_dc(t) from the DC node. The DC
    component comes from the supply; every AC harmonic divides between the
    branches in proportion to their admittances.
    """
    n = len(i_dc)
    spec = np.fft.rfft(i_dc - i_dc.mean())
    f = np.fft.rfftfreq(n, dt)
    w = 2 * np.pi * f
    w[0] = 1.0  # DC bin is zero anyway; avoid divide-by-zero
    z = {k: branch_impedance(b, w) for k, b in branches.items()}
    y_total = sum(1 / zk for zk in z.values())
    v_spec = -spec / y_total  # node voltage ripple spectrum
    rms = {}
    for k, zk in z.items():
        ib = v_spec / zk
        ib[0] = 0
        # Parseval for rfft: the single-sided bins count twice except DC/Nyquist
        p = np.abs(ib) ** 2
        p[1:-1] *= 2
        rms[k] = np.sqrt(p.sum()) / n
    v_t = np.fft.irfft(v_spec, n)
    return rms, v_t


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def validate():
    print("1. Validation: exact per-period moments vs Kolar closed form")
    print(f"   {'M':>5} {'phi':>6} {'sim [A]':>9} {'Kolar [A]':>10} {'err':>7}")
    worst = 0.0
    for m in (0.2, 0.6, 1.0, M_MAX):
        for phi_deg in (0, 30, 60, 90):
            phi = np.radians(phi_deg)
            sim, _ = cap_rms_exact(I_RMS_CONT, m, phi)
            ref = cap_rms_kolar(I_RMS_CONT, m, phi)
            err = (sim - ref) / ref
            worst = max(worst, abs(err))
            print(f"   {m:5.3f} {phi_deg:5d}d {sim:9.3f} {ref:10.3f} {err:+7.2%}")
    print(f"   worst relative error: {worst:.2e}")
    return worst


def sweep():
    ms = np.linspace(0.01, M_MAX, 116)
    phis = np.radians(np.linspace(0, 90, 91))
    grid = np.array([[cap_rms_kolar(I_RMS_CONT, m, p) for m in ms] for p in phis])
    k = np.unravel_index(grid.argmax(), grid.shape)
    m_w, phi_w = ms[k[1]], phis[k[0]]
    print("\n2. Worst case over M in [0, 1.155] and phi in [0, 90] deg")
    print(f"   I_C,rms max = {grid.max():.2f} A at M = {m_w:.3f}, "
          f"phi = {np.degrees(phi_w):.0f} deg  ({grid.max() / I_RMS_CONT:.3f} x I_phase)")
    print(f"   at {I_RMS_PEAK:.0f} A RMS overload: {grid.max() * I_RMS_PEAK / I_RMS_CONT:.2f} A")

    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    for phi_deg in (0, 30, 60, 90):
        ax.plot(ms, [cap_rms_kolar(I_RMS_CONT, m, np.radians(phi_deg)) for m in ms],
                label=f"phi = {phi_deg} deg")
    ax.axvline(M_MAX, color="0.6", lw=0.8, ls="--")
    ax.set_xlabel("modulation index M = V_phase,pk / (V_dc/2)")
    ax.set_ylabel("DC-link capacitor current [A RMS]")
    ax.set_title(f"Capacitor ripple at {I_RMS_CONT:.0f} A RMS phase current (Kolar)")
    ax.grid(alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "p1_dclink_ripple_vs_M.png", dpi=200)
    return m_w, phi_w


# ----------------------------------------------------------------------------
# C-002: split between ceramics and bulk, for candidate configurations
# ----------------------------------------------------------------------------
# Verified part data (docs/part_verification/F_dclink_connectors.md, 2026-12-06):
#  Samsung CL32B475KCIZNWE, 1210 4.7 uF 100 V X7R: 1.77 uF left at 48 V (Samsung
#    DC-bias data), ESR 9.9 mOhm at 100 kHz, 3.13 A at 100 kHz for a 20 C rise,
#    2.26 A for 10 C (Samsung Component Center).
#  Wurth 875575957003, WCAP-HSG5 hybrid 22 uF 100 V, 10 x 10.5 mm: ESR <= 45 mOhm
#    at 100 kHz/20 C, 1.50 A ripple at 100 kHz/105 C (datasheet rev 001.002 p.1).
#  Wurth 875575961005, 33 uF, 10 x 12.4 mm: ESR <= 40 mOhm, 1.60 A.
# Assumed (A-008): ESL 1.0 nH per 1210 including its vias; 6 nH for a 10 mm can
#    plus 4 nH of plane path from the bulk caps to the bridges.
MLCC = dict(C=1.77e-6, ESR=9.9e-3, ESL=1.0e-9, I_10C=2.26, I_20C=3.13)
BULK = {
    "22 uF hybrid": dict(C=22e-6, ESR=45e-3, ESL=10e-9, I_rated=1.50),
    "33 uF hybrid": dict(C=33e-6, ESR=40e-3, ESL=10e-9, I_rated=1.60),
}


def bank(part, n):
    return dict(C=part["C"] * n, ESR=part["ESR"] / n, ESL=part["ESL"] / n)


def split_study():
    m_w, phi_w = 0.617, 0.0  # worst case from sweep()
    i_dc, dt = idc_waveform(I_RMS_CONT, m_w, phi_w)
    print("\n3. Ripple split at the worst case (20 A RMS, M = 0.617, phi = 0), "
          "ceramic ESR as listed, bulk ESR at its max and at 60 % of max")
    print(f"   {'config':34} {'C_eff':>7} {'I_cer/part':>10} {'I_bulk/part':>11} "
          f"{'I_supply':>8} {'dV_pp':>6}")
    configs = []
    for n_ph in (4, 6, 8):
        for bname, k in (("22 uF hybrid", 1), ("22 uF hybrid", 2), ("33 uF hybrid", 2)):
            configs.append((n_ph, bname, k))
    rows = []
    for n_ph, bname, k in configs:
        for esr_scale in (1.0, 0.6):
            b = dict(BULK[bname])
            b["ESR"] *= esr_scale
            branches = {"ceramic": bank(MLCC, 3 * n_ph), "bulk": bank(b, k),
                        "supply": BRANCHES["supply"]}
            rms, v = split_ripple(i_dc, dt, branches)
            i_cer = rms["ceramic"] / (3 * n_ph)
            i_blk = rms["bulk"] / k
            c_eff = 3 * n_ph * MLCC["C"] + k * BULK[bname]["C"]
            tag = f"{n_ph}x1210/phase + {k}x {bname}" + (" (ESR 60%)" if esr_scale < 1 else "")
            print(f"   {tag:34} {c_eff * 1e6:5.0f}uF {i_cer:9.2f}A {i_blk:10.2f}A "
                  f"{rms['supply']:7.2f}A {np.ptp(v):5.2f}V")
            rows.append((n_ph, bname, k, esr_scale, i_cer, i_blk, np.ptp(v)))
    return rows, (i_dc, dt)


def plot_split(rows):
    fig, ax = plt.subplots(figsize=(6.8, 4.0))
    for (bname, k), c in ((("22 uF hybrid", 1), "#7a4aa0"), (("22 uF hybrid", 2), "#2f6aa6"),
                          (("33 uF hybrid", 2), "#3c8a3a")):
        sel = [r for r in rows if r[1] == bname and r[2] == k and r[3] == 0.6]
        ax.plot([r[0] for r in sel], [r[5] for r in sel], "o-", color=c,
                label=f"bulk: {k}x {bname} (per part)")
        sel_c = [r for r in rows if r[1] == bname and r[2] == k and r[3] == 1.0]
        ax.plot([r[0] for r in sel_c], [r[4] for r in sel_c], "s--", color=c, alpha=0.7,
                label=f"MLCC per part, with {k}x {bname}")
    ax.axhline(MLCC["I_10C"], color="#c2622d", ls=":", lw=1)
    ax.text(4.05, MLCC["I_10C"] + 0.05, "MLCC 10 C rise (2.26 A)", fontsize=7, color="#c2622d")
    ax.axhline(1.5, color="#555", ls=":", lw=1)
    ax.text(4.05, 1.55, "hybrid rating 1.5 A (105 C)", fontsize=7, color="#555")
    ax.set_xlabel("1210 MLCCs per phase (4.7 uF nominal, 1.77 uF at 48 V)")
    ax.set_ylabel("RMS ripple current per part [A]")
    ax.set_xticks([4, 6, 8])
    ax.set_title("DC-link ripple split at 20 A RMS (worst-case M, phi)", fontsize=9.5)
    ax.grid(alpha=0.3)
    ax.legend(frameon=False, fontsize=6.8)
    fig.tight_layout()
    fig.savefig(OUT / "p1_dclink_ripple_split.png", dpi=200)


def placement_study(i_dc, dt):
    """Where the bulk capacitor sits changes how much ripple it takes.

    'at bridge'   : bulk on the DC-link planes next to the ceramics.
    'upstream'    : bulk at the input, ahead of the bus shunt and the two
                    protection FETs: + 2 x 2.24 mOhm (ISC022N10NM6, Rev 2.1),
                    + 1 mOhm shunt, + about 15 nH of trace (A-008).
    'behind 0.47uH': as upstream, plus a 0.47 uH filter inductor
                    (about 3 mOhm DCR, A-008).
    """
    print("\n4. Bulk placement study (1x 22 uF hybrid, ESR 60 % of max = 27 mOhm)")
    print(f"   {'config':38} {'I_cer/part':>10} {'I_bulk':>7} {'I_supply':>8} {'dV_pp':>6}")
    out = []
    paths = {"at bridge": (0.0, 0.0), "upstream": (5.5e-3, 15e-9),
             "behind 0.47uH": (8.5e-3, 485e-9)}
    for n_ph in (6, 8, 10):
        for where, (r_add, l_add) in paths.items():
            b = dict(BULK["22 uF hybrid"])
            b["ESR"] = 0.6 * b["ESR"] + r_add
            b["ESL"] += l_add
            branches = {"ceramic": bank(MLCC, 3 * n_ph), "bulk": b,
                        "supply": BRANCHES["supply"]}
            rms, v = split_ripple(i_dc, dt, branches)
            i_cer = rms["ceramic"] / (3 * n_ph)
            tag = f"{n_ph}x1210/phase, bulk {where}"
            print(f"   {tag:38} {i_cer:9.2f}A {rms['bulk']:6.2f}A {rms['supply']:7.2f}A "
                  f"{np.ptp(v):5.2f}V")
            out.append((n_ph, where, i_cer, rms["bulk"], np.ptp(v)))
    return out


def plot_placement(rows_at_bridge, out):
    """Per-part RMS current against rating, for the three bulk placements."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.0))
    col = {"at bridge": "#b02a2a", "upstream": "#c2622d", "behind 0.47uH": "#3c8a3a"}
    for where, c in col.items():
        sel = [r for r in out if r[1] == where]
        ax1.plot([r[0] for r in sel], [r[3] for r in sel], "o-", color=c, label=f"bulk {where}")
        ax2.plot([r[0] for r in sel], [r[2] for r in sel], "s-", color=c, label=f"bulk {where}")
    ax1.axhline(1.5, color="#555", ls="--", lw=1)
    ax1.text(6.05, 1.65, "22 uF hybrid rating: 1.5 A (100 kHz, 105 C)", fontsize=7.5)
    ax1.set_ylabel("RMS current in the 22 uF bulk capacitor [A]")
    ax1.set_title("Bulk capacitor current at 20 A RMS", fontsize=9.5)
    ax2.axhline(MLCC["I_10C"], color="#555", ls="--", lw=1)
    ax2.text(6.05, MLCC["I_10C"] + 0.05, "MLCC 10 C rise: 2.26 A", fontsize=7.5)
    ax2.set_ylabel("RMS current per 1210 MLCC [A]")
    ax2.set_title("Per-MLCC current at 20 A RMS", fontsize=9.5)
    ax2.set_ylim(0, 2.6)
    for ax in (ax1, ax2):
        ax.set_xlabel("1210 MLCCs per phase (1.77 uF each at 48 V)")
        ax.set_xticks([6, 8, 10])
        ax.grid(alpha=0.3)
        ax.legend(frameon=False, fontsize=7.5)
    fig.tight_layout()
    fig.savefig(OUT / "p1_dclink_ripple_split.png", dpi=200)


if __name__ == "__main__":
    validate()
    sweep()
    rows, (i_dc, dt) = split_study()
    out = placement_study(i_dc, dt)
    plot_placement(rows, out)
    print("\nwrote", OUT / "p1_dclink_ripple_split.png")
