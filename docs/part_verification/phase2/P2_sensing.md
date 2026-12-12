# P2 sensing chain: verified pin tables and application guidance

Rev A, 48 V GaN three-phase drive. Compiled 2026-12-06 from the manufacturers' own documents only.
Every fact carries a citation (document, revision, page, table/figure). Labels used:

- **UNVERIFIED**: the source does not state it. The reason is given. Nothing was filled in from memory.
- **DERIVED**: my arithmetic on cited datasheet numbers. Check it before you rely on it.
- **DESIGN NOTE**: an engineering observation about this board. It is not a datasheet statement.

Page numbers are the printed page numbers of each PDF. TI and Vishay package-drawing pages have no printed number, so for those I give the PDF page.

## 0. Sources (all fetched 2026-12-06)

| Part | Document | Revision / date | Where it came from | Local copy |
|---|---|---|---|---|
| INA241A1 | TI SBOSA30D | Rev D, Mar 2022, revised Dec 2024. Package addendum dated 8-Nov-2025 | ti.com/lit/ds/symlink/ina241a.pdf | `p2/sense/dl/ina241a.pdf` |
| TLV9024 | TI SNOSDA3H | Rev H, Jun 2020, revised Nov 2025. Package addendum dated 2-Dec-2026 | ti.com/lit/ds/symlink/tlv9024.pdf | `p2/sense/dl/tlv9024.pdf` |
| WSK1216 | Vishay Dale doc 30189 | Revision 20-Nov-2026 | vishay.com/docs/30189/wsk1216.pdf | `p2/sense/dl/wsk1216.pdf` |
| NCU15XH103F60RC | Murata product page | accessed 2026-12-06 | pim.murata.com product detail page | (page text) |
| NCU15XH103F60RC | Murata R-T data "Reference NC-R4059" | asset NTHCG575, lastModified 2026-01-08 | "Resistance VS. Temperature (Reference Values)" link on the product page | `p2/sense/dl/murata/rt_NTHCG575.txt` |
| NCU15 series | Murata spec sheet JEWB01BR-3800O | asset lastModified 2026-10-08 (25 pages) | "Specification sheet" link on the product page | `p2/sense/dl/murata/spec_NCU15.pdf` |
| STM32G474 | ST DS12288 | Rev 6, Nov 2021 | st.com/resource/en/datasheet/stm32g474re.pdf | `p2/sense/dl/st/ds12288.pdf` |
| STM32G4 | ST RM0440 | Rev 9, Mar 2025 | st.com/resource/en/reference_manual/rm0440-... | `p2/sense/dl/st/rm0440.pdf` |

"Latest revision" check: TI's `symlink` URLs always serve the current revision. ST's `resource/en/datasheet` URL served Rev 6. I could not load the ST product page to cross-check, because the request timed out. Vishay's datasheet link on the product page (doc 30189) served the 20-Nov-2026 revision.

---

## 1. TI INA241A1 (SBOSA30D), DDF package (SOT-23-THIN-8)

Orderable part: INA241A1IDDFR, Active, "SOT-23-THIN (DDF) | 8", 3000/T&R, marking 2PH3, MSL Level-1-260C-UNLIM (package addendum p.28). Gain 10 V/V for A1/B1 (Table 4-1, p.2). The pin table applies to the D, DDF and DGK packages, which share one pinout (Table 5-1, p.2-3; Fig 5-1 shows the DDF top view).

### 1.1 Pin table (Fig 5-1 p.2; Table 5-1 p.2-3)

| Pin | Name | TI type | Description (TI) |
|---|---|---|---|
| 1 | IN- | Input | Negative input. High-side: load side of shunt. Low-side: ground side of shunt. |
| 2 | GND | Ground | Ground. |
| 3 | REF2 | Input | Reference 2 voltage, 0 V to VS. See sec 7.4 for connection options. |
| 4 | NC | Ground | Reserved. Connect to ground. |
| 5 | OUT | Output | Output voltage. |
| 6 | VS | Power | Power supply, 2.7 V to 20 V. |
| 7 | REF1 | Input | Reference 1 voltage, 0 V to VS. See sec 7.4 for connection options. |
| 8 | IN+ | Input | Positive input. High-side: bus-voltage side of shunt. Low-side: load side of shunt. |

The CSV is `p2/INA241_DDF_pins.csv`. Altium types: Ground maps to Power, so GND and NC are typed Power.

Absolute maximum ratings (sec 6.1, p.4):
- VS: 22 V.
- Differential VIN+ - VIN-: -30 V to 30 V.
- Common mode: -20 V to 120 V.
- REF1, REF2 and NC inputs: GND - 0.3 V to VS + 0.3 V.
- Output: GND - 0.3 V to VS + 0.3 V.

Recommended operating conditions (sec 6.3, p.4): VCM -5 V to 110 V (48 V nominal), VS 2.7 V to 20 V.

### 1.2 NC pin
- Connect it to ground. Table 5-1 (p.2) gives its type as "Ground" with the description "Reserved. Connect to ground."
- Fig 8-3 (p.25), the recommended layout for DDF/D/DGK, routes NC (pin 4) to a via to the ground plane.
- Its absolute maximum rating is the same as the REF pins: GND - 0.3 V to VS + 0.3 V (p.4).

### 1.3 Input filter / series input resistors: **UNVERIFIED (not in SBOSA30D)**
- I searched the whole of SBOSA30D Rev D for "filter", "series", "resistor" and "impedance". It has no input-filtering section. It does not say whether series input resistors are allowed. It gives no maximum resistor value and no gain-error formula for external input resistance. So the "max value before gain error suffers" cannot be taken from this datasheet.
- What the datasheet does give:
  - IB (IB+, IB-, VSENSE = 0 mV) is 25 / 35 / 45 µA min/typ/max (Table 6.5, p.5).
  - Sec 7.3.1.3 (p.16) says the bias current is 35 µA typical and constant over the whole common-mode range.
  - Fig 6-18 (p.10, typical, INA241x1) shows IB+ and IB- moving in opposite directions as VSENSE changes. Read from the graph, they are roughly +390 µA and -280 µA at VSENSE = ±2 V, crossing at about 35 µA at 0 V. So the input looks resistive to a differential signal.
- **DERIVED (from a typical graph, not a TI spec):**
  - The slope of Fig 6-18 is about (390 - 35) µA / 2 V ≈ 0.18 mA/V per pin, which gives an effective differential input resistance of about 5.6 kΩ.
  - A matched series resistor Rs on each input would then divide the signal by roughly 2·Rs/5.6 kΩ. That is about 0.36 % for Rs = 10 Ω, or about 36 times the A1 gain-error spec of 0.01 % max.
  - Mismatch between the two Rs would also turn the 35 µA bias current into an offset: 35 µA × ΔRs.
  - Conclusion: do not add series input resistors on the strength of this datasheet. If an input RC is wanted for PWM edges, ask TI E2E or the INA241 EVM documentation for a figure, or measure it. Record it as an open question for the design review.

### 1.4 Supply bypass
- TI recommends 0.1 µF, placed as close to the supply and ground pins as possible. Add more decoupling for noisy or high-impedance supplies (sec 8.3.1 p.24; repeated in sec 8.4.1 p.24).
- Fig 8-3 (p.25) shows CBYPASS from VS (pin 6) to a ground-plane via right beside pins 6 and 7.

### 1.5 Output, RC filter and ADC driving
- **UNVERIFIED (not in SBOSA30D):** the datasheet has no output RC-filter or ADC-driving recommendation. It gives only the following related points.
- Maximum capacitive load is 1 nF with no isolation resistor and no sustained oscillations (Table 6.5, p.6).
- Output swing (Table 6.5, p.6; RL = 10 kΩ to GND; -40 °C to 125 °C):
  - To the VS rail: VS - 0.07 V typ, VS - 0.2 V max.
  - To ground: 8 mV typ, 20 mV max (VREF1 = VREF2 = 0 V).
- The gain-error spec applies only for (GND + 50 mV) < VOUT < (VS - 200 mV) (p.6).
- Output impedance vs frequency is in Fig 6-24 (p.11, typical). Read from the graph, it is about 0.1 Ω up to a few kHz, roughly 5 Ω at 100 kHz and roughly 70 to 100 Ω at 1 MHz.
- Bandwidth is 1.1 MHz at all gains. Settling is 1 µs to 1 % and 1.5 µs to 0.5 %. Slew rate is 8 V/µs (p.6).
- Sec 7.4.3.4 (p.20) covers a resistor-divider reference. If the REF pins are biased from a divider, read the output differentially against the divider voltage, or buffer the divider with an op amp. TI does not recommend using the output single-ended in that configuration. The REF pins are meant to go directly to supply, ground or a low-impedance reference.
- **DERIVED:** any capacitor at the ADC pin larger than 1 nF needs a series resistor. That resistor is then the RAIN in STM32 Table 67 (see section 5).

### 1.6 The schematic's reference connection (REF1 to VS, REF2 to GND) is the datasheet's mid-supply mode
- Eq 1 (sec 7.4.1, p.17): VOUT = G·(VIN+ - VIN-) + (VREF1 + VREF2)/2. TI states there is no operational difference between the two REF pins.
- Sec 7.4.3.2 and Fig 7-6 (p.19): one REF pin to VS and the other to GND sets VOUT = VS/2 at zero input. The offset is ratiometric to the supply. Fig 7-6 and the motor example in sec 8.2.1.2 (p.23) both use REF1 to VS and REF2 to GND, which matches this design. Fig 8-3 (p.25) shows the same strapping in the layout.
- Reference-divider accuracy for A1 with REF1 = VS and REF2 = GND is ±0.002 % typ, ±0.005 % max (p.6).
- **DERIVED, for VS = 3.3 V and a 1 mΩ shunt:**
  - Zero-current output is 1.65 V and sensitivity is 10 mV/A.
  - The gain-error-specified window of 0.05 V to 3.10 V corresponds to -160 A to +145 A.
  - The A1 offset of 20 µV max (p.5) is 20 mA equivalent.

### 1.7 Other application facts used in layout
- Connect the inputs to the shunt with a Kelvin (4-wire) connection (sec 8.4.1, p.24).
- Enhanced PWM rejection: after a large common-mode dV/dt edge the output is held for 1 µs. This works up to 125 kHz PWM, or when edges are at least 3 µs apart (sec 7.3.1.1 and Fig 7-1, p.16).
- IQ is 2.5 mA typ and 3 mA max at 25 °C, and 3.2 mA max over temperature. A1 noise is 62 nV/√Hz (Table 6.5, p.7).

---

## 2. TI TLV9024 (SNOSDA3H), RTE package (WQFN-16, 3 x 3 mm)

Orderable part: TLV9024RTER, Active, "WQFN (RTE) | 16", 3000/T&R, NIPDAU, Level-1-260C-UNLIM, marking TL9024 (package addendum, PDF p.38). The package is listed on p.1 as RTE (WQFN, 16), 3.00 mm x 3.00 mm. TLV902x has open-drain outputs; TLV903x is the push-pull version (p.1, sec 6.3 p.21).

### 2.1 Pin table (sec 4.3, Fig 4-7 p.5; Table 4-3 p.5-6, WQFN column)

| Pin | Name | TI type | Description (TI) |
|---|---|---|---|
| 1 | V+ | - | Positive supply |
| 2 | IN1- | I | Negative input, comparator 1 |
| 3 | NC | - | No internal connection. Leave floating or GND. |
| 4 | IN1+ | I | Positive input, comparator 1 |
| 5 | IN2- | I | Negative input, comparator 2 |
| 6 | IN2+ | I | Positive input, comparator 2 |
| 7 | IN3- | I | Negative input, comparator 3 |
| 8 | IN3+ | I | Positive input, comparator 3 |
| 9 | IN4- | I | Negative input, comparator 4 |
| 10 | NC | - | No internal connection. Leave floating or GND. |
| 11 | IN4+ | I | Positive input, comparator 4 |
| 12 | V- | - | Negative supply |
| 13 | OUT4 | O | Output, comparator 4 |
| 14 | OUT3 | O | Output, comparator 3 |
| 15 | OUT2 | O | Output, comparator 2 |
| 16 | OUT1 | O | Output, comparator 1 |
| PAD (17) | Thermal Pad | - | Connect directly to V- pin. |

The CSV is `p2/TLV9024_RTE_pins.csv`. Pin types: outputs are OpenCollector (open drain, sec 6.4.1.1 p.21). NC pins are Passive. V-, V+ and PAD are Power.

Notes on the table:
- Table 4-3 footnote 1 (p.6): some manufacturers swap the names of channels 1 and 2. Electrically the pinouts are identical; only the channel naming differs.
- Fig 4-7 (top view): pins 1-4 run down the left side, 5-8 along the bottom, 9-12 up the right side, and 13-16 along the top. Pin 16 (OUT1) is at the top-left, next to pin 1.

### 2.2 Exposed thermal pad: what it must connect to
- **Connect it directly to V-.** This is stated twice: the NOTE under Fig 4-7 (p.5) and the Table 4-3 row "Thermal Pad / PAD" (p.6).
- On this board, with a single 3.3 V supply, V- is GND (sec 7.3, p.34).
- Drawing RTE0016C (outline, PDF p.79):
  - The pad is labelled pad 17, square 1.68 ± 0.07 mm.
  - Note 3 says the pad must be soldered to the PCB for thermal and mechanical performance.
- RTE0016C example land pattern (PDF p.80):
  - Pad 17 is (□1.68) mm.
  - The 16 pins use (0.6) x (0.24) mm pads at 0.5 mm pitch, with a (2.8) mm span.
  - Vias of (Ø0.2) mm are optional.
  - Note 4 points to SLUA271. Note 5 says vias are optional and, if used, should be filled, plugged or tented.
- Symbol: give the pad designator 17 so the symbol matches the TI footprint numbering. Wire it to V-/GND on the schematic, or connect it inside the symbol.

### 2.3 Bypass capacitor
- Use a low-ESR 0.1 µF ceramic at each device, directly between the supply pin and ground (sec 7.3, p.34). TI gives the reason: fast output edges and narrow current spikes during switching can make un-bypassed supplies ring and cause false triggering.
- Layout (sec 7.4.1, p.34):
  - Put the cap as close to the supply pin as possible, on a solid ground plane.
  - Keep output traces away from input traces.
  - Place any input series resistor close to the device.
  - A series output resistor under 100 Ω can damp ringing on long traces.

### 2.4 Hysteresis
- **There is no internal hysteresis** (sec 6.4.5, p.23). Near zero differential input the output can chatter on the device's own wideband noise. TI recommends adding external hysteresis when the input signal moves slowly.
- External hysteresis circuits (sec 7.1.2, p.25-27):
  - **Inverting, 3 resistors** (Fig 7-3, Fig 7-4):
    - VA1 = VCC·R2 / ((R1‖R3) + R2) (Eq 1).
    - VA2 = VCC·(R2‖R3) / (R1 + (R2‖R3)) (Eq 2).
    - ΔVA = VA1 - VA2 (Eq 3).
  - **Non-inverting, 2 resistors plus VREF on IN-** (Fig 7-5, Fig 7-6):
    - VIN1 = R1·VREF/R2 + VREF (Eq 4).
    - VIN2 = [VREF·(R1 + R2) - VCC·R1] / R2 (Eq 5).
    - ΔVIN = VCC·R1/R2 (Eq 6).
- **With open-drain outputs** (sec 7.1.2.3, p.27):
  - When the output is high, the pull-up resistor is in series with the feedback resistor, so the feedback resistor becomes R2 + RPULLUP in the equations.
  - TI recommends a pull-up at least 10 times smaller than the feedback resistor.
  - In Fig 7-3 the feedback resistor is the one labelled R3. That is my reading of the figure.
- **DESIGN NOTE (my observation, not TI's):**
  - The comparator outputs are wire-ORed into the timer break input. If hysteresis feedback comes from the shared wired-OR node, one comparator tripping pulls every other comparator's IN+ network low and shifts their thresholds too.
  - TI's equations assume one comparator per output node. The window-comparator example (sec 7.2.1, Fig 7-7, p.27-28) wire-ORs two outputs and uses no hysteresis.
  - Decide this before the schematic is frozen. One option is no hysteresis on channels whose trip is latched downstream. Another is per-channel feedback taken before the OR, which needs isolation parts. This is a design choice; the datasheet does not cover it.

### 2.5 Output pull-up guidance (sec 6.4.1.1, p.21 unless noted)
- The pull-up can go to any voltage from 0 V to 5.5 V, independent of VS. This allows logic-level translation and wire-OR.
- TI recommends a pull-up current of **100 µA to 1 mA**.
  - A lower resistor value gives a faster rise but a higher VOL and more power.
  - Rise time is set by the total pull-up resistance times the total load capacitance.
  - Very large resistors (over 1 MΩ) give an exponential, slow edge.
- **DERIVED:** for a 3.3 V pull-up, 100 µA to 1 mA means 3.3 kΩ to 33 kΩ total. In a wire-OR, that is the single shared resistor.
- A single shared pull-up is enough for OR'd outputs (sec 7.2.5, p.31-32).
- Unused open-drain outputs: leave them floating, or tie them to V- if floating pins are not allowed.
- Each output typically sinks up to 125 mA, but the total for all channels must stay under 200 mA.
- Output ratings:
  - Absolute maximum OUT (open drain) is -0.3 V to 6 V from V- (sec 5.1, p.7).
  - VOL is 75 mV typ and 125 mV max at 4 mA sink, 25 °C. It is 175 mV max over -40 °C to 125 °C.
  - ILKG is 100 pA typ (Table 5.11, p.13).
- Timing at VS = 5 V, RP = 2.5 kΩ, CL = 15 pF, 100 mV overdrive (Table 5.12, p.14): tPD-HL is 100 ns and tPD-LH is 150 ns (open drain). TI specifies this at VS = 5 V only; I found no 3.3 V figure.

### 2.6 Other rules that affect the schematic
- Supply 1.65 V to 5.5 V. Input range -0.2 V to 5.7 V from V- (sec 5.3, p.7).
- Inputs are fault tolerant to 5.5 V independent of VS. There is no phase reversal (sec 6.4.2, p.22).
- If an input is driven from a low-impedance source, add a series resistor to limit clamp current to 10 mA or less (sec 6.4.3, p.23; absolute max ±10 mA, p.7).
- **Unused channels: do not tie the inputs together.** Tie them to two voltages inside the input range that differ by at least 50 mV (sec 6.4.4, p.23). This matters if one of the 8 channels across the two quads is spare.
- Rev H removed the Power-on Reset (POR) feature from the datasheet (revision history, p.36). The datasheet now gives only the power-on time PON = 30 µs typ (Table 5.12, p.14).
- **DESIGN NOTE:** with POR removed, do not rely on a defined output state while the supply ramps. The firmware should arm the break input only after the supplies are up.

---

## 3. Vishay WSK1216 (WSK12161L000FEA), doc 30189, revision 20-Nov-2026

### 3.1 Part decode and key ratings
- WSK12161L000FEA decodes as WSK1216, 0.001 Ω, ±1 %, EA = lead (Pb)-free tape and reel (p.1, "Global part number information").
- For 1 mΩ (p.1, "Standard electrical specifications"):
  - P70 is 3.0 W. This is a terminal-temperature power rating.
  - Tolerance is ±1 %.
- Temperature coefficients (p.2, "Technical specifications"):
  - Component TCR, including the terminals, is ±50 ppm/°C for 1 mΩ and 2 mΩ, over 25 °C to 170 °C.
  - Element TCR is under 20 ppm/°C.
- Operating range is -65 °C to +170 °C.
- For 1.0 mΩ, thermal resistance is 13.5 °C/W and the element material is MnCu (p.2 table).
- Inductance is under 1.5 nH. Thermal EMF is under 3 µV/°C (p.1, features).

### 3.2 Terminal numbering and force / sense identification
- **Terminal numbering: UNVERIFIED.** The Vishay datasheet does not number the terminals anywhere. The circled 1, 2 and 3 in the "Construction outline" (p.2) are construction callouts, not pins: 1 = resistive element, 2 = solid copper terminal, 3 = terminal/element weld. The Vishay product page (vishay.com/en/product/30189) also has no terminal numbering or force/sense wording. Its only CAD link is an Ultra Librarian ECAD model, which I did not use because it is third-party content.
- **Force vs sense: inferred from the drawing; the text does not state it.** The p.2 solder-pad drawing has two large pads and two small pads.
  - The 3D drawing shows each copper terminal with a slot (dimension U = 0.8 +0.3 mm). The slot separates a narrow tab from the main terminal body.
  - Reading: the two large pads (length a) are the current (force) terminals. The two small pads are the Kelvin sense terminals. Each sense pad sits in line with, and belongs to, the large pad on the same side.
  - This is the standard 4-terminal reading, but Vishay does not write it down. If you need it in writing, confirm with Vishay (ww2bresistors@vishay.com, given on every page of the datasheet).
- **Proposed numbering (a project convention, not Vishay's):** 1 = force A, 2 = sense A, 3 = sense B, 4 = force B. Whatever numbering you pick, the footprint and the symbol must use the same one.

### 3.3 Recommended land pattern (p.2, "Solder pad dimensions" table and pad drawing)

| Dim | inch | mm | What it measures (my reading of the isometric drawing) |
|---|---|---|---|
| a | 0.116 | 2.95 | Length of each large (force) pad, along the part's L direction |
| b | 0.024 | 0.61 | Gap between the two small (sense) pads, across the part |
| c | 0.020 | 0.50 | Gap between a sense pad's inner edge and the facing end of the force pad |
| d | 0.028 | 0.70 | Width of each sense pad, along the L direction |
| w | 0.142 | 3.60 | Outer span across both sense pads |

How I read the drawing: I zoomed the extension lines and traced each one to the pad edge it lines up with (`p2/sense/png/wskpad2_p2_c.png`, `wskpad3_p2_c.png`). The drawing is not to scale. The topology is clear, but treat the letter-to-edge mapping as a reading that should be checked at design review.

**DERIVED:**
- Each sense pad is (w - b)/2 = (3.60 - 0.61)/2 = 1.495 mm across.
- The whole pattern is a + c + d = 4.15 mm along L by 3.60 mm across.
- That covers the body of L 3.81 ± 0.3 mm by W 3.1 (-0.35) mm (p.2 dimension table).

**UNVERIFIED:** Vishay does not dimension the width of each force pad or the gap between the two force pads. The drawing shows them aligned with the sense pads, which would make them 1.495 mm wide with a 0.61 mm gap. This is inferred from the drawing, not given.

Component dimensions (p.2):
- L 3.81 ± 0.3 mm, W 3.1 -0.35 mm, H 1.9 -0.35 mm.
- R 2.70 mm (reference).
- S 0.5 ± 0.1 mm, U 0.8 +0.3 mm, N 0.6 ± 0.15 mm.

---

## 4. Murata NCU15XH103F60RC (1005M / 0402 NTC)

### 4.1 Ratings
| Item | Value | Source |
|---|---|---|
| R25 | 10 kΩ ±1 % | Product page "Specifications". Spec JEWB01BR-3800O p.3 sec 2.2 (F series). R-T file header |
| B25/50 | 3380 K ±1 % | Same three sources |
| B25/80 | 3428 K (reference value) | Product page |
| B25/85 | 3434 K (product page: reference value; spec sheet: typ.) | Product page. Spec p.3 sec 2.2 |
| B25/100 | 3455 K (reference value) | Product page |
| Max. voltage | 5 V | Product page. Spec p.3 |
| Max. operating current (25 °C) | 0.1 mA (spec: 0.100 mA, defined as 0.1 °C self-heating, footnote *3 p.2) | Product page. Spec p.2-3 |
| Dissipation constant | 1.0 mW/°C (unmounted, still air, footnote *1). 2.5 mW/°C (on 12 x 12 x 1.6 mm glass-epoxy PCB with the recommended land, footnote *6) | Spec p.2-3 |
| Operating / storage temperature | -55 °C to +125 °C | Product page. Spec p.3 |
| Size | 1.0 ± 0.05 mm x 0.5 ± 0.05 mm x 0.5 ± 0.05 mm | Product page "Appearance & Shape" |

### 4.2 Resistance vs temperature (Murata "Reference NC-R4059", the R-T file linked from the product page)
| T (°C) | R-low (kΩ) | R-center (kΩ) | R-high (kΩ) |
|---|---|---|---|
| 25 | 9.9000 | 10.0000 | 10.1000 |
| 60 | 2.9486 | 3.0143 | 3.0812 |
| 80 | 1.6225 | 1.6685 | 1.7157 |
| 85 | 1.4101 | 1.4521 | 1.4952 |
| 100 | 0.9419 | 0.9738 | 1.0067 |
| 125 | 0.5106 | 0.5311 | 0.5524 |

The file covers -55 °C to 125 °C in 1 °C steps (181 rows). The full table is in `p2/sense/dl/murata/rt_NTHCG575.txt`.

**DERIVED cross-check:** B = ln(R25/RT) / (1/298.15 - 1/(273.15 + T)), using the center values:
- 3379.3 K at 50 °C.
- 3428.0 K at 80 °C.
- 3434.1 K at 85 °C.
- 3455.0 K at 100 °C.

These match the published B25/50, B25/80, B25/85 and B25/100, so the table and the B values agree.

---

## 5. STM32G474 ADC interfacing (DS12288 Rev 6; RM0440 Rev 9)

### 5.1 ADC input model
- **Fig 29** "Typical connection diagram when using the ADC with FT/TT pins featuring analog switch function" (DS12288 p.152) shows the input path:
  - external source VAIN through RAIN;
  - Cparasitic, which is PCB plus pad capacitance;
  - Ilkg, the pin leakage;
  - the I/O analog switch;
  - the sampling switch and multiplexer;
  - RADC, then CADC to VSSA.
  - The figure notes say a high Cparasitic degrades accuracy, and that fADC should then be reduced.
- **CADC** (internal sample-and-hold capacitor) is 5 pF typ (Table 66, p.139).
- **RADC: UNVERIFIED.** It appears in Fig 29, but DS12288 gives no value for it (Tables 66 and 67 do not list it).
- **RAIN** (external input impedance) is 50 kΩ max overall (Table 66, p.139). Footnote 4 (p.140) points to Table 67 for the value that applies to each sampling time.
- Sampling time ts:
  - 2.5 to 640.5 ADC clock cycles; 0.0416 to 10.675 µs at fADC = 60 MHz (Table 66, p.139).
  - SMP[2:0] selects 2.5, 6.5, 12.5, 24.5, 47.5, 92.5, 247.5 or 640.5 cycles (RM0440 sec 21.4.12, p.610).
  - RM0440 explains why: the sampling time must be long enough for the source to charge the embedded sampling capacitor, and SMP must meet the minimum sampling time in the datasheet's ADC characteristics.
- Conversion time:
  - TCONV = sampling time + 12.5 ADC cycles (RM0440 p.610).
  - DS12288 states it as ts + resolution + 0.5 cycles, which is 15 to 653 cycles, or 0.25 to 10.883 µs at 60 MHz for 12 bits (Table 66, p.139).
- fADC max is 60 MHz for one ADC in Range 1, and 52 MHz for all ADCs single-ended at VDDA ≥ 2.7 V (Table 66, p.138).
- The input voltage range VAIN is 0 to VREF+ (Table 66, p.138).
- DS12288 recommends a calibration after each power-up (sec 5.3.19 note, p.138).

**Table 67, Maximum ADC RAIN** (DS12288 p.141):
- Notes (p.142): (1) guaranteed by design; (2) relates to the analog switch booster; (3) fast channels are ADCx_IN1 to ADCx_IN5; (4) slow channels are all other ADC inputs.
- 12-bit rows (fADC = 60 MHz):

| Sampling cycles | ts (ns) | RAIN max, fast ch (Ω) | RAIN max, slow ch (Ω) |
|---|---|---|---|
| 2.5 | 41.67 | 100 | N/A |
| 6.5 | 108.33 | 330 | 100 |
| 12.5 | 208.33 | 680 | 470 |
| 24.5 | 408.33 | 1500 | 1200 |
| 47.5 | 791.67 | 2200 | 1800 |
| 92.5 | 1541.67 | 4700 | 3900 |
| 247.5 | 4125 | 12000 | 10000 |
| 640.5 | 10675 | 39000 | 33000 |

The 10-, 8- and 6-bit rows are on the same page; see the rendered page `p2/sense/png/ds_p141.png`.

**DESIGN NOTE:**
- The INA241's own output impedance is low (Fig 6-24, about 0.1 Ω at low frequency), so RAIN is set mainly by any series resistor you add.
- With a series R plus a capacitor at the pin, Table 67 sets the shortest sampling time you can use for that R. For example, R ≤ 680 Ω on a fast channel allows 12.5 cycles at 12 bits.
- Put the phase-current inputs on fast channels (IN1-IN5) if you want short sampling times.

### 5.2 LQFP48 analog supply pins, and is VREF+ separate?
- **LQFP48 has a separate VREF+ pin.** In Fig 6, LQFP48 pinout (DS12288 sec 4.2, p.50), and Table 12, pin definition (p.61; pin type S):

| LQFP48 pin | Name | Note |
|---|---|---|
| 19 | VSSA | Analog ground. VREF- is double-bonded with VSSA (DS12288 sec 3.11.3, p.24; RM0440 sec 6.1, p.228) |
| 20 | VREF+ | Additional function VREFBUF_OUT (Table 12, p.61) |
| 21 | VDDA | Analog supply, 1.62 V to 3.6 V (sec 3.11.1, p.23; Table 66, p.138) |

- These are the only analog supply or reference pins on LQFP48. The other supply pins are VBAT (1), VSS (23, 35, 47) and VDD (24, 36, 48) (Fig 6, p.50).
- **Must VREF+ connect to VDDA on LQFP48? No. It is a separate pin.** The rules are:
  - If VDDA < 2 V, VREF+ must equal VDDA.
  - If VDDA ≥ 2 V, VREF+ must be between 2 V and VDDA.
  - Sources: DS12288 sec 3.11.3, p.24; Table 66, p.138; RM0440 sec 6.1, p.228.
  - The absolute maximum is VREF+ - VDDA ≤ 0.4 V when VREF+ > VDDA (Table 14, p.82).
  - VREF+ can be grounded when neither the ADC nor the DAC is active (RM0440 sec 6.1, p.228).
- The "VREF+ internally connected to VDDA" case (Table 66 footnote 3, p.140; sec 3.20, p.34; RM0440 sec 6.1, p.228 and sec 23.1, p.764) applies only to packages without a VREF+ pin. On those packages VREFBUF is unavailable and must be kept disabled. LQFP48 has the pin, so the internal VREFBUF is available.
  - VREFBUF settings are 2.048 V, 2.5 V or 2.9 V. They need VDDA ≥ 2.4 V, ≥ 2.8 V and ≥ 3.135 V respectively (RM0440 sec 6.1, p.228).
- Decoupling (Fig 16 and Caution, p.81):
  - VDDA: 10 nF + 1 µF.
  - VREF+: 100 nF + 1 µF.
  - All ceramic, as close as possible to the pins or under them on the underside.
  - The VDDA capacitor must be good-quality ceramic, placed close to the chip (p.152).
  - The VREFBUF figure shows 100 nF on VREF+ (Fig 3, p.34).
- **DESIGN NOTE (ratiometric choice):**
  - INA241 with REF1 = VS and REF2 = GND puts zero current at VS/2. That is ratiometric to the INA241's 3.3 V rail.
  - If VREF+ is tied (through a filter) to the same 3.3 V rail, the zero code stays at mid-scale even when the rail tolerance shifts.
  - If you use VREFBUF at 2.9 V instead, outputs above 2.9 V clip; the INA241's linear range reaches about 3.1 V (section 1.6). The zero point also stops being ratiometric.
  - Choose one of these on purpose and write the reason in DESIGN.md.

---

## 6. UNVERIFIED items (summary)
1. **INA241 series input resistors:** SBOSA30D does not say whether they are allowed, gives no maximum value and no gain-error formula. My derived estimate from typical Fig 6-18 suggests that even 10 Ω per input costs about 0.36 % gain. Ask TI or measure.
2. **INA241 output RC / ADC-driving recommendation:** not in SBOSA30D. Only the 1 nF maximum capacitive load (no isolation resistor) and the Fig 6-24 output impedance are given.
3. **WSK1216 terminal numbering:** Vishay assigns none. Force/sense identity is read from the pad geometry, not stated in the text.
4. **WSK1216 force-pad width and the gap between force pads:** not dimensioned. The drawing implies they match the sense pads (1.495 mm and 0.61 mm).
5. **WSK1216 mapping of the a/b/c/d/w letters to pad edges:** my reading of a not-to-scale isometric drawing. Check it at review.
6. **STM32G474 RADC:** shown in Fig 29 but given no value in DS12288.
7. **DS12288 "latest revision":** st.com served Rev 6. I could not load the ST product page (timed out) to confirm there is no newer revision.

## 7. Working files
- Rendered evidence pages: `p2/sense/png/`. Examples: `ina241a_p2.png` (pinout), `tlv9024_p5.png` and `tlv9024_p6.png` (RTE pin table), `tlv_p79.png` and `tlv_p80.png` (RTE0016C), `wsktab_p2_c.png` (pad table), `ds_p50.png` (LQFP48), `ds_p138.png`, `ds_p139.png`, `ds_p141.png` (ADC tables), `ds_p152_c.png` (Fig 29).
- Text extractions: `p2/sense/dl/*.pg.txt`. Each has `=====PAGE n=====` markers giving PDF page numbers. For RM0440 the PDF page differs from the printed page, so the citations above use the printed numbers.
- Render script: `p2/sense/scripts/rend.py`.
