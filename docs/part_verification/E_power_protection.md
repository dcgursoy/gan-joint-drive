# E: Power rails, bus protection and temperature sensing (Rev A, 60 mm GaN joint drive)

Checked: **2026-12-06**. Bus: 48 V nominal, 60 V max operating, everything on the bus rated ≥ 100 V, about 21 A continuous, regen flows back into the source.

Citation format: `[doc no. rev, date, page, table/section]`. "p" means the PDF page number of the saved file; for TI documents it matches the printed page. A value I could not confirm in an official manufacturer source is marked **UNVERIFIED** with the reason. Values I calculated are marked **(calc)** and show their inputs.

---

## 0. Method, access problems and source files

**How the tables were read.** Each PDF was fetched by script, which saved the raw file locally. The Read tool's PDF page renderer failed on every file (`pdftoppm is not installed`). I therefore read the tables straight from the saved PDFs with `pdftotext -raw/-layout/-table`, piped to stdout with nothing written to disk. That is the PDF's own text, not a fetched summary. Every number below comes from that text, from an official product page, or from a distributor page as stated.

**Access problems (2026-12-06):**
- **analog.com (ADI, LTC, Maxim): blocked.** scripted fetches and curl timed out. The in-app browser got Akamai "Access Denied" (HTTP 403). The ADI mirror hosts (`wcm-cce`/`www-cce.cldnet.analog.com`) refused the connection, and the old Maxim datasheet URL redirects to analog.com. So **I could not read any ADI datasheet or product page**. ADI rows below show Digi-Key parametric data for orientation only, and every such number is **UNVERIFIED** (distributor data, not the manufacturer's datasheet).
- **MPS:** the MP9487 product page loaded in the browser. The datasheet link redirected to a site search or a "Client Challenge", so the MP9487 datasheet values are **UNVERIFIED**.
- **Littelfuse:** the datasheet PDFs returned HTTP 403. I used Littelfuse's official per-part product pages, which carry the electrical spec table, in the browser.
- **Mouser:** timed out on every attempt (product and search pages). Stock comes from **Digi-Key** (scripted fetches worked) and **LCSC** (read in the browser). One MOSFET figure also comes from the Infineon store.
- **NXP KTY84 product page:** 404, so the lifecycle is **UNVERIFIED**.

**Datasheets read.**

| Part | Doc / revision / date | Source |
|---|---|---|
| TI LM5164 | SNVSAU4D, Sep 2018, rev. Feb 2026 | <https://www.ti.com/lit/ds/symlink/lm5164.pdf> |
| TI LM5163 | SNVSBB3A, Oct 2019, rev. Apr 2024 | <https://www.ti.com/lit/ds/symlink/lm5163.pdf> |
| TI LM5168/LM5169 | SNVSBS7B, Dec 2021, rev. Dec 2024 | <https://www.ti.com/lit/ds/symlink/lm5168.pdf> (duplicate <https://www.ti.com/lit/ds/symlink/lm5169.pdf>) |
| TI LMR38010 | SNVSC73B, Jan 2022, rev. Sep 2023 | <https://www.ti.com/lit/ds/symlink/lmr38010.pdf> |
| TI LM5013 | SNVSCB3 (original), Oct 2022 | <https://www.ti.com/lit/ds/symlink/lm5013.pdf> |
| TI TPS62821/2/3 | SLVSDV6C, Nov 2017, rev. Nov 2019 | <https://www.ti.com/lit/ds/symlink/tps62821.pdf> |
| TI TLV62569 | SLVSDG1C, Dec 2016, rev. Oct 2017 | <https://www.ti.com/lit/ds/symlink/tlv62569.pdf> |
| TI TPS62A0x | SLUSEG9E, Dec 2021, rev. Jun 2024 | <https://www.ti.com/lit/ds/symlink/tps62a01.pdf> |
| TI LM74700-Q1 | SNOSD17G, Oct 2017, rev. Dec 2020 | <https://www.ti.com/lit/ds/symlink/lm74700-q1.pdf> |
| TI LM7480-Q1 (LM74800/LM74801) | SNOSD95C, Apr 2020, rev. Dec 2020 | <https://www.ti.com/lit/ds/symlink/lm7480-q1.pdf> |
| TI LM7481-Q1 (LM74810-Q1) | SNOSD98A, May 2020, rev. Dec 2020 | <https://www.ti.com/lit/ds/symlink/lm7481-q1.pdf> |
| TI LM5050-1 | SNVS629F, May 2011, rev. Dec 2019 | <https://www.ti.com/lit/ds/symlink/lm5050-1.pdf> |
| TI LM74930-Q1 | SNOSDF6 (original), Oct 2023 | <https://www.ti.com/lit/ds/symlink/lm74930-q1.pdf> |
| TI LM5069 | SNVS452G, Sep 2006, rev. Jan 2020 | <https://www.ti.com/lit/ds/symlink/lm5069.pdf> |
| TI LM5066I | SNVS950C, Apr 2014, rev. Jul 2016 | <https://www.ti.com/lit/ds/symlink/lm5066i.pdf> |
| TI LM74502/LM74502H | SNOSDE5A, Dec 2021, rev. May 2022 | <https://www.ti.com/lit/ds/symlink/lm74502.pdf> |
| TI TPS4800-Q1 (TPS48000-Q1) | SLUSEZ1B, Dec 2023, rev. Mar 2026 | <https://www.ti.com/lit/ds/symlink/tps4800-q1.pdf> |
| TI TPS4811-Q1 | SLUSEE5E, Jan 2022, rev. Apr 2026 | <https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf> |
| Bourns SMBJ | "REV. 09/20" (p5 footer) | <https://www.bourns.com/docs/Product-Datasheets/SMBJ.pdf> |
| Bourns SMCJ | "REV. 09/20" (p5 footer); PDF metadata modified 2022-06-17 | <https://www.bourns.com/docs/Product-Datasheets/SMCJ.pdf> |
| Bourns SMLJ (3 kW) | "REV. 02/21" (p5 footer) | <https://www.bourns.com/docs/Product-Datasheets/SMLJ.pdf> |
| Vishay SMBJ5.0A–SMBJ188A | Doc 88392, rev. 09-Jan-2024 | <https://www.vishay.com/docs/88392/smbj.pdf> |
| Vishay SMCJ5.0A–SMCJ188CA | Doc 88394, rev. 09-Jan-2024 | <https://www.vishay.com/docs/88394/smcj.pdf> |
| Infineon ISC022N10NM6 | Final Data Sheet Rev. 2.1, 2023-02-14 | <https://www.infineon.com/assets/row/public/documents/24/49/infineon-isc022n10nm6-datasheet-en.pdf> |
| NXP KTY84 series | Rev. 06, 8 May 2008 | <https://www.nxp.com/docs/en/data-sheet/KTY84_SER.pdf> |
| Vishay PTS (Pt sensors) | Doc 28762, rev. 25-Feb-2025 | <https://www.vishay.com/docs/28762/pts.pdf> |

TI symlink URLs always serve TI's latest revision, so the revisions above are the latest as of today. For Bourns and Vishay I used the PDFs linked from the manufacturers' own sites.

---

## 1. 48 V → 5 V buck (VIN rating ≥ 100 V, 0.5–1 A, small)

### 1.1 Load estimate (calc)
- The 5 V rail feeds the 3.3 V buck: 3.3 V × 0.5 A = 1.65 W. At an **assumed** 90 % efficiency (not a datasheet figure) that is 1.83 W, or 0.37 A at 5 V.
- Add the 5 V loads of 0.05–0.10 A: **I(5 V) ≈ 0.42–0.47 A worst case.** A 0.5 A part has almost no margin. A 0.65 A part has about 1.4× margin, and a 1 A part about 2×.

### 1.2 Candidates

| Part | VIN operating | VIN abs max | IOUT | fsw | Package (size) | External parts | Lifecycle (mfr page, 2026-12-06) | Digi-Key stock | LCSC |
|---|---|---|---|---|---|---|---|---|---|
| **TI LM5164** (sync, COT) | 6–100 V [SNVSAU4D p4 §5.3 ROC] | 100 V (VIN to GND) [p4 §5.1] | 1 A nominal, 1.25 A max load in ROC [p4 §5.3] | up to 1000 kHz [p4 §5.3]; FSW(kHz) = VOUT(V)·2500/RRON(kΩ) [p10 Eq. 1] | DDA SO PowerPAD-8, 4.9 × 6 mm incl. pins [p1 Package Information] | L, CIN, COUT, CBST 2.2 nF (allowed 1.5–2.5 nF) [p4 §5.1/5.3], RON, RFB1/RFB2, ripple-injection network (≥ 20 mV ripple at FB; Types 1–3) [p10–11, Table 6-1]; no compensation parts [p1 Features] | ACTIVE (ti.com/product/LM5164) | LM5164DDAR: **0**, Active, backorder | C477928: **0** own stock; "Other Suppliers" rows 1,490–25,000 with 3–123 business-day lead times. A Tokmas clone (C56628857) is also listed; do not use it |
| **TI LM5163** | 6–100 V [SNVSBB3A p4 §5.3] | 100 V [p4 §5.1] | 0.5 A nominal, 0.6 A max [p4 §5.3] | up to 1000 kHz [p4 §5.3] | DDA SO PowerPAD-8, 4.9 × 6 mm [p1] | same as LM5164 (p1 typical app: CIN 2.2 µF, COUT 22 µF) | ACTIVE | LM5163DDAR: **0** | C2873264: **3,831** |
| **TI LM5169** (0.65 A) / **LM5168** (0.3 A) | 6–115 V [SNVSBS7B p5 §6.3] | **120 V** (VIN, SW, EN) [p5 §6.1] | LM5169 0.65 A, LM5168 0.3 A [p5 §6.3; p3 §4 Device Comparison] | 100–1000 kHz [p5 §6.3]; RT = 2500·VOUT/FSW [p12 Eq. 2] | DDA HSOIC-8, 4.9 × 6 mm, or **NGU WSON-8, 4.0 × 4.0 mm** [p1 Device Information] | same set; RT instead of RON [p4 pin 4]; ripple injection Types 1–3, ≥ 20 mV [p10–11 Table 7-1]. P = auto/PFM, F = FPWM (Fly-Buck) [p3] | ACTIVE (both) | LM5169PDDAR **0**; LM5169FNGUR **0** (2,500 due 22-Feb-2027); LM5169PNGUR: not shown | LM5169PNGUR C44749402 **0**; LM5169PDDAR C5439798 **0** |
| TI LMR38010 | **4.2–80 V** [SNVSC73B p4 §7.3] | **85 V** [p4 §7.1] | 1 A [p4 §7.3] | 200–2200 kHz; sync 300–2100 kHz [p4 §7.3] | DDA HSOIC-8, 4.89 × 3.90 mm [p1] | L, CIN, COUT, CBOOT, RFB, RT; internal compensation [p1 Features] | ACTIVE | not checked | LMR38010SDDAR C5219310 **8,746** |
| TI LM5013 (non-sync) | 6–100 V [SNVSCB3 p6 §7.3] | 100 V [p5 §7.1] | 3.0 A nominal, 3.5 A max [p6 §7.3] | up to 1000 kHz [p6 §7.3] | DDA SO PowerPAD-8, 4.89 × 3.90 mm [p1] | as LM5164 **plus an external 100 V catch diode**: only the high-side FET is integrated ("Integrated 100-V 0.25-Ω high-side power MOSFET") [p1 Features] | ACTIVE | not checked | LM5013DDAR C5383001 **18,363** |
| ADI LT8631 | 3–100 V **UNVERIFIED** (Digi-Key) | **UNVERIFIED** (analog.com blocked) | 1 A **UNVERIFIED** (Digi-Key) | 100 kHz–1 MHz **UNVERIFIED** (Digi-Key) | 20-TSSOP-EP **UNVERIFIED** (Digi-Key) | **UNVERIFIED** | **UNVERIFIED**; Digi-Key shows "Active" | LT8631EFE#PBF **538** | C117283 listed, stock not shown |
| ADI LTC7103 | 4.4–105 V **UNVERIFIED** (Digi-Key, EUHE) | **UNVERIFIED** | 2.3 A **UNVERIFIED** | 1 MHz **UNVERIFIED** | 36-QFN (5×6), 26 leads **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED**; Digi-Key "Active" | LTC7103EUHE#PBF **0** (61 due 03-Mar-2027) | C690120/C690122/C690124 (E/H/I): **0** each |
| ADI MAX17760 / MAX17761 | **UNVERIFIED** | **UNVERIFIED** | MAX17761ATC+ "1A" in Digi-Key description, **UNVERIFIED** | **UNVERIFIED** | "12TDFN" (Digi-Key description), **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** | MAX17761ATC+ stock/status not shown; MAX17760: no parts shown | MAX17761ATC+ C1355742 and ATC+T C2073061: "Other Suppliers" only (5,000 with 3–5 day lead time on the T&R part) |
| MPS MP9487 (non-sync) | 4.5–100 V (MPS product page) | **UNVERIFIED** (datasheet not retrievable) | up to 1 A continuous; 3.5 A is the switch current limit (MPS product page) | **UNVERIFIED** | **UNVERIFIED** (orderable MP9487GN-P / GN-Z per product page) | external catch diode needed: the page says it "integrates a high-side, high-voltage, power MOSFET" (no low-side FET); hysteretic voltage-mode control | **Active** (monolithicpower.com/en/mp9487.html) | **no results** on Digi-Key | no LCSC listing found (search returned no rows) |

**LMR38010 input rating, as asked:** 4.2–80 V operating and 85 V absolute maximum [SNVSC73B p4 §7.1/§7.3]. **It fails the ≥ 100 V rule.**

**Calculation for the recommended part (LM5164, 5 V out):** for fsw = 400 kHz, RRON = 5 × 2500 / 400 = **31.25 kΩ** (calc, from p10 Eq. 1). At VIN = 60 V the duty cycle is 5/60 = 0.083, so tON = 0.083 / 400 kHz = **208 ns**. That is well above the 50 ns minimum on-time [p1 Features]; even at 1 MHz it is 83 ns (calc).

### 1.3 Recommendation: **TI LM5164** in DDA, on a footprint that also accepts LM5169/LM5163
- **Why LM5164:** 1 A rating against a ≈ 0.47 A estimated load gives about 2× margin. It is synchronous, so there is no catch diode. COT control needs no compensation parts, and the device is rated to 100 V [p4].
- **The footprint is the hedge.** The LM516x datasheet says it is "pin-to-pin compatible with LM5164-Q1, LM5163-Q1, and LM5013-Q1" [SNVSBS7B p1 Features]. One DDA footprint can therefore take the LM5164 (1 A), the LM5169 (0.65 A with **120 V abs max**) or the LM5163 (0.5 A, the only one with stock at LCSC today). Recalculate RON/RT and the ripple network for whichever part is fitted.
- **Supply risk:** the LM5164 and LM5169 have **zero** stock at Digi-Key and zero own stock at LCSC today. Order early or buy from an LCSC "Other Suppliers" listing.
- **For an even smaller layout:** LM5169 in WSON-8 4 × 4 mm, if the measured 5 V load stays clearly under 0.65 A.
- Rejected: LMR38010 (80 V), LM5013 and MP9487 (non-synchronous and oversized), LTC7103 (2.3 A in 5×6 QFN is oversized). LT8631 looks suitable on paper, but its numbers are all UNVERIFIED and it is in TSSOP-20.

---

## 2. 5 V → 3.3 V buck (~1 A available, 0.4–0.5 A load)

| Part | VIN | Abs max | IOUT | fsw | Package | External parts | Lifecycle | Digi-Key | LCSC |
|---|---|---|---|---|---|---|---|---|---|
| **TI TPS62821** (TPS62822 2 A, TPS62823 3 A, same pins and BOM) | 2.4–5.5 V [SLVSDV6C p4 §7.3] | 6 V (VIN, FB, EN, PG) [p4 §7.1] | 1 A (TPS62822 2 A, TPS62823 3 A) [p4 §7.3; p3 §5] | 2.2 MHz typ, PWM [p5 EC]; DCS-Control [p1] | QFN-8 (VSON-HR "DLC"), 2.00 × 1.50 mm [p1 Device Info; p-addendum] | 470 nH, CIN 4.7 µF, COUT 10 µF, R1/R2, optional Cff [p1 typical application]; inductor, COUT and CIN selection in §9.2.2.5–9.2.2.7 [p12–13]. FB accuracy 1 % over −40 to 125 °C TJ; 4 µA IQ [p1] | ACTIVE | TPS62821DLCR **35,232** | C469860 **8,546** |
| TI TPS62A01 (TPS62A02 2 A) | 2.5–5.5 V [SLUSEG9E p4 §6.3] | 6.5 V (VIN, EN, PG) [p4 §6.1] | 1 A (TPS62A02 2 A) [p4 §6.3] | 2400 kHz typ (FPWM, 5 V in, 1.8 V out) [p5 EC] | DRL SOT-563, 1.6 × 1.6 mm, or DDC SOT-23-6, 2.9 × 2.8 mm [p1] | L 1.0 µH effective; COUT ≥ 10 µF for VOUT ≥ 1.8 V; CIN 4.7 µF; R1/R2 [p1 typical app; p4 §6.3]. The 1 A DRL part has 180/120 mΩ switches [p1] | ACTIVE | TPS62A01DRLR **223,311** | C5157937 **220,880** |
| TI TLV62569 | 2.5–5.5 V [SLVSDG1C p4 §6.3] | 6 V [p3 §6.1] | **2 A** [p4 §6.3] | 1.5 MHz typ [p5 EC] | SOT-23-5 (DBV) 2.90 × 2.80 mm; SOT-563 (DRL) 1.60 × 1.60 mm [p1] | 2.2 µH, CIN 4.7 µF, COUT 10 µF, R1/R2 [p1 simplified schematic] | ACTIVE | TLV62569DBVR **234,796** | C141836 **291,445** (Minos/TECH PUBLIC clones also listed; avoid them) |

**Recommendation: TPS62821DLCR.**
- It is the smallest solution: a 2 × 1.5 mm IC with a 470 nH inductor. It has the best accuracy (1 % FB over temperature) and the lowest IQ of the three.
- The TPS62822 and TPS62823 are "pin-to-pin and BOM-to-BOM compatible" [p1 Description], which gives a 2 A or 3 A upgrade with no layout change if the LAN9252/MCU budget grows.
- **Second choice: TPS62A01DRLR.** Choose it if you prefer a leaded SOT-563 for hand rework and optical inspection; it also has much larger stock.
- Load margin: 0.5 A on a 1 A part is 2×.

---

## 3. Input TVS for a 60 V max bus, downstream rated 100 V

### 3.1 Data (VRWM = stand-off, VBR at IT = 1 mA, VC at IPP with 10/1000 µs)

| Mfr / series (power, package) | Part | VRWM (V) | VBR min (V) | VBR max (V) | VC @ IPP (V) | IPP (A) | VC margin to 100 V | Source |
|---|---|---|---|---|---|---|---|---|
| Littelfuse SMBJ (600 W, DO-214AA) | SMBJ58A | 58 | 64.4 | 71.2 | 93.6 | 6.5 | +6.4 V | littelfuse.com product page SMBJ58A (status Active) |
| | SMBJ60A | 60 | 66.7 | 73.7 | 96.8 | 6.2 | **+3.2 V** | page SMBJ60A (Active) |
| | SMBJ64A | 64 | 71.1 | 78.6 | 103 | 5.9 | **−3.0 V (exceeds)** | page SMBJ64A (Active) |
| Littelfuse SMCJ (1500 W, DO-214AB) | SMCJ58A | 58 | 64.4 | 71.2 | 93.6 | 16.1 | +6.4 V | page SMCJ58A (Active) |
| | SMCJ60A | 60 | 66.7 | 73.7 | 96.8 | 15.5 | +3.2 V | page SMCJ60A (Active) |
| | SMCJ64A | 64 | 71.1 | 78.6 | 103 | 14.6 | −3.0 V | page SMCJ64A (Active) |
| Littelfuse SMDJ (3000 W, DO-214AB per series page) | SMDJ58A | 58 | 64.4 | 71.2 | 93.6 | 32.1 | +6.4 V | page SMDJ58A (Active) |
| | SMDJ60A | 60 | 66.7 | 73.7 | 96.8 | 31 | +3.2 V | page SMDJ60A (Active) |
| | SMDJ64A | 64 | 71.1 | 78.6 | 103 | 29.1 | −3.0 V | page SMDJ64A (Active) |
| Vishay SMBJ (600 W PPPM) [88392 p1 ratings, p2 table] | SMBJ58A | 58 | 64.4 | 71.2 | 93.6 | 6.4 | +6.4 V | Doc 88392 p2 |
| | SMBJ60A | 60 | 66.7 | 73.7 | 96.8 | 6.2 | +3.2 V | p2 |
| | SMBJ64A | 64 | 71.1 | 78.6 | 103 | 5.8 | −3.0 V | p2 |
| Vishay SMCJ (1500 W) [88394 p1, p2] | SMCJ58A | 58 | 64.4 | 71.2 | 93.6 | 16.0 | +6.4 V | Doc 88394 p2 |
| | SMCJ60A | 60 | 66.7 | 73.7 | 96.8 | 15.5 | +3.2 V | p2 |
| | SMCJ64A | 64 | 71.1 | 78.6 | 103 | 14.6 | −3.0 V | p2 |
| Vishay SMDJ | — | — | — | — | — | — | — | **No Vishay SMDJ series found** (no vishay.com result). Vishay's 3 kW equivalent: UNVERIFIED |
| Bourns SMBJ (600 W, SMB/DO-214AA) [p1 PPK] | SMBJ58A | 58 | 64.4 | 71.2 | 93.6 | 6.5 | +6.4 V | Bourns SMBJ p2 table |
| | SMBJ60A | 60 | 66.7 | 73.7 | 96.8 | 6.2 | +3.2 V | p2 |
| | SMBJ64A | 64 | 71.1 | 78.6 | 103 | 5.9 | −3.0 V | p2 |
| Bourns SMCJ (1500 W, SMC/DO-214AB) | SMCJ58A | 58 | 64.4 | 71.2 | 93.6 | 16.1 | +6.4 V | Bourns SMCJ p2 |
| | SMCJ60A | 60 | 66.7 | 73.7 | 96.8 | 15.5 | +3.2 V | p2 |
| | SMCJ64A | 64 | 71.1 | 78.6 | 103 | 14.6 | −3.0 V | p2 |
| Bourns SMDJ | — | — | — | — | — | — | — | **No Bourns SMDJ found.** Bourns' 3000 W series is **SMLJ** (SMC/DO-214AB) [SMLJ p1] |
| Bourns SMLJ (3000 W, SMC) | SMLJ58A / 60A / 64A | 58 / 60 / 64 | 64.4 / 66.7 / 71.1 | 71.2 / 73.7 / 78.6 | 93.6 / 96.8 / 103 | 32.0 / 31.0 / 29.2 | +6.4 / +3.2 / −3.0 V | SMLJ p2 |

The Bourns tables also list the 8/20 µs clamp, for example SMBJ60A: VC 125.8 V at 31.0 A (8/20 µs) [Bourns SMBJ p2]. In other words a fast, high-current surge clamps far above 100 V. Every manufacturer gives identical VBR and VC for a given voltage code; only IPP scales with package power.

### 3.2 Selection logic
1. **VRWM must be ≥ the 60 V max operating voltage, which rules out every 58A.** There is also a cold check (calc). The VBR temperature coefficient is 0.1 % × VBR(25 °C) per °C (Littelfuse SMDJ series page) or 0.104 %/°C (Vishay 88392 p2). At −40 °C (ΔT = −65 K), SMxJ58A VBR min = 64.4 × (1 − 0.065) ≈ **60.2 V**, which is right at the bus maximum. SMxJ60A: 66.7 × 0.935 ≈ **62.4 V**, still above 60 V.
2. **VC must be < 100 V, which rules out every 64A** (103 V at IPP).
3. **That leaves SMxJ60A**, with VC 96.8 V at rated IPP and only **3.2 V** of margin at 25 °C. VC is specified at 25 °C only. If it scales with the VBR temperature coefficient (an assumption), it reaches ≈ 96.8 × 1.06 ≈ **103 V at TJ ≈ 85 °C** (calc). **So never design to the rated IPP; oversize the TVS.**
4. **Pick the biggest body that fits: SMDJ60A (Littelfuse, IPP 31 A) or SMLJ60A (Bourns, IPP 31.0 A), both 3 kW in the SMC/DO-214AB footprint.**
   - Rough linear clamp estimate (calc, an approximation that is not a datasheet curve): Rdyn ≈ (96.8 − 73.7)/31 ≈ 0.75 Ω.
   - A 6.2 A surge, which would take an SMBJ60A to its full 96.8 V, gives ≈ 73.7 + 0.75 × 6.2 ≈ **78 V** in an SMDJ60A.
5. **Use the bidirectional (CA) version at the connector** if the TVS sits before the reverse-polarity element. A unidirectional TVS forward-conducts and shorts a reversed supply. Bourns lists the CA type in the same row as the A type, with the same VBR and VC (for example SMLJ60A and SMLJ60CA) [SMLJ p2]. **Littelfuse SMDJ60CA values were not checked: UNVERIFIED.**

**Stock:**
- SMDJ60A (Littelfuse): LCSC C224081 **0**; Digi-Key stock not shown.
- SMCJ60A: Littelfuse C224057 **799**; Vishay SMCJ60A-E3/57T C1975272 **910**; Bourns SMCJ60A-Q C1517933 **322** (all LCSC).
- Bourns and Vishay lifecycle: **UNVERIFIED** (not read from their product pages).

**Recommendation:** **Littelfuse SMDJ60CA, or Bourns SMLJ60CA, at the input connector**, plus a bulk electrolytic for damping (see the red flags). If 3 kW parts are unavailable, use SMCJ60CA in the same footprint. **No standard 58/60/64 part gives comfortable margin to 100 V.** This is a system-level problem; see §7.

---

## 4. Reverse polarity, inrush and regen on a 21 A bidirectional 60 V bus

### 4.1 Ideal-diode and OR-ing controllers

| Part | VIN operating | Abs max | Reverse-voltage withstand | Blocks reverse current? | Inrush control | Package | Status |
|---|---|---|---|---|---|---|---|
| TI LM74700-Q1 | 3.2–65 V [SNOSD17G p1]; ANODE up to 60 V in ROC [p5 §6.3] | ANODE ±65 V; CATHODE–ANODE −5 to 75 V [p5 §6.1] | −65 V [p1, p5] | **Yes**: ideal diode, reverse blocking < 0.75 µs [p1] | No | SOT-23-6/8, 2.90 × 1.60 mm [p1] | ACTIVE |
| TI LM74800-Q1 / LM74801-Q1 (LM7480-Q1) | 3–65 V [SNOSD95C p1]; A up to 65 V in ROC [p4 §7.3] | A −65 to 70 V [p4 §7.1] | −65 V [p1] | **Yes** (DGATE). "LM74800-Q1 employs reverse current blocking using linear regulation and comparator scheme vs. LM74801-Q1 which supports comparator based scheme" [p1] | HGATE ON/OFF switch, OV cut-off; no dedicated inrush feature on p1 | WSON-12, 3 × 3 mm [p1] | ACTIVE (LM7480-Q1 page; the LM74800-Q1 page returns 404) |
| TI LM74810-Q1 (LM7481-Q1) | 3–65 V [SNOSD98A p1]; A up to 65 V [p4 §6.3] | A −65 to 70 V [p4 §6.1] | −65 V [p1] | **Yes** (−4 mV reverse threshold, 0.5 µs) [p1] | HGATE ON/OFF, OV [p1] | WSON-12, 3 × 3 mm [p1] | ACTIVE (LM7481-Q1 page; the LM74810-Q1 page returns 404) |
| TI LM5050-1 | 5–75 V (IN, OUT, VS) [SNVS629F p4 §6.4] | IN, OUT, GATE, VS −0.3 to 100 V [p4 §6.1]; "100-V Transient Capability" [p1] | **None**: IN min −0.3 V [p4] (OR-ing controller, not reverse-polarity protection) | **Yes**: "turn off the FET when current flows in the reverse direction", 50 ns [p1] | No | SOT-6 (thin SOT-23-6), 2.90 × 1.60 mm [p1] | ACTIVE |
| TI **LM74930-Q1** (exists) | 4–65 V [SNOSDF6 p1]; A up to 65 V [p5 §6.3] | A −65 to 70 V [p5 §6.1] | −65 V [p1] | **Selectable**: "MODE pin to allow bi-directional current flow (MODE=Low)" [p1]; "pulling MODE pin to ground" disables DGATE reverse blocking while OV/UV/OC protection stays active [p22 §7.3.9] | Circuit breaker with adjustable OC/SCP, IMON [p1] | VQFN-24, 4 × 4 mm [p1] | ACTIVE |
| ADI LTC4359 | 4–80 V **UNVERIFIED** (Digi-Key "Voltage - Supply") | **UNVERIFIED** | **UNVERIFIED** | Yes by function (ideal diode / OR controller), **UNVERIFIED** detail | **UNVERIFIED** | 8-MSOP (Digi-Key, IMS8) | **UNVERIFIED**; Digi-Key "Active", LTC4359IMS8#PBF **3,974** |
| ADI LTC4376 | Digi-Key lists **4–40 V**, internal switch, 7 A, 16-DFN (5×4): **UNVERIFIED**. If correct, **it does not meet the 80–100 V requirement** | **UNVERIFIED** | **UNVERIFIED** ("with reverse input" in Digi-Key description) | Yes by function, **UNVERIFIED** | **UNVERIFIED** | 16-DFN 5×4 (Digi-Key) | **UNVERIFIED**; Digi-Key "Active", IDHD **0** (73 due 31-Dec-2026); LCSC HDHD C688421 **4** |
| ADI LTC4364 (surge stopper with ideal diode) | "Voltage - Working 4 ~ 80V" **UNVERIFIED** (Digi-Key) | **UNVERIFIED** | **UNVERIFIED** | Ideal-diode function implies yes: **UNVERIFIED** | Surge stopper (Digi-Key category) **UNVERIFIED** | 16-MSOP (Digi-Key, CMS-2) | **UNVERIFIED**; Digi-Key "Active", LTC4364CMS-2#PBF **79** |
| ADI LTC4368 | **UNVERIFIED** (Digi-Key lists no voltage) | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** | 10-DFN 3×3 (Digi-Key, CDD-1) | **UNVERIFIED**; Digi-Key "Active", LTC4368CDD-1#PBF **260** |

Every TI ideal-diode controller above, other than the LM5050-1 (which has no reverse-polarity capability at all), is a **65 V operating / 70 V abs max** device. **None meets the ≥ 80–100 V requirement**, and none survives the ~97 V clamp of a SMxJ60A TVS.

### 4.2 Hot-swap controllers

| Part | VIN operating | Abs max | Reverse withstand | Regen (reverse current) | Inrush | Package | Status / stock |
|---|---|---|---|---|---|---|---|
| TI LM5069 | 9–80 V [SNVS452G p4 §7.3] | VIN, SENSE, OUT, GATE, UVLO 100 V; VIN to SENSE ±0.3 V [p4 §7.1] | **None**: VIN min −0.3 V [p4] | The datasheet has **no reverse-current specification** (text search found none). The circuit breaker and current limit sense forward current. An enhanced MOSFET channel conducts both ways, but how the LM5069 behaves with sustained reverse current is **UNVERIFIED** | Yes: in-rush limit plus programmable FET power limit (SOA) [p1] | VSSOP-10, 3 × 3 mm [p1] | ACTIVE; Digi-Key LM5069MM-1/NOPB **0** (1,000 due 28-Jan-2027) |
| TI LM5066I | 10–80 V [SNVS950C p5 §7.3] | 100 V continuous (VIN, VIN_K, GATE, UVLO/EN, SENSE, PGD, OUT) [p5 §7.1; p1] | None: −0.3 V [p5] | as LM5069, **UNVERIFIED** | Yes, FET SOA protection, PMBus telemetry [p1] | **HTSSOP-28 (PWP), 9.70 × 4.40 mm** [p1]: large for a 60 mm board | ACTIVE |
| ADI LTC4282 | Digi-Key: 2.9–33 V **UNVERIFIED**. If correct, it is unsuitable for 60 V | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** | 32-QFN 5×5 (Digi-Key) | Digi-Key: LTC4282IUH#PBF **Obsolete**; substitute LTC4282AUH#PBF 1,676 in stock |
| ADI LTC4284 | **UNVERIFIED** (no Digi-Key part shown; analog.com blocked) | — | — | — | — | — | **UNVERIFIED** |

### 4.3 Other parts found (TI, all ACTIVE)

| Part | VIN operating | Abs max | Reverse withstand | Bidirectional? | Inrush / protection | Package |
|---|---|---|---|---|---|---|
| **TI TPS4800-Q1 (TPS48000-Q1)** smart high-side driver | **3.5–95 V** [SLUSEZ1B p5 §5.3] | **VS, CS+, CS−, SRC −65 to 100 V**; PU/PD/BST −65 to 112 V [p5 §5.1] | "**tolerant to reverse polarity voltages down to −65V both on input and output**" [p20 §7.3.5] | Drives back-to-back FETs (typical app Q1/Q2 with common SRC [p1]; "back-to-back FETs driving topologies" [p20 §7.3.7]). With both FETs on, the channel conducts both ways (circuit physics, not a datasheet statement) | Gate slew-rate (R1, R2, C1) inrush limiting [p15 §7.3.2]; adjustable short-circuit protection via Rsense or MOSFET VDS sensing [p16 §7.3.3]; UVLO/OV [p12 §7.1]; 46 µA IQ [p1] | DGX VSSOP-19, 5.1 × 3.0 mm [p1] |
| TI TPS4811-Q1 (TPS48110/TPS48111) | 3.5–80 V [SLUSEE5E p1]; VS 0–80 V ROC [p7 §6.2] | VS, CS± 100 V; **VS min −1 V**; SRC −30 V [p7 §6.1] | **Output** only, down to −30 V [p1]. **No input reverse-polarity rating** | back-to-back FETs [p1] | Two-level OC, precharge driver (TPS48111) for capacitive loads [p1] | VSSOP-19, 5.10 × 3.00 mm [p1] |
| TI LM74502 / LM74502H | 3.2–65 V [SNOSDE5A p1]; VS ±60 V ROC [p4 §6.3] | VS ±65 V [p4 §6.1] | −65 V [p1] | **Yes**: "does not have reverse current blocking and is suitable for input reverse polarity protection only" [p1] | OV/UV, gate drive; slow-gate H variant [p1] | SOT-23-8, 2.90 × 1.60 mm [p1] |

Stock: TPS48000QDGXRQ1 Digi-Key **7,410** (Active); LCSC C43131315 **352**. LM74930QRGERQ1 Digi-Key **3,451**.

### 4.4 Simple alternative: one N-MOSFET in the negative return (low side)
- **Topology.** The FET source goes to the supply's negative terminal and the drain to board GND. The gate is fed from +BUS through a resistor, with a Zener from gate to source to clamp VGS (VGS limit ±20 V for the FET below).
- **Correct polarity:** the body diode conducts first, then VGS rises and the channel turns on. A MOSFET channel conducts in both directions, so **regen current flows back to the source.**
- **Reversed supply:** VGS is negative, the channel is off and the body diode is reverse-biased, so the FET blocks up to its VDS rating (**100 V**, not 65 V).
- **Pros:** fewest parts, one FET (lowest conduction loss), no IC whose rating is limited to 65 V, and a gate RC gives soft start.
- **Cons:**
  - Board GND sits I × R above the source negative: 21 A × 2.24 mΩ = **47 mV** (calc).
  - **Any other ground connection** (cable shield, brake, a shared ground with the neighbouring joint) bypasses the FET and defeats the protection.
  - There is no electronic overcurrent trip (a fuse is needed).
  - Example gate bias (calc): a 47 kΩ resistor with a 12 V Zener at 60 V dissipates (60 − 12)²/47 kΩ ≈ 49 mW.

### 4.5 Recommended approach and MOSFET

**Recommended for Rev A: TPS48000-Q1 driving two back-to-back (common-source) 100 V N-FETs in the + rail. Fallback: the single low-side FET of §4.4.**
- **Why TPS48000-Q1:**
  - It is the only controller I could verify with **100 V abs max** and a **95 V** operating limit. Everything else verified is 65–80 V.
  - Its **−65 V** reverse-polarity rating is above the 60 V maximum.
  - With both FETs on, current flows both ways, so **regen returns to the source**. With both off, the opposing body diodes block both directions.
  - It adds gate-slew inrush control, short-circuit protection with a fault flag, and keeps one continuous ground.
- **Conditions:**
  1. **Set OV above the highest regen bus voltage, or do not use OV to open the path.** If the switch opens while the motor is regenerating, the regen current has nowhere to go and the DC-link voltage spikes toward the GaN 100 V limit.
  2. The −65 V rating leaves only 5 V of margin against a reversed 60 V source.
  3. Back-to-back means **two** FETs in series, so twice the conduction loss (see below).
- **Why not the alternatives:**
  - The LM74930-Q1 has the right feature (MODE = Low gives bidirectional current) but is a 65 V operating / 70 V abs max part [SNOSDF6 p5]. **It violates the 100 V rule.**
  - LM74700 / LM7480x / LM7481x / LM5050-1 / LTC4359 all block reverse current, **which would block regen.**
  - LM5069 / LM5066I provide inrush control but no reverse-polarity protection.

**MOSFET: Infineon ISC022N10NM6 (OptiMOS 6, 100 V, SuperSO8 5 × 6 mm)**

| Parameter | Value | Source |
|---|---|---|
| VDS | 100 V; V(BR)DSS ≥ 100 V at ID = 1 mA | [Rev. 2.1 p1 Table 1; p4 Table 4] |
| RDS(on) at VGS = 10 V, ID = 50 A | typ 1.8 mΩ, **max 2.24 mΩ** | [p4 Table 4] |
| RDS(on) at VGS = 8 V, ID = 25 A | typ 2.2 mΩ, max 2.7 mΩ | [p4 Table 4] |
| VGS | −20 to +20 V | [p3 Table 2] |
| ID | 230 A (product page / Table 1 p1); 163 A at TC = 100 °C | [p1 Table 1; p3 Table 2] |
| Package | PG-TSON-8 ("SuperSO8 5x6", product page) | [p1] |
| SOA | **Diagram 3, p6**: check it against inrush energy | [p6] |
| Lifecycle | "Active and preferred" | infineon.com/part/ISC022N10NM6 |
| Stock | Infineon store 4,064 at $6.73 (1 pc); Digi-Key ISC022N10NM6ATMA1 **4,064**, Active; LCSC C6061656 **1,383** | — |

The TPS48000-Q1 has an "integrated 11V charge pump" [SLUSEZ1B p1], so VGS ≈ 11 V. That is above the 10 V RDS(on) test point, so the 2.24 mΩ max applies.

**Conduction loss and inrush (calc, at the 25 °C maximum RDS(on)):**
- One FET at 21 A: 21² × 2.24 mΩ = **0.99 W**. Back-to-back pair: **1.98 W**.
- The hot RDS(on) multiplier comes from the normalised-RDS(on)-vs-TJ diagram [p8]. Its value is **UNVERIFIED** (I could not read numbers off the plotted curve). Expect noticeably more when hot.
- Inrush example (assumed 200 µF bus, 60 V, 10 ms ramp): I = C·dV/dt ≈ **1.2 A**. Energy dissipated in the FET ≈ ½CV² = **0.36 J**. Check this against SOA Diagram 3 [p6].

---

## 5. Temperature sensing

### 5.1 On-board 10 kΩ NTC (0402 / 0603)

| Part | Size | R25 / tol. | B25/50 / tol. | B25/85 (ref.) | Op. temp. | Lifecycle (mfr page) | Stock |
|---|---|---|---|---|---|---|---|
| Murata NCP15XH103F03RC | 0402 (1.0 × 0.5 mm) | 10 kΩ ±1 % | 3380 K ±1 % | 3434 K | −40 to 125 °C | **NRND, "Last Time Order Due / End of Production"**; alternative NCU15XH103F60RC | — |
| **Murata NCU15XH103F60RC** | 0402 | 10 kΩ ±1 % | 3380 K ±1 % | 3434 K (B25/100 3455 K) | **−55 to 125 °C** | **Recommended / In Production** | Digi-Key **63,025**; LCSC C237326 **63,350** |
| Murata NCP18XH103F03RB | 0603 | 10 kΩ ±1 % | 3380 K ±1 % | 3434 K | −40 to 125 °C | **NRND, Last Time Order**; alternative NCU18XH103F60RB | — |
| Murata NCU18XH103F60RB | 0603 (1.6 × 0.8 mm) | 10 kΩ ±1 % | 3380 K ±1 % | 3434 K | −55 to 125 °C | Recommended / In Production | Digi-Key not shown |
| TDK NTCG103JF103FT1 | 0402 (1.00 × 0.50 mm) | 10 kΩ ±1 % | 3380 K typ, tol. ±1 % | 3435 K (B25/100 3453 K) | max 125 °C | **Production** | Digi-Key not shown |

Sources: pim.murata.com part pages and product.tdk.com part page, read 2026-12-06. Murata shared data for all four parts: max voltage 5 V, max operating current 0.1 mA at 25 °C, dissipation constant 1 mW/°C. TDK data: max power 100 mW, permissive operating current 310 µA, dissipation constant 1 mW/°C.

**Recommendation: Murata NCU15XH103F60RC (0402) or NCU18XH103F60RB (0603).** **The NCP15XH103/NCP18XH103 parts named in the brief are NRND (last-time-buy) and should not go into a new design.**

Worked example (calc): at 100 °C, R ≈ 10 k × exp[3455 × (1/373.15 − 1/298.15)] ≈ **0.97 kΩ**.

### 5.2 Sensors commonly embedded in motor windings (brief)

| Sensor | Characteristic | Source |
|---|---|---|
| 10 kΩ NTC | Exponential negative TC with high sensitivity near 25 °C and poor resolution when hot. Winding NTCs are motor-vendor parts, so their B-value and tolerance are **UNVERIFIED** without the motor's datasheet. The SMD values above (B25/50 3380 K) are only a reference | — |
| PT1000 (platinum RTD) | R0 = 1000 Ω at 0 °C, TCR +3850 ppm/K, IEC 60751. Callendar–Van Dusen: RT = R0(1 + A·T + B·T²) for T ≥ 0 °C, with A = 3.9083 × 10⁻³ °C⁻¹ and B = −5.775 × 10⁻⁷ °C⁻². Class F0.3: ±(0.30 + 0.005·\|T\|) °C; F0.6: ±(0.60 + 0.010·\|T\|) °C. Example (calc): R(100 °C) ≈ **1385 Ω**; F0.3 at 100 °C = **±0.8 °C** | Vishay PTS, Doc 28762 rev. 25-Feb-2025, p1 table, p3 equations and tolerance classes |
| KTY84/130 (silicon PTC) | R100 = 970–1030 Ω at 100 °C with Isen = 2 mA; TC 0.61 %/K typ; R25/R100 = 0.595–0.611; R250/R100 = 2.111–2.221; Tamb −40 to +300 °C; Isen(cont) max 10 mA (25 °C) / 2 mA; **polarised** (cathode/anode), SOD68 glass package | NXP KTY84 series Rev. 06, 8 May 2008, p1 Table 1, p2 Tables 2 and 5, p3 Table 6. **Lifecycle UNVERIFIED** (NXP product page returns 404) |

Interface note (engineering, not from a datasheet): a winding sensor sits next to phase conductors switching at GaN edge rates. Its leads need RC filtering and ESD/TVS protection at the MCU ADC. The insulation between sensor and winding is the motor's responsibility; confirm it with the motor vendor.

---

## 6. Everything UNVERIFIED (and why)
- **All ADI parts** (LT8631, LTC7103, MAX17760/MAX17761, LTC4359, LTC4376, LTC4364, LTC4368, LTC4282, LTC4284): analog.com blocked (403/timeouts) on 2026-12-06. The numbers shown are Digi-Key parametric data only. ADI lifecycle is also unverified.
- **MPS MP9487** datasheet values (abs max, fsw, package): the PDF could not be retrieved. Only the product page was read: 4.5–100 V, 1 A, 3.5 A switch limit, Active, non-synchronous.
- **Littelfuse SMDJ60CA** values (the CA variant was not opened). **Bourns and Vishay TVS lifecycle.** **No SMDJ series found** at Vishay or Bourns.
- **LM5069 / LM5066I behaviour with sustained reverse (regen) current:** not specified in the datasheets.
- **TPS48000-Q1 behaviour with sustained reverse current through the back-to-back FETs:** not specified. That the channel conducts both ways is circuit physics.
- **ISC022N10NM6 hot RDS(on) multiplier and SOA margin:** the values are on plots (p6, p8) and were not extracted.
- **KTY84/130 lifecycle** (NXP page 404). **Winding NTC B-value** (depends on the motor vendor).
- **Assumptions in the calculations:** 90 % efficiency of the 3.3 V buck; a 200 µF / 10 ms inrush example; TVS clamp tempco equal to the VBR tempco; a linear TVS clamp model.

## 7. Red flags
1. **The 100 V margin is thin and does not cover hot-plug surges.**
   - A SMxJ60A clamps at 96.8 V at rated IPP at 25 °C (3.2 V below the LMG2100/LM5164 100 V ratings), and higher when hot.
   - Hot-plugging a 60 V cable onto low-ESR ceramics can ring toward about 2 × VBUS. That is a general LC result, not a datasheet value.
   - **Use a 3 kW TVS, add a damped bulk electrolytic at the input, and keep connector-to-TVS inductance small.**
2. **A TVS is not a regen clamp.** If the source cannot absorb regen energy (a PSU that cannot sink current, or an open protection switch), the bus pumps up. You need a brake chopper or an active OV clamp, plus firmware limits. **Never let the protection switch's OV function open during regen.**
3. **Every verified TI ideal-diode controller is 65 V-class** (70 V abs max). They are below the 100 V rule and would be destroyed at the TVS clamp voltage. They also block regen, except the LM74930-Q1 with MODE = Low, which is still 65 V-class.
4. **Murata NCP15XH103F03RC and NCP18XH103F03RB are NRND / last-time-order.** Use NCU15XH103F60RC or NCU18XH103F60RB.
5. **Stock:**
   - LM5164, LM5169 and LM5163 have **0 at Digi-Key**; at LCSC only the LM5163 has own stock (3,831). Buy early, or use the shared DDA footprint to substitute.
   - SMDJ60A has 0 at LCSC.
   - LTC4282IUH is Obsolete (Digi-Key). LTC4376 appears to be a 40 V part (Digi-Key, UNVERIFIED).
6. **Back-to-back FET loss:** ≈ 2 W at 21 A even at the 25 °C maximum RDS(on), and more when hot. That is significant on a 60 mm board. The single low-side FET halves this, at the cost of ground-path discipline.
7. **The LMR38010 is an 80 V part** (85 V abs max) and does not meet the requirement.
