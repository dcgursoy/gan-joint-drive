# P5: Power rails and bus protection, verified pin tables and design values (Rev A, 48 V / 60 V GaN joint drive)

Checked **2026-12-06**. The rules for this note:
- Every number comes from the manufacturer's document cited next to it, read as text with `pdftotext -layout`, or from a page rendered to PNG and viewed.
- **(calc)** marks my own arithmetic. The inputs are shown, and the full output is in `p5pp/calc_output.txt` (script `p5pp/scripts/calc.py`).
- **UNVERIFIED** marks anything I could not confirm, with the reason.
- **"plot reading"** marks a value read off a datasheet graph with a pixel calibration. Those values are approximate.

Pin tables are in `LM5163_pins.csv`, `TPS62821_pins.csv`, `TPS48000_pins.csv` and `ISC022N10NM6_pins.csv`, all in this folder.

## 0. Documents used (latest revision on 2026-12-06)

TI symlink URLs serve TI's current revision, so the TI files below are the latest. PDFs fetched with WebFetch are in `C:\Users\dcgur\.claude\projects\C--Users-dcgur-OneDrive-Desktop-Portfolio-Projects\0c64e805-033b-45ae-9ca8-7cba1948e7c3\tool-results\`. Sub-agent PDFs are under `p5pp\agentL\pdf\` and `p5pp\agentD\ds\` in this folder.

| Key | Document | Local file |
|---|---|---|
| [5163] | TI LM5163, **SNVSBB3A**, Oct 2019, rev. Apr 2024 | `webfetch-1796596022289-9aj0xy.pdf` |
| [5164] | TI LM5164, **SNVSAU4D**, Sep 2018, rev. Feb 2026 | `webfetch-1796596022635-dzgpae.pdf` |
| [6282] | TI TPS62821/2/3, **SLVSDV6C**, Nov 2017, rev. Nov 2019 | `webfetch-1796596023507-64wpyx.pdf` |
| [4800] | TI TPS4800-Q1 (TPS48000-Q1), **SLUSEZ1B**, Dec 2023, rev. Mar 2026 | `webfetch-1796596024125-7aw21k.pdf` |
| [ISC] | Infineon ISC022N10NM6 Final Data Sheet **Rev. 2.1, 2023-02-14** (same file from infineon.com today) | `webfetch-1796597966832-mgjr1v.pdf` |
| [SMDJ] | Littelfuse SMDJ series datasheet, **"Revised: JC.10/29/20"**. littelfuse.com returned HTTP 403 to WebFetch, so this is the copy LCSC serves for C2649874. Cross-checked against Littelfuse's own SMDJ60CA product page (read in the browser, status **Active**) | `webfetch-1796598257022-4odxe6.pdf` |
| [WE-HCC] | Würth 7443330047 (WE-HCC 1090), rev 006.001, 2025-10-05 | `p5pp\agentL\pdf\we_7443330047.pdf` |
| [XAL1060] | Coilcraft XAL1060, Doc 812-1/-2/-3, revised 02/25/26 | `p5pp\agentL\pdf\xal1060.pdf` |
| [DFE] | Murata DFE201610E reference spec, J(E)TE243A-0001E-01 | `p5pp\agentL\pdf\murata_dfe201610e.pdf` |
| [TDK-SPM] | TDK Product Center pages for SPM7054VC-470M-D and SPM6545VC-470M-D, read 2026-12-06. **The TDK catalog PDF returned 403, so the PDF revision is UNVERIFIED** | `p5pp\agentL\txt\tdk_spm_productpages_2026-12-06.txt` |
| [PDS] | Diodes Inc PDS5100, DS30483 Rev. 13-2, Oct 2015 (the file diodes.com serves today) | `p5pp\agentD\ds\PDS5100.pdf` |
| [WL] | Würth WL-SMCW 0603 150060xS75000, rev 002.009, 2019-02-26 | `p5pp\agentD\ds\1500600*.pdf` |
| [BLM] | Murata BLM18 reference spec JENF243A_0003AN-01 (file dated 2025-07-07) | `p5pp\agentD\ds\ENFA0003.pdf` |

---

## 1. LM5163 (DDA, SO PowerPAD-8): 48 V → 5.0 V, 0.5 A

### 1.1 Pins
These are in `LM5163_pins.csv` [5163 p3 Table 4-1]:

| Pin | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | EP |
|---|---|---|---|---|---|---|---|---|---|
| Name | GND | VIN | EN/UVLO | RON | FB | PGOOD | BST | SW | No internal connection; solder to GND |

The LM5164 pin table is identical [5164 p3 Table 4-1].

### 1.2 Limits used
[5163 p4 §5.1/§5.3, p5–6 §5.5]:
- VIN: 6–100 V. ILOAD: 0.5 A nominal, 0.6 A max.
- FSW: up to 1000 kHz. tON: 50–10 000 ns. CBST: 1.5–2.5 nF (2.2 nF nominal).
- VREF: 1.181 / 1.2 / 1.218 V.
- Peak current limit IPEAK1/2: 0.63 / 0.75 / **0.87 A**. Valley current limit: 0.5 / 0.6 / 0.72 A.
- EN thresholds: rising 1.45 / 1.5 / 1.55 V, falling 1.35 / 1.4 / 1.44 V.
- Feedback ripple: at least 20 mV is recommended [p10 §6.3.1].

### 1.3 Design procedure (§7.2.2) with values

**Switching frequency and RON.** Eq 12 [p12] / Eq 15 [p17]: RRON(kΩ) = VOUT·2500/FSW(kHz).
- For 500 kHz: 5 × 2500 / 500 = 25.0 kΩ → **RRON = 24.9 kΩ 1 %**, giving FSW = 5 × 2500 / 24.9 = **502 kHz** (calc).
- On-time, Eq 11 (tON = RRON/(VIN·2.5) µs) (calc):

  | VIN | tON | D | tOFF |
  |---|---|---|---|
  | 12 V | 830 ns | 0.417 | 1162 ns |
  | 48 V | 207.5 ns | 0.104 | 1784 ns |
  | 60 V | 166 ns | 0.083 | 1826 ns |

- **The minimum on-time is met:** 166 ns ≥ 50 ns, 3.3× margin [p12].
- **No foldback:** Eq 17 gives VIN(max) = 5 / (50 ns × 502 kHz) = 199 V, far above 60 V.
- When tON < 300 ns the minimum off-time is forced to 250 ns [p13 §6.3.7]. At 60 V, tOFF is 1826 ns, which is ≫ 250 ns.
- Why 500 kHz is a choice, not a datasheet value: it keeps L moderate. TI's 12 V example uses 300 kHz [p16 Fig 7-1].

**Inductor.** Eq 20 [p18] with ΔIL = 30–50 % of 0.5 A at 48 V gives 59.5 µH (30 %) to 35.7 µH (50 %) (calc). **L = 47 µH.**
- Eq 18 ripple, nominal L: ΔIL = 124 / 190 / 194 mA at 12 / 48 / 60 V (38 % at 48 V).
- With L −20 % (37.6 µH): 243 mA at 60 V.
- Eq 19 peak current: 0.5 + 0.243/2 = **0.621 A** worst case (calc).
- Isat requirement: the inductor must saturate well above the peak current limit [p18]. That means **≥ 0.87 A for the LM5163, ≥ 1.75 A if an LM5164 is fitted** (§1.4).
- **Pick: TDK SPM7054VC-470M-D** [TDK-SPM product page]:
  - 47 µH ±20 %, shielded (metal core), AEC-Q200
  - Isat 5.2 A typ (30 % drop); Irms 2.6 A typ (40 °C rise)
  - DCR 162 mΩ typ / 186 mΩ max
  - 7.50 × 7.00 × 5.40 mm max; **rated voltage 80 V**
  - **Digi-Key 12,579 in stock** (2026-12-06)
- **Compact alternative: TDK SPM6545VC-470M-D**:
  - 47 µH ±20 %; Isat 4.2 A typ (30 %); Irms 2.2 A typ (40 °C)
  - DCR 208 / 239.2 mΩ; 7.0 × 6.5 × 4.5 mm max; rated **70 V**; −55 to +155 °C
  - Digi-Key 445-SPM6545VC-470M-DTR-ND, **2,140 in stock**
- I prefer the 80 V part: the inductor sees VIN − VOUT during the on-time, and the DC link can reach the TPS48000 OV trip (up to 71.8 V, §3.4) before the switch opens. 80 V − 66.8 V leaves margin; 70 V leaves little.
- **UNVERIFIED:** the TDK catalog PDF (and its revision) could not be read (HTTP 403). The numbers come from TDK's official product page.
- Rejected parts:
  - Coilcraft XAL7050-473MEC (Isat 3.5 A, 60 V [Coilcraft Doc 1492-1, rev 03/05/26]): no stock found at Digi-Key or LCSC.
  - Bourns SRP7050TA/AA-470M: rated 50 V, below 60 V.

**Output capacitor.** Eq 21 [p18]: COUT ≥ ΔIL / (8·FSW·VOUT(ripple)), using 0.5 % × 5 V = 25 mV and the worst ΔIL of 243 mA. That gives **2.42 µF** (calc).
- **COUT = 22 µF, 16 V, X7R, 1210**, the same value as TI's example [p17 Table 7-1, there 25 V].
- The effective capacitance at 5 V DC bias for a specific part is UNVERIFIED, but 22 µF nominal is 9× the 2.42 µF minimum.

**Input capacitor.** Eq 23 [p19]: CIN ≥ IOUT·D(1−D) / (FSW·(ΔVIN − IOUT·RESR)), with ΔVIN = 0.5 V and RESR ≈ 0 (ceramic; an assumption) (calc):
- 0.484 µF worst case for 0.5 A (at 12 V, D = 0.417)
- 0.968 µF for an LM5164 at 1 A
- TI recommends ≥ 2.2 µF X7R/X7S, close to the VIN/GND pins [p19].
- **CIN = 2 × 2.2 µF, 100 V, X7R, 1210 (TDK CGA6N3X7R2A225K230AB, the part in TI's Table 7-1 [p17]).**
- TI asks for a voltage rating of "twice the maximum input voltage" (120 V) [p19]. TI's own 100 V-input example uses 100 V parts, and 100 V meets the project rule. The DC-bias derating at 60 V is UNVERIFIED; even at 50 %, 2.2 µF effective is 2.3× the 0.968 µF need.
- The LM5163 sits on the DC link next to the 22 µF hybrid capacitor. That covers the bulk-capacitance / damping advice [p24 §7.3]. **Place CIN within the VIN–GND loop.**

**BST capacitor.** **2.2 nF, 50 V, X7R** is required [p3 Table 4-1; p12 §6.3.2]: Murata GCM155R71H222KA37D (0402) [p17 Table 7-1].

**FB divider.** Eq 10 [p12]: RFB2 = 1.2/(VOUT − 1.2)·RFB1. RFB1 should be 100 kΩ–1 MΩ [p12].
- **RFB1 = 453 kΩ**, so RFB2 = 143.05 kΩ → **RFB2 = 143 kΩ** (1 %).
- VOUT = 1.2 × (1 + 453/143) = **5.001 V**. Over the VREF range it is 4.922–5.076 V (calc), before resistor tolerance.

**Ripple injection: Type 3** (RA–CA from SW to VOUT, CB to FB) [p11 Table 6-1; p19 §7.2.2.6]. I chose it because it does not rely on output ripple or ESR.
- **CA.** Eq 7/24: CA ≥ 10 / (FSW·(RFB1‖RFB2)) = 10 / (502 kHz × 108.69 kΩ) = **183 pF** → **CA = 1 nF**, 50 V, X7R or C0G.
- **RA.** Eq 8: RA·CA ≤ (VIN-nom − VOUT)·tON@VIN-nom / 20 mV = 43 V × 207.5 ns / 20 mV = **446 µs**.
  - The 12 mV minimum at the lowest VIN [p19] needs ≤ 484 µs at 12 V. The 446 µs limit therefore governs.
  - **RA = 383 kΩ** → RA·CA = 383 µs.
  - FB ripple (calc): **15.2 mV at 12 V, 23.3 mV at 48 V, 23.8 mV at 60 V**. That meets ≥ 20 mV nominal and ≥ 12 mV at minimum VIN.
- **Expected DC offset** ("about half the ripple amplitude" [p19]): 23.3/2 × (1 + 453/143) ≈ **+49 mV**, so VOUT ≈ 5.05 V typ (calc). That is acceptable for the TPS62821 input (≤ 5.5 V).
- **CB.** Eq 9/26: CB ≥ tTR-settling / (3·RFB1) = 75 µs / (3 × 453 kΩ) = **55.2 pF** → **CB = 56 pF C0G/NP0** [p20 says use C0G or NP0].
- **RA voltage:** RA sees VIN − VOUT (55 V normally, about 92 V at the TVS clamp). Use a resistor with a working voltage of at least 100 V. Check the chosen series' datasheet; an 0805 or larger body is typical.

**EN/UVLO** (optional; Eq 13/14 [p14]), with RUV1 = 1 MΩ (TI's suggestion).
- RUV2 = 1 MΩ / (10.5/1.5 − 1) = 166.7 kΩ → **165 kΩ**.
- VIN(on) = 1.5 × (1 + 1000/165) = **10.59 V** (10.24–10.94 V over the EN tolerance).
- VIN(off) = **9.88 V** (9.53–10.17 V).
- The EN pin sees 8.5 V at 60 V (calc), within the 100 V rating.
- This guarantees start-up at 12 V. Alternatively, tie EN/UVLO to VIN (allowed, [p14]).

**PGOOD.** Pull it up with **100 kΩ to +5V** (10–100 kΩ, ≤ 14 V [p3, p14]). It drives the TPS62821 EN (§2.4).

### 1.4 Does the same BOM work with an LM5164? Yes, if the inductor meets Isat ≥ 1.75 A.

| Item | LM5163 [5163] | LM5164 [5164] | Effect |
|---|---|---|---|
| Pinout | p3 Table 4-1 | p3 Table 4-1, identical | Same footprint |
| VIN, abs max | 6–100 V, 100 V | 6–100 V, 100 V [p4] | Same |
| RON law, tON law | Eq 11/12 [p12] | Eq 11/12, identical [p12] | Same FSW = 502 kHz |
| VREF, FB divider | 1.181/1.2/1.218 V; Eq 10 | Same [p5; p12 Eq 10] | Same VOUT |
| Ripple Types 1–3 | Table 6-1 Eq 2–9 [p11] | Table 6-1 Eq 2–9, identical [p11] | Same RA/CA/CB |
| CBST | 2.2 nF (1.5–2.5 nF) | 2.2 nF (1.5–2.5 nF) [p4] | Same |
| EN, PGOOD thresholds | p5 | Identical [p5] | Same |
| Load | 0.5 A nom / 0.6 A max | **1 A nom / 1.25 A max** [p4] | LM5164 gives about 2× margin |
| Peak current limit | 0.63/0.75/**0.87 A** | **1.25/1.5/1.75 A** [p6] | **Inductor Isat ≥ 1.75 A** |
| Valley current limit | 0.5/0.6/0.72 A | 0.95/1.2/1.4 A [p6] | — |

With the LM5164 at 1 A (calc):
- Ipk = 1.0 + 0.243/2 = **1.12 A**.
- CIN needs 0.968 µF (2 × 2.2 µF is fine). COUT is unchanged (Eq 21 depends only on ΔIL).
- ΔIL/IOUT = 19 %, below the 30–50 % guideline. It is acceptable because Type-3 injection does not depend on ΔIL.
- SPM7054VC-470M-D (Isat 5.2 A, Irms 2.6 A) and SPM6545VC (4.2 A / 2.2 A) both cover the LM5164.
- LM5169 (also pin-compatible): **not re-verified in this pass.** Its pin 4 is RT, per the previous note.
- Supply status (2026-12-06):
  - LM5163DDAR: Digi-Key **0** (Active; 1,726 due 18-Jan-2027); LCSC C2873264 **3,816**.
  - LM5164DDAR: LCSC own stock 0, but "Other Suppliers" lists 7,566 with a 3–5 business-day lead time.

---

## 2. TPS62821 (DLC, VSON-HR 2.0 × 1.5 mm): 5 V → 3.3 V, 1 A

### 2.1 Pins
These are in `TPS62821_pins.csv` [6282 p3]:

| Pin | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Name | EN | FB | AGND | NC | PGND | SW | VIN | PG |

There is no exposed pad [p30 DLC0008B land pattern].

### 2.2 Limits used
[6282 p4–5]:
- VIN 2.4–5.5 V (abs max 6 V). VOUT 0.6–4 V. IOUT 1 A.
- VFB 594 / 600 / 606 mV. FSW 2.2 MHz typ (**no minimum is specified**).
- ILIM (high side) 1.7 / 2.1 / 2.4 A.
- EN: VH 1.0 V, VL 0.4 V. PG sink current ≤ 1 mA.

### 2.3 Design procedure (§9.2.2)

**FB divider.** Eq 4 [p11]: R1 = R2·(VOUT/0.6 V − 1). R2 must be ≤ 120 kΩ (≥ 5 µA of divider current); 100 kΩ is recommended [p11].
- **R2 = 100 kΩ** → R1 = 450 kΩ → **R1 = 453 kΩ** (E96).
- VOUT = 0.6 × (1 + 4.53) = **3.318 V** (3.285–3.351 V over the VFB tolerance). Divider current is 6.0 µA (calc).

**Cff.** Eq 5 [p11]: Cff = 12 µs / R2 = **120 pF**, C0G, 50 V, 0603 (Murata GRM1885C1H121JA01D [p10 Table 2]).

**Inductor.** 470 nH nominal [p12]. Eq 6/7 [p12] (calc), with L(min) = 0.376 µH (−20 %) and fSW = 2.2 MHz typ (no minimum is given):
- At VIN = 5.5 V: ΔIL = 3.3 × (1 − 3.3/5.5) / (0.376 µH × 2.2 MHz) = **1.596 A** → Ipk = 1 + 0.798 = **1.80 A**.
- At VIN = 5.05 V: 1.38 A → **1.69 A**.
- **Pick: Murata DFE201610E-R47M=P2** [DFE p2 electrical table]:
  - 0.47 µH ±20 % (1 MHz, 0.5 V); DCR **32 mΩ max** (no typical value given)
  - Rated current **4.8 A** (30 % L drop) and **3.6 A** (40 °C rise); the rating is the smaller of the two, 3.6 A
  - Withstand voltage 20 V DC; 2.0 × 1.6 × 1.0 mm max; −40 to +125 °C
  - It appears in TI's tested list [6282 p12 Table 4] as 4.8 A / 32 mΩ.
  - **3.6 A > 2.4 A (ILIM max) > 1.80 A (Ipk).**
  - **Digi-Key 490-18109-1-ND: 99,588 in stock** (2026-12-06).
- TI's table omits Murata's 3.6 A temperature-rise limit and the "=P2" packaging suffix.

**COUT.** **2 × 10 µF, 10 V, X7R, 0603** (Murata GRM188Z71A106MA73D) [p10 Table 2]. 0.47 µH with 2 × 10 µF is TI's "standard value for most applications" [p12 Table 3 note 2]. At least **5 µF effective** is required [p13 §9.2.2.6].

**CIN.** TI recommends 4.7 µF, with **≥ 3 µF effective** [p13 §9.2.2.7]. On a 5 V rail I use **10 µF, 10 V, X7R, 0603 (same part as COUT)**, so the 3 µF effective minimum survives DC bias. The derating curve was not read: UNVERIFIED. TI's own 4.7 µF 6.3 V part [p10] is also allowed.

### 2.4 EN and PG
- **EN** connects to the **LM5163 PGOOD** with **100 kΩ to +5V**. EN must not float [p3]. This sequences the rails: the 3.3 V rail starts after the 5 V rail is in regulation.
  - Low level: 5.07 V × 30 Ω / 100 kΩ = 1.5 mV, well below VL 0.4 V (calc, RPG 30 Ω [5163 p5]).
  - High level: 5 V ≥ VH 1.0 V. The EN leakage (≤ 100 nA) drops 10 mV across 100 kΩ.
  - EN abs max 6 V, against at most ≈ 5.1 V here.
- **PG**: open drain, pulled up with **100 kΩ to +3V3** (TI R3 = 100 kΩ [p10 Table 2]), routed to an MCU GPIO or reset. The sink current is 33 µA, within the 1 mA limit.
- **AGND (3)** to GND. **NC (4)** to GND (allowed [p3]).
- Stock: TPS62821DLCR Digi-Key **35,232** (Active).

---

## 3. TPS48000-Q1 (DGX, VSSOP-19): back-to-back FETs at 48 V / 21 A

### 3.1 Pins
These are in `TPS48000_pins.csv` [4800 p3–4 Table 4-1]:

| Pin | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Name | EN/UVLO | OV | INP | FLT_GD | FLT (active low) | GND | CS_SEL | ISCP | TMR | SCP_TEST |

| Pin | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Name | N.C | BST | SRC | PD | PU | **No pin** | CS− | CS+ | N.C | VS |

There is no exposed pad [p35–36 DGX0019A].

**Careful with FLT_GD.** The datasheet says it "asserts low when gate drive across PD to SRC is above 7 V" [p3]. The §5.6 rows [p8] agree: FLT_GD falls after V(PD−SRC) rises and rises after V(PD−SRC) falls. So **LOW means the gate is enhanced.** Treat it as a "gate good, active low" flag, despite its name.

### 3.2 Topology
I follow TI's "Smart High Side Driver for DC-DC" [p1] and Figure 7-12 right [p20]:
- Q1 drain to the input (after the TVS).
- Q1 and Q2 sources tied together to **SRC**; Q2 drain to the DC link.
- Both gates tied: **PD direct to the gates**, **PU through R1** to the gates. **BST–SRC** gets CBST.

Note: Figure 7-7 [p17] draws SRC on VOUT for a back-to-back pair. That disagrees with p1 and Figure 7-12. I follow p1 and Figure 7-12.

Reverse polarity (body-diode reasoning; the −65 V ratings are from [p5 §5.1; p20 §7.3.5]):
- With −60 V on the input, Q1's body diode pulls SRC to about −59.3 V.
- Q2 then blocks about 59 V, within its 100 V rating.
- PD holds VGS at 0. SRC, VS and CS+ stay above their −65 V abs min.

### 3.3 Limits used
[4800 p5–8]:
- VS 3.5–95 V (abs max −65 to 100 V); VS ≥ 4 V needed for SCP. EN/UVLO and INP: ROC 0–65 V.
- Required capacitors: **VS and SRC to GND ≥ 22 nF; BST–SRC ≥ 0.1 µF** [p5 §5.3].
- UVLO rising 1.17 / 1.23 / 1.29 V, falling 1.09 / 1.14 / 1.19 V; OV rising 1.17 / 1.23 / 1.28 V, falling 1.08 / 1.14 / 1.19 V.
- EN leakage 490 nA max; OV leakage 205 nA max.
- Charge pump: I(BST) 100 / 345 / 555 µA. Turns on at V(BST−SRC) 8.24 / 10.3 / 12.46 V, off at 9.34 / 11.6 / 13.86 V. V(BST_UVLOR) max 10.81 V.
- V(G_GOOD) 5.32 / 7 / 8.48 V.
- TMR: I(TMR_SRC_CB) 65 / 87 / 106 µA; V(TMR_SC) 0.87 / 1.1 / 1.26 V.
- INP: V(INP_H) 2 V max, V(INP_L) 0.8 V min.

### 3.4 UVLO / OV divider
Eq 12/13 [p24]; TI recommends a string current ≥ 20× the pin leakage [p24]. R1 (top) runs from the input bus; **EN/UVLO** is at R1/R2 and **OV** at R2/R3.
- **R1 = 475 kΩ, R2 = 49.9 kΩ, R3 = 9.53 kΩ** (1 %). Rtot = 534.43 kΩ, k_uv = 0.11120, k_ov = 0.017832 (calc).

| Threshold | min | typ | max |
|---|---|---|---|
| UVLO rising | 10.52 V | 11.06 V | **11.60 V** (below 12 V min input) |
| UVLO falling | 9.80 V | 10.25 V | 10.70 V |
| **OV rising (opens the FETs)** | **65.61 V** | 68.98 V | 71.78 V |
| **OV falling (re-closes)** | **60.56 V** | 63.93 V | 66.73 V |

- **Both OV thresholds are above 58 V, and the falling minimum is above the 60 V maximum operating voltage.** So OV never opens the switch, or holds it open, at any legitimate bus voltage up to 60 V. That includes regen up to 60 V.
- String current: 22.5 µA at 12 V (46× the 490 nA EN leakage); 112 µA and 6.7 mW at 60 V.
- Worst-case leakage error at the EN node: 490 nA × 52.8 kΩ (Thevenin) = 26 mV, about 2 % (calc).
- Pin voltages:
  - EN/UVLO at 97 V input: 10.8 V (≤ 65 V ROC). At −60 V: −6.7 V, inside the [V(VS), 70 + V(VS)] abs-max window.
- **R1 sees 86 V at a 97 V TVS clamp: use a resistor rated ≥ 100 V working voltage.**
- **To disable OV:** connect OV to GND [p3 Table 4-1] and use two resistors, R1 = 475 kΩ and R2 = 59.0 kΩ. UVLO rising is then 10.59 / 11.13 / 11.68 V and falling 9.87 / 10.32 / 10.77 V (calc).

**Regen consequence.** OV senses the input side. If regen pumps the bus above 65.6 V, Q1/Q2 open and the DC link is cut off from both the source and the input TVS. **The brake-chopper threshold must therefore sit between 60 V and 65.6 V** (engineering consequence, not a datasheet statement).

### 3.5 Inrush (gate slew) for C_LOAD ≈ 60 µF
§7.3.2 [p15–16], Figure 7-4: R1 from PU to the gate; R2 + C1 from the gate to **GND**; PD direct to the gate.
- Starting values from TI: **R1 = 100 kΩ, R2 = 10 Ω** [p16].
- Eq 3: C1 = 0.63·V(BST−SRC)·C_LOAD / (R1·I_INRUSH). Target I_INRUSH = 0.5 A: C1 = 0.63 × 11 × 60 µF / (100 kΩ × 0.5 A) = 8.316 nF → **C1 = 8.2 nF**.
- Results (calc):
  - I_INRUSH = **0.507 A**. Because V(BST−SRC) varies 8.24–13.86 V, it ranges about 0.38–0.64 A (assuming proportional scaling).
  - T_charge (Eq 2) = 60 µF × 48 V / 0.507 A = **5.7 ms** at 48 V; **7.1 ms** at 60 V.
  - Energy in Q1 = ½CV² = **69 mJ at 48 V, 108 mJ at 60 V**. Peak power at 60 V is 30.4 W.
- **SOA check** [ISC p6 Diagram 3, TC = 25 °C; plot reading]: at VDS = 60 V the 10 ms line is about 1.5 A and the 1 ms line about 6.1 A.
  - 0.507 A over 7 ms, with VDS falling from 60 V, is about 3× under the 10 ms line.
  - Hot derating is not in the plot. A linear (175 − TC)/150 derating, which is an assumption, at TC = 85 °C leaves about 1.8×.
  - Q2 only conducts through its channel and body diode at low VDS.
- **C1 rating:** the gate node sits at VIN + V(BST−SRC), up to 60 + 13.86 = 73.9 V. **Use ≥ 100 V; 200–250 V is preferred for surge margin.**

### 3.6 Short-circuit protection: VDS sensing on Q1 (recommended)
**Connections:** CS+ Kelvin to the Q1 drain (input bus), CS− Kelvin to the Q1 source (SRC node). CS_SEL to GND. **No RC filter on CS± with VDS sensing** [p23; p27]. This is the Figure 7-6 connection [p16] applied to Q1.

**Why not the 1 mΩ bus shunt.** Your shunt sits after Q2. The datasheet only shows CS+ at the VS/input potential (Figures 7-5, 7-6) and gives no CS common-mode specification. With the shunt after Q2, both CS pins would sit at about 0 V during power-up into a shorted DC link while VS = 48 V. **That behaviour is UNVERIFIED.** Use the bus shunt for firmware overcurrent (the 50 A / 2 s overload) instead.

**RISCP.** Eq 5 [p17]: RISCP = (ISC·RDS(on) − 19 mV) / 2 µA. Choose **RISCP = 140 kΩ** (1 %) → VSCP = 19 mV + 2 µA × 140 kΩ = 299 mV. The EC row for 140.5 kΩ gives **283 / 300 / 318 mV** [p7].
- RDS(on): 1.8 mΩ typ / 2.24 mΩ max at 25 °C [ISC p4 Table 4].
- Temperature factor (normalised RDS(on), Diagram 9 [ISC p8], plot reading): 0.744 at −40 °C, 1.683 at 125 °C, 1.936 at 150 °C.

| Case | VSCP | RDS(on) | ISC (calc) |
|---|---|---|---|
| Lowest trip | 283 mV | 2.24 × 1.683 = 3.770 mΩ (125 °C, max) | **75.1 A** |
| Typical | 300 mV | 1.8 mΩ (25 °C, typ) | **167 A** |
| Highest trip | 318 mV | 1.8 × 0.744 = 1.339 mΩ (−40 °C, typ; no minimum RDS(on) is published, so the upper bound is UNVERIFIED) | **237 A** |

- **No false trip** at the 50 A overload: VDS = 188.5 mV at 125 °C and 216.8 mV at 150 °C, both below 283 mV.
- Regen (negative VDS) never trips it.
- **Shunt alternative** (only if the shunt were moved **before** Q1 as on [p1]): RISCP = (75 − 19) mV / 2 µA = **28.0 kΩ**, an EC row giving 58.4 / 75 / 91.6 mV, i.e. **58.4–91.6 A** at 1 mΩ. The trade-off: the shunt amplifier would then see the −60 V reverse polarity.

**CTMR (auto-retry).** Eq 11 [p24]: CTMR = 87 µA × 50 µs / 1.1 V = 3.955 nF → **3.9 nF**, C0G/X7R, 25 V or more.
- tSC = 49.3 µs typ. Over the EC range it is 0.87 V × 3.9 nF / 106 µA = **32 µs** to 1.26 V × 3.9 nF / 65 µA = **75.6 µs**.
- tRETRY (Eq 7) = 22.7 × 10⁶ × 3.9 nF = **88.5 ms**.
- Worst-case energy per event in Q1: 0.318 V × 237 A × 75.6 µs ≈ 5.7 mJ (calc).
- Latch-off instead: 100 kΩ across CTMR, using Eq 8 [p18–19]. The latch then resets only by toggling INP/EN or by a VS power cycle.

### 3.7 Bootstrap and charge pump
- Eq 4 [p16]: CBST = Qg(total)/ΔVBST + 10·C1. Two FETs share the gate, so Qg = 2 × 91 nC max (73 nC typ) [ISC p4 Table 6, 0–10 V], and ΔVBST = 1 V.
- CBST = 182 nF + 82 nF = **264 nF** (228 nF with typical Qg) → **CBST = 330 nF, 50 V, X7R**. This exceeds the 0.1 µF ROC minimum.
- Eq 1 [p14]: T_DRV_EN = 330 nF × 10.81 V / 345 µA = **10.3 ms** (35.7 ms at the 100 µA minimum I(BST)).
- The charge pump is internal (11 V); no external pump capacitor exists other than CBST [p13 §7.3.1].

### 3.8 Supply pin, INP, FLT, FLT_GD, SCP_TEST and the rest
- **VS:** RVS = **100 Ω** in series from the input [p27 §8.3], CVS = **100 nF 100 V X7R** to GND (≥ 0.1 µF [p28]; ≥ 22 nF [p5]).
- **SRC:** **22 nF 100 V X7R** to GND, per the ROC minimum "VS, SRC to GND 22 nF" [p5]. No TI figure shows it for back-to-back; fit it and keep it DNP-able.
- **EN/UVLO:** the divider in §3.4 (always enabled above UVLO).
- **INP:** a separate divider from the input bus, **300 kΩ top / 100 kΩ bottom**. At UVLO-rising min (10.52 V) INP is 2.63 V, above V(INP_H) 2 V. At 97 V it is 24.3 V (≤ 65 V ROC); at −60 V it is −15 V (within the abs-max window). Current at 60 V is 150 µA (calc).
  - Do not drive INP from the MCU alone. The MCU is powered from the switched DC link, so it is off until Q1/Q2 are on.
  - An optional DNP N-FET from INP to GND gives the MCU a kill function. It would cut the MCU's own supply and must never be used during regen.
  - **The top resistor needs a ≥ 100 V rating.**
- **FLT:** 10 kΩ to +3V3, to an MCU GPIO (low level 28 mV; sink 0.33 mA, within the 10 mA limit) [p3; p5; p7 R(FLT) 52–107 Ω].
- **FLT_GD:** 10 kΩ to +3V3, to a GPIO (low = gate good, see §3.1).
- **SCP_TEST:** to GND [p20 §7.3.6]. Testing at run time turns the FETs off and drops the MCU's own supply.
- **CS_SEL:** to GND. **N.C pins 11 and 19:** leave open.
- **Gate resistors:** placeholders (0 Ω) in series with each gate [p28].
- **TVS:** at the input, before Q1 [p27 Figure 8-12].
- Stock: TPS48000QDGXRQ1 Digi-Key **7,410** (Active).

### 3.9 TPS48000 risks found
1. **Power-up into a shorted DC link** (for example a failed GaN leg).
   - SCP is evaluated only after V(PD−SRC) > V(G_GOOD) [p17].
   - With the 8.2 nF slew network, VGS takes about τ·ln((11 V − 2.8 V)/(11 V − 7 V)) ≈ 1.4 ms to go from Vth (2.8 V typ) to 7 V. Here τ ≈ 100 kΩ × (8.2 nF + 2 × 5.4 nF Ciss) [ISC p4 Ciss 5400 pF typ at VDS = 50 V] ≈ 1.9 ms (calc estimate; Ciss is larger at low VDS, so the real time is longer).
   - During that time Q1 is in linear mode with VDS about equal to VIN. The current is limited only by the source. The SOA at 48 V allows roughly 7 A for 1 ms (plot reading).
   - **Mitigation: an input fuse and/or a current-limited source during bring-up.** The datasheet gives tSC_PUS ≤ 10 µs, but only with CTMR open and no slew network [p8].
2. **Negative transients.** The bidirectional TVS clamps at up to −96.8 V at IPP, beyond the TPS48000's −65 V abs min on VS, CS+ and SRC [p5]. Steady −60 V is fine, since the TVS does not conduct below its 66.7 V VBR.
3. **No reverse-current protection is described.** SCP acts on CS+ − CS− > VSCP [p17]. A short on the input side with the FETs on would discharge the DC link backwards (behaviour not specified: UNVERIFIED).
4. **Conduction loss:** 21² × 2.24 mΩ = 0.99 W per FET at 25 °C, and 1.66 W per FET at 125 °C (×1.683) (calc).

---

## 4. ISC022N10NM6 (PG-TSON-8 / SuperSO8 5 × 6) pins
These are in `ISC022N10NM6_pins.csv`:
- **Pins 1–3 = Source, pin 4 = Gate, pins 5–8 = Drain** [ISC p1 pin diagram].
- The **exposed pad is drain**: it is drawn continuous with leads 5–8 in the bottom view [ISC p10 Figure 1, outline Z8B00187559 rev 01].
- Body 4.90–5.10 × 5.90–6.10 mm (D × E).
- No land pattern is given in the datasheet. Use Infineon's footprint document (not read: UNVERIFIED).
- Key data:
  - 100 V; RDS(on) 1.8 / 2.24 mΩ at 10 V, 50 A; ID,pulse 920 A
  - VGS ±20 V; VGS(th) 2.3 / 2.8 / 3.3 V
  - RthJC (bottom) 0.29 / 0.59 K/W
  - Status and stock: Digi-Key ISC022N10NM6ATMA1 **4,064** (Active)

## 5. 0.47 µH input filter inductor (≥ 25 A RMS, ≥ 50 A sat, DCR ≤ 3 mΩ)

| Part | L | DCR typ/max | Isat | I_rms (heating) | Size (mm) | V rating | Digi-Key stock |
|---|---|---|---|---|---|---|---|
| **Würth 7443330047 (WE-HCC 1090)** | **0.47 µH ±20 %** (100 kHz) | 1.6 / **1.85 mΩ** | **54.9 A typ @ 30 %**; 46.5 A @ 10 % | **31.3 A** (IRP, 40 K rise) | **10.9 × 10.0 × 9.3** | **120 V** | **351** (Active; 732-2148-1-ND) |
| Coilcraft XAL1060-401MEC | **0.40 µH** ±20 % | 0.80 / 0.88 mΩ | 82 A @ 30 % | 25.9 A (20 °C) / 36.8 A (40 °C) | 11.3 × 10.0 × 6.0 | 60 V | 1,007 (Marketplace; ships from Coilcraft) |

**Pick: Würth 7443330047** [WE-HCC p1/7; rev 006.001, 2025-10-05].
- It is the exact value. It has the smallest footprint (109 mm² against 113 mm²) and a 120 V rating. It is AEC-Q200 Grade 1 and rated −40 to +125 °C.
- **Caveat:** the 50 A requirement is met only under the 30 % drop criterion (54.9 A typ). At a 10 % drop it is 46.5 A typ. During the 2 s overload the inductance falls by roughly 10–30 %. That is acceptable for a filter (judgement).
- Loss at 21 A: 21² × 1.85 mΩ = 0.82 W (calc).
- Digi-Key's description ("20.5 A") is the superseded IR rating; Würth's note 1 says IRP supersedes IR.
- Use the XAL1060-401MEC if you want half the loss (0.39 W) and a lower profile, accepting 0.40 µH and a 60 V rating (zero margin; Coilcraft note 7 says capability may be higher). The voltage across a series filter inductor is small, but 60 V gives no surge margin.

## 6. Brake-chopper freewheel Schottky
**Pick: Diodes Inc PDS5100-13 (PowerDI-5)** [PDS DS30483 Rev. 13-2, p1–2]:
- VRRM 100 V; IO 5 A (TA = 25 °C, with the Note 7 polyimide mounting)
- VF 0.74 typ / 0.79 max at 5 A, 25 °C; 0.64 max at 125 °C
- IFSM 120 A; IR 15 µA / 5 mA max at 100 V (25 / 125 °C); TJ to 150 °C
- AEC-Q101
- **Pins:** the two side leads are the **anode** (tie them together); the bottom heat-sink tab is the **cathode**. Marking "S5100".
- **Connection:** cathode to +BUS, anode to the brake-FET drain / resistor low side (across the external resistor). DNP with the chopper.
- Derating from Fig. 6 (agent plot reading): about 2.7 A on FR-4 with minimum pad, so give it a large cathode pad.
- Hot leakage at 60 V is in the mA range [p2]; check the thermals.
- **Stock: Digi-Key 42,320.**
- Alternative: ST STPS3H100U (SMB, 3 A, 100 V) [ST DS6597 Rev 3, p2], Digi-Key 58,129.

## 7. Input TVS: Littelfuse SMDJ60CA (bidirectional, 3000 W, DO-214AB)
[SMDJ p2 Electrical Characteristics row "SMDJ60A / SMDJ60CA"; p1 ratings; Littelfuse product page SMDJ60CA, Active]:

| Parameter | Value |
|---|---|
| Marking (Bi) | DGK |
| VRWM | **60.0 V** |
| VBR min / max at IT = 1 mA | **66.70 / 73.70 V** |
| VC at IPP (10/1000 µs) | **96.8 V at 31.0 A** |
| VC at IPP (8/20 µs) | **125.06 V at 155.0 A** |
| IR at VR | 2 µA max |
| Temperature coefficient of VBR | 0.103 %/°C |
| PPPM | 3000 W (10/1000 µs, single die) |
| TJ | −65 to +150 °C |

- Margin to 100 V: **3.2 V** at rated IPP (10/1000 µs). An 8/20 µs surge at 155 A clamps at **125 V**, above every 100 V part.
- **Stock:**
  - SMDJ60CA: Digi-Key **525** (Active, 34-week lead time); LCSC C2649874 **2,989**.
  - **SMCJ60CA (fallback)**: Digi-Key **26,647** (Active); LCSC C151290 **1,835**.
- SMCJ60CA values from the Littelfuse product page (Active): VRWM 60 V, VBR 66.7–73.7 V at 1 mA, VC 96.8 V, **IPP 15.5 A**, 1500 W, IR 1 µA.
- **Avoid LCSC's look-alike "SMDJ60CA" from other brands** (R+O, JSCJ, TECH PUBLIC and others). Order the Littelfuse part number.

## 8. LEDs and analog ferrite bead

**LEDs: Würth WL-SMCW 0603** [WL rev 002.009, 2019-02-26; p2 at 20 mA, p3 IF–VF curve]. VF at 2 mA is read from the typical IF–VF curve (linear axis, near the knee; about ±0.03 V; plot reading). I re-checked the green reading (≈ 2.76 V) on the page render.

| Part | Colour (λdom) | VF typ / max at 20 mA | VF at 2 mA (plot) | R for 3.3 V at 2 mA (calc) | I | Digi-Key stock |
|---|---|---|---|---|---|---|
| 150060GS75000 | Green 525 nm | 3.2 / 3.5 V | ≈ 2.76 V | (3.3 − 2.76)/2 mA = 270 Ω → **270 Ω** | 2.00 mA | 161,175 |
| 150060RS75000 | Red 625 nm | 2.0 / 2.4 V | ≈ 1.82 V | 740 Ω → **750 Ω** | 1.97 mA | 223,267 |
| 150060YS75000 | Yellow 590 nm | 2.0 / 2.4 V | ≈ 1.90 V | 700 Ω → **680 Ω** | 2.06 mA | 80,700 |

- **Green from 3.3 V has only 0.54 V of headroom.** If VF sits 0.3 V high, the current falls to 0.89 mA (calc).
- **Recommendation: feed the green LED from +5V** through **1.1 kΩ**: 2.04 mA nominal, 1.76 mA with VF + 0.3 V (calc).
- Pin 1 is the cathode (corner mark) [WL p1].

**Ferrite bead: Murata BLM18KG601SN1D** [BLM pp1–2, p4 derating]:
- 600 Ω ±25 % at 100 MHz
- DCR 0.150 Ω max
- Rated current **1300 mA up to 85 °C, 1000 mA at 125 °C**; −55 to +125 °C
- **Digi-Key 1,066,040.**
- **UNVERIFIED:** impedance under DC bias (no Z vs IDC curve in the spec). Expect less than 600 Ω at a few hundred mA.

---

## 9. BOM rows (Rev A)
Notes on the stock column:
- "TI BOM" means the MPN is taken from TI's datasheet BOM table; its stock was not checked.
- "generic" means any part meeting the rating will do.
- All stock figures were read on 2026-12-06.

| Ref (suggested) | Qty | Value | Rating / package | MPN | Mfr | Stock (2026-12-06) | Source |
|---|---|---|---|---|---|---|---|
| D1 | 1 | SMDJ60CA | 3 kW bidirectional TVS, DO-214AB | SMDJ60CA (fallback SMCJ60CA) | Littelfuse | DK 525 / LCSC 2,989 (SMCJ60CA: DK 26,647 / LCSC 1,835) | §7 |
| U1 | 1 | TPS48000-Q1 | VSSOP-19 DGX | TPS48000QDGXRQ1 | TI | DK 7,410 | §3 |
| Q1, Q2 | 2 | 100 V 2.24 mΩ | PG-TSON-8 | ISC022N10NM6ATMA1 | Infineon | DK 4,064 | §4 |
| R_VS | 1 | 100 Ω | 1 % 0603 | generic | — | — | §3.8 |
| C_VS | 1 | 100 nF | 100 V X7R 0603/0805 | generic | — | — | §3.8 |
| C_SRC | 1 | 22 nF | 100 V X7R (DNP-able) | generic | — | — | §3.8 |
| R_UV1 / R_UV2 / R_UV3 | 1/1/1 | 475 k / 49.9 k / 9.53 k | 1 %; R_UV1 ≥ 100 V working (0805+) | generic | — | — | §3.4 |
| R_INP1 / R_INP2 | 1/1 | 300 k / 100 k | 1 %; R_INP1 ≥ 100 V working | generic | — | — | §3.8 |
| R_G1 (PU→gate) | 1 | 100 kΩ | 1 % | generic | — | — | §3.5 |
| R_G2 + C_G1 (gate→GND) | 1/1 | 10 Ω + 8.2 nF | C ≥ 100 V (200–250 V preferred) | generic | — | — | §3.5 |
| R_Q1G, R_Q2G | 2 | 0 Ω | placeholders | generic | — | — | §3.8 |
| C_BST | 1 | 330 nF | 50 V X7R 0603/0805 | generic | — | — | §3.7 |
| R_ISCP | 1 | 140 kΩ | 1 % | generic | — | — | §3.6 |
| C_TMR | 1 | 3.9 nF | ≥ 25 V C0G/X7R | generic | — | — | §3.6 |
| R_FLT, R_FLTGD | 2 | 10 kΩ | to +3V3 | generic | — | — | §3.8 |
| L1 (filter) | 1 | 0.47 µH | 54.9 A sat (30 %), 31.3 A IRP, 1.85 mΩ, 120 V | 7443330047 | Würth | DK 351 | §5 |
| U2 | 1 | LM5163 (alt. LM5164) | DDA | LM5163DDAR | TI | DK 0 / LCSC 3,816 | §1 |
| R_RON | 1 | 24.9 kΩ | 1 % 0603, close to pin | generic | — | — | §1.3 |
| C_IN5 | 2 | 2.2 µF | 100 V X7R 1210 | CGA6N3X7R2A225K230AB | TDK | TI BOM | §1.3 |
| C_BST5 | 1 | 2.2 nF | 50 V X7R 0402 | GCM155R71H222KA37D | Murata | TI BOM | §1.3 |
| L2 | 1 | 47 µH | Isat 5.2 A, 186 mΩ max, 80 V | SPM7054VC-470M-D (alt. SPM6545VC-470M-D) | TDK | DK 12,579 (alt. 2,140) | §1.3 |
| C_OUT5 | 1 | 22 µF | 16 V X7R 1210 | generic | — | — | §1.3 |
| R_FB1 / R_FB2 | 1/1 | 453 k / 143 k | 1 % | generic | — | — | §1.3 |
| R_A / C_A / C_B | 1/1/1 | 383 k / 1 nF / 56 pF | R_A ≥ 100 V working; C_B C0G | generic | — | — | §1.3 |
| R_UV5a / R_UV5b | 1/1 | 1 M / 165 k | 1 % (or EN tied to VIN) | generic | — | — | §1.3 |
| R_PG5 | 1 | 100 kΩ | PGOOD to +5V | generic | — | — | §1.3, §2.4 |
| U3 | 1 | TPS62821 | DLC | TPS62821DLCR | TI | DK 35,232 | §2 |
| L3 | 1 | 0.47 µH | 4.8 A (30 %) / 3.6 A (40 °C), 32 mΩ max | DFE201610E-R47M=P2 | Murata | DK 99,588 | §2.3 |
| C_IN3, C_OUT3 | 1 + 2 | 10 µF | 10 V X7R 0603 | GRM188Z71A106MA73D | Murata | TI BOM | §2.3 |
| C_FF3 | 1 | 120 pF | 50 V C0G 0603 | GRM1885C1H121JA01D | Murata | TI BOM | §2.3 |
| R1_3 / R2_3 | 1/1 | 453 k / 100 k | 1 % | generic | — | — | §2.3 |
| R_PG3 | 1 | 100 kΩ | PG to +3V3 | generic | — | — | §2.4 |
| D_BRK (DNP) | 1 | PDS5100 | 100 V 5 A Schottky, PowerDI-5 | PDS5100-13 | Diodes Inc | DK 42,320 | §6 |
| Q_BRK (DNP) | 1 | ISC022N10NM6 | brake switch | ISC022N10NM6ATMA1 | Infineon | DK 4,064 | §4 |
| LED_G / LED_R / LED_Y | 1/1/1 | green / red / yellow 0603 | — | 150060GS75000 / 150060RS75000 / 150060YS75000 | Würth | DK 161,175 / 223,267 / 80,700 | §8 |
| R_LEDG / R_LEDR / R_LEDY | 1/1/1 | 1.1 k (from +5V) / 750 / 680 Ω | — | generic | — | — | §8 |
| FB1 | 1 | 600 Ω at 100 MHz | 1.3 A, 0.15 Ω, 0603 | BLM18KG601SN1D | Murata | DK 1,066,040 | §8 |

## 10. Datasheet inconsistencies found (design around them; do not copy them)
1. **LM5163 ripple network.**
   - Eq 25 [p19] prints "RA·CA **≥**", but Table 6-1 Eq 8 [p11] prints "**≤**". The physics (ripple ∝ 1/RA·CA) needs ≤.
   - TI's own example (226 kΩ, 3.3 nF = 746 µs against a 1500 µs limit) therefore gives about 40 mV, not the 20 mV stated.
   - Table 7-1 calls CB "X7R" while §7.2.2.6 says use C0G/NP0.
2. **TPS48000:**
   - Eq 6 uses ITMR = 80 µA, while Eq 11 and the EC use 87 µA. That is 53.6 µs against 49.3 µs for 3.9 nF.
   - The design example uses V(OVR) = 1.225 V (EC: 1.23 V typ). It computes R2 = 28.7 kΩ but then lists "R2 = 29.4 kΩ", and has a typo "(R2+R3) = 39.1+470 kΩ" [p24].
   - Eq 5 uses 2 µA, while the EC lists ISCP 10 µA typ. Eq 5 matches the EC VSCP rows (28 kΩ → 75 mV), so I used Eq 5 and the rows.
   - Figure 7-7 places SRC on VOUT (§3.2).
3. **TPS62821:** FSW is typical only (2.2 MHz), so the Eq 7 ripple uses the typical value.
4. **Würth 7443330047:** Digi-Key says 20.5 A, the datasheet says IRP 31.3 A (IRP supersedes IR, note 1).

## 11. UNVERIFIED (and why)
- **TDK SPM7054VC / SPM6545VC:** catalog PDF and revision. TDK's PDF returned HTTP 403; the product-page data was used.
- **Littelfuse SMDJ datasheet:** littelfuse.com returned 403 to automated fetches, so the LCSC-hosted copy (Revised JC.10/29/20) was used. Its values match Littelfuse's own product page.
- **Effective capacitance under DC bias** for all MLCCs (no specific derating curve was read).
- **Ferrite-bead impedance under DC current.**
- **ISC022N10NM6 recommended footprint** (not in the datasheet). **Minimum RDS(on)** (not published), so the 237 A upper SC bound uses the typical value.
- **SOA, ZthJC and RDS(on)(T) values** are plot readings.
- **TPS48000 behaviour** with CS± at output common-mode (shunt after Q2), and with sustained reverse current.
- **LM5169 compatibility** was not re-checked in this pass.
- **Coilcraft XAL7050-473MEC / XGL stock** (coilcraft.com is behind a Cloudflare challenge; no Digi-Key or LCSC listing).
- **Browser download:** the Littelfuse datasheet link in the in-app browser triggered a file download dialog. Nothing was saved by me; dismiss it if it is still open.
