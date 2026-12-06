# GaN Joint Drive Rev A: design log

Every decision, calculation and assumption behind the board, in the order they were made.
The point of this file is that any number on the board can be traced back to where it came from.

**Entry types**

| Prefix | Meaning |
|---|---|
| `D-nnn` | Decision: what was chosen, the alternatives, and why |
| `C-nnn` | Calculation: inputs (with sources), method, result, and the script that reproduces it |
| `A-nnn` | Assumption: something taken as true without proof, and what would change if it is wrong |
| `Q-nnn` | Open question for the reviewer |
| `UNVERIFIED` | A part fact not yet confirmed against its datasheet. Never used for a layout or rating decision until it is cleared |

**Reproducing the numbers.** Every calculation lives in a script under `analysis/`.
Run from the project folder, e.g. `uv run analysis/dclink_ripple.py`. The scripts pin their
own dependencies (PEP 723 headers), so `uv` is the only requirement.

---

## Phase 1: requirements and architecture (started 2026-12-06)

### Project setup

- Altium Designer 25 (AD25), Altium 365 managed project `GaN_Joint_Drive`, at
  `C:\Users\Public\Documents\Altium\GaN_Joint_Drive`. Its git remote is the Altium 365 workspace.
- Documentation in `docs/`, figures in `docs/figures/`, calculation scripts in `analysis/`.
  Figures for the portfolio are prefixed with the phase (`p1_...`).

### Reviewer answers to the Phase 1 kick-off questions (2026-12-06)

| ID | Question | Answer |
|---|---|---|
| D-001 | Is "40 A peak for 2 s" RMS or amplitude? | **40 A RMS for 2 s**, i.e. 56.6 A sine amplitude, a 2x overload of the 20 A RMS continuous rating |
| D-002 | How does the power stage reject heat? | **Insulating gap pad from the board's motor-side face to the aluminum actuator housing** |
| D-003 | Power input topology | Reviewer delegated the choice. **Decision: one 48 V input per joint, tapped from a harness (no pass-through).** Reasoning below |
| D-004 | Where does regenerative energy go? | **Design for both** a battery (absorbs regen) and a bench/AC-DC supply (cannot) |

**D-003 reasoning (power input).** If power were daisy-chained through each board, the input and
output connectors and the copper between them would carry the sum of every downstream joint's
current. A six-joint arm at the 21 A per joint continuous bus current is over 100 A worst case
(less with realistic duty, but the connectors have to be sized for the worst case). That needs
XT60-class connectors and wide 2 oz pours that a 60 mm board can't spare. Tapping each joint off
a harness keeps this board at its own ~21 A. Cost: the harness needs a splice or a T-connector
per joint. That's acceptable for a robot arm and is how most multi-joint robots are wired.

**D-004 consequences (regen).**
1. Hardware overvoltage cut-off: a comparator on the bus divider pulls the timer break input,
   independent of firmware. Threshold set between the highest normal bus voltage and the 60 V
   limit (value fixed in Phase 2).
2. Brake chopper: footprint for a switch plus a connection to an external braking resistor,
   fitted only when the joint runs from a supply that cannot sink current. Space is confirmed
   in the Phase 1 size study.
3. Firmware limits regenerative current as the first line of defence. The hardware cut-off is
   the backstop.

### C-001: DC-link capacitor RMS ripple current

**Question.** How much RMS current must the DC-link capacitors carry at 20 A RMS phase current,
and at the 40 A RMS overload?

**Method.** `analysis/dclink_ripple.py` builds the DC-side current of a three-phase two-level
inverter with centre-aligned SVPWM and sinusoidal phase currents. With centre-aligned PWM the
three on-intervals are nested around the period centre, so phases x and y overlap for
`min(d_x, d_y)` of the period. That gives the exact per-period mean of `i_dc` and of `i_dc²`
without sampling. Capacitor RMS current is `sqrt(mean(i_dc²) - mean(i_dc)²)`.

**Validation.** Compared against the closed form from Kolar and Round (IEE Proc. Electr. Power
Appl., 2006):
`I_C,rms = I_rms · sqrt(2M·[√3/(4π) + cos²φ·(√3/π − 9M/16)])`, with
`M = V_phase,pk / (V_dc/2)`. The two agree to a relative error of 6e-8 over
M = 0.2 … 1.155 and φ = 0 … 90°.
(Both are independent of the zero-sequence injection: adding the same offset to all three
duties changes `Σ min(d_x,d_y)·i_x·i_y` by `offset·(Σ i)² = 0`.)

**Result.**

| Condition | Worst-case capacitor current | Where |
|---|---|---|
| 20 A RMS continuous | **13.0 A RMS** (0.650 × I_phase) | M = 0.62, φ = 0° |
| 40 A RMS for 2 s | **26.0 A RMS** | same |

Figure: `docs/figures/p1_dclink_ripple_vs_M.png`.

**Assumptions** (A-001). Phase currents are ideal sinusoids: PWM ripple in the motor current is
ignored, as is dead time. The phase current is taken as constant within each switching period
(fsw/f1 ≥ 100 at the highest electrical speed of interest). This is the standard basis for
DC-link sizing and is good to a few percent when the phase ripple is small next to the RMS current.

*How this ripple divides between the ceramic and bulk capacitors is calculated in C-002,
once the capacitor parts are verified.*

### Power stage datasheet facts (verified 2026-12-06)

Sources were read from the manufacturer PDFs, and the numbers below were checked against the
rendered pages. "Graph" means read off a datasheet figure (about ±3 %).

| Fact | LMG2100R044 (TI SNOSDF9B Rev B, Mar 2024) | EPC2367 (EPC, rev. 2026-06-12) | EPC2306 (EPC, rev. 2026-04-29) |
|---|---|---|---|
| Voltage rating | **93 V** VIN/SW/HS abs max; 100 V only as 100 ms pulses, 1000 per lifetime (p.4 §5.1); ROC VIN ≤ 90 V (p.4 §5.2) | 100 V continuous, 120 V repetitive transient (p.1) | 100 V, 120 V transient (p.1) |
| Continuous current | **35 A at TJ = 25 °C** (abs max, p.4); 125 A for 300 µs; SOA lines stop at 1 ms (Fig 5-8) | 101 A at TJ < 125 °C (p.1) | 63 A at TJ ≤ 125 °C, an electromigration limit (p.1) |
| R_DS(on) at 25 °C, typ / max | HS 4.4 / 6.0, LS 4.3 / 5.7 mΩ at 16 A (p.5) | 1.2 / 1.5 mΩ at 30 A (p.1) | 2.5 / 3.1 mΩ at 25 A (p.1) |
| R_DS(on) multiplier at 100 / 125 °C (graph) | 1.39 / 1.57 (Fig 5-6) | 1.49 / 1.65 (Fig 9 p.3) | 1.47 / 1.66 (Fig 9 p.3) |
| Q_oss per FET at 48 V (graph) | 26.3 nC (Fig 5-4), + 30 pF HV well (p.6) | 53 nC (Fig 6; table 54 nC at 50 V) | 43 nC (Fig 6; table 44 nC at 50 V) |
| Reverse conduction at 28 A, 25 / 125 °C (graph) | 2.55 / 2.81 V (Fig 5-5) | ≈ 2.25 / 2.35 V (Fig 8) | ≈ 2.3 / 2.45 V (Fig 8) |
| Thermal resistance | R_θJB **6.2 K/W for the whole package**, R_θJC(top) 0.7 K/W (p.5 §5.4) | R_θJB 2.4, R_θJC(top) 0.5 K/W per FET (p.1) | R_θJB 3.0, R_θJC(top) 0.5 K/W per FET (p.1) |
| Package | 5.5 × 4.5 × 0.85 mm VQFN-17, top-side cooling windows | 3.3 × 3.3 × 0.6 mm QFN with wettable flanks; top is the substrate, at source potential (p.7) | 3 × 5 mm QFN, top at source potential |
| Protection built in | VCC and bootstrap UVLO only. **No interlock** (HI = LI = 1 turns both FETs on, p.12 §7.3.1), no overtemperature, no overcurrent | none (discrete FET) | none |

Driver for the discrete option: **TI LMG1210** (SNOSD12D Rev D). 200 V switch-node rating;
1.5 A source / 3 A sink; 10 ns propagation delay; dead time adjustable 0.8 to 20 ns in PWM mode,
or set by the MCU in independent-input mode. Internal 5 V LDO from a 6 to 18 V input; external
bootstrap diode with an internal switch that prevents overcharging; thermal shutdown at 150 °C;
WQFN-19, 3 × 4 mm.

The EPC-recommended half-bridge driver uP1966E is rated only 85 V on PHASE and BOOT
(uP1966E_EPC-DS-F0000, Aug 2021). It fails the 100 V rule and is excluded.

### C-003: power-stage loss and junction temperature

**Question.** Does each candidate keep its junctions below 125 °C at the continuous rating and
through the 2 s overload, cooled through the board into the housing (D-002)?

**Method.** `analysis/power_stage_losses.py`, the same first-order model for every candidate:

- conduction `I_rms² · R_DS(on)(Tj)`, iterated with Tj;
- switching `f · [V · |i| · t_TR + Q_oss · V]`, with `t_TR = 2 · V / (25 V/ns)`. TI calls the
  25 V/ns figure "a conservative estimate" (SNOSDF9B §8.2.2.4 Eq. 5). The same edge rate is
  applied to the EPC option, which is conservative for it as well;
- dead time `f · 2 · t_dt · V_SD(|i|) · |i|` with 15 ns per edge (A-006);
- thermal: `Tj = T_housing + P_phase · R_shared + P_FET · R_own`, where
  `R_own = R_θJB + via array` and `R_shared = gap pad + spreading = 1.19 K/W` per phase.

**Key insight: standstill is the design point, not rotation.** A robot joint holds torque at
zero speed. Then the current vector stops, and the worst phase carries the full amplitude
(28.3 A for 20 A RMS) as DC. That doubles that half bridge's conduction loss compared with
the rotating case, and the 2 s overload at standstill means **56.6 A DC for 2 s** through one
phase.

**Result** (hottest junction, max R_DS(on), housing 60 °C):

| Case | LMG2100R044 | EPC2367 + LMG1210 | EPC2306 + LMG1210 |
|---|---|---|---|
| Rotating, 20 A RMS | 98 °C (3.8 W per phase) | 67 °C (1.5 W) | 70 °C (2.3 W) |
| **Standstill, 28.3 A DC** | **152 °C** (122 °C with typ R_DS(on)) | **73 °C** | 81 °C |
| Rotating, 40 A RMS, 2 s | 238 °C | 80 °C | 98 °C |
| **Standstill, 56.6 A DC, 2 s** | 411 °C (and 56.6 A > its 35 A rating) | **102 °C** | 155 °C |
| Stage efficiency at 1 kW (3 phases, typ) | 99.13 % | **99.59 %** | 99.41 % |

Figure: `docs/figures/p1_power_stage_losses.png`.

**Sensitivity** (same script). With the via-array resistance raised 50 % and the pad plus
spreading resistance doubled, EPC2367 reaches 80 °C at standstill and 128 °C at the 2 s
overload. The overload number is a steady-state bound: the local thermal time constant is
estimated at about 0.5 s (0.09 J/K under one FET, about 6 K/W), so 2 s is about 4 time
constants.

**Fair counter-case for the LMG2100R044.** TI built it for top-side cooling
(R_θJC(top) = 0.7 K/W). If the power stage sat on the motor-side face with its top pressed into
the housing through a 0.25 mm insulating pad, the junction-to-housing resistance would drop to
about 2.9 K/W. Continuous standstill would then be 80 °C, which passes. The 2 s overload would
still reach 162 °C, and it would still be outside the 35 A and 93 V ratings.

**Assumptions.**
- A-004: housing at 60 °C, isothermal under the board. Your actuator design sets the real number.
- A-005: thermal path. Gap pad 0.5 mm compressed at k = 5 W/(m·K) over a 12 × 12 mm zone per
  phase, plus 0.5 K/W spreading. Via arrays: 2.5 K/W under the 5.5 × 4.5 mm LMG2100,
  4.0 K/W under each 3.3 × 3.3 mm EPC2367, and 3.6 K/W under each 3 × 5 mm EPC2306. Each is
  scaled to the device's footprint, so the smaller EPC parts get the *worse* value. To be
  replaced by a real via count in Phase 4 (JLCPCB fills and caps via-in-pad free on
  6-layer boards).
- A-006: 15 ns dead time per edge. That covers the LMG2100's 8 ns maximum delay mismatch and
  the LMG1210's 3.4 ns, with margin. Tuned on the double-pulse test.
- First-order switching model; no reverse recovery (GaN has none, Q_rr = 0).

### D-005: power stage, **recommend discrete EPC2367 + LMG1210** (needs your approval)

You asked me to argue before switching away from the LMG2100R044. This is that argument. The
LMG2100R044 stays in the design until you approve.

**Why the LMG2100R044 can't meet this spec:**
1. **Voltage.** Its VIN, SW and HS pins are rated 93 V continuous; 100 V is allowed only as
   100 ms pulses, 1000 times in its life. It fails your "all bus parts rated 100 V" rule as
   written. The real margin over a 60 V bus is 33 V, which may be acceptable, but that is
   your call, not mine.
2. **Current.** It is rated 35 A continuous at TJ = 25 °C, and pulses are rated only up to
   1 ms. The 2 s overload you confirmed (D-001) is 56.6 A, and at standstill that is DC in one
   half bridge. Nothing in the datasheet covers that.
3. **Heat, with the cooling path you chose.** Cooled through the board, all of its heat crosses
   one R_θJB of 6.2 K/W. Continuous standstill already reaches 122 to 152 °C, before any
   overload. It needs top-side cooling to work, and even then the overload fails (above).

**Why EPC2367 + LMG1210:**
- 100 V continuous and 120 V transient FETs, with a 200 V driver: every bus-facing pin meets
  the rule.
- 101 A rated at TJ < 125 °C: 1.8 times the 56.6 A overload.
- R_DS(on) 1.2 mΩ typ, which drives every result above: 73 °C at continuous standstill,
  102 °C at the 2 s overload, 99.6 % stage efficiency.
- Two heat sources per phase, each with its own 2.4 K/W path, instead of one 6.2 K/W path.
- Small 3.3 × 3.3 mm QFN with wettable flanks: assemblable at JLCPCB/PCBWay and
  inspectable.

**What the switch costs, honestly:**
- More parts per phase: 2 FETs + 1 driver + bootstrap diode + gate resistors, against one
  package. The board-area impact is measured in the size study (C-004).
- Layout risk moves to me. Instead of one power loop inside a package, there is a power loop
  and two gate loops per phase to get right. EPC's layout notes cover it: return path on the
  first inner layer under the devices, gate loop perpendicular to the power loop, Kelvin source
  via next to the gate pad (EPC2367 datasheet, Layout Considerations).
- Neither option has a hardware interlock. Dead time must come from the timer (TIM1 dead-time
  insertion is hardware, set once at boot) or from the LMG1210's PWM mode (resistor-set dead
  time, inherently no overlap). Choice made in Phase 2.
- Cost: about $60 per board at quantity 1 (6 × $7.37 + 3 × $5.18) against about $27
  (3 × $8.87).
- Availability: EPC2367 is in stock at Digi-Key (45,006) but not on LCSC. The LMG1210 is out of
  stock at Digi-Key until February 2027, but LCSC has 2,267. JLCPCB would need the EPC2367
  sourced globally or consigned; PCBWay buys from Digi-Key.

**Alternatives rejected:**

| Part | Why not |
|---|---|
| LMG2100R026 | Better (55 A at TJ < 125 °C), but still 93 V, 1.6 A short of 56.6 A, and zero stock at Digi-Key, TI and LCSC |
| LMG3100R017 (single FET + driver, ×2 per phase) | Meets every rating (100 V, 126 A at 125 °C), but not stocked at Digi-Key, 39-week lead time |
| EPC2306 + LMG1210 | Cheaper, but 63 A electromigration limit and 155 °C at the 2 s overload |
| EPC23102 / EPC23108 ePower stages | Integrated like the LMG2100, but 35 A at 25 °C and 80 V operating |
| Any FET + uP1966E | Driver rated 85 V |

### Current-sense datasheet facts (verified 2026-12-06)

**TI INA241** (SBOSA30D Rev D, Dec 2024; A and B families Active):
- common mode −5 to 110 V operating, −20 to 120 V survival (passes the 100 V rule);
- supply 2.7 to 20 V;
- gains 10 / 20 / 50 / 100 / 200 V/V (suffix 1 to 5); A grade gain error ±0.01 % max;
- 1.1 MHz bandwidth at every gain; settles to 1 % in 1 µs;
- linear output range GND + 50 mV to VS − 200 mV (p.6 §6.5);
- input noise 62 / 49 / 39 nV/√Hz at gains 10 / 20 / 50 (p.7).

Enhanced PWM rejection holds the output for 1 µs after a large common-mode dV/dt. It works up
to 125 kHz PWM, or with edges at least 3 µs apart (p.16 §7.3.1.1). **No V/ns rating is given
(UNVERIFIED at 20 to 50 V/ns; bench test in the double-pulse plan).**

Stock (2026-12-06):

| Part | Digi-Key | LCSC |
|---|---|---|
| INA241A2 (20 V/V) | 0, expected 08-Mar-2027 | 0 |
| INA241A3 (50 V/V) | 0 | 6,698 |
| INA241A1 (10 V/V) | — | 3,882 |

Rejected:
- INA240: 80 V operating (fails the 100 V rule);
- AD8418A: 70 V (fails);
- INA750: integrated shunt, but only ±25 A continuous over temperature, below the 28.3 A standstill
  current.

### C-005: shunt value and amplifier gain

**Constraints.**
- Range: linear to at least ±65 A, i.e. the 56.6 A overload peak plus PWM ripple plus trip margin
  (SNS-2).
- Output window: the INA241 runs from the 3.3 V analog rail, so its output can never exceed the
  ADC input range. With REF at mid-supply, the linear window is 0.05 to 3.1 V, about ±1.45 V
  around 1.65 V.
- Dissipation: shunt loss at standstill must stay small.

| Shunt × gain | mV/A | Linear range | ADC LSB | Amp noise, referred (1.1 MHz BW) | Shunt loss, 28.3 A DC / 56.6 A, 2 s | Stock of that gain |
|---|---|---|---|---|---|---|
| 0.5 mΩ × 50 (A3) | 25 | **±58 A, too small** | 32 mA | 69 mA rms | 0.40 / 1.6 W | LCSC 6,698 |
| 1 mΩ × 20 (A2) | 20 | ±72 A | 40 mA | 64 mA rms | 0.80 / 3.2 W | **none until Mar 2027** |
| **1 mΩ × 10 (A1)** | 10 | ±145 A | 80 mA | 82 mA rms | 0.80 / 3.2 W | LCSC 3,882 |

Noise = input-referred density × √(1.57 × 1.1 MHz) ÷ R_shunt.

**Decision (proposed): 1 mΩ 4-terminal shunt (Vishay WSK1216, 3 W at 70 °C terminal) with
INA241A1 (10 V/V).** The ADC step looks coarse (80 mA), but the amplifier's own noise is the
same size, so a finer ADC step would not buy real resolution. An RC filter at the amplifier
output (about 500 kHz, settling to 1 % in about 1.5 µs) cuts the noise to about 55 mA rms per
sample; the quantization noise (LSB/√12) is 23 mA rms.

INA241A2 is pin-for-pin the same part. If it is back in stock before the BOM is frozen it can be
fitted, giving twice the gain, ±72 A and lower noise; only the trip-threshold resistors change.
I relaxed my own derived target SNS-3 from "≤ 50 mA/LSB" to "≤ 100 mA RMS total noise per
sample" because that is the quantity that matters for the current loop.

**Consequences for firmware (noted for Phase 2).** Each switching edge freezes the INA241 output
for 1 µs, and the enhanced rejection needs edges at least 3 µs apart. At 100 kHz, a phase
whose duty is below 30 % or above 70 % has an on-time or off-time under 3 µs. The ADC trigger
must sit away from every edge, and the firmware should rebuild the worst-placed phase from
the other two (i_a + i_b + i_c = 0). Inline shunts on all three phases make that possible.

**Consequence for protection.** The amplifier's 1 µs hold plus about 1 µs of settling sets the
overcurrent detection delay (PRT-2, ≤ 2 µs). That is fine for motor overcurrent, where
48 V across tens of µH gives about 1 A/µs. It is not fast enough to protect against a hard
short at the board terminals. Neither GaN option has short-circuit withstand rating, so a hard
short is outside what Rev A can survive. That limit is stated, not hidden.

**Overcurrent comparator: TLV9024 (quad, open-drain).** 100 ns typ high-to-low at 5 V; about
96 ns at 3.3 V with 100 mV overdrive (graph). Supply 1.65 to 5.5 V; Active with Digi-Key stock.
Two quads give 8 channels: phase window comparators (6), bus overcurrent (1) and bus
overvoltage (1), all wired-OR into TIM1_BKIN.

Rejected:
- LM393B/LM339B: 1 µs, and the input common mode only reaches V+ − 2 V;
- TLV3202 and LMV762: push-pull outputs, which can't be wired-OR.

The datasheets give only typical delays (UNVERIFIED max).

**Divider resistors.** Thick film is rated 75 V at 0603, 150 V at 0805 and 200 V at 1206
(Vishay CRCW, Yageo RC). The 48 V bus divider uses 0805 or larger.

### C-002: how the ripple divides between ceramics and bulk, and D-006 (DC link)

**Verified part data** (manufacturer tools and datasheets, 2026-12-06):

| Part | Data | Stock |
|---|---|---|
| Samsung CL32B475KCIZNWE (1210, 4.7 µF, 100 V X7R) | **1.77 µF left at 48 V** (−62 %, Samsung DC-bias data). ESR 9.9 mΩ at 100 kHz. 2.26 A at 100 kHz for a 10 °C rise, 3.13 A for 20 °C | Digi-Key 45,017, Mouser 32,938 |
| Würth 875575957003 (WCAP-HSG5 hybrid, 22 µF 100 V, 10 × 10.5 mm) | ESR ≤ 45 mΩ, 1.5 A ripple at 100 kHz / 105 °C (datasheet rev 001.002) | Digi-Key 91 |

Only Würth hybrids and Panasonic OS-CON SXV reach 100 V among bulk capacitors (the Panasonic,
Chemi-Con, Nichicon, Rubycon and TDK hybrids stop at 80 V). OS-CON is at a 55-week lead time.

**Method.** `analysis/dclink_ripple.py`, part 3 and part 4.
1. Simulate i_dc at the worst case (M = 0.617, φ = 0), with 400 samples per PWM period over one
   electrical cycle.
2. FFT it, and divide every harmonic between the ceramic bank, the bulk branch and the supply
   cable in proportion to their admittances.
3. Sum the branch currents back to RMS, and reconstruct the bus voltage ripple.

**What the model showed (three findings worth explaining in an interview):**
1. **With the bulk capacitor next to the ceramics, the bulk capacitor takes most of the ripple:**
   3.5 to 7 A RMS per hybrid, against a 1.5 A rating, while each MLCC carries under 1 A. At
   48 V the MLCCs have lost about 60 % of their capacitance. Twelve of them (21 µF) are about
   75 mΩ at 100 kHz, no lower than one hybrid's |Z| of about 58 mΩ.
2. **Moving the bulk capacitor upstream (behind the protection FETs, shunt and about 15 nH of
   trace) makes it worse,** at 6.8 A. The extra inductance puts the bulk branch's series
   resonance near 215 kHz (22 µF with about 25 nH), right on the 2 × f_sw ripple harmonic.
3. **A 0.47 µH inductor between the bulk capacitor and the ceramic DC link fixes it.** The
   ceramics then carry the switching ripple and the bulk capacitor sees almost none:

| Config, 20 A RMS worst case | Per MLCC | Bulk | Bus ripple |
|---|---|---|---|
| 6 × 1210/phase, bulk next to ceramics | 0.54 A | 5.5 A (**3.7 × rating**) | 0.86 V pp |
| 6 × 1210/phase, bulk upstream | 0.59 A | 6.8 A (**4.5 ×**) | 0.87 V pp |
| **6 × 1210/phase, bulk behind 0.47 µH** | **0.78 A** (rating 2.26 A at 10 °C) | **0.58 A** (rating 1.5 A) | **1.25 V pp** (2.6 %) |
| 8 × 1210/phase, bulk behind 0.47 µH | 0.57 A | 0.42 A | 0.93 V pp |

At the 40 A RMS overload every current doubles: 1.56 A per MLCC, 1.16 A in the bulk capacitor
and 2.5 V pp of ripple. That is still inside the ratings, and it lasts only 2 s.
Figure: `docs/figures/p1_dclink_ripple_split.png`.

**Filter stability.** The 0.47 µH inductor and the 32 µF ceramic bank resonate at about 41 kHz,
with characteristic impedance Z0 = √(L/C) ≈ 0.12 Ω. Damping from the bulk capacitor's ESR gives
Q ≈ 3 to 4, so the filter's output impedance peaks at about 0.5 Ω. The inverter looks like a
negative resistance of −V²/P ≈ −2.3 Ω at 1 kW. 0.5 Ω is well below 2.3 Ω, so Middlebrook's
condition for input-filter stability holds with about 5× margin. This is a first-order check;
it gets re-done with the real inductor in Phase 2.

**D-006 (proposed): DC link.**
- 6 × Samsung CL32B475KCIZNWE per phase (18 in total, 32 µF effective at 48 V), placed at the
  FETs per the EPC layout guidance. Plus small high-frequency 100 V capacitors at each FET pair
  (values set in Phase 2; no 0402 0.1 µF 100 V part exists, so 0603).
- 1 × Würth 875575957003 (22 µF 100 V hybrid) at the input.
- A 0.47 µH inductor between them, rated at least 25 A RMS and 50 A saturation. **Part chosen in
  Phase 2 (UNVERIFIED);** it also acts as the input EMI filter.

### C-004: board size study, and D-007 (diameter)

**Method.** `analysis/board_size_study.py`:
1. Every part on the Phase 1 list gets a courtyard: its land pattern plus 0.25 mm per side.
2. Parts are grouped into blocks, and each block gets a routing and spacing factor (A-007).
3. A disc packs rectangles at about 85 %, and the outer 1 mm is kept clear.
4. Two build concepts are compared:
   - **S, single-sided:** every part on the outer face except the encoder. The motor-side face
     stays flat for the gap pad.
   - **T, two-sided:** the MCU, LAN9252 and encoder sit on the motor-side face, inside a pocket
     machined in the housing. Everything else is on the outer face.

**Result** (base factors; range for factors ±15 %):

| Concept | Area needed on the outer face | Smallest diameter | Housing pocket |
|---|---|---|---|
| S, single-sided | 2,938 mm² | **68 mm** (63 to 73) | Ø 11 mm (encoder only) |
| T, two-sided | 2,331 mm² | **61 mm** (57 to 65) | **Ø 32 mm** (34 at +15 %) |

A 60 mm board offers about 2,250 mm² of packable area per face. Figure:
`docs/figures/p1_board_size_study.png`.

**Why 60 mm single-sided doesn't fit.** Three blocks alone take about 1,730 mm², 77 % of a
60 mm face:
- the power stage: 675 mm². About 40 % of its courtyard area is the 18 DC-link MLCCs, needed
  because they lose 60 % of their capacitance at 48 V;
- input and protection: 728 mm²;
- the EtherCAT magnetics and connectors: 327 mm².

**D-007 (proposed): Rev A at 68 mm, concept S.** The smallest diameter that works with a flat
motor-side face is about 68 mm. 60 mm is reachable only with concept T, and even then the base
case is 61 mm, with no margin.
- **For S at 68 mm:**
  - the housing face stays flat apart from an 11 mm encoder pocket;
  - assembly is one-sided except for the encoder;
  - every test point is reachable from the outer face during bring-up;
  - the gap pad covers the whole power stage;
  - 68 mm still fits behind an 80 to 100 mm outrunner.
- **For T:** it is the Rev B shrink, once the power-stage layout is proven. It needs a 32 to
  34 mm pocket in the housing.

The final outline is frozen at the start of Phase 4, from the real netlist.

### D-008: MCU, STM32G474CET6 (LQFP48)

**Verified** (ST DS12288 Rev 6; RM0440 Rev 9):
- Cortex-M4F at 170 MHz, 512 KB flash, 128 KB SRAM;
- HRTIM with 184 ps resolution, and a comparator fault reaches the HRTIM outputs in 31 ns max;
- TIM1, TIM8 and TIM20, each with BRK and BRK2 inputs fed by pins and COMP1 to 7;
- 5 ADCs at 4 Msps; 7 comparators (31 ns max); 3 SPIs at up to 75 MHz;
- 29.5 mA at 170 MHz.

| Package | I/Os |
|---|---|
| LQFP48 | 38 |
| UFQFPN48 | 42 |
| LQFP64 | 52 |

**Stock is the problem.** Every G474 code is at 0 at Digi-Key (52 weeks, "in-stock date
unavailable") and out of stock at the ST eStore; the authorized channels on findchips show 0.
The **only stocked G474 is the LQFP48 at LCSC (1,949)**. UFQFPN48 has 0 and LQFP64 has 1.

**Pin budget in LQFP48: 37 of 38 I/Os.** Phase-voltage sensing is dropped; the phase voltages get
test points instead, and the absolute encoder makes back-EMF sensing unnecessary. SWO and SYNC1
are dropped too.

| Function | Pins |
|---|---|
| PWM | 6 |
| Break input (BKIN) | 1 |
| Driver enable | 1 |
| Analog inputs | 7 |
| SPI to LAN9252 + IRQ / SYNC0 / reset | 7 |
| SPI to encoder | 4 |
| SWD | 2 |
| HSE crystal | 2 |
| UART | 2 |
| LEDs (incl. the EtherCAT ERR LED, which the LAN9252 has no pin for) | 3 |
| Brake chopper | 1 |
| **Total** | **37** |

**Why keep the G474 rather than a cheaper G431: duty resolution.**
- TIM1 at 100 kHz centre-aligned has 850 counts, so each step is 48 V / 850 = 56 mV.
- Quasi direct drive windings are low resistance (0.1 to 0.3 Ω, Q-004). A 56 mV step is then
  0.2 to 0.5 A of current quantization at standstill.
- The HRTIM's 184 ps gives steps of about 2 mV.
- HRTIM units A to D sit on PA8 to PA11 and PB12 to PB15, which exist in LQFP48. Pin plan to be
  verified in Phase 2.

**Alternate: STM32G431CBU6** (UFQFPN48, LCSC 6,000). It has no HRTIM, only 2 ADCs (two phases
sampled at once, the third rebuilt from i_a + i_b + i_c = 0), and 32 KB SRAM.

**Agent-found gotchas for Phase 2:**
- PC13 to PC15 can only sink 3 mA.
- A high level on PA9/PA10 turns on 5.1 kΩ pull-downs on PB4/PB6 until UCPD1_DBDIS is set.
- PA11 is the only BKIN2 pin in 48-pin packages.

### D-009: encoder, AS5047U (AS5047P as alternate)

- **AS5047P** (datasheet v2-00): 14-bit; SPI mode 1 at up to 10 MHz with 16-bit frames and even
  parity; 90 to 110 µs raw latency, with DAEC reducing the residual to 1.5 to 1.9 µs; magnet field
  35 to 70 mT (reference N35H Ø8 × 3 mm); TSSOP-14.
  - The product moved from ams to Infineon on 1 July 2026. Digi-Key: old code "Discontinued at
    DigiKey", new code 0 until Feb 2027. LCSC has 6,770 of the old code.
  - Manufacturer lifecycle: UNVERIFIED.
- **AS5047U** (proposed primary): same sensor core, plus **24- or 32-bit SPI frames with an 8-bit
  CRC** (useful next to GaN switch nodes), and DAEC applied on SPI as well as ABI/UVW. Digi-Key
  256, LCSC 483.
  - **Pin compatibility with the AS5047P: UNVERIFIED, checked in Phase 2.**
- 3.3 V mode (VDD tied to VDD3V3), because the MCU's SPI pins PA5/PA7 are not 5 V tolerant.
- SPI clock 170 MHz / 32 = 5.3 MHz; /16 would be 10.6 MHz, over the 10 MHz limit.
- The datasheet gives the magnet field, not an air gap. The air gap is set in the mechanical
  design and checked against the field range.

### D-010: EtherCAT parts

- **LAN9252I/ML**, the −40 to 85 °C grade. A 60 °C housing rules out the 0 to 70 °C commercial
  part.
  - Datasheet DS00001909C. Typical 0.64 W, including 82 mA drawn through the magnetics.
  - SPI FASTREAD runs at up to 80 MHz, plain READ only to 30 MHz.
  - Stock: Mouser 216, Verical 2,390, microchipDIRECT 0 (80 due May 2027); LCSC C2758355, stock
    UNVERIFIED. **Buy early.**
- **The magnetics centre taps must be powered** (TX centre tap to VDD33TXRX), so the transformers
  must be 1CT:1CT.
  - **Proposed: Bourns SM453229-381N7Y × 4** (4.7 × 3.3 × 2.9 mm; 350 µH at 8 mA; 1500 VAC;
    Newark 31,050; LCSC C913239) plus 4 common-mode chokes. Bourns names SRF2012A-801Y, specs
    UNVERIFIED.
  - Alternate: TDK ALT3232M-151-T001 (3.2 × 3.2 mm, but 150 µH and no hipot rating stated).
  - The LCSC "ALT4532" listing may be a clone; avoid it.
- **Connectors: JST GH SM04B-GHS-TB** (1.25 mm pitch, positive latch, 1 A / 50 V, −40 to
  105 °C; LCSC 44,975). Use the 5-way part if the cable has a drain wire.
  - XT-style and Molex Pico-Lock were rejected: Pico-Lock has no vertical header. DF13 has no
    release latch and is rated only to 85 °C.
- **EEPROM: 24LC32AT-I/OT** (SOT-23-5; Mouser 52k; LCSC C616245).
  - The LAN9252 can't emulate the EEPROM, so it is mandatory.
  - A 32 Kbit part needs the E2PSIZE strap high, which makes the RUN LED active-low (the two
    share pin 45).
- **No ERR LED pin on the LAN9252.** The MCU drives ERR.
- **25 MHz clock.** The EtherCAT budget is ±25 ppm in total, and the crystal must take 300 µW of
  drive, or a 500 Ω series resistor with CL ≤ 12 pF.
  - The candidate ECS-250-12-33B-CKN-TR (±10 / ±10 ppm) has UNVERIFIED stock.
  - Phase 2 decides between that crystal and a 25 MHz CMOS oscillator.
- **Transformerless coupling** (Microchip AN2189) needs forced 100 Mb/s full duplex with
  Auto-MDIX off, and the app note's own example is under 10 cm on one board. Magnetics are kept.

### D-011: power tree

- **48 V → 5 V: TI LM5163** (6 to 100 V, 0.5 A; LCSC 3,831) on the SO PowerPAD-8 (DDA)
  footprint. The LM5164 (1 A) and LM5169 (0.65 A, 120 V abs max) drop into the same footprint.
  All three show 0 at Digi-Key today, so the shared footprint is the hedge. The LMR38010 was
  rejected (85 V abs max).
- **The 5 V rail feeds the LMG1210 VDD directly** (allowed range 4.75 to 5.25 V, its LDO
  bypassed). That is exactly the 5 V gate drive the EPC2367 wants, so no 12 V rail is needed.
- **5 V → 3.3 V: TI TPS62821DLCR** (2.4 to 5.5 V in, 1 A, 2 × 1.5 mm; Digi-Key 35,232, LCSC
  8,546). The TPS62822 is a drop-in.
- **Load estimate:**
  - 3.3 V rail: about 0.29 A (LAN9252 about 0.2 A, MCU, four INA241, encoder, LEDs).
  - 5 V rail: about 0.23 A, including three LMG1210s at about 4.4 mA each. That gives the
    0.5 A LM5163 2× margin.
  - The full power budget table is a Phase 2 deliverable.
- The LM5163 runs from 6 V, so bring-up can start at 12 V (SUP-3).

### D-012: input protection

- **TVS: Littelfuse SMDJ60CA** or Bourns SMLJ60CA (3 kW, SMC footprint). It is bidirectional
  because it sits at the connector, ahead of the reverse-polarity switch.
  - VRWM 60 V, VBR min 66.7 V, V_C 96.8 V at 31 A at 25 °C; about 103 V hot.
  - That clamp is **above the LMG2100R044's 93 V abs max**, but inside the EPC2367's 120 V
    transient rating and the LMG1210's 200 V. This is one more point for D-005.
  - Stock: SMDJ60A has 0 at LCSC. The SMCJ60A (1.5 kW, same footprint) has 799 to 910 and is
    the fallback.
  - SMDJ60CA values: UNVERIFIED (only the A version was read).
- **Reverse polarity, inrush and regen: TI TPS48000-Q1** (3.5 to 95 V; 100 V abs max; survives
  −65 V; VSSOP-19; Digi-Key 7,410; LCSC 352) **driving two back-to-back Infineon
  ISC022N10NM6** (100 V, 2.24 mΩ max, 5 × 6 mm; Digi-Key 4,064; LCSC 1,383).
  - With both FETs on, current flows either way, so regen goes back into a battery.
  - Inrush is limited by the gate slew rate.
  - Cost: about 2 W at 21 A (2 × 2.24 mΩ × 21²), more when hot. That loss sits over the gap pad
    too.
  - Rejected:
    - TI LM74700, LM7480x and LM74930: 65 V.
    - LM5050-1: no reverse withstand.
    - LM5069 and LM5066I: no reverse protection.
    - ADI parts: analog.com blocked every access, so their datasheets went unread.
  - Margin: −65 V withstand against a −60 V reversed supply leaves only 5 V.
- **Overvoltage chain (D-004).** In order of threshold:
  1. firmware regen limit;
  2. brake chopper (DNP; a third ISC022N10NM6 plus a freewheel diode);
  3. hardware comparator to BKIN.
  The TPS48000's own overvoltage cut-off **must not open during regen**. It would disconnect the
  battery, which is the energy sink, and the bus would spike toward the 100 V parts. Its
  threshold goes above the others, or it is disabled. Set in Phase 2.

### D-013: connections and temperature sensing

- **48 V input and the motor phases: plated holes for soldering the wires directly.**
  - AWG14 stranded is 1.88 mm across (Alpha Wire), so the hole is about 2.2 mm with a 4.0 mm pad.
  - XT60PW was rejected: rated 80 V DC (fails the 100 V rule), 100 mating cycles.
  - XT30 was rejected: 15 to 20 A.
  - Würth REDCUBE M3: no voltage rating and no LCSC stock.
- **Motor winding sensor: JST GH 2-pin.** A 10 kΩ NTC with a pull-up by default; PT1000 or
  KTY84-130 by resistor change.
- **Board NTC: Murata NCU15XH103F60RC** (0402, 10 kΩ ±1 %, B 3380 K ±1 %; LCSC 63,350). The
  NCP15XH103F03RC I first named is NRND.

### Assumptions (Phase 1)

| ID | Assumption | If it is wrong |
|---|---|---|
| A-001 | Ripple model: sinusoidal phase currents, no dead time, current constant within a PWM period | Few-percent error in C-001/C-002 |
| A-002 | Full function from 24 to 58 V, rated power at 48 V | Changes the UVLO thresholds only |
| A-003 | Supply cable: 0.5 µH and 10 mΩ (0.5 m pair) | Supply-side ripple and hot-plug ringing |
| A-004 | Housing at 60 °C under the board | Every junction temperature in C-003 moves with it |
| A-005 | Gap pad 0.5 mm at k = 5 W/(m·K); via-array resistances as in C-003 | C-003. Sensitivity shown: EPC2367 stays ≤ 128 °C |
| A-006 | 15 ns dead time | Dead-time loss is a small term. Tuned on the double-pulse test |
| A-007 | Size study: routing factors 1.0 to 1.8 per block; 85 % packing | C-004 range shown for ±15 % |
| A-008 | ESL 1 nH per 1210 with vias; 10 nH for the bulk can plus plane; 15 nH of input trace | C-002 split. Matters most for the "upstream" case |
| A-009 | Height limits: outer face 12 mm, motor-side face 1.5 mm. The 22 µF hybrid is 10.5 mm tall | Bulk capacitor choice |
| A-010 | Motor: QDD outrunner, phase resistance 0.1 to 0.3 Ω, inductance tens of µH. **Not yet confirmed (Q-004)** | Current-loop bandwidth, ripple, encoder stray field |

### Open questions for the Phase 1 review

| ID | Question | Why it matters |
|---|---|---|
| Q-001 | **Approve switching the power stage to 2 × EPC2367 + LMG1210 per phase (D-005)?** | The LMG2100R044 misses the 100 V rule and the 2 s overload, and its continuous standstill rating with the chosen cooling |
| Q-002 | **Board size: 68 mm single-sided (proposed), or about 61 to 64 mm two-sided with a 32 mm housing pocket?** Is 60 mm a hard limit? | D-007; it fixes the housing design |
| Q-003 | **MCU stock: proceed with the STM32G474CET6 (LQFP48, LCSC only) and buy parts early, or take the STM32G431 (more stock, no HRTIM)?** | D-008 |
| Q-004 | Which motor? Pole pairs, phase R and L, Kt, maximum speed | CTL-2 bandwidth target, encoder stray field, dead-time tuning |
| Q-005 | OK to use solder pads for power and phases (XT60 is rated only 80 V)? | D-013 |
| Q-006 | Confirm the housing temperature (60 °C) and the height limits (A-004, A-009) | Thermal results; bulk-capacitor height |
| Q-007 | Where should the project live in git? This folder's remote is your Altium 365 workspace. Commit there at each phase end, and/or mirror to a GitHub repo for the portfolio? | Your usual "commit and push per milestone" practice |

### Phase 1 review outcome (2026-12-06)

The reviewer **approved Phase 1 as proposed**. That makes these decisions final:
- **D-005: the power stage switches to 2 × EPC2367 + 1 × LMG1210 per phase.** The LMG2100R044
  is dropped.
- **D-007: Rev A is 68 mm, concept S** (single-sided; only the encoder on the motor-side face).
  The outline is frozen at the start of Phase 4 from the real netlist.
- **D-008: the MCU is the STM32G474CET6 (LQFP48).** Parts are to be bought early.
- D-006 and D-009 to D-013 stand as written: DC link, encoder, EtherCAT, power tree, protection,
  and connections (solder pads).
- A-004 and A-009 (housing 60 °C, height limits) are accepted as working assumptions.

Still open: Q-004 (motor parameters) and Q-007 (where commits are pushed).
