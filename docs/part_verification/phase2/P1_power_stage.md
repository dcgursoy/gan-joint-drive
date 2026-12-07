# P1 power stage: EPC2367 + LMG1210 pin tables and application values (Rev A)

Prepared 2026-12-06 for the 48 V / 1 kW three-phase GaN drive: two EPC2367 per phase, one LMG1210 per phase, VDD fed directly from 5 V (LDO bypassed), MCU drives independent HI/LI with dead time, 100 kHz PWM.

Rules followed: every fact below comes from the cited manufacturer document. Anything I calculated is marked **[derived]**, and anything I could not confirm is marked **UNVERIFIED** with the reason. Distributor stock counts were read on 2026-12-06 and will change.

Pin CSVs: `p2/EPC2367_pins.csv`, `p2/LMG1210_pins.csv`.

## 0. Sources

| ID | Document | Revision | Where I got it | Local copy (under `p2/pwr/`) |
|---|---|---|---|---|
| EPC | EPC2367 eGaN FET datasheet, 13 pp. | Version 2.2, "Revised June 12, 2026" (p1, p13 status table) | epc-co.com URL given in the task | `dl_epc/EPC2367_datasheet.pdf` |
| TI-DS | LMG1210 datasheet SNOSD12D, 29 pp. | Rev D, "November 2018, revised January 2019". The ti.com product page lists "(Rev. D)" as the current datasheet and the part as ACTIVE. | ti.com/lit/ds/symlink/lmg1210.pdf | `dl_ti/lmg1210.pdf` |
| TI-EVM | SNVU572, "Using the LMG1210EVM-012 300 V Half-Bridge Driver for GaN" | January 2018 | ti.com/lit/pdf/snvu572 | `dl_ti/snvu572.pdf` |
| NXP-D | Nexperia BAT46WJ product data sheet | v.3, 1 October 2022 (p9 revision history) | nexperia.com returned HTTP 403 to automated fetches, so this copy came from a distributor mirror (store.comet.bg). The PDF carries Nexperia's own header, footer and copyright. | `dl_diode/BAT46WJ_mirror_comet.pdf` |
| DIO | Diotec BAT46WS datasheet | "Version 2026-07-20" | diotec.com | `dl_diode/diotec_bat46ws.pdf` |
| MUR | Murata reference sheet GRM188R72A104KA35-01A | "as of Jun.17,2026" | search.murata.co.jp | `dl_cap/GRM188R72A104KA35-01A.pdf` |
| SEM | Samsung reference sheet CL10B103KC8NNNC | no date printed | Samsung's sheet, hosted by Digi-Key (mm.digikey.com) | `dl_cap/CL10B103KC8NNNC_Spec.pdf` |

The text was extracted with `pdftotext -layout` into `p2/pwr/txt/`. Every table or figure quoted here was also rendered to PNG (`p2/pwr/png/`) and read visually, because pdftotext scrambles table columns in these PDFs.

---

## 1. EPC2367 (EPC datasheet v2.2, 2026-06-12)

### 1.1 Terminal numbering and assignment

The datasheet numbers the terminals. Page 8 has a "TRANSPARENT VIEW" with pads labelled 1 to 5 and a "PIN / Description" table:

| Pin | Function | Source |
|---|---|---|
| 1 | Gate | EPC p8, PIN Description table |
| 2 | Source | EPC p8 |
| 3 | Drain | EPC p8 |
| 4 | Source | EPC p8 |
| 5 | Drain | EPC p8 |

- This matches the package table: "N = 5", with Note 3 "N is the total number of terminals" (EPC p7, dimension table).
- In the p7 bottom view the bars run Drain / Source / Drain / (Source + Gate). That is the same pad set seen from the other side.
- Orientation marks: "Die orientation dot, Gate Pad is under this corner" (EPC p5, Part Marking). The top view also shows a "Gate identifier" (EPC p7).
- Exposed die: "The exposed die is the silicon substrate that is internally connected to the source. It is not recommended to use it as an electrical connection" (EPC p7). Page 1 adds: "Top of FET is electrically connected to source". The exposed die is on the top face, has no terminal number and is not part of N = 5, so **it is not a row in the CSV**. It matters for the heatsink: page 11 says the thermal interface material must give electrical isolation in a half-bridge.
- The datasheet has **no I/O-type column**. The CSV uses `Passive` for all five pins. That is the usual convention for a discrete FET symbol, not a datasheet value.

### 1.2 Kelvin source

- **There is no separate Kelvin source terminal.** The only terminals are the five above (p7 N = 5, p8 table).
- Page 10, Layout Considerations: "a via next to the source pad closest to the gate pad is used as Kelvin connection for the gate driver return path." Figure 13 (p10) marks this "Source Kelvin Connection" with a star on **pad 2, beside gate pad 1**, and labels the arrow from pad 2 "Gate return".
- The same page says the gate loop and power loop "should be orthogonal" (Fig. 13), and that the first inner layer is the reference for the gate loop: "ground for the bottom FET and switch node for the top FET".
- [derived, schematic suggestion] To make the Kelvin return explicit in Altium, give the driver return (LMG1210 VSS for the low-side FET, HS for the high-side FET) its own net and join it to the FET source with a net-tie at pad 2. TI's own EVM schematic uses net-ties this way (NT1 "Net-Tie" and NT2 "SW", SNVU572 p5 Fig. 2).

### 1.3 Recommended land pattern (EPC p9, "Land pattern is solder mask defined", mm)

The drawing gives magnitudes from the package centre lines. In the drawing the gate pad is in the upper-left, oriented the same way as the p8 transparent view.

- **Pins 3 and 4 (inner bars):** 0.30 × 3.70 (2x), centred at x = 0.415 either side of centre, spanning y = ±1.850.
- **Outer columns (pins 1 and 2 on the gate side, pin 5 on the other side):**
  - Pad body runs from x = 1.095 to x = 1.500 from centre (column centre line 1.297).
  - For |y| > 1.500 out to 1.850 the pad necks down to x = 1.095 to 1.395.
  - Fingers stick out to x = 1.850. The width dimension "0.300 (15x)" applies.
  - Pin 5 has four fingers, at y = 0.975, 0.325, −0.325, −0.975.
  - Pin 2 has two fingers, at y = −0.325 and −0.975 (drawing labels 0.325 / 0.975 on the source side).
  - Pin 1 has one finger, centred at y = 0.880.
- **Gate pad (pin 1):** y = 0.730 to 1.850. Centre line labelled 1.290, finger centre 0.880.
- **Source pad (pin 2):** top edge at y = 0.380 on the gate side, running to 1.850 on the opposite side. Centre line labelled 0.735.
- **Gaps:** 0.350 between the gate pad and source pad 2. 0.530 (3x) between adjacent pads in x.
- **Corner radius:** R0.075.

### 1.4 Recommended copper drawing (EPC p9, mm)

- Gate copper: 0.992 × 1.28, centred x = 1.429, y = 1.285.
- Source-2 copper: 0.992 × 2.39, centred x = 1.429, y = 0.730 on the far side of centre.
- Pins 3 and 4: 0.621 × 3.85 (2x), centred x = 0.415.
- Pin 5: 0.992 × 3.85, centred x = 1.429.
- Gaps: 0.180 between gate copper and source copper; 0.208 (3x) between columns.
- Corner radius R0.050.
- [derived] Footprint construction: copper from p9 "copper drawing", solder-mask openings from p9 "land pattern" (solder-mask defined), paste from p8 "stencil drawing". I checked the copper numbers against each other: 1.285 − 0.64 = 0.645 and −0.730 + 1.195 = 0.465, which gives the stated 0.180 gap.

### 1.5 Stencil (EPC p8, for the paste layer only)

- 0.55 × 1.196 (gate) plus a 0.25 × 0.45 finger aperture.
- 0.55 × 2.305 (source 2).
- 0.40 × 1.751 (4x) for pins 3 and 4.
- 0.49 × 1.751 (2x) for pin 5.
- 0.275 × 0.38 (6x) finger apertures.
- **UNVERIFIED:** one coordinate under the 0.55 × 2.305 aperture prints as just "220", which looks truncated. It does not affect the schematic. Confirm it against EPC's Altium library before building the paste layer (p12 links "Library of Altium footprints for production FETs and ICs").

### 1.6 Ratings relevant to the schematic

| Item | Value | Source |
|---|---|---|
| VDS continuous / repetitive transient | 100 V / 120 V (DCFactor ≤ 1 %) | EPC p1 Maximum Ratings |
| VGS | +6 V, −4 V; 7 V repetitive transient | EPC p1 Maximum Ratings |
| Gate drive | "ON = 5-5.25 V typical, OFF = 0 V (negative voltage not needed)" | EPC p1 Application Notes |
| RDS(on) | 1.2 mΩ typ, 1.5 mΩ max at VGS = 5 V, ID = 30 A | EPC p1 Static Characteristics |
| QG | 17 nC typ, 20 nC max (VDS = 50 V, VGS = 5 V, ID = 30 A) | EPC p2 Dynamic Characteristics |
| RG (internal) | 0.6 Ω typ | EPC p2 |
| QRR | 0 | EPC p2 |
| Reverse conduction (VGS = 0) | about 2.5 V at 50 A, 125 °C (read from curve, typ.); "EPC recommends 0 V for OFF" | EPC p3 Fig. 8 |

---

## 2. TI LMG1210 (SNOSD12D, Rev D)

### 2.1 Pin table: RVR WQFN-19 plus two exposed pads (TI-DS p3)

| No. | Name | I/O | Description (datasheet text) |
|---|---|---|---|
| 1, 11, 15 | NC | — | Not internally connected. |
| 2 | VIN | I | 6 V to 18 V input to LDO. If LDO is not required, connect to VDD. |
| 3, 7 | VSS | — | Low-side ground return: all low-side signals are referenced to this ground. |
| 4 | VDD | O | Low-side driver supply and LDO output. 5 V |
| 5 | DHL | I | Sets the dead time for a high-to-low transition in PWM mode by connecting a resistor to VSS. If using IIM this pin can be left floating, tied to GND, tied to VDD. |
| 6 | DLH | I | Sets the dead time for a low-to-high transition in PWM mode by connecting a resistor to VSS. Tie to VDD to select IIM. |
| 8 | LO | O | Low-side driver output. |
| 9, 13, 16 | HS | I | Switch node and high-side driver ground. These pins are internally connected. |
| 10 | HO | O | High-side driver output. |
| 12 | HB | I | High-side driver supply. Bootstrap diode cathode connection point. |
| 14 | NC1 | I | For proper operation, this pin should be either unconnected or tied to HS. |
| 17 | BST | O | Bootstrap diode anode connection point. |
| 18 | EN/HI | I | Enable input or high-side driver control. In PWM mode this is the EN pin. In IIM mode this is the HI pin. |
| 19 | PWM/LI | I | PWM input or low-side driver control. In PWM mode this is the PWM pin. In IIM mode this is the LI pin. |
| 20 | Thermal Pad (VSS) | I | Connected to VSS. |
| 21 | Thermal Pad (HS) | I | Connected to HS. |

- The two exposed pads are numbered 20 and 21 in the pin table (p3). The RVR0019A package outline (p23, drawing 4222723/B) labels them "20" (beside pins 1/19/5/6) and "21" (beside pins 10/11/15/16), and notes "The package thermal pad must be soldered to the printed circuit board for thermal and mechanical performance".
- Each pad cools its own die only: "very limited thermal coupling between a die and the opposite thermal pad" (p19).
- How I mapped the I/O column to Altium types in the CSV: I → Input, O → Output. Neither "—" maps to a type, so NC becomes Passive and VSS becomes Power. Those two choices are mine.
- **VDD is "O" because it is the LDO output.** With the LDO bypassed, the 5 V rail drives it. If Altium ERC flags the output pin on the power net, changing it to Power or Passive is a schematic-convention choice, not a datasheet change.
- No pin is active-low. EN is active-high: EN = 0 forces HO = LO = 0 (p15 Table 1).

### 2.2 Absolute maximum and recommended operating conditions (TI-DS p4, §6.1 and §6.3)

| Parameter | Abs max (min / max) | Recommended operating (min / nom / max) |
|---|---|---|
| VDD | −0.5 / 5.5 V | 4.75 / 5.00 / 5.25 V "(if bypassing internal LDO)" |
| VIN | −0.5 / 20 V | 6 / — / 18 V "(if using internal LDO)". Bypass case: tie to VDD (see 2.4). |
| VHB − VHS | −0.5 / 5.5 V ("Bootstrap supply voltage, continuous") | 3.80 / — / 5.25 V |
| VHS | −300 / 300 V ("High Side Voltage Without Bootstrap Diode") | VHS − VSS: −200 / 200 V. Note (1): "If using a bootstrap diode, actual negative HS pin voltage may be more limited, see Section 7.3.6" |

Also on p4:
- VLI, VHI: abs max −0.5 / 10 V; recommended −0.3 / 10 V.
- VDLH, VDHL, VLO, VBST: −0.5 / VDD + 0.5 V.
- VHO: VHS − 0.5 / VHB + 0.5 V.
- TJ: −40 to 150 °C abs, −40 to 125 °C recommended.
- CMTI: 300 V/ns max.
- RDHL, RDLH: 20 kΩ to 1800 kΩ.
- §8.3 (p20), Don't #3: do not "allow the device to experience pin transients above 200 V".
- The abs max table prints the DLH/DHL row as "VDHL, VDHL". That is a datasheet typo.

The 48 V bus is well inside the ±200 V recommended HS range.

### 2.3 Mode selection, EN behaviour and independent-input mode

- **Mode is set by DHL and DLH and is latched at power-up:** "The state of the pins is sampled at power up and cannot be changed during operation" (§7.4, p15).
- **IIM strap:** "For independent input mode, DLH is tied to VDD and DHL is internally set to high-impedance and can be tied to VDD, tied to ground or left floating" (§7.4, p15). Figure 16 (p15) shows IIM as DHL = "Leave Floating or Tie to VSS" and DLH = VDD.
- **Recommendation:** tie DLH straight to the VDD net, and DHL to VSS. DHL-to-ground is the only option that the pin table, the §7.4 text and Fig. 16 all allow. Use no DHL/DLH resistors and do not drive these pins from an MCU GPIO, because they are sampled at power-up.
- **EN in IIM:** there is no enable function. Pin 18 becomes HI (p3). In PWM mode, EN = 0 gives HO = LO = 0 (Table 1, p15).
- **No shoot-through interlock in IIM.** In Table 1 (p15), HI = 1 and LI = 1 give **HO = 1 and LO = 1**. §8.2.2.4 (p18): "LI and HI cannot be high at the same time. The controller is responsible for assuring that the LI and HI on-times do not overlap", and "the dead time-generating circuit will be inoperative". So the MCU's dead time is the only protection against shoot-through.
- **Inputs:**
  - Thresholds: VIR 1.70 to 2.45 V, VIF 0.70 to 1.30 V, hysteresis 1 V typ.
  - Internal pull-down RIPD: 100 / 200 / 300 kΩ (TI-DS p5). Inputs left floating during MCU reset are pulled low.
  - [derived] 3.3 V logic clears the 2.45 V maximum rising threshold.
- **UVLO** (p5): VDD rising 4.00 / 4.25 / 4.50 V; HB − HS rising 3.40 / 3.55 / 3.8 V, falling 3.30 / 3.45 / 3.65 V.

### 2.4 Application component values: what the datasheet actually gives

**VIN with the LDO bypassed** (§7.3.2, p12):
- "If the input supply is already 5 V ±5%, then the LDO can be bypassed. This is achieved by connecting the 5 V supply directly to the VDD pin. The VIN pin should be tied to the VDD pin, and the capacitor on the VIN pin can be removed. Do not ground the VIN pin."
- §9 (p20) repeats: "The VIN and VSS capacitor can be removed if the LDO is bypassed."
- So no VIN capacitor is needed. [derived] The 5 V rail must hold 4.75 to 5.25 V (recommended range) and never exceed 5.5 V (abs max).

**VDD bypass:**
- §9 (p20): "TI also recommends using 2 capacitors across VDD and VSS pin: a 100 nF ceramic surface-mount capacitor for high frequency filtering placed very close to VDD and VSS pin, and another surface-mount capacitor, 220 nF to 10 µF, for IC bias requirement."
- §7.3.2 (p12), for LDO stability: at least 0.3 µF with ESR below 500 mΩ, X7R recommended. "There is no maximum limit on the capacitance".
- §8.2.2.1 (p17): when using larger bootstrap capacitors, keep VDD capacitance : CBST **at least 5 : 1**.
- §10.1 (p21): the VDD-to-VSS cap has higher placement priority than the VIN-to-VSS cap.

**Bootstrap capacitor (HB–HS):**
- **The datasheet gives no number, only Eq. 7** (§8.2.2.1, p17): (0.5 nC + Qrr + QgH + IHB × ton) / ΔV = CBST,min.
- The 0.5 nC term is "the additional charge per cycle removed from the bootstrap due to high side dynamic current".
- TI's EVM uses C14 = 0.47 µF, 6.3 V (TDK YFF18PW0J474M, a feed-through capacitor) (SNVU572 Table 4, p16, and schematic p5).
- [derived] For this design: QgH = 20 nC (EPC QG max, p2); IHB = 850 µA (TI-DS p5, max); Qrr ≈ 0 (Schottky). Diode leakage, about 0.6 mA typ at 48 V and 125 °C (Nexperia Fig. 4), is added to IHB because it also drains HB. ton,max = 9.5 µs (assumed 95 % maximum duty at 100 kHz).
  - Charge = 0.5 + 20 + (0.85 + 0.6) mA × 9.5 µs ≈ 34 nC.
  - For ΔV = 0.1 V, CBST,min ≈ 0.34 µF.
  - **Use 0.47 µF X7R, ≥ 10 V**: ΔV ≈ 73 mV, and it matches TI's EVM value.
  - The 5 : 1 rule then needs ≥ 2.35 µF of effective VDD capacitance, so use 100 nF plus 10 µF (within the 220 nF to 10 µF range).
- [derived] Refresh: the bootstrap charges only while the low-side FET is on (internal switch, §7.3.1, p11). The MCU must give LO a minimum on-time every cycle, or at least often enough. At 100 % high-side duty, HB droops at roughly (IHB + leakage) / CBST ≈ 3 V/ms with 0.47 µF, reaching HB UVLO in under 1 ms.
- Start-up: "There is a 1 kΩ resistor connected between the drain and source of this internal bootstrap switch to allow the bootstrap capacitor to slowly charge at start-up before the low-side FET is turned on" (§7.3.1, p11). [derived] τ = 1 kΩ × 0.47 µF ≈ 0.47 ms, so wait about 2.5 ms (5τ) before the first PWM.

**Bootstrap diode** (§8.2.2.2, p17):
- Voltage: "the rated blocking voltage equal to the maximum Vds of the GaN FET". For EPC2367 that is 100 V.
- Type: "For low or moderate frequency operation ultra-fast recovery diodes (<50 ns) are recommended … For high-frequency operation a Schottky diode is recommended. To minimize switching losses and improve performance, it is important to select a diode with low capacitance."
- Figure 17 (p16) draws a Schottky symbol from BST (anode) to HB (cathode).
- No specific part number is named in the datasheet. TI's EVM uses **BAT46WJ,115**, "Diode, Schottky, 100 V, 0.25 A, SOD-323F" (SNVU572 Table 4, p16, D1).
- Place the diode "as close as possible to the LMG1210 to minimize the inductance of the BST to HB loop" (§10.1, p21).
- Only for low-side on-times under 20 ns does TI recommend a small GaN FET as a synchronous bootstrap instead (p17). That does not apply here.

**Gate resistors:**
- **The datasheet specifies none.** Fig. 17 (p16) draws HO and LO straight to the gates.
- §8.2.2.5 (p19) only says "If using a non-zero external gate resistor of value Rg,ext, some of this power will be dissipated in this external resistor".
- TI's EVM fits R3 (HO) and R10 (LO) = 0 Ω, 0201 (SNVU572 Table 4).
- **UNVERIFIED (no source gives one):** a recommended non-zero value. Fit 0402 pads and start at 0 Ω.
- Each side has a single output pin (HO, LO), with no split source/sink pins (p3). Different turn-on and turn-off strengths would need an external resistor-plus-diode network.
- Drive strength: 1.5 A source / 3 A sink (p1); IOH 0.85 / 1.58 / 2.4 A and IOL 2.0 / 3.1 / 4.3 A (p6).

**DHL/DLH in independent-input mode:** no resistors. DLH goes to VDD and DHL to VSS (see 2.3). The 20 kΩ to 1.8 MΩ resistors (Eq. 4, p13) are for PWM mode only. TI's EVM has 20.0 kΩ + 1 MΩ trimmers fitted for PWM mode, and jumper J6 ties DLH to 5 V for IIM (SNVU572 p5, p16).

**HS-referenced capacitors:**
- The only HS-referenced capacitor in the datasheet is the **HB-to-HS** bypass/bootstrap capacitor: "placing high-quality ceramic bypass capacitors as close as possible between the HB to HS and VDD to VSS" (§8.2.2.1, p17; again §10.1, p21).
- There is **no** HS-to-VSS or other HS capacitor. Instead §10.1 says "Minimize capacitance from the high-side pins to the input pins".
- Tie NC1 (pin 14) to HS (p3). TI's EVM routes pin 14 to the switch node through net-tie NT2 (SNVU572 p5).
- The HS thermal pad (21) goes to HS.

**Negative HS during dead time** (§7.3.6, p13–14):
- Large current flows from BST through the diode once VHS < −VBST(diode VF) − VESD (≈ 0.7 V) − (VHB − VHS) (Eq. 6).
- [derived] With BAT46WJ VF ≈ 0.3 V and VHB − VHS ≈ 4.6 V, the threshold is about −5.6 V. EPC2367 reverse conduction is about −2.5 V at 50 A (EPC Fig. 8), leaving about 3 V of margin for ringing.
- TI lists "additional resistance purposely added in series with the bootstrap diode" as one way to limit this current. [derived] A 0402 0 Ω placeholder in series with the diode costs nothing on Rev A.

**Ground bounce** (§8.2.2.3, p17–18):
- Connect VSS to the low-side FET source by a very low-inductance path.
- Options against false triggering, in rising order of strength: single-point join of system and power ground at the LMG1210; series-R input RC filter; common-mode choke on each input with 100 Ω series. This matters if a shunt sits under the low-side FET.

---

## 3. Bootstrap diode: Nexperia BAT46WJ,115 (the one TI's LMG1210 EVM uses)

| Item | Value | Source |
|---|---|---|
| Type | Planar Schottky barrier diode with integrated guard ring | NXP-D p1 §1 |
| VR (limiting value; this datasheet gives no separate VRRM row) | 100 V | NXP-D p2 Table 5 |
| IF | 250 mA; IFSM 2.5 A (tp < 10 ms) | NXP-D p2 Table 5 |
| VF | 315 / 350 mV (typ / max) at 10 mA; 415 / 475 mV at 50 mA; 710 / 850 mV at 250 mA | NXP-D p4 Table 7 |
| Cd | max 39 pF at 0 V, max 21 pF at 1 V (1 MHz); typical curve about 3.5 to 4 pF at 40 to 50 V | NXP-D p4 Table 7; p5 Fig. 5 |
| trr | 5.9 ns typ (IF = IR = 10 mA, IR(meas) = 1 mA). No Qrr is specified. Being a Schottky, it has no minority-carrier recovery. | NXP-D p4 Table 7 |
| IR | max 2 µA at 50 V, 25 °C; max 44 µA at 50 V, 60 °C; max 600 µA at 100 V, 85 °C; typ about 0.6 mA at 48 V, 125 °C | NXP-D p4 Table 7; p5 Fig. 4 |
| Package | SC-90 / SOD323F, 1.7 × 1.25 × 0.7 mm body; pin 1 = K (cathode, marking bar), pin 2 = A; marking "JK" | NXP-D p1 Table 2; p2 Tables 3–4 |
| Status | Digi-Key "Active". Nexperia product page shows "Production" (search-result snippet only; the page itself returned 403). | Digi-Key product page; web search |
| Digi-Key stock | **0** (1727-4817-1-ND); "3,000 expected in stock on 08-Nov-2027" | digikey.com, 2026-12-06 |
| LCSC stock | **43,540** (C114696) | LCSC product API, 2026-12-06 |

Checks against the design:
- [derived] Reverse voltage seen by the diode is about the bus voltage, 48 V plus ringing, against a 100 V rating. It meets the ≥ 100 V rule and the TI rule "equal to the maximum Vds of the GaN FET".
- [derived] Average forward current is about (QG + 0.5 nC) × fsw + IHB ≈ 2.9 mA, far below 250 mA.
- The datasheet allows ultra-fast diodes at moderate frequency, but a Schottky gives the zero-recovery behaviour asked for.

**Revision currency is partly verified.** The PDF says v.3, 2022-10-01, and a nexperia.com search snippet gives the same date. I could not open nexperia.com directly.

**Backup with Digi-Key stock:** Diotec **BAT46WS**, SOD-323F.
- VRRM 100 V; IFAV 150 mA; IFSM 750 mA.
- CT max 10 pF at 0 V, 1 MHz; trr < 6 ns.
- VF < 450 mV at 10 mA.
- Source: DIO p1–2, Version 2026-07-20.
- Digi-Key **94,063** in stock (4878-BAT46WSCT-ND, Active).
- LCSC: **UNVERIFIED**. I found no Diotec-branded BAT46WS listing; LCSC's BAT46WS listings come from other makers.

---

## 4. 100 V high-frequency MLCCs at each FET pair (0603)

| Value | Part | Specs (manufacturer sheet) | Digi-Key (2026-12-06) | LCSC (2026-12-06) |
|---|---|---|---|---|
| 0.1 µF | **Murata GRM188R72A104KA35D** | 1608M (0603), X7R (EIA), 0.1 µF, DC 100 V, ±10 %, −55 to 125 °C, L 1.6 ± 0.1 × W 0.8 ± 0.1 × T 0.8 ± 0.1 mm; package code D = 180 mm reel, 4000 pcs (MUR p2) | 490-3285-1-ND, **3,412,398** in stock, Active | C77058, **43,014** |
| 10 nF | **Samsung CL10B103KC8NNNC** | "CAP, 10nF, 100V, ±10%, X7R, 0603", L 1.60 ± 0.10, W 0.80 ± 0.10, T 0.80 ± 0.10 mm, 7" reel / 4K (SEM p1) | 1276-1196-1-ND, **282,642** in stock, Active | C84709, **70,750** |

- Why these two: Murata's 10 nF (GRM188R72A103KA01D) had only 32 in stock at Digi-Key. Samsung's 0.1 µF (CL10B104KC8NNNC) had 0 at Digi-Key, with 4,000 expected 24-May-2027, although LCSC C15725 has 125,950. TDK C1608X7R2A103K080AA (10 nF) had 864,144 at Digi-Key, but product.tdk.com returned 403, so I could not read its manufacturer sheet. I did not pick it.
- **UNVERIFIED:** effective capacitance at 48 V DC bias for both parts. Neither reference sheet gives a part-specific DC-bias curve; the Murata sheet only shows a generic "Example of DC Bias characteristics" (MUR §2-5). A 100 V X7R 0603 loses a noticeable share of its capacitance at 48 V. Check Murata SimSurfing / Samsung's characterisation tool before fixing the count per phase.

---

## 5. Gate resistors: 0402 thick film is fine

- TI's own EVM BOM uses 0402 thick-film parts rated 0.063 W, e.g. "RES, 0, 5%, 0.063 W, 0402", ERJ-2GE0R00X (SNVU572 Table 4).
- [derived] Total gate-drive power per FET is QG × VDD × fsw = 20 nC × 5 V × 100 kHz = 10 mW. That is the upper bound even if all of it went into Rg,ext, and it is well under 63 mW.
- Peak current is ≤ 4.3 A (IOL max, TI-DS p6) for nanoseconds. [derived] The energy per edge is about ½·QG·V ≈ 50 nJ.
- **Not checked:** the pulse rating of whichever specific resistor is chosen.

---

## 6. UNVERIFIED items and datasheet inconsistencies

1. **LMG1210 bootstrap capacitor value:** the datasheet gives only Eq. 7, no number. 0.47 µF is [derived] and matches TI's EVM.
2. **Gate resistor value:** no recommended value in either datasheet. TI's EVM uses 0 Ω.
3. **MLCC capacitance at 48 V DC bias:** no part-specific data in the manufacturer sheets.
4. **EPC2367 stencil:** one coordinate prints as "220" (p8), apparently truncated.
5. **BAT46WJ datasheet copy:** taken from a distributor mirror because nexperia.com returned 403. Content is Nexperia's own v.3, 2022-10-01. Revision currency is confirmed only through a search snippet.
6. **Diotec BAT46WS at LCSC:** not found.
7. **Samsung spec sheet:** no revision date printed. Status comes from Digi-Key ("Active").
8. **LMG1210 DHL in IIM:** three slightly different statements. The p3 pin table says floating, GND or VDD; §7.4 says VDD, ground or floating; Fig. 16 says floating or VSS only. Tie DHL to VSS, the only option all three allow.
9. **LMG1210 typo:** the abs max table row reads "VDHL, VDHL" (p4).
10. **LMG1210 MSL:** p22 text says "released as MSL3"; the package addendum dated 6-Feb-2026 says "Level-2-260C-1 YEAR".
11. **LMG1210 voltage class:** the datasheet title says 200 V (recommended HS ±200 V; abs max ±300 V). TI's EVM guide calls it a "300 V Half-Bridge Driver". Design to 200 V.
12. **LMG1210 pin 14:** the datasheet calls it NC1; TI's EVM schematic symbol labels it HS and connects it to the switch node through a net-tie. Both are consistent with "unconnected or tied to HS".

## 7. Schematic checklist per phase (summary)

- **LMG1210 supply:** VDD and VIN tied to +5 V; 100 nF + 10 µF X7R from VDD to VSS, right at pins 4 and 3; no VIN capacitor.
- **Mode straps:** DLH (pin 6) to VDD; DHL (pin 5) to VSS. EN/HI (pin 18) = MCU HI; PWM/LI (pin 19) = MCU LI. Optional series-R input filter footprints.
- **Bootstrap:** BAT46WJ anode on BST (17), cathode on HB (12), with an optional 0402 0 Ω in series. 0.47 µF X7R from HB (12) to HS.
- **Driver ground:** HS pins 9, 13, 16 and pad 21 on HS; NC1 (14) to HS; VSS pins 3, 7 and pad 20 on VSS; NC pins 1, 11, 15 open.
- **Gates:** HO (10) → 0402 Rg → EPC2367 high-side pin 1; LO (8) → 0402 Rg → EPC2367 low-side pin 1.
- **Kelvin returns:** high-side driver return (HS) and low-side return (VSS) join at the source pad 2 of each FET, through net-ties.
- **Power stage:** FET pins 3 and 5 are drain, 2 and 4 are source. High-side drain goes to +48 V; high-side source = low-side drain = phase node; low-side source goes to PGND or the shunt. 0.1 µF (GRM188R72A104KA35D) and 10 nF (CL10B103KC8NNNC), both 100 V 0603, from +48 V to PGND right at each FET pair.
- **Firmware rule:** never assert HI and LI together (no interlock in IIM); guarantee a minimum LO on-time for bootstrap refresh; wait about 2.5 ms after 5 V comes up before the first PWM edge.
