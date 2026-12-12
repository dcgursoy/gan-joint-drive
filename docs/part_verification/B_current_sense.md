# B: Current sensing, hardware overcurrent comparator, phase shunts, bus-divider resistors

Rev A GaN 3-phase drive: 48 V nominal / 60 V abs-max bus, every bus-connected part rated at least 100 V, 20 A RMS continuous, 40 A for 2 s, 100 kHz PWM, switch-node dv/dt 20-50 V/ns, inline phase shunts (common mode 0 to 48 V at every edge), STM32G474 (12-bit ADC, 3.3 V), 60 mm round PCB.

Research date (all statuses, stock and prices): **2026-12-06**.

## How the data was read

- Each PDF was fetched from the manufacturer. The Read tool could not render pages because `pdftoppm` is not installed, so I read the tables from the saved PDFs with `pdftotext -layout` (xpdf 4.00) and `pdfplumber`. Where the table columns came out scrambled, I rebuilt the rows from word coordinates. I did not use any scripted fetches summary for a number.
- Some 3.3 V propagation-delay values exist only as curves (TLV902x Fig. 5-19/5-20). I read those from the PDF's vector curve data, mapped onto the axis tick labels. They are marked "read from figure (approx.)".
- analog.com resets automated connections from this network (scripted fetches and curl). I read the ADI product pages and the ADCMP391/392/393 datasheet in a browser instead. The datasheet text came from an in-page fetch of the official ADI PDF, so no local copy was saved. The Bourns CSS2H-2512 datasheet was read the same way, because bourns.com returns 403 to scripted fetches.
- Mouser timed out on every request. Digi-Key worked through scripted fetches. LCSC needed the browser because its results are rendered by JavaScript. LCSC numbers below are **LCSC's own stock** ("In Stock"), not its "Other Suppliers" marketplace.
- Unless marked min or max, values are **typical**. Page numbers are the printed datasheet page numbers.

---

## 0. Summary

| Function | Recommendation | Why | Main caveat |
|---|---|---|---|
| Phase current amplifier | **TI INA241A3IDDFR** (50 V/V, SOT-23-THIN-8) with a 0.5 mΩ shunt, or INA241A2 (20 V/V) with a 1 mΩ shunt | Operates at −5 to 110 V CM, survives −20 to 120 V; enhanced PWM rejection; 1.1 MHz BW at all gains | The datasheet gives **no dv/dt (V/ns) rating** for the PWM-rejection circuit. A2 (20 V/V) is out of stock at Digi-Key, at LCSC and in the TI store; A3 is in stock at LCSC (6,698) |
| OC comparator (wired-OR to BKIN) | **TI TLV9024** (quad, open-drain) or **TLV9022** (dual, open-drain) | 100 ns tPD-HL typ at 5 V, about 96 ns at 3.3 V / 25 °C / 100 mV overdrive (figure); 1.65-5.5 V; 2×2 mm to SOT-23 packages | Propagation delay is **typical only, no max**. 2nd choice: **TLV7022** (dual open-drain, 310 ns tPHL typ at 5 V, internal hysteresis) |
| Phase shunt | **Vishay WSK1216** (4-terminal, 3.81 × 3.1 mm): L5000 = 0.5 mΩ / 5 W or 1L000 = 1 mΩ / 3 W. **Isabellenhütte BVT-M-R0005-1.0** (2512, 0.5 mΩ, 10 W at 70 °C terminal) | Smallest parts found that meet the 3 W minimum; both in stock at Digi-Key and LCSC | WSK1216 0.5 mΩ component TCR is ±150 ppm/°C. BVT has 2 terminals (Kelvin must be done in the pad layout) |
| Bus divider | **0805 or 1206** thick film (CRCW0805 150 V, RC0805 150 V; CRCW1206 / RC1206 200 V) | 0603 is rated **75 V**: fine for a 60 V bus, but below the project's 100 V rule | Use two 0603 in series if 0603 is required |

**Red flags**
1. **INA241 dv/dt and edge-spacing limits.** The INA241 holds its output for **1 µs** after it detects a large ΔV/Δt common-mode transient. The enhanced rejection only works up to **125 kHz** PWM, or when edges are **≥3 µs apart** (SBOSA30D p.16, §7.3.1.1). At 100 kHz, any phase whose on-time or off-time is below 3 µs (duty below 30 % or above 70 %) falls back to plain AC CMRR. The datasheet has no V/ns figure, so behaviour at 20-50 V/ns is **UNVERIFIED** and must be tested on the bench.
2. **The INA241 delays overcurrent detection.** 1 µs output hold after each edge, plus about 1 µs settling to 1 %, comes before the comparator. Detection latency is set by the amplifier, not the comparator.
3. **INA241 availability.** Digi-Key: A2/A3 DDF 0 in stock, restock Jan-Mar 2027; DGK not stocked (26-week lead time). TI store: A2 DDF out of stock. LCSC has A1/A3/A4/A5 DDF but **0 of A2**.
4. **Comparator speed is typical only.** No TLV902x / TLV702x / TLV170x part has a guaranteed maximum propagation delay.
5. **Parts that fail the ≥100 V rule:** INA240 (operating CM to 80 V, abs max 90 V) and AD8418A (operating CM to 70 V, survival to 80 V).
6. **Comparators that fail the brief:** LM393B/LM339B (300 ns only with TTL-level overdrive, 1 µs at 5 mV; inputs limited to V+ − 1.5 V, or V+ − 2.0 V over temperature, which is only 1.3 V at 3.3 V over temperature). TLV1702 (460/560 ns typ). TLV1822 (450 ns at 12 V, 100 mV). TLV704x (3 µs). ADCMP391/2/3 (4.5-4.7 µs). TLV3202 and LMV762 have push-pull outputs, so they cannot be wired-OR.
7. **0603 thick film is rated 75 V** (Vishay and Yageo): below the 100 V rule.

---

## 1. Current-sense amplifier

Primary document: **TI SBOSA30D, "INA241x −5V to 110V, Bidirectional, Ultra-Precise Current Sense Amplifier With Enhanced PWM Rejection", Rev. D, March 2022, revised December 2024.** Product folders INA241A and INA241B were both **ACTIVE**, datasheet Rev. D dated Dec 9, 2024 (ti.com/product/INA241A and /INA241B, checked 2026-12-06).
Source: <https://www.ti.com/lit/ds/symlink/ina241a.pdf>

Test conditions for the electrical-characteristics table, unless noted: TA = 25 °C, VS = 5 V, VCM = VIN− = 48 V, VREF1 = VREF2 = VS/2 (p.5, §6.5).

### 1.1 Family, A/B split and part numbers

| Gain | A grade (precision) | B grade | Source |
|---|---|---|---|
| 10 V/V | INA241A1 | INA241B1 | p.1 Features; p.2 Table 4-1 Device Comparison |
| 20 V/V | INA241A2 | INA241B2 | same |
| 50 V/V | INA241A3 | INA241B3 | same |
| 100 V/V | INA241A4 | INA241B4 | same |
| 200 V/V | INA241A5 | INA241B5 | same |

The grades differ only in precision (offset, gain error, drift, CMRR; see 1.3). Orderable codes follow `INA241<A|B><1-5>I<pkg>R`, with pkg = **DDF** (SOT-23-THIN-8, 3000/reel), **DGK** (VSSOP-8, 2500/reel) or **D** (SOIC-8, 2500/reel). The Package Option Addendum (Addendum-Page 1-2, dated 8-Nov-2025, PDF p.28-29) lists all 30 orderables as **Active / Production**, MSL 1 (DDF) or MSL 2 (DGK, D).

Revision C to D removed the DGS package from this datasheet ("available in automotive only", p.26, Revision History). The automotive -Q1 versions have their own datasheet, which I did not review.

### 1.2 Supply and common-mode ratings

| Parameter | Value | Source |
|---|---|---|
| Supply VS, operating | 2.7 V min, 5 V nom, 20 V max | p.4 §6.3 Recommended Operating Conditions; p.7 §6.5 |
| Supply VS, absolute max | 22 V (no minimum listed) | p.4 §6.1 Absolute Maximum Ratings |
| Common mode VCM, operating | −5 V to 110 V (nom 48 V) | p.4 §6.3; p.5 §6.5 (−40 to 125 °C) |
| Common mode, absolute max (survival) | −20 V to 120 V | p.4 §6.1; p.1 Features ("Survival voltage: −20V to 120V") |
| Differential VIN+ − VIN−, absolute max | −30 V to 30 V | p.4 §6.1 |
| REF1, REF2, NC, absolute max | GND − 0.3 V to VS + 0.3 V | p.4 §6.1 |
| Quiescent current | 2.5 mA typ, 3 mA max (25 °C); 3.2 mA max (−40 to 125 °C) | p.7 §6.5 |
| Input bias current (each input) | 25 / 35 / 45 µA min / typ / max; constant over the CM range | p.5 §6.5; p.15 §7.3.1.3 |
| Specified temperature | −40 to 125 °C | p.7 |

The part meets the **≥100 V rule** for the 60 V bus on both its operating (110 V) and survival (120 V) common-mode ratings.

### 1.3 DC accuracy

| Variant | Vos typ / max (µV) | Vos drift typ / max (nV/°C) | Gain error typ / max | Gain-error drift typ / max (ppm/°C) | DC CMRR min / typ (dB) |
|---|---|---|---|---|---|
| A1 | ±5 / ±20 | ±50 / ±250 | ±0.002 / ±0.01 % | ±0.05 / ±1 | 150 / 166 |
| A2 | ±3 / ±15 | ±30 / ±150 | ±0.002 / ±0.01 % | ±0.05 / ±1 | 150 / 166 |
| A3 | ±3 / ±10 | ±20 / ±100 | ±0.002 / ±0.01 % | ±0.05 / ±1 | 150 / 166 |
| A4 | ±3 / ±10 | ±20 / ±100 | ±0.003 / ±0.015 % | ±0.1 / ±2 | 150 / 166 |
| A5 | ±2 / ±8 | ±20 / ±100 | ±0.003 / ±0.015 % | ±0.1 / ±2 | 150 / 166 |
| B (all) | ±25 / ±150 | ±100 / ±500 | ±0.02 / ±0.1 % | ±0.2 / ±5 | 120 / 130 |

Sources: Vos and drift p.5 §6.5 (VSENSE = 0 mV; drift over −40 to 125 °C). Gain error and gain-error drift p.6 §6.5, condition (GND + 50 mV) < VOUT < (VS − 200 mV). CMRR p.5 §6.5, VIN± = −5 to 110 V, −40 to 125 °C.

Other DC specs: non-linearity ±0.001 % typ (p.6); PSRR for A1-A5 between ±0.06 and ±1 µV/V; B ±1 typ / ±10 max µV/V (VS 2.7-20 V, p.5).

### 1.4 Dynamic performance and output

| Parameter | Value | Conditions | Source |
|---|---|---|---|
| −3 dB bandwidth | **1.1 MHz, same for every gain** | "All Gains" | p.6 §6.5; p.16 §7.3.1.2 |
| Slew rate | 8 V/µs | "Rising" (falling not specified) | p.6 §6.5 |
| Settling time | 0.5 µs to 5 %, **1 µs to 1 %**, 1.5 µs to 0.5 % | VIN± = 48 V, VOUT step 0.5 V to 4.5 V | p.6 §6.5 |
| Swing to VS | VS − 0.07 V typ, **VS − 0.2 V** max | RL = 10 kΩ to GND, −40 to 125 °C | p.6 §6.5 |
| Swing to GND | 8 mV typ, **20 mV** max | RL = 10 kΩ, VSENSE = 0, VREF1 = VREF2 = 0 V, −40 to 125 °C | p.6 §6.5 |
| Max capacitive load | 1 nF (no sustained oscillation, no isolation resistor) | | p.6 §6.5 |
| Input-referred noise | 62 / 49 / 39 / 36 / 28 nV/√Hz for gain 10 / 20 / 50 / 100 / 200 | | p.7 §6.5 |

The 1 nF capacitive-load limit matters for the STM32 ADC input RC filter.

### 1.5 CMRR (AC) and PWM / dv/dt rejection

| Item | Value and conditions | Source |
|---|---|---|
| AC CMRR in the electrical table | **105 dB typ at f = 50 kHz** | p.5 §6.5 |
| AC CMRR, feature list | 104 dB at 100 kHz; 89 dB at 1 MHz | p.1 Features; curve in Fig. 6-8 "Common-Mode Rejection Ratio vs Frequency" p.9 |
| Mechanism | When the device senses a large common-mode ΔV/Δt, it **holds the output for 1 µs**. A further transient within the next **3 µs** is handled only by bandwidth and AC CMRR | p.16 §7.3.1.1 "Enhanced PWM Rejection Operation" (Fig. 7-1) |
| Validity limit | Enhanced rejection works up to a **125 kHz PWM frequency**, or when transient edges are **≥3 µs apart** | p.16 §7.3.1.1; p.1 Features ("Supports switching frequencies up to 125kHz") |
| Transient plot | Fig. 6-33 "Common-Mode Voltage Fast Transient Pulse", VCM = −5 V to 110 V, VSENSE = 0 V | p.13 |
| **dv/dt rating (V/ns) or recovery-time spec** | **UNVERIFIED / not specified.** No table entry gives an edge rate or a recovery time after a step of X V/ns. The edge rate in Fig. 6-33 is not stated in its text | p.5-7 §6.5 checked |

### 1.6 REF pins and bidirectional configuration

- Output equation (Eq. 1, p.17 §7.4.1): VOUT = G·(VIN+ − VIN−) + (VREF1 + VREF2)/2. The two REF pins behave identically.
- **Mid-supply (ratiometric):** REF1 to VS, REF2 to GND gives VOUT = VS/2 at zero current (p.19 §7.4.3.2, Fig. 7-6). Reference-divider accuracy is ±0.002 % typ / ±0.005 % max (A1, A2), ±0.01 % max (A3-A5), ±0.15 % max (B), over −40 to 125 °C (p.6 §6.5).
- Other options: both REF pins to an external reference (p.18 §7.4.3.1, "most accurate"); one REF pin to a reference and the other to GND, giving Vref/2 (p.19 §7.4.3.3).
- **Do not** drive the REF pins from a resistor divider and then use the output single-ended. Internal impedance shifts degrade the specs, so either buffer the divider with an op amp or measure differentially (p.20 §7.4.3.4).
- Reference input range is 0 to VS (p.5).

### 1.7 Packages and pinout

| Package | TI code | Size (L × W, including pins) | Max height | Source |
|---|---|---|---|---|
| SOT-23-THIN-8 | DDF | 2.9 × 2.8 mm (body 2.85-2.95 × 1.55-1.65 mm, 0.65 mm pitch) | 1.1 mm | p.1 Package Information; DDF0008A outline, PDF p.35 |
| VSSOP-8 | DGK | 3 × 4.9 mm | 1.1 mm | p.1; DGK0008A, PDF p.41 |
| SOIC-8 | D | 4.9 × 6 mm | 1.75 mm | p.1; D0008A, PDF p.38 |

Pinout is the same for DDF, D and DGK (p.2-3, Table 5-1, Fig. 5-1/5-2):

| Pin | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Name | IN− | GND | REF2 | NC (reserved, connect to ground) | OUT | VS | REF1 | IN+ |

### 1.8 INA241 stock (2026-12-06)

| Part | Digi-Key | TI store | LCSC (own stock) |
|---|---|---|---|
| INA241A2IDDFR (20 V/V) | Active, **0 in stock**, 1,713 expected 08-Mar-2027; $3.76 (qty 1) | Active, "Out of stock" | C5240853, **0** |
| INA241A3IDDFR (50 V/V) | Active, **0**, 3,000 expected 25-Jan-2027; $3.76 | not checked | **C6051860, 6,698**, $3.91 (qty 1) |
| INA241A1IDDFR / A4IDDFR / A5IDDFR | not checked individually | not checked | C19712054: 3,882 / C20345440: 907 / C7425524: 3,639 |
| INA241A2IDR | Active, 0 (79 expected 03-Feb-2027, 2,421 expected 04-Mar-2027) | not checked | C22427397, 0 |
| INA241A2IDGKR / A3IDGKR | Active, not stocked at Digi-Key, 26-week lead time | not checked | C36752877, 0 / C22433314, 1 |
| INA241B2IDDFR | Active, 0 (3,000 expected 05-May-2027) | not checked | not checked |

LCSC lists the INA241 DDF and D parts (the "LCSC part = JLCPCB assembly" proxy). Most rows carry an "SMT Extended" tag; what that tag means for JLCPCB assembly cost was not checked. Mouser timed out.

### 1.9 Comparison parts

| Part | Operating CM | Abs-max / survival CM | Enhanced PWM rejection | Other key data | Status | Meets ≥100 V? | Source |
|---|---|---|---|---|---|---|---|
| **TI INA240** | −4 V to 80 V | −6 V to 90 V | Yes | VS 2.7-5.5 V (abs max 6 V); BW 400 kHz; SR 2 V/µs; settling 9.6 µs to 0.5 %; CMRR 132 dB DC, 93 dB at 50 kHz; gains 20/50/100/200 | ACTIVE (product page; datasheet Rev. C, Dec 14, 2021) | **No** (80 V operating, 90 V abs max) | SBOS662C Rev. C (Jul 2016, rev. Dec 2021), p.4 §7.1/§7.3, p.5 §7.5 |
| **TI INA296A/B** | −5 V to 110 V | −20 V to 120 V | **No.** The datasheet and product page do not claim it; INA296 is the twin of INA241 without the PWM-rejection block (1.1 MHz, 8 V/µs, 166 dB DC CMRR) | Same offset, gain and CMRR table values as INA241 | ACTIVE (Rev. D, Dec 9, 2024) | CM yes; fails the PWM-rejection requirement | SBOSA04D Rev. D (Mar 2022, rev. Dec 2024), p.1, p.4 §6.1/§6.3, p.5 §6.5 |
| **TI INA750A/B** (newer; integrated 800 µΩ Kelvin EZShunt) | −4 V to 110 V | GND − 20 V to 120 V | Yes ("supports switching frequencies up to 125kHz") | ±25 A continuous over −40 to 125 °C (ROC); ±35 A continuous at 25 °C (Features); 40 mV/A, adjustable to 800 mV/A; amplifier BW 1 MHz; SR 1.8 V/µs; propagation delay 0.25 µs; total settling 5 µs to 1 % (0 to 20 A step); system gain error ±0.775 % max at ±25 A (A grade); VS 2.7-5.5 V; package resistance IS+ to IS− 0.96 mΩ typ; inductance 2.5 nH; VQFN-14 (REM) 4.0 × 5.0 mm | ACTIVE (product page; Rev. A, Nov 12, 2025); Digi-Key INA750AIREMR 3,999 in stock, $3.54 | Yes | SBOSAE5A Rev. A (Dec 2024, rev. Nov 2025), p.1, p.4 §5.1/§5.3, p.5-6 §5.5, p.14-15 §6.3.2-6.3.5, PDF p.34 addendum |
| **TI INA790A/B** (newer; integrated 400 µΩ shunt) | −4 V to 110 V | GND − 20 V to 120 V | Yes | ±50 A continuous (ROC), ±75 A at 25 °C (Features); 20 mV/A; BW 1 MHz; 114 dB AC CMRR at 50 kHz (Features); VQFN-15 (DEK) 6 × 6 mm | ACTIVE (Rev. B, Jul 14, 2025) | Yes | SBOSAA6B Rev. B (May 2024, rev. Jul 2025), p.1, p.4-6 |
| **ADI AD8418A** (non-TI) | **−2 V to +70 V** continuous operation | **−3 V to +80 V** continuous survival | Not claimed on the product page | VS 2.7-5.5 V; gain 20 V/V; DC CMRR 90 dB min; SOIC-8 / MSOP-8 / MSOP-10; 1ku from $1.49 | RECOMMENDED FOR NEW DESIGNS (analog.com product page, "Data Sheet (Rev. E)") | **No** | analog.com/en/products/ad8418a.html (read 2026-12-06). The PDF datasheet itself was not read (see §5) |
| ADI AD8410A (listed on the AD8418A page as an alternative) | −2 V to 70 V | not read | Yes ("with PWM Rejection") | 2.2 MHz, gain 20 V/V | RECOMMENDED FOR NEW DESIGNS | **No** | AD8418A product page, "Alternative Parts" |

Notes on the INA750:
- Its electrical table lists "Shunt short time overload: I = 55 A for 5 seconds, ±0.01 %" (p.5). That is a resistance-stability test, not a pulse rating.
- Whether 40 A for 2 s is allowed must be read from **Fig. 6-3 "Maximum Pulse Current vs Pulse Duration"** (p.15). That figure is a graph I did not digitize, so this check is **UNVERIFIED**.
- Integrating the shunt would save three Kelvin shunts on a 60 mm board, but its 1 MHz bandwidth comes with 5 µs total settling, compared with 1 µs for INA241.

### 1.10 Fit check for this design (my arithmetic from the cited specs, not datasheet values)

- With VS = 3.3 V and REF1 = VS, REF2 = GND, zero current sits at 1.65 V. The guaranteed linear region (gain-error condition, p.6) is GND + 50 mV to VS − 200 mV = 0.05 to 3.1 V, so the usable symmetric swing is about **±1.45 V**.
- **0.5 mΩ with A3 (50 V/V)** gives 25 mV/A: ±40 A maps to ±1.0 V, linear full scale about ±58 A, ADC step 0.806 mV = 32 mA/LSB.
- **1 mΩ with A2 (20 V/V)** gives 20 mV/A: ±40 A maps to ±0.8 V, full scale about ±72 A, 40 mA/LSB. A2 is currently unavailable everywhere I checked.
- **1 mΩ with A3** gives 50 mV/A, so 40 A would be 2.0 V and clip. Do not use this pairing.
- Offset contribution: A3 maximum Vos of ±10 µV on 0.5 mΩ is ±20 mA.
- 100 kHz PWM is below the 125 kHz limit. Any phase on-time or off-time under 3 µs (duty below 30 % or above 70 %) loses enhanced rejection. Each edge also freezes the output for 1 µs, so ADC sampling and OC detection must allow for it.

---

## 2. Hardware overcurrent comparator

Requirements: open-drain or open-collector output (wired-OR into an active-low BKIN), propagation delay under 500 ns at 3.3 V, dual or quad, small package.

| Part | Output | Propagation delay (typ unless noted) and test conditions | Supply range | Channels / packages | Status (TI/ADI product page) | Verdict | Source |
|---|---|---|---|---|---|---|---|
| **TI TLV9022 / TLV9024** | **Open-drain** | **tPD-HL 100 ns, tPD-LH 150 ns** at VS = 5 V, VCM = VS/2, CL = 15 pF, VID = ±100 mV, RP = 2.5 kΩ, mid-input to mid-output (§5.10 p.12 dual, §5.12 p.14 quad). **At 3.3 V (read from figure, approx.):** HL ≈ 96 ns at 25 °C, ≈ 112 ns at 125 °C (100 mV OD); ≈ 311 ns at 10 mV OD and ≈ 422 ns at 5 mV OD (25 °C). LH ≈ 118 ns at 25 °C, 100 mV OD. Figure conditions: RPULLUP 2.5 kΩ, CL 15 pF, VCM 0 V, 100 mV underdrive. **No max specified** | 1.65-5.5 V (§5.3 p.7); inputs −0.2 to 5.7 V from V−, fault-tolerant to 6 V (p.1) | Dual: SOIC-8, TSSOP-8, VSSOP-8, WSON-8 2×2, SOT-23-8 (DDF). Quad: SOIC-14, TSSOP-14, SOT-23-14 (4.2 × 2.0 mm), WQFN-16 3×3, X2QFN-14 2×2 (p.1) | **ACTIVE** (both; Rev. H, Nov 3, 2025) | **Meets the brief (typical values)** | SNOSDA3H Rev. H (Jun 2020, rev. Nov 2025); Fig. 5-19 / 5-20 p.18 |
| **TI TLV7022** | **Open-drain** (TLV7012 is push-pull) | tPHL **310 ns**, tPLH 260 ns at VS = 5 V, VCM = VS/2, CL = 15 pF, VOD = 100 mV, RP = 4.99 kΩ (§6.11 p.8). Internal hysteresis 7.2 mV typ (2 min, 15 max), §6.10 p.8. No max delay, no 3.3 V figure read | 1.6-6.5 V (p.1 Features) | Dual: VSSOP-8, SOT-23-8, WSON-8 2×2 (p.1) | **ACTIVE** (Rev. F, Mar 9, 2020) | Meets the brief at 5 V typ; 3.3 V delay **UNVERIFIED** | SLVSDM5F Rev. F (Sep 2017, rev. Mar 2020) |
| TI TLV1702 / TLV1704 | Open-collector | tpHL **460 ns**, tpLH 560 ns at VS 2.2-36 V, CL 15 pF, RPULLUP 5.1 kΩ, VCM = VS/2, 100 mV overdrive (§7.7 p.7). No max | 2.2-36 V (§7.6 p.7) | Dual: VSSOP-8, X2QFN-8 1.5×1.5. Quad: TSSOP-14 (p.1) | ACTIVE (Rev. D, Jun 9, 2015) | Marginal (typ only, at the limit) | SBOS589D Rev. D (Dec 2013, rev. Jun 2015) |
| TI TLV1822 / TLV1824 | Open-drain (TLV181x push-pull) | tPD-HL **450 ns** at 100 mV OD, **900 ns** at 10 mV OD; VS = 12 V, CL = 50 pF (§5.8 p.9) | 2.4-40 V (§5.3 p.6) | Dual: SOIC-8, TSSOP-8, VSSOP-8, WSON-8 2×2, SOT-23-8. Quad: SOIC/TSSOP/SOT-23-14, WQFN-16 (p.1) | ACTIVE (TLV1822; Rev. E, Jul 9, 2025) | Fails / marginal | SNOSDC8E Rev. E (Sep 2022, rev. Jul 2025) |
| TI LM393B (dual) / LM339B (quad) | Open-collector | tresponse H-L **300 ns** (TTL input, Vref 1.4 V); **1000 ns** (5 mV overdrive, 100 mV step); VS = 5 V, pull-up 5 V, CL 15 pF, RL 5.1 kΩ (LM393B §5.7 p.7; LM339B §6.13 p.12) | 2-36 V (B versions, ROC). **Input CM only up to (V+) − 1.5 V at 25 °C, (V+) − 2.0 V over temperature** (LM393B §5.5 p.6) | LM393B: SOIC-8, VSSOP-8, TSSOP-8, SOT-23-8, WSON-8 2×2. LM339B: SOIC-14, TSSOP-14 | ACTIVE (LM393B Rev. AH, Apr 30, 2025; LM339B Rev. Z, May 31, 2025) | **Fails** (speed, and CM limit at 3.3 V); LM393B is rated only −40 to 85 °C | SLCS005AH; SLCS006Z |
| TI TLV7042 / TLV7044 | Open-drain (TLV703x push-pull) | tPHL = tPLH = **3 µs** at VS 5 V, CL 15 pF, VOD 100 mV, RP 4.99 kΩ (§5.10 p.9 dual) | 1.6-6.5 V (p.1) | many | TLV7032 ACTIVE (Rev. J, Nov 21, 2024). TLV7042 status not checked separately | **Fails** (3 µs) | SLVSE13J Rev. J (Sep 2017, rev. Nov 2024) |
| TI TLV7032 | **Push-pull** | 3 µs | 1.6-6.5 V | | ACTIVE | **Fails** (push-pull and slow) | same |
| TI TLV3202 | **Push-pull** | tPD 40-47 ns typ, 50 ns max (25 °C), 55 ns max over temperature (20 / 100 mV OD, CL 15 pF; VCC 5 V §6.6 p.5, VCC 2.7 V §6.8 p.6) | 2.7-5.5 V (p.1) | SOIC-8, VSSOP-8 | ACTIVE (Rev. C, May 30, 2024); the page names TLV3212 as a newer drop-in | **Fails** (cannot be wired-OR) | SBOS561C Rev. C (Mar 2012, rev. May 2024) |
| TI LMV762 | **Push-pull** | tPD 120 ns at 50 mV OD, 205 ns at 10 mV, 270 ns at 5 mV (RL 5.1 kΩ, CL 50 pF; table §6.8, heading extracted as "2-V") | 2.7-5.25 V (§6.4 p.5) | SOIC-8, VSSOP-8 | ACTIVE (Rev. I, Oct 28, 2015) | **Fails** (push-pull) | SNOS998I Rev. I (Feb 2002, rev. Oct 2015), p.7 |
| ADI ADCMP392 (dual) / ADCMP393 (quad) | Open-drain | tPROP_F **4.5 µs**, tPROP_R 4.7 µs at VCM 1 V, VCC 2.3 V, VOD 10 mV, RPULLUP 10 kΩ, CL 50 pF (Table 1 p.3) | 2.3-5.5 V | ADCMP392: SOIC-8 (product page) | RECOMMENDED FOR NEW DESIGNS (product page; datasheet Rev. D, revision history "4/16") | **Fails** | ADCMP391/ADCMP392/ADCMP393 Data Sheet Rev. D (Apr 2016), p.3 Table 1, p.5 pin functions |

### Stock for the recommended comparators (2026-12-06)

| Part | Digi-Key (status, stock, qty-1 price) | LCSC (own stock) |
|---|---|---|
| TLV9024RTER (WQFN-16 3×3) | Active, 30,111, $2.10 | C3658714, 755 |
| TLV9024DYYR (SOT-23-THIN-14) | Active, 1,678, $2.13 | C20345935, 4 |
| TLV9024PWR (TSSOP-14) | Active, 1,488, $1.96 | C3659030, 1 |
| TLV9022DDFR (SOT-23-8) | Active, 718, $2.13 | C5213976, 4 |
| TLV9022DSGR (WSON-8 2×2) | Active, 197, $2.00 | C3658544, 1 |
| TLV7022DDFR (SOT-23-8) | not retrieved (search page gave no listing) | C2862588, 3,576 |

### Recommendation

1. **TLV9024** (one quad covers three phases plus one spare channel, for example DC-bus overvoltage) in SOT-23-14 or WQFN-16. **TLV9022** is the dual version.
   - Fastest open-drain option found, at about 100 ns typical.
   - 1.65-5.5 V supply; fault-tolerant inputs to 6 V.
   - Active, with Digi-Key stock.
2. **TLV7022**: dual open-drain, 310 ns typical at 5 V.
   - Internal hysteresis of 7.2 mV typical helps against PWM noise.
   - 3,576 in stock at LCSC.
   - Its 3.3 V delay is not verified.

For either choice:
- Neither part has a guaranteed maximum delay.
- For an active-low BKIN, the fault-assertion edge is the open-drain pull-down (high-to-low), which is fast. The release edge is RC-limited by the pull-up.
- As noted in §1.10, the INA241's 1 µs PWM hold and about 1 µs settling dominate total detection latency.

---

## 3. Phase shunts (0.5-1 mΩ, ≥3 W)

### 3.1 Candidates that meet the 3 W minimum

| Part | R | Tol. | TCR | Power rating (condition) | Size L × W (H) | Terminals | Inductance | Rth | Status / stock (2026-12-06) | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| **Vishay WSK1216L5000FEA** | 0.5 mΩ | ±1 % | Component (including terminal, 25 to 170 °C) **±150 ppm/°C**; element <20 ppm/°C | **5.0 W**, P70 **terminal-temperature** rating | **3.81 ± 0.3 × 3.1 (−0.35) mm** (H 1.9 −0.35 mm) | **4-terminal** | <1.5 nH | 8.5 °C/W | Vishay page: no lifecycle shown. Digi-Key **Active, 2,000**, $1.07. LCSC **C2983559, 12,143** | Doc. 30189, Rev. 20-Nov-2026: p.1 Standard Electrical Specifications (note 1, terminal-temperature rating); p.2 Technical Specifications, Dimensions, Thermal Resistance |
| Vishay WSK1216L7500FEA | 0.75 mΩ | ±1 % | ±75 ppm/°C (component) | 4.0 W (P70, terminal) | same | 4-terminal | <1.5 nH | 11.0 °C/W | stock not checked | same |
| **Vishay WSK12161L000FEA** | 1.0 mΩ | ±1 % | **±50 ppm/°C** (component) | **3.0 W** (P70, terminal) | same | 4-terminal | <1.5 nH | 13.5 °C/W | Digi-Key **Active, 10,973**, $1.02, 39-week factory lead time. LCSC **C844476, 1,504** | same |
| **Isabellenhütte BVT-M-R0005-1.0** | 0.5 mΩ (Manganin) | ±1 % (-1.0 suffix) | **70 ± 50 ppm/K** (20-60 °C) | **P70 °C 10 W, P100 °C 6 W** ("recommended max. power, limited by thermal conditions of the assembly"; derating curves plotted against **terminal** temperature, p.4) | **6.35 ± 0.15 × 3.05 ± 0.2 mm** (2512). Table lists H 0.35 ± 0.05 mm and D1/D2 0.85/0.84 mm; **total height UNVERIFIED** (drawing not read) | 2 terminals; pads l 7 × w 3.4 mm, gap a 1.8 mm. Kelvin sensing must be done in the copper | <2 nH | Rthi 7 K/W | Digi-Key **Active, 9,831**, $2.53. LCSC **C6869656, 98** | BVT data sheet, Issue 06-November-2025: p.1 Technical data, p.2 dimensions and pads, p.3 Electrical specification, p.4 derating |
| Isabellenhütte BVT-M-R001-1.0 | 1.0 mΩ | ±1 % | 50 ± 50 ppm/K | P70 7 W / P100 5 W | 6.35 × 3.05 mm | 2 terminals | <2 nH | 14 K/W | stock not checked | same, p.3 |
| **Bourns CSS2H-2512R-1L00F** | 1.0 mΩ | ±1 % | **±75 ppm/°C including copper terminals**; alloy ±50 ppm/°C (20-60 °C) | **5 W @ 70 °C terminal temperature** | **6.35 ± 0.15 × 3.05 ± 0.20 mm**, H max 0.78 mm | 2 terminals ("2H"); recommended pad layout adds **sense terminals** (Kelvin at the pad) | <2 nH (R-type) | not given | Digi-Key **Active, 37,349**, $1.38 cut tape. LCSC **C4175647, 2,231** | CSS2H-2512 datasheet **REV. 01/26**, p.1 Electrical Characteristics, p.2 Product Dimensions / Recommended Pad Layout |
| Bourns CSS2H-2512R-L500F | 0.5 mΩ | ±1 % | ±100 ppm/°C (including terminals) | 6 W @ 70 °C terminal | 6.35 × 3.05 mm, H max 1.21 mm | as above | <2 nH | not given | Digi-Key $1.82 (stock not shown). LCSC C2073667, **0** | same |
| Bourns CSS4J-4026R-L500F / -1L00F | 0.5 / 1.0 mΩ | ±1 %, ±5 % | ±100 / ±75 ppm/°C | 10 W / 8 W @ 70 °C terminal | **10.06 ± 0.25 × 6.60 mm**, H max 3.04 / 2.70 mm | **4-terminal** ("4J", sense terminals) | <3 nH | not given | not checked (too large for a 60 mm board) | CSS4J-4026 datasheet REV. 01/26, p.1-2 |
| Isabellenhütte BVS-M-R0005 / R001 (3920) | 0.5 / 1.0 mΩ | 1 / 5 % | 20 ± 50 / 0 ± 50 ppm/K | P70 9 W, P>100 °C 5 W / P70 7 W, P>100 °C 4 W | 10 × 5.2 mm | 2 pads (pad w 6.2 mm, gap 5.6 mm) | <3 nH | 8 / 15 K/W | not checked (too large) | BVS data sheet, Issue 24-January-2025, p.1-3 |

### 3.2 Checked and excluded

| Part | Reason | Source |
|---|---|---|
| Vishay WSK2512 (4-terminal) | **1.0 W** only (P70); TCR ±350 ppm/°C for 0.5-0.99 mΩ | Doc. 30108, Rev. 11-Dec-2023, p.1-2 |
| Isabellenhütte VMS (2512) | Range 5 mΩ-1 Ω (3 W @ 95 °C, 4 W @ 70 °C): no sub-mΩ values | VMS, Issue 28-March-2024, p.1-2 |
| Isabellenhütte VMP (2010) | Range 5 mΩ-1 Ω (2 W @ 110 °C, 3 W @ 70 °C) | VMP, Issue 28-February-2024, p.1-2 |
| KOA TLR3A | 1 W; 1-4 mΩ; **"NOT RECOMMENDED FOR NEW DESIGN. Alternative: TLR3AW"** | KOA Speer TLR-3A sheet dated 2/08/22, p.1-2 (catalog pages 123-124) |
| KOA TLRH (3AP/3AW) | Minimum 6 mΩ (3AP: 5 W at 6-39 mΩ) | KOA Speer TLRH sheet dated 11/14/25 |
| KOA TLR3AP / TLR3AW at 0.5 mΩ | **UNVERIFIED.** No official KOA datasheet for these at 0.5 mΩ was found on koaspeer.com (`/pdfs/TLR.pdf` returns 404; TLR3A.pdf, TLRH.pdf and TLRZ.pdf were checked). Distributor listings disagree (3 W vs 5 W) | |
| Vishay WSLP (2512 etc.) | **UNVERIFIED.** vishay.com/doc?30182 returned 404; the official datasheet was not retrieved | |
| Susumu KRL (incl. KRL7638T4 4-terminal), Ohmite FC4L | **UNVERIFIED.** Official datasheets not retrieved (ohmite.com returned HTTP 418 to the fetch) | |

### 3.3 Recommendation

1. **Vishay WSK1216** (0.5 mΩ: WSK1216L5000FEA, or 1 mΩ: WSK12161L000FEA).
   - True 4-terminal (Kelvin) part, and the smallest footprint found: 3.81 × 3.1 mm.
   - Meets the ≥3 W rule: 5 W at 0.5 mΩ, exactly 3 W at 1 mΩ.
   - Inductance <1.5 nH.
   - Good stock at both Digi-Key and LCSC.
   - Trade-off: component TCR is ±150 ppm/°C at 0.5 mΩ, against ±50 ppm/°C at 1 mΩ.
2. **Isabellenhütte BVT-M-R0005-1.0** (2512, 0.5 mΩ, 10 W at 70 °C terminal temperature, TCR 70 ± 50 ppm/K, <2 nH).
   - Large power margin in a 2512 body.
   - 2 terminals, so Kelvin sensing has to be laid out in the copper.
   - Active, 9,831 at Digi-Key; only 98 at LCSC.
   - JLC-friendly backup: **Bourns CSS2H-2512R-1L00F** (1 mΩ, 5 W, sense-terminal pad layout, 2,231 at LCSC, 37,349 at Digi-Key).

Dissipation (my arithmetic, I²R):
- 20 A RMS: 0.2 W at 0.5 mΩ, 0.4 W at 1 mΩ.
- 40 A for 2 s: 0.8 W at 0.5 mΩ, 1.6 W at 1 mΩ.
- All are well inside the ratings above.
- WSK1216 1 mΩ at 0.4 W with Rth 13.5 °C/W gives about +5.4 °C element-to-terminal rise.

Pair 0.5 mΩ with INA241A3, or 1 mΩ with INA241A2 (§1.10).

---

## 4. Bus-divider resistors: thick-film voltage ratings

| Size | Vishay D/CRCW e3: Umax AC RMS / DC | Vishay insulation (1 min) | Vishay P70 (standard / extended mode) | Yageo RC_L: max working / max overload / dielectric withstanding | Yageo power |
|---|---|---|---|---|---|
| **0603** | **75 V** (standard and extended) | 100 V | 0.10 W / 0.125 W | **75 V** / 150 V / 150 V | 1/10 W or 1/5 W |
| **0805** | **150 V** | 200 V | 0.125 W / 0.25 W | **150 V** / 300 V / 300 V | 1/8 W or 1/4 W |
| **1206** | **200 V** | 300 V | 0.25 W | **200 V** / 400 V / 500 V | 1/4 W or 1/2 W |

Sources:
- Vishay **Document 20035 "D/CRCW e3 Standard Thick Film Chip Resistors", Revision 14-Apr-2026**: p.1 Technical Specifications table; p.2 "Maximum Resistance Change at Rated Dissipation and Operating Voltage" (standard vs extended).
- Yageo **"Chip Resistor Surface Mount RC_L Series 0075 to 2512" Product specification, V.14, Nov. 14, 2025**: Table 2 Electrical Characteristics, p.5 (RC0603, RC0805) and p.6 (RC1206). The usable voltage is "V = √(P×R) or max. working voltage whichever is less" (p.7).

For a 60 V bus:
- The top resistor of a divider down to about 3 V sees about 57-60 V. A single 0603 is inside its 75 V rating but **below the project's 100 V rule**.
- Use **0805 (150 V) or 1206 (200 V)** for the top leg, or two 0603 in series so each sees about 30 V.
- For a 100 kΩ 0603 at 0.1 W, √(P·R) = 100 V, so the 75 V working-voltage limit is the binding one.

---

## 5. UNVERIFIED items

| Item | Reason |
|---|---|
| INA241 behaviour at 20-50 V/ns (any dv/dt rating, or recovery time after an X V/ns step) | Not specified anywhere in SBOSA30D Rev. D. Only the 1 µs hold, the 3 µs edge spacing and the 125 kHz limit are given (p.16) |
| AD8418A datasheet-level specs (PDF Rev. E) | analog.com resets automated connections. Common-mode values come from the official **product page**, not from the PDF |
| TLV7022 delay at 3.3 V; TLV9022 maximum (guaranteed) delay | The datasheets give typical values only. TLV7022 3.3 V curves were not read |
| TLV7022 Digi-Key stock; TLV7042 product-page status | Digi-Key search returned no listing; the TLV7042 page was not fetched separately |
| INA750 suitability for 40 A / 2 s | Needs Fig. 6-3 (graph, p.15), which was not digitized |
| BVT / BVS total component height | Dimension-table column meanings (H vs D1/D2) are not resolvable from text alone |
| Manufacturer lifecycle status for the shunts | The Vishay product page shows no lifecycle field; Bourns and Isabellenhütte pages were not checked for one. Digi-Key status was used where shown |
| KOA TLR3AP/TLR3AW, Vishay WSLP, Susumu KRL, Ohmite FC4L | Official datasheets not retrieved (404 / 418 / not located) |
| Mouser stock for all parts | mouser.com timed out on every request |

---

## 6. Datasheets read

| Document | Revision / date | Source |
|---|---|---|
| TI INA241A/B, SBOSA30D | Rev. D, Dec 2024 | <https://www.ti.com/lit/ds/symlink/ina241a.pdf> |
| TI INA240, SBOS662C | Rev. C, Dec 2021 | <https://www.ti.com/lit/ds/symlink/ina240.pdf> |
| TI INA296A/B, SBOSA04D | Rev. D, Dec 2024 | <https://www.ti.com/lit/ds/symlink/ina296a.pdf> |
| TI INA790A/B, SBOSAA6B | Rev. B, Jul 2025 | <https://www.ti.com/lit/ds/symlink/ina790b.pdf> |
| TI INA750A/B, SBOSAE5A | Rev. A, Nov 2025 | <https://www.ti.com/lit/ds/symlink/ina750b.pdf> |
| TI TLV170x, SBOS589D | Rev. D, Jun 2015 | <https://www.ti.com/lit/ds/symlink/tlv1702.pdf> |
| TI TLV320x, SBOS561C | Rev. C, May 2024 | <https://www.ti.com/lit/ds/symlink/tlv3202.pdf> |
| TI TLV703x/704x, SLVSE13J | Rev. J, Nov 2024 | <https://www.ti.com/lit/ds/symlink/tlv7032.pdf> |
| TI LM393B family, SLCS005AH | Rev. AH, Apr 2025 | <https://www.ti.com/lit/ds/symlink/lm393b.pdf> |
| TI LMV76x, SNOS998I | Rev. I, Oct 2015 | <https://www.ti.com/lit/ds/symlink/lmv762.pdf> |
| TI TLV902x/903x, SNOSDA3H | Rev. H, Nov 2025 | <https://www.ti.com/lit/ds/symlink/tlv9022.pdf> |
| TI TLV701x/702x, SLVSDM5F | Rev. F, Mar 2020 | <https://www.ti.com/lit/ds/symlink/tlv7022.pdf> |
| TI TLV181x/182x, SNOSDC8E | Rev. E, Jul 2025 | <https://www.ti.com/lit/ds/symlink/tlv1822.pdf> |
| TI LM339B family, SLCS006Z | Rev. Z, May 2025 | <https://www.ti.com/lit/ds/symlink/lm339b.pdf> |
| Vishay WSK2512, doc 30108 | 11-Dec-2023 | <https://www.vishay.com/docs/30108/wsk2512.pdf> |
| Vishay WSK1216, doc 30189 | 20-Nov-2026 | <https://www.vishay.com/doc?30189> |
| Vishay D/CRCW e3, doc 20035 | 14-Apr-2026 | <https://www.vishay.com/docs/20035/dcrcwe3.pdf> |
| Bourns CSS4J-4026 | REV. 01/26 | <https://www.bourns.com/docs/Product-Datasheets/CSS4J-4026.pdf> |
| Isabellenhütte BVS | Issue 24-Jan-2025 | <https://www.isabellenhuette.com/hubfs/Files/Data-sheets/BVS.pdf> |
| Isabellenhütte VMS | Issue 28-Mar-2024 | <https://www.isabellenhuette.com/hubfs/Files/Data-sheets/VMS.pdf> |
| Isabellenhütte BVT | Issue 06-Nov-2025 | <https://www.isabellenhuette.com/hubfs/Files/Data-sheets/BVT.pdf> |
| Isabellenhütte VMP | Issue 28-Feb-2024 | <https://www.isabellenhuette.com/hubfs/Files/Data-sheets/VMP.pdf> |
| KOA TLR-3A | 2/08/22 | <https://www.koaspeer.com/pdfs/TLR3A.pdf> |
| KOA TLRH | 11/14/25 | <https://www.koaspeer.com/pdfs/TLRH.pdf> |
| KOA TLRZ | 10/31/25 | <https://www.koaspeer.com/pdfs/TLRZ.pdf> |
| Yageo RC_L | V.14, Nov 14 2025 | <https://www.yageogroup.com/content/datasheet/asset/file/PYU-RC_GROUP_51_ROHS_L> |

Read in the browser only, with no local file:
- **Bourns CSS2H-2512**, REV. 01/26: bourns.com/docs/product-datasheets/css2h-2512.pdf
- **ADI ADCMP391/392/393**, Rev. D: analog.com/media/en/technical-documentation/data-sheets/ADCMP391_392_393.pdf
- **ADI AD8418A** product page: analog.com/en/products/ad8418a.html
