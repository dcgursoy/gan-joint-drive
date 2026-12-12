# Phase 4 land patterns, group F: chip passives

Units are mm, in top view, with the origin at the body centre and +x along the part's length. On two-pad parts, pad 1 is at -x.
Two-pad pad centres are computed as x = +/-(gap/2 + pad length/2).
The pad data is in `F_chip_passives.json`. Rendered source pages were working files and are not kept in the repo.

## Summary

| Footprint | Refs | Pad (x by y) | Centres | Gap | >= 0.20? | Body max (x, y, h) | Status |
|---|---|---|---|---|---|---|---|
| R0402 | 80 | 0.50 x 0.60 | +/-0.50 | 0.50 | yes | 1.10 x 0.55 x 0.40 | MANUFACTURER (Yageo) |
| R0603 | 5 | 0.90 x 0.80 | +/-0.85 | 0.80 | yes | 1.70 x 0.90 x 0.55 | MANUFACTURER (Yageo) |
| R0805 | 6 | 0.90 x 1.20 | +/-1.05 | 1.20 | yes | 2.10 x 1.35 x 0.60 | MANUFACTURER (Yageo) |
| R1210 | 1 | 1.00 x 2.40 | +/-1.60 | 2.20 | yes | 3.20 x 2.75 x 0.65 | MANUFACTURER (Yageo) |
| C0402 | 66 | 0.45 x 0.55 | +/-0.425 | 0.40 | yes | 1.20 x 0.70 x 0.70 (envelope) | MANUFACTURER (Murata) |
| C0603 | 19 | 0.70 x 0.80 | +/-0.70 | 0.70 | yes | 1.80 x 1.00 x 1.00 | MANUFACTURER (Murata, Samsung checked) |
| C0805 | 3 | 0.60 x 1.25 | +/-0.90 | 1.20 | yes | 2.20 x 1.45 x 1.45 (envelope) | MANUFACTURER (Murata) |
| C1206 | 2 | 1.10 x 1.70 | +/-1.55 | 2.00 | yes | 3.50 x 1.90 x 1.90 (envelope) | MANUFACTURER (Murata general GRM31, KEMET HV checked) |
| C1210 | 21 | 1.25 x 2.60 | +/-1.575 | 1.90 | yes | 3.60 x 2.80 x 2.70 (envelope) | MANUFACTURER (my compromise between Samsung and TDK) |
| LED0603_WE | 7 | 0.80 x 0.80 | +/-0.80 | 0.80 | yes | 1.70 x 0.90 x 0.80 | MANUFACTURER (Wurth) |
| FB0603_BLM18 | 5 | 0.65 x 0.70 | +/-0.675 | 0.70 | yes | 1.75 x 0.95 x 0.95 | MANUFACTURER (Murata) |
| NTC0402_NCU15 | 1 | 0.45 x 0.50 | +/-0.475 | 0.50 | yes | 1.05 x 0.55 x 0.55 | MANUFACTURER (Murata) |
| RA0804_YC124 | 4 | 0.30 x 0.65 (x8) | x +/-0.25, +/-0.75; y +/-0.575 | 0.20 | exactly at the limit | 2.10 x 1.10 x 0.55 | MANUFACTURER (Yageo) |

The table covers 220 references, DNP parts included (R630-R632, C620, C621).
The smallest pad-to-pad gap in the group is 0.20 mm, between adjacent pads of RA0804_YC124.

## Chip resistors R0402 / R0603 / R0805 / R1210 (symbol RES, pins 1, 2)

**Source:** Yageo, "DATA SHEET CHIP RESISTORS Mounting", V.10, Feb. 13, 2018. The pattern is on p.4: Fig. 4 and Table 1
"Reflow soldering footprint dimensions".
URL: https://yageogroup.com/content/Resource%20Library/Product%20Guide-Catalog/yageo_PYu-R_Mount_10_19050818_343.pdf.
Both the RC_L datasheet (V.14, Nov. 14, 2025, p.6) and the RT datasheet (V.17, Feb. 12, 2026, p.6) refer to this
document for their footprint.

In Fig. 4, A is the outer length, B the gap, C the pad length and D the pad width. The legend says the hatched area is
"solder land / solder paste pattern", which means paste is 1:1 with the land.

| Size | A | B (gap) | C (pad x) | D (pad y) | Check 2C+B=A | Centre = B/2+C/2 |
|---|---|---|---|---|---|---|
| 0402 | 1.5 | 0.5 | 0.5 | 0.6 | 1.5 ok | 0.50 |
| 0603 | 2.6 | 0.8 | 0.9 | 0.8 | 2.6 ok | 0.85 |
| 0805 | 3.0 | 1.2 | 0.9 | 1.2 | 3.0 ok | 1.05 |
| 1210 | 4.2 | 2.2 | 1.0 | 2.4 | 4.2 ok | 1.60 |

**Cross-check:** Vishay D/CRCW e3, doc 20035, rev 14-Apr-2026, p.11 "Recommended solder pad dimensions", reflow.
G is the gap, Y the pad length, X the pad width and Z the outer length.

| Size | G | Y | X | Z |
|---|---|---|---|---|
| 0402 | 0.45 | 0.60 | 0.60 | 1.65 |
| 0603 | 0.75 | 0.75 | 1.00 | 2.25 |
| 0805 | 1.00 | 0.95 | 1.45 | 2.90 |
| 1210 | 1.70 | 1.10 | 2.80 | 3.90 |

- 0402 to 0805 agree within about 0.25 mm. 1210 does not: Vishay's gap is 0.5 mm smaller and its pads are 0.4 mm wider.
  Yageo's pattern is correct for a Yageo RC1210, whose bottom termination I2 is 0.50 +/-0.20.
- **Bodies**, from the RC_L datasheet p.4 Table 1 and the RT datasheet p.4 Table 1:
  - RC0402 is 1.00 +/-0.05 x 0.50 +/-0.05 x 0.35 +/-0.05.
  - RT0402 is 1.00 +/-0.10 x 0.50 +/-0.05 x 0.30 +/-0.05.
  - 0603 is 1.60 +/-0.10 x 0.80 +/-0.10 x 0.45 +/-0.10.
  - 0805 is 2.00 +/-0.10 x 1.25 +/-0.10 x 0.50 +/-0.10.
  - 1210 is 3.10 +/-0.10 x 2.60 +/-0.15 x 0.55 +/-0.10.
- **Ratings:** RC0805 and RT0805 have a maximum working voltage of 150 V (RC_L Table 2 p.5, RT p.5). The board's
  ">=100 V" parts are covered, but the "150 V" parts R217/R218 sit exactly at the rating.
- **Marking:** the parts are unpolarised. 0402 has no marking.

**UNVERIFIED**
- No resistor has an MPN, so the land assumes a Yageo RC or RT part.
- The RC1210 jumper rating (2 A rated, 10 A max) comes from text extraction only.

## MLCC C0402 / C0603 / C0805 / C1206 / C1210 (symbol CAP, pins 1, 2)

**Murata source:** each GRM per-part reference sheet has a section "2. Land Dimensions" on p.27, with "Table 2 Reflow
Soldering Method". In it, a is the gap, b the land length and c the land width.
The table is identical in all five sheets I downloaded: GRM188R72A104KA35, GRM188Z71A106MA73, GRM1885C1H121JA01,
GRM21BR72A104KAC4 and GRM21BR71A106KA73. They are dated Jun.17 to Jun.25, 2026.
URL pattern: https://search.murata.co.jp/Ceramy/image/img/A01X/G101/ENG/<PN>-01A.pdf.
Murata gives its ranges by chip tolerance class. I chose values that fit every class, so one footprint takes any part
of that size.

| Size | Murata ranges (a / b / c) | Chosen a / b / c | Notes |
|---|---|---|---|
| 0402 (GRM15) | within +/-0.10: 0.3-0.5 / 0.35-0.45 / 0.4-0.6; +/-0.15 to 0.20: 0.4-0.6 / 0.4-0.5 / 0.5-0.7 | 0.40 / 0.45 / 0.55 | a and c are also inside Samsung's 1005 ranges; b is below Samsung's 0.49 minimum |
| 0603 (GRM18) | within +/-0.10: 0.6-0.8 / 0.6-0.7 / 0.6-0.8; +/-0.15 to 0.20: 0.7-0.9 / 0.7-0.8 / 0.8-1.0 | 0.70 / 0.70 / 0.80 | The only values that fit both classes. Samsung 1608 +/-0.10 (CL10B103KC8NNNC specsheet p.33) is 0.63-0.73 / 0.71-0.81 / 0.80-0.90, so b is 0.01 short |
| 0805 (GRM21) | +/-0.10: 1.2 / 0.6 / 1.25; +/-0.15: 1.2 / 0.6-0.8 / 1.2-1.4; +/-0.20: 1.0-1.4 / 0.6-0.8 / 1.2-1.4 | 1.20 / 0.60 / 1.25 | Fits all three classes. Samsung 2012 is much longer (b 0.88-0.98) |
| 1206 (GRM31) | within +/-0.20: 1.8-2.0 / 0.9-1.2 / 1.5-1.7; +/-0.30: 1.9-2.1 / 1.0-1.3 / 1.7-1.9 | 2.00 / 1.10 / 1.70 | KEMET HV 1206 Level B: C 1.50 (centre to pad centre), Y 1.15, X 1.80, which gives a 1.85 gap |
| 1210 | see below | 1.90 / 1.25 / 2.60 | compromise |

**Named parts: bodies and maximum thickness**

| MPN | L x W x T | T max |
|---|---|---|
| GRM188R72A104KA35D | 1.6 +/-0.1 x 0.8 +/-0.1 x 0.8 +/-0.1 | 0.90 |
| GRM1885C1H121JA01D | 1.6 +/-0.1 x 0.8 +/-0.1 x 0.8 +/-0.1 | 0.90 |
| GRM188Z71A106MA73D | 1.6 +/-0.2 x 0.8 +/-0.2 x 0.8 +/-0.2 | 1.00 |
| Samsung CL10B103KC8NNNC (spec issued DEC.29.2025, p.1) | 1.60 +/-0.10 x 0.80 +/-0.10 x 0.80 +/-0.10 | 0.90 |
| Samsung CL32B475KCIZNWE (spec issued SEP.06.2023, p.1) | 3.20 +/-0.30 x 2.50 +/-0.20 x 2.00 +/-0.20, BW 0.60 +/-0.30 | 2.20 |
| TDK CGA6N3X7R2A225K230AB (TDK Product Center page) | 3.20 +/-0.40 x 2.50 +/-0.30 x 2.30 +/-0.20, B 0.20 min | 2.50 |
| GRM21BR71A106KA73 (stands in for the 10 uF 0805) | 2.0 +/-0.15 x 1.25 +/-0.15 x 1.25 +/-0.15 | 1.40 |
| KEMET C1206C102KGRACTU (candidate for the 1 nF 2 kV 1206) | 3.20 +/-0.20 x 1.60 +/-0.20, code EF 1.20 +/-0.15 | 1.35 |

**Maximum thickness per size, taking the thickest plausible part:**
- 0402: 0.70 mm. This is an envelope from Murata's GRM15 +/-0.20 class, because no 0402 has an MPN.
- 0603: 1.00 mm (GRM188Z71A106MA73).
- 0805: 1.45 mm. This is an envelope from the GRM21 +/-0.20 class.
- 1206: 1.90 mm. This is an envelope from KEMET's HV 1206 code EJ, 1.70 +/-0.20. The KEMET candidate itself is 1.35 mm.
- 1210: 2.70 mm. This allows for C610, a 22 uF 16 V part with no MPN that is typically T 2.5 +/-0.2. Of the named
  parts, the TDK is the thickest at 2.50 mm.

**1210: the two makers' land patterns and the proposal**
- **Samsung:** specsheet p.33 "5-4 Land Dimension, Reflow Footprint", 3225 +/-0.30 (CL32B475KCIZNWE has L +/-0.30).
  The gap a is 1.69-1.81, the land length b is 1.32-1.44, the land width c is 2.74-2.86, and a+2b is 4.33-4.69.
- **TDK:** the product page gives "Recommended Land Pattern". PA (the gap) is 2.00-2.40, PB (the land length) is
  1.00-1.20 and PC (the land width) is 1.90-2.50. The figure was checked on screen.
- **Overlap:** none on any dimension. Murata GRM32 (2.0-2.4 / 1.0-1.2 / 1.8-2.3) agrees with TDK.
- **Proposal:** take the midpoint between the nearest edges of the two ranges.
  - a = (1.81+2.00)/2 = 1.905, rounded to 1.90.
  - b = (1.20+1.32)/2 = 1.26, rounded to 1.25.
  - c = (2.50+2.74)/2 = 2.62, rounded to 2.60.
  - The outer length is 4.40, which fits both makers' outer limits.
- **Termination check:**
  - Samsung: the terminations span x = 0.85 to 1.75 and the pad spans x = 0.95 to 2.20, so the toe is at least 0.45.
  - TDK: the terminations end between x = 1.40 and 1.80, so the toe is at least 0.40.

**Mask:** Murata's figure shows a copper-defined land inside the solder-resist opening.

**UNVERIFIED**
- No 0402 or 0805 capacitor has an MPN, and only 0603/1210 parts are named.
- **Murata 1206 high-voltage land: not obtained.**
  - Murata's mid/high-voltage reference sheets ("W" control code) return 404, and the pim.murata.com page did not
    render.
  - The C1206 land therefore uses Murata's general GRM31 table and is cross-checked against KEMET's HV datasheet:
    "High Voltage X7R ... C1010" (2026-03-03), p.9 Table 3, https://yageogroup.com/download/datasheet/C1206C102KGRACTU.
  - Murata does not appear to make 1 nF / 2 kV / X7R in 1206. Its 1 nF 2 kV is GR442QR73D102KW01, an 1808. I could
    not confirm this with Murata's parametric search.
- C605 (8.2 nF 250 V 0805): I could not see a Murata HV land table.
- The TDK specification PDF returned 403, so the TDK land values come from the TDK web page.

**Flag:** C426/C428 are 2 kV parts with a 2.00 mm gap. KEMET p.23 recommends three things:
- conformal coating for ratings of 1500 V and above,
- a 1 mm PCB slit under MLCCs of 1206 and larger,
- no solder resist under the part when there is no slit.

## LED0603_WE: Wurth 150060GS75000 (symbol LED, 1=K, 2=A)

**Source:** Wurth Elektronik, "WL-SMCW SMT Mono-color Chip LED Waterclear", revision 002.009, 2019-02-26, p.1.
URL: https://www.we-online.com/components/products/datasheet/150060GS75000.pdf. Curl got a 403, so I fetched it with
the scripted fetches tool.

| Item | Value |
|---|---|
| Recommended land | outer 2.4, gap 0.8, pad width 0.8, so pad length is (2.4-0.8)/2 = 0.8 and centres are +/-0.80 |
| Body | 1.6 +/-0.1 x 0.8 +/-0.1; substrate 0.3 +/-0.1; total height 0.7 +/-0.1 (0.8 max) |
| Polarity | The schematic shows 1 as "-" and 2 as "+". The bottom view has a triangle pointing to terminal 1. The top view has a dark "Polarity Mark" corner at the terminal-1 end. So pad 1 is the cathode at -x, which matches symbol LED 1=K, 2=A |

**UNVERIFIED:** the other six LEDs (red, green, yellow) have no MPN. They are assumed to share this package.

## FB0603_BLM18: Murata BLM18EG221SN1D and BLM18KG601SN1D (symbol FB)

**Sources:**
- BLM18EG: JENF243A_0021U-01. Land on p.7 §12.1, dimensions on p.2 §5.
  https://pim.murata.com/asset/pim4/ferriteBeadInductortypefilter/ENFA0021_PDF_FERRITEBEADINDUCTORTYPEFILTER
- BLM18KG: JENF243A_0003AN-01. Land on p.10 §12.1, dimensions on p.5 §5, rating table on p.2.
  https://pim.murata.com/asset/pim4/ferriteBeadInductortypefilter/ENFA0003_PDF_FERRITEBEADINDUCTORTYPEFILTER

**Land and body**
- The reflow land is the same for both parts: a 0.7 (gap), b 2.0 (outer) and c 0.7 (width).
  That gives a pad length of (2.0-0.7)/2 = 0.65 and centres at +/-0.675.
- The body is 1.6 +/-0.15 x 0.8 +/-0.15, with T 0.8 +/-0.15 (0.95 max) for SN1 types.
- The parts have no polarity and no marking.
- BLM18K note: the feed trace width d should be 0.7 mm at 70 um copper for 0.5-2.5 A. The KG601 is rated 1.3 A and the
  EG221 2 A. Where d is larger than c, the extra copper goes under solder resist.

## NTC0402_NCU15: Murata NCU15XH103F60RC (symbol NTC)

**Source:** Murata, NTC Thermistor Specification "109_NCU15series", Document No. JEWB01BR-3800O. The land is on p.21
"(2) Recommended Land Pattern", with the same values on p.9. Dimensions are on p.8 §3, and the part is listed on p.3.
URL: https://pim.murata.com/asset/pim4/ntcForTemperatureSensor/SPEC_NCU15_PDF_NTCFORTEMPERATURESENSOR.

**Land and body**
- Murata's reflow ranges are a (gap) 0.4-0.6, b (land length) 0.4-0.5 and c (width) 0.5.
- I chose a = 0.50 and b = 0.45, which gives centres at +/-0.475.
- The body is 1.0 +/-0.05 x 0.5 +/-0.05 x T 0.5 +/-0.05.
- It is unpolarised and has no marking. Murata recommends a solder paste thickness of 150 um.

## RA0804_YC124: Yageo YC124-JR-0710KL (symbol RES_ARRAY4)

**Sources:**
- Land: Yageo Mounting V.10, p.5 Fig. 5 and Table 3, row "4 x 0402 (8P4R) YC/TC 124". A is the row gap (0.50 +/-0.10),
  B the pad width (0.30 +/-0.05), F the outer length (1.80 +/-0.20) and P the pitch (0.50 +/-0.05).
- Outline: "ARRAY CHIP RESISTORS YC/TC" V.11, Sep. 25, 2025, p.5 Fig. 11/12 and p.6 Table 1.
  https://yageogroup.com/content/datasheet/asset/file/PYU-YC_TC_GROUP_51_ROHS_L

**Derived pad geometry**
- Pad length is (F-A)/2 = 0.65.
- Row centre y is A/2 + 0.65/2 = 0.575.
- Pad x positions are (-1.5, -0.5, 0.5, 1.5) x P, which gives +/-0.75 and +/-0.25.
- Paste is 1:1 with the land, per the Fig. 5 legend.

**Body:** L 2.00 +/-0.10 x W2 1.00 +/-0.10 x T 0.45 +/-0.10 (0.55 max). There is no pin-1 mark; the marking is a value
code only.

**Pin numbering:** pads 1-4 run left to right along the bottom (-y) row. Pads 8-5 run left to right along the top row,
so 8 sits opposite 1.

**FLAG: pin numbering differs from Yageo's drawing.**
- Yageo's Fig. 11 equivalent circuit for YC104/124/164/324 numbers 5-8 in the same direction as 1-4. That puts 5 above
  1, so R1 runs from 1 to 5.
- The board symbol RES_ARRAY4 pairs 1-8, 2-7, 3-6 and 4-5. This footprint follows the symbol, so connectivity is
  correct, but the pad numbers do not match Yageo's figure.
- Do not renumber the footprint to Yageo's scheme on its own. RN404 leaves pins 4 and 5 unconnected, so Yageo's
  numbering would hang a GPIO pull-down on the floating pin.

**FLAG:** the gap between adjacent pads is 0.50 - 0.30 = 0.20 mm. That meets the 0.15 mm minimum but is exactly at the
0.20 mm solder-mask-bridge limit. A mask web is only possible with almost no mask expansion. Otherwise, relieve each row
of four as one opening.
