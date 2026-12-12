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

---

## Phase 2: schematics (started 2026-12-06)

### How the schematics are produced (method)

- **Verified pin data first.** Every IC and pinned module was re-verified pin by pin against its
  datasheet by five verification passes, one per block. The pin tables, with document, revision,
  page and table, are in `docs/part_verification/phase2/` (`*_pins.csv` plus reports P1 to P4).
- **Schematic as code.** `tools/schgen/` holds the design: every part, value, pin and net, in
  one reviewable Python file per sheet (`sheet_01_power.py` ... `sheet_06_power_protection.py`,
  `sheet_00_top.py`).
  - `build_symbols.py` writes the library symbols.
  - `regen.py` stages a sheet.
  - `apply_jobs.pas` (run inside Altium through the MCP) clears the sheet's drawing and redraws
    it as one undo step.
  - The Altium files remain the deliverable; the generator makes them reproducible and
    reviewable as a diff.
- **Drafting conventions** (checked with `check_schematic`):
  - power paths and local nodes are drawn as wires: the half bridges, DC-link banks, dividers,
    filters, the input protection chain and the buck output stages (`~NET` pins in the
    generator, joined by `Sheet.wire`, `Sheet.tap` and `Sheet.vchain`);
  - pins on dense IC edges get a short stub and a net label;
  - rails and ground end in global power ports;
  - signals leaving the sheet end in a port. **Altium does not join a port to a net label of
    the same name on its sheet** (found by ERC, D-019). A signal used more than once on a sheet
    therefore has its port on a wire that also carries the net label, either in a port column
    in free space or in line with a label;
  - neighbouring pins on the same rail share one power port through a short bus with junctions;
  - two-pin parts that join directly are drawn touching (`=NET` in the generator);
  - each sheet carries a numbered NOTES block with the values a reviewer needs.
- **Verification of every redraw, independent of the drawing:**
  - `core.check_wiring` unions wires, pins, labels and ports before anything is drawn and
    reports shorts, opens and port/label splits;
  - after drawing, Altium's compiled (flattened) netlist is dumped and compared pin by pin with
    the generator's netlist (`compare_netlist.py`; stacked pins accounted for);
  - then ERC, `check_hierarchy` and `check_schematic`.
- **Part text.** Designator and comment positions that collide are fixed from
  `check_schematic`'s collision-free suggestions, stored in `tools/schgen/textfix/*.json` so a
  redraw keeps them.
- **Caveat for Phase 4.** A redraw re-places every component with new unique IDs. Once the PCB
  exists, schematic edits are made in place (or the PCB is re-linked by designator); the
  generator is not re-run blindly.
- **Project library.** `GaN_Joint_Drive.SchLib` holds 30 symbols in the style of the reviewer's
  existing library: 200 mil IC pins, 100 mil grid, Times New Roman 10.
  - Supply pins sit at the top of the left edge and ground-tied pins at the bottom, so shared
    power ports always land in free space.
  - Pin numbers and names are the datasheet's.
  - Where a manufacturer gives no terminal numbers (Vishay WSK1216 shunt), the project defines
    them, and the Phase 4 footprint will match: 1/2 force, 3/4 sense.

### D-014: LMG1210 in PWM mode (hardware dead time, hardware enable)

The verification found that in independent-input mode the LMG1210's pin 18 is HI, not an
enable. With HI = LI = 1 both FETs turn on (SNOSD12D Table 1, p.15), so the MCU's dead time would
be the only shoot-through protection.

**PWM mode** gives three things:
- an **EN pin**: EN = 0 forces HO = LO = 0;
- **dead time set in hardware** by RDHL/RDLH: one input per phase, so shoot-through is
  impossible by construction;
- **one PWM pin per phase** instead of two, which relieves the 38-pin I/O budget.

Dead time: Rext = 900/t_dt − 25 kΩ (Eq. 4). **34.8 kΩ gives 15.05 ns** on both edges, the
value used in the C-003 loss model. It gets tuned on the double-pulse test.

The cost is that a phase can't sit with only one FET on except at 0 or 100 % duty; FOC doesn't
need that. The mode is sampled at power-up (§7.4), so the straps are resistors to VSS and are
never driven by the MCU.

**Enable / fault net (FAULT_N)** is wired to:
- the EN pins of all three LMG1210s;
- eight open-drain comparator outputs;
- the MCU's fault input (PB10 = HRTIM_FLT3 and TIM1_BKIN);
- DRV_EN, the MCU's enable output, through 3.3 kΩ.

How it behaves:
- **Default off.** A 100 kΩ pull-down keeps the drivers off while the MCU is in reset or
  unprogrammed.
- **High level.** The LMG1210 input threshold is 2.45 V max (Eq. table p.6); its internal
  pull-downs are 100–300 kΩ. The net's high level is about 2.9 V.
- **Comparator sink current.** At most 1 mA, which is within the TLV9024 pull-up guidance of
  100 µA to 1 mA (SNOSDA3H §6.4.1.1).
- **Two independent hardware paths** shut the bridge off with no firmware in the loop:
  - comparator → EN;
  - comparator → timer break.

### C-006: thresholds and analog scaling

Phase overcurrent window, shared by all three phases (sense gain 10 mV/A, C-005):

| Threshold | Divider | Level | Current |
|---|---|---|---|
| TH_HI | 7.5k / 10k / 7.5k from +3V3A | 2.31 V | +66 A |
| TH_LO | same divider | 0.99 V | −66 A |

Both thresholds are ratiometric with the INA241 zero (REF1 to VS, REF2 to GND, VS = +3V3A).
0.1 % resistors.

| Threshold | Divider | Level | Trip point |
|---|---|---|---|
| Bus overcurrent | 10k / 20k | 2.20 V | +55 A |
| Bus overvoltage | 2.49k / 7.5k | 2.478 V | 57.1 V |

- **Bus divider:** 2 × 49.9 kΩ (0805, 150 V each, in series: 0603 is only rated 75 V) over
  4.53 kΩ, ratio 0.04342, 75 V full scale. 1 nF on the divider gives a 4.3 µs time constant.
- **Comparator hysteresis:** none. The TLV9024 has none internally, and feedback through the
  shared wired-OR node would couple all eight channels. A trip shuts the bridge off, so the
  current only falls afterwards; there is nothing to chatter.
- **Amplifier output:** 150 Ω isolation into 2.2 nF C0G, about 480 kHz. The INA241 drives at
  most 1 nF directly (SBOSA30D p.6). No series resistors at its inputs: the datasheet gives no
  guidance, and the gain error rises quickly with input resistance.
- **Board NTC:** Murata NCU15XH103F60RC, 10 kΩ, from Murata's R-T table. The pull-up is chosen
  for sensitivity where the overtemperature trip matters (80 to 110 °C):

  | Temperature | NTC resistance | V_ADC, 10 kΩ pull-up | V_ADC, 4.7 kΩ pull-up |
  |---|---|---|---|
  | 25 °C | 10.00 kΩ | 1.65 V | 2.24 V |
  | 60 °C | 3.014 kΩ | 0.76 V | 1.29 V |
  | 80 °C | 1.669 kΩ | 0.47 V | 0.86 V |
  | 100 °C | 0.974 kΩ | 0.29 V | 0.57 V |
  | 125 °C | 0.531 kΩ | 0.17 V | 0.34 V |

  - With 10 kΩ: about 9 mV/°C between 80 and 100 °C.
  - **With 4.7 kΩ (chosen): about 15 mV/°C**, about 0.05 °C per LSB.
  - Self-heating is at most about 0.5 mW, around 0.5 °C for an 0402 NTC (dissipation constant
    about 1 mW/°C, typical; UNVERIFIED for this part). That fits SNS-8's ±3 °C.
  - The motor-winding input uses the same 4.7 kΩ pull-up for a 10 kΩ NTC. A PT1000 or KTY84
    needs a different pull-up, fitted to suit.

### C-007: gate-drive values

- **Bootstrap capacitor 0.47 µF**, X7R, 16 V or higher, from LMG1210 Eq. 7:
  - (0.5 nC + Q_rr + Q_gH + I_HB·t_on) / ΔV;
  - with I_HB = 4.5 mA max and a 10 µs on-time this needs ≥ 0.56 µF in the worst case and
    0.12 µF typical;
  - 0.47 µF matches TI's EVM.
  - It refreshes only while LO is on. The firmware keeps the duty below 100 % and waits
    ≥ 2.5 ms after enable (5τ of the internal 1 kΩ start-up path).
- **VDD capacitance:** 4.7 µF + 100 nF per driver, at least 5× C_BST (§8.2.2.1). VIN is tied
  to VDD and the LDO is bypassed (§7.3.2).
- **Bootstrap diode:** BAT46WJ, 100 V Schottky, the diode on TI's LMG1210 EVM BOM. Digi-Key has
  0 (Nov 2027); LCSC has 43,540. In-stock alternate: Diotec BAT46WS.
- **Gate resistors:** 0 Ω in 0402 footprints, as on TI's EVM.
  - A plain series resistor slows turn-off as much as turn-on. With EPC2367 C_rss ≈ 8 pF at
    50 V/ns, 2.2 Ω would let the gate rise to about 1.1 V, above the 0.8 V minimum threshold.
  - Start at 0 Ω; raise it only together with a turn-off diode, on the bench.

### D-015: STM32G474CET6 pin plan (37 of 38 I/Os)

| Function | Pin(s) | Why there |
|---|---|---|
| PWM_W/V/U (D-049; was U/V/W) | PA8, PA9, PA10 | HRTIM CHA1/CHA2/CHB1 *and* TIM1_CH1/2/3: firmware can use either timer |
| BRAKE_PWM | PA11 | HRTIM CHB2 / TIM1_CH4 |
| FAULT_N in | PB10 | HRTIM_FLT3 and TIM1_BKIN on the same pin |
| DRV_EN | PA12 | GPIO, through 3.3 kΩ to FAULT_N |
| ADC_IU / IV / IW | PA0 / PA1 / PB1 | ADC1 / ADC2 / ADC3, all fast channels, sampled at the same instant |
| ADC_IBUS / VBUS | PB12 / PA3 | ADC4_IN3 / ADC1_IN4, fast channels |
| ADC_NTC_BRD / MOT | PB0 / PB2 | slow channels are fine for temperature |
| ECAT SPI3 (D-055; was SPI1 on PA4–PA7) | PB3 SCK, PB4 MISO, PB5 MOSI, PA15 CS | SPI3 at up to 42.5 MHz (LAN9252 FASTREAD runs to 80 MHz) |
| ECAT IRQ / SYNC0 / SYNC1 / RST | PB13 / PB7 / PB6 / PB14 | SYNC0 and SYNC1 on HRTIM_EEV3 / EEV4, so the PWM can lock to EtherCAT distributed clocks in hardware |
| ENC SPI1 (D-055; was SPI3 on PB3–PB5, PA15) | PA5 SCK, PA6 MISO, PA7 MOSI, PA4 CS | SPI1 at 170/32 = 5.3 MHz (AS5047U limit 10 MHz) |
| SWD | PA13, PA14 | SWO not used: PB3 is an SPI SCK (the ECAT one since D-055) |
| UART | PB9 TX, PB11 RX | USART3 |
| LEDs | PC13, PC14, PC15 | Sink-only pins (≤ 3 mA, DS note 2); LEDs active low at ≈ 1.2 mA |
| BOOT0 | PB8 | 10 kΩ pull-down, plus a test pad |
| Spare | PA2, PB15 | Test pads (PA2 = ADC1_IN3 fast; PB15 = ADC4_IN5 / HRTIM CHD2) |

Firmware note: set PWR_CR3.UCPD1_DBDIS at boot. PWM activity on PA9/PA10 otherwise enables
5.1 kΩ dead-battery pull-downs on PB6/PB4.

### D-016: EtherCAT sheet choices not taken from a source

- **Unused GPIO pins.** The 13 LAN9252 GPIO inputs without internal pull-ups, plus the unused
  pin 25, get 10 kΩ pull-down arrays (4 × Yageo YC124). No Microchip document gives a rule
  (P4 report §1.8). **Superseded by D-054 (2026-12-11): the arrays are removed and the pins left
  open, as on Microchip's EVB-SPI.** Pins with internal strap pull-ups (15, 16, 29) and SIO2/SIO3 are left
  open.
- **SYNC pull-downs.** 10 kΩ on SYNC0 and SYNC1: both stay high-Z until the EEPROM loads.
- **EMC line caps omitted.** The checklist calls the four "<22 pF" caps per port optional (DNP
  on the Microchip EVB); left out for board area.
- **Chassis.** A CHASSIS net carries the Bob-Smith 1 nF 2 kV caps, tied to GND through a 1210
  0 Ω for EMI tuning (checklist p.25).
- **Connector pin order.** 1 TX+, 2 TX−, 3 RX+, 4 RX− on the JST GH. No common robotics standard
  exists; HP Auto-MDIX is on by default.
- **Clock.** SiTime SiT1602BI 25 MHz oscillator (±20 ppm including first-year aging) into OSCI,
  with OSCO open. No in-stock crystal rated ≥ 300 µW drive was found.
  - Margin to watch: the oscillator's V_OL is specified at 10 % of VDD. Keep +3V3 ≤ 3.5 V.

### D-017: sheet 06 as drawn (power entry, protection, supplies, temperature inputs)

Pin tables and values: `docs/part_verification/phase2/P5_power_protection.md` and the
`LM5163`, `TPS62821`, `TPS48000`, `ISC022N10NM6` pin CSVs.

**Power path, as drawn:**

| Stage | Parts | Role |
|---|---|---|
| Input pads | J601 VIN+, J602 VIN− | Plated holes for AWG14 (D-013) |
| Surge clamp | D601 SMDJ60CA | Bidirectional, at the pads, ahead of the switch (D-012) |
| Switch | Q601, Q602 ISC022N10NM6, back to back, common source SRC_PROT | Reverse polarity, inrush, short circuit; conducts both ways when on, so regen returns to the battery |
| Bus shunt | R613 1 mΩ 4-terminal (VBUS_IN → VBUS_FILT) | Kelvin S1/S2 to the bus amplifier on sheet 02 |
| Bulk and LM5163 input | C606 22 µF hybrid on VBUS_FILT | Damping (C-002) |
| Filter | L601 0.47 µH (VBUS_FILT → VBUS) | Keeps the bulk cap from taking the DC-link ripple (C-002) |

**U601 TPS48000-Q1** is connected as TI's "Smart High Side Driver for DC-DC" (SLUSEZ1B p.1 and
Fig. 7-12, not Fig. 7-7, which disagrees):
- PD goes straight to the gate node GATE_PROT; R611/R612 (0 Ω) reach each gate.
- PU goes through R609 100 kΩ; R610 10 Ω + C605 8.2 nF to GND set the inrush slew.
- BST–SRC C603 330 nF; SRC C604 22 nF (datasheet minimum); VS through R601 100 Ω + C601 100 nF.

Decisions in this sheet:
- **Short-circuit sensing on Q601's VDS**, not on the bus shunt:
  - CS+ goes to VIN_RAW, CS− to SRC_PROT, and CS_SEL to GND.
  - The shunt sits after Q602, so both CS pins would sit near 0 V while VS is at 48 V. That
    operating point is not specified (UNVERIFIED).
  - The shunt serves the bus amplifier and the firmware overload limit.
- **One ladder for EN/UVLO and OV; INP gets its own divider.** The switch closes by itself
  above 8 V, because the MCU is powered through the switch and could not be the one to close
  it. SCP_TEST is tied to GND: a run-time test would drop the MCU's own supply.
- **FLT and FLT_GD go to test pads only** (TP603, TP604), with 10 kΩ pull-ups to +3V3.
  - The MCU has no free I/O (D-015).
  - More to the point, it is powered through this switch. Any fault that opens the switch
    collapses the MCU's supply within milliseconds, so the MCU could not log it.
  - The pads serve bring-up.
- **Rail sequencing.** LM5163 PGOOD (100 kΩ to +5V) drives the TPS62821 EN, so the 3.3 V rail
  starts only after 5 V is in regulation. The TPS62821 PG (100 kΩ to +3V3) is left unrouted;
  the STM32G474 has its own brown-out reset.
- **+3V3A:** BLM18KG601SN1D bead with 4.7 µF + 100 nF. It feeds the INA241s, the comparator
  thresholds, the NTC pull-ups and the MCU VDDA/VREF+.
- **Power LED from +5V** through 1.1 kΩ. Green from 3.3 V would have only 0.54 V of headroom
  (P5 §8).
- **Temperature inputs:**
  - Board NTC RT601: 4.7 kΩ 0.1 % pull-up from +3V3A and 100 nF (C-006).
  - Motor sensor on J603 (JST GH 2-pin): the same 4.7 kΩ pull-up, then 1 kΩ in series to the
    ADC pin and 100 nF.
  - The motor input is an external cable with no ESD diode. 1 kΩ limits the clamp current
    into the MCU pin. An ESD diode footprint will be considered in Phase 4 if there is room.

### C-008: sheet 06 values

All from P5 (`P5_power_protection.md`), which cites the datasheet equation for each line.

| Item | Parts | Result |
|---|---|---|
| UVLO / OV ladder | R602 475k (≥ 100 V working) / R603 49.9k / R604 9.53k | UVLO on 10.52 / 11.06 / 11.60 V, off 9.80 / 10.25 / 10.70 V. OV opens at 65.61 / 68.98 / 71.78 V and re-closes at 60.56 / 63.93 / 66.73 V: never at a legitimate bus voltage up to 60 V |
| INP divider | R605 300k (≥ 100 V) / R606 100k | INP = VIN/4: high above 8 V (2 V threshold max); 2.63 V at the lowest UVLO |
| Inrush | R609 100k, R610 10 Ω, C605 8.2 nF 250 V | 0.51 A (0.38–0.64 A over the charge-pump spread). 60 µF charges in 5.7 ms at 48 V. Q601 takes 69 mJ at 48 V and 108 mJ at 60 V, about 3× under the 10 ms SOA line at 25 °C |
| Short circuit | R608 140k | VSCP 283 / 300 / 318 mV → trips at 75 to 237 A over the RDS(on) range. No false trip at the 50 A overload (VDS 189 mV at 125 °C) |
| Fault timer | C602 3.9 nF C0G | t_SC 49 µs (32–76 µs); auto-retry every 88.5 ms |
| Bootstrap | C603 330 nF | ≥ 264 nF needed (2 × 91 nC + 10·C1); gate drive ready after 10.3 ms typical |
| LM5163 frequency | R617 24.9k | 502 kHz; on-time 166 ns at 60 V (≥ 50 ns minimum) |
| LM5163 inductor | L602 TDK SPM7054VC-470M-D, 47 µH, 80 V, 5.2 A sat | Ripple 190 mA at 48 V; worst-case peak 0.62 A |
| LM5163 output | R618 453k / R619 143k | 5.001 V (4.92–5.08 V over VREF) |
| Ripple injection, Type 3 | R620 383k (≥ 100 V), C611 1 nF, C622 56 pF C0G | 15–24 mV at FB; about +49 mV DC offset, so 5.05 V typical |
| LM5163 enable | R615 1M / R616 165k | On at 10.6 V, off at 9.9 V; starts from a 12 V bring-up supply (SUP-3) |
| LM5163 CIN / COUT | C607, C608 2.2 µF 100 V 1210 / C610 22 µF 16 V 1210 | ≥ 0.97 µF / ≥ 2.42 µF needed |
| TPS62821 | R623 453k / R624 100k, C615 120 pF, L603 0.47 µH, C612 10 µF, C613 + C614 2 × 10 µF | 3.318 V (3.285–3.351 V, within SUP-2's ±3 %). Peak 1.80 A < 2.4 A current limit < 3.6 A inductor rating |
| Input filter | L601 Würth 7443330047 | 1.85 mΩ: 0.82 W at 21 A. Saturation 46.5 A at 10 % drop, 54.9 A at 30 % |
| TVS | D601 SMDJ60CA | VRWM 60 V; VBR 66.7–73.7 V; VC 96.8 V at 31 A (10/1000 µs) |
| Power LED | R626 1.1 kΩ from +5V | 2.0 mA; 1.8 mA if VF is 0.3 V high |

### D-018: brake chopper option (DNP)

- **Topology:**
  - U604 UCC27517A runs from +5V. Pins per TI SLUSBQ0C: 1 VDD, 2 GND, 3 IN+, 4 IN−, 5 OUT.
  - It drives Q603 EPC2367 through R630 0 Ω.
  - D603 PDS5100 freewheels across the external brake resistor: J604 BR+ = VBUS, J605 BR− =
    BRAKE_SW.
- **Brake switch changed from P5's suggestion** (a third ISC022N10NM6). That FET needs about
  10 V of gate drive, and the board has no 10 V rail. An EPC2367 is fully on at 5 V and is
  already on the BOM.
- **R631 and R632 are my additions, not from a source.** R631 is 10 kΩ BRAKE_PWM to GND; R632 is
  10 kΩ gate to source. Both are DNP with the option.
  - The chopper must stay off while the MCU is in reset or unprogrammed, and while +5V is
    absent.
  - The UCC27517A's own input bias was not re-checked (UNVERIFIED), so the pull-downs make the
    off state independent of it.
- **Threshold:** set in firmware. It must sit above the highest legitimate supply voltage and
  well below the TPS48000 OV opening (65.6 V minimum); see Q-008.
- **UVLO margin:** the UCC27517A's UVLO at a 5 V supply leaves only about 0.35 V. Noted as a
  risk below.

### D-019: what ERC taught the drafting method

The first full ERC (2026-12-06) gave **34 errors**. They had two root causes, both in the
generator, not in the circuit:
1. **Port vs net label.** Altium joins ports to ports and labels to labels by name, but never a
   port to a net label on the same sheet.
   - The generator had given each signal one port and labels for its other uses on the sheet.
   - That left TP304–TP311, R501, and the V/W LMG1210 EN pins on orphan nets: 9 "only one pin"
     errors and 1 "floating input" error.
   - Fix: a signal used more than once now has its port on a wire that also carries its label
     (port column, or label + port in line).
   - `check_wiring` now models this rule. A regression test shows the old drawing is flagged.
2. **Sheet entries.** The applier registered each sheet symbol before adding its entries.
   - The saved file looked right, but the compiler saw 0 entries.
   - It therefore treated the design as flat and joined the children's ports globally by name.
   - Connectivity happened to be right, but each top-sheet label formed an empty net with a
     child's name: 19 "Duplicate Net Names" errors (the ECAT_CS_N one the reviewer spotted).
   - Fix: register a symbol only after its entries are attached, with each entry's hotspot set.
   - Verified: 6 children and 65 entries linked. The compiled netlist is identical to the
     generator's, with no empty nets.
3. **Directions.** FAULT_N (a wired-OR, open-drain node) and ECAT_RST_N are bidirectional on
   every sheet. The LAN9252 RST# is also an open-drain output during POR (P4). The mismatch
   accounted for the other 2 errors.

### Test points (TST-1, TST-2)

Checked against the compiled netlist:

| Group | Nets → test pads |
|---|---|
| Rails | VBUS TP601, VIN_RAW TP602, +5V TP605, +3V3 TP606, +3V3A TP607, GND TP608/TP609 |
| Phase voltages | PH_U TP101, PH_V TP121, PH_W TP141 |
| Current-amp outputs (after the filter) | ADC_IU C205, ADC_IV C206, ADC_IW C207, ADC_IBUS C208 (the filter caps' pads; TP201-TP204 removed in D-050, Q-026) |
| EtherCAT SPI | ECAT_SCK TP304, ECAT_MOSI TP305, ECAT_MISO TP306, ECAT_CS_N TP307 |
| Encoder SPI | ENC_SCK TP308, ENC_MOSI TP309, ENC_MISO TP310, ENC_CS_N TP311 |
| EtherCAT IRQ / SYNC | ECAT_IRQ TP401, ECAT_SYNC0 TP402, ECAT_SYNC1 TP403 |
| Break input and protection | FAULT_N TP205, PWR_FLT_N TP603, PWR_FLT_GD TP604 |
| Other | BOOT0 TP301, UART TX/RX TP302/TP303, spare PA2/PB15 TP312/TP313 |

- 33 test pads in total.
- The EtherCAT 100 Ω pairs have no pads, by design: a pad is a stub on the line.
- **TST-2 (double-pulse test):** the inductor goes between a phase pad (J101, J121 or J141) and
  J604 (VBUS) or J602 (GND). J604 is a plated hole on every board, even with the chopper
  unfitted.

### ERC and verification results (Phase 2 final, 2026-12-06)

- **Netlist:** Altium's compiled netlist equals the generator's: 189 multi-pin nets plus 34
  single-pin no-connect nets, **0 differences**.
- **Hierarchy check:** 0 issues. Every sheet entry matches a port by name and direction.
- **ERC: 0 errors, 377 warnings**, all in three explained classes. The full report is
  `docs/erc/phase2_erc_final.json`.

| Warnings | Class | Why it is expected |
|---|---|---|
| 313 | Missing component models | No footprints are assigned yet; that is Phase 4 |
| 37 | Nets with no driving source | Nets fed only by passive parts into input pins: dead-time resistors, dividers into comparator and EN/UV/OV/INP inputs, the shunt Kelvin lines, bootstrap and switch nodes, VIN_RAW. Altium does not count a passive pin as a driver |
| 27 | Possible connection problems | STM32G474 GPIOs are typed IO and meet input or output ports, or the LAN9252/AS5047U outputs. A GPIO is genuinely bidirectional |

- **Drafting:** `check_schematic` reports 12 text overlaps per sheet, all inside Altium's
  title-block template.
  - Special strings such as `=DOC_NO_SCH_DWG` and `=SheetNumber` sit on top of each other while
    the project parameters are empty.
  - They are cleared in Phase 6, when the title-block parameters are filled.
  - Nothing else is reported.

### Risks found in Phase 2

| # | Risk | Mitigation |
|---|---|---|
| R-1 | Power-up into a shorted DC link: short-circuit protection arms only once the gate is enhanced, so Q601 runs in linear mode for about 1.4 ms with the current limited only by the source | Current-limited supply for bring-up; fuse or breaker in the supply harness (Q-010) |
| R-2 | Negative surge: the bidirectional TVS clamps at up to −96.8 V, beyond U601's −65 V abs min. A static −60 V is fine | Accept for Rev A (battery supply); revisit if a surge standard applies |
| R-3 | U601 describes no reverse-current protection. An input-side short with the FETs on would discharge the DC link backwards (UNVERIFIED) | Firmware watches the bus current; the harness fuse |
| R-4 | L601 partly saturates during the 2 s overload (46.5 A at 10 % drop) | Acceptable for a filter; the inductance falls 10–30 % for 2 s |
| R-5 | UCC27517A UVLO margin at 5 V is about 0.35 V | The option is DNP; check on the bench before fitting |
| R-6 | Overvoltage thresholds against the operating range | Q-008 |
| R-7 | Input switch loss: 2 × 0.99 W at 25 °C, about 3.3 W at 125 °C, at 21 A | In the thermal budget over the gap pad (C-003) |

### UNVERIFIED (Phase 2 additions)

- TDK SPM7054VC catalog PDF. TDK returned 403; the product-page values were used.
- DC-bias derating of every MLCC. No part-specific curve was read; each margin is stated.
- BLM18KG601SN1D impedance under DC current.
- ISC022N10NM6:
  - land pattern (not in the datasheet; Phase 4);
  - minimum RDS(on), not published, so the 237 A SCP upper bound uses the typical value.
- TPS48000:
  - behaviour with sustained reverse current;
  - behaviour with CS± at the output common mode (avoided by VDS sensing).
- UCC27517A input bias. R631 makes the off state independent of it.
- SOA, Zth and RDS(on)(T) values are read from plots.
- LM5169 drop-in compatibility was not re-checked in this pass.

### Phase 2 summary (2026-12-06)

- **Hierarchy:** 7 sheets, one top sheet and six blocks. 313 parts, of which 10 are DNP (the
  brake chopper).
- **Library:** 34 symbols, every pin taken from a verified pin table.
- **Results:** ERC 0 errors with 377 explained warnings; hierarchy clean; compiled netlist equal
  to the design netlist; TST-1 met.
- **Generator:** the schematics are reproducible from `tools/schgen`.
  - Every redraw is checked three ways: connectivity before drawing, compiled-netlist
    comparison after, then ERC.
- **Figures:** `docs/figures/p2_*.png`, captioned in `docs/portfolio/README.md`.

### Open questions for the Phase 2 review

| ID | Question | Recommendation |
|---|---|---|
| Q-008 | **Overvoltage thresholds against the operating range.** PRT-3 puts the hardware trip at 57 V ±1 V. The divider gives 57.1–57.4 V depending on +3V3A. But PWR-1 promises full function up to 58 V, and PRT-3 puts the brake at ≤ 56 V: a 58 V supply would trip the bridge and feed the chopper. What is the real maximum supply voltage? | If the supply is a 13S Li-ion pack (54.6 V full): keep the 57 V trip and restate PWR-1 as full function 24–55 V, with the firmware regen limit at 55.5 V and the brake at 56 V. If 58 V operation is needed: R214 2.49k → 2.15k moves the trip to 59.4 V; then regen limit 58.5 V and brake 59 V, all still below the TPS48000's 65.6 V OV |
| Q-009 | **SWO (CTL-3).** D-015 gave PB3 to the encoder SCK, so the TC2030 has SWD and NRST but no SWO. On the LQFP48, SPI3's only SCK pin is PB3 | Accept SWD + UART (+ RTT) for Rev A and amend CTL-3 |
| Q-010 | **Input fuse.** No fuse is on the board (68 mm; the 2 s overload draws about 42 A from the bus). OK to require a fuse or breaker in the supply harness, plus a current-limited supply for bring-up (R-1)? | Yes: harness fuse sized by the robot's supply design |
| Q-004 | (still open) Motor parameters: pole pairs, R, L, Kt, maximum speed | Needed for CTL-2 and dead-time tuning |
| Q-007 | (still open) Where to push commits: Altium 365 workspace remote, and/or a GitHub mirror for the portfolio? | Phase 2 is committed locally only, as in Phase 1 |

### Phase 2 review outcome (2026-12-06)

The reviewer **approved Phase 2 as proposed**:
- The schematics, D-017 to D-019 and C-008 stand as drawn. That includes the brake-chopper
  change to an EPC2367 with a UCC27517A, and the R631/R632 pull-downs.
- **Q-009 closed:** Rev A has SWD + NRST + UART and no SWO; CTL-3 is amended.
- **Q-010 closed:** no fuse on the board; a fuse or breaker in the supply harness and a
  current-limited supply for bring-up (new requirement PRT-8).

Still open:
- **Q-008:** the maximum supply voltage, which sets the overvoltage trip. If it changes, the fix
  is one resistor (R214), so it does not block Phase 3.
- Q-004 (motor parameters) and Q-007 (where commits are pushed).

## Phase 3: stackup and design rules (started 2026-12-06)

### How the stackup and rules are produced (method)

- **Fab evidence:** JLCPCB's own stackup, capability and impedance pages, read on 2026-12-06 and
  copied into `docs/part_verification/phase3/F1_jlcpcb_fab.md`.
- **Calculations:** `analysis/stackup_rules.py` (C-009 to C-011; run with `uv run`). It also
  draws `docs/figures/p3_stackup.png`.
- **Rules as data:** `tools/pcb/rules.py` holds every net class, differential-pair class and
  rule, with its reason. It writes `tools/pcb/apply_rules.pas`, an idempotent script that
  removes and re-adds every `GJD_` rule and edits Altium's default rules in place.
  - Rules added by script take priority 1 of their kind, so the generator adds them from least
    to most specific.
- **Board shape:** `tools/pcb/board_shape.pas` makes the layer-stack region match the round
  outline (see the board-shape lesson under the DRC coupons).
- **Proof:**
  - `tools/pcb/drc_coupon.pas` and `drc_coupon_pads.pas` place throwaway copper that the rules
    must catch or allow. The board is reloaded, the DRC runs, and the board is rolled back.
  - `tools/pcb/dump_rules.pas` with `tools/pcb/check_rules.py` confirms that the board holds
    exactly the generated rules: scopes, priority within each kind, all enabled.

### D-020: stackup, JLCPCB JLC061621-3313 (6 layers, 1.56 mm, 2 oz outer, 1 oz inner)

MEC-2 fixed the class: 6 layers, 1.6 mm, 2 oz outer. ECAT-4 puts the 100 Ω pairs on an inner
layer. This build is JLCPCB's standard one for that class (F1 §1), with these roles:

| Layer | Cu | Dielectric below | Role |
|---|---|---|---|
| L1_TOP | 70 µm | PP 3313, 0.092 mm, Dk 4.1 | All parts. Power-stage pours (VBUS, SW, GND); phase and bus paths |
| L2_GND | 30 µm | Core 0.45 mm, Dk 4.6 | Solid GND. Power-loop return 0.092 mm under L1; reference for L1 and L3 |
| L3_SIG | 30 µm | PP 2116 × 2, 0.218 mm, Dk 4.16 | Signals: 100 Ω EtherCAT stripline, SPI, analog |
| L4_GND | 30 µm | Core 0.45 mm, Dk 4.6 | Solid GND. Reference for L3 and L5 |
| L5_PWR | 30 µm | PP 3313, 0.092 mm, Dk 4.1 | VBUS and supply pours; parallel copper for phase and bus paths |
| L6_BOT | 70 µm | — | Gap-pad face: heat spreading, phase and bus paths, encoder (centre pocket only, MEC-5) |

- **Why this build:**
  - The thin L1–L2 prepreg (0.092 mm) puts the GaN power-loop return directly under the
    devices, which keeps the loop area small. That is the layout EPC recommends: the return on
    the first inner layer under the FETs. Phase 4 checks it against the EPC2367 datasheet
    layout figure.
  - L3 sits between two solid GND layers, a symmetric stripline for ECAT-4.
  - 2 oz outer copper carries the current (C-009).
- **Rejected:**
  - JLC061621-7628: L1–L2 is 0.203 mm, more than twice the loop height.
  - 0.5 oz inner builds: less copper in L5 for the parallel current paths.
  - 4 layers: no inner signal layer between two references, and less copper.
- **Impedance:**
  - JLCPCB solver: 0.1445 mm traces at 0.2032 mm spacing on L3 give 100 Ω.
  - Closed-form cross-check (C-010): 105.9 Ω, within the formula's ±10 %.
  - The fab confirms the final width on its engineering questionnaire at order time.
- **In the PcbDoc:** six signal layers named as above, with the dielectrics entered from F1.
  - L2 and L4 are signal layers carrying GND pours, not negative planes. An earlier attempt to
    insert plane layers put them below the signal layers and was rolled back.
  - The default routing-layers rule switches L2 and L4 off.

### D-021: clearances for the 60 V copper

- **Basis:** IPC-2221B Table 6-1, 51–100 V row, taken from a secondary source (UNVERIFIED: the
  standard is paywalled):

  | Column | Case | Spacing |
  |---|---|---|
  | B1 | Internal | 0.1 mm |
  | B2 | External, uncoated | 0.6 mm |
  | B4 | External, permanent polymer coating (solder mask) | 0.13 mm |
  | A6 | External component lead, uncoated | 0.5 mm |

- **Net class HV** (42 nets): every net that can sit above 30 V to GND. That covers:
  - the input chain, VBUS, the switch nodes, the phase outputs;
  - high-side gate drive and bootstrap;
  - the bus-referenced shunt sense nets.
- **Rules:**
  - `GJD_Clr_HV_a/b`: 0.25 mm from HV copper (tracks, arcs, vias, fills, regions, pours) to any
    other net, on every layer. That is about 2 × B4 on masked outer copper and 2.5 × B1 inside.
  - `GJD_Clr_ExposedPads`: 0.6 mm (B2) around the plated holes for the power wires
    (J101/J121/J141 phases, J601/J602 VIN, J604/J605 brake). These pads are large, unmasked and
    carry wire strands.
  - Pads inside one footprint keep the part's own spacing (the EPC2367, LMG1210 and every other
    part rated ≥ 100 V).
  - Default clearance 0.15 mm: the fab minimum for 2 oz copper (F1 §3).
- **Not covered yet:** an HV pad next to another component's pad of a different net falls to
  the 0.15 mm default. A6 asks 0.5 mm for that case. This is **Q-011**.

### D-022: EtherCAT isolation barrier

- **Net class ECAT_ISO** (22 nets): the cable side of the two transformers. That is the
  ECAT_IN/OUT pairs, the cable-side centre taps and common-mode nets, and the Bob-Smith nodes
  BS_A/BS_B.
- **In-plane rule:** 2.0 mm from cable-side copper to anything else, on every layer.
  - This is an engineering choice, not a cited standard (UNVERIFIED). The transformers' hipot
    rating is 1500 VAC, and the board should not be the weaker part of the barrier.
- **How the rules are written** (lowest to highest priority):
  - `GJD_Clr_ISO_a/b`: 2.0 mm from cable-side copper (tracks, arcs, vias, fills, regions,
    pours) to anything.
  - `GJD_Clr_ISO_pads`: 2.0 mm from a cable-side pad to any other pad. Added in this phase's
    review: without it, a cable-side pin next to another part's GND pad fell to the 0.15 mm
    default.
  - `GJD_Clr_ISO_part_<ref>`, one per part that straddles the barrier: T401–T404 (cable pins
    vs PHY pins), C426/C428 (Bob-Smith 1 nF 2 kV, BS vs CHASSIS), J401/J402 (signal pins vs the
    no-net anchors). Pad pairs inside that one part keep the part's own spacing. A pad of one
    barrier part next to a pad of another still needs 2 mm.
    - Altium has a "ignore pad to pad clearances within a footprint" flag (saved in the rule
      as `IGNOREPADTOPADCLEARANCEINFOOTPRINT`), but scripts cannot reach it under any name I
      tried. Per-part rules keep everything generated.
  - `GJD_Clr_ISO_within`: pairs wholly inside the class return to the default, so a 0.2 mm
    pair gap is legal.
  - There is no negated scope ("ISO to Not ISO"). See the stale-scope lesson under the DRC
    coupons.
- **Through the board (added in this phase's review):** Altium's clearance rules measure in one
  plane only. A GND pour on L2 sits just 0.092 mm under a cable-side trace on L1, and no
  clearance rule sees it. So:
  - **every layer except L1 is voided under the cable-side zone**, the area from the JST GH
    connectors to the transformers, with a 2 mm margin;
  - `GJD_Layers_ECAT_ISO` keeps cable-side nets on L1 only. The JST GH pin order (TX+, TX−,
    RX+, RX−) needs no crossings;
  - no chassis plane goes under the zone either: CHASSIS is tied to GND through R460 (0 Ω), so
    a chassis plane would be a GND plane.
  - Phase 4 adds the void cut-outs and checks them by query: no non-ECAT_ISO copper inside the
    zone on any layer.
- **Price:** the cable-side traces lose their reference plane, so their impedance is not
  controlled. Phase 4 keeps them short; the length is reported there, not assumed here.
- PHY-side pairs (ECAT_PHY) stay on L3 as 100 Ω stripline, with L1 for pin breakout only
  (`GJD_Layers_ECAT`).

### D-023: routing rules

| Rule | Value | Reason |
|---|---|---|
| Width, default | Outer 0.15 / 0.25 / 15 mm; inner 0.14 / 0.20 / 10 mm (min / preferred / max) | 2 oz minimum 0.15 mm; inner 1 oz allows 0.09 but 0.14 keeps etch margin |
| `GJD_W_Power` (POWER_HC) | 0.5 / 6.0 / 30 mm | C-009: ≥ 6 mm on L1 and L6 plus L5; pours preferred |
| `GJD_W_Supply`, `GJD_W_Gate` | 0.3 / 0.5 / 5 mm; 0.3 / 0.4 / 2 mm | Rails; short, wide gate loops |
| Vias, default | 0.25 / 0.5 mm (hole / diameter); range 0.2–0.4 / 0.45–0.8 | JLCPCB's preferred minimum hole is 0.2 mm; diameter ≥ 0.45 avoids the surcharge |
| `GJD_Via_Power` (POWER_HC, GND) | 0.3 / 0.6 mm | C-011: about 1 A each; ≥ 32 per layer change on a 28.3 A path |
| `GJD_AnnularRing` | 0.125 mm | 0.25 / 0.5 via |
| `GJD_AnnularRing_PTH` (pads with a hole) | 0.254 mm | JLCPCB: PTH ring ≥ 0.254 mm on 2 oz outer copper (F1 §3). Added in this phase's review: the via rule alone would pass a thin-ringed wire pad |
| Hole size | 0.15–6.3 mm | Fab drill range |
| Solder-mask expansion / sliver | 0.05 mm / 0.10 mm | 1:1 LDI mask; 2 oz needs ≥ 0.20 mm pad gap for a mask bridge (R-9) |
| Silk to mask | 0.15 mm | Fab legend rule |
| `GJD_Poly_Power` | Direct connect for POWER_HC | No thermal-relief spokes on the current paths |
| Polygon connect, default | Relief 0.25 / 0.25 mm, 4 spokes | Solderable small parts |
| `GJD_DP_ECAT` | L3: width 0.13 / 0.1445 / 0.16, gap 0.19 / 0.2032 / 0.22 mm; other layers 0.15 / 0.20; 3 mm uncoupled max | JLCPCB solver, ±10 % tolerance on width |
| `GJD_DP_Kelvin` | 0.15 / 0.20 / 0.30 mm width and gap, 3 mm uncoupled | Shunt Kelvin pairs: tight coupling, no impedance target |
| `GJD_Match_*` (12) | 0.5 mm within each pair | ECAT-5 |
| `GJD_Outline` | 0.5 mm copper to the edge | Fab needs 0.2 mm; margin for routing the round edge |
| Height | ≤ 12 mm; bottom ≤ 1.5 mm (`GJD_Height_Bottom`) | MEC-5 |
| Routing layers | L2 and L4 off; ECAT_PHY on L1 and L3; ECAT_ISO on L1 only | D-020, D-022 |

### C-009: copper for the high-current paths (`analysis/stackup_rules.py`)

- **Method:** the IPC-2221 conductor relation (I = k·ΔT^0.44·A^0.725), with the current
  shared by cross-section between L1 and L6 (70 µm each) and L5 (30 µm).
  - It is the older, conservative chart. IPC-2152 usually allows more, but I could not obtain
    it (UNVERIFIED that it would change the answer).
  - The 2 s overload is treated adiabatically: all I²R heat stays in the copper.
- **Results:**

  | Path width | ΔT at 28.3 A DC (PWR-4), L1/L6 | L5 | 56.6 A × 2 s adiabatic ΔT (PWR-5) |
  |---|---|---|---|
  | 4 mm | 11.9 °C | 33.8 °C | 91 K |
  | 5 mm | 8.2 °C | 23.4 °C | 58 K |
  | **6 mm** | **6.1 °C** | **17.3 °C** | **40 K** |
  | 8 mm | 3.8 °C | 10.8 °C | 23 K |

- **Decision:** phase and bus paths ≥ 6 mm on L1 and L6, plus L5 where free. Pours are
  preferred over tracks.
  - At 6 mm the path is 0.222 mΩ per 10 mm, 0.18 W per 10 mm at 28.3 A (100 °C copper).

### C-010: impedance cross-check

- Closed-form offset stripline (IPC-2141 form, edge-coupled correction) with a
  thickness-weighted εr of 4.46: Z0 ≈ 63.1 Ω, **Zdiff ≈ 105.9 Ω**.
- JLCPCB's field solver gives 100 Ω for the same geometry. The 6 % gap is inside the
  closed form's ±10 %, so the solver value stands.

### C-011: via current and count

- IPC-2221 internal relation applied to the barrel cross-section, with JLCPCB's 18 µm average
  plating:

  | Drill | Barrel | Current at 20 °C rise | Resistance through 1.56 mm |
  |---|---|---|---|
  | 0.25 mm | 0.0152 mm² | 0.88 A | 1.77 mΩ |
  | 0.30 mm | 0.0180 mm² | 1.00 A | 1.50 mΩ |
  | 0.40 mm | 0.0236 mm² | 1.22 A | 1.14 mΩ |

- **Decision:** 0.30 / 0.60 mm power vias, at least 2 per amp: ≥ 32 per layer change on a
  28.3 A path (28 would be the bare minimum).

### DRC test coupons (2026-12-06)

Rules are only as good as what they catch, so each one was tested on throwaway copper before
any part exists. Coordinates are in mm from the board centre; the board is a 34 mm radius
circle.

| Case | Copper | Must | Result after reload |
|---|---|---|---|
| 1 | L1 VBUS 1.0 mm to GND, gap 0.20 | Flag (HV 0.25) | Flagged |
| 2 | L1 GND to +3V3, gap 0.16 | Pass (default 0.15) | Pass |
| 3a / 3b | L1 GND to ECAT_IN_TX+ / TX−, gaps 1.50 / 1.85 | Flag (ISO 2.0) | Both flagged |
| 3c | ECAT_IN_TX+ to ECAT_IN_TX−, gap 0.20 | Pass (ISO_within) | Pass |
| 4 | VBUS track 1.0 mm wide | Pass (POWER_HC min 0.5) | Pass |
| 5 | L1 GND 0.24 mm from the top edge | Flag (outline 0.5) | Flagged, the only outline hit |
| 6 | VBUS track 0.3 mm wide | Flag (POWER_HC min 0.5) | Flagged |
| 7 | L3 VBUS to GND, gap 0.20 | Flag (HV on inner layers) | Flagged |
| 8 | L1 GND 0.54 mm from the bottom edge | Pass | Pass |
| R1 | TH pad 1.4 / 1.0 mm, ring 0.20 | Flag (PTH 0.254) | Flagged |
| R2 | TH pad 1.6 / 1.0 mm, ring 0.30 | Pass | Pass |
| R3 | SMD pad 0.25 × 0.8 mm | Ignored by the PTH rule | Ignored |
| R4 | Via 0.25 / 0.5 mm, ring 0.125 | Pass | Pass |
| P1–P2 | L1 pads ECAT_IN_TX+ to GND, gap 1.0 | Flag (ISO pads 2.0) | Flagged |
| P2–P3 | GND to ECAT_IN_TX− pad, gap 1.24 (diagonal) | Flag (ISO pads 2.0) | Flagged |
| P1–P3 | ECAT_IN_TX+ to TX− pads, gap 0.3 | Pass (ISO_within) | Pass |
| P1–P4 | ECAT_IN_TX+ to GND pads, gap 2.4 | Pass | Pass |

- **Reports:** `docs/drc/phase3_coupon_run.drc`, `phase3_ring_coupon_run.drc` and
  `phase3_pad_coupon_run.drc`. The other entries in those reports are the coupons' own
  unrouted-net and net-antenna hits.
- **Not tested yet:** the `GJD_Clr_ISO_part_*` exemptions match by component, so they are
  tested in Phase 4 once the footprints are on the board.
- **The board was rolled back after each coupon.** It holds no copper.

What the coupons taught:

1. **Board shape.** The DRC's outline rule measures against the layer-stack region (Kind 3 on
   the Multi Layer), not against the drawn BoardOutline. The new PcbDoc kept the template's
   rectangle there, and the first coupon run flagged the whole upper half of the board.
   `board_shape.pas` sets the region to a 720-point circle of the 34 mm outline (chord error
   0.3 µm). Reopened and re-checked: 720 points.
2. **Stale scope data.** Nets and objects created by script are judged on stale scope data
   until the board is reloaded.
   - Before a reload, a query with a negated class test matched ECAT tracks inside the class,
     and the batch DRC flagged case 3c at 2 mm.
   - After closing and reopening the PcbDoc, every query and the DRC were right.
   - In this phase I first blamed the bracketing of `Not` and rewrote the rule. Reloading
     disproved that: both bracket forms are correct after a reload. The earlier "re-run the
     DRC" habit only worked when a reload happened in between.
   - **Rule from now on:** save and reload the board before any DRC that counts. The
     priority-based ISO rules were kept anyway, because they need no negation.
3. **Rule-object details:**
   - `SetClearance` for each object kind on the outline rule; its generic Gap stays 0.
   - Differential-pair widths and gaps must be set on every layer, or the unset layers keep
     Altium's 15 mil.

### Risks found in Phase 3

| # | Risk | Mitigation |
|---|---|---|
| R-8 | Through-board breach of the EtherCAT barrier: the in-plane rule cannot see planes under the cable side | D-022: void every layer but L1 in the zone; Phase 4 query check |
| R-9 | 2 oz outer copper with fine pitch: 0.15 mm minimum space, and a mask bridge needs ≥ 0.20 mm between pads | Phase 4: measure the pad gaps of every fine-pitch land pattern (EPC2367, LMG1210, LAN9252, STM32G474 LQFP48, AS5047U) before placing |
| R-10 | HV pad-to-pad spacing between different components is below IPC A6 | Q-011 |
| R-11 | Copper sizing rests on IPC-2221, not IPC-2152 | Conservative direction; the locked-rotor heat run (PWR-4) is the real check |

### UNVERIFIED (Phase 3 additions)

- The IPC-2221B Table 6-1 values come from a secondary source.
- The 2.0 mm EtherCAT barrier is an engineering choice; no standard is cited.
- IPC-2152 was not available. C-009 uses IPC-2221 and errs high.
- PCBWay was not evaluated (MFG-1 allows either fab).
- The final impedance width is confirmed on the fab's engineering questionnaire.
- The EPC power-loop layout guidance is cited from memory of EPC's recommendation. Phase 4
  checks it against the EPC2367 datasheet before placing the stage.

### Phase 3 summary (2026-12-06)

- **Stackup:** JLCPCB JLC061621-3313, built in the PcbDoc with six named layers and the fab's
  dielectrics.
- **Board:** a 68 mm circle, with the DRC's board region matching the outline.
- **Rules:** 6 net classes, 2 differential-pair classes, 11 default-rule edits and 40 `GJD_`
  rules, all generated from `tools/pcb/rules.py`.
  - `check_rules.py`: 40 generated, 40 on the board, 0 differences.
- **Coupons:** 17 cases. Every rule fired where it must and stayed quiet where it must.
- **Changed during review:**
  - the EtherCAT barrier now covers the third dimension (voided layers; cable side on L1);
  - the barrier now covers pads (ISO pad rule, with per-part exemptions);
  - a PTH annular-ring rule was added;
  - the ISO rules use priority instead of negation.
- **Figures:** `docs/figures/p3_*.png`, captioned in `docs/portfolio/README.md`.

### Open questions for the Phase 3 review

| ID | Question | Recommendation |
|---|---|---|
| Q-011 | **HV pad to another component's pad.** IPC-2221B A6 (51–100 V, uncoated leads) gives 0.5 mm. The rules give such pads only 0.15 mm, and HV copper 0.25 mm. Options: (a) add a 0.5 mm rule between HV pads and pads of other components (pads inside one footprint keep the part's pitch); (b) keep 0.25 / 0.15 and rely on 60 V max and a clean ENIG board; (c) conformally coat the assembly, after which A7 (0.13 mm) applies to the existing rules | (a), with the power-loop decoupling caps next to each EPC2367 as the only named exception. Their spacing is set by the GaN layout guidance to keep the loop small. Built like the barrier's pad rule: one 0.5 mm HV-pad rule plus same-part exemptions for every HV part. Decided before placement in Phase 4 |
| Q-012 | **Board-level isolation claim.** D-022 builds the board to keep the transformers' 1500 VAC barrier intact (2 mm in-plane, voided layers). Should Rev A claim it, i.e. hipot the cable side on the bench? Or is the barrier only for ground-loop robustness inside the robot? | Build it as designed (it costs little area); decide the hipot test in the Phase 6 bring-up plan |
| Q-008 | (still open) Maximum supply voltage, which sets the OV trip (R214) | Does not block Phase 4 |
| Q-004 | (still open) Motor parameters | Needed for CTL-2 and dead-time tuning |
| Q-007 | (still open) Where to push commits. **New fact:** at 19:25 on 2026-12-06, Altium 365's version control auto-committed the Phase 2 review edits (3ab2c21, "(auto)", plus an empty 468f5e9) under the A365 identity and pushed them to the Altium 365 remote. It was most likely triggered by the project save that registered the new PcbDoc; no `git push` was run. Phases 1–2 are therefore on the workspace. Phase 3 is local only, but a later project save in Altium may push it the same way | Decide whether the Altium 365 workspace may receive every phase (it is private to the workspace); if not, I avoid project saves that sync, and you choose the remote |

### Phase 3 review outcome (2026-12-06)

The reviewer **approved Phase 3 as proposed**:
- The stackup (D-020), clearances (D-021), EtherCAT barrier (D-022), routing rules (D-023) and
  C-009 to C-011 stand.
- **Q-011 closed as recommended:** option (a). A 0.5 mm rule goes between HV pads and pads of
  other components, with same-part exemptions for every HV part. The power-loop decoupling
  caps next to each EPC2367 are the only named exception. It is built and tested in Phase 4,
  before placement.
- **Q-012 closed as recommended:** build the barrier as designed. Whether to hipot the cable
  side is decided in the Phase 6 bring-up plan.

Still open:
- **Q-007:** where commits go, now including the Altium 365 auto-push.
- **Q-008:** the maximum supply voltage (one resistor, R214).
- **Q-004:** motor parameters.
- **Q-007 closed (2026-12-06, at the start of Phase 4):** the Altium 365 workspace receives every
  phase. Project saves in Altium may sync on their own, and the local Phase 3 commits were pushed
  so the workspace matches. A GitHub mirror was not requested.

## Phase 4: footprints and placement (started 2026-12-06)

### How the footprints are produced (method)

- **Land patterns are data.** Six research passes read the manufacturers' own documents. Each
  wrote one file in `docs/part_verification/phase4/`, a JSON list of land patterns plus a report:

  | File | Parts |
  |---|---|
  | `A_power_stage` | EPC2367, LMG1210, BAT46WJ, WSK1216, PDS5100 |
  | `B_analog_supply_ics` | INA241, TLV9024, TPS48000, LM5163, TPS62821, UCC27517A |
  | `C_digital_timing` | STM32G474, LAN9252, 24LC32A, AS5047U, SiT1602, NX2016SA |
  | `D_magnetics_connectors` | SM453229, SRF2012A, JST GH, TC2030, 14 AWG wire pad |
  | `E_power_input` | ISC022N10NM6, SMDJ60CA, WCAP-HSG5, WE-HCC, SPM7054VC, DFE201610E |
  | `F_chip_passives` | R, C, LED, ferrite bead, NTC, array |

  Each record gives the document, revision, page and figure, the pad table (top view, mm, pad
  names = the symbol's pin numbers), body size and height, pin 1, and every UNVERIFIED item.
  The rendered drawing pages are kept with the working files.
- **I checked the critical part myself:** the EPC2367 pads against EPC's copper drawing (p.9:
  0.992 x 1.28 gate pad, 0.180 mm to the Kelvin source pad, 0.208 mm column gaps) and the pin
  map against the transparent view (p.8: 1 G, 2 S Kelvin, 3 D, 4 S, 5 D).
- **`tools/pcb/footprints.py`** turns the records into `GaN_Joint_Drive.PcbLib`: 45 footprints,
  rebuilt from scratch each time (`clear_footprints.pas`, then `create_footprints_batch`, then
  `set_heights.pas`). It adds the same things to every footprint:
  - silkscreen: the body outline, clipped 0.3 mm from all copper (keeps the 0.15 mm
    silk-to-mask rule);
  - a pin-1 dot on polarised parts;
  - the body outline on Mechanical 13 and the courtyard (pads and body + 0.25 mm) on
    Mechanical 15;
  - the maximum height, for the height rules;
  - manufacturer stencil apertures as paste regions;
  - solder-mask-defined openings where the maker asks for them (EPC2367, Infineon TSON-8,
    LM5163 exposed pad), built as copper pads with no opening plus explicit openings.
- **`tools/pcb/footprint_map.py`** maps every part: by part number for the named parts, and by
  symbol and size code for the generic passives. It checks that each symbol pin has a pad and
  each pad a pin, then writes `assign_footprints.pas`. Result: 313 parts on 43 footprints,
  0 mismatches.

### D-024: footprint decisions not taken from a datasheet

| Footprint | Decision | Basis |
|---|---|---|
| `WIRE_PAD_14AWG_PTH_H2.30_D4.00` | 2.30 mm hole, 4.00 mm pad (0.85 mm ring) | Alpha Wire 3079: 14 AWG conductor 1.88 mm; MIL-STD-275E hole and land rules. MEC-4's "about 2.2 mm" could finish at 2.12 mm with the fab's -0.08 mm tolerance, under the lead + 0.25 mm minimum, so 2.30 mm. DERIVED (UNVERIFIED source) |
| `AMS_TSSOP-14...IPC7351B` | IPC-7351B nominal pattern | ams gives no land pattern. DERIVED (UNVERIFIED source) |
| `TP_SMD_1R0` | 1.0 mm round SMD pad | TST-1 probe target |
| `MH_M2R5_NPTH` | 2.7 mm non-plated hole, 6 mm copper keep-out on all layers | M2.5 medium clearance; the size study's 6 mm keep-out (A-007). The housing bolt pattern is not specified (Q-013) |
| `C1206_2KV_SLOT` (C426, C428) | Murata 1206 pattern plus a 1.0 x 2.2 mm non-plated slot under the body | KEMET's high-voltage MLCC guidance asks for a 1 mm slit under 1206 and larger parts rated >= 1500 V. This keeps the D-022 barrier intact across the Bob-Smith caps |
| LAN9252 exposed pad | 3 x 3 paste windows of 1.5 mm at 2.0 mm pitch (54 %) | Microchip gives no stencil for the 6.1 mm pad. Full paste would float the part |
| `TAGCONNECT_TC2030...` | No paste; keep-out between the contacts | Tag-Connect notes |
| `MURATA_DFE201610E_2016` | Top-copper cutout between the pads | Murata: no copper under the coil |
| C1210 | One pattern between Samsung's and TDK's recommendations | Their ranges do not overlap. The midpoint is within 0.14 mm of each, and both terminations land |
| `RA0804_YC124` | Pads numbered as the symbol (1-8, 2-7, 3-6, 4-5) | Yageo numbers pin 1 opposite pin 5. All four resistors are equal, so the wiring is correct either way |

### Netlist import (2026-12-06)

- **How the update runs:** the ECO is executed in Altium by hand (Design > Import Changes);
  no script can press Execute Changes.
- **Before the import:** the preview showed the update would also delete the six rule net
  classes, because they exist only on the PCB. The comparator now ignores "Extra Net Classes"
  and "Extra Differential Pair Classes", so no later update removes them.
- **Result:** 313 components, 189 nets.
- **Found at the import:** 26 nets joined only by drawn wires had no net label, so Altium
  named them `NetQ101_1` and so on.
  - The rule classes list nets by name (GH_x, GL_x, SW5, BRAKE_SW, VBUS_IN, ...). So the HV
    and GATE rules silently missed 16 of their nets, including the high-side gate nets and
    the buck and brake switch nodes.
  - **The fix:**
    - The generator now labels every wire-only net (`core.Sheet.name_wired_nets`).
    - `wired_labels.py` added the 26 labels to the sheets without a redraw, which would have
      changed every component id.
    - The board's nets were renamed to match.
  - **The check:** every class member now exists on the board (HV 42/42, GATE 23/23,
    POWER_HC 12/12, SUPPLY 10/10, ECAT_ISO 22/22, ECAT_PHY 8/8), and the update preview
    shows no differences.

### D-026: board diameter 74 mm (supersedes D-007's 68 mm)

- **Why it changed:** with the real footprints, the parts' courtyards total 2,752 mm². The
  usable area of a 68 mm disc (inside the 0.5 mm edge rule, outside three mounting-hole
  keep-outs) is about 3,420 mm², so that is 80 % fill before any routing space.
  - The Phase 1 study (C-004) estimated 2,938 mm² *including* its routing allowance. Its
    per-part areas were too small: for example the bulk capacitor's courtyard is 13.6 x 11 mm,
    the input inductor's 12 x 11 mm, and the LQFP48 and QFN64 are about 10 x 10 mm each.
- **Options weighed:**

  | Diameter | Usable area | Courtyard fill |
  |---|---|---|
  | 68 mm | 3,420 mm² | 80 % |
  | 72 mm | 3,852 mm² | 71 % |
  | 74 mm | 4,077 mm² | 67 % |
  | 76 mm | 4,309 mm² | 64 % |

  - The two-sided 68 mm concept (needs a ~32 mm housing pocket) was also offered.
  - My target was about 65-70 % fill on 6 layers with via-in-pad, leaving room for the power
    copper (C-009) and the D-022 barrier voids. That target is engineering judgement, not a
    cited figure.
- **Decision (reviewer, 2026-12-06):** 74 mm.
  - MEC-1 is updated.
  - `tools/pcb/board_shape.pas` now sets the outline and the DRC board region from one radius
    (37 mm). The outline method from Phase 3 is recovered into the script.
  - 74 mm still fits behind an 80-100 mm outrunner.

### D-025: high-voltage pad spacing by voltage domain (Q-011 option (a), as built)

- **Basis:** IPC-2221B A6 (51-100 V, uncoated component leads) asks 0.5 mm. The table is
  UNVERIFIED (secondary source, D-021).
- **Refinement of the approved option (a):** a flat "0.5 mm from any HV pad to any other pad"
  would also force 0.5 mm between pads that differ by only a few volts. Examples: the
  bootstrap cap on HB/HS, the gate resistor beside the driver's HO pin, a shunt's Kelvin pads.
  Clearance depends on the voltage between two nets, so the HV nets are grouped into voltage
  domains, each within about 15 V internally:

  | Domain | Nets |
  |---|---|
  | IN | VIN_RAW, VS_TPS |
  | PROT | SRC_PROT and the protection gate drive (G_Q601, G_Q602, GATE_PROT, PU_TPS, BST_TPS, RC_G) |
  | BUS | VBUS_IN, VBUS_FILT, VBUS, bus-shunt sense |
  | U, V, W | SW, PH, HB, HO, GH and the shunt sense nets of that phase |
  | BUCK | SW5, BST5 |
  | none | BRAKE_SW (0-60 V), VBUS_MID (half bus), BST_x (a ~5 V node next to a 60 V diode) |

  Every pair of different domains can see the full 60 V: VBUS against a switch node with its
  low side on, or SRC_PROT pulled below ground by a reverse-polarity input.
- **Rules,** lowest priority first (all generated in `tools/pcb/rules.py`):

  | Rule | Gap | What it covers |
  |---|---|---|
  | `GJD_Clr_HV_a/b` (Phase 3) | 0.25 mm | HV copper (tracks, pours) to anything |
  | `GJD_Clr_HV_pads` | **0.5 mm** | An HV pad to any pad of another net |
  | `GJD_Clr_HVD_<domain>` | 0.15 mm | Both nets in the same domain |
  | `GJD_Clr_HV_hotloop_<phase>` | 0.25 mm | Among each phase's two EPC2367 and its 8 bus caps: the approved exception, so the GaN power loop stays as small as EPC's layout asks |
  | `GJD_Clr_HV_part_<ref>` | 0.15 mm | Pads inside one HV part whose own pads of different domains are under 0.5 mm apart |
  | `GJD_Clr_ExposedPads` (Phase 3) | 0.6 mm | The wire pads, on top of everything |

- **The same-part list is computed, not hand-written.** For each part with an HV pin, the
  generator measures the edge-to-edge gap between its own pads of different domains, using
  the land-pattern records and the schematic nets. Result, 16 parts:

  | Parts | Own gap |
  |---|---|
  | 7 x EPC2367 | 0.208 mm |
  | 3 x LMG1210 | 0.225 mm |
  | 4 x INA241 | 0.20 mm |
  | TPS48000 | 0.20 mm |
  | LM5163 | 0.45 mm |

  The Infineon FETs are not on the list: drain to source is 1.1 mm and gate to source
  0.73 mm.
  - **A bug found on the way:** the generator first gave nets only to the one named pin of
    each stack, which made the Infineon FETs look shorted (0.0 mm between "different" nets).
    Stacked pins now take the net of the pin they sit on (`part_pin_nets`).
- **Check:** `check_rules.py` compares every generated rule with the board. The final count
  (70 rules, including three keep-out rules from D-028) and the placement checks are in
  "Placement checks" below.

### D-027: placement (74 mm board, top view, origin at the centre)

**Method:** `tools/pcb/placement.py`.
- 91 parts that set the layout are placed by hand, from the datasheet guidance below; the
  other 222 are placed by the script.
- 310 parts are on top. The encoder U501 and its two supply caps are on the bottom, inside
  the motor-side pocket.
- Every other part is auto-placed at the nearest free spot to its anchor: the pad of the
  placed part it shares the most specific net with.
  - A net counts 1/sqrt(its pin count), so a decoupling cap anchors to its own VDD pin, not
    to a board-wide rail.
  - ICs on the same sheet get a bonus.
  - Timing and gate-loop parts are placed first: crystal, oscillator, bootstrap parts, gate
    resistors.
- Every run checks courtyard overlaps (0.02 mm minimum gap; hand-placed parts may touch),
  the board edge (courtyard corners within r = 36.4 mm), the mounting-hole keep-outs (3 mm),
  the motor-side pocket (r = 5.5 mm), the mating-plug space in front of each EtherCAT
  connector, and the EtherCAT zones.
- The courtyard is the footprint's own (D-028).
- The result is applied with `apply_placement.pas`.

**Floorplan:**

| Region | What is there |
|---|---|
| Lower half | The three half bridges (U, V, W) side by side |
| Left | The input chain |
| Centre | The input inductor |
| Top | EtherCAT |
| Right | MCU and the 48 V to 5 V buck (D-029) |
| Under the MCU | The 5 V to 3.3 V buck (D-029) |
| Upper right | Tag-Connect SWD pads |
| Motor side | Only the encoder and its two supply caps, in the 11 mm pocket (MEC-3, MEC-5) |

**Power stage (EPC2367 datasheet, Fig. 13, "inner vertical layout"):**
- One row of 18 DC-link 1210 caps runs across the board at y = -8.5 mm, 3.32 mm pitch
  (courtyard to courtyard), VBUS pad down. Each phase owns six of them.
- Under each phase's six caps, its two HF loop caps (0603) sit directly above the high-side
  FET.
- The high-side FET sits above the low-side FET, both in their native orientation, so the
  drain stripes face the caps and the sources face down. The loop closes on L2 (GND), 0.092 mm
  below.
- The LMG1210 is on the left (rotated 90 degrees, outputs facing the FETs), so the gate loops
  run horizontally, perpendicular to the power loop. The gate return uses pad 2, the Kelvin
  source.
- The switch node leaves to the right into the inline shunt (WSK1216, force pads in line).
  The phase wire pad sits right of and below the shunt, so the phase copper runs straight
  down from F2.
- The INA241 sits under the shunt's sense pads.

**Input chain:**
- The 48 V pads are at the left rim, with the TVS across them.
- The back-to-back FETs Q601/Q602 face each other, source to source. The TPS48000 is above
  them.
- Then the bus shunt R613 with its INA241, and the 22 uF hybrid bulk cap C606.
- The filter inductor L601 sits in the centre: VBUS drops straight onto the DC-link row
  below it, the shortest path for 21 A.

**EtherCAT (D-022):**
- Both JST GH connectors are at the top rim, facing out, one each side of the top mounting
  hole.
- Below each connector, in order: the two common-mode chokes, then the two transformers
  (cable side up, 6.8 mm apart, so a PHY pin of one stays at least 2 mm from a cable pin of
  the other), then the LAN9252.
- The Bob-Smith 2 kV caps straddle each zone edge: BS pad in the zone, CHASSIS pad in the
  middle column, where R460 (CHASSIS to GND) also sits.
- The zones are x 2.6 to 17.6 mm, y 19.8 to 36.5 mm, and the mirror image. Every ordinary
  part is kept out of them.
  - A part with only cable-side nets must sit at least 1.75 mm inside a zone: 2 mm pad gap
    less the 0.25 mm courtyard.
- The zone's lower edge is 2 mm below the transformers' cable-side pads. The PHY-side pads
  (y 19.9 to 20.8 mm) therefore lie inside the zone and over the inner-layer voids.
  - Their pairs run on L1 without an L2 reference for at most 0.9 mm before they leave the
    zone.
  - This follows from the transformer's 2 mm pin spacing across its barrier and is
    accepted.
- The Bob-Smith parts are placed by hand:
  - C426/C428 at x = +-2.4 mm, each with its slot on the zone edge.
  - R460 (CHASSIS to GND) at (0, 23.2) in the middle column.
  - The 75 ohm resistors (R424/R425, R444/R445) between the two common-mode chokes of each
    port.
- In front of each connector, 3 mm of mating-plug space is kept free of parts.
- L2 to L6 carry keep-out regions over both zones (`board_features.pas`).
  - Each is notched around the Bob-Smith cap's non-plated slot, so the slot is not inside a
    keep-out.

**Other board features (`board_features.pas`, run again after any placement change):**
- 16 differential pairs: the 12 EtherCAT pairs and the 4 Kelvin sense pairs, so the pair
  rules have objects.
- A top-layer keep-out between L603's pads: Murata asks for no copper under the coil. It is
  taken from the placed pads, 0.17 mm from each pad.
  - It is a board object because a cutout inside the footprint is checked as netless copper
    touching both pads.

**Mounting holes (Q-013):**
- MH1 to MH3 are 2.7 mm non-plated holes, 120 degrees apart at r = 34 mm, with 6 mm copper
  keep-outs.
- They are free pads, not components, so an Update PCB cannot delete them.
- The housing's real bolt pattern is not specified; this one is my proposal.

### D-028: courtyards hold every primitive; component clearance 0 (found at the final check, 2026-12-07)

- **What the final check found:** my placement script kept courtyards apart, but Altium's own
  component-clearance test did not agree.
  - I ran the rule's own test (`Rule.ActualCheck`) on every pair of parts within 1 mm of each
    other: 888 pairs, 594 flagged.
  - Without 3D bodies, Altium measures each part as the box of all of its primitives (pads,
    silkscreen, mechanical lines), with the default 10 mil gap.
- **Two real causes:**
  1. **Courtyard line width.** The 0.05 mm courtyard line was centred on the boundary. Two
     courtyards placed 0.02 mm apart therefore overlapped by 0.03 mm of line.
  2. **Pin-1 dots outside the courtyard.** `pin1_dot` puts the dot beyond the pads, and it
     sat 0.3-0.4 mm outside the courtyard. A neighbour could be placed on the dot. U401's dot
     lay in Y401's courtyard, a few tenths of a millimetre from Y401's pad.
- **Fixes (`tools/pcb/footprints.py`, `courtyard_box`):**
  - The courtyard is pads and body plus 0.25 mm, **grown to hold the pin-1 dot (plus
    0.05 mm) and every region of the footprint**. It is the one courtyard definition, used
    by both the footprint generator and the placement script.
  - The courtyard line is drawn **inside** the boundary, so its outer edge is the courtyard.
  - Single-pad footprints (the wire pads) get no dot.
  - JST GH headers: the dot sits beside pin 1, between it and the mounting tab, inside the
    courtyard. Otherwise the courtyard would grow 0.4 mm in front of the connector, where the
    Bob-Smith resistors are.
  - Tag-Connect: the dot sits inside the plug's clearance area, just beyond pad 1.
  - Result: 23 of the 45 courtyards grow by 0.3-0.4 mm on their pin-1 side.
- **Rule:** the default `ComponentClearance` rule is now 0 mm horizontal (vertical stays
  10 mil). The courtyard already includes IPC-7351B's nominal 0.25 mm excess and now
  encloses every primitive, so courtyards may touch but not overlap. Generated from
  `DEFAULT_EDITS` in `rules.py`.
- **Re-placement:**
  - Thirteen hand placements had to move, by 0.03 to 0.75 mm:

    | Part | Move | Clears |
    |---|---|---|
    | Q602 | +0.62 mm x | Q601 (sources still face each other) |
    | L601 | +0.12 mm x | C606 |
    | U603 | -0.345 mm x | U602 (then laid out again, D-029) |
    | D603 | -0.745 mm x | U202 |
    | Q603 | +0.345 mm x, -0.37 mm y | U121, J101 |
    | L401-L404 | 0.03 mm outward | R424/R425/R444/R445 |
    | R424/R425, R444/R445 | 0.1 / 0.3 mm in x | centred between the chokes, 0.03 mm each side |

  - Every auto-placed part was placed again.
- **Keep-outs that overlap by design:** Altium's online DRC also showed 16 clearance hits
  between keep-outs and things they are meant to contain. Each got a narrow rule with no gap:
  - `GJD_Clr_KeepoutOverlap`: keep-out to keep-out. The top mounting hole's all-layer ring
    reaches 0.4 mm into both EtherCAT inner-layer voids.
  - `GJD_Clr_J301_self`: the Tag-Connect's no-track rectangle touches its own contacts.
  - `GJD_Clr_MH_self`: each mounting hole sits inside its own ring. The scope is pads with a
    hole over 2.6 mm, which matches only the three mounting holes; Altium's query language
    needs `AsMM(HoleSize) > 2.6`, not `2.6mm`.
- **Updating the board:** the board's footprints were updated from the rebuilt library
  (PcbLib: Tools > Update PCB With All Footprints, run by the reviewer). The L603 keep-out
  (`board_features.pas`) is now taken from L603's placed pads, so it follows the part.
- **A second finding on the way: Altium's flip to the bottom mirrors about the x axis.**
  - `placement.py` assumed an x-mirror. On the board, U501's pad 1 (footprint
    (-1.95, -2.89)) sits at (-1.95, +2.89).
  - Effect: C502, the encoder's 1 uF supply cap, was anchored to the wrong side of
    U501, about 7 mm from the +3V3 pins (11, 12) instead of next to them. Its courtyard also
    met U501's pin-1 dot. This was the only component-clearance hit left after the fixes
    above.
  - Fix: the transform is now (x, y) -> (x, -y), measured at rotation 0, and bottom-side
    parts are kept at rotation 0. C502 was placed again.

### D-029: every decoupling cap is placed at its own pin (found at the final check, 2026-12-07)

- **What was wrong:** a new check (`tools/pcb/check_decoupling.py`) measures each decoupling
  cap's pad to the pin it serves. On the placement that had passed every clearance check:
  - the median cap was 9.3 mm from its pin, 57 of 68 were more than 3 mm away, and the worst
    was 63.6 mm;
  - among them: the LM5163's input caps (C607/C608, "CIN") were 31-39 mm from its VIN pin;
  - the TPS62821's input cap (C612) was 11 mm away;
  - the LAN9252's supply caps were 3.5-11.5 mm away.
- **Three causes in `placement.py`:**
  1. **The anchor score counted pins, not nets.** The 64-pin LAN9252, with six +3V3 pins,
     outbid the 14-pin encoder for the encoder's own cap.
  2. **Placement order.** Large parts were placed before the small caps and took the space
     next to the IC pins.
  3. **One anchor pin per net.** Every cap on a rail spiralled around the same pin.
- **Fix: each cap gets a home pin** (`homes()`), read from its schematic description, in this
  order:
  1. a pin number ("VDD pin 24", "p56");
  2. a pin name ("VDDA", "VREF+", "RST#", "VS");
  3. CIN means the converter's VIN pin; COUT means its inductor's output pad;
  4. bead output means the bead; centre tap means the RX transformer; HSE load means the
     crystal;
  5. otherwise, the IC on the same sheet with the nearest designator number (so C122 goes to
     U121, not U101).
  - A cap with no pin named in its description takes a free supply pin of its IC.
  - Five homes are explicit, each with its reason in the code: the oscillator cap, the
    EEPROM cap, the brake-driver caps, the LAN9252 feed bulk cap and one cap per comparator.
  - ADC anti-alias caps are left to the generic anchor.
- **New order:** hand-placed parts, then the priority list (crystals, bootstrap and gate
  parts), then the remaining ICs, oscillators and inductors, then every homed cap
  (converter CIN/COUT first, then smallest first), then everything else.
- **The two buck converters were laid out by hand.** The check also showed that their
  first placement was only positions, not loops.

  | Loop (centre to centre) | Before | After |
  |---|---|---|
  | LM5163 SW pin to L602's SW pad | 10.6 mm | 2.6 mm |
  | LM5163 VIN pin to the first input cap's VIN pad | 6.1 mm | 2.3 mm |
  | TPS62821 VIN pin to its input cap | 11 mm | 2.1 mm |
  | TPS62821 SW pin to L603 | 7.6 mm | 1.8 mm |

  - **LM5163** (TI's layout guidance: input cap at VIN/GND, short SW node, BST cap at the
    pins):
    - rotated 180 degrees, so VIN and GND face the rim, where both 2.2 uF input caps sit;
      the first one's GND return runs under it on L2;
    - the SW pin faces down, into the 47 uH inductor;
    - the BST cap sits between the BST and SW pins;
    - the 22 uF output cap sits at the inductor's +5V pad.
  - **TPS62821:** under the MCU it feeds, with the input cap at VIN/GND, the inductor at SW
    and both output caps at the inductor.
  - **Tag-Connect (SWD pads):** moved to the upper right, outside zone A, to make room. SWD
    is slow, so the longer traces do not matter.
- **Result** (`check_decoupling.py` on the final placement, 62 caps that have a home pin; the
  six converter caps are placed by hand and measured above):
  - median 2.76 mm (was 9.3 mm), maximum 8.2 mm (was 63.6 mm);
  - 28 caps are still more than 3 mm from their pin. Most are around the LAN9252, whose
    north side faces the EtherCAT magnetics, and the MCU:

    | Cap | Pin | Distance |
    |---|---|---|
    | C420 | LAN9252 VDD33BIAS (58) | 8.2 mm |
    | C416, C417 | LAN9252 VDD12TX (56, 59) | 6.4, 7.0 mm |
    | C310 | MCU NRST | 6.4 mm |
    | C305 | MCU VBAT | 6.3 mm |
    | C308, C309 | MCU VREF+ | 5.1, 5.7 mm |
    | C418, C419 | LAN9252 VDD33TXRX1/2 | 4.8, 5.3 mm |
    | 21 others | | 3.0-4.7 mm |

  - Finishing these by hand belongs with the routing, where each cap's vias set its loop
    anyway (Q-015).

### Placement checks (final, 2026-12-07)

All checks run on the saved board after a reload. Before a reload Altium judges objects made
by script on stale data (Phase 3 finding).

| Check | Tool | Result |
|---|---|---|
| Courtyards apart, inside the board, clear of the holes, pocket, plug space and EtherCAT zones | `placement.py` (every run) | 313 placed, 0 problems |
| Component clearance, Altium's own rule test on every pair of parts within 1 mm | `Rule.ActualCheck`, script | 835 pairs, 0 violations |
| Height rules (12 mm top; 1.5 mm under the motor) | `Rule.ActualCheck`, script | 313 parts, 0 violations |
| Copper clearance, short circuit, hole to hole, width, hole size (all GJD rules and the defaults) on every pad, in four boxes covering the board | `check_objects_drc` | 1,010 objects (all 985 pads), 22,225 pairs, 0 violations |
| Keep-outs against each other and every hole pad (15 keep-outs) | `Rule.ActualCheck`, script | 360 pairs, 0 violations |
| Rules on the board against the generator | `check_rules.py` | 70 generated, 70 on the board, 0 differences |
| Schematic against board | `preview_eco` | No differences (it does not compare differential pairs) |
| Decoupling: each cap's pad to its home pin (D-029) | `check_decoupling.py` | 62 caps: median 2.76 mm, 28 over 3 mm (Q-015) |
| Altium's online DRC after a reload | violation objects | 0 (493 silkscreen text overlaps appear while parts are edited: Phase 6 silkscreen) |
| Pad gaps and solder-mask webs inside every footprint (R-9) | script on the footprint data | see below |

- **Why not the batch DRC:** it stops at its 500-violation limit on unrouted nets. Disabling
  the unrouted-net rule by script did not take effect until a reload.
  - Phase 5 runs the full batch DRC once the board is routed.
- **R-9, fine pitch on 2 oz copper (closed):** every footprint keeps at least 0.15 mm of
  copper between pads of different pins, except pins that share a net (transformer centre
  taps 3/4, the Infineon exposed pad and pin 8).
  - Every solder-mask web (pad gap less 2 x 0.05 mm expansion) is at least 0.10 mm, with one
    exception: the LAN9252 corners. Pins 1/64 and the other three corner pairs are
    0.125 mm apart in x and in y, a 0.177 mm diagonal.
  - The mask web across that corner is about 0.035 mm. The fab will remove it (the two
    openings merge at the corner), and the minimum-sliver rule will flag it in Phase 5.
  - Bridging risk is low: there is a 0.177 mm copper gap and a stencil aperture on each pad.
  - Decision proposed: accept Microchip's pattern as is (Q-014).
  - The EPC2367 is solder-mask-defined to EPC's own openings, so its 0.18 mm pad gap is EPC's
    design.

### Risks found in Phase 4

| # | Risk | Mitigation |
|---|---|---|
| R-12 | The mounting-hole pattern is my proposal (Q-013). A different housing pattern moves the holes, and parts near them would move | Confirm before routing |
| R-13 | Routing density at the MCU and the LAN9252 (most of the ratsnest crosses the upper right quadrant) | Phase 5 starts there; parts may move a little, and every move re-runs the checks above |
| R-14 | Board-level objects that depend on placement (the L603 keep-out, diff pairs, holes) live in `board_features.pas`, not in footprints | The script is idempotent and derives the L603 keep-out from the pads; re-run after any move |
| R-15 | Bottom-side placement relies on a flip transform measured at rotation 0 only | Bottom parts are kept at rotation 0 (asserted in `placement.py`) |
| R-16 | 28 decoupling caps are 3-8 mm from their pins (D-029) | Hand-finished with the fan-out (Q-015) |
| R-17 | The 16 differential pairs exist only on the PCB, and `preview_eco` does not compare pairs | `board_features.pas` re-creates them; check the pair list after any Update PCB |

### UNVERIFIED (Phase 4 additions)

- **WSK1216 shunt terminals:** Vishay does not name force and sense. They are read from the
  drawing topology. Wrong identity would break the Kelvin sense, so this is checked on the
  first board (four-wire resistance of each shunt).
- **EPC2367:** the pad-2 paste aperture width (label 0.55 mm vs. drawn 0.51 mm), the left
  finger apertures' x position, and the corner and neck radii are not labelled. The stencil
  is checked against EPC's Gerber example if one is available, or at the stencil review.
- **AS5047U:** ams gives no land pattern; IPC-7351B nominal is used (DERIVED).
- **14 AWG wire pad:** derived from the wire's conductor diameter and MIL-STD-275E (DERIVED).
- **LMG1210 / TI parts:** TI's land and stencil values are "example" reference dimensions.
- **BAT46WJ:** the datasheet is a mirror copy; v.3 may not be current.
- **SPM7054VC:** TDK's land drawing was checked only through an in-browser render.
- **Six indicator LEDs:** no MPN; assumed to be the same package as the one with an MPN.
- **C1210:** a pattern between Samsung's and TDK's recommendations (D-024).
- **LAN9252 exposed-pad paste (54 %):** an engineering choice (D-024).

### Phase 4 summary (2026-12-07)

- **Footprints:** 45 in `GaN_Joint_Drive.PcbLib`, generated from manufacturer land patterns
  (six research passes, `docs/part_verification/phase4/`). 313 parts are mapped with
  0 pin/pad mismatches.
- **Board:** a 74 mm circle (D-026).
  - 313 parts placed: 91 by hand from the datasheet layout guidance, 222 by the script; 310
    top, 3 bottom.
  - 3 M2.5 mounting holes, 16 differential pairs.
  - Inner-layer voids under both EtherCAT cable sides.
- **Rules:** HV pads by voltage domain (D-025), plus courtyard clearance and keep-out rules
  (D-028): 70 GJD rules and 12 edited defaults, all generated.
- **Checks:** every check in the table above passes. The open item is decoupling distance
  (Q-015).
- **Found and fixed in this phase:**
  - wire-only nets without names (26 labels);
  - the 0.0 mm stacked-pin false alarm;
  - the board too small at 68 mm (D-026);
  - courtyards not enclosing their pin-1 dots (D-028);
  - the bottom-side flip transform;
  - the anchor score counting pins instead of nets;
  - decoupling caps far from their pins, and buck converters laid out as positions, not
    loops (D-029).
- **Figures:**
  - `docs/figures/p4_floorplan.png` (courtyards by block, from the script);
  - `p4_board_top_altium.png` (Altium, top copper);
  - `p4_phase_u_cell.png` (one half bridge, EPC Fig. 13 layout);
  - `p4_ethercat_barrier.png` (the cable-side zones over the inner-layer voids);
  - `p4_supply_cluster.png` (both buck converters, D-029).

### Open questions for the Phase 4 review

| ID | Question | Recommendation |
|---|---|---|
| Q-013 | **Mounting holes.** The housing's bolt pattern is not specified. I placed 3 x M2.5 (2.7 mm non-plated, 6 mm keep-out) 120 degrees apart at r = 34 mm, one at the top between the EtherCAT connectors | Accept for Rev A unless you have a housing pattern; tell me before routing starts |
| Q-014 | **LAN9252 corner mask web** (0.035 mm at the four corners; the fab removes it) | Accept Microchip's pattern; waive the four corner slivers in the Phase 5 DRC |
| Q-015 | **Decoupling still 3-8 mm from its pins** (28 caps, D-029). Finish them by hand now, before the Phase 4 sign-off, or at the start of Phase 5 together with the fan-out and vias? | At the start of Phase 5. Each cap's via position decides its loop, so placing and fanning out together is one job. The power loops (GaN, both bucks) are already done |
| Q-008 | (still open) Maximum supply voltage, which sets the OV trip (R214) | Does not block Phase 5 |
| Q-004 | (still open) Motor parameters | Needed for CTL-2 and dead-time tuning |

### Phase 4 review outcome (2026-12-07)

The reviewer **approved Phase 4 as proposed**:
- **Footprints and placement:** D-024 to D-029 stand.
- **Q-013 closed as proposed:** three M2.5 non-plated holes, 120 degrees apart at r = 34 mm,
  with 6 mm keep-outs, stand for Rev A. No housing pattern was given.
- **Q-014 closed as recommended:** Microchip's LAN9252 land pattern is kept. The four corner
  mask slivers (about 0.035 mm) are waived in the Phase 5 DRC.
- **Q-015 closed as recommended:** the 28 decoupling caps still 3-8 mm from their pins are
  finished by hand at the start of Phase 5, together with their fan-out vias.

Still open:
- **Q-008:** the maximum supply voltage (one resistor, R214).
- **Q-004:** motor parameters.

## Phase 5: routing (started 2026-12-07)

### How the board is routed (method)

- **The split (the reviewer's choice, 2026-12-07):**
  - I route every critical net with checked waypoint routes (`route_path`). Each segment is
    0, 45 or 90 degrees, and each route is checked against the board's rules as it is
    added, then removed again if it breaks one.
  - The plain digital nets go to Altium's autorouter (Situs), run by the reviewer on a
    `DIGITAL` net class, with every critical route locked first.
  - I then clean up and run the full DRC.
- **Why not the MCP's maze router:**
  - In this Altium version, `IPCB_Board.AnalyzeNet` deletes a net's connection lines
    instead of rebuilding them. On +3V3, 60 lines became 0; a full `PCB:UpdateConnectivity`
    brings all 733 back.
  - The maze router reads the connections after `AnalyzeNet`, so it finds nothing to route.
  - My own scripts list the connections straight after a full rebuild instead.
- **Critical nets (routed by me):**
  - power copper: VBUS, the switch and phase nodes, their GND returns;
  - the input chain and both bucks;
  - gate drive and the Kelvin current-sense pairs;
  - every IC supply and ground fan-out, with the decoupling finished (Q-015);
  - the EtherCAT pairs (cable side on L1 only);
  - clocks, the encoder SPI, and the analog paths to the ADC and comparators.
- **Errors left by Situs** are treated as DRC findings:
  - Situs keeps to the rules (clearance, width, layers, keep-outs) and leaves what it cannot
    route unrouted;
  - every violation, off-angle segment or poor route is fixed by re-routing that net by
    hand;
  - no critical net depends on the autorouter.

### Milestones (one commit each)

| # | Milestone | Done when |
|---|---|---|
| M1 | Planes: GND pours on L2 and L4 over the whole board (the EtherCAT voids come from the keep-outs); power areas on L5 | Every pour poured, no copper island |
| M2 | Power stage, three phases: VBUS, switch-node and GND copper after EPC's Fig. 13; via fields under the FETs and caps (C-011); phase copper to the wire pads through the shunts | Each power loop closes on L2; C-009 widths met |
| M3 | Gate drive and Kelvin sense: driver outputs to the gates with Kelvin-source returns; shunt sense pairs to the INA241s as coupled pairs | Gate loops short and crossing the power loop at right angles |
| M4 | Decoupling and fan-out (Q-015): finish the 28 caps; a via for every IC supply and ground pin | `check_decoupling.py`: each cap within 3 mm of its pin, or the reason logged |
| M5 | Input chain and supplies: 48 V pads, protection FETs, bus shunt, L601, DC-link row; both bucks' loops in copper | C-009 widths met |
| M6 | EtherCAT: the 12 pairs (cable side on L1 only, PHY side to the LAN9252) at 100 ohm, length matched | Matched-length rules pass |
| M7 | Remaining critical signals: clocks, encoder SPI, the ADC and comparator analog paths, resets | Routed and checked |
| M8 | Digital nets: Situs on the `DIGITAL` class (reviewer), then my cleanup | No unrouted nets |
| M9 | Stitching vias, then the full batch DRC to 0 (waivers logged, e.g. Q-014), a clean routing-angle check, figures | Phase 5 review |

### M1: GND planes (2026-12-07)

- **Planes:** `GND_L2` on L2 and `GND_L4` on L4.
  - Each is a solid pour on a 72-point circle at r = 36.45 mm, 0.05 mm inside the 0.5 mm
    edge rule.
  - The pours stop at both EtherCAT inner-layer voids and at the mounting-hole keep-outs on
    their own, because those are keep-out regions on L2-L6.
  - After a reload and a repour, each plane is one piece of copper with no islands or
    slivers (`get_pour_report`).
  - Figure: `docs/figures/p5_m1_gnd_plane_L2.png`.
- **New rule `GJD_Poly_GNDThru`:** GND vias and plated GND holes connect directly to the
  pours.
  - The default relief (four 0.25 mm spokes) would have put the 14 AWG ground wire pad,
    J602, on spokes to both planes. That pad carries the full return current.
  - The power-loop vias of M2 need solid joints too.
- **L5 moves to M2.** How L5 is split between VBUS, the phase copper and the supplies follows
  the power-stage copper, so it is drawn together with it.
- **Check:** after a reload, `check_objects_drc` over the whole board, pour copper included,
  finds 0 violations. `check_rules.py`: 71 generated, 71 on the board, 0 differences.

### D-030: a switch-node strip between the GaN FETs (Phase 4 placement corrected, 2026-12-07)

- **Found while drawing the M2 copper.** EPC2367 Fig. 13 (p10) shows how the pads carry
  current:
  - drain current enters the drain bars (pads 3 and 5) at their top ends;
  - source current leaves the source bars (pads 2 and 4) at their bottom ends.
  - On L1 that makes a comb. VBUS copper reaches the high-side drain bars from above; the
    switch-node copper takes the high-side source bars from below and feeds the low-side drain
    bars from above; GND takes the low-side source bars from below. The loop closes on L2.
- **The defect:** Phase 4 placed the two FETs courtyard to courtyard, leaving 0.6 mm between
  the high side's bar ends and the low side's.
  - The switch-node copper there must keep 0.25 mm (the hot-loop rule) from the VBUS bar ends
    above it and from the GND bar ends below it.
  - That leaves at most 0.1 mm for a node that carries the full phase current. The Phase 4
    check could not see it: placement rules see courtyards, not current paths.
- **Fix:** each low-side FET (Q102, Q122, Q142) moves 0.55 mm down to y = -20.75 mm.
  - That gives 1.15 mm between the bar ends and a switch-node strip about 0.65 mm tall,
    across the full device width, continuing right into the shunt.
  - Cost: the power loop grows by 0.55 mm in height; it still closes on L2, 0.092 mm under L1.
- **Knock-on moves:**
  - each driver and shunt follows the FETs' midpoint (0.275 mm);
  - the INA241s U201 and U202 move 0.47 mm and 0.28 mm down;
  - the brake FET Q603 moves 0.28 mm down and 0.13 mm right;
  - the wire pads J101 and J121 move 0.03 mm;
  - the script places the small parts again.
- **A second finding, from the check after the move:** C616 landed 0.558 mm from the phase-U
  wire pad, under the 0.6 mm exposed-pad rule (D-021).
  - Touching courtyards guarantee only 0.5 mm between pads.
  - The placer now keeps 0.1 mm more around the wire pads (`EXTRA` in `placement.py`).
- **Result:** on the reloaded board, component clearance 0 of 831 close pairs, heights 0, copper on all pads and both GND planes 0 violations; decoupling unchanged (median 2.72 mm, 27 caps over 3 mm, Q-015). Floorplan after the move: `docs/figures/p5_floorplan.png`.

### D-031: copper channels and GND via fields kept free of small parts (2026-12-07)

- **Found while mapping phase U for the M2 copper:**
  - The placement script had put small low-voltage parts in the path from the shunt's phase
    pad to the wire pad: the INA241's +3V3A caps C617 and C201, test pad TP607, and the
    V-phase driver's C122 and D121. Copper carrying the full phase current would have had to
    squeeze around them.
  - Nothing reserved room for the low-side source GND vias, which C-011 sizes at about one
    0.3 mm via per amp.
- **Fix:** `POWER_KEEPOUTS` in `placement.py` keeps these regions free of auto-placed parts:
  - **Output channel**, one per phase, from the shunt's phase pad to the wire pad: 4.1 to
    4.6 mm wide on L1. L6 runs in parallel under it, for the C-009 cross-section.
  - **GND via field**, one per phase, under the low-side source bars: U 3.7 × 4.65 mm,
    V 3.7 × 2.55 mm, W 2.75 × 4.65 mm.
  - To make room for W's field, W's amplifier U203 moved 3 mm left. Its Kelvin pair from
    the shunt gets longer and is routed as a pair (M3).
- **Result:**
  - 51 small parts placed again.
  - On the reloaded board: component clearance 0 of 834 close pairs; heights 0; copper on
    all pads and both GND planes 0 violations.
  - Decoupling unchanged (median 2.72 mm).

### D-032 (M2): power-stage copper (2026-12-07)

- **Source:** `tools/pcb/power_copper.py` holds every outline and via position as data, then
  writes `power_copper.json` for the pour and via tools. Figure:
  `docs/figures/p5_m2_power_stage_L1.png`.
- **Pours on L1:**
  - `VBUS_L1`: a band over the 18 bus caps' VBUS pads, with a tongue per phase down to the
    high-side FET.
    - The tongue joins drain bars 3 and 5 at their top ends and clears source bar 4 and the
      gate pad.
    - The HF caps' VBUS pads sit inside the tongue, next to the drain bars.
  - `SW_x`: the strip between the FETs (D-030). It joins the high-side source and Kelvin
    bars at their bottom ends, the low-side drain bars at their top ends, and the shunt's SW
    pad.
  - `PH_x`: the shunt's phase pad, the reserved output channel (D-031) and the wire pad.
  - `GND_LS_x`: the low-side source-bar ends and the via field below them.
  - `GND_CAPS`: a band over the bus caps' GND pads.
- **Pours on L6:** `PH_x_L6` under each output channel, joined to L1 by 15 vias per phase.
  The wire pads are plated through, so they join both layers as well (C-009 cross-section).
- **Vias (0.6 / 0.3 mm):**

  | Where | Net | Count |
  |---|---|---|
  | Low-side GND fields | GND | U 15, V 9, W 10 |
  | In each HF cap's GND pad | GND | 6 |
  | Between and beside the bus caps' GND pads | GND | 18 |
  | Each output channel | PH_x | 15 per phase |

  - The HF-cap vias are **via in pad**. That needs filled and capped vias: JLCPCB's POFV,
    included free on 6-layer boards. Fab note for Phase 6.
- **New rule `GJD_Poly_CapGND`:** the 1210 caps' GND pads connect directly to the pours.
  - With the default 0.25 mm relief gaps, the band over the bus caps' GND pads had no room
    to pour at all.
  - A solid joint also lowers the loop inductance.
- **Against C-011:** the low-side GND fields hold 9 to 15 vias, while C-011 asks for about 28
  per 28.3 A path. I accept this for now, for three reasons:
  - the current mostly leaves each via at L2, 0.092 mm down, not through the 1.56 mm barrel
    C-011's figure assumes, so the resistance and heating per amp are far lower;
  - each via also reaches L4 and L6;
  - more GND vias go in around each low-side FET once the gate drive is routed (M3), with
    a target of at least 20 per phase, logged then.
  - UNVERIFIED: the real test is the locked-rotor heat run (PWR-4).
- **Small fixes:**
  - TP101 moved into its own output channel (hand-placed), where the phase copper takes it.
    A track to its old position would have crossed C620's +5V pad, and the router rejected
    it.
  - TP121, TP141, R217 and TP601 are joined with short checked tracks.
- **Check** (after a reload and repour):
  - copper over the whole board: 0 violations;
  - component clearance: 0 of 833 close pairs;
  - routing angles: clean;
  - pours: every one in one piece, no slivers;
  - connections: 733 down to 660, with the power loops and phase paths now closed.
- **Left for later milestones:** each driver's switch-node pins (M3); the VBUS feed from L601,
  the L5 VBUS copper and the brake diode (M5).

### D-033 (M3): gate drive, dead-time and VDD fan-out, Kelvin sense, low-side GND vias (2026-12-07)

- **Phase U first, by hand** (`route_path`, every route checked against the rules as it was
  added). Then V and W were copied from it at +18 / +36 mm, nets renamed, and checked again.
- **Gate loops** (EPC2367 gate loop, LMG1210 layout section):
  - HO → R1x3 → GH → high-side gate pad, and LO → R1x4 → GL → low-side gate pad: 0.3 mm
    tracks from the driver, 0.4 mm after the gate resistor.
  - Each FET's Kelvin source (pad 2) returns through its own via just left of the FET, on a
    0.4 mm track.
    - High side: down to an L2 switch-node region (`SW_x`, 5.3 × 4.65 mm, a copper region
      inside the L2 GND pour) under the whole high-side gate loop, then up through two vias
      into the driver's exposed switch-node pad.
    - Low side: down to the L2 GND plane, then up through the driver's two exposed-pad GND
      vias.
  - So neither gate loop shares copper with the power loop. The gate loops run east-west
    beside the FETs; the power loop runs north-south through them and closes on L2 under
    them.
  - A polygon cutout for the L2 region blocked every pour on L2 in that area, the region's
    own included. It is a plain copper region instead (M1 note: a cutout keeps all pours out).
- **Bootstrap:** C1x1 sits centred over HB/SW (pins 12/13), so each pin fans out to its own
  pad. D1x1 sits above the driver. Its BST side runs on L3, from a via beside pin 17 past
  switch-node pin 16.
- **Two rules from phase U** (generated in `rules.py`):
  - `GJD_W_SWDrive`: switch-node tracks 0.25 / 0.40 mm. They carry only gate-drive return
    current, and POWER_HC's 0.5 mm minimum does not fit between the driver pins.
  - `GJD_Clr_drive_pins`: gate-class copper keeps 0.2 mm from the driver's own pads.
- **Parts under the driver, one template for all three phases** (`placement.py`):
  - Order of the pins along the driver's bottom-right corner: VDD (pins 2 and 4, with GND
    pin 3 between them), then DHL (pin 5), then DLH (pin 6). So the template puts the VDD caps
    left, the DHL resistor in the middle and the DLH resistor right, and nothing crosses:
    - the two VDD pins are tied by a 0.3 mm track under pin 3, which itself goes up into the
      exposed pad;
    - the 100 nF cap sits under the tie, the 4.7 µF under it, with their +5V pads in one
      column;
    - both caps' GND goes down one via in the 4.7 µF's GND pad, and both resistors' GND
      (34.8 kΩ each) down one via between them.
  - **Why the DLH resistor moved:** it sat between HO and LO, right of the driver, inside the
    L2 switch-node region. Its GND end could not reach L2 there, and on L1 it was boxed in
    by HO, LO and the switch-node copper.
  - **Phase W's amplifier U203** moved 0.65 mm down to make room for the two rows; its
    decoupling cap C203 follows it.
- **Incremental placement:** freeing four spots let the placer move 18 unrelated, approved
  parts.
  - `placement.py` now keeps every part at its committed spot (`placement_baseline.json`)
    while that spot still fits. Only the 14 parts moved on purpose change.
  - New keep-outs cover the gate-drive copper of each phase, and an escape corridor left of
    each driver for PWM and FAULT_N (M7).
- **Defect found and fixed (from M2):** phase W's low-side source pad 4 had no GND
  connection.
  - W's via field ends left of that pad, at the wire pad J141. The 0.7 mm GND band under the
    source bars was cut through by the clearance around switch-node pad 3.
  - Fix: W's band goes down to y = -24.0, under all of W's FET pads.
  - Found with a connectivity listing, not the clearance check: the pour was legal, just in
    two pieces.
- **Kelvin sense pairs:**
  - The order of the pins is inverted for U and V. The shunt's P pad (switch-node side) is
    on the left, but the INA241's IN+ (pin 8) is on the right. So the two lines must cross
    once, on two layers:
    - N runs on L1, above C616 (U) or R202 (V), down to pin 1;
    - P drops through a via next to its pad and runs on L3, under N's vertical run, up to
      pin 8.
  - Phase W's amplifier sits 9 mm west of its shunt. Both sense pads sit in the output
    channel, so both lines leave by vias.
    - They run west on L3 as a pair 0.4 mm apart (N north, P south).
    - P drops to pin 8 first; N continues past it to pin 1. No crossing is needed.
  - The sense nets are in their phase's HV domain: 0.15 mm to their own phase copper, and
    0.25 mm to anything else.
  - The rule `GJD_DP_Kelvin` (3 mm maximum uncoupled length) fails on all three pairs:
    U 7.2 mm, V 6.6 mm, W 13.1 mm. **Open question Q-016** below.
- **Low-side GND vias (C-011):**

  | Phase | M2 | Now |
  |---|---|---|
  | U | 15 | 26 |
  | V | 9 | 22 |
  | W | 10 | 21 |

  - `power_copper.py` packs them at 0.8 mm (0.5 mm between holes) over the band under the
    FETs and the field, nearest the source bars' bottom ends first. Each via keeps:
    - 0.25 mm from the switch-node pads;
    - a 0.1 mm mask web from the GND pads;
    - 0.6 mm from the wire pads. The first run put one W via 0.44 mm from J141, and the
      check caught it.
  - Phase V's field grew into the free area left of it, down to 0.27 mm from D603's VBUS
    pad.
  - Target met: at least 20 per phase. UNVERIFIED as before: the locked-rotor heat run
    (PWR-4) is the real test.
- **Smaller fixes:**
  - The switch-node fan-out track from driver pin 14 sat exactly 0.25 mm from the unused
    pin 15. That is legal but has no margin, and the copy to V and W fell 0.0002 mm short.
    It moved 0.025 mm in all three phases.
  - `power_copper.json` wrote via sizes to 2 decimals in mil: 11.81 mil is 0.29997 mm, under
    the 0.30 mm minimum of `GJD_Via_Power`. Altium's online DRC flagged 87 vias.
    - Fixed on the board, and the generator now keeps 3 decimals.
    - Rule check per via (`ActualCheck`): 176 vias, 0 failures.
  - `route_path` leaves 0.003 mm jogs where a pad centre is off the waypoint grid. One of
    them made a 135° (acute) corner. All four jogs between straight tracks are folded into
    clean corners.
- **Checks** (all on the reloaded, repoured board):
  - copper over the whole board (clearance, short circuit, width, hole):
    - lower half: 735 objects, 0 violations;
    - upper half: 644 objects, 0 violations;
  - component clearance: 810 close pairs, 0 violations; rules: 74 generated, 74 on the
    board, 0 differences;
  - routing angles: 0 off-angle, 0 acute; 16 right-angle corners, all on low-current
    gate-drive, bootstrap, VDD and sense routes;
  - connections: 639 down to 573. Every gate-drive, dead-time, VDD, bootstrap and phase
    sense net is closed. What remains in the phase cells:
    - FAULT_N and PWM (M7);
    - the +5V feed between the drivers and the bus sense pair (M5);
    - the amplifiers' supply and GND fan-out (M4);
  - decoupling: median 2.80 mm, 26 caps over 3 mm (M4, Q-015).
  - Online DRC, other findings: 501 silkscreen overlaps (Phase 6). There are also 44 stale
    via-style markers left from before the via fix; the per-via rule check above is clean.
- **Figure:** `docs/figures/p5_m3_gate_drive_and_sense.png` (L1 red, L3 blue, around phase
  V). The hatched sense tracks are the open Q-016 markers.

### Open question from M3

| ID | Question | Recommendation |
|---|---|---|
| Q-016 | **Kelvin pairs against `GJD_DP_Kelvin` (3 mm uncoupled, Phase 3).** The shunt's sense pads are 2.1 mm apart, the INA241's inputs 2.6 mm. For U and V their order is inverted, so the lines cross; W's amplifier is 9 mm away. Each pair spends about 2 mm just fanning in and out, so 3 mm uncoupled cannot be met. Options: (a) keep the routes and raise the limit to 15 mm, keeping width and gap; (b) swap IN+/IN− at the U and V amplifiers (the sign is fixed in firmware), so their pairs no longer cross and can run coupled on L1; (c) move C616 and R202 out of the corridor and route U and V as one crossing (a figure-8, which cancels uniform-field pickup) | (a) for Rev A. The phase current through the shunts changes slowly (motor inductance), and the fast hot-loop current closes on L2, 0.092 mm under L1. Each loop is 5-10 mm². (b) is the cleaner layout, but it changes the approved schematic, so it is your call |

### D-034 (M4): decoupling and supply/ground fan-out (2026-12-07)

- **Method, per IC:**
  - GND pins go straight down to L2, 0.092 mm under L1. Where a pin faces away from free
    board, the via sits under the package body, between the pin rows. Exposed pads carry two
    vias.
  - A supply pin runs into its cap on L1 when the cap sits beside the pin. If not, it drops
    through a via, and the cap joins it on L3.
  - Every cap has its own GND via, except where its GND pad sits beside the IC's GND pin and
    is joined to it directly.
- **Done:**

  | IC | How |
  |---|---|
  | INA241 ×4 (U201-U204) | GND and VS/REF vias under the body. The caps join on L3 (U201-U203 sit between the low-side GND field and the output channel, so no pin side is free on L1); U204's cap sits beside its pins on L1 |
  | Comparators U205, U206 | Two vias in each exposed pad, GND pins bridged in. +3V3 through a via in the 0.8 mm between the pin column and L601's VBUS pad. Each FAULT_N row is tied and ends in a via (M7) |
  | STM32 U301 | Each GND pin on its own via under the body. VDD 24/36 run straight into C301/C302, with VSS 23/35 going straight into the same caps' GND pads (C302 turned 180°). VBAT and VDD48 are tied round the corner, with C303/C305 on L3. VDDA/VREF+ go to a +3V3A via under the body |
  | EEPROM U402 | VDD into C424; both GND pins tied under the body to one via |
  | Encoder U501 (L6) | VDD/VDD3V3 into the 1 µF C502 with GND pin 13 beside it. The 100 nF C501 joins through the comparators' +3V3 vias, which reach L6 there |

- **Moves:**
  - C616 (U201's 4.7 µF) moved out of the Kelvin corridor (Q-016), where its +3V3A pad
    could not be reached;
  - C302 turned 180°;
  - ISNS_V_P now comes up through a via above U202.
- **Found and fixed:**
  - C617's first GND via sat 0.17 mm hole to hole from a low-side field via. The rule asks
    for 0.254 mm.
  - U205's first +3V3 via landed on C501's GND pad on the motor side. Through vias within
    5.5 mm of the centre pass the encoder pocket, so they must clear its pads (U501, C501,
    C502).
- **Q-015, caps still over 3 mm** (pad to home pin, on the placement), each with its reason:

  | Caps | Distance | Why, and where it is resolved |
  |---|---|---|
  | LAN9252: C416-C421, C406, C408, C404, C423 | 3.2-8.2 mm | The top-row supply pins (51, 56, 58, 59, 64) alternate with both ports' TX/RX pins in the 1.3 mm strip to the transformers. The caps, the PHY pairs and the LINK straps R409/R410 that block that strip are one layout: **M6** |
  | STM32 VDDA/VREF+: C306-C309 | 4.0-5.7 mm | The LM5163's 47 µH inductor L602 sits 0.25 mm right of pins 19-24 (risk R-18). The pins reach their caps through a via under the body and the +3V3A trunk: **M5** |
  | STM32 VBAT/VDD48 C305, C303; bulk C304 | 6.3, 3.4, 4.7 mm | No room on L1 between the pin column and the comparators' caps. They join on L3 (corner tie, one via). VBAT draws microamps |
  | Reset filters C310 (NRST), C423 (ECAT_RST_N) | 6.4, 3.2 mm | Filter caps, not supply decoupling: **M7** (resets) |
  | Comparator inputs C211, C212, C213, C215; U205's C209 | 3.2-4.6 mm | U205/U206 are boxed in by L601's VBUS pad, the STM32 and each other. The threshold nets are DC; C209 joins on L3 |
  | Brake driver U604: C620, C621 | 4.3, 5.8 mm | Its VDD pin faces the brake wire pad J605. **M5**: turn U604 180° and move its pull-down R631 (brake chopper is a DNP option, D-018) |
  | Encoder C501 | 4.4 mm | The motor-side pocket is 5.5 mm in radius, and bottom parts stay at rotation 0 (R-15). The 1 µF C502 sits at the supply pins |

- **New risk R-18:** the LM5163 buck's inductor L602 sits beside the STM32's analog supply
  pins (VREF+, VDDA).
  - Mitigation in Rev A:
    - +3V3A reaches the caps under L2's cover;
    - VSSA (pin 19) has its own via;
    - the ADC noise floor is measured at bring-up (Phase 6 plan).
  - Rev B: move L602 away from the MCU's right side.
- **Checks** (reloaded, repoured):
  - copper over the whole board: 1,587 objects, 0 violations;
  - connections: 573 down to 499.

### M5 so far, and Phase 4 placement found wanting (2026-12-07)

- **Done** (`bus_copper.py`, all checks clean):
  - Front end on L1: VIN_RAW from J601 to the TVS and Q601, SRC_PROT between the
    back-to-back FETs, VBUS_IN from Q602 to the bus shunt R613, and the input GND (J602, the
    TVS, C606).
  - VIN_RAW and VBUS_IN copied on L6. 16 + 12 vias in the FETs' drain pads carry current and
    heat to the gap-pad face.
  - VBUS from L601 into the DC link:
    - L601 sits over the motor-side encoder pocket (r 5.5 mm, L6 full of encoder copper), so
      its output pad cannot take vias.
    - VBUS runs on L1 under the inductor body to a crescent left of the pocket. There,
      33 vias (all at r ≥ 6.0 mm) take it to VBUS pours on L6 and L5 under the whole DC-link
      strip.
    - 17 vias in the gaps between the bus caps' VBUS pads, and one per tongue, bring it up
      into the L1 VBUS band. (Short of C-011; now 38, see D-035.)
  - C606 is joined to L601's input pad on L1.
  - Connections: 499 down to 490.
- **Bus current, for the record:** PWR-4's 28.3 A is the phase current at standstill. The
  DC bus carries about 21 A at full power (PWR-6: 1 kW at 48 V) and about 42 A for 2 s
  (PWR-5). C-011 asks for at least 21 vias per layer change on the bus path, and prefers 42.
- **Found while routing: three Phase 4 placements that routing cannot fix well on its own.**
  1. **The bus shunt R613** is boxed in: Q602 west, the LAN9252's left caps east, EtherCAT
     port 2 north, the bus amplifier U204 south. Its sense pads sit right under its force
     pads.
     - VBUS_FILT cannot leave its pad on L1 toward C606/L601. Through vias, only about
       17-21 fit (8 in the pad, the rest east and north once D402, C406, FB402 and C422
       move).
     - A rotated shunt below Q602 does not fit: the bus amp has no room between C606, the
       gate resistors and the shunt. **Q-017.**
  2. **The 3.3 V buck's feedback network** (R623 453 kΩ, R624 100 kΩ, C615) sits 9-12 mm
     from U603's FB pin, between the phase tongues next to the power stage. There is no free
     0402 spot by U603: it is wedged between the MCU, the comparators, L602 and the DC link.
     A high-impedance FB node routed across the power stage would pick up switching noise.
  3. **The LM5163's inductor L602** sits 0.25 mm from the MCU's VREF+/VDDA pins (R-18, D-034).
  - Smaller items already logged:
    - the LAN9252 top-row caps and the PHY pairs share one strip (M6);
    - the brake driver U604 faces its wire pad (D-034);
    - the comparators are boxed in by L601 (D-034).

### D-035 (M5): bus copper on L1, L6 and L5 (2026-12-07)

- **Source:** `tools/pcb/bus_copper.py` holds the outlines and via positions as data and
  writes `bus_copper.json`. The front end (VIN_RAW, SRC_PROT, VBUS_IN) is drawn by hand.
- **Path:** R613 → VBUS_FILT → C606 and L601's input pad → L601 → VBUS → DC-link band on
  L1.
- **Copper against C-009** (at least 6 mm across L1 + L6 + L5):

  | Stretch | L1 | L6 and L5 (each) |
  |---|---|---|
  | VBUS_FILT, shunt neck (D-036) | 1.6 mm (east of R613's sense pads) | 5.0 mm |
  | VBUS_FILT, channel to C606 | 3.05 mm | 5.0 mm, then the whole area under C606 |
  | VBUS, L601 to the DC link | under L601's body, then the crescent | the crescent and the 60 mm DC-link strip |

- **Vias (0.6 / 0.3 mm) against C-011.** The bus carries about 21 A continuous (PWR-6) and
  42 A for 2 s (PWR-5). So C-011 asks for at least 21 vias per layer change and prefers 42.

  | Layer change | Where | Vias | Per amp at 21 A |
  |---|---|---|---|
  | VBUS_FILT L1 → L6/L5, at the shunt | 8 in R613's pad 2, 30 along the neck and channel | 38 | 1.8 |
  | VBUS_FILT L6/L5 → L1, at C606 | under C606's body | 28 | 1.3 |
  | VBUS L1 → L6/L5 | crescent left of the encoder pocket (all at r ≥ 6.0 mm) | 33 | 1.6 |
  | VBUS L6/L5 → L1 band | 17 in the gaps between the bus caps' VBUS pads, 3 in the tongues, 18 in the bus caps' VBUS pads | 38 | 1.8 |

- **Correction to "M5 so far":** that entry gave 17 + 3 = 20 vias for the DC link right
  next to C-011's minimum of 21, without flagging the shortfall. It is now 38.
  - The extra 18 vias sit one in the middle of each bus cap's VBUS pad (2.7 × 1.35 mm).
    They are via-in-pad, filled and capped like the HF caps' GND vias (D-032, POFV).
  - Trade-off: each via's L2/L4 antipad is 1.1 mm (0.6 mm via plus 2 × 0.25 mm,
    `GJD_Clr_HV_b`). Along y = -10.08 the antipads now come every 1.66 mm, leaving 0.56 mm
    GND webs on L2 and L4. Before the change, the webs were 2.2 mm.
  - That line carries only the bulk caps' return. The HF loop's return, from the HF caps'
    GND vias (y = -11.55) to the low-side fields, does not cross it.
  - The vias do not go in the HF caps' VBUS pads or the drain bars. The tongue already holds
    one via there, and more would merge their antipads into a slot across the hot loop's L2
    return.
- **At the 2 s overload (42 A):**
  - The load per via is 1.1 A (38 vias), 1.3 A (33) and 1.5 A (28).
  - C-011's 1.0 A is a 20 °C steady-state figure, and the overload lasts 2 s.
  - Bring-up item for Phase 6: thermal camera on the via fields during the 40 A test.

### D-036: targeted re-placement pass (Q-017 b, Q-018 parts 1 and 2) (2026-12-07)

- **Moves** (mm from the centre, rotation; checked by the incremental placer against its
  baseline; no other part moved):

  | Part | Before | After | Why |
  |---|---|---|---|
  | U204 (bus amp) | (-12.0, 8.0) | (-14.95, 7.9) | VBUS_FILT channel east of it |
  | C204 | (-9.2, 7.7) r90 | (-12.2, 7.9) r90 | beside U204, west of the channel |
  | D401, D402 (LEDs) | (-16.55, 6.35), (-9.2, 10.5) r90 | (33.55, -8.15), (33.95, -6.7) | displaced; no free spot within 19 mm, so they go to the right board edge |
  | RN402, C406 (LAN9252) | (-16.0, 8.65), (-9.05, 13.65) r90 | (-24.9, -3.0), (-21.8, 6.4) | displaced; parked in the lower-left pocket until M6 re-places the LAN9252's support parts |
  | R624, R623, C615 (U603 divider) | (9.5, -11.55), (21.2, -14.85), (7.55, -12.3) r90 | (9.35, -2.4), (9.35, -3.55) r180, (9.6, -4.9) r180 | at the FB pin (below) |
  | C215 (VBUS_SNS 1 nF) | (8.85, -3.05) r90 | (9.5, -11.6) | displaced by the divider |
  | FB601 (+3V3 → +3V3A) | (9.55, -4.85) | (7.55, -12.3) r90 | displaced by the divider |

- **Part 1, the input chain:**
  - VBUS_FILT now leaves R613's pad 2 eastward through an L1 neck. It runs south in an L1
    channel to C606/L601, with L6 and L5 pours under the whole path (copper and vias in
    D-035).
  - U204 was fanned out again:
    - ISNS_BUS_P runs down x = -13.3 from R613's sense pad to IN+;
    - ISNS_BUS_N goes through a via, along L3 at y = 10.15 and back up to IN-;
    - AMP_IBUS runs at y = 6.0 to R204;
    - GND and +3V3A have vias by C204.
  - Found and fixed:
    - AMP_IBUS's first run (y = 6.2) passed 0.05 mm from R204's pad; it was moved to
      y = 6.0.
    - One packed VBUS_FILT via landed on the ISNS_BUS_N L3 run (a short). The via was
      removed, and the run was added to the generator's obstacles.
- **Part 2, the 3.3 V buck's divider** (TPS62821 datasheet §11.1: "the resistive divider
  should be placed close to the FB and AGND pins"; Figure 52 shows R2, R1 and Cff in a column
  beside EN/FB/AGND):
  - **Column west of U603.** R624 (R2), R623 (R1) and C615 (Cff) sit in a column, with every
    FB3 pad facing pin 2. The FB node is 0.25 mm track: pin 2 → R624 → R623 → C615. That is
    about 4.3 mm in all, and the farthest pad is 2.9 mm from the pin. The node stays on L1,
    clear of the SW pin and inductor on the east side.
  - **R624's ground** is tied on L1 to C209's GND pad. That pad's via reaches L2, 0.092 mm
    down. AGND is tied to PGND inside the IC (pin table: AGND "can be left floating"), so the
    divider's ground and the IC's grounds meet in the L2 plane.
  - **VOUT sense:**
    - The +3V3 pads of R623 and C615 are joined; one via takes them to L3.
    - The L3 run sits at y = -5.3, between the L2/L4 GND planes, which shield it from the
      switch node above.
    - It ends at a via inside a 0.6 mm L1 link that joins L603's output pad to C613. This
      closes the loop at the output cap, as §11.1 asks.
    - The run sits low (y = -5.3) to keep y = -5.0..-3.0 free for U603's PGND vias and for
      C310's NRST escape.
  - **Rule for the rest of routing:** the column's +3V3 joins the +3V3 net only through this
    sense path.
    - The ratsnest shows a shortest hop from R623's +3V3 pad to C209's +3V3 pad. That hop
      must not be routed: load current would flow through the sense line, and the sense point
      would move.
  - **C215 and FB601 swap into the divider's old spots.** A search found no free 0402/0603
    spot within 15 mm of either part's own pins.
    - C215, the 1 nF C0G VBUS_SNS filter, now sits on the divider tap between R219 and R218,
      where the schematic draws it. It is now 12.8 mm from U206 pin 9 (it was 3.7 mm). The run
      to the comparator goes on L3 between the GND planes (M7).
    - FB601 now sits among the +3V3A threshold dividers it feeds (R209, R212, R214).
  - **Left as it was: C310, the NRST filter, at (11.95, -4.5), 6.4 mm from NRST** (D-034's
    Q-015 table: M7).
    - Its NRST pad sits under U603's PGND pin.
    - Its escape (a via to L3) and U603's PGND vias share the strip y = -5.0..-3.0, so the
      M5 buck loops and M7 have to solve them together.
    - There is no free spot near the STM32's NRST pin.
- **Checks** (reloaded, repoured, every pour one region):
  - component clearance on the moved parts and their neighbours: 0 overlaps (courtyards may
    touch, D-028);
  - copper DRC over the whole board, in four quarters: 0 violations;
  - VBUS_FILT (R613 → C606/L601), ISNS_BUS_P/N and FB3 closed;
  - connections: 490 down to 476.
- **Figure:** `docs/figures/p5_floorplan.png` (placement after D-036).

### D-037 (M5): the 3.3 V buck's power loops (2026-12-07)

- TPS62821 datasheet §11.1: input cap close to VIN and PGND, short SW node, VOUT loop closed
  at COUT. D-029 placed C612 at VIN and L603 at SW. Here they are routed:
  - **VIN:** 0.3 mm from pin 7 north to C612's +5V pad, through the 0.62 mm between the pin
    column and C612's GND pad (0.16 mm clearance each side).
  - **SW:** 0.3 mm from pin 6 east, then diagonally into L603's SW pad, about 1.4 mm. It
    passes 0.25 mm below C612's GND pad.
  - **Input loop return:** the SW node lies between C612's GND pad and PGND (pin 5), so the
    return goes through L2. There is a via in C612's GND pad (filled and capped, D-032) and a
    via 0.6 mm below pin 5, clear of L603's SW pad (0.25 mm) and C310 (0.22 mm). L2 lies
    0.092 mm under the VIN path, the same pattern as the LM5163's first input cap (D-029).
  - **AGND, NC and PGND** are tied on L1 under the body, along the bottom pin row.
  - **Output:** L603's output pad, C613 and C614 are joined by a 0.6 mm link, which also
    holds the VOUT sense via (D-036). C613's and C614's GND pads drop into the GND_CAPS band
    with 0.6 mm stubs. The output loop closes through that band and the band's vias to L2.
- Still open around U603: the +5V feed to C612 (M5 trunks); EN (PG5), PG (PG3) and C310's
  NRST (M7).
- Checks: copper DRC 0 around the buck; SW3 closed; connections 476 down to 467.

### D-038 (M5): the 5 V buck (LM5163) and its VBUS_FILT feed (2026-12-07)

- **Power loops** (LM5163 datasheet §7.4.1, items 1-5):
  - **Input:** VIN (pin 2) runs 0.6 mm straight into C607's VBUS_FILT pad. C607 and C608
    are joined pad to pad on L1, on both nets.
  - **Input return:** the caps' GND pads face the rim beyond VIN (D-029), so the return
    goes through L2. Three vias sit in each cap's GND pad, and 12 thermal vias sit in the
    exposed pad. GND (pin 1) is tied into the exposed pad on L1 (item 4).
  - **SW:** a 1.2 mm track runs from pin 8 straight into L602's SW pad (0.85 mm). The BST
    cap C609 sits between BST and SW, with short ties to both.
  - **Output:** L602's +5V pad overlaps C610's +5V pad on L1. C610's GND pad drops into the
    GND_CAPS band. CA (C611) is tied across VOUT at C610 (Type 3, §7.2.2.6).
- **Feedback** (item 8):
  - R619, CB (C622) and R618 sit in a straight line from FB (pin 5). C622 was turned 180° so
    its RA5 pad faces away from the FB node.
  - The VOUT sense comes from C611/C610 on L5, under the L4 GND plane (as item 8 asks), to
    R618's +5V pad.
  - RON (R617) ties into the exposed pad. R619 and the EN divider's R616 (turned 180°) each
    have their own GND via (item 6).
- **Ripple network, as placed** (Q-019 (a), risk R-19):
  - SW5 runs from a via in L602's SW pad to RA (R620) on L3: about 14 mm between the L2/L4
    planes, at least 0.5 mm from other L3 copper.
  - The RA node runs from RA to CB through a 0.45 / 0.20 mm via in C622's pad (the pad is
    boxed in by R618, R412 and R413), and from RA down to CA, on L5: about 19 mm.
  - The +5V sense and RA5 lanes on L5 are 0.8 mm apart.
- **VBUS_FILT feed to U602** (POWER_HC: 0.5 mm, 0.6 / 0.3 mm vias):
  - A via in the VBUS_FILT pours by L601, at (-7.3, 3.0), takes the feed to L3.
  - It runs along y = 3.0 above L601's crescent vias, then drops to y = 0.3, south of the
    MCU's +3V3 L3 run and the comparators' vias.
  - It continues east and ends in a via in C608's VBUS_FILT pad: about 41 mm in all. At the
    buck's roughly 0.15 A input current, that is about 12 mV and 2 mW.
  - The EN divider's top (R615) joins the same via through a short L5 hop. On L1 the EN
    track and R615's own EN pad cut it off from C607.
- **Found and fixed:**
  - C609's SW tie first ended 0.025 mm short of pin 8 (connectivity check).
  - RA5's first south via landed 0.11 mm from LED D303's pad; it moved 0.35 mm.
  - The R618 +5V stub was first drawn at 0.25 mm, below SUPPLY's 0.30 mm minimum, so the
    route was taken back.
- **Checks:** copper DRC clean over the whole top half, every pour one region; all LM5163
  nets and VBUS_FILT closed; connections 467 down to 440.

### D-039 (M5): the +5V trunk (2026-12-07)

- **Source:** C610, the LM5163's output cap. The load is the three gate drivers' VDD, the
  3.3 V buck's input, the brake driver, R622 (PG5 pull-up), TP605 and the power LED. The LM5163
  gives at most 0.5 A, so the SUPPLY class's 0.3-0.4 mm is enough.
- **To U603:** a via in L602's +5V pad, then L3 at y = -1.2 under the crystal, between the
  VBUS_FILT run (D-038) and U603's GND vias, into a via in C612's +5V pad.
- **Down through the power stage:**
  - A via in C610's +5V pad drops to L3. The run goes down x = 24.07, crossing the DC-link
    row midway between two VBUS vias (0.33 mm from each via's 0.25 mm HV clearance).
  - Branches go off to R622 and TP605.
  - At y = -15.55 it changes to L5, 0.3 mm inside the gap between the VBUS L5/L6 pours'
    edge and R145's PH_W pad.
- **Along the drivers:**
  - L5 is free below the VBUS strip, so the bus runs west at y = -16.48. It passes between
    each phase's switch-node vias (X - 2.35, -15.7) and the driver's SW vias
    (X - 6.65 / X - 5.75, -17.25), 0.075 mm inside the HV clearance on both sides.
  - At each driver it drops on the far side of the exposed pad's GND vias. It comes up in a
    via beside the M3 VDD tie and joins it on L1.
  - L2 and L4 shield the bus from the switch nodes above it.
- **Left:**
  - the brake driver U604 and its caps (M5 brake step);
  - R626, the power LED's resistor at the top-left rim. It will get a thin run with the
    LED and signal routing (M7). Any +5V path there now would cross the LAN9252's fan-out.
- **Checks:** copper DRC clean over the whole lower half; connections 440 down to 434.

### D-040 (M5): +3V3 and +3V3A distribution (2026-12-07)

- **Why a plane for +3V3:** L3 is already crossed by the VBUS_FILT feed (y = 0.3, D-038), U603's
  sense line (D-036), the +5V links (D-039) and the DC-link via row. Point-to-point +3V3 runs to
  the MCU, the comparators and the LAN9252 would wall it off further. A +3V3 pour on L5
  (`P3V3_L5`) covers the MCU, the comparators, U603 and the LAN9252. Each +3V3 pin or cap then
  needs only a via.
  - L5 sits under L4 GND (plane capacitance) and above L6, where the encoder's routing in the
    pocket gets a reference.
  - The outline keeps 0.3-0.35 mm from the VBUS crescent and the VBUS_FILT pours (HV 0.25 mm),
    stays west of the R-19 lanes and below the EtherCAT cable-side voids (y = 19.8).
  - Fed by vias in C613's and C614's +3V3 pads. U603's sense via (D-036) sits inside the plane
    and joins it; the plane's current through that via barrel is about 0.2 A × 1.5 mΩ ≈ 0.3 mV,
    which does not matter for regulation.
  - Already on it: the MCU's corner via (VDD 1/48), new vias for VDD 24 (beside C301), VDD 36
    (on C302's track) and C304 (in its pad), and the comparators' +3V3 vias.
- **+3V3 south of the cap row:** from U205's +3V3 via on L3, crossing the cap row midway between
  two VBUS vias (x = 5.81), to FB601's input (via in its pad) and the FAULT_N pull-up R216.
- **+3V3A** (FB601's output):
  - L1 to R209; L3 east along y = -11.62 through vias in R212's and R214's pads (the comparator
    threshold dividers).
  - North at x = 15.77 between two VBUS vias, past U603's sense line, up to L5 at
    (17.725, -5.45), and north under the MCU's right edge to the VDDA/VREF+ via (16.4, 7.25).
    On L5 the run is a peninsula in the +3V3 plane, which stays one piece.
  - An L5 spine to vias at C306-C309 (C306 is joined to C309 on L1).
  - **U204**: its +3V3A via is boxed in on L3 by the VBUS_FILT via fields (D-036). It is reached
    from the south-west: L3 west along y = -8.4, the one clean corridor across the board between
    the GND_CAPS vias (y = -6.93) and the cap row (y = -10.08), then north at x = -14.11.
  - **Amps U201-U203:** L3 south at x = 5.0 to U202, then along y = -29.45, below the phase wire
    pads' 0.6 mm keep-outs, west to U201 and east to U203.
- **Found and fixed:**
  - The first +3V3A layer-change via sat 0.114 mm from C613's GND pad; the gap between C613's and
    C614's GND pads is too narrow for a via, so it moved below them (0.23 mm).
  - Two amp runs first crossed the J101/J121 wire pads' 0.6 mm rule and a GND via; they were
    taken back and re-routed at y = -29.45.
  - The first U204 run crossed the VBUS_FILT channel's vias; re-routed as above.
- **Left:**
  - the LAN9252's +3V3 pins and caps (M6, vias onto the plane);
  - the right-side LED and pull-up loads (R302-R304, D401, R625, TP606) and the Tag-Connect /
    LAN pull-ups (J301, R404, R407, R413, R414), M7;
  - the encoder pull-up R501;
  - the NTC dividers' +3V3A tops R627 and R628 on the right rim, beyond the R-19 lanes (M7).
- **Checks:** copper DRC clean over the whole board (six parts; the full lower right timed
  out once with the new plane, so it is checked in halves); every pour one region; connections
  434 down to 414.

### D-041 (M5): the brake chopper, routed as placed (Q-020 (a), 2026-12-07)

- **Rating:** brake resistor ≥ 20 Ω, so at most 2.8 A at 56 V (about 157 W peak); PRT-3
  amended in `requirements.md` (Q-020).
- **Current path,** with IPC-2221 capacity at a 20 °C rise (D-020 stackup):
  - **VBUS:** from a DC-link via at (-4.98, -9.88), L3 and L6 at 0.5 mm in parallel down the
    x = -4.925 corridor (about 1.0 A + 3.2 A), into three vias in D603's cathode pad. On L1 a
    1.2 mm link joins the cathode pad to J604 (BR+).
  - **BRAKE_SW:** J605 (BR-) to Q603 on L6 at 0.6 mm (about 3.7 A), into four vias in drain
    bar 5. D603's anode joins the same L6 run through its own vias.
  - **The two drain bars** (pads 3 and 5) are joined on L1 at 0.5 mm (about 3.2 A) round the
    west end of source bar 4. That is the gate end, where EPC's Fig. 13 feeds the drain bars
    (D-030).
  - **Source:** three GND vias in pad 2. Pad 4 joins pad 2 on L1 at 0.4 mm round the east end
    of drain bar 3, where Fig. 13 takes the source current out. The return is the L2/L4
    planes.
- **Why the drain bars are not joined by vias:** bar 3 is 0.62 mm wide with about 0.21 mm to
  its neighbours. A via in it must keep 0.25 mm (HV) from pads 1, 2 and 4, so it can be at most
  0.54 mm across, under the power-via rule's 0.55 mm minimum (`GJD_Via_Power`).
- **Q603 moved 0.02 mm east** (x 3.375 to 3.395 mm, `placement.py`):
  - The west drain link needs 0.25 + 0.5 + 0.25 mm between D603's VBUS pad and the bar ends,
    and that gap was 5 µm short of 1.0 mm. It now has 0.2575 mm on each side.
  - The east side stays outside J121's 0.6 mm exposed-pad keep-out: pad 5 has 0.11 mm to
    spare and the source link 0.13 mm. The source link bends away from the wire pad (45°) to
    keep that margin.
  - The incremental placer moved only Q603; its placement check shows no overlaps.
- **Gate drive:**
  - U604's OUT (pin 5) to R630 (0 Ω) on L1 and L3: BRK_DRV, 14.3 mm at 0.3 mm. R630 was placed
    in Phase 4 west of Q603's gate pad, so the run passes the FET and comes back.
  - R630 to the gate on L1 (about 3.5 mm); from a via at the gate, L6 east to R632 (the 10 kΩ
    gate pull-down) beside the driver.
  - All of it runs over the L2 GND plane: L1 sits 0.092 mm above L2, and L3 lies between L2
    and L4. The loop's area is therefore its length times the layer spacing, not an open loop.
    Even so, driver to gate is about 18 mm. The phase stages' drivers sit beside their FETs.
  - The gate return shares pad 2's vias with the source current. The phase stages have a
    separate Kelvin via; the brake has none. New risk **R-20**, question **Q-021**.
- **+5V and control:**
  - +5V: an L1 track along y = -31.45 to U604's VDD and C620/C621, fed by an L5 extension at
    x = 12.1 from the +5V trunk (D-039). GND vias at U604's GND pins, its caps and R632.
  - BRAKE_PWM: R631's pull-down link along y = -34.75 to U604's IN+. The run to the MCU pin is
    signal routing (M7/M8).
- **Found and fixed:**
  - The BRK_GATE layer-change via at R632 first landed on the +3V3A L3 run at y = -29.45
    (D-040): a short, found by the copper DRC. The via moved 0.45 mm south to (8.35, -30.05).
  - BRK_DRV and BRK_GATE were first drawn at 0.25 and 0.15 mm, under the GATE class's 0.3 mm
    minimum, and were re-routed at 0.3 mm.
  - The connection count showed Q603's drain bar 3 and source bar 4 unjoined; the two links
    above close them.
- **Checks:** copper DRC clean over the whole south band (y = -37 to -14, four parts) and the
  corridor north to the DC-link via row; every pour one region; VBUS, BRAKE_SW, BRK_GATE,
  BRK_DRV and the brake's GND closed; connections 414 down to 393.
- **Left:** BRAKE_PWM to the MCU (M7/M8).

### D-042 (M5): the input protection controller U601 (TPS4800-Q1), 2026-12-07

Layout basis: the TPS4800-Q1 datasheet (SLUSEZ1B) §8.4.1 guideline list, read in TI's HTML
viewer. I did not see its layout-example figure. The list asks for:

- Kelvin connections for the VDS sense pins.
- At least 0.1 µF on VS, with an optional series RC.
- The FETs close to PU/PD, with a short gate loop and a placeholder for a gate resistor.
- A TVS at the input (D601, placed in Phase 4).
- The BST capacitor close to BST and SRC, in a very short loop.
- The controller's grounds tied together, then taken to system ground at one point.

- **New width rule `GJD_W_ProtSense`:** VIN_RAW and SRC_PROT tracks may be 0.2 mm wide
  (0.25 mm preferred); before this the POWER_HC class asked 0.5 mm.
  - The power path of both nets is pour, so the only tracks on them are U601's sense and bias
    taps.
  - U601's pins are 0.3 mm wide at a 0.5 mm pitch, and a pin's neighbours are on other HV
    domains. A track leaving a pin has 0.2 mm left once both 0.25 mm gaps are kept.
  - `check_rules` shows 75 of 75 rules as specified.
- **Placement changes** (`placement.py`; the incremental placer moved nothing else and reports
  no overlaps):
  - R611, Q601's 0 Ω gate resistor, moved onto Q601's gate pin, at (-22.75, 16.15) rotated
    180°, in the 1.1 mm strip between Q601's and U601's courtyards. The PD-to-gate loop drops
    from about 17 mm to about 5 mm.
  - U601 moved 0.05 mm north to make room for R611; C601, R603 and R604 moved with it.
  - **The inrush-slew RC was split across the board.** R610 (10 Ω) and C605 (8.2 nF, GATE_PROT
    to GND) set the 0.5 A inrush. The auto-placer had put R610 beside U601 and C605 about 25 mm
    away, past the EtherCAT cable-side zone. RC_G would have been a long HV run across the
    board's middle.
    - A fit search found no free 0805 spot within 9 mm of R610. Within 13 mm of U601 there
      were only two areas: the strip below Q601, and the input pour west of Q601 at the board
      edge.
    - R610 now stands at (-22.85, 8.85), rotated 270°. Its GATE pad sits 0.05 mm from the
      GATE_PROT via that feeds R612 (Q602's gate). C605 sits beside it at (-24.85, 8.85), and
      RC_G is a 1.3 mm L1 link. The whole RC now sits beside the FET gates.
    - Cost: C605's GND pad and its GND via at (-26.65, 8.85) fall inside the VIN_RAW pour's
      outline, on its south-east flank below the east half of Q601's drain pad.
    - The L1 pour gets two holes (the pad and the via) and the L6 copy one (the via). Both stay
      one region each. The L6 pour and Q601's 16 drain vias carry the input current alongside
      the L1 pour there.
- **Gate drive:**
  - PD (pin 14) runs to R611 on L1 at 0.3 mm under U601's body; R611 to Q601's gate is 0.4 mm.
  - GATE_PROT reaches R612 on L3, from a via at (-22.25, 15.35) to a via at (-22.25, 9.45);
    R612 to Q602's gate is 0.4 mm.
  - PU (pin 15) goes to R609 (100 kΩ) by L1, then L3 at x = -22.2. R609's GATE_PROT end
    rejoins at the via at (-22.25, 15.35) by an L6 lane at x = -19.3.
- **Kelvin sense for the VDS short-circuit trip** (ISCP, measured across Q601):
  - CS- (pin 17) runs L1, then a via, then L3 at x = -22.85, into a via in Q601's source pad 3.
  - CS+ (pin 18) runs L1, then a via, then L3 at x = -24.3, into a via in Q601's drain pad at
    (-25.55, 14.3).
  - Neither track carries load current.
- **VS:**
  - Pin 20 to C601 (100 nF 100 V) on L1, 0.2 mm wide and about 3 mm long.
  - Pin 20 to R601 (100 Ω) under the body and north (about 7.5 mm).
  - R601's VIN_RAW end has its own via at (-23.75, 24.85) and an L6 run at x = -23.75 into the
    same drain-pad via. VS current therefore never flows in the CS+ trace.
  - The first plan, tapping R601 into CS+ on L1, did not fit: R604 and the VS track leave
    0.52 mm, and the tap needs 0.6 mm.
- **VIN_RAW taps:**
  - R602 (UVLO/OV divider top) by a via at (-28.65, 21.45) and L6 into the VIN_RAW L6 pour.
  - R605 (INP top) by a 0.4 mm L1 stub into the L1 pour.
- **SRC and BST:**
  - SRC (pin 13) goes into the SRC_PROT L1 pour and to C604 (22 nF).
  - BST (pin 12) goes by L3 at x = -21.0 to C603 (330 nF). C603's SRC end returns by L3 at
    x = -21.6 to pin 13's track.
  - C603 sits about 5.5 mm north of the pins (Phase 4), so the loop is two parallel L3 runs
    0.6 mm apart, about 6 mm long, between the L2 and L4 planes. That is longer than §8.4.1's
    "very short".
  - U601 switches the FETs only at start-up and on a fault retry, not every PWM cycle, so this
    loop sees a few edges, not 100 kHz. Logged as a deviation, not moved.
- **Controller ground (§8.4.1):** one L1 spine at x = -25.4, in the free 0.9 mm strip west of
  U601's pins, collects:
  - U601's GND (pin 6), and CS_SEL (pin 7) and SCP_TEST (pin 10), which the schematic straps
    to GND.
  - The grounds of the threshold parts: C602 (TMR), R608 (ISCP), R606 (INP bottom) and R604
    (OV bottom).

  One GND via at (-25.4, 18.05) takes the spine to the L2/L4 planes. The decoupling caps C601,
  C604 and C605 have their own GND vias by their pads.
- **Found and fixed:**
  - C603's SRC via moved 0.15 mm north to (-21.6, 22.5), so the VS track below it keeps 0.25 mm.
  - R601's via first landed 0.1 mm from R607's +3V3 pad. At (-23.75, 24.85), 0.55 mm across,
    it keeps 0.256 mm to R607 and to TP604.
  - C601's GND via first landed 0.225 mm from U601's VS pin (HV rule 0.25 mm). It moved to
    y = 22.48, which gives 0.255 mm.
  - 32 zero-length stubs left by the router were removed.
- **Checks:**
  - Copper DRC over x = -34 to -14, y = 5 to 31 (four boxes, 303 objects, 20,486 pairs): no
    violations.
  - Every pour is one region after a full repour.
  - VS_TPS, VIN_RAW, SRC_PROT, GATE_PROT, G_Q601, G_Q602, PU_TPS, BST_TPS, RC_G and U601's
    grounds are closed.
  - Connections went from 393 to 364.
- **Left:** U601's low-voltage nets (EN_UV, OV_SNS, INP_TPS, PWR_FLT_GD, PWR_FLT_N, ISCP, TMR)
  for the M8 Situs pass; R607's +3V3 pull-up for M7.

### D-043 (M6): EtherCAT (2026-12-07)

Layout basis: Microchip's LAN9252 routing checklist (RC614955 Rev A), read from the PDF saved in
Phase 2. The pair rules come from Phase 3: 100 Ω stripline on L3 (ECAT-4), L1 for breakout only,
0.5 mm intra-pair skew (ECAT-5), and the cable side on L1 only (D-022).

- **(1/n) Exposed-pad vias:** the checklist's 36 vias in a 6 × 6 grid at 1.0 mm pitch under
  U401's 6.1 mm pad. They are 0.55 mm across with 0.3 mm holes, and are filled and capped, so
  the 3 × 3 paste windows may sit over them (JLCPCB fills and caps via-in-pad by default on six
  layers; same as D-032).
  - The L5 +3V3 plane under the chip is now perforated, with 0.15 mm webs between the holes.
    It stays one region; the VDDIO pins reach it through vias at the package edge.
  - Copper DRC over the pad: no violations after the repour.
- **Found while planning the pairs:**
  - **Port A needs a P/N crossing.** On port A (TX-A to T401, RX-A to T402) the PHY pins put P
    west of N. Every approach to the transformer's left-edge pads needs P on the other side,
    so each port-A pair crosses once, inside its L3 section; port B needs none.
    - Swapping P and N in the schematic is not used. The LAN9252 datasheet lists automatic
      polarity correction, but its register map ties it to 10BASE-T (p.1, p.167), so a
      100BASE-TX swap would rest on an unverified claim.
  - **The strip is full.** Between the pad row's tips (y = 18.375) and the cable-side zone
    (y = 19.8) there is 1.4 mm. In that strip Phase 4 left R410 (LINK1 strap), R401 (RBIAS) and
    R409 (LINK0 strap), directly over the pair pins.
    - A fit search with the keep-outs honoured found no free 0402 spot within 5 mm of the
      LINK pins, beside the LED resistors R411/R412, or within 12 mm of (12, 18).
    - The strip is therefore laid out around them, with the vias it needs in the inner-layer
      column between the two zones (x = -2.6 to 2.6).
- **(2/n) PHY strip and the four pairs, PHY to transformer** (approved: parts into the band
  between the zones, all four pairs on L3):
  - **Method:** an offline planner (`tools/pcb/m6_strip/`) checks every planned via and track
    against a dump of the board with the board's clearance rules, the 2 mm barrier and the
    inner-layer voids. One script then placed the 66 tracks and 23 vias. This keeps Altium calls
    few (each one brings its window to the front).
  - **Parts moved** (`placement.py`):
    - R401 (RBIAS) stands in the band at (0.25, 20.3), turned 180°, so its RBIAS pad sits right
      over pin 57. Nothing is routed under it.
    - R409/R410 (the CHIP_MODE straps, 10 kΩ, sampled only at reset) moved to the only free
      0402 spots in reach, at (-0.1, 6.525) and (-2.45, 6.525) below the chip. Their LINK nets
      reach them on L6 (next step).
    - The first try at y = 6.55 pushed C410, C414 and R215 off their spots, so it was refused.
      Moved down 0.025 mm, the straps sit 0.025 mm from L601, C414 and C410, and the placer
      moved only these three parts.
  - **Pairs:**
    - Each pin drops to L3 at a staggered via: two rows at y = 18.75 and 19.15, 0.45 mm vias,
      at least 0.6 mm apart.
    - The L3 lanes run in the strip below the zones' voids: port B TX at y = 18.6/18.95,
      port B RX at 17.85/18.2, port A RX at 17.95/18.3.
    - The pairs come back up at vias at y = 19.4, south of the transformer pads. Each pair's two
      transition vias sit on whichever sides its P and N pads need, so port A's polarity
      needs no extra crossing.
    - TX-A, the shortest pair (about 4 mm), stays on L1. Its N line hops under P on L3
      through two vias.
  - **Supply and signal escapes:**
    - VDD33TXRX2 (pin 64) runs on L1 straight to T403's centre-tap pad 5, with a via.
    - VDD12TX (pins 59, 56), VDD33BIAS (58) and VDD33TXRX1 (51) each get a via for their L6
      mini-planes (next step).
    - ECAT_CS_N (50) and LAN_GP3 (49) get escape vias east of the corner.
    - R401's GND pad links to R460's GND pad, which gets two filled vias; it had none.
  - **New rules:**
    - `GJD_Clr_ISO_xfmr_<T>_a/b` (8 rules): copper that lands on a transformer's pads keeps
      1.5 mm, not 2 mm, from the same transformer's other-side pads.
      - The SM453229's own pads sit 1.535 mm apart (pad 2 to pad 3) and 1.61 mm (pad 5 to
        pad 6), so any track on pad 2 or pad 5 is under 2 mm from its own cable-side pads.
      - The part's spacing is what holds the 1500 VAC barrier (Q-012). Every other pair of
        nets still keeps 2 mm.
    - `GJD_W_LANSupply`: the LAN9252's supply nets may be 0.2 mm wide (0.3 mm preferred).
      - Their 0.3 mm pins at 0.5 mm pitch, between the pair vias, leave 0.2 mm for an escape.
      - Each escape is under 1.5 mm long into a via. The largest load is the TX drivers'
        82 mA for both ports.
    - `check_rules`: 84 of 84 rules as specified.
  - **Checks:**
    - Copper DRC over the strip (three boxes, x = -17.2 to 12.5, y = 16.8 to 22.3) and the
      strap row: no violations.
    - Every pour is one region.
    - Connections went from 364 to 351. RBIAS is closed, and the PHY nets' only open
      connections are the eight pull-up stubs (Q-023).

- **(3/n) The eight pull-up stubs** (Q-023 (a): routed as placed, P and N matched):
  - **Why it needed more than a route:**
    - On each port the RX pair's transformer-end transitions sit between the TX pair's
      copper and the pull-ups, and RXNB's and RXNA's own transitions sit behind RXPB's and
      RXPA's.
    - L3 alone cannot cross them, and the top layer has no room.
    - My M5 GATE_PROT branch for U601 (to R609) ran on L6 right under R441.
  - **Two changes:**
    - `GJD_Layers_ECAT` now allows L6 for the PHY nets, for these stubs. The pairs themselves
      run on L3 with L1 breakouts, as built in (2/n).
    - U601's GATE_PROT north branch moved from L6 to L3 on the same path. It is a 100 kΩ
      pull-up path, so its layer does not matter electrically.
  - **Method:** a small rule-aware maze router (`tools/pcb/m6_strip/maze.py`). It runs grid A*
    on L1, L3 and L6 with 45° moves and vias. Each net's free space comes from the board's
    clearance rules, including:
    - the 2 mm barrier and its 1.5 mm transformer exception;
    - 0.25 mm to HV copper;
    - the inner-layer voids;
    - keep-outs for J301's Tag-Connect contact field and for U401's body inside its pad ring.
  - **Routing order:** TX before RX on each port. That gave the most even P/N stubs.
    - Port B stubs: 15.9 and 16.7 mm (TX), 8.9 and 9.8 mm (RX).
    - Port A stubs: 24.7 and 24.5 mm (TX), 14.4 and 14.9 mm (RX).
  - **Matching (ECAT-5):** meanders were added to the shorter stub, so P and N see the same
    termination branch:
    - RXPA: +7.05 mm on L3;
    - TXNB: +0.72 mm on L6;
    - RXNB: +1.10 mm on L1.

    Altium's own net lengths:

    | Pair | P / N (mm) | Difference |
    |---|---|---|
    | TX-A | 29.53 / 29.74 | 0.21 mm |
    | RX-A | 28.729 / 28.727 | 0.002 mm |
    | TX-B | 25.163 / 25.167 | 0.004 mm |
    | RX-B | 27.536 / 27.536 | 0 |

  - **Vias:** four stubs end in a filled via inside their resistor's pad (via-in-pad, as
    D-032).
  - **Checks:**
    - Copper DRC over both edges (x = -22.5 to -8, y = 15 to 28.2, and x = 1 to 26,
      y = 14.5 to 31): no violations.
    - Every pour is one region.
    - `check_rules`: 84 of 84.
    - Connections went from 351 to 343. No PHY or GATE_PROT connection is left open.
  - **Left for M9:** the pairs' "max uncoupled length" check (3 mm) will count these stubs,
    since a stub's P and N go to different resistors. They are termination branches, not the
    signal path, so expect waivers there.

- **(4/n) VDDCR, the LAN9252's 1.2 V core** (Microchip RC614955: VDDCR pins 6, 24 and 38 go,
  with heavy traces and multiple vias, to their caps and into a solid plane):
  - **Plane:** `VDDCR_L3`, a solid pour on L3 under the chip and its caps (x = -6.6 to 6.9,
    y = 6.7 to 17.3). It sits between the L2 and L4 GND planes, stops 0.5 mm short of the PHY
    pairs' L3 lanes, and pours as one region around the 36 exposed-pad vias.
  - **Pins to caps on L1** (0.3 mm):
    - pin 6 to C407 (470 pF): 1.2 mm;
    - pin 24 to C414 (10 nF): 0.8 mm;
    - pin 38 to C415 (10 nF): 2.0 mm.
  - **Vias:** each cap's VDDCR pad has a filled via into the plane, and so do FB404's input
    (the bead to VDD12TX) and C406. Each cap's GND pad has a 0.55 mm GND via in the pad.
  - **C406** (1 µF bulk) had waited in the lower-left pocket since Phase 4. It now sits beside
    U401's bottom-left corner at (-5.2, 7.45), on the plane, 0.05 mm from C410's courtyard. The
    placer moved nothing else.
  - **Routing:** the same rule-aware router and offline checker (`tools/pcb/m6_strip/lan_route.py`).
    It models the VBUS_FILT bus pours on L5/L6 west of the chip as obstacles, so no LAN copper
    cuts them.
  - **Checks:**
    - Copper DRC over the chip and its caps: no violations.
    - VDDCR is fully connected.
    - Connections went from 343 to 332.

- **(5/n) VDD12TX, VDD33BIAS and OSCVDD12** with their caps (RC614955: each supply into its
  mini-plane or trace through its bead, each decoupling cap with a short connection to its pin
  and a via to each plane):
  - **VDD33BIAS** (pin 58): its via drops on L6 and runs east at y = 17.2 to C420 (10 nF). It
    continues down the east side on L6 to FB403's output and C404 (1 µF).
  - **VDD12TX** (pins 56, 59), all 0.3 mm except one 0.2 mm branch:
    - The two pin vias join on L6 just above BIAS's via.
    - The east branch runs at y = 17.9 on L6 to C416. From there it goes down L1 to FB404's
      output (the bead from VDDCR) and C405 (1 µF).
    - The west branch, 0.2 mm (the LAN-supply minimum, `GJD_W_LANSupply`), squeezes past the
      RXPB via and runs to C417.
  - **OSCVDD12:** pin 3 to C421 on L1.
  - **GND:** each cap's GND pad has a 0.55 mm GND via, in the pad where it fits.
  - **Routing:** the router took waypoints (lanes) for BIAS and VDD12TX. BIAS's via sits
    between VDD12TX's two pin vias, and unguided routing boxed one of them in.
  - **Found and fixed before placing:**
    - The task runner let a route start on any layer of the copper it joins, and it counted
      waypoints as copper.
    - The first generated script therefore had legs joined without a via. I caught it on
      reading the script; it never reached the board.
    - The fix keeps each piece of copper's own layers, and waypoints are targets only.
  - **Checks:**
    - Copper DRC over the chip area (x = -9.5 to 9.2, y = 6.2 to 20, 354 objects): no
      violations.
    - Every pour is one region.
    - VDDCR, VDD12TX, VDD33BIAS and OSCVDD12 are closed.
    - Connections went from 332 to 317.

- **(6/n) +3V3 and GND around the LAN9252, and the oscillator corner** (RC614955: each VDDIO /
  VDD33 cap with a short connection to its pin and a via to each plane):
  - **+3V3 pins to their caps on L1** (0.3 mm, lengths from the pin's centre): pin 14 to C409
    1.8 mm, pin 20 to C410 1.2 mm, pin 32 to C411 1.2 mm, pin 37 to C412 1.4 mm, pin 47 to
    C413 1.4 mm, pin 5 to C408 3.4 mm (by hand, below). The oscillator's supply pad (Y401-4)
    runs 2.9 mm to C422.
  - **+3V3 vias to the L5 plane (0.45 mm):**
    - Who gets one: each cap above, C424, the bulk cap C401, the three beads' inputs (FB401-403)
      and pin 7, which has no cap of its own.
    - Where: in the pad where a via fits, otherwise beside it on a short stub.
  - **GND:**
    - Each cap's GND pad gets a 0.55 mm GND via, in the pad where it fits.
    - C408's GND pad sits over the VBUS_FILT pours on L5/L6, where a GND via cannot keep the
      0.25 mm HV gap. It joins C407's GND via through a 1.25 mm L1 link instead.
    - C401's GND pad sits over the same pours. Its via is beside it, 2 mm away at (-6.35, 7.8).
  - **U401's GND pins** (4, 8, 9, 10 and 41) run straight under the body into the exposed pad,
    each a 0.25 mm stub 1.45 mm long from the pin's centre. The exposed pad already has 36
    vias.
  - **The oscillator corner** (Y401, C408, C421, between U401 pins 1-5 and the VBUS_FILT pours):
    - **Y401's GND pad** is inside the band of the PHY pairs' L3 lanes. Its via went beside it,
      between the oscillator and U401 pins 1-2, at (-5.45, 17.35).
    - **ECAT_CLK** therefore runs round the oscillator's north side on L1: 4.7 mm, 0.2 mm wide.
      It is over L2 GND all the way, since the cable-side voids start at y = 19.8.
    - **C408 had no way to pin 5 and no via spot.**
      - The pin-to-cap lane between Y401 (bottom edge y = 16.3) and C407 with its VDDCR via
        (top y = 15.25) is 1.05 mm.
      - OSCVDD12 (0.3 mm, from 5/n) and a 0.3 mm +3V3 trace need exactly that, with no
        margin.
      - A via in C408's +3V3 pad would sit over the VBUS_FILT pours.
    - **Fix:** OSCVDD12 was re-laid on L1 at 0.2 mm, the `GJD_W_LANSupply` minimum. It now
      hugs Y401 at 0.17 mm and is 4.8 mm long (4.4 mm before).
      - Pin 5's +3V3 trace runs in the freed lane at y = 15.59, 0.19 mm from each side.
      - C408's +3V3 via sits on that trace beside the cap, 0.275 mm from the VBUS_FILT L5/L6
        pours (rule 0.25 mm).
    - **Considered and dropped:** moving OSCVDD12 to L6 through two vias. That puts two vias
      and a longer return loop (L6 over the L5 +3V3 plane) into the oscillator supply's
      decoupling. A narrower trace on L1 costs less.
    - **OSC_OE's via is reserved** in Y401-1's pad. That pad is boxed in on L1 by the other three
      oscillator pads, OSCVDD12 and U401's pins. The net goes to R402, 10 mm west, on L6 in M7.
  - **Router changes** (`tools/pcb/m6_strip/`):
    - New tasks: delete (a net's tracks in a box, in the model and in the script), fixed
      tracks and fixed vias.
    - The grid sits on 0.05 mm multiples, so a waypoint is one cell and legs meet exactly
      there.
    - A route leaves a pad from its centre line. Before, some stubs ran up to 0.15 mm off
      centre and passed the neighbouring pin at exactly 0.15 mm.
  - **Found and fixed before placing:** dropping a keep-out (the U401 body, for the GND pin
    stubs) shifted the offline checker's start index by one.
    - So the first new object after it was never checked: here, the hand-laid OSCVDD12 trace.
    - I saw it because the plot drew that trace as existing copper.
    - Fixed, and confirmed by nudging the trace into Y401: the checker then reported both
      pads.
    - (4/n) and (5/n) did not drop a keep-out, so they were not affected.
  - **Checks:**
    - Offline checker: 0 violations.
    - Board script: 4 OSCVDD12 tracks removed, 48 tracks and 23 vias added.
    - The 9 pours in the area repoured as one region each.
    - Copper DRC over x = -12.5 to 12.8, y = 6.5 to 19.6 (493 objects): no violations.
    - ECAT_CLK and OSCVDD12 are closed.
    - Connections went from 317 to 282.
  - **Still open near the chip:**
    - OSC_OE and R402's +3V3 (M7).
    - The VDD33TXRX caps' GND pads: C402, C403, C418, C419, C425, C427 ((7/n)).
    - The LINK straps R409 and R410 (with LINK0/1).
    - R405, R406 and C423, on ECAT_SYNC0/1 and ECAT_RST_N (M7).

- **(7/n) VDD33TXRX1/2 mini-planes on L5** (RC614955: each PHY supply goes from +3V3 through
  its bead into a mini-plane, which can be internal; caps short to the plane; the bulk cap
  straight into it):
  - **The planes** (`VDD33TXRX1_L5`, `VDD33TXRX2_L5`) are carved out of `P3V3_L5`. That pour
    was re-outlined to stay 0.3 mm clear of both.
    - **Port A:**
      - A band under the cable-side void: x = 2.3 to 24.3, y = 17.4 to 19.6.
      - A tab down to C418 (pin 51's cap).
      - A corridor between zone A and J301's contact field (x = 17.9 to 19.6), up to the
        pull-ups R420/R421 at y = 30.
    - **Port B:**
      - A band: x = -19.7 to -3.4, y = 17.95 to 19.6.
      - A tab south of the port-B L3 lanes for FB402 and C403.
      - A corridor west of zone B (x = -19.7 to -17.75) to the pull-ups R440-R443.
    - All three pours are one region each. Every +3V3 and VDD33TXRX via lands inside its own
      net's outline (checked offline before placing).
  - **Pin 51 had only L5 left.** Its via from (2/n) is boxed in on three layers:
    - L1: the TXNA, ECAT_CS_N and TXPA escapes;
    - L3: the lanes;
    - L6: the TXNA stub and the VDD12TX lane.
    - FB401's +3V3 input via sat in the one pocket between pin 51 and the rest of the net.
  - **FB401 turned 180° in place** (`placement.py` MANUAL; the placer moved nothing else):
    - Its output now faces pin 51. The (6/n) pocket via and its stub moved from +3V3 to
      VDD33TXRX1.
    - The +3V3 input via (9.55, 18.8) sits on a 0.5 mm P3V3 finger, and the plane bridges north
      of it.
  - **Port A connections:**
    - Vias into the plane: C402, C425, T401-5 (TX-A centre tap), C418 (in its pad, on the tab)
      and the pull-ups' pads 2 (R420-R423, through short L1 stubs where needed).
    - T402-5 (RX-A centre tap) joins C425 on L1, 1.45 mm.
  - **T402-5 was fenced in** by the TXPA pull-up stub from (3/n). The stub ran on L1 along
    y = 19.65 right under the pad, then north-east beside it. The ISO keep-out lies north and the
    pad itself is in the void.
    - The stub now drops to L6 at (12.75, 17.75). It passes south and east of TXNA's L6 run and
      via, and comes back to L1 at (18.05, 22.0), north-west of TXNA's diagonal.
    - TXNA got a 0.37 mm bump on its L1 run west of J301. TXPA/TXNA are now 30.47/30.47 mm (rule
      0.5 mm; they were 29.53/29.74).
  - **Port B connections:**
    - FB402's output joins C427 and C419 on L1. FB402 and C403 each have a via into the plane's
      tab.
    - T404-5 (RX-B centre tap) has its via at (-12.95, 19.4).
    - The pull-ups R440-R443 have vias in the corridor.
    - Pin 64 and T403-5 reach the plane through their (2/n) via at the band's east end.
  - **New rule `GJD_Poly_LANPlanes`:** direct connect for the VDD33TXRX1/2 vias. With the
    default 0.25 mm relief, the gaps round the vias in the narrow sections cut the copper into
    pieces joined only through spokes. `check_rules`: 85/85.
  - **The first port-A pour came out in two pieces.**
    - The bridge met the main plane at x = 10.2, where RXNA's via left a 0.11 mm neck. Altium
      removes necks under 0.127 mm.
    - The notch for the P3V3 finger now ends at x = 10.0, and the plane pours as one piece.
  - **Found by DRC after placing, and fixed:**
    - Two errors on the rerouted TXPA stub:
      - Its L6-to-L1 via was 1.975 mm from T402-6 (ISO, rule 2.0).
      - Its L6 diagonal was 0.03 mm from zone A's corner (rule 0.15).
    - The via moved to x = 18.05 and the diagonal shifted east; DRC is clean.
    - My offline checker had missed both, for two reasons:
      - Delete and move tasks reset its start index. So new copper placed before a later
        delete was never checked: the same class of bug as in (6/n).
      - It held only vias and L3 copper to the voided zones.
    - Both are fixed. Re-run on the placed plan, the checker reports exactly those two errors.
  - **Left open:** C427's and C419's GND pads (port B).
    - Both sit in the via shadow of the port-B L3 lanes: no via fits between y = 17.35 and
      18.65.
    - On L1 they are boxed in by the TXPB stub, C422's +3V3 trace and the bead/cap links.
    - Next: re-place the two caps.
  - **Checks:**
    - Copper DRC, no violations, over x = 2 to 13, y = 13 to 20 (146 objects); x = 13 to 26,
      y = 13 to 31 (152); and x = -21 to -2, y = 15 to 28 (248).
    - All 11 pours in the area are one region each.
    - VDD33TXRX1, VDD33TXRX2 and TXPA/TXNA are closed.
    - Connections went from 282 to 258.

- **(8/n) GND for C427 and C419** (port B; left open in 7/n). Neither cap had to move: each GND
  pad reaches an existing GND via on L1, 0.25 mm wide.
  - **C427** (22 nF, RX-B centre tap): 2.15 mm south to C403's in-pad GND via. It threads the
    0.55 mm between the plane vias of C403 and FB402.
  - **C419** (10 nF, pin 64): 2.51 mm east to Y401-2, the oscillator's GND pad with its via. It
    runs under the oscillator between its pads (Y401-3/Y401-4 on one side, Y401-1/Y401-2 on the
    other), 0.175 mm from each.
  - **Checks:**
    - Copper DRC over x = -14 to -5, y = 15.5 to 19.5 (79 objects): no violations.
    - Connections went from 258 to 256.
    - Every LAN9252 supply and decoupling pad is now connected. The GND pad still open in that
      area is D602's (power protection), for the M9 GND-via pass.

- **(9/n) U401's top-right corner: LINK0/LINK1 to their straps, and escapes for LAN_GP3 and
  ECAT_CS_N.**
  - **The problem:** pins 48 (LINK0), 49 (LAN_GP3) and 50 (ECAT_CS_N) sat in a sealed pocket.
    - On L1: pin 47's +3V3 trace (6/n), C416, and VDD12TX's run from C416 to FB404 at
      x = 6.65 (5/n).
    - On L6: the VDD12TX and VDD33BIAS lanes (5/n) and the TXNA pull-up stub (3/n).
    - On L3: the PHY lanes (2/n).
    - LAN_GP3's and ECAT_CS_N's escape vias from (2/n) sat in a region that L3 and L6 close off,
      so M7 could not have routed on from them. LINK0's pin had no via spot at all.
  - **The fix:**
    - VDD12TX's C416-to-FB404 link moved off the pocket's east side: L6 at x = 8.95, then a via
      and L1 into FB404's output, 8.9 mm.
    - VDD33BIAS's L6 lane now ends on C420's other via (7.625, 16.88). The via at (7.175, 17.15)
      had narrowed the gap between C413 and C420 to 0.725 mm.
    - LAN_GP3 and ECAT_CS_N leave the top row as a pair. They cross the pocket between C413 and
      C416 and run down the 0.9 mm gap between C413 and C420 (gaps 0.157-0.2 mm), to escape vias
      at (6.47, 15.65) and (7.15, 15.65) below the L6 lanes. M7 routes on from there; the
      planner confirmed both still reach RN401 and the MCU side.
    - LINK0 drops into a filled via in the 0.975 mm ring between the pin tips and the 6.1 mm
      exposed pad, at (3.54, 16.65): 0.26 mm from the pins, 0.275 mm from the pad. It is the
      corner's only via spot.
    - **R409 and R410 swapped spots** (`placement.py`; both 10 kΩ straps with nothing routed on
      them; the placer moved nothing else). LINK0 leaves the corner inside LINK1, so its strap
      must be the western one, or the two runs cross on L6.
    - LINK0 and LINK1 run side by side on L6, east of the exposed pad's via field (kept clear),
      to their straps: 12.8 and 12.0 mm.
  - **Left for M7:**
    - The LED branches, LINK0 to R411 and LINK1 to R412. As placed they would be 29-33 mm L6
      diagonals across the MCU side; R411 sits in the north-east corner while its LED is at the
      south-east edge, so re-place it first.
    - LAN_GP3 on to RN401, and ECAT_CS_N on to the MCU.
  - **Checks:**
    - Copper DRC over x = 2.5 to 10, y = 9 to 19.5 (161 objects) and x = -4 to 5, y = 5.5 to 11
      (67): no violations.
    - The pours in the area are one region each.
    - Offline connectivity (`conn_check.py`): VDD12TX and VDD33BIAS are each one piece. LINK0/1
      join pin to strap; only the M7 legs are open.
  - **Found: Altium's ratsnest went stale for the six nets** (LINK0/1, LAN_GP3, ECAT_CS_N,
    VDD12TX, VDD33BIAS).
    - After the script removed two vias and moved two parts that were ends of ratsnest lines,
      the lines kept their old ends. They survived a save and reload.
    - Neither `PCB:UpdateConnectivity` nor per-net invalidation regenerated them.
    - I removed the stale lines rather than leave lines that point at the swapped straps. The
      six nets now show no lines at all, including their open M7 legs.
    - The copper was checked offline. The un-routed-net DRC in M9 is the check that has to
      confirm them.
    - The batch DRC tried here stopped at Altium's 500-violation limit (silk-to-mask 314,
      annular ring 141, board edge 45, all M9 items) before reaching that rule.
    - Connection count: 249, but it excludes the six nets' open legs.

### D-044 (M6): cable-side pin order, schematic change (Q-024 (a), 2026-12-07)

- **Why:** the cable side has copper on L1 only, and as drawn it needed two crossings there
  (Q-024).
- **Choke windings swapped on all four SRF2012A chokes** (L401-L404):
  - The P line now runs on pins 4-3 and the N line on pins 1-2.
  - The datasheet (REV. 06/24, p.1, recorded in
    `docs/part_verification/phase2/SRF2012A-801Y_pins.csv`) shows line 1 as pins 1-2 and line 2
    as pins 4-3. The polarity dots are on pins 1 and 4, both on the transformer side.
  - Both lines still enter at a dotted pin on the transformer side, and the two windings are
    identical, so the choke's common-mode and differential behaviour does not change. This
    closes Q-024's UNVERIFIED point.
- **J401 (EtherCAT IN) now has the mirror of J402's pinout:** 1 RX+, 2 RX-, 3 TX+, 4 TX-.
  This replaces D-016's single order for the IN connector; J402 (OUT) keeps 1 TX+, 2 TX-,
  3 RX+, 4 RX-.
  - A straight 1:1 cable from one board's OUT to the next board's IN now joins TX to RX
    without relying on HP Auto-MDIX.
  - A cable to a master or test PC needs the matching order (documentation for bring-up).
- **How it was made:**
  - In place on `04_EtherCAT.SchDoc`: 20 net labels renamed in one undo step, and J401's
    description updated. The generator was not re-run (see the Phase 2 caveat on unique IDs).
  - `tools/schgen/sheet_04_ethercat.py` was updated to match.
  - The same 20 pad nets were set on the board. The cable side had no copper yet.
- **Checks:**
  - ERC: 0 errors (64 warnings, none on these nets).
  - `preview_eco` before the board edit listed exactly those 20 pin-net changes. Afterwards it
    lists no differences of the kinds compared.

### D-045 (M6 10/n): the cable side, with the Bob-Smith crossings on L6 (Q-025 (a), 2026-12-07)

- **Why:** after D-044 the eight cable-side pairs fit on L1, but the Bob-Smith network needs two
  crossings per port (Q-025). The answer (a) lets only the six Bob-Smith nets use L6 inside the
  zones.
- **Rules** (`tools/pcb/rules.py`; 88 generated, 88 on the board, 0 differences):
  - `GJD_Layers_BobSmith`: `TXA_CT2`, `RXA_CT2`, `BS_A`, `TXB_CT2`, `RXB_CT2`, `BS_B` route on L1
    and L6 only.
  - `GJD_Clr_ISO_slots`: ISO copper keeps 0.25 mm (hole clearance) from C426/C428's non-plated
    slots, not the 2 mm barrier. The slots have no net and are not copper on either side.
  - `GJD_Clr_ISO_keepouts` (priority 1): ISO copper keeps 0.15 mm from keep-out regions. The
    barrier rules (`GJD_Clr_ISO_a/b`, ISO vs *All*) also measured against the zone keep-outs,
    which are not copper. Without this rule every Bob-Smith via and L6 link failed at 2 mm.
- **Zone keep-outs with openings** (`board_features.pas` section 3, now generated by
  `tools/pcb/zone_keepouts.py`):
  - L2-L5 open in a 0.9 mm square round each of the eight Bob-Smith vias (0.225 mm of keep-out
    clearance round the 0.45 mm via).
  - L6 also opens in a 0.7 mm channel along each of the four L6 links (0.2 mm each side of the
    0.3 mm track).
  - Altium regions have no holes, so each layer's keep-out is cut into hole-free pieces by
    vertical lines through the openings: 9 pieces on each of L2-L5 and 7 on L6, 43 in all. The
    script checks that the pieces tile the keep-out exactly and that every opening is at least
    0.3 mm inside its zone. No plane can reach an opening: each is closed off by keep-out, and an
    ISO via needs 2 mm from GND copper anyway.
- **Footprint fix: T401-T404 pads 3 and 4 now overlap.**
  - The SM453229's cable winding is two halves (6-4 and 3-7). Bourns joins them on the board:
    "joining pins 3 and 4 forms the second centre tap" (`D_ethercat.md`). The land pattern draws
    pads 3 and 4 as one 0.90 x 0.77 mm block.
  - In mils the two 0.385 mm pads at 0.385 mm pitch came out 0.001 mil apart, so Altium saw two
    pads that do not touch.
  - No track can join them either: copper on pad 3 is under 2 mm from the chip-side pair's
    copper on pad 2 (pad 2 to pad 3 is 1.535 mm).
  - Pads 3 and 4 are now 0.39 mm tall at y = 1.04 / 1.42 mm and overlap by 0.01 mm. The block's
    outer edges and width are unchanged. Changed in the land data
    (`phase4/D_magnetics_connectors.json`), the spec, the library and the 16 placed pads.
  - Every centre-tap track therefore starts on pad 4 (y >= 22.95 mm).
- **Pairs** (0.15 mm, 0.2 mm gap where coupled; all on L1):
  - Transformer to choke: each pair leaves pins 6/7 eastward and wraps round the choke's south
    and west sides into its west pins (P on 4, N on 1). N is the outer track.
  - TX-A's and RX-B's CP leave pin 6 by a 45° chamfer: a square corner came 1.77-1.99 mm from
    the neighbouring transformer's chip-side pad 2. Each also carries a 0.3 mm bump under its
    choke's body, so pad centre to pad centre their skew is about 0.03 mm instead of 0.57 mm.
  - Choke to connector: the choke's lower pin (+) passes east of the upper pin and is the outer
    track to the connector's farther pin. Port A's TX- and port B's RX- carry a U-shaped
    meander (2.5-2.7 mm) and port B's TX- a 0.45 mm bump, to match their + tracks.
- **Bob-Smith network:**
  - Port A: `RXA_CT2` on L1 (T402-4 to R425-2, 0.2 mm). `TXA_CT2` crosses the TX pair on L6
    (T401-4, via (4.45, 23.45), via in R424-2's pad). `BS_A` joins R424-1 and R425-1 on L1 and
    crosses TX out on L6 (via in R425-1's pad, via in C426-2's pad).
  - Port B: `TXB_CT2` on L1 (T403-4 to R444-2). `RXB_CT2` runs up the west side of the RX-B pair
    on L1 (0.2 mm, 2.035 mm from `RXNB`'s L1 run at x = -17.55), then crosses the RX pair and RX
    out on L6. `BS_B` joins R444-1 and R445-1 on L1 and crosses the TX pair and TX out on L6
    into C428-2's pad.
  - Links 0.3 mm; vias 0.45/0.2 mm, filled where in a pad.
- **Re-placed:** R444 and R445 to (-10.28, 24.35) and (-10.28, 25.8): 0.1 mm north so RX-B's
  CP passes under R444, and 0.02 mm east so RX out's + track fits between L404 and the
  resistors. Courtyards fit (placer: 313 placed, 0 unplaced). Port A's R424/R425 stay.
- **Chip-side changes for the 2 mm barrier:**
  - The four pin-5 (chip centre tap) links now start at their pad's lower edge (y = 19.92), so
    their copper is 2.02-2.05 mm from the CP tracks leaving pin 6. Each pad keeps its 1.5 mm
    transformer exemption.
  - TXPA's pull-up stub (D-043 (7/n)) moved east: its via from (18.05, 22.0) to (18.45, 22.0),
    its L1 run from x = 17.9 to 18.25. It is now 2.05 mm from RX-A's CP at x = 16.05.
  - TXPA grew 0.566 mm, so TXNA's bump deepens from 0.366 mm to 0.649 mm. Both are 31.037 mm.
- **Checks:**
  - Offline plan (`m6_strip/lan_route.py` with `task_10.py`): 0 violations. The planner now
    models the openings, the slot rule and both directions of the transformer rule.
  - Copper DRC on the board (`check_objects_drc`) in four boxes covering both cable sides
    (x -20.5 to 20.5, y 17 to 30.5): no violations. All 33 pours repour as one region each.
  - Offline connectivity on a fresh board dump: each of the 16 pair nets and the six Bob-Smith
    nets is one piece, each centre tap joining pads 3 and 4 of its transformer.
  - Routed lengths (mm, P / N): TXA 6.904 / 6.762, RXA 6.625 / 6.842, TXB 7.535 / 7.862,
    RXB 7.240 / 7.062, IN_TX 3.888 / 3.860, IN_RX 5.938 / 5.675, OUT_TX 6.088 / 6.125,
    OUT_RX 4.088 / 4.080. Largest difference 0.327 mm (TXB), within 0.5 mm.
  - **Not yet checked:** the diff-pair rule's 3 mm maximum uncoupled length. Near the pins and
    the meanders the pairs run apart by design; the batch DRC in M9 will report it.
- Figure: `docs/figures/p5_m6_cable_side.png`.

### M6 summary (2026-12-07)

- **Done:** the LAN9252's exposed pad, strip and supplies (D-043 (1/n)-(9/n)), the four PHY pairs
  and their pull-up stubs, and both ports' cable sides with the Bob-Smith network (D-044,
  D-045). All twelve pairs meet the 0.5 mm match (worst 0.33 mm, TX-B cable side).
- **Commits:** a6d03ad, 0b42dd5, b57e84a, 18b79e4, 77afed4, 320878a, ea28416, 58fd6e6,
  3520155, 95062ed (D-044), 28f6beb (rules), 1b9c76a (D-045).
- **Tools:** `tools/pcb/m6_strip/` (offline planner, task files, dumps; `README.md` there) and
  `tools/pcb/zone_keepouts.py` (the cable-side keep-outs).
- **Carried to M7** (signals, not EtherCAT copper):
  - LINK0 → R411 and LINK1 → R412, the link-LED branches (R411 is re-placed first: it sits
    north-east, its LED south-east);
  - LAN_GP3 from its escape via (6.47, 15.65) to RN401-4; ECAT_CS_N from (7.15, 15.65) to the
    MCU and TP307; OSC_OE from Y401-1's via to R402;
  - the GND pads of R405, R406 and C423.
- **For M9:** the diff-pair rule's 3 mm maximum uncoupled length (pull-up stubs and the
  cable side's pin escapes and meanders run uncoupled by design), and the un-routed-net check
  for the six nets whose Altium ratsnest went stale in (9/n).
- Figure: `docs/figures/p5_m6_cable_side.png`.

### Phase 5 audit (2026-12-08)

The reviewer saw "Out of board" markers on the board that I had not raised with them. I had
counted them on 2026-12-07 ((9/n): "board edge 45, all M9 items") without saying what they were
or checking whether the other counts hid real faults. This audit goes through every category.

| Check | Result | Action |
|---|---|---|
| Copper DRC, whole board (`check_objects_drc`, Altium's own rule test, six areas, 2,792 copper objects, about 185,000 pairs: clearance, short circuit, hole-to-hole, width) | 0 violations | None |
| Annular ring (`GJD_AnnularRing`, 140 markers) | False alarm. The smallest via the via rule allows (0.2 / 0.45 mm), and the 0.25/0.5 and 0.3/0.55 vias, leave exactly the 0.125 mm minimum; Altium measures 0.12499 mm after unit rounding | Minimum set to 0.120 mm in `rules.py` and on the board (5 µm below nominal) |
| Board edge (`GJD_Outline`, 45 markers, "Out of board") | Silkscreen only: designator text of 45 parts near the rim hangs past the outline. No copper | 12 re-placed inside the outline (1.0 mm text, 0.15 mm stroke); the rest in the silkscreen pass |
| Silkscreen (`check_silkscreen`, Altium's own rule test) | 308 of 313 designators need work: 1,900 silk-to-silk, 1,615 silk-to-mask, 33 over the edge. The designators are still where the footprints put them in Phase 4 (large text over the parts) | Whole-board silkscreen pass in Phase 6, after routing (new vias would undo an earlier pass) |
| Footprints: same-net pads nearly touching but not joined (the fault found on the SM453229, D-045), and different-net pads closer than 0.15 mm | None on any part | None |
| Diff-pair uncoupled length | ECAT: 8 (the PHY pull-up stubs of Q-023 (a) and pin escapes); Kelvin: 4 (Q-016) | ECAT: waivers in M9. Kelvin: Q-016 decided below |
| ERC | 0 errors, the same 64 warnings as after D-044 (IO pins meeting ports; nets fed only by passives) | None |
| Schematic vs PCB (`preview_eco`) | No differences | None |
| Rules (`check_rules.py`) | 88 generated, 88 on the board, 0 differences | None |
| Connectivity (offline, whole board) | 90 nets open: the routing still to do (M7, M8), and the supply/GND pads that need plane vias | M7, M8 |
| Altium's ratsnest | Stale connection objects on 10 cable-side nets (pre-D-044 pins) and none on the six nets of (9/n) | Deleted and checked in M9 before the un-routed-net DRC |
| Altium's online DRC markers | Not a census: two reads seconds apart disagreed (online DRC re-checks only what changed) | Counts in this log come from the checks above |
| Batch DRC | Stops at 500 violations (the silkscreen fills it) and returned an identical report after rule changes, so it was not used for this census | Re-run in M9 once the silkscreen is done |

Open questions decided under the reviewer's instruction of 2026-12-07 to proceed on my
recommendations:
- **Q-016: (a).** `GJD_DP_Kelvin`'s uncoupled limit is 15 mm (was 3 mm); width and gap unchanged.
- **Q-021: (a).** R630 stays 0 Ω; fit a few ohms at bring-up if V_GS overshoots (bring-up plan 4.6).
- **Q-022: (b), falling back to (a).** TP403 moves beside the SYNC1 route in M8 if a spot is free,
  else SYNC1 runs to it as a short stub.
- **Q-004** and **Q-008** answered by the reviewer on 2026-12-08: see D-046.

### D-046: overvoltage trip for a 58 V maximum supply (Q-008 answered, 2026-12-08)

- **Answers from the reviewer:** the supply is 48 V nominal and never above 58 V (Q-008); the
  motor is not chosen yet (Q-004: the motor-dependent bring-up tests wait for it).
- **The old trip was too low.** R214 2.49k / R215 7.5k from +3V3A against the bus divider
  (2 × 49.9k over 4.53k, ratio 0.04342) gives 57.4 V nominal, so a legitimate 58 V supply
  would trip the bridge.
- **The Phase 2 fix (2.15k, 59.4 V) was not enough either.** Its 57.1-57.4 V spread counted only
  the rail. With all five divider resistors at their tolerance, the +3V3A range (3.285-3.351 V,
  TPS62821) and ±5 mV comparator offset, 2.15k gives 58.6-60.2 V even with 0.1 % parts:
  0.55 V above the supply, too little for the regen limit and the brake to fit between.
- **Chosen: R214 = 2.05k, 0.1 %** (Yageo RT0402BRD072K05L). The five divider and threshold
  resistors were already specified 0.1 % thin film (R214, R215, R219 0402; R217, R218 0805
  150 V). Trip 60.0 V nominal, 59.16-60.87 V worst case over every tolerance corner
  (`uv run analysis/ov_trip_tolerance.py`).
- **Ladder:** supply ≤ 58 V < firmware regen limit 58.3 V < brake on at 58.6 V (holds ≤ 59 V,
  about 174 W into 20 Ω) < hardware trip ≥ 59.16 V. The worst-case top, 60.9 V, is reached only
  if the firmware limit and the brake both fail. It is 0.9 V over the 60 V figure, 4.7 V under
  the TPS48000's OV opening (65.6 V minimum) and 39 V under the 100 V part ratings.
  PRT-3 and the bring-up plan (5.2, 7.9) are amended to match.
- **Part availability:** the four 0.1 % parts (RT0402BRD072K05L, RT0402BRD077K5L,
  RT0402BRD074K53L, RT0805BRD0749K9L) have Digi-Key listings (regional pages: 2,850-12,951 in
  stock on 2026-12-08); RT0402BRD074K53L is also at LCSC (C852818). US Digi-Key/Mouser stock
  is confirmed with the whole BOM at freeze.
- **Also found while doing this (audit):** the per-part descriptions the generator writes
  (tolerance, voltage, dielectric, e.g. "RES 49.9k 0.1% 0805 150V") had never reached the
  schematic: every part showed its symbol's generic text. Written to all 313 parts from
  `build_sheets.py` (`tools/schgen/apply_part_params.pas`, `part_params.txt`), after checking
  that all 313 generator values equal the schematic's. Manufacturer, part number (94 parts) and
  Fitted (10 DNP options) were already there.

### D-047 (M7 stage 1): the comparator corner reworked; the VBUS-plane via strip (2026-12-11)

- **Why:** the offline M7 run of 2026-12-08 left 45 connections without a path. Most of them
  started at the comparators, which had no room for vias:
  - U205 sat over a dead-end lobe of the VBUS planes on L5/L6 (x 1.4 to 9.4, y -5.45 to -1.6);
  - U206 sat between L601's VBUS pad (west), U205 (south) and the VBUS_FILT run on L3 (y 0.3);
  - a +3V3 ring and trunk on L3 boxed U205 in, and two +3V3A runs on L3 crossed the band
    (y -8.4 and y -11.62).
- **Pours** (outlines edited in place, `tools/pcb/m7_route/stage1/mk_s1_dump.py`):
  - VBUS on L5 and L6 loses the east lobe. It held no VBUS pad or via, so it carried no
    current, and it lay under the comparators and the analog filter caps.
  - P3V3_L5 takes the freed area and the encoder pocket: r 5.3 mm, 0.25 mm inside the VBUS arc.
    The +3V3 pins of U205, C209, U501 and C501 now reach the plane through their own vias.
- **The via strip (the M7 decision):** signal vias may pass the VBUS planes on L5/L6 only in
  the band's south strip, below VBUS_L1 (y -14.6 to -11.0). The in-pad vias at y -11.55 were
  already there. Signal vias may also pass the buck-input planes (VBUS_FILT on L5/L6, about
  0.1 A); one does so far, AMP_IBUS by U204.
  - **C-009** (`vbus_width.py`, every stage-1 via counted): the narrowest bus-plane cross-section
    is now 7.08 mm on L5 and on L6, at x 9.7. It was 7.47 mm; the requirement is at least 6 mm.
- **Parts moved:**
  - U205 0.45 mm north: a staggered via row fits under its pins, above the band edge.
  - U206 0.15 mm north: a via row fits between the two comparators, clear of VBUS_FILT on L3.
  - C209 0.3 mm east, which makes room for TH_HI's via beside U205 pin 11.
  - The lower halves of two dividers swap places, each now beside its filter cap: R213 + C213
    (TH_IBUS) to the north-west, R215 + C214 (TH_OV) north of U206. This lets TH_IBUS and
    TH_OV leave U206 without crossing.
- **Supplies re-routed:**
  - The +3V3 ring and trunk on L3 are gone. FB601 and R216 get +3V3 through one 0.3 mm L3 lane
    from a plane via at (8.25, -4.95).
  - U603's remote-sense line moves from L3 (y -5.3, the band's north edge) to L6 (y -4.75),
    with the same two ends. Nothing else joins it.
  - +3V3A: the y -8.4 link to U204 is replaced by a drop down the west edge (x -14.11) to U201's
    feed. The run under the threshold resistors moves from L3 to L1 (y -12.32), and the
    in-pad vias move from R212-2/R214-2 to R212-1/R214-1 (TH_IBUS, TH_OV).
- **Stage 1 routing** (`stage1/task_s1*.py`, applied with `apply_plan.pas`): the comparator
  inputs and outputs, the threshold ladder, the bus divider, AMP_U/V/W, AMP_IBUS, and FAULT_N
  from the comparators to the MCU, R305 and R306. 395 mm of track, 54 vias.
  - Three lanes leave U206 east on L3 under the window vias and run south below the regulator,
    in order of destination: VBUS_SNS, TH_IBUS, TH_OV, then AMP_W outermost.
  - TH_IBUS reaches its upper resistor round the north of U206 on L6.
  - Still open from this group: FAULT_N to the three gate drivers, TP205 and R216 (stage 4,
    with the PWM lines), and VBUS_MID (R217 to R218).
- **Checks:**
  - `check_objects_drc` over the changed area (seven boxes, about 1,850 objects) found five
    width hits (0.25 mm +3V3 stubs; the supply class needs 0.3 mm), two hole-to-hole pairs and
    two vias inside the SW_W switch-node region on L2. All are fixed, and the same boxes now
    report 0 violations.
  - The router model now has the L2 switch-node regions and the 0.254 mm hole-to-hole gap,
    which it lacked.
  - All 33 pours repoured as one region each. ERC: 0 errors, the same 64 warnings.
    `preview_eco`: no differences.

### D-048 (M7 stage 1): comparator channels reassigned (schematic change, 2026-12-11)

- **Why:** each window comparator compares an amplifier output with TH_HI on one channel and
  with TH_LO on another. As drawn, the four input nets of U205 alternated round the package
  (AMP_U, TH_HI, TH_LO, AMP_U, AMP_V, TH_HI, TH_LO, AMP_V), so every pair crossed another and
  none could join on L1.
- **Pin roles,** from the verified symbol (TLV9024 RTE, SNOSDA3H Table 4-3): IN+ on pins 4, 6,
  8 and 11, IN- on 2, 5, 7 and 9. The four outputs are wired-OR into FAULT_N, so a channel's
  position does not matter. A "high" channel has IN- = AMP and IN+ = TH_HI (its output pulls
  low when AMP > TH_HI); a "low" channel has IN- = TH_LO and IN+ = AMP (low when AMP < TH_LO).
  Every function below keeps its polarity.

| Pin | U205 before | U205 now | U206 before | U206 now |
|---|---|---|---|---|
| 2 (IN1-) | AMP_U | TH_LO | AMP_W | AMP_IBUS |
| 4 (IN1+) | TH_HI | AMP_U | TH_HI | TH_IBUS |
| 5 (IN2-) | TH_LO | AMP_U | TH_LO | VBUS_SNS |
| 6 (IN2+) | AMP_U | TH_HI | AMP_W | TH_OV |
| 7 (IN3-) | AMP_V | TH_LO | AMP_IBUS | TH_LO |
| 8 (IN3+) | TH_HI | AMP_V | TH_IBUS | AMP_W |
| 9 (IN4-) | TH_LO | AMP_V | VBUS_SNS | AMP_W |
| 11 (IN4+) | AMP_V | TH_HI | TH_OV | TH_HI |

- **Result:** U205 is now U-low, U-high, V-low, V-high. Its AMP_U pins (4, 5) and AMP_V pins
  (8, 9) sit at adjacent corners and join on L1. U206 is bus OC, bus OV, W-low, W-high. Its
  AMP_W pins (8, 9) share the south-east corner, TH_HI (11) faces C211, and AMP_IBUS (2) faces
  the west side, towards U204.
- **How:** 16 net labels on `02_Current_Sensing.SchDoc` changed in one undo step, the generator
  (`tools/schgen/sheet_02_sensing.py`) updated to match, and the 16 pad nets set on the board.
  ERC: 0 errors (64 warnings, as before). `preview_eco`: no differences.

### D-049 (M7 stage 4): PWM_U and PWM_W swapped at the MCU; PWM, brake and FAULT_N routed (2026-12-11)

- **The swap (schematic change):** PA8 now drives PWM_W and PA10 drives PWM_U; PA9 stays PWM_V.
  - Why: the PWM lines leave the MCU's north row through vias inside the pin ring, run south
    under the MCU on L6 and turn east to cross the DC-link band east of the regulator. In pin
    order (PA8 easternmost) that puts W on the outside, so the lanes do not cross each other.
  - Firmware: both pins keep the same timer choice. PWM_W is HRTIM CHA1 / TIM1_CH1 and PWM_U is
    HRTIM CHB1 / TIM1_CH3; only the phase-to-channel map in firmware changes.
  - How: the two ports at the pins on `03_Controller.SchDoc` renamed in one undo step (sheet 3
    has ports at the pins, no net labels), `tools/schgen/sheet_03_controller.py` updated, and the
    pad nets of U301-30 and U301-32 set. `preview_eco` showed exactly those two pin changes
    before the board edit, and no differences after it.
- **Pours:** the PH_U and PH_V corners on L1 beside U121's and U141's west pins move down from
  y -19.2 to -19.45 (x -9.1 to -8.2 and x 7.6 to 9.8). FAULT_N then leaves pin 18 west on L1,
  0.25 mm (the HV gap) from both the bootstrap pin and the pour.
- **Two routing rules** (planner fences in `tools/pcb/m7_route/stage4/task_s4f.py`):
  - No stage-4 track on L3 over the L2 switch-node regions, which sit 0.45 mm below L3.
  - No stage-4 track on L5 over the L6 phase pours, which sit 0.092 mm below L5.
- **AMP_W re-routed:** the stage-1 lane ran 5.9 mm on L3 over SW_W. That is about 0.1 pF to a
  48 V node switching at about 10 V/ns, on the line that feeds the W comparators and the ADC.
  It now leaves the band strip at y -13.0, runs south 0.3 mm east of SW_W (x 16.3), turns
  west under U141 (y -18.45, south of SW_W) and drops at x 10.0 to U203: 25 mm, 2 vias, and
  no overlap. A whole-board check of the new dump finds no other signal track on L3 over an L2
  switch-node region or on L5 over an L6 phase pour. Only the VBUS brake trunk crosses SW_V, and
  it carries DC.
- **Routes** (`stage4/s4f.plan.txt`, applied with `apply_plan.pas`):

| Net | Length | Vias | Path |
|---|---|---|---|
| PWM_W | 44 mm | 4 | L6 under the MCU; L3 down the band (x 20.6); L6 to U141 pin 19 |
| PWM_V | 75 mm | 6 | as W to the band; L6 west; L5 under U121's +5V via; L6 to pin 19 (via in pad) |
| PWM_U | 59 mm | 5 | L6 under the MCU; L3 west under the comparators (y -1.8); across the band west of the brake trunk; L3 to U101 |
| BRAKE_PWM | 65 mm | 5 | L6 under the MCU; L3 down the band; L6 south to U604 and R631 |
| DRV_EN | 11 mm | 0 | L1, U301 pin 34 to R305 |
| FAULT_N | 90 mm | 6 | U141, TP205, R216 on L1; U101 to U121 on L6; U121 to TP205 on L5 under U121; U121's group north to the comparators on L3, west of the trunk |

  - The brake trunk (VBUS, x -4.925 on L3 and L6) runs under U121, and U121's +5V drop sits on
    L5 right over it. That leaves two L5 slots under U121's +5V via (y -21.8 and -22.15), now
    taken by PWM_V and FAULT_N.
  - In all: 368 mm and 28 vias added, 13 old AMP_W objects removed.
- **Checks:**
  - `check_objects_drc` over nine boxes (about 2,070 objects): 0 violations.
  - All 33 pours repoured as one region each.
  - ERC: 0 errors, the same 64 warnings.
  - `preview_eco`: no differences.
  - C-009 (`vbus_width.py` on the new dump): 7.08 mm at x 9.7, unchanged. Three new vias sit in
    the via strip (PWM_U twice, FAULT_N once), west of the narrowest section.
  - Open nets (`board_conn.py`): 81 before, 75 after. The six stage-4 nets are complete.
- **Noted for later stages:**
  - VBUS_MID joins R217 (x -14.8) and R218 (x 22.6), two halves of one divider leg, 37 mm apart.
    One of them moves beside the other in stage 2 rather than routing 37 mm along the band.
  - Stage 2 plan: move the ADC series resistors R201 to R203 and R220 north, beside their
    filter caps near the MCU. AMP_U/V/W and VBUS_SNS already reach the comparator corner, so
    ADC_IU/IV/IW/VBUS then need no band crossing.

### D-050 (M7 stage 2): the ADC lines; the 5 V buck fed from VBUS; ADC test pads removed (2026-12-11)

- **Why:** with the filter parts where Phase 4 put them, ADC_IV (R202) and ADC_VBUS (R220) had no
  path at all, even with every planner fence dropped. Three things walled the MCU's south row
  (PA0, PA1, PA3) and the parts south of the band:
  - the 41 mm VBUS_FILT feed to the LM5163 on L3 (y 3.0, then y 0.3 under the MCU's south row);
  - FAULT_N's stage-1 link to the MCU on L1, inside the south pin row and outside the east column;
  - R202 and R220 sat in pockets south of the band whose every exit was taken.
- **LM5163 input moved from VBUS_FILT to VBUS** (schematic change, sheet 6: three net labels;
  generator updated):
  - Same DC voltage. The buck's input pulses now pass L601/C606 on their way back to the input,
    so conducted noise on the supply improves. The bus shunt R613 still measures the buck's
    input current, and the EN/UVLO divider (R615/R616) is unchanged (R615's top is now VBUS).
  - Board: U602-2, C607-2, C608-2 and R615-2 and ten copper pieces by U602 renamed VBUS. The L3
    run and its west via are gone. A 0.5 mm L6 track (POWER_HC) comes up the east end of the
    band (x 30.5) to the existing via at (30.5, 5): 11 mm for about 0.15 A.
- **FAULT_N's MCU link** moves from L1 to L6, north of the PWM escape vias (19 mm, 2 vias), which
  frees both sides of the MCU's south and east pin rows.
- **R202 (AMP_V to ADC_IV) and R220 (VBUS_SNS to ADC_VBUS) move next to the MCU**, to
  (8.0, -0.75) and (10.0, -0.35), both at 0°. AMP_V and VBUS_SNS already reach the comparator
  corner (stage 1), so ADC_IV and ADC_VBUS now need no band crossing. The C-005 filter is
  unchanged (150 Ω, 2.2 nF, about 480 kHz). The INA241 still sees only the trace and the
  comparator inputs, far below its 1 nF limit.
- **TP201 to TP204 removed** (schematic change, sheet 2; generator updated). TP201's spot is
  where R220 now sits. TP202 to TP204 sat 13 to 17 mm from their lines, as stubs on the
  filtered nodes. The four current-amp outputs are now probed at their filter caps C205 to C208
  (the same nodes). **TST-1 amended** to match (requirements, bring-up plan 3.2, 4.5, 5.4 and the
  test-point table above); see Q-026.
- **Routes** (`tools/pcb/m7_route/stage2/`; same fences as stage 4: no signal on L3 over the L2
  switch nodes or on L5 over the L6 phase pours):

| Net | Length | Vias | Path |
|---|---|---|---|
| ADC_IU | 53 mm | 6 | R201 north on L5 west of PH_U; band crossing at x -2.5 (L3); C205; L5 to PA0 |
| ADC_IV | 17 mm | 3 | R202 to PA1, then on to C206 under the MCU (L3) |
| ADC_IW | 54 mm | 4 | R203 on L5 round the east end of the +5V run; band crossing at x 22.6 (L3); PB1; C207 |
| ADC_VBUS | 6 mm | 0 | R220 to PA3 on L1 |
| ADC_IBUS | 54 mm | 3 | R204 north and east on L6 and L3 to C208 and PB12 |
| ADC_NTC_BRD | 32 mm | 0 | L1: RT601, PB0, C618, R627 |
| ADC_NTC_MOT | 24 mm | 3 | R629, PB2, C619 |

  - AMP_V reaches R202 on L6 (5.5 mm, 2 vias), and VBUS_SNS reaches R220 from its region-C lane
    (2 mm, 1 via).
- **Found and fixed:** the first apply split P3V3_L5 into three pieces, because ADC_IBUS ran 28 mm
  on L5 through the +3V3 plane. ADC_IBUS and AMP_V were re-routed with the plane as an L5 track
  obstacle (`L5_OBST=+3V3` in `board_plan.py`). The plane is one region again. ADC_IU's L5 leg
  stays, because it does not split the plane (`stage2/p3split.py`).
- **Checks:**
  - `check_objects_drc` over six boxes (about 2,300 objects): 0 violations.
  - All 33 pours repoured as one region each.
  - ERC: 0 errors, the same 64 warnings.
  - `preview_eco`: no differences.
  - C-009: 7.08 mm, unchanged.
  - Open nets: 75 before, 68 after. Every ADC and AMP net is complete.

| ID | Question | Recommendation |
|---|---|---|
| Q-026 | **The current-amp test pads (TST-1).** (a) Keep them out. Probe the four current-amp outputs at C205 to C208 (0402 pads, the same filtered nodes the pads were on); TST-1 amended. No board change. (b) Put TP201 to TP204 back on the AMP nets, next to the amplifiers, where the outputs are low-impedance and a short stub is harmless. Only U201's and U203's surroundings have a free 1.45 mm square today, so U202's and U204's pads need parts moved first. Adding parts needs an Import Changes run by hand in Altium (no script can execute an ECO) | **(a)**, applied under the instruction of 2026-12-07. A scope probe with a ground spring still fits an 0402 pad |
| Q-027 | **The LAN9252 reset line (ECAT_RST_N).** (a) Leave RST# open on the chip's internal POR (datasheet-allowed), remove R403/C423 and the MCU link; reset over SPI. (b) Keep the MCU link: move the ADC_IV via and re-route ADC_IV off pin 28's exit, cross the SWD pair a second time, and move C417's GND via so pin 11 reaches C423 on L1. (c) Keep R403/C423 without the MCU link: still needs (b)'s C423 work and an 18 mm run to R403 | **(a)**, applied under the instruction of 2026-12-07 (D-057). Reversible in Rev B |
| Q-028 | **The hardware sync for the control loop (ECAT-7).** SYNC0 could not reach PB7 (D-058). (a) Lock to SYNC1: already routed to PB6 (HRTIM EEV4); the ESI sets SYNC1 to fire with every SYNC0 pulse; SYNC0 to its test pad only; ECAT-7 reworded. (b) Re-place C405/FB404 and the C213/C214/R215 cluster and re-route the bus tails to open a short SYNC0 path (about half a day, not guaranteed). (c) Take the router's 94 mm, 7-via route | **Answered by the user 2026-12-11: (a)**. Done in D-058 (TP402 also dropped, see D-058) |
| Q-029 | **The 14 unrouted test pads (TST-1).** (a) Replace them with test points on the nets' copper, no parts; (b) keep the routable ones (TP401, TP308, TP310, TP311 at 17-53 mm) and use test points for the rest; (c) keep and route all | **Answered by the user 2026-12-11: (a)**. Done in D-060 (free L1 pads, see there) |
| Q-030 | **R404, the IRQ pull-up.** (a) Remove it: IRQ push-pull in firmware, MCU pull-up until then (EVB-SPI has none); (b) keep it and run its +3V3 on a long L1 trace | **Answered by the user 2026-12-11: (a)**. Done in D-060 |
| Q-031 | **The LAN9252's three indicator LEDs and the EEPROM pull-ups** (found in D-061). (a) Remove D401-D403 with R408, R411, R412 and R407 (E2PSIZE = 1 from the internal pull-up); the EEPROM pull-ups take the freed spot; (b) keep the LEDs with about 30 mm of L5 track inside the +3V3 plane and the pull-ups on the bottom in the encoder pocket (LINK0's LED still fails); (c) re-place the Tag-Connect and re-route SWD/DRV_EN to open a channel | **Answered by the user 2026-12-11: (a)**. Done in D-062 |
| Q-032 | **The encoder SPI bus** (found in D-061). (a) The AS5047U shares the LAN9252's SPI3 bus with its own chip select on PB7 (pin 44); firmware switches SPI mode and clock per transfer; (b) keep SPI1 and try larger rip-ups at the MCU's south-east corner | **Answered by the user 2026-12-11: (a)**. Done in D-063 |
| Q-033 | **R501, the encoder CSn pull-up** (found in D-063). (a) Remove it; the firmware drives PB7 high before SPI3 starts, and CSn floats only during MCU reset; (b) keep it with a bottom-side spot inside the encoder pocket (a D-007 exception, routing unproven) | **Answered by the user 2026-12-11: (a)**. Done in D-063 |
| Q-034 | **PG5 (LM5163 PGOOD to TPS62821 EN), the last net** (found in D-066). (a) Local rework south of the MCU to open a plane-free path, keeping the sequencing; (b) accept a 10 mm L5 run that splits the +3V3 plane, with PWM_U/V/W and five more L6 nets over the slot | **Answered by the user 2026-12-11: (a)**. Done in D-066 |

### D-051 (M7 stage 3): the MCU's south row, the crystal, NRST, SWD and BOOT0 (2026-12-11)

- **Why:** stage 2 left ADC_VBUS on L1 at y 0.9 and ADC_IV on L1 at y 0.55, both under the MCU's
  south pins 1-10. That sealed the escapes of OSC_IN (PF0), OSC_OUT (PF1) and NRST.
- **The two ADC lines move to L3** as two stacked lanes under the south row. ADC_VBUS runs from a
  via beside R220-2 at y 0.05; ADC_IV jogs up to y 0.8, so it clears that via. Both reach their
  pins through the vias under the MCU body. L1 below the south row is free again.
- **Crystal** (ST AN2867 layout advice: short, on one layer, no vias):
  - OSC_OUT runs from PF1 to Y301-3 (2.9 mm) and on to C312 (2.7 mm), on L1 with no vias.
  - OSC_IN cannot leave PF0 southward without crossing OSC_OUT: C312, OSC_OUT's cap, sits west
    of both pins, and Y301-1 sits south-east. So OSC_IN runs 9.3 mm on L1 with no vias, under the
    MCU body and down its east side, to Y301-1 and C311 (0.75 mm). That adds about 0.5 pF over a
    direct run, inside the 3 pF stray assumed for the 10 pF load caps (CL1 = CL2 = 2 × (8 pF -
    Cstray), `tools/schgen/sheet_03_controller.py`).
- **NRST:** PG10 to C310 on L3 (7.3 mm, 2 vias), then on to the TC2030 (J301-3) on L3/L6
  (23 mm). **SWDIO/SWCLK** to J301: 17 and 20 mm. **BOOT0** to R301 and TP301: 11 and 17 mm.
- **Left for M8:** the encoder SPI (ENC_SCK/MISO/MOSI/CS_N; R501, the CS pull-up, sits in the
  band strip at (-6.4, -11.6), 15 mm from U501) and ECAT_RST_N (to the LAN9252 and R403 in the
  north-west). The trial routes for these did not all close; they go with the other digital
  nets.
- **Checks:** `check_objects_drc` over two boxes (about 860 objects): 0 violations. All 33 pours
  repoured as one region each, P3V3_L5 included. Open nets: 68 before, 62 after.

### D-052 (M8 part 1): GND pads to the planes; short supply joins (2026-12-11)

- **GND:** 48 GND pads had no copper of their own to the L2/L4 planes.
  - 46 got a via: 18 in the pad (filled and capped, D-032) and 28 beside it on a 0.3 mm stub.
  - C205-1 and C310-1 join the nearest GND via on L1.
  - C211-1 (the TH_HI filter cap) is boxed in by TH_HI, the +3V3 feed and R202. Its via sits in
    the pad, and ADC_IU's L5 leg below it steps 0.5 mm aside.
  - GND is now one net.
- **+3V3:** 13 pull-ups and loads join the net on short runs (1-12 mm): R302-R304, R402, R404,
  R407, R413, R414, R607, R614, D401, J301-1 and TP606. **+3V3A:** R628 (the motor-NTC pull-up on
  the east rim), 18 mm.
- **Left for part 2 (placement):** five parts sit far from their rail:
  - R403 (ECAT_RST_N pull-up, north-west);
  - R625 (PG3 pull-up, in the band strip, where +3V3 cannot reach);
  - R501 (the encoder CS pull-up, in the band strip);
  - R627 (the board-NTC pull-up, east rim);
  - R626 (the power LED's resistor, top-left rim, 72 mm from +5V).
- **Checks:** `check_objects_drc` over the whole board in nine boxes (about 3,700 objects):
  0 violations. All 33 pours one region (P3V3_L5 checked with `p3split.py` before the apply).
  Open nets: 62 before, 61 after.

### D-053 (M8 part 2a): U601's signal pins; LED links; CHASSIS (2026-12-11)

- **U601's GND spine split** (amends D-042):
  - The L1 spine at x -25.4 tied U601's GND pins 6, 7 and 10 and four threshold parts to one
    via. It also walled the west ends of pins 2-5 and 8, so none of OV_SNS, INP_TPS,
    PWR_FLT_GD, PWR_FLT_N or ISCP could leave.
  - Now pins 6/7 share a via at (-25.4, 19.05) and pin 10 has one at (-25.4, 17.1).
  - C602, R604, R606 and R608 have their own GND vias (three in the pad, R604 beside it).
  - The controller's grounds still meet within 2 mm, on the solid L2 plane, and only U601's
    own currents use those vias. That keeps the aim of the datasheet's §8.4.1 "tie the grounds,
    then one point to system ground", with two vias instead of one.
- **Routed** (order matters here; PWR_FLT_N takes a via at (-25.45, 19.8) first): INP_TPS 8.5 mm,
  OV_SNS 5.1, EN_UV 9.9, ISCP 2.5, TMR 2.0, PWR_FLT_N 6.1, PWR_FLT_GD 13.8. PWR_FLT_N and
  PWR_FLT_GD go only to their test pads and pull-ups; the MCU does not read them.
- **Also routed:** the status-LED resistor links (NetD301_2, NetD302_2, NetD303_2), LINK1_A
  (12 mm), and the CHASSIS node (R460, C426, C428) on L1, 0.3 mm, inside the cable-side zone.
- **Checks:** `check_objects_drc` over three boxes (about 1,250 objects): 0 violations. All 33
  pours one region.

### D-054 (M8 part 2b-1): the LAN9252's GPIO pull-downs removed; its east-side fan-out (2026-12-11)

- **Why.** M8 found 10 of U401's 12 east-side signal pins unable to leave the chip: the
  decoupling caps sat 0.4 mm past the pin tips on L1, the VDDCR pour filled L3 under them, and
  M6's supply and LINK lanes ran on L6. The trials then showed the rest of the problem:
  - the four GPIO pull-down arrays (D-016) needed 14 long routes: RN402 sat 30 mm away, RN403
    20 mm, RN404 in the DC-link band, and RN401 inside a pocket fenced by the SWD and RX-pair
    routes (LAN_GP0 took 64 mm with 4 vias, LAN_GP1 found no path on the whole board);
  - a placement search over the strip east of U401 and the whole east half found no spot for
    an RA0804 array (courtyard 2.65 × 2.55 mm) next to the pins together with the caps.
- **Decision: RN401-RN404 removed; the 13 unused GPIOs and pin 25 are left unconnected**
  (amends D-016). This matches Microchip's EVB-SPI, which leaves every such pin unterminated
  (P4 §1.8); no Microchip document asks for a termination.
  - Risk: until the EEPROM loads (and with a blank EEPROM) the inputs float. A floating CMOS
    input only adds supply current; it cannot be damaged by it.
  - Requirement for the ESI EEPROM image: all GPIOs as push-pull outputs driven low, through
    the Extended PDI Configuration register 0x0152 (direction bits; P4 §1.8). The register
    that sets the output level is **UNVERIFIED** (to be read from DS §12 before the image is
    written). Bring-up step 3.7 checks it.
  - Schematic (sheet 4): the arrays, their stubs, rail wires, junctions and GND ports removed;
    the 14 pins carry No-ERC markers, like pins 15, 16 and 29. Generator updated.
- **East-side fan-out.** Each east signal pin drops to a 0.45 mm via just off its tip, in two
  staggered columns (A at x = 5.3, B at x = 5.95): SYNC0 A, SDA A, SCL B, IRQ A, RUNLED_N B,
  LINK1 A (L6 back to its strap lane), and pin 47's +3V3 via moved to B. ECAT_CS_N leaves
  the top row along LAN_GP3's old path to a via at (6.55, 16.7).
- **Parts moved** (board only, no ECO):
  - C413 (pin 47, +3V3) to (7.5, 13.5), on its own vias, 4.5 mm from the pin through the L5
    plane. This relaxes D-029 for pin 47: the pin has its own plane via at the pin.
  - C416 (VDD12TX) to the gap between the ports' transformers, 1 mm from pin 59's via (was
    6 mm from the pins).
  - C418 (VDD33TXRX1) to C416's old spot, 3.5 mm from pin 51 (was 4.8 mm).
  - R405 (SYNC0 pull-down) next to the MCU's SYNC0 input, where P4 §1.8 put it.
- **Pours.** VDDCR_L3 cut back to the chip with one finger to C415's via; the VDD33TXRX1 tab
  to C418's old spot removed on L5 and the +3V3 plane filled back in.
- **Checks.** DRC over the five changed areas: 0 violations. Every pour one region. ERC 0
  errors (64 warnings, the known set). `preview_eco`: no differences. Open nets 49 → 35 (the
  14 GPIO nets gone). One slip found by the census and fixed: the RN404 cleanup had removed
  R211's GND link, restored.
- **Next.** The east-side nets now leave the chip, but the area east of U402 is a pocket fenced
  by the SWD diagonals (L3, L6), BOOT0 and the RX pair; the pull-ups, LED resistors and test
  pads they go to sit outside it. The south and west pins (MOSI, SCK, MISO, SYNC1, RST) need
  the same via escape.

### D-055 (M8 part 2b-2): the ECAT and encoder SPI buses swap MCU pins (2026-12-11)

- **Why.** D-015 put the LAN9252 on SPI1 (PA4–PA7, pins 12–15) and the encoder on SPI3
  (PA15, PB3–PB5, pins 39–42). On the board that is backwards:
  - U401's SPI pins (MOSI 17, SYNC1 18, SCK 19 on its south edge; MISO 13, RST 11 on its west
    edge) sit at its south-west corner, about 13 mm from the MCU's west edge (pins 37–48) and
    25 mm from its south-east corner (pins 12–15);
  - the ECAT routes to pins 12–15 had to go round the MCU and cross the encoder bus, which ran
    from U501 (bottom side, under U401's south edge) to pins 39–42.
- **Decision.** Swap the two pin groups, in the same order (CS, SCK, MISO, MOSI):
  - ECAT on **SPI3**: PA15 CS (39), PB3 SCK (40), PB4 MISO (41), PB5 MOSI (42), AF6;
  - encoder on **SPI1**: PA4 CS (12), PA5 SCK (13), PA6 MISO (14), PA7 MOSI (15), AF5.
- **Checked against the verified pin CSV** (`phase2/STM32G474CET6_LQFP48_pins.csv`, DS12288
  Rev 6 Table 13): PA15 AF6 SPI3_NSS, PB3 AF6 SPI3_SCK, PB4 AF6 SPI3_MISO, PB5 AF6 SPI3_MOSI;
  PA4 AF5 SPI1_NSS, PA5 AF5 SPI1_SCK, PA6 AF5 SPI1_MISO, PA7 AF5 SPI1_MOSI.
- **What changes for firmware.**
  - SPI3 sits on APB1 and SPI1 on APB2; both run at up to 170 MHz on the G474, so the ECAT bus
    still gets 170/4 = 42.5 MHz and the encoder 170/32 = 5.3 MHz.
  - PA15, PB3 and PB4 come out of reset as JTAG (JTDI pull-up, JTDO, JTRST pull-up) and must be
    remapped before use (DS note 5), as before. The pull-up keeps the LAN9252's CS high until
    then.
  - PB4's UCPD dead-battery pull-down (5.1 kΩ, D-015 firmware note) now sits on ECAT MISO, not
    encoder MISO. MISO is only driven while CS is low, so it is harmless; set UCPD1_DBDIS at boot
    as before.
  - The 5 V tolerance note in the encoder report (PA5/PA7 are TT_a) now applies to the encoder
    again; it runs at 3.3 V (C_mcu_encoder §3).
- **Done.** `03_Controller.SchDoc`: the 8 net labels on U301's pins swapped; the ports and
  test-pad labels keep their nets. Board: U301 pads 12–15 and 39–42 renamed; nothing was routed
  on them. `tools/schgen/sheet_03_controller.py` updated to match. `preview_eco`: no differences.
  ERC: 0 errors, the same 64 warnings (now naming the swapped pins).
- **Gotcha.** After a scripted change to net-label text, Altium compiled the old netlist until
  the sheet was reloaded from disk (`reload_document`).
- **Test pads follow the buses.** TST-1 keeps test points on both buses, and free top-side space
  exists only at the rim (an offline search over the whole board found spots only beyond about
  r = 28 mm). TP304–TP307 sit at the east rim, 15 mm from the encoder bus's new pins (12–15), so
  their nets swap with TP308–TP311: TP304–307 = ENC SCK/MOSI/MISO/CS, TP308–311 = ECAT
  SCK/MOSI/MISO/CS. 8 test-pad labels on sheet 3 and the 8 pads on the board; `preview_eco`
  clean; bring-up steps 3.1 and 3.6 updated. TP308–311 (now ECAT) are re-placed with the ECAT
  routing (D-056).

### D-056 (M8 part 2b-2): the LAN9252's south-west escapes and the ECAT bus to the MCU's west edge (2026-12-11)

- **Escapes.** U401's south pins 17/18/19 (MOSI, SYNC1, SCK) and west pin 13 (MISO) drop into
  vias inside the pin ring, between the pin tips and the exposed pad (0.975 mm strip; a 0.45 mm
  via clears both by 0.26 mm): MOSI (-3.62, 9.95), SYNC1 (-3.0, 9.9), SCK (-2.3, 9.9), MISO
  (-3.6, 11.25). They sit inside the VDDCR L3 pour outline; the pour clears round them on repour
  and stays one region. The vias are tented under the package (solder mask), like the EP vias.
- **What sealed the area (found with router trials a-i and flood fills of the router's grid):**
  1. the MCU's west pins 40-44 had no L1 approach: C303's column (pads, +3V3 via, GND via) sat
     0.6 mm from the pin toes;
  2. U401's south-west L6 pocket was closed by ADC_IBUS on L6 at y 6.15 with the VDDCR L3 pour
     down to y 6.7 above it: 0.475 mm, too little for a via between them;
  3. TH_IBUS ran an L6 loop up x 9.95 under the MCU's west pin toes and back along y 6.45;
  4. M7's DRV_EN detour to R305 fenced the pocket north of the MCU.
- **Changes.**
  - C303 (VDD pin 48, 100 nF) and C305 (VBAT, 100 nF) turned to 0° and stacked at (6.85, 6.65)
    and (6.85, 5.5): +3V3 pads joined on L1 (x 7.35) to one via (7.35, 7.2), GND pads joined
    (x 6.425) to C305's existing via and a new one at (5.85, 6.2). Their courtyards clear their
    neighbours. C303 is now 4.2 mm from pin 48 (was 2.6 mm), through the L5 plane.
  - Pins 40-44 get one via each, staggered at x 7.9 / 8.3 (0.64 mm apart, like U401's east side),
    with a 0.6-1.0 mm L1 stub. Pin 39 (CS) is reached on L1 from the north.
  - ADC_IBUS: its west run moves from L6 y 6.15 to L6 y 5.05, with its L3-to-L6 via moved from
    (-6.4, 6.15) to (-6.3, 5.05) (0.255 mm from the VBUS_FILT L1 pour).
  - TH_IBUS: the L6 loop and via (3.3, 6.3) removed; R212's end re-joined from the south
    (10.6 mm, 1 via); C213/R213 still reach U206-4 through the via (2.6, 5.55).
  - DRV_EN: the M7 detour to R305 removed and re-routed (18.3 mm, 3 vias).
  - SYNC1 to R406 (which sits over the L6 VBUS_FILT pour, so L1 only): a hand L1 link from a via
    at (-6.4, 6.3).
- **Routed** (router order SYNC1, SCK, MOSI, MISO, CS, IRQ, DRV_EN, TH_IBUS):

  | Net | Route | Length | Vias |
  |---|---|---|---|
  | ECAT_SYNC1 | U401-18 to R406, to U301-43 | 4.8 + 15.0 mm | 0 + 0 |
  | ECAT_SCK | U401-19 to U301-40 | 20.0 mm | 1 |
  | ECAT_MOSI | U401-17 to U301-42 | 22.2 mm | 3 |
  | ECAT_MISO | U401-13 to U301-41 | 32.9 mm | 3 |
  | ECAT_CS_N | U401-50 to U301-39 | 10.8 mm | 0 |
  | ECAT_IRQ | U401-44 to U301-27 (crosses the SWD pair) | 31.4 mm | 5 |
  | DRV_EN | U301-34 to R305 | 18.3 mm | 3 |
  | TH_IBUS | R212 to the rest | 10.6 mm | 1 |

  At 42.5 MHz (SPI3) the longest data line, 33 mm, is about 0.2 ns of flight time.
- **Checks.** Plan applied in one script (178 lines: 2 parts moved, 34 objects deleted, 134
  tracks, 29 vias, no unknown nets). Full repour: 33 pours, one region each. `check_objects_drc`
  over the five boxes holding the new copper: no violations. Census (fresh dump
  `tools/pcb/m8_route/part2b/board_m8d.psv`): open nets 35 -> 34, GND whole, +3V3 main piece plus
  the known R625/R501 outliers.
- **Open.**
  - ECAT_SYNC0 from U401-34 (east escape via (5.3, 10.25)) to the rest (R405 and U301-44 are
    joined, 1.5 mm): no path in any order once the bus is in; with SYNC0 first it took a 37 mm
    detour round the MCU that blocked IRQ and TH_IBUS. The corner between U401's south-east
    corner and the MCU's west pins is stacked on every layer (ADC_IBUS L6, the VDDCR L3 lobe,
    VDD33BIAS, FB404/C404 on L1). Next step on its own.
  - Test pads: TP308-TP311 (ECAT bus, D-055) are still at the north-east rim, TP401/TP402/TP403
    (IRQ, SYNC0, SYNC1) far away; ENC bus (TP304-TP307 at the east rim, U501, pins 12-15).
  - The C213/C214/R215 courtyard overlaps (DRC sweep above) remain.
- **Tools.** `tools/pcb/m8_route/part2b/`: `task_d056i.py`, `d056i.plan.txt`, `merge_plan.py`
  (applies a plan to a dump copy, for plots), `plot_ov.py` (L1/L3/L6 overlay), `freespots5.py`
  (free-spot search with per-part courtyards).

### Phase 5 summary (2026-12-11)

- **Routing is complete** (M1-M9, D-030 to D-070):
  - 277 parts (274 top, 3 bottom) and 163 nets on six layers;
  - **3.03 m** of routed track: L1 1.09 m, L3 1.00 m, L6 0.67 m, L5 0.27 m (hops in the
    +3V3 plane);
  - **897 vias**: 394 at 0.6/0.3 mm (bus and phase current, C-011), 314 at 0.45/0.2 mm, 119 at
    0.55/0.3 mm (46 of them GND stitching, D-069) and 70 at 0.5/0.25 mm. (Corrected in Phase 6:
    this line first said 73 at 0.55/0.3 mm, the count before D-069.) All are filled and capped (POFV) and tented
    (`GJD_Mask_ViaTent`).
  - Planes: GND on L2 and L4 (46 stitching vias, D-069); +3V3, VBUS, VBUS_FILT and the LAN
    supply mini-planes on L5; VDDCR on L3. 33 pours, one region each.
- **Milestones:**
  - M1 planes;
  - M2 power stage after EPC's Fig. 13;
  - M3 gate drive and Kelvin sense;
  - M4 decoupling and fan-out (Q-015);
  - M5 input chain and both bucks;
  - M6 EtherCAT: 12 pairs, matched to 0.33 mm worst;
  - M7 clocks, analog, resets, PWM;
  - M8 digital nets: the last, PG5, by a local rework (D-066);
  - M9 DRC, courtyards, silkscreen, stitching, angles (D-067 to D-070).
- **Checks on the final board:**
  - Altium batch DRC, complete (not stopped): **0 violations on every rule**;
  - component clearance (`Rule.ActualCheck`, outer courtyard edges): 0 of 646 close pairs;
  - `get_unrouted_connections`: 0;
  - ECO (`preview_eco`): no differences;
  - ERC: the 2 waived one-pin UART nets (D-060);
  - `check_silkscreen`: 52 designators, 0 problems;
  - `check_routing`: no acute corners.
- **Found and fixed in Phase 5, among others:**
  - the VDDCR open (C415 and U401-38 cut off by a GND via, D-068);
  - every via untented, against D-032/D-055 (D-068);
  - 4 VBUS crescent vias that reached no plane (D-068);
  - J301's contact-field keep-out breached (D-068);
  - 6 courtyard overlaps, plus 7 pairs touching within a line width (D-067);
  - the 0.025 mm courtyard-measurement error in my own checks (D-067).
- **Tooling lessons, also in the tools' READMEs:**
  - the offline census treats pour outlines as solid copper, so Altium's un-routed check is the
    authority;
  - the batch DRC must finish (not stop at 500) before its counts mean anything;
  - courtyards are measured on their outer edge.
- **Figures:**
  - `docs/figures/p5_routed_layers.png` (L1, L3, L5, L6 by net type);
  - `p5_m9_gnd_stitching.png` (GND tie coverage);
  - the M1-M6 figures above (`p5_m1_gnd_plane_L2.png`, `p5_m2_power_stage_L1.png`,
    `p5_m3_gate_drive_and_sense.png`, `p5_m6_cable_side.png`, `p5_floorplan.png`).
- **Carried to Phase 6:**
  - outputs (Gerbers, drill, ODB++, IPC-356 netlist);
  - BOM with LCSC numbers, pick-and-place;
  - assembly drawing with all 277 designators (225 are not on the silkscreen);
  - schematic PDF;
  - fab notes: 6 layers, 2 oz outer, POFV via-in-pad, tented vias, 1.0 mm legend;
  - check the mask Gerber for via openings (D-068);
  - the bring-up plan update.

### Open questions for the Phase 5 review

| ID | Question | Recommendation |
|---|---|---|
| Q-004 | (still open) Motor parameters: pole pairs, R, L, Kt, maximum speed | Needed for CTL-2 and dead-time tuning in firmware; no board change |

### D-070 (M9 part 4): routing-angle check and the M9 waivers (2026-12-11)

- **Angles** (`check_routing`, 1,958 routed segments):
  - **Acute corners: 5 found, 0 left.** Each was doubled-back or duplicate copper:
    - a V of two 0.05 mm FAULT_N stubs inside their own via (-26.35, -18.95): deleted;
    - a 3 µm ISNS_BUS_P jog at R613-3: made straight;
    - C418-1's diagonal GND link, which duplicated its vertical pad-to-via stub: deleted;
    - ADC_VBUS's L3 diagonal, which overshot its via by 0.35 mm and doubled back: now ends at
      (15.5, 2.55) and runs straight into the via;
    - BRAKE_PWM's L6 hairpin at (18.8, -2.2): now a 45° step down to (18.8, -3.0).
  - **Right-angle corners, 145: accepted.** Most are the EtherCAT cable-side length-matching
    meanders (square by design, so the 0.5 mm matching holds) and the L5 +5V trunk.
    - A 90° corner on a 0.15 mm trace adds a few femtofarads.
    - That is negligible at these edge rates (100BASE-TX, SPI at 25 MHz or below, GaN gate
      loops are on pours).
  - **Off-angle segments, 17: accepted.** They are pad entries where a track meets an off-grid
    pin or a pad that was nudged (for example TXNA into T401, UART_RX to its test pad). Every
    one keeps its clearances (batch DRC 0). None is an acid trap: all corners are 90° or more
    after the fixes above.
- **M9 waivers:**

  | Item | Status | Why |
  |---|---|---|
  | Q-014, LAN9252 corner mask web (0.035 mm) | No violation reported | With the 0.095 mm sliver limit (D-068) the batch DRC flags no web on U401; Microchip's pattern is kept |
  | Diff-pair maximum uncoupled length, ECAT (3 mm): the PHY pull-up stubs and pin escapes (8 in the Phase 5 audit) | Waived | They are termination branches (Q-023 (a)) and pin escapes, not the signal path. Altium's batch DRC does not run the differential-pair routing rule. No ECAT pair copper changed in M8-M9. All 12 matched-length rules pass |
  | Kelvin pairs | Not a waiver | Q-016 (a) raised `GJD_DP_Kelvin`'s uncoupled limit to 15 mm; ISNS_BUS_P's only change in M9 is the 3 µm jog above |
  | Right-angle corners and off-angle segments | Accepted | See above |
  | 225 hidden designators | Accepted | D-068: no legal 1.0 mm spot; the assembly drawing carries them |

- **Checks:** full batch DRC 0 violations; repour 33/33 single regions; `check_routing` shows
  no acute corners.

### D-069 (M9 part 3): GND stitching vias (2026-12-11)

- **Need.** L2 and L4 are both GND planes. They are tied only where GND vias or plated GND holes
  happen to be: 277 of them, bunched under the power stage and the LAN9252.
  - Measured over the planes (0.5 mm grid, voids excluded): the 95th-percentile distance to the
    nearest tie was 6.3 mm; 22 % of the plane was over 4 mm and 6 % over 6 mm from a tie.
  - Signal vias (373, plane nets excluded): median 2.3 mm to the nearest GND tie; 108 over
    3 mm.
- **Method** (`tools/pcb/m9/stitch_place.py`). Greedy 0.55/0.3 mm GND vias:
  - candidate cells come from the router's via mask on L1/L3/L5/L6 with every clearance rule
    (HV, ECAT isolation, the EtherCAT zones);
  - every courtyard is excluded (+0.1 mm), as are the L2 voids (+0.4 mm) and r > 35.5 mm;
  - each step adds the cell that brings the most plane area within 4 mm of a tie; new vias are
    at least 2.5 mm apart.
  - 51 were placed. Five were removed after the batch DRC: they sat in the mounting holes' and
    the top hole's keep-out rings, where L2/L4 are voided, so they also floated. **46 added.**
- **Result** (`docs/figures/p5_m9_gnd_stitching.png`):
  - 323 ties; 95th percentile 4.1 mm; 5.6 % of the plane over 4 mm and 0.6 % over 6 mm;
  - signal vias median 1.9 mm to a tie; 62 over 3 mm.
  - The worst remaining spots have no legal cell: the band under L601's body and the VBUS feed
    pour (x -12 to -2, y 0), and the corners next to the EtherCAT isolation voids (max 9.1 mm).
  - For scale: λ/20 at 350 MHz (about 1 ns GaN edges) in FR-4 is about 21 mm, so these spacings
    are well inside that.
- **Checks:** full batch DRC 0 violations; repour 33/33 single regions.

### D-068 (M9 part 2): silkscreen, via tenting and a complete DRC: 0 violations (2026-12-11)

- **Silkscreen limits (JLCPCB capabilities page, "Legend"):**
  - line width at least 0.15 mm;
  - text height at least 1.0 mm ("unidentifiable" below);
  - preferred width-to-height ratio 1:6;
  - pad to silkscreen 0.15 mm, the same as `SilkToSolderMaskClearance`.
  Designators are 40 mil (1.02 mm) with a 6.7 mil (0.17 mm) stroke.
- **Placement.** The auto-placer put 140 of 277 designators, and 128 of those needed work. Each
  designator then got Altium-checked legal spots, in priority order: connectors, test points,
  ICs, transistors, diodes, transformers, inductors, then resistors, then capacitors. A
  conflict-free set was picked (most constrained first, 10 mil apart) and checked again
  together.
  - **52 designators are shown.** `check_silkscreen` reports 0 DRC and 0 quality problems
    (none ambiguous, none far from its part, none over another part).
  - **225 are hidden.** None of them has a legal spot within 50 mil at 1.0 mm. The key parts
    (ICs, FETs, test points, crystals, inductors) were also tried at up to 120 mil.
    - Label blocks would need text below the fab's 1.0 mm minimum.
    - Text inside the bodies lands on pads and vias and is covered after assembly.
    - Every designator goes on the assembly drawing (Phase 6). Footprint outlines and pin-1
      marks stay on the silkscreen.
- **Vias tented.** Every via had a 0.05 mm mask opening; the only mask rule was the default.
  That contradicted D-032/D-055, which have the vias filled and capped (POFV) and tented.
  - New rule `GJD_Mask_ViaTent` (IsVia, -0.508 mm) closes the opening of any via up to
    1.0 mm. All 855 vias resolve to it.
  - The test points are free pads with their own openings (D-060).
  - Check in the Phase 6 mask Gerber: no openings at vias.
- **What the complete DRC found** once the silkscreen no longer filled its 500-violation
  limit:
  - **VDDCR open (a real fault).** C415-1's in-pad GND via (5.625, 13.45), from D-052, filled
    the whole height of VDDCR_L3's 0.7 mm tab. That cut off C415-2's via (6.475, 13.45),
    C415's VDDCR pad and U401-38 (VDDCR) from the pour.
    - **Fixed:** a 0.3 mm L3 strap from that via, south of the GND via, into the pour body
      at (4.5, 12.85).
    - `GJD_Poly_LANPlanes` now also direct-connects VDDCR vias.
    - The census (`board_conn.py`) missed this because it treats pour outlines as solid
      copper. Only Altium's poured regions show such cuts, so the batch DRC's un-routed check
      is the authority.
  - **J301 (TC2030) contact-field keep-out** (D-028), all layers:
    - NRST's via (21.45, 21.15) and L6 approach moved east: via (22.2, 21.5), L6 along y 19.9;
    - J301-5's in-pad GND via moved to (22.2, 22.77), with a stub;
    - SWCLK now enters pad 4 from the west;
    - the pad stubs start 0.24/0.30 mm inside the pads, clear of the rectangle.
  - **Net antennae (8):**
    - four crescent VBUS vias (y -0.95 to 1.4) lie outside the VBUS_L5/L6 outlines (y < -1.6),
      so they connected L1 only. They are removed. The L1 to L5/L6 crescent now has **29**
      working vias (D-035 counted 33): C-011's minimum is 21, its preference 42;
    - stubs left by earlier moves: VBUS (R217's old pad), NRST on L3, ADC_NTC_BRD (R627's turn);
    - PWM_W's L6 tail (D-066).
  - **Silk to mask (1):** ECAT_SCK's test pad 0.15 mm north to (-3.9, 6.3), clear of L601's
    outline. It is still on its own run.
  - **Mask sliver (9):** the 0.10 mm webs between same-row pads (U201-U204) and between C212
    and the UART_TX pad measure 0.09998 mm. The rule is now 0.095 mm, 5 µm below nominal, as
    for the annular ring.
- **Checks:**
  - full batch DRC complete, **0 violations on every rule**;
  - component clearance 0 of 646 pairs (D-067);
  - repour: 33 pours, one region each.
- **Tools.** `tools/pcb/rules.py`: sliver 0.095 mm, `GJD_Mask_ViaTent`, and
  `GJD_Poly_LANPlanes` with VDDCR. `tools/pcb/m9/`: `task_d068.py`, `task_d068b.py`,
  `silk_pick.py`.

### D-067 (M9 part 1): full DRC; courtyard overlaps cleared (2026-12-11)

- **Full batch DRC** (`run_drc`, all rules). Every electrical rule reports 0: clearance (all 58
  clearance rules), short-circuit, un-routed net, modified polygon, width (all 7), annular ring,
  hole size, hole-to-hole, solder-mask sliver, net antennae, matched lengths (all 12 pairs) and
  heights. The check stops at Altium's 500-violation limit:
  - Silk To Solder Mask: 481 (designators over pads);
  - Board Outline Clearance: 19 (designators past the board edge).
  Both are silkscreen and go with the silkscreen pass (Phase 6). Turning the silk rule off by
  script did not reach the batch DRC (it kept checking it), so the rule was put back as it was.
- **Component clearance.** Altium checks it last, after the 500-violation stop, so it was run by
  script: `Rule.ActualCheck` on every same-side pair within 1 mm (as in D-028). It found 13:
  - **6 real courtyard overlaps.**
    - Y301 / U301: Y301 had run 0.25 mm into U301's courtyard since the crystal turn (D-061).
      The overlap is in the strip U301's courtyard gains to hold its pin-1 dot. The pads are
      1.05 mm apart and the bodies 2.35 mm.
    - The threshold cluster west of the MCU (open since the Phase 5 sweep):
      - C214 / R215: bodies 0.225 mm apart;
      - C214 / C405: bodies 0.15 mm apart;
      - C213 / L601, C213 / R213 and C213 / R215.
  - **7 pairs whose courtyards touched within a line width:** U206 / C210, R626 / D602,
    R623 / C209, R624 / C209, R401 / C416, C415 / C413 and C305 / C303.
  - **Measurement note.** The courtyard is the outer edge of its 0.05 mm Mechanical 15 line
    (D-028), and Altium's component box is that edge. Checks on the line centres under-count
    each gap by 0.05 mm. Altium accepts courtyards that touch and flags any overlap. The offline
    check now grows the outlines by the half line width (`court_check4.py`).
- **Threshold cluster** (`task_d067d.py`, router, 0 violations). No copper-legal re-packing of
  all four parts (C213, C214, R213, R215) exists in place; the search tried every spot, so one
  part had to leave. No 0402 spot on L1 within 18 mm of the MCU is clear of other nets'
  copper, so room was made:
  - **C214** (TH_OV filter cap) to (6.75, 4.25), between U206 and C305. It has in-pad vias at
    both ends; TH_OV reaches it on L3 from the via at (5.0, 5.25), 2.4 mm.
  - **C213** to (1.25, 7.7) r180 and **R213** to (1.90, 6.55) r0. TH_IBUS is re-laid on L1
    (0.75 + 1.8 mm). C213's GND pad joins C411's GND via (2.625, 7.7); R213's GND gets a via
    beside the pad. R215 stays where it is.
  - **ENC_CS_N**'s L1 dog-leg to U301-44 now runs between C214 and C305 (y 4.9).
  - **C305's own GND via (6.2, 4.85) is removed.** C305-1 keeps GND through its existing L1
    strap to C303-1 and C303's via at (5.85, 6.2): about 1 mm more return path for one 100 nF
    cap.
  - **UART_TX test pad** moved from (7.6, 4.25) to (7.95, 3.85), same pad. UART_TX is a
    one-pin net, so the pad can sit anywhere on its track.
- **Y301** 0.27 mm south to (15.95, -1.27), into the 0.45 mm free above C613. Track changes:
  - OSC_IN gets a 0.4 mm stub down to pad 1;
  - OSC_OUT's stub is re-laid as an L (y -1.6, then x 17.1) clear of the lowered GND pad 4;
  - pad 2's GND via is now in its pad.
- **Nudges** (each checked: courtyards at least 0.02 mm apart, moved pads 0.15 mm from other
  nets, every track end still inside its pad):
  - C210 0.07 mm north; C209 0.07 mm west; D602 0.07 mm east; C416 0.08 mm west;
    C413 0.05 mm east (now touching);
  - C305 0.05 mm south. C303 is boxed in by C305 and C404, with 0.025 mm of slack in that
    whole column, so C303 stays and C305 moves.
- **Checks:**
  - component clearance (`Rule.ActualCheck`): 646 close pairs, 0 violations;
  - repour: 33 pours, one region each;
  - `check_objects_drc` in all six changed areas: no violations;
  - `get_unrouted_connections`: 0.

### D-066 (M8 part 2e): PG5, the last net, by a local rework; routing complete (2026-12-11)

- **The problem.** PG5 is the LM5163 PGOOD (U602-6) driving the TPS62821 EN (U603-1), with pull-up
  R622 to +5V (the Phase 2 rail sequencing). U603-1 was sealed in on every routing layer:
  - L1: C311's GND stub between U603's pad columns, plus R220 and ADC_VBUS's via;
  - L3: TH_OV and AMP_W;
  - L6: PWM_U.
  Its only exit was a narrow L1 corridor north (x 11.2-11.33). Beyond the MCU's south side, PWM_W's
  L6 run at x 15.85 and ADC_IV's L3 run at x 14.65 walled off the way to U602. The first route found
  used about 10 mm of L5 inside the +3V3 plane and split P3V3_L5 into two pieces (392 + 125 mm²),
  with 8 L6 signals over the slot (PWM_U/V/W among them).
- **Decision (Q-034, answered by the user 2026-12-11: local rework first).** Keep the sequencing and
  an unbroken plane:
  - ADC_IV's L3 run past U603 moves from y 0.8 to y 1.2 (still 0.15 mm, same layer);
  - ADC_IU's L5 run moves from y 0.9 to y 1.0;
  - PWM_W's L6 segments between the MCU and its gate driver are re-routed west of the old line
    (12.0 mm, no vias).
  - Together these open a via at (11.26, 0.5) at the top of EN's corridor and a gap past the MCU.
- **PG5:** EN up the corridor to that via, on L6 and then under the MCU body on L1, then on L6 to
  U602-6 (17.5 mm, 3 vias). R622 moves from the south band to (26.9, 18.3) r90 in the free
  north-east area: PG5 9.0 mm with 1 via, +5V from the L3 +5V run with 1 via (0.3 mm, 0.55 mm via).
  R622's old +5V branch in the band was removed. No PG5 copper on L5.
- **Method.** `tools/pcb/m8_route/part2b/plane_split.py` models P3V3_L5 offline (outline minus
  other-net L5 copper, antipads and zone voids). It reproduced Altium's split (125 vs 140 mm²) and
  was used to screen trials before repouring.
- **Checks.** Repour: 33 pours, one region each (P3V3_L5 one piece). `check_objects_drc` over
  (8, -3)-(21, 9), (20, 8)-(28.5, 20) and (20.5, -15)-(25, -12.5): no violations. Census: 0 nets
  open. `get_unrouted_connections`: 0. **M8 (routing) is complete.**

### D-065 (M8 part 2e): MOT_NTC and the board-NTC pull-up's +3V3A (2026-12-11)

- **MOT_NTC:** R628-1 to J603-1, 3.6 mm straight up on L1. The +3V3 L1 loop between them
  (feeding D301-D303 and the pull-ups from the south) was ripped. It is re-joined through the +3V3
  plane: 7.8 mm, 1 via, part of it as an L5 track inside P3V3_L5. The router saw R628-1 as boxed
  because the pad sits on the GND_CAPS pour outline; the real pour clears around it.
- **+3V3A to R627** (board-NTC pull-up): its +3V3A pad was wrapped on two sides by a +3V3 L1 run
  (0.17 mm) and on the third by ADC_NTC_BRD. A via in the pad would sit within 0.25 mm of the VBUS
  L6 feed (0.5 mm wide, x 30.545), so R627 turns 180° (r270) in place. Its +3V3A pad now faces
  south: 6.8 mm at 0.3 mm (SUPPLY class) with one 0.55 mm via, on L6 to the +3V3A copper at
  (27.9, -3.35). ADC_NTC_BRD re-links to the top pad (0.25 mm).
- **Checks.** Repour: 33 pours, one region each. `check_objects_drc` over (25, -11)-(35, 5): no
  violations. Census: 1 net open (PG5, next).

### D-064 (M8 part 2e): the small nets, first batch; R625 removed (2026-12-11)

- **J301-1 (TC2030 VTref, +3V3) reconnected.** D-062 removed the L1 stubs that joined R407 to R413.
  They were also J301-1's only +3V3 feed (via (21.1, 15.55) → R407-2 → via (24.9, 16.25) → L3 →
  via (24.9, 18.3) → J301-1). Those vias do not land on the +3V3 plane there. A 0.3 mm L1 link now
  runs straight from via (21.1, 15.55) to via (24.9, 16.25). Lesson: check the census after removing
  pass-through copper.
- **LED_ECAT_ERR_N** (PC15, pin 4) to D303: 19.3 mm, 3 vias. It runs under the MCU body along the
  lane OSC_IN used before D-061, out through the south-east corner, then L3/L6 east to D303.
- **Power LED:** R626 and D602 move from the north-west (where +5V could not reach) to (31.2, -12.0)
  r90 and (32.4, -12.2) r90, beside TP605's +5V. LED_PWR_A is 1.3 mm. +5V runs on L3 from TP605's
  via (3 mm, 1 via); D602-1 has a GND via in the pad.
- **VBUS_MID:** R217 (VBUS divider top, 0805) moves beside R218 (it sat 37 mm away), to (26.4,
  -12.1) r0. VBUS_MID is a straight 0.3 mm L1 run (2.35 mm). R217's VBUS pad takes a 0.55 mm via in
  the pad to the VBUS planes, inside the DC-link band's south strip where such vias are allowed (M7).
  The spot keeps 0.25 mm (HV rule) from the +3V3 L1 run.
- **R625 removed; PG3 left open.** PG3 (TPS62821 PG) had no consumer, only the pull-up, and R625 sat
  in the band strip where +3V3 cannot reach. The datasheet allows it: "If unused, leave floating or
  connect to GND" (SLVSDV6, pin table p.3; §8.3.3 p.8). No-ERC on U603 pin 8. The same datasheet
  says EN "Do not leave floating" (p.3, p.8), so PG5 (EN, from the LM5163 PGOOD) and its pull-up
  R622 stay and are routed next.
- **Checks.** `preview_eco`: no differences. Repour: 33 pours, one region each. `check_objects_drc`
  over (11, -14)-(34, 4), (20.5, 14.5)-(25.5, 17) and (20, -15)-(30, -9): no violations.

### D-063 (M8 part 2d): the encoder joins the LAN9252's SPI3 bus; CS on PB7; R501 removed (2026-12-11)

- **Decision (Q-032 (a), answered by the user 2026-12-11).** The AS5047U (U501) shares the
  LAN9252's SPI3 bus: U501-2 SCK, -3 MISO and -4 MOSI join ECAT_SCK, ECAT_MISO and ECAT_MOSI. Its
  chip select ENC_CS_N moves from PA4 to **PB7** (pin 44, a GPIO, free since D-058). PA4-PA7 (pins
  12-15) are left open (No-ERC). D-055's separate SPI1 bus could not be routed (D-061).
  - **Why it works electrically:** both chips release MISO when deselected (LAN9252 t_dis ≤ 20 ns,
    DS Table 10-3; AS5047U t_OZ ≤ 10 ns), and the LAN9252's SCS# has an internal pull-up (DS
    Table 3-8), so it stays deselected while the MCU is in reset.
  - **Firmware duties:** switch SPI3 mode and clock per transfer (AS5047U: mode 1, ≤ 10 MHz;
    LAN9252: mode 0/3 by inference from DS §10.2, READ ≤ 30 MHz). Schedule the encoder read
    (about 4 µs per 16-bit frame) and the EtherCAT transfers in the same loop, the encoder first.
    Drive PB7 high before SPI3 is enabled.
- **R501 removed (Q-033 (a), answered by the user 2026-12-11).** The CSn pull-up sat in the south
  band, where no +3V3 reaches (VBUS planes), and no other spot along the CS route was reachable.
  The firmware drives PB7 high first thing at boot. CSn floats only during MCU reset, while no SPI
  clock runs. Caveat: the AS5047U datasheet says floating digital inputs are not allowed. I read
  that as continuous operation, not the reset interval: **UNVERIFIED**.
- **Encoder pads** (U501 on the bottom; L1 above them is the 48 V feed pour, so vias fit only just
  north of the pads, between FAULT_N on L3 at y 3.95 and the y 5.05 runs):
  - SCK: from its L1 run at y 5.05 through a via at (-1.35, 4.58) to pin 2 (0.95 mm).
  - MISO and MOSI: from the existing ECAT vias at (-3.2, 3.35) and (-2.55, 3.4), on L6 into two lanes
    under the encoder body (MISO y 1.85, MOSI y 1.5; MOSI loops west round MISO's via).
  - CS: via at (-1.95, 4.5), then L1 along y 4.55, a **3.6 mm L5 hop** inside the +3V3 plane
    (x 2.1-5.45) past the TH_IBUS/TH_OV and FAULT_N lines round U206, and L1 to PB7: 12.2 mm,
    3 vias. Only DC threshold lines cross the slot on L6; P3V3_L5 stays one region.
  - AMP_IBUS's L1 run past U501 (y 4.5) is re-routed at y 2.7 (7.4 mm, no vias) to free the band.
- **Schematic:** sheet 3 loses the ENC_SCK/MOSI/MISO ports and labels (No-ERC on PA4-PA7); its
  ENC_CS_N label moves to PB7. Sheet 5's ports are renamed ECAT_SCK/MOSI/MISO. On the top sheet the
  Position_Sensing entries are renamed and the controller's three ENC entries are removed. R501
  is removed. ERC modelling of the shared MISO: the AS5047U's MISO pin becomes HiZ and the LAN9252's
  SO/SIO1 becomes IO (it is bidirectional in SQI mode), in the library and on the placed parts. The
  MISO ports and entries of the EtherCAT and encoder sheets become bidirectional.
- **Test point:** ENC_CS_N gets a 0.45 mm free pad over its via at (5.45, 4.75), which opens the mask
  on the via (no 0.5 or 0.6 mm pad fits). The shared SPI lines already have D-060's test points.
- **Script gotcha:** setting a net on a component pad that had none (`Pad.Net := N`) is lost on save
  unless the pad is also added to the net (`N.AddPCBObject(Pad)`). Pads moved between nets keep the
  change.
- **Checks.** `preview_eco`: no differences. ERC: 2 errors (the waived UART one-pin nets), 57
  warnings. Repour: 33 pours, one region each. `check_objects_drc` over (-5, -2)-(10, 7): no
  violations.

### D-062 (M8 part 2d): the LAN9252 indicator LEDs leave the board; EEPROM pull-ups into the pocket (2026-12-11)

- **Decision (Q-031 (a), answered by the user 2026-12-11).** D401 (RUN), D402 and D403 (port A/B
  link/activity), their resistors R408, R411, R412, and the E2PSIZE pull-up R407 are removed (7
  parts). U401 pin 45 (RUNLED/E2PSIZE) is left open: its internal pull-up reads E2PSIZE = 1, which
  the 24LC32A needs (DS Table 3-12, Table 7-1; `docs/part_verification/D_ethercat.md`). The LINK
  straps R409/R410 stay. The firmware can show the EtherCAT state on the MCU LEDs (D301-D303).
  Whether ETG.1300 requires the RUN and link/activity indicators is **UNVERIFIED** (the ETG
  indicator specification was not accessed); Rev B can add them back with room left for them.
- **EEPROM pull-ups** (mandatory, DS Table 3-11): R413 (EE_SDA) moves to D403's old spot (13.75,
  16.3) r90 and R414 (EE_SCL) to the free spot beside it (15.6, 16.2) r180. They share one +3V3
  via in R413-2's pad (13.7, 16.8) and a 0.3 mm L1 link.
  - EE_SDA: from U402-3 on L3 to a via at (13.2, 15.5) (D403's old GND via spot), 3.7 mm, 1 via.
  - EE_SCL: from the existing EE_SCL L3 run, through L6 under the pocket, 10.0 mm, 2 vias.
- **Removed copper:** LINK1_A's L3 crossing and L1 run (18 objects), RUNLED_N's stub and via at
  U401-45, D403's GND stub and via, D402's GND via, D401's +3V3 branch, and the L1 stubs that
  joined R407 to R413 (the vias (21.1, 15.55) and (24.9, 16.25) stay: they carry +3V3 on L3 to
  the TC2030 J301-1).
- **Schematic** (sheet 4): the 7 parts, 13 wires, 5 labels, 4 power ports and 3 junctions removed;
  No-ERC at U401 pin 45. Generator, part parameters, footprint map and placement list updated.
  **Bring-up 3.8** amended (link state from the ESC registers instead of D402/D403).
- **Checks.** `preview_eco`: no differences. ERC: 2 errors (the waived UART one-pin nets) and 62
  warnings, unchanged. Repour: 33 pours, one region each. `check_objects_drc` over (3.5, 12)-(25.5,
  19) and (29.5, -10)-(35.5, -5): no violations.

### D-061 (M8 part 2d): the MCU crystal Y301 turned 180°; C311/C312 swap places (2026-12-11)

- **Why.** The encoder bus (SPI1, PA4-PA7 = pins 12-15) leaves the MCU at its south-east corner.
  Trials showed that corner was sealed. OSC_IN (PF0) ran 9.3 mm under the MCU body and out
  through that corner to Y301-1 (D-051: it could not leave PF0 southward without crossing
  OSC_OUT). An inner ADC_NTC_BRD run, an ECAT_IRQ loop and the LED_FAULT_N via also crowded it.
- **Change.** Y301 turns 180° (rot 90 → 270, same centre) and the two 10 pF load caps swap
  places: C311 (OSC_IN) now sits west, under PF0; C312 (OSC_OUT) sits east. Both caps keep their
  nets, so the schematic is unchanged. Y301's GND pads swap places too, and both stay on their
  existing GND vias.
  - **OSC_IN:** PF0 straight down to C311 (1.75 mm), then to Y301-1 (2.3 mm); 4.05 mm on L1, no
    vias (was 9.3 mm).
  - **OSC_OUT:** PF1 east along y 0.4 below the south row, then down the crystal's east side to
    Y301-3 and C312; 7.3 mm on L1, no vias (was 5.6 mm). Crystal traces in total: 11.4 mm (was
    about 14.9 mm), still on one layer with no vias (AN2867).
  - **NRST:** PG10 on L1 along y 0.9 to a via at (16.7, 0.9), then L3 to C310 and the TC2030 (6.1 mm,
    1 via, plus 3.7 mm); the old via at (14.4, 0.7) sat in OSC_OUT's path.
  - **LED_FAULT_N:** its via at (16.6, 0.8) moves to (18.25, 0.05); 6.5 mm, 1 via.
- **Checks.** Repour: 33 pours, one region each. `check_objects_drc` over (10, -4)-(21.5, 6): no
  violations. Nets unchanged (moves only).
- **Router changes** (`tools/pcb/m7_route`): a per-layer step cost (`LAYER_COST=L5:4`), bottom-side
  part moves, and a `delpad` task. New probes in `tools/pcb/m8_route/part2b`: `dbg_flood.py` (the
  area a net can reach on each layer), `plot_layers.py`, `freespots_bot.py`.
- **Found by the trials (led to Q-031 and Q-032).**
  - The LAN9252's LED and EEPROM-pull-up nets cannot leave the pocket east of U401. That pocket
    has no free 0402 or LED spot; the free area north-east of it is sealed on L1, L3 and L6 by
    the SWD, DRV_EN, BOOT0, VDD12TX and PHY routes. With short L5 hops allowed (inside the +3V3
    plane) all but LINK0 routed, using about 30 mm of L5 track.
  - The encoder bus: even with the corner open and 8 nearby nets ripped up, only one of the
    four lines routed (22 mm, 2 vias); the second found no corridor.

### D-060 (M8 part 2c): test points without parts; R404 and the spare test pads removed (2026-12-11)

- **Why.** 14 test pads were still unrouted: TP302/303 (UART), TP304-307 (encoder SPI), TP308-311
  (ECAT SPI), TP312/313 (spares), TP401 (IRQ), TP403 (SYNC1). Free top-side space exists only at
  the rim; their stubs were 30-77 mm through the congested centre or found no path, and they took
  the channels the remaining functional nets need (D-059).
- **Decisions (answered by the user 2026-12-11).**
  - **Q-029 (a):** the 14 test pads become test points with no parts, on the nets' own copper.
    A through test via (0.6 mm) needs about 0.9 mm clear on every layer and fitted almost nowhere,
    so each test point is a **free 0.6 mm round pad on L1** (mask open), centred on an L1 track of
    the net, or over one of its vias; needs only L1 clearance and stays clear of component bodies
    (Mechanical 13 outlines + 0.1 mm) so a probe reaches it. Placed with
    `tools/pcb/m8_route/part2b/testpt.py`.
  - **Q-030 (a):** R404 (IRQ pull-up) removed. Firmware sets the LAN9252's IRQ output to
    push-pull; the MCU's internal pull-up on PB13 holds the line until then. Microchip's EVB-SPI has
    no IRQ pull-up either. The IRQ configuration bit is **UNVERIFIED** (check DS §12 before the
    driver).
  - Spare pins PA2 and PB15 had test pads only for later use: both left open (No-ERC); PB15's
    exit is sealed by a GND via and PA2's area is full.
- **Test points placed:**

  | Net | Test point | Position (mm) |
  |---|---|---|
  | ECAT_SCK | 0.6 mm L1 pad on its route | (-3.90, 6.15) |
  | ECAT_MOSI | 0.6 mm L1 pad on its route | (-4.41, 8.39) |
  | ECAT_MISO | 0.5 mm L1 pad over its via (0.6 does not clear) | (-5.60, 6.20) |
  | ECAT_CS_N | 0.6 mm L1 pad on its route | (7.23, 15.07) |
  | ECAT_IRQ | 0.6 mm L1 pad on its route (pocket) | (13.00, 14.70) |
  | ECAT_SYNC1 | 0.6 mm L1 pad on its route | (-6.94, 6.99) |
  | UART_TX | 0.6 mm L1 pad, 1.65 mm stub from U301-46 | (7.60, 4.25) |
  | UART_RX | 0.6 mm L1 pad, 0.6 mm stub from U301-25 | (16.50, 10.80) |
  | ENC_SCK/MOSI/MISO/CS_N | with the encoder routing | - |

  To reach U301-46, ECAT_MOSI's tail was re-routed: its via (8.15, 4.25) sat on pin 46's exit;
  MOSI now enters pin 42 from its staggered pin via (8.3, 6.25) and L3 (5.4 mm, 1 via).
- **Paste.** The free pads take the board's default paste (a small solder dome, which also helps
  probing): Altium's query language could not select them (`IsFreePrimitive` matched component
  pads too; `Name` is the component's), and setting a pad's paste mode or a via's tenting from a
  script crashed Altium's scripting engine (access violation; both runs rolled back). Revisit in
  the Phase 6 outputs if wanted.
- **Changes.** Sheet 3: TP302-TP313, their wires and labels removed; SPARE_PA2/SPARE_PB15 labels
  removed (pins open, No-ERC). Sheet 4: R404, TP401, TP403 removed. Board: the same 15 parts
  removed, U301-10/29 cleared, the two spare nets removed, 8 free test pads, MOSI tail re-routed,
  UART stubs. Generators and part lists updated. **TST-1 amended**; bring-up 2.2, 2.3, 3.6, 3.10
  and the TST-1 check updated.
- **ERC.** UART_TX and UART_RX are now one-pin nets in the schematic by design (the MCU pin plus a
  board test point): **2 ERC errors "Nets with only one pin", waived** (No-ERC does not suppress
  this net-level check). All else unchanged (62 warnings). `preview_eco`: no differences.
- **Checks.** Repour: 33 pours, one region each. `check_objects_drc` over the two boxes holding
  every test pad and the re-route: no violations.

### D-059 (M8 part 2c, first batch): short functional nets (2026-12-11)

- **Routed** (whole-board router, test pads skipped): OSC_OE (Y401 to R402, 10.8 mm, 1 via);
  EE_SDA and EE_SCL between U401 and U402 (5.6 / 3.5 mm, 1 via each); LED_STATUS_N and
  LED_FAULT_N from the MCU to D301/D302 (19.4 / 19.7 mm); MOT_NTC to J603 (4.6 mm); R501's +3V3
  through a via beside its pad. 41 tracks, 12 vias.
- **Caught and undone.** The first LED_PWR_A route (R626 to D602) ran on L5 through the
  VDD33TXRX2 mini-plane and split it into two pieces on repour: the router model let tracks and
  vias pass L5 pours other than +3V3 and VBUS. Removed; `board_plan.py` now takes
  `L5_FULL=VDD33TXRX1,VDD33TXRX2` to make those mini-planes solid. With them solid LED_PWR_A has
  no path: R626 and D602 must move (re-placement pass).
- **Checks.** Full repour: 33 pours, one region each (VDD33TXRX2_L5 whole again).
  `check_objects_drc` over the five boxes holding the new copper: no violations.
- **Found by the exploratory runs (all functional nets, f1):** the parts that fail sit across the
  congested bands from their nets, mostly placed by Phase 4's auto-placer far from where their
  nets ended up:
  - R404 (IRQ pull-up): a free spot beside IRQ's pocket run exists (15.6, 16.2), but no +3V3 via
    fits there (RXPA serpentine and LINK1_A on L3, SCK/SWDIO on L6);
  - R407/R408 (RUNLED), R411/R412 (LINK LED resistors), R413/R414 (EEPROM pull-ups): no path
    from U401 across the pocket; RUN_K and LINK0_A from R408/R411 to D401/D402 (east rim)
    route at 41 mm each;
  - LED_ECAT_ERR_N (to D303), PG3 (R625), PG5 (R622, U602), VBUS_MID (R217/R218, 37 mm apart),
    +3V3A (R627), R628: no path;
  - the encoder bus from U501: no path. U501's pads (bottom side, board centre) are boxed by
    ADC_IBUS L6 (y 5.05, D-056), TH_IBUS's L6 drop (x 2.6-2.9) and the ECAT MOSI/MISO tails on L3
    (y 2.2-3.4);
  - test pads: TP401 routes (17.5 mm); TP308/310/311 route at 30-53 mm; TP309, TP403 no path;
    moving TP308-311 to the west rim made it worse (CS 77 mm).

### D-058 (M8 part 2b-2): the control loop locks to SYNC1; SYNC0 left open (2026-12-11)

- **Why.** After D-056, ECAT_SYNC0 (U401 pin 34, U401's south-east corner) could not reach its
  MCU input, PB7 (pin 44, HRTIM EEV3). Pin 44 sits south of the ECAT bus at the MCU's west edge,
  so SYNC0 has to cross the bus, and the corner between U401 and the MCU is full on every layer
  (ADC_IBUS L6, the VDDCR L3 band, VDD33BIAS, FB404/C404/C405 and the VDD12TX link on L1, the
  C213/C214/R215 threshold cluster). Router trials: no path once the bus is in; a 37 mm detour
  round the MCU that blocks IRQ and TH_IBUS when SYNC0 goes first; 94 mm with 7 vias after the
  dead stubs were cleared. The HRTIM external-event inputs on this package are PB3-PB9 only
  (pin CSV), all on the west edge, so SYNC0 cannot move to a north-edge pin.
- **Decision (Q-028, answered by the user 2026-12-11: lock to SYNC1).**
  - The PWM locks to **SYNC1**, already routed from U401 pin 18 to PB6 (HRTIM EEV4) with its
    10 kΩ pull-down R406. The ESI file / master sets the DC unit so that SYNC1 fires with every
    SYNC0 pulse: per Beckhoff's ESC register description, SYNC1 Cycle Time (0x09A4) smaller than
    the SYNC0 cycle time is a shift, so SYNC1 follows each SYNC0 pulse by that many ns. Firmware
    still sees SYNC0 events through IRQ (AL event). **To confirm in the LAN9252 datasheet before
    writing the ESI / driver** (one forum thread reports slaves that treat the register
    differently).
  - SYNC0 is left open at U401 pin 34 (No-ERC). R405 (SYNC0 pull-down, needed only at an MCU
    input) and TP402 (SYNC0 test pad) are removed. The option as asked kept TP402; I dropped it
    too, because its only route was 61 mm on L3 through the ECAT centre column next to the PHY
    pairs, for a signal nothing uses now. Bring-up measures SYNC1 at TP403 instead.
  - PB7 (pin 44) is unused (No-ERC).
- **Also cleaned up (dead stubs from D-056's routing):** the unused inner escape vias of MOSI
  and SCK (both leave their pads on L1) and the unused MCU pin vias of MOSI and MISO (both reach
  their pins from inside the MCU body), with their stubs: 4 vias, 6 tracks.
- **Changes.** Sheet 4: R405, TP402, U401-34's label and port removed, No-ERC on pin 34. Sheet 3:
  PB7's port removed, No-ERC. Top sheet: ECAT_SYNC0 labels and both sheet entries removed. Board:
  R405 and TP402 removed, U401-34 and U301-44 cleared, net removed, 17 SYNC0 and stub objects
  deleted. Generators and part lists updated. **ECAT-7 amended** (locks to SYNC1 configured to
  follow SYNC0); bring-up 3.10 measures SYNC1 at TP403.
- **Checks.** `preview_eco`: no differences (sheets reloaded). ERC: 0 errors, 62 warnings (the
  two SYNC0 ones gone). Parts: 2 fewer.

### D-057 (M8 part 2b-2): the LAN9252's RST# left on its internal power-on reset (2026-12-11)

- **Why.** ECAT_RST_N could not be routed at either end:
  - MCU pin 28 (PB14) is sealed: the ADC_IV via (14.6, 11.55) sits on its outer exit and ADC_IV
    runs on L3 straight under it, under the MCU body; a route there also had to cross the SWD
    pair a second time (IRQ already does);
  - C423 (RST# cap) and R403 (RST# pull-up, 18 mm away in the north-west) sit where pin 11 has
    no L1 exit (C417's GND via is in the way) and no L3 lane (VDDCR pour, ADC_IBUS).
  Whole-board router trials (D-056 c-f) found no path to pin 28 in any order.
- **Datasheet.** RST# (pin 11) "has an internal POR and may be left open"; it also has a ~50 µA
  internal pull-up and is an open-drain output during POR and EtherCAT reset (DS00001909C
  Table 3-13 p.27; `phase2/LAN9252_QFN64_pins.csv`, D_ethercat.md). The EVB-SPI's 10 kΩ + 0.1 µF
  serve its push-button. The 25 ms / clock-stable conditions apply only when RST# is driven.
- **Decision (Q-027, taken under the 2026-12-07 instruction).** Leave RST# open:
  - R403 and C423 removed (schematic sheet 4, board), U401 pin 11 open with a No-ERC marker;
  - the ECAT_RST_N port, sheet entries and top-sheet labels removed; MCU pin 28 (PB14) unused,
    with a No-ERC marker;
  - firmware resets the LAN9252 over SPI with its software reset. The register and bit are
    **UNVERIFIED** (not in my verified notes): look them up in DS §12 before writing the driver.
- **Cost.** The MCU can no longer hard-reset the LAN9252 if its SPI interface hangs; a power
  cycle does. Bring-up 3.6 now checks that the chip comes out of its own POR.
- **Checks.** `preview_eco`: no differences (sheets reloaded first). ERC: 0 errors, the same 64
  warnings. Generators (`sheet_03/04/00`), `part_params.txt`, `footprint_map.txt` and
  `placement_top.txt` updated. Parts: 2 fewer (R403, C423). Commit 781b95a.

### DRC sweep after D-054 (2026-12-11)

A batch DRC (Altium stops at 500) and an offline courtyard check over every part:

- **Silk To Solder Mask, 468; Board Clearance, 30.** All are designator text on the top
  overlay: over pads (shown as "Collision" on the board) or over the board edge. None involve
  copper. Designators are placed in the Phase 6 silkscreen pass; they stay until then.
- **Minimum Annular Ring, 2. Fixed.** Two +3V3 vias, (2.85, −4.15) and (8.25, −4.95), were
  0.5 mm with a 0.3 mm hole: a 0.1 mm ring against the 0.12 mm rule. The holes are now 0.25 mm
  (ring 0.125 mm); the pads are unchanged, so no clearance moves.
- **Courtyard overlaps (Mechanical 15), 7.** The batch DRC has no component-clearance check, so
  these came from the offline check:
  - C209 ran 0.1 mm into R624 and 0.01 mm² into R623. **Fixed:** C209 moved 0.1 mm west to
    (7.8, −2.25); its +3V3 via and GND track still land on its pads.
  - C214 overlaps R215 (0.44 mm²) and C405 (0.40 mm²); C213 overlaps L601 (0.12 mm²), R213
    (0.04 mm²) and R215 (0.02 mm²). Open: that cluster has no slack, and moving it pushes the
    pads into the TH_IBUS and TH_OV tracks. It sits where U401's south-side escapes go, so
    those three parts are re-placed in that step.
- `check_objects_drc` in both changed areas: no violations.

### Found while routing the EtherCAT pairs (2026-12-07)

- **The 49.9 Ω PHY pull-ups sit far from the pairs** (Phase 4 auto-placement; no spot was free
  near the chip). Each of the eight PHY lines needs one, to VDD33TXRXx (Microchip SC471248
  p.2-4). The checklist gives no placement distance.
  - Port B's (R440-R443) sit at the west edge beside T404. Their stubs from the pairs would
    be about 9-15 mm.
  - Port A's are scattered: R420 at (18.6, 29.9) and R421 at (20.6, 27.95) at the north-east
    edge, R422 at (18.6, 15.7) and R423 at (25.0, 20.65). Their stubs would be about 11-24 mm,
    and different for P and N. Matching each pair's total length to 0.5 mm (ECAT-5) then needs
    serpentines on the shorter stub.

| ID | Question | Recommendation |
|---|---|---|
| Q-023 | **The PHY pull-up stubs.** (a) Route them as placed on L3, outside the cable-side zones, with each pair's P and N stubs matched. At 100BASE-TX edge rates (3-5 ns rise, **UNVERIFIED**: my recollection of the IEEE 802.3 TP-PMD figure, not checked) a 24 mm stub is about 0.17 ns long, so it acts as a small lumped load. Check link stability and the transmit waveform at bring-up. (b) Re-place the eight resistors beside the PHY or the transformers first. No 0402 spot is free there today, so other parts would have to move. (c) As (b), but each port's four resistors become one 4-resistor array. This is a schematic and BOM change and still needs a spot | **Answered 2026-12-07: (a)**. Done in D-043 (3/n) |

### Found while planning the cable side (2026-12-07)

- **The cable side cannot be routed as the schematic stands.**
  - Inside the zones only L1 has copper: L2-L6 are voided, and `GJD_Layers_ECAT_ISO` allows
    the ISO nets on L1 only. So no two cable-side traces can cross.
  - Two crossings are forced.
- **P and N swap at every common-mode choke.**
  - Each SM453229 transformer has CN above CP on its cable-side edge (pins 7 and 6).
  - Each SRF2012A choke, as the schematic wires it, has CP on pin 1 above CN on pin 4, on the
    side that takes the transformer.
  - Every single-layer path from one to the other arrives with P and N swapped: round the
    choke's north side, round its south side, or with the choke turned 180°.
  - The PHYs correct pair polarity only at 10BASE-T (D-043 (2/n)), so the swap must not
    reach the copper.
- **TX and RX must cross at J401** (port A).
  - D-016 fixes the order 1 TX+, 2 TX-, 3 RX+, 4 RX- on both connectors.
  - J402 (port B) matches its chokes: the TX choke L403 is on the east side, and so are its
    TX pins.
  - J401 does not. Its TX choke L401 sits west and its RX choke L402 east, but its TX pins are
    at the east end, so the TX and RX pairs must cross.

| ID | Question | Recommendation |
|---|---|---|
| Q-024 | **The cable side's two crossings.** (a) Two schematic edits, and no copper crossings. First, swap the windings each choke carries: the P line on pins 4-3, the N line on pins 1-2. Both lines still enter on the transformer side, and a choke's two windings are identical, so nothing changes electrically (the SRF2012A winding diagram is to be re-checked: **UNVERIFIED**). Second, give J401 (EtherCAT IN) the mirror pinout of J402: 1 RX+, 2 RX-, 3 TX+, 4 TX-. A straight 1:1 cable from one board's OUT to the next board's IN then joins TX to RX without relying on Auto-MDIX. All eight cable-side pairs then route on L1, as the checklist asks. (b) Keep the schematic. Allow the ISO nets on L6 inside the zones, and cross through vias: four P/N crossings plus one TX/RX crossing for port A, about 12 vias in the voided zones, against the checklist's "component side" rule. (c) Re-place port A's chokes and transformers. The PHY pairs (D-043 (2/n)) are already routed to T401 (TX) and T402 (RX), so this undoes M6's pair routing | **Answered 2026-12-07: (a)**. Done in D-044 |

- **After D-044 the eight signal pairs fit on L1, but the Bob-Smith network does not**
  (found 2026-12-07 while planning the routes).
  - Each transformer has its centre-tap pads (3/4, `*_CT2`) on its west edge and its cable
    pads (6/7) on its east edge.
  - Each TX or RX path (transformer east pads → choke → connector → board edge) is a
    continuous wall on L1. The Bob-Smith parts on either side of a wall cannot meet.
  - **Port A:** T401's centre tap and C426 (BS_A, at the zone's west edge, bridging to CHASSIS)
    lie west of the TX path. T402's centre tap, R424 and R425 lie east of it. Two crossings.
    - R424 cannot move west: the fit search finds no spot. J401's courtyard reaches y = 26.65,
      and the strip inside the zone's 1.75 mm inset beside the TX pair is under 1 mm wide.
  - **Port B:** C428 (east), T403's centre tap with R444/R445 (middle), and T404's centre tap
    (west) lie in three regions. Two crossings.
  - Under each connector's housing, between its signal pins and mounting pads, there is
    about 1 mm of free L1. That passes one trace per port into the middle region, not two.
- **Smaller item, no decision needed:** the RX-A pair needs about 0.3 mm more room east of
  T402. The TXPA pull-up stub (D-043 (7/n)) at x = 17.9 would sit under 2 mm from it. I will
  shift that stub east and re-size TXNA's bump to keep the pair matched.

| ID | Question | Recommendation |
|---|---|---|
| Q-025 | **The Bob-Smith network's crossings.** (a) Let only the Bob-Smith nets (`TXA_CT2`, `RXA_CT2`, `BS_A` and port B's three) use L6 inside the zones. Each crossing becomes a short L6 link through a narrow channel cut in the zone's L6 keep-out: about two via pairs per port. L2-L5 stay voided under the cable side, and the eight differential pairs stay on L1. These nets carry the centre taps' common-mode current to the 1 nF chassis cap, not the signal, and are not impedance controlled. This amends D-022's "no track or via under the cable-side copper" for these nets only. (b) Stay on L1. Use the gap under each connector's housing for one crossing, and run a pair under a Bob-Smith 0603's body, between its pads, for the other, so that the resistor bridges the pair. No rule change, but traces under parts; not yet checked in detail for port B. (c) Re-place the cable side. C426/C428 must bridge to CHASSIS in the middle column, so this means moving the Bob-Smith caps or the CHASSIS tie-in: a large rework | **Answered 2026-12-07: (a)**. Done in D-045 |

### Open questions from M5

| ID | Question | Recommendation |
|---|---|---|
| Q-017 | **R613's VBUS_FILT exit.** (a) Keep the placement: about 17-21 vias around and in R613's VBUS_FILT pad, 1.0-1.24 A per via at 1 kW continuous (about 20-33 °C local rise by C-011), after moving D402, C406, FB402 and C422. (b) Re-place the input chain's small parts: U204 and its cap move west, so VBUS_FILT gets an L1 neck east of the shunt and a wide L1/L6/L5 channel south to C606/L601 with vias along it | (b), as part of Q-018 |
| Q-018 | **A targeted re-placement pass before M5-M7 go on** (D-036): (1) the input chain around R613/U204 (Q-017 b); (2) U603's feedback network, with the comparator filter caps and test pads beside it, so the divider sits at the FB pin; (3) optionally L602, away from the MCU's analog side (R-18). The power loops placed by hand in D-029 stay as they are. Cost: re-routing parts of M4 (U204, maybe U205/U206). The alternative is patching each spot in place and logging the compromises | Do (1) and (2) now. (3) only if you want R-18 closed in Rev A rather than Rev B |

### Found while routing the 5 V buck (2026-12-07)

- **The LM5163's Type-3 ripple network is spread out** (a Phase 4 miss: D-029 hand-placed the
  converter caps, not this network).
  - RA (R620, 0805, SW5 to RA5) sits 9.7 mm from the SW pin.
  - CA (C611, RA5 to +5V) sits by the output cap, 18.6 mm from RA.
  - CB (C622, RA5 to FB5) sits by the FB pin, 3.2 mm from RA.
  - TI: RA and CA form an RC network across SW and VOUT (datasheet §7.2.2.6), placed by the
    inductor in the layout example (Figure 7-19). Keep the FB node short (§7.4.1 item 8).
  - A search found no free spot for R620 or C611 within 9 mm of the SW node. The board's
    right side (U602, L602, the STM32's VDDA/VREF+ caps, the status LEDs, J603) is full.
    This is the same cluster as R-18.

| ID | Question | Recommendation |
|---|---|---|
| Q-019 | **The LM5163's ripple network.** (a) Route it as placed for Rev A. SW5 runs from pin 8 to RA on L3 between the L2/L4 GND planes (about 10 mm, HV clearance), and the RA node runs to CA on L3 (about 19 mm; about 120 Ω through CA at the switching frequency). Both stay away from the +3V3A/ADC runs. Log it as risk R-19, with bring-up checks (FB ripple, 5 V jitter, ADC noise floor), and fix it with R-18 in Rev B. (b) Re-place the cluster now (Q-018 part 3 after all). L602 moves off the MCU's right side, which frees room for RA and CA by the inductor and CB at the FB pin. Cost: re-placing and re-routing the MCU's right-side caps (C301, C306-C309), the LEDs and parts of M4. There is no free area for L602 today, so this is a wide reshuffle, planned and fit-checked before anything moves | (a) for Rev A, with the cluster rework in Rev B |

### Found while routing the brake option (2026-12-07)

- **The brake chopper's VBUS feed has no room.**
  - The brake parts (Q603, D603, U604, J604 BR+ and J605 BR−) sit at the bottom rim, below the
    three phase stages (Phase 4 placement).
  - VBUS comes no closer than the DC-link strip at y = -15. In between are phase V's driver,
    FETs and low-side GND via field, and phases U and W with their output channels on each side.
  - The only free path is an inner-layer corridor about 0.55 mm wide at x ≈ -4.9. It runs
    between V's driver vias and its GND field, on L3, and on L6 too. A 0.5 mm track there
    carries about 1-2 A per layer.
  - D-018 gives no brake current. PRT-3 asks the chopper, when fitted, to hold the bus at
    ≤ 56 V.

| ID | Question | Recommendation |
|---|---|---|
| Q-020 | **The brake option's rating.** (a) Route it as placed, with VBUS on L3 and L6 through the corridor (about 3 A). Rate the option for a brake resistor of at least 20 Ω, which absorbs about 150 W peak at 56 V. PRT-3 then holds for regen power up to that level; above it, the firmware regen limit (about 55 V) is what keeps the bus down. Rev B moves the brake beside the DC link. (b) Re-place the brake section next to the DC-link strip, sized for the bus current. No rim area near the strip is big enough today (two 14 AWG pads, the PowerDI-5 diode, the FET and the driver need about 12 × 10 mm), so this is a wide reshuffle. (c) Leave the option out of Rev A and rely on the firmware limit and a battery or sinking supply | (a) |

- **New risk R-20 (found while routing it, D-041):** the brake's gate path runs about 18 mm
  from U604 to Q603's gate, over the L2 plane, with R630 at 0 Ω. The gate return shares the
  source vias. Bring-up check, before a brake resistor is connected: scope V_GS at Q603 on the
  first switching edges and compare the overshoot with the EPC2367's gate rating.

| ID | Question | Recommendation |
|---|---|---|
| Q-021 | **R630's value (the brake's gate resistor).** (a) Keep 0 Ω for Rev A. The option is DNP, so if the V_GS overshoot comes near the EPC2367's gate rating at bring-up, fit a few ohms in R630; no layout change is needed. (b) Set a damping value in the schematic now, from the EPC2367's gate charge and an estimate of the loop inductance. (c) Re-place R630 beside U604's OUT pin to shorten the loop. That needs a fit-check of an area holding U604's caps, R632, the +5V run and J605's keep-out, so it belongs with the Rev B brake move | (a); asked at the Phase 5 review |

### Found while routing U601 (2026-12-07)

- **TP403, the ECAT_SYNC1 test pad, is far from its net.**
  - The auto-placer left it at (-20.95, 8.05).
  - ECAT_SYNC1 runs between U401 pin 18 at about (-3.25, 9.05), R406 (the SYNC1 pull-down) at
    (-7.9, 7.2) and the MCU's pin 43 at about (11, 9.5). TP403 sits 13 mm west of R406.
  - A fit search with the power keep-outs honoured found no free spot within 9 mm of
    (-4, 8). That area holds the LAN9252, its caps and the VBUS_FILT channel. TP403 stays
    where it is for now.

| ID | Question | Recommendation |
|---|---|---|
| Q-022 | **TP403 (ECAT_SYNC1 test pad).** (a) Keep it and route SYNC1 to it as a 13 mm stub in M7/M8. SYNC1 is a low-rate sync pulse, and a 13 mm stub is electrically short. (b) Move it beside the SYNC1 route in M7 if M6/M7 leave a spot near R406. (c) Remove it from the schematic and probe SYNC1 at R406's pad | (b), falling back to (a); asked at the Phase 5 review |

### Answers to the M5 questions (2026-12-07)

| ID | Answer | Done in |
|---|---|---|
| Q-017 | (b): re-place the input chain's small parts | D-036 part 1 |
| Q-018 | Parts (1) and (2) now. L602 is not moved: R-18 stays open for Rev B | D-036 |
| Q-019 | You left it to me. My choice is (a): route as placed for Rev A. There is no free area for L602, and (b) would reshuffle the whole right side after Phase 4's approval. New risk **R-19**: the LM5163's RA sits 10 mm from its SW pin and CA 19 mm from RA. SW5 to RA and the RA node to CA run on L3 between the L2/L4 GND planes, at least 0.5 mm from other L3 copper. Bring-up: 5 V ripple and FB ripple on a scope, the switching frequency's jitter, and the ADC noise floor with the buck loaded. Rev B: re-place the cluster together with R-18 | M5 (U602) |
| Q-020 | (a): route the brake as placed, rated for a brake resistor of at least 20 Ω (2.8 A, about 157 W peak at 56 V). Capacity by IPC-2221 at a 20 °C rise (D-020 stackup): a 0.5 mm track carries about 1.0 A on L3 (1 oz) and about 3.2 A on L6 (2 oz), so about 4 A with both through the corridor. **PRT-3 amended:** the brake holds ≤ 56 V for regen up to about 150 W; when the brake is the only sink, the firmware regen limit caps regen at that. Rev B: move the brake beside the DC link (with R-18 and R-19) | D-041 |

## Phase 6: outputs, BOM and bring-up (started 2026-12-11)

### D-071: fabrication outputs (Gerber, drill, ODB++, IPC-2581) and their check (2026-12-11)

- **OutJob `GaN_Joint_Drive_Fab.OutJob`**, made from Altium's stock `Fabrication.OutJob` template
  and edited with `edit_outjob` (added to the project). Outputs go to
  `Project Outputs for GaN_Joint_Drive/Outputs/Fab` (git-ignored; the release copies are in
  `release/RevA`).
  - **Gerber:** RS-274X, inch 2:5. Plotted: both legends, pastes and masks, the six copper layers
    (Top, Mid 1-4, Bottom: every layer here is a signal layer carrying the plane pours), and
    Mechanical 1.
  - **Not plotted:** Keep-Out (its mounting-hole rings would read as cut-outs; some fabs take
    `GKO` as the outline), Mechanical 13/15 (assembly outlines, courtyards) and the pad masters.
  - **NC drill:** plated and non-plated in separate files; the two creepage slots come out as
    routed slots.
  - **ODB++** (copied from Altium's Bluetooth Sentinel example and set to this board's layers) and
    **IPC-2581** rev B.
  - Removed from the template: the ASCII PcbDoc export, the footprint-comparison report and the
    PCB print.
- **Board outline added on Mechanical 1:** one 0.1 mm arc, r = 37 mm about the origin (the board
  shape is a plain circle, two 180° segments). The fab needs the outline as a layer; Mechanical 1
  was empty. Nothing else on the board changed.
- **Check, `tools/outputs/check_gerbers.py`** (a small RS-274X / Excellon reader; the pad list comes
  from a board dump, `tools/outputs/board_pads.psv`):
  - drill: 897 vias (314 × 0.20, 70 × 0.25, 513 × 0.30 mm), 7 wire holes 2.3 mm, 3 × 0.991 mm
    Tag-Connect holes and 3 × 2.7 mm mounting holes (non-plated), 2 slots 1.0 × 2.2 mm
    (non-plated): 912 in all;
  - outline: one circle of r 37.000 mm in `GM1`;
  - **mask (the D-068 check carried here):** no opening centred on a via without a pad, on either
    side; every opening belongs to a pad (859 flashes and 35 regions on top for 899 pads, 5 pads
    sharing an opening; 33 on the bottom); no pad without an opening; 273 vias inside pad openings
    (via-in-pad, filled and capped);
  - every copper, mask, paste and legend feature within r 36.49 mm.
  - First run: 89 "via openings" on top. They were 0402 pad openings with the via at the pad centre,
    so the check now asks whether a pad sits at the same spot.
- **Via census** (board, by script): 394 × 0.6/0.3, 119 × 0.55/0.3, 314 × 0.45/0.2, 70 × 0.5/0.25,
  all through. The Phase 5 summary's "73 at 0.55/0.3" predates D-069's 46 stitching vias;
  corrected there.
- **Fab notes:** `docs/fab_notes.md` (GJD-FAB-A): stackup and layer files, impedance control on L3,
  the drill table, POFV and tenting, questionnaire notes, and the check above.
  - **Tg 155** is recommended if JLCPCB offers it on JLC061621-3313; F1 records only that both
    grades exist. The outer copper carries the 40 A overload.

### D-072: schematic print clean-up (2026-12-11)

The first schematic PDF (`GaN_Joint_Drive_Assembly.OutJob`, Documentation container) showed, on
every sheet:

- **Port cross-references** (`GaN_Joint_Drive[7F], 03_Controller[6G]`) running off the left border
  and over parts (Q101's and Q121's labels, U202-U204's inputs, C422/R402, C606).
  - They come from the project option `AutoCrossReferences=1`. Set to 0 in the PrjPcb.
  - The 14 `CrossRef` parameters that Altium held in memory (sheet 02) were removed by script.
  - The sheet-level port names and the top sheet still show the connectivity.
- **Title block:**
  - the Altium logo over the project name;
  - a text frame saying the document is "the property of Altium Limited";
  - `=VersionControl_ProjFolderRevNumber` / `=VersionControl_RevNumber`, which print 40-character
    hashes over each other;
  - REV printing empty (`=ItemRevision`).
  - The logo and frame are removed; the three revision fields now read `=Revision` (A).
- **Sheet 02's title** ran past the title block: now "Current sensing and comparators" (also in
  `title_blocks.pas`).
- **Sheet 1's notes** were stale: "68 mm round board" → 74 mm (MEC-1, D-026); "(60 V max)" →
  "(24-58 V, survives 60 V)" (PWR-1).
- **A trap, for the record:** after the project file changed on disk, the next print left every
  parameter-based field empty except the title. Compiling the project (and reloading sheet 02)
  brought them back. Print only after a compile.
- **Checks:**
  - PDF text: 0 cross-references, 0 "Altium", no hash, and every page has the project, approvals,
    drawing numbers, sheet number and revision;
  - `preview_eco`: no differences (the netlist is unchanged);
  - ERC: the same 2 waived one-pin UART nets (D-060) and the Phase 2 warning classes.
- **Tool:** `tools/schgen/title_block_fix.pas`.
- **Left as is:** DESIGN ITEM prints empty, since `=Item` is reserved by the managed project like
  `=ItemRevision`. Nothing refers to it.

### D-073: BOM, LCSC sourcing and the LED choice (2026-12-11)

- **Source of truth:** the board's own pick-and-place (`GaN_Joint_Drive_Assembly.OutJob`, CSV, mm,
  relative to the board centre). It lists the 277 parts. `part_params.txt` still lists RN401-RN404
  and TP201-TP204 (removed in D-054 and D-050), so it supplies data only.
- **Sourcing, checked 2026-12-11 by two research passes** (JLCPCB's parts-search service and LCSC's
  product-detail service; an LCSC number is recorded only where that service showed the same MPN):
  - **Passives (55 spec lines):** one LCSC part each, meeting or exceeding value, tolerance,
    voltage, dielectric (X7R where X7R is asked; X5R Basic parts rejected) and size.
    - 0.1 % resistors are thin film at ≤ 25 ppm.
    - The ≥ 100 V 0805 resistors are UNI-ROYAL/Yageo parts listed at 150 V.
    - The 2 kV Bob-Smith cap is FH 1206B102K202NT (C9196, Basic). It is a standard 3.2 × 1.6 mm
      1206, so it fits `C1206_2KV_SLOT` (2.0 mm gap plus slot).
    - Five lines take a higher voltage than asked (10 nF 50 V Basic for 16 V; 10 µF 0805 16 V;
      1 µF 0603 25 V; 22 µF 1210 25 V; 4.7 µF 0603 16 V). Same or less DC-bias loss, so no
      calculation changes.
    - `tools/outputs/sourcing_passives.csv`.
  - **Parts chosen by MPN (39):** 31 on LCSC with stock, 3 listed with zero stock, 4 not listed,
    and J301 (a footprint, nothing placed). `tools/outputs/sourcing_mpn.csv`.
- **Decision: keep every analysed part and source the missing ones globally (JLCPCB's
  global-sourcing or consigned-parts route) rather than substitute unanalysed parts.** Each was
  chosen for a computed reason. The fitted parts that LCSC can't supply today:

  | Part | Qty | Why it stays | LCSC | Digi-Key (2026-12-11) |
  |---|---|---|---|---|
  | EPC2367 (Q101-Q142) | 6 | The power stage (D-005, C-003) | Not listed | In stock (45,006 at Phase 1) |
  | Samsung CL32B475KCIZNWE (DC link) | 18 | DC-bias derating in C-002 and D-006 (1.77 µF at 48 V) | C7229285, 0 stock | 44,767 |
  | Würth 7443330047 (L601) | 1 | Input-filter saturation and loss (C-002) | Not listed | 351 |
  | Würth 875575957003 (C606) | 1 | Bulk damping (C-002) | Not listed | 91 |
  | TDK CGA6N3X7R2A225K230AB (C607/C608) | 2 | LM5163 C_IN at 100 V | C6112656, 0 stock | 88,973 |
  | NDK NX2016SA-24M-EXS00A-CS08664 (Y301) | 1 | HSE load (D-061) | C6622768, 0 stock | 35,342 (as CS08664-24M) |

  - **Low stock, order early:** TDK SPM7054VC-470M-D (L602), 3 at LCSC for 1 needed (Digi-Key
    19,570).
  - **Also thin:**
    - LMG1210RVRR 243 (3 needed);
    - TPS48000QDGXRQ1 185 (1);
    - SM02B-GHS-TB 180 (1);
    - Walsin 8.2 nF 630 V for C605, 415 (1). The alternative found is PSA FM21X822K251ECG, 250 V,
      100 in stock.
  - **Listings pinned on purpose:**
    - SMDJ60CA to the Littelfuse entry C2649874 (other makers use the same string);
    - 24LC32AT-I/OT to C616245 (C2653493 is marked "no longer manufactured").
  - **Changed since Phase 1:**
    - SRF2012A-801Y (C913247) and SiT1602BI-71-33E-25.000000 (C796465) are now on LCSC;
    - AS5047U is listed as "AS5047U-HTSM" (C2153630), the 7-inch reel code of the same part.
- **LEDs (the resistors fix the forward voltage):**
  - **D301, status, from +3V3 through R302 1 kΩ, PC13 sink ≤ 3 mA:**
    - the design point of ≈ 1.2 mA needs V_F ≈ 2.1 V;
    - KENTO KT-0603G is a true green (V_F 2.6-3.1 V at 5 mA, about 2.4 V at 1 mA): about 0.9 mA,
      and about 0.5 mA in a high bin;
    - **chosen: Everlight 19-217/G7C-AN1P2/6T (C2986030)**, AlGaInP yellow-green, V_F 1.7-2.4 V at
      20 mA, about 1.8 V at 1-2 mA: ≈ 1.5 mA;
    - JLCPCB has no Basic green or yellow-green 0603.
  - **D302/D303, red:** KENTO KT-0603R (C2286, Basic), about 1.86 V at 1 mA: ≈ 1.4 mA.
  - **D602, power, from +5V through R626 1.1 kΩ:** KT-0603G (C12624) replaces Würth 150060GS75000,
    which is not on LCSC. At least 1.7 mA (V_F max 3.1 V), about 2.3 mA typical. MPN changed in
    `sheet_06_power_protection.py`, `part_params.txt` and on the sheet.
  - **Polarity trap:** both makers number the cathode pin 2, while the footprint (`LED0603_WE`, from
    Würth) has the cathode on pad 1. The pads match; the assembler must orient by the cathode mark,
    not the pin number. This is noted in the BOM, on the assembly drawing and in bring-up step 0.1.
- **Outputs:** `tools/outputs/make_bom.py` writes three files to `Outputs/Assembly`:
  - `GaN_Joint_Drive_RevA_BOM_JLCPCB.csv`: JLCPCB's Comment / Designator / Footprint / LCSC Part #
    columns, plus manufacturer, MPN, quantity and route;
  - `GaN_Joint_Drive_RevA_CPL_JLCPCB.csv`: Designator / Mid X / Mid Y / Layer / Rotation, with
    Altium's rotations, to be checked in JLCPCB's placement preview;
  - `GaN_Joint_Drive_RevA_BOM_full.csv`: every designator, with its route.
  - **Counts:**
    - 247 placements (244 top, 3 bottom) on 92 BOM lines;
    - 10 DNP (the brake option, D-004);
    - 20 pad-only items (test pads, J301, the wire holes);
    - part types: 19 Basic, 3 Preferred, 67 Extended (each Extended type carries JLCPCB's loading
      fee) and 3 not on LCSC;
    - routes: 217 placements from LCSC, 1 low stock, 29 by global sourcing.
- **On the schematic:** `tools/schgen/apply_part_sourcing.pas` wrote 578 hidden parameters from
  `part_sourcing.txt`: LCSC on every sourced part, and Manufacturer and MPN on the parts chosen at
  BOM time (passives and LEDs). `preview_eco`: no differences.
- **Requirement checks:**
  - MFG-3: nothing below 0402, no BGA (the 0402 arrays went in D-054);
  - PWR-2: every resistor with bus voltage across it (R217/R218, R602, R605, R615, R620) is rated
    150 V; every capacitor on the bus or a phase node is ≥ 100 V (C605 630 V, C426/C428 2 kV);
  - MFG-2 is open until the BOM is frozen at order: the global-sourcing lines need buying.

### D-074: assembly drawing and the release set (2026-12-11)

- **Assembly drawing GJD-ASY-A** (`tools/outputs/assembly_drawing.py`, A3, vector PDF, 2 sheets).
  - Drawn from a board dump (`tools/outputs/board_assembly.psv`: components, Mechanical 13 body
    outlines, overlay pin-1 marks, pads), not printed from Altium. Altium's assembly print could show
    only the 52 designators on the silkscreen (D-068). The other 225 have no assembly-layer text.
  - **Sheet 1:** the top side at 3:1. Each designator is placed inside its body outline, sized to
    fit (0402s about 1.2 mm on paper). The 10 DNP parts are hatched, and the notes list DNP and
    pad-only items.
  - **Sheet 2:** the bottom side, seen from below (mirrored), with a 10:1 detail of the encoder
    pocket: U501, C501 and C502 inside the 11 mm circle.
  - Preview: `docs/figures/p6_assembly_top.png`.
- **Release set** `release/RevA/` (tracked; `Project Outputs*` is git-ignored), built by
  `tools/outputs/package_release.py`:
  - the Gerber/drill zip with the fab notes inside;
  - ODB++;
  - the JLCPCB BOM and CPL, and the full BOM;
  - the schematic and assembly PDFs;
  - the bare-board STEP;
  - a README with the order steps;
  - `MANIFEST.sha256`.
  - IPC-2581 (8 MB) is left to the OutJob.
- **Bring-up plan issued** (`docs/bringup_plan.md`):
  - 0.6 checks the board against the drawing and the full BOM;
  - 7.5 adds the thermal camera on the via fields at 42 A (D-035);
  - 3.11 points at the impedance-controlled order;
  - MFG-1/MFG-2 point at the release files and the sourcing routes;
  - a D-073 row covers the globally sourced reels.

### Phase 6 summary (2026-12-11)

- **Release set `release/RevA/`, ready to order** (D-071 to D-074):

  | Drawing | File(s) | Made by |
  |---|---|---|
  | GJD-FAB-A | Gerber/drill zip (13 Gerbers, 3 drill files, report, fab notes); ODB++; `docs/fab_notes.md` | `GaN_Joint_Drive_Fab.OutJob` |
  | GJD-BOM-A | JLCPCB BOM, full BOM; JLCPCB CPL | `tools/outputs/make_bom.py` from the board's pick-and-place |
  | GJD-SCH-A | Schematic PDF, 7 sheets | `GaN_Joint_Drive_Assembly.OutJob` (Documentation) |
  | GJD-ASY-A | Assembly drawing, 2 A3 sheets, all 277 designators | `tools/outputs/assembly_drawing.py` |
  | | Bare-board STEP; README with the order steps; `MANIFEST.sha256` | OutJob; `package_release.py` |

- **Checks on the release:**
  - Gerbers and drill files: 897 vias, 912 holes; no via openings in either mask; every opening on
    a pad and every pad opened; all features inside the 74 mm edge (`check_gerbers.py`, PASS);
  - the copper layers rendered from the Gerbers (`p6_gerber_copper.png`) match the board;
  - `preview_eco`: no differences after every schematic edit; ERC unchanged (2 waived);
  - every one of the 59 requirements maps to a bring-up step (script check);
  - `sha256sum -c MANIFEST.sha256`: 11 of 11 OK, with git told to store the folder byte for byte.
- **Found and fixed in Phase 6:**
  - **No outline layer for the fab:** Mechanical 1 was empty. Added a 0.1 mm circle. The Keep-Out
    layer is kept out of the Gerbers, because a fab could read its mounting-hole rings as
    cut-outs (D-071).
  - **Schematic print:** port cross-references over parts and off the sheet; an Altium logo and an
    "Altium property" notice in every title block; revision hashes printed over each other; REV
    empty; sheet 1 still said 68 mm (D-072).
  - **A print after a project-file change came out with every title-block field empty.**
    Compiling first fixes it (D-072).
  - **The Phase 5 summary's via count** missed D-069's 46 stitching vias. Corrected (D-071).
  - **LED forward voltage:** a green LED picked by colour would run D301 at 0.5-0.9 mA instead of
    1.2 mA; D301 is now an AlGaInP yellow-green part. The Würth power LED is not on LCSC; replaced
    (D-073).
  - **LED pin numbering:** the chosen LEDs call their cathode pin 2, while the footprint's cathode
    is pad 1. Flagged for the assembler (D-073).
  - **29 placements cannot come from LCSC**, the six GaN FETs and the 18 DC-link caps among them.
    Kept, and sourced globally (D-073).
  - **ECAT-3 had no named bring-up step;** now Stage 8 and §12.
- **Figures:**
  - `docs/figures/p6_gerber_copper.png` (the six copper layers from the released Gerbers);
  - `p6_assembly_top.png` (assembly drawing, top).
- **Left open at the end of the design phases:**
  - **Q-004** (motor parameters): firmware only; bring-up Stage 7 waits for the motor.
  - **MFG-2:** re-check stock and buy the global-sourcing lines at order time.
  - **Settled only on hardware** (each has a bring-up step):
    - GaN dv/dt immunity and dead time (4.1-4.4);
    - the via fields' overload temperature (7.4, 7.5);
    - the LAN9252 register addresses and GPIO configuration (3.6-3.8, D-054, D-057);
    - the IEEE 802.3 hipot levels (Stage 8, UNVERIFIED until read in the standard).
  - **Rev B list:**
    - R-18 and R-19: re-place L602 and the LM5163 cluster away from the MCU's analog pins;
    - R-20 and D-041: move the brake beside the DC link;
    - whether ETG.1300 needs the RUN and link indicators that D-062 removed (UNVERIFIED);
    - Q-016: Kelvin pairs, if Stage 3.2/4.5 shows phase-to-phase noise differences.
