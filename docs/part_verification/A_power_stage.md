# A. Power stage research for the Rev A GaN joint drive (48 V bus, 20 A RMS, 100 kHz)

Checked on: **2026-12-06**.
Scope: TI LMG2100R044 in detail, plus the LMG2100R026, LMG3100, EPC ePower stages and a discrete EPC FET plus driver option.

## 0. Method, sources and conventions

- All values come from manufacturer datasheets (PDF) or manufacturer product pages. Distributor pages are used only for stock and price.
- **How the PDFs were read.** Each PDF was fetched. The Read tool's `pages` mode failed on this machine (`pdftoppm is not installed`), so I rendered each page to PNG locally (pypdfium2, 2x scale) and read the tables and figures from those images. I used `pdftotext -layout` only for keyword search. Values marked "graph read" were digitised pixel by pixel from the rendered figure, after calibrating to the axis frame. They are typical curves and carry about ±2 % reading error.
- **Citation format:** document number, revision, date, PDF page, table or figure. EPC and uPI datasheets have no document number, so they are cited by their "Revised" date or file code.
- "Derived" means my own arithmetic from cited values, not a datasheet value. "UNVERIFIED" means I could not confirm the value from a manufacturer source; the reason is given each time.

### Datasheet sources

| Part | Document | Source |
|---|---|---|
| LMG2100R044 | TI SNOSDF9B, July 2023, revised March 2024 (29 PDF pages) | <https://www.ti.com/lit/ds/symlink/lmg2100r044.pdf> |
| LMG2100R026 | TI SNOSDJ1A, July 2024, revised October 2024 | <https://www.ti.com/lit/ds/symlink/lmg2100r026.pdf> |
| LMG3100R017 / LMG3100R044 | TI SLUSF82C, January 2024, revised March 2025 | <https://www.ti.com/lit/ds/symlink/lmg3100r017.pdf> |
| EPC23102 | EPC datasheet, revised February 11, 2026 | <https://epc-co.com/epc/documents/datasheets/EPC23102_datasheet.pdf> |
| EPC23104 | EPC datasheet, February 11, 2026 | <https://epc-co.com/epc/documents/datasheets/EPC23104_datasheet.pdf> |
| EPC23108 | EPC datasheet, June 29, 2026 | <https://epc-co.com/epc/documents/datasheets/EPC23108_datasheet.pdf> |
| EPC2302 | EPC datasheet, revised April 29, 2026 | <https://epc-co.com/epc/documents/datasheets/EPC2302_datasheet.pdf> |
| EPC2306 | EPC datasheet, revised April 29, 2026 | <https://epc-co.com/epc/documents/datasheets/EPC2306_datasheet.pdf> |
| EPC2367 | EPC datasheet, revised June 12, 2026 | <https://epc-co.com/epc/documents/datasheets/EPC2367_datasheet.pdf> |
| LMG1210 | TI SNOSD12D, November 2018, revised January 2019 | <https://www.ti.com/lit/ds/symlink/lmg1210.pdf> |
| uP1966E | uPI, file code uP1966E_EPC-DS-F0000, Aug. 2021 | <https://epc-co.com/epc/Portals/0/epc/documents/datasheets/uP1966E_datasheet.pdf> |

The page renders I worked from were working files and are not kept in the repo.

### Revision currency

- **LMG2100R044:** ti.com lists "Rev. B, Mar 15, 2024" as the current datasheet, which matches the PDF.
- **LMG2100R026:** ti.com lists "(Rev. A)" dated Mar 31, 2025. The PDF header reads "SNOSDJ1A – JULY 2024 – REVISED OCTOBER 2024", with copyright 2025. The revision letter matches; the dates differ (see §9).
- **LMG3100:** ti.com lists Rev. C, Mar 6, 2025, which matches the PDF.
- **LMG1210:** ti.com lists Rev. D, Feb 7, 2019, which matches the PDF.

---

## 1. TI LMG2100R044: detailed extraction (SNOSDF9B, Rev B, March 2024)

The device is a "100V, 35A GaN Half-Bridge Power Stage": two 4.4 mΩ 100 V GaN FETs plus one half-bridge driver. The description reads "90V continuous, 100V pulsed" (p.1, §1 Features and §3 Description).

### 1.1 Absolute maximum ratings (p.4, §5.1 Absolute Maximum Ratings)

| Parameter | Min | Max | Unit |
|---|---|---|---|
| VIN to PGND | 0 | **93** | V |
| VIN to PGND, pulsed, 100 ms max duration ⁽²⁾ | – | 100 | V |
| HB to AGND | −0.3 | 100 | V |
| HS to AGND | −5 | 93 | V |
| HS to AGND, pulsed, 100 ms max ⁽²⁾ | – | 100 | V |
| HI to AGND | −0.3 | 6 | V |
| LI to AGND | −0.3 | 6 | V |
| VCC to AGND | −0.3 | 6 | V |
| HB to HS | −0.3 | 6 | V |
| HB to VCC | 0 | 93 | V |
| SW to PGND | −5 | 93 | V |
| IOUT from SW pin (continuous), TJ = 25 °C | – | **35** | A |
| IOUT from SW pin (pulsed, 300 µs), TJ = 25 °C | – | **125** | A |
| Junction temperature TJ | −40 | **150** | °C |
| Storage temperature Tstg | −40 | 150 | °C |

Footnote (2): "Device can withstand 1000 pulses up to 100V of 100ms duration and less than 1% duty cycle over its lifetime."

ESD (p.4, §5.3): HBM ±500 V, CDM ±500 V.

### 1.2 Recommended operating conditions (p.4, §5.2)

| Parameter | Min | Nom | Max | Unit |
|---|---|---|---|---|
| VCC | 4.75 | 5 | 5.25 | V |
| LI or HI input | 0 | – | 6 | V |
| VIN | 0 | – | **90** | V |
| HS, SW | −5 | – | 90 | V |
| HB | VHS + 4 | – | VHS + 5.25 | V |
| HS, SW slew rate ⁽¹⁾ | – | – | 50 | V/ns |

Footnote (1): determined through design and characterization; not tested in production.

The ROC table has no TJ row. Operating temperature is "-40 to 125" °C in the Package Option Addendum (PDF p.23, dated 15-Aug-2026) and on ti.com.

### 1.3 Drain (SW) current ratings and their conditions

| Rating | Value | Conditions | Source |
|---|---|---|---|
| Continuous IOUT from SW pin | 35 A | **TJ = 25 °C** (an abs-max rating; no derating curve vs TJ is given) | p.4, §5.1 |
| Pulsed IOUT from SW pin | 125 A | 300 µs, TJ = 25 °C | p.4, §5.1 |
| SOA | 1 ms, 100 µs and 10 µs single-pulse lines only | TJ = max rated, TC = 25 °C, single pulse | p.8, Figure 5-8 Safe Operating Area |

Note that the continuous rating is stated at TJ = 25 °C. The datasheet gives no current rating at an elevated junction temperature and no SOA line longer than 1 ms.

### 1.4 RDS(on) per FET (p.5, §5.5 Electrical Characteristics, POWER STAGE)

| FET | Typ | Max | Conditions |
|---|---|---|---|
| High side, RDS(ON)HS | 4.4 mΩ | 6.0 mΩ | LI = 0 V, HI = VCC = 5 V, HB-HS = 5 V, I(VIN-SW) = 16 A, TJ = 25 °C |
| Low side, RDS(ON)LS | 4.3 mΩ | 5.7 mΩ | LI = VCC = 5 V, HI = 0 V, HB-HS = 5 V, I(SW-PGND) = 16 A, TJ = 25 °C |

**Normalized RDS(on) vs temperature** (p.7, Figure 5-6 "Normalized On-State Resistance vs. Temperature", ID = 16 A, VGS = 5 V). These are **graph reads**: I digitised the red curve, which passes 1.00 at 25 °C as a calibration check.

| TJ | Multiplier (graph read, typical) |
|---|---|
| 25 °C | 1.00 |
| 75 °C | ≈1.24 |
| **100 °C** | **≈1.39** |
| **125 °C** | **≈1.57** |
| 150 °C | ≈1.80 (curve end point) |

Derived: high-side typical at 125 °C ≈ 4.4 × 1.57 ≈ 6.9 mΩ; high-side max at 125 °C ≈ 6.0 × 1.57 ≈ 9.4 mΩ. These assume the typical curve shape also applies to max-RDS(on) parts, which the datasheet does not state.

### 1.5 Output charge and capacitance near 48 V

From the table (p.6, §5.5 continued):

| Parameter | Typ | Max | Conditions |
|---|---|---|---|
| COSS (each FET) | 364 pF | 478 pF | VDS = 50 V, VGS = 0 V (HI = LI = 0 V) |
| COSS(ER), energy related | 441 pF | – | VDS = 0 to 50 V |
| COSS(TR), time related | 548 pF | – | VDS = 0 to 50 V |
| CWELL, HV-well (SW to PGND) | 30 pF | – | VIN = VSW = 50 V |
| CISS | 1046 pF | 1348 pF | VDS = 50 V |
| CRSS | 2.9 pF | – | VDS = 50 V |
| **QOSS: sum of HS HEMT + LS HEMT + driver HV-well** | **55 nC** | **80 nC** | VDS = 50 V, ID = 16 A |
| QG (each FET) | 7.3 nC | 9.3 nC | VDS = 50 V, ID = 16 A, VGS = 5 V |
| QGD / QGS | 0.7 / 2.8 nC | – | VDS = 50 V, ID = 16 A |
| QRR (FET) | 0 nC | – | not including the bootstrap diode |

From the graph (p.7, Figure 5-4 "Typical Output Charge and COSS Stored Energy", per FET, graph read):

| VDS | QOSS per FET | EOSS per FET |
|---|---|---|
| 48 V | ≈26.3 nC | ≈0.51 µJ |
| 50 V | ≈27.0 nC | ≈0.55 µJ |

Consistency check (derived): ½ × 441 pF × (50 V)² = 0.551 µJ, and 548 pF × 50 V = 27.4 nC. Both match the graph, so Figure 5-4 is per FET. Two FETs at 27.4 nC plus 30 pF × 50 V for the well gives about 56 nC, which matches the table's 55 nC sum.

### 1.6 Third-quadrant (reverse) conduction VSD

| Source | Value | Conditions |
|---|---|---|
| p.5, §5.5 "GaN 3rd quadrant conduction drop" | **1.5 V typ** (no min or max given) | **ISD = 500 mA**, VIN floating, VCC = 5 V, HI = LI = 0 V |
| p.7, Figure 5-5 "Reverse Drain-Source Characteristics", VGS = 0 V (graph read) | 20 A: ≈2.43 V (25 °C), ≈2.58 V (125 °C) | – |
| same figure | 28.3 A: ≈2.55 V (25 °C), ≈2.81 V (125 °C) | – |
| same figure | 40 A: ≈2.73 V (25 °C), ≈3.1 V (125 °C) | – |
| same figure | 56.6 A: ≈2.96 V (25 °C), ≈3.54 V (125 °C) | – |

These graph values matter for dead-time loss. At 28 A the reverse drop is about 2.5–2.8 V, against roughly 0.12 V across the FET when it is on.

### 1.7 Switching characteristics (p.6, §5.5 continued; footnote 2 points to §6.1 Propagation Delay and Mismatch Measurement)

| Parameter | Typ | Max | Conditions |
|---|---|---|---|
| tHIPLH, HI rising propagation delay | 35 ns | 50 ns | LI = 0 V, VCC = 5 V, HB-HS = 5 V, VIN = 48 V |
| tHIPHL, HI falling | 33 ns | 50 ns | same |
| tLPLH, LI rising | 35 ns | 50 ns | HI = 0 V, VCC = 5 V, HB-HS = 5 V, VIN = 48 V |
| tLPHL, LI falling | 33 ns | 50 ns | same |
| tMON, delay matching LI high and HI low | 2 ns | 8.0 ns | – |
| tMOFF, delay matching LI low and HI high | 2 ns | 8.0 ns | – |
| tPW, minimum input pulse width that changes the output | 10 ns | – | typ only |

**Rise and fall times: no tr/tf specification exists in SNOSDF9B. UNVERIFIED as a datasheet spec.** The datasheet gives these related data instead:

- ROC maximum HS/SW slew rate of 50 V/ns (p.4, §5.2).
- Figure 5-7, "Slew Rate Control for a Buck Converter using RBST" (p.8; VIN = 48 V, VOUT = 24 V, IOUT = 15 A). Graph read at 25 °C: about 19 V/ns at RBST ≈ 1.2 Ω, falling to about 5.5 V/ns at RBST = 10 Ω.
- Scope-cursor readouts in the application curves (p.18, §8.2.3; read from zoomed figures):
  - Fig 8-3: dead time Δt = 8.169 ns (buck, RBST = 2.7 Ω).
  - Fig 8-4: buck fall, 1.190 ns for 30.35 V (25.50 V/ns).
  - Fig 8-5: buck rise with HB-HS supplied externally, RBST = 2.7 Ω, 2.048 ns for 30.20 V (14.74 V/ns).
  - Fig 8-6: boost fall, RVCC = 2.7 Ω, 1.648 ns for 29.86 V (18.13 V/ns).
- For a first-order loss estimate the datasheet says tTR "can be approximated by dividing VIN by 25V/ns, which is a conservative estimate" (p.17, §8.2.2.4, Eq. 5).

Other timing statements: front page "propagation delay (33ns typical) and matching (2ns typical)" (p.1); "ensures dead times of < 10 ns" (p.12, §7.3).

### 1.8 Supply currents (p.5, §5.5, SUPPLY CURRENTS)

| Parameter | Typ | Max | Conditions |
|---|---|---|---|
| ICC, VCC quiescent | 0.09 mA | 0.2 mA | LI = HI = 0 V, VCC = 5 V |
| ICC, VCC quiescent | 0.460 mA | 4.5 mA | LI = VCC = 5 V, HI = 0 V |
| ICCO, total VCC operating | 7.5 mA | 15 mA | f = 500 kHz, 50 % duty, VIN = 48 V |
| IHB, HB quiescent | 0.1 mA | 0.2 mA | LI = HI = 0 V, VCC = 5 V, HB-HS = 4.6 V |
| IHB, HB quiescent | 0.23 mA | 4.5 mA | LI = 0 V, HI = VCC = 5 V, HB-HS = 4.6 V |
| IHBO, HB operating | 3.5 mA | 7.5 mA | f = 500 kHz, 50 % duty, VCC = 5 V, HB-HS = 4.6 V |

**Operating current vs frequency: no curve is given.** The datasheet has a single 500 kHz point, so the 100 kHz value is UNVERIFIED. The datasheet's gate-driver loss formula is P = 2 × QG × VCC × fSW (p.17, Eq. 3). Derived from it at 100 kHz with QG typ: 2 × 7.3 nC × 5 V × 100 kHz ≈ 7.3 mW, or about 1.5 mA of gate charge current. The datasheet adds that "there are some additional losses in the gate drivers due to the internal CMOS stages", which this formula does not include.

### 1.9 Bootstrap diode and capacitor guidance

Bootstrap diode (p.5, §5.5, BOOTSTRAP DIODE):

| Parameter | Typ | Max | Conditions |
|---|---|---|---|
| VDL, low-current forward voltage | 0.45 V | 0.7 V | IHB-HS = 100 µA |
| VDH, high-current forward voltage | 0.9 V | 1.0 V | IHB-HS = 100 mA |
| RD, dynamic resistance | 1.85 Ω | – | IHB-HS = 100 mA |
| HB-HS clamp regulation voltage | 5 V (min 4.65) | 5.2 V | regulation voltage |
| tBS, reverse recovery time | 40 ns | – | IF = 100 mA, IR = 100 mA |
| QRR, reverse recovery charge | 2 nC | – | VVIN = 50 V |

Guidance in the text:

- **Clamp.** The clamp "limits the bootstrap refresh operation to ensure that the high-side gate driver overdrive does not exceed 5.4 V" (p.11, §7.1). The bootstrap supply is "internally clamped at 5 V (typical)" (p.13, §7.3.3).
- **CBST equation** (p.15, §8.2.2.2, Eq. 2): CBST = (QG + QRR + IHB × tON(max)) / ΔV, with ΔV "< 100 mV, typical".
- **CBST value.** "A 0.1-µF, 16-V, 0402 ceramic capacitor is suitable for most applications. Place the bootstrap capacitor as close as possible to the HB and HS pins" (p.15). Table 8-1 sample value: 0.1 µF X5R (p.15).
- **Slew-rate resistors.** An optional RBST in series with CBST slows high-side turn-on, and RVCC slows low-side turn-on (p.16, §8.2.2.3, Figure 8-2).

Derived design note for FOC at high modulation index (not from the datasheet). Using Eq. 2 with QG = 7.3 nC typ, QRR = 2 nC, ΔV = 0.1 V and a 10 µs on-time at 100 kHz:

- With IHB = 0.23 mA typ: CBST ≥ 0.116 µF.
- With IHB = 4.5 mA max: CBST ≥ 0.56 µF.

So 0.1 µF is marginal when the high side stays on for most of a 10 µs period. A 0.47–1 µF part is a reasonable starting point. Check it against the HB UVLO (VHBF 2.3 V min) and against the gate voltage you need for the RDS(on) spec.

### 1.10 Protection features

| Feature | Present? | Details and source |
|---|---|---|
| UVLO on VCC | **Yes** | VCCR rising 3.2 / 3.8 / 4.5 V (min/typ/max); VCCF falling 3.0 / 3.6 / 4.3 V; hysteresis 210 mV typ (p.5, §5.5 UNDER VOLTAGE PROTECTION). Below the VCC UVLO both inputs are ignored and the gates are pulled low; "if there is sufficient voltage (VVCC > 2.5 V), the driver actively pulls the high-side and low-side gate driver output low" (p.12, §7.3, §7.3.2, Table 7-1: SW = Hi-Z for all HI/LI states) |
| UVLO on HB-HS (bootstrap) | **Yes** | VHBR 2.5 / 3.2 / 3.9 V; VHBF 2.3 / 3.0 / 3.7 V; hysteresis 200 mV (p.5). Below it only the high-side gate is held low (p.12–13, Table 7-2) |
| Bootstrap overvoltage clamp | **Yes** | 5 V typ (p.13, §7.3.3) |
| Low-side gate clamp | **No** | "the gate voltage of the low-side GaN FET is not clamped internally. Hence, it is important to keep the VCC bias supply within the recommended operating range" (p.18, §8.3) |
| Input interlock / shoot-through prevention | **ABSENT** | "the LMG2100R044 does not implement an overlap protection functionality. If both HI and LI are asserted, both the high-side and low-side GaN FETs are turned on" (p.12, §7.3.1). This "will result in a shoot-through condition, which can permanently damage the device" (p.14, §7.4, Table 7-3 Truth Table: HI = H, LI = H gives both FETs ON) |
| Overtemperature / thermal shutdown | **ABSENT** | Not mentioned anywhere in SNOSDF9B. I searched the full text for "thermal shut", "overtemp" and "over-temp": nothing found. The block diagram (p.11, Figure 7-1) shows only UVLO, clamp and level shifter |
| Overcurrent / short-circuit protection | **ABSENT** | Not mentioned anywhere in SNOSDF9B (searched for "overcurrent", "over-current", "short circuit"). No current-sense output exists |

Consequences: the MCU/FOC firmware and hardware must supply dead time, an interlock, overcurrent detection (from the phase or shunt current sense) and temperature sensing.

### 1.11 Thermal information (p.5, §5.4 Thermal Information)

| Metric | Value |
|---|---|
| RθJA, junction to ambient | 29 °C/W |
| RθJC(top), junction to case (top) | **0.7 °C/W** |
| RθJB, junction to board | 6.2 °C/W |
| ψJT | 2.8 °C/W |
| ψJB | 5.5 °C/W |
| RθJC(bot) | **Not given in SNOSDF9B (UNVERIFIED).** RθJB is the only bottom-side metric |
| Maximum junction temperature | 150 °C (abs max, p.4). Operating range is −40 to 125 °C in the Package Option Addendum (PDF p.23) |

The table header reads "LMG2100 / QFN / 9 PINS". The package has 17 pins, so this header looks like a datasheet error.

### 1.12 Package, pins and cooling

- **Package:** RAR (VQFN, 17), "VQFN-FCRLF", 5.50 mm × 4.50 mm nominal including pins (p.1, Package Information).
  - Description text: "5.5mm × 4.5mm × 0.89mm" (p.1).
  - Package outline RAR0017B (PDF p.26, drawing 4229681/B 03/2024): body 4.4–4.6 mm × 5.4–5.6 mm, height **0.72–0.85 mm**.
  - The top has two exposed die windows, each 2X (2.5) × (1.5) mm (reference dimensions).
- **Moisture sensitivity:** §11.1 says MSL3 (p.22). The Package Option Addendum says "Level-2-260C-1 YEAR" (PDF p.23).
- **Ordering:** LMG2100R044RARR, 2500/reel, marking G2100 (PDF p.23).

**Pin list** (p.3, §4, Figure 4-1 "RAR Package, 17-Pin VQFN (Top View)" and pin table):

| Name | Pin(s) | Type | Function (datasheet wording) |
|---|---|---|---|
| NC | 1–4, 8, 9, 16 | – | Not connected internally. Leave floating. |
| SW | 5 | P | Switching node. Internally connected to HS pin. |
| PGND | 6, 17 | G | Power ground. Low-side GaN FET source. |
| VIN | 7 | P | Input voltage pin. Internally connected to high-side GaN FET drain. |
| HB | 10 | P | High-side gate driver bootstrap rail. Connect bypass capacitor to HS. |
| HS | 11 | P | High-side GaN FET source connection. |
| HI | 12 | I | High-side gate driver control input. |
| LI | 13 | I | Low-side gate driver control input. |
| VCC | 14 | P | 5 V device power supply. |
| AGND | 15 | G | Analog ground. Internally connected to low-side GaN FET source. |

That is 17 pins in total.

**Cooling: both top and bottom.**

- Features list: "Exposed top QFN package for top-side cooling" and "Large GND pad for bottom-side cooling" (p.1).
- The top path has much lower resistance: RθJC(top) is 0.7 °C/W against RθJB of 6.2 °C/W (p.5).
- "A top-side mounted heat sink with airflow can also improve the package power dissipation" (p.18).
- Figure 4-1's right-hand top view is captioned "Shows Exposed GaN dies for heatsink connection". It labels the two exposed regions "SW" and "PGND".
- **UNVERIFIED:** the datasheet does not say what electrical potential the exposed die backs sit at, or whether they are isolated. Because one window is labelled SW, assume it may be at switch-node potential. Use an electrically insulating TIM or gap pad between the top and any grounded motor-housing heatsink until TI confirms.

### 1.13 Layout guidelines: datasheet §8.4 summarised (p.19–20)

**Power loop and layer use (§8.4.1, p.19):**
- On boards with more than 2 layers, minimise loop impedance by running the return path to the input capacitor (VIN to PGND) "small and directly underneath the first layer" (Figures 8-7, 8-8). Loop inductance drops through flux cancellation because the return current flows directly underneath in the opposite direction.
- "Insufficient attention to the above power loop layout guidelines can result in excessive overshoot and undershoot on the switch node."
- VIN and PGND pins sit next to each other "so the VIN capacitor [can] be placed very close to LMG2100R044 on the top layer of the PCB" (p.14, §8.2).
- **Figure 8-8**, "Four-Layer Board Cross Section With Return Path Directly Underneath for Power Loop" (p.20): VIN capacitors on top next to the device, with vias down to a PGND plane on layer 2. The callout reads "Small Return Path Minimizes Power Loop Impedance".
- **Two-layer boards** "are not recommended … due to the larger power loop inductance". If unavoidable, "place the input decoupling capacitors immediately behind the device on the back-side of the board" (p.20, Figures 8-9 and 8-10).

**Bypass capacitors (values, sizes, placement):**
- **VCC:**
  - "an external VCC bypass capacitor with a value of 0.1 µF or higher. TI recommends a size of 0402 to minimize trace length to the pin" (p.12, §7.3).
  - Recommended pair: "a 100 nF ceramic surface-mount capacitor for high frequency filtering placed very close to VCC and AGND pin, and another surface-mount capacitor, 220 nF to 10 µF, for IC bias requirements" (p.18, §8.3).
  - Sizing equation: CVCC = (2 × QG + QRR) / ΔV (p.15, §8.2.2.1, Eq. 1).
- **Bootstrap:** 0.1 µF, 16 V, 0402, as close as possible to HB and HS (p.15, §8.2.2.2).
- **Placement layer:** VCC and bootstrap capacitors must be "as close as possible to the device and in the first layer" (p.19, §8.4.1).
- **VIN (power-loop) capacitors:** **no value, voltage rating or case size is given in SNOSDF9B.** Figure 8-7 shows only their placement. UNVERIFIED; the LMG2100 EVM documentation that §8.4.1 points to would be the next source.

**AGND:** "It must NOT be directly connected to PGND so that PGND noise does not directly shift AGND and cause spurious switching events due to noise injected in HI and LI signals" (p.19, §8.4.1).

**Spacing (§8.4.2, p.19):** "Use appropriate spacing in the layout to reduce creepage and maintain clearance requirements in accordance with the application pollution level. Inner layers if present can be more closely spaced due to negligible pollution."

**SW node (§8.4.2, p.19):**
- "Use as small an area of copper as possible to connect the device SW pin to the inductor".
- "ensure that the ground plane or any other copper plane has a cutout so that there is no overlap with the SW node", because overlap forms a PCB capacitor that "reduces the advantages of the advanced packaging approach".

**Thermal vias:**
- The text says only "Careful board layout with an adequate amount of thermal vias close to the power pads (VIN and PGND) allows optimum power dissipation" (p.17–18, §8.2.2.4). No via count, diameter or pitch is specified in the text.
- The land-pattern example (PDF p.27, RAR0017B Example Board Layout) shows "(Ø0.2) TYP VIA": 6 vias in PGND pad 17 and 9 vias in PGND pad 6 (counted from the drawing).
- Note 5 on that drawing: "Vias are optional depending on application … It is recommended that vias under paste be filled, plugged or tented."
- Note 3 on the outline: "The package thermal pad must be soldered to the printed circuit board."

**What Figure 8-7 "External Component Placement (Multi-layer PCB)" shows (p.19):**
- A top-view placement with legend Metal 1, Metal 2 (PGND) and vias.
- The VIN copper runs along the device's VIN edge, with a row of six small "VIN Capacitors" plus two larger ones bridging the VIN and PGND copper right beside the package.
- Rows of vias on the PGND side of those capacitors drop to the Metal-2 PGND plane.
- A grid of vias fills the device PGND pad and the adjacent PGND copper.
- The "BOOT Capacitor" sits right at the HS/HB pins; the "VCC Capacitor" sits right at the VCC/AGND pins on the opposite edge.
- The SW copper leaves from the SW edge as a compact pour.

**Application-section recommendations:**
- **Dead time:** Table 8-1 sample value **8 ns** (48 V to 12 V buck, 8 A, 1 MHz, 4.7 µH, LM5148 controller; p.15, §8.2.1). The Figure 8-3 scope cursor shows 8.169 ns (p.18).
- **Input capacitance:** **not specified** anywhere in §8 of SNOSDF9B (UNVERIFIED; Table 8-1 lists none).

---

## 2. Alternatives: headline numbers

Prices are Digi-Key USD cut tape at 1 pc and 100 pc unless stated; dates as checked on 2026-12-06. Status is taken from the manufacturer product page.

| Part | Type | V rating | ID continuous (conditions) | ID pulsed (conditions) | RDS(on) at 25 °C, typ / max | Package | Price | Mfr status |
|---|---|---|---|---|---|---|---|---|
| **TI LMG2100R044** | Half-bridge + driver | 93 V continuous abs max; 100 V pulsed (100 ms, 1000 pulses); ROC VIN ≤ 90 V | 35 A (TJ = 25 °C) | 125 A (300 µs, TJ = 25 °C) | HS 4.4 / 6.0 mΩ; LS 4.3 / 5.7 mΩ (16 A) | 5.5 × 4.5 × 0.89 mm, 17-pin VQFN-FCRLF | $8.87 / $5.84 | **Active** (ti.com) |
| **TI LMG2100R026** | Half-bridge + driver | 93 V continuous abs max; 100 V pulsed (100 ms) (SNOSDJ1A p.4, §5.1) | **55 A (TJ < 125 °C)** (p.4) | 218 A (300 µs, TA = 25 °C) (p.4) | HS 2.7 / 3.5 mΩ; LS 2.6 / 3.5 mΩ (16 A) (p.5, §5.5) | 7.00 × 4.50 × 0.89 mm, 18-pin VBN (p.1) | $12.51 / $8.41 | **Active** (ti.com) |
| **TI LMG3100R017** | **Single** FET + driver with level shifter; two needed per half-bridge | 100 V continuous; 120 V for up to 10,000 5 ms pulses at 150 °C (SLUSF82C p.4) | 126 A (TJ = 125 °C) | 350 A (300 µs, TJ = 25 °C) | 1.7 / 2.2 mΩ (45 A) (p.5) | 6.5 × 4.0 × 0.89 mm, 15-pin VBE (p.1) | not stocked at Digi-Key; $10.04 on 2,500 reel | **Active** (ti.com) |
| **TI LMG3100R044** | Single FET + driver | 100 V; 120 V pulsed | 46 A (TJ = 125 °C) (p.4) | 125 A (300 µs, TJ = 25 °C) | 4.4 / 5.7 mΩ (16 A) (p.6) | 6.5 × 4.0 mm, 15-pin | $8.77 / $5.77 | **Active** (ti.com) |
| **EPC23102** ePower stage | Half-bridge + driver | VIN and SW abs max 100 V; ROC VIN ≤ 80 V (rev. 2026-02-11, p.3) | "Power Stage Load Current (1 MHz)" 35 A, specified at TA = 25 °C (p.1, Key Parameters). No abs-max current row | **None given** | 5.2 / 6.6 mΩ each (ISW = ±1 A) (p.4) | 3.5 × 5 mm QFN | $8.57 / $5.63 | **Preferred** (epc-co.com) |
| **EPC23104** ePower stage | Half-bridge + driver | 100 V abs max; 80 V operating | 15 A (1 MHz) (p.1) | none given | 8.7 / 11 mΩ (p.4) | 3.5 × 5 mm | $5.04 / $3.21 | **Preferred** |
| **EPC23108** ePower stage (motor-drive oriented, adds SD/STB fast shutdown) | Half-bridge + driver | 100 V abs max; 80 V operating (rev. 2026-06-29, p.3) | "Continuous power stage load current TJ = 25 °C" 35 A (p.1) | none given | 5.2 / 6.6 mΩ (ISW = ±1 A) (p.4) | 3.5 × 5 mm | $9.21 / $6.08 | **Active** |
| EPC23103 | ePower stage, 25 A | – | – | – | – | 3.5 × 5 mm | – | **Obsolete**; "The GaN Experts recommend EPC23102 or EPC23104 for new designs" (epc-co.com) |
| EPC23101 | 65 A "ePower Chipset": HS FET + driver, used with an external EPC2302 | – | – | – | HS 3.3 mΩ (product page) | – | – | **Obsolete** (epc-co.com) |
| **EPC2306** (discrete, my 30–60 A pick) | FET | 100 V continuous, 120 V repetitive transient | **63 A (TJ ≤ 125 °C)**, footnoted "Electromigration current limit" | 197 A (25 °C, 300 µs) | 2.5 / 3.1 mΩ (25 A) | 3 × 5 mm PQFN | $5.45 / $2.58 | **Preferred** |
| EPC2302 (named in brief) | FET | 100 V; 120 V transient | 133 A (TJ ≤ 125 °C) | 408 A (25 °C, 300 µs) | 1.4 / 1.8 mΩ (50 A) (p.2) | 3 × 5 mm | $8.58 / $4.28 | **"Active (The GaN Experts recommend EPC2367 for new designs)"** |
| EPC2367 (EPC's suggested successor to EPC2302) | FET | 100 V; 120 V transient | 101 A (TJ ≤ 125 °C) | 420 A (25 °C, 10 µs); 336 A (125 °C, 10 µs) | 1.2 / 1.5 mΩ (30 A) | 3.3 × 3.3 mm | $7.37 / $3.62 | **Preferred** |

Sources for the EPC rows: EPC2306 datasheet rev. 2026-04-29, p.1 (Maximum Ratings, Static Characteristics). EPC2302 datasheet rev. 2026-04-29, p.1–2. EPC2367 datasheet rev. 2026-06-12, p.1.

### Half-bridge GaN drivers for the discrete option

| Driver | Supply | Dead-time control | Interlock | Bootstrap and clamp | HS voltage rating | Package | Status | Source |
|---|---|---|---|---|---|---|---|---|
| **TI LMG1210** | VIN 6–18 V into an internal 5 V LDO, or VDD 4.75–5.25 V if bypassing the LDO (ROC) | PWM mode: resistors RDHL/RDLH (20 kΩ–1800 kΩ) set dead time per edge. tDEAD_MIN 0.8 ns typ (−0.55 to 3.1 ns) at Rext = 1.78 MΩ; tDEAD_MAX 20 ns typ (16–26 ns) at Rext = 20 kΩ. Independent Input Mode: no internal dead time | IIM: none; "LI and HI cannot be high at the same time. The controller is responsible…" (p.18, §8.2.2.4) | **External** bootstrap diode. An internal switch (RSW 0.4 Ω) enables bootstrap charging only while the LS FET is on, which "stops the bootstrap diode from overcharging". HB-HS abs max 5.5 V; ROC 3.80–5.25 V | VHS ±300 V abs max; ±200 V ROC: **passes ≥100 V** | WQFN-19, 3.00 × 4.00 mm | **Active** (ti.com) | SNOSD12D Rev D: p.1; p.4 §6.1/§6.3; p.5 EC; p.6 (thermal shutdown TSD 150 °C min); p.7 §6.6 (tPHL/tPLH 10 ns typ / 18 ns max, mismatch 1 / 3.4 ns); p.11 §7.3.1 |
| **uPI uP1966E** | VCC 4.5–5.5 V (ROC) | **None internal.** "There is no lockout between HI and LI inputs: both GaN devices can be driven on at the same time … The minimum delay time of 30ns is recommended" | **None** | Internal bootstrap switch with a voltage clamp (Fig. 2: VCC to POR to Voltage Clamp to diode to BOOT); split outputs. Typical CBOOT 0.1–0.47 µF (p.2) | **PHASE to GND −5 V to +85 V; BOOT to GND 0 to +85 V. FAILS the ≥100 V rule.** EPC page title: "80 V Half Bridge Gate Driver" | WLCSP 1.6 × 1.6 mm, 12 bumps | **Active** (epc-co.com) | uP1966E_EPC-DS-F0000 Aug. 2021: p.1, p.2, p.5, p.7 |

ti.com's LMG1210 page lists the LMG1205 as an alternate ("Same functionality with different pin-out"). I did not evaluate it.

**Recommended discrete pair: EPC2306 + LMG1210.** Both meet the ≥100 V rule and both are Preferred/Active. A three-phase inverter needs 6 FETs and 3 drivers. Watch the LMG1210 timing: the 0.8 ns minimum dead time is adjustable, but with independent inputs from the MCU the MCU must set the dead time itself.

---

## 3. Requirement coverage

The requirements are (a) 20 A RMS continuous, i.e. a 28.3 A sine amplitude, and (b) a 2 s overload of either 40 A amplitude or 40 A RMS (56.6 A amplitude).

Rule applied: a 2 s event is far beyond every pulsed rating (all are 10 µs to 300 µs), so only the continuous rating can cover (b). I compare the waveform amplitude against the continuous rating as printed and do not extrapolate. **No continuous rating below is a thermal rating for this board.** Each is an abs-max, electromigration or 25 °C figure, so the junction temperature must still be computed for the 60 mm board.

| Candidate | Continuous rating quoted | (a) 28.3 A amplitude | (b1) 40 A amplitude for 2 s | (b2) 56.6 A amplitude for 2 s |
|---|---|---|---|---|
| LMG2100R044 | 35 A, **TJ = 25 °C** (abs max) | Number covers it, **but only at TJ = 25 °C**. No rating exists at operating temperature, so it is not demonstrated hot | **NO** (40 > 35; the pulsed 125 A is only 300 µs; SOA lines ≤ 1 ms) | **NO** |
| LMG2100R026 | 55 A, TJ < 125 °C | **YES** | **YES** (40 ≤ 55) | **NO** (56.6 > 55, by 1.6 A) |
| LMG3100R017 (×2 per phase) | 126 A, TJ = 125 °C | YES | YES | YES |
| LMG3100R044 (×2 per phase) | 46 A, TJ = 125 °C | YES | YES | **NO** (56.6 > 46) |
| EPC23102 | 35 A "power stage load current (1 MHz)", TA = 25 °C. Derating curves (p.10, Fig. 11) are for a 48 V to 12 V buck on EPC90147 at 0.5–1.5 MHz with airflow | YES by the 35 A figure (TA = 25 °C) | **NO** (40 > 35). The datasheet's motor example, EPC9176, quotes 35 Apk (25 ARMS) steady state and 40 Apk (28.3 ARMS) **pulsed for 300 ms** at 5–20 % duty (p.11). That is a board demonstration, and 300 ms is not 2 s | **NO** |
| EPC23108 | 35 A continuous, TJ = 25 °C | YES (at TJ = 25 °C) | **NO** (40 > 35). EPC91128 board text: 25 ARMS steady, 28.3 ARMS pulsed for 300 ms (p.9) | **NO** |
| EPC23104 | 15 A | **NO** | NO | NO |
| EPC2306 + LMG1210 | 63 A, TJ ≤ 125 °C (electromigration limit) | YES | YES | **YES** (63 ≥ 56.6, by 6.4 A) |
| EPC2302 + LMG1210 | 133 A, TJ ≤ 125 °C | YES | YES | YES |
| EPC2367 + LMG1210 | 101 A, TJ ≤ 125 °C | YES | YES | YES |
| Any FET + uP1966E | (FET as above) | – | – | **Disqualified by the driver's 85 V PHASE/BOOT rating** |

**The ≥100 V-on-the-bus rule, checked separately:**

| Part | Rating | Verdict |
|---|---|---|
| LMG2100R044 / R026 | VIN–PGND, HS and SW are **93 V continuous abs max**; 100 V only as a 100 ms pulse (1000 pulses per lifetime); ROC VIN ≤ 90 V | **Does not meet a strict "rated ≥100 V" rule.** It has 33 V of headroom over the 60 V bus maximum. The project owner must decide whether the "100 V pulsed" rating is acceptable |
| LMG3100 | 100 V continuous | Passes |
| EPC23102 / 23104 / 23108 | 100 V abs max (80 V operating) | Passes |
| EPC2306 / 2302 / 2367 | 100 V | Passes |
| LMG1210 | 200 V ROC | Passes |
| uP1966E | 85 V | **Fails** |

---

## 4. Lifecycle and stock (checked 2026-12-06)

**Mouser:** blocked automated access for every part. Scripted fetches timed out twice ("No data for 30s"), and a direct request returned an "Access Denied" bot-check/CAPTCHA page, so I stopped. There is no Mouser data below.

**Digi-Key** product pages returned data. **LCSC** data came from LCSC's public product-detail JSON (`wmsc.lcsc.com/ftps/wm/product/detail?productCode=…`). That is what the lcsc.com product page renders, and I verified the raw JSON with curl. I list LCSC as the proxy for JLCPCB assembly.

| Part | Mfr status (page) | Digi-Key | TI / EPC store | LCSC (JLCPCB proxy) |
|---|---|---|---|---|
| **LMG2100R044RARR** | **Active** (ti.com product and part-details pages) | Active. **In-Stock: 0**; "2,500 expected in stock on 25-Jan-2027"; lead time 26 weeks. $8.87 (1), $6.882 (10), $5.8414 (100), $5.71912 (250), $5.16001 (2,500 T&R) | TI store: "Out of stock". Inventory limit "to protect sample purchases". ti.com did not display a price (UNVERIFIED) | **Listed: C22453052, stock 7,298.** $6.5845 (1), $5.6278 (10), $5.0451 (30), $4.5585 (100). productCycle "normal". LCSC labels the package "VQFN-FCRLF-16(4.5x5.5)", which disagrees with TI's 17 pins |
| **LMG2100R026VBNR** | **Active** (ti.com) | Active. **In-Stock: 0**; 1,742 expected 22-Mar-2027; 758 estimated 04-Oct-2027; 26 weeks. $12.51 (1), $9.823 (10), $8.4138 (100), $7.49136 (2,500 T&R) | TI store: "Out of stock" | Listed: C44231310, **stock 0**. $21.1562 (1), $20.518 (10) |
| **EPC2306** (recommended discrete FET) | **Preferred** (epc-co.com) | Active, **In-Stock 3,081**, 16 weeks. $5.45 (1), $3.618 (10), $2.5808 (100), $1.875 (3,000 T&R) | EPC store: "3,081 In Stock", same price table | Listed: C19275963, **stock 80**. $6.5736 (1), $4.7276 (100) |
| EPC2302 | **Active, EPC recommends EPC2367 for new designs** | Active, In-Stock 1,503, 16 weeks. $8.58 (1), $4.2798 (100) | EPC store: 1,503 in stock; $9.09 (1), $4.5366 (100) | Listed: C5353503, **stock 3**. $13.7509 (1) |
| EPC2367 | **Preferred** | Active, In-Stock 45,006, 16 weeks. $7.37 (1), $3.6158 (100) | EPC store showed no price or stock | **Not found on LCSC** (UNVERIFIED; web search found no LCSC listing) |
| **LMG1210RVRR** (recommended driver) | **Active** (ti.com) | Active. **In-Stock: 0**; 2,264 expected 18-Feb-2027; 736 expected 04-Mar-2027; 26 weeks. $5.18 (1), $3.2982 (100), $2.86055 (3,000 T&R) | – | **Listed: C2677136, stock 2,267.** $12.8072 (1), $9.1721 (100) |
| uP1966E (fails the 100 V rule) | **Active** (epc-co.com) | Active, In-Stock 112,818. $2.35 (1) | – | Listed: C3654946, stock 0 |
| EPC23102 | Preferred | Active, In-Stock 16,929. $8.57 (1), $5.6342 (100) | – | Listed as EPC23102ENGRT, C5729483, stock 0 |
| EPC23108 | Active | Active. In-Stock 0; 2,912 expected 29-Dec-2026; 18 weeks. $9.21 (1) | – | not checked |
| EPC23104 | Preferred | Active, In-Stock 5,044. $5.04 (1) | – | not checked |
| LMG3100R044VBER | Active | Active, In-Stock 2,119, **39 weeks**. $8.77 (1) | – | not checked |
| LMG3100R017VBER | Active | "not kept in stock at DigiKey"; 39 weeks; $10.04234 (2,500 T&R only) | – | not checked |

---

## 5. Discrepancies found in the sources (worth knowing before an interview)

1. **LMG2100R044 moisture level:** §11.1 says MSL3 (p.22); the Package Option Addendum says Level-2-260C-1 YEAR (PDF p.23).
2. **LMG2100R044 height:** "0.89mm" in §3 (p.1); package outline says 0.72–0.85 mm (PDF p.26).
3. **LMG2100R044 thermal table pin count:** the header says "9 PINS" (p.5); the package is 17-pin.
4. **LMG2100R044 VCC UVLO hysteresis:** 210 mV typ in the table (p.5); §7.3.2 text says "200 mV of hysteresis" for both UVLOs (p.12).
5. **LMG2100R044 continuous current:** specified only at TJ = 25 °C (p.4). The R026 is specified at TJ < 125 °C, so the two are not like-for-like.
6. **LMG2100R026 revision dates:** the PDF header says "Revised October 2024"; ti.com lists Rev. A dated Mar 31, 2025. The title says "53A"; the abs max says 55 A continuous.
7. **LMG3100R044 current:** the ti.com parametric table says ID 35 A; datasheet SLUSF82C says 46 A (TJ = 125 °C).
8. **LMG3100R044 thermal table:** §5.5 is blank, with no values (SLUSF82C p.5). UNVERIFIED.
9. **uP1966E rating:** EPC's page calls it "80 V"; the datasheet abs max is 85 V. Both are below 100 V.
10. **EPC moisture level:** EPC QFN datasheets state MSL1, but the EPC2302 and EPC2306 product pages list "PCN260501 – MSL rating update for QFN parts". Not opened; check it before reflow planning.

## 6. UNVERIFIED items (summary)

- LMG2100R044 rise/fall-time specification: none in the datasheet; only scope readouts and a slew graph.
- LMG2100R044 RθJC(bot): not given.
- LMG2100R044 VCC current vs frequency: only a 500 kHz point is given.
- LMG2100R044 VIN bypass-capacitor values and sizes, and the recommended input capacitance: not given.
- LMG2100R044 electrical potential of the exposed top dies: not stated.
- ti.com prices: not displayed.
- Mouser stock: blocked.
- EPC2367 on LCSC: not found.
- LMG3100R044 thermal metrics: blank in the datasheet.
- ePower stages (EPC23102, EPC23104, EPC23108): no pulsed-current rating.
