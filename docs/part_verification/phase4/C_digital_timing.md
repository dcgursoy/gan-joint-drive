# Phase 4 land patterns: group C_digital_timing (compiled 2026-12-06)

Pad tables: `C_digital_timing.json` (same folder). Conventions: mm, top view, origin = body centre,
+x right, +y up, manufacturer drawing orientation kept. Pad names = schematic symbol pin numbers
(all six footprints checked against `symbol_pins.txt`: no missing or extra pads).

Working files (rendered pages, scripts, downloads) are in the session scratchpad
`...\scratchpad\p4\C_digital_timing\` (`img\`, `scripts\build.py`, `dl\`).

| Ref | Footprint | Status | Min pad gap |
|---|---|---|---|
| U301 | ST_LQFP48_7x7mm_P0.5mm | MANUFACTURER | 0.20 mm |
| U401 | MCHP_R4X_VQFN64_9x9mm_P0.5mm_EP6.1x6.1mm | MANUFACTURER | 0.20 mm |
| U402 | MCHP_OT_SOT-23-5 | MANUFACTURER | 0.35 mm |
| U501 | AMS_TSSOP-14_4.4x5.0mm_P0.65mm_IPC7351B | DERIVED (UNVERIFIED source) | 0.25 mm |
| Y401 | SITIME_PQFN-4_2.0x1.6mm | MANUFACTURER | 0.40 mm |
| Y301 | NDK_NX2016SA_2.0x1.6mm | MANUFACTURER | 0.30 mm |

---

## 1. U301 STM32G474CET6, LQFP48 7 x 7 mm

**Source:** ST DS12288 Rev 6 (November 2021), https://www.st.com/resource/en/datasheet/stm32g474ce.pdf
(downloaded today, 236 pages).
- Land pattern: p.208, Figure 60 "LQFP48 - Recommended footprint" (ai14911d).
- Outline: p.206, Figure 59 (5B_ME_V2), and p.207, Table 114.
- Marking: p.209, Figure 61.

| Item | Value (Fig 60 / Table 114) |
|---|---|
| Pad | 0.30 x 1.20 mm, pitch 0.50, gap 0.20 |
| Toe-to-toe / heel-to-heel | 9.70 / 7.30 (9.70 - 2 x 1.20 = 7.30, consistent) |
| Row extent | 5.80 = 11 x 0.50 + 0.30 |
| Body D1 = E1 | 6.80 / 7.00 / 7.20 (min / nom / max) |
| Lead span D = E | 8.80 / 9.00 / 9.20 |
| Height A | 1.60 max |
| b / L | 0.17-0.27 / 0.45-0.75 |

**Pad coordinates.** Row centre = (9.70 + 7.30) / 4 = 4.25.
- Along each row: offset = -2.75 + 0.50 x index, with index 0..11.
- Pins 1-12 (bottom row): y = -4.25, x from -2.75 to +2.75, pads 0.30 (x) x 1.20 (y).
- Pins 13-24 (right column): x = +4.25, y from -2.75 upward.
- Pins 25-36 (top row): run right to left.
- Pins 37-48 (left column): run top to bottom.
- Pin 1 is at (-2.75, -4.25). The package has a pin-1 dimple in the body corner next to pins 1 and 48.

**Paste / mask / vias:** none given by ST.

**Fab check:**
- Adjacent gap is 0.20 mm. It passes the 0.15 mm copper rule and sits exactly at the 0.20 mm solder-mask-bridge limit, with no margin.
- Corner gap (pin 1 to pin 48) is 1.06 mm.

## 2. U401 LAN9252I/ML, 64-pin VQFN 9 x 9 x 0.9 mm, 6 x 6 mm EP

**Source:** Microchip DS00001909C (revision table 04-09-24, (c) 2024),
https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/LAN9252-Data-Sheet-DS00001909.pdf
- Land pattern: p.324, Figure 19-3, Microchip drawing **C04-19444 A** "Recommended Land Pattern".
- Outline: p.322-323, Figures 19-1 and 19-2, **C04-17444 Rev A** ("64-Lead VQFN (R4X) 9x9x0.9 mm, 6x6 mm EP").
- Ordering: p.330, "ML = 64-pin QFN".
- Cross-check: the first-release DS00001909A (2015, https://ww1.microchip.com/downloads/en/DeviceDoc/00001909A.pdf), p.323, gives the same body, EP (5.90/6.00/6.10), b, L and e. The DS-C "updated package diagrams" did not change these dimensions. DS-A has no land pattern.

| Land pattern (C04-19444 A) | Value | Package (C04-17444) | Value |
|---|---|---|---|
| E pitch | 0.50 BSC | D = E | 9.00 BSC |
| C1 = C2 (pad centre to centre across) | 8.90 | D2 = E2 (EP) | 5.90 / 6.00 / 6.10 |
| X1 x Y1 (pad, x64) | 0.30 max x 0.85 max | b | 0.18 / 0.25 / 0.30 |
| X2 = Y2 (centre pad) | 6.10 max | L | 0.30 / 0.40 / 0.50 |
| G1 pad-to-pad (x60) | 0.20 min | K | 1.10 REF |
| G2 pad-to-centre-pad (x64) | 0.20 min | A | 0.80 / 0.90 / 1.00 |
| V via dia / EV via pitch | 0.33 / 1.20 | | |

**Pad coordinates.**
- Row centre = 8.90 / 2 = 4.45. Pads are 0.85 long (radial) by 0.30 wide.
- Along each row: offset = 3.75 - 0.50 x index, with index 0..15.
- Pins 1-16 (left column): x = -4.45, y from +3.75 down to -3.75.
- Pins 17-32 (bottom row): left to right.
- Pins 33-48 (right column): bottom to top.
- Pins 49-64 (top row): right to left. Pin 64 is at (-3.75, +4.45).
- Pin 1 is at (-4.45, +3.75), the top of the left column. The package's pin-1 index is in the hatched zone at the top-left corner.
- EP = pad **65** (symbol "VSS(EP)"), 6.10 x 6.10, centred at (0, 0).
- Pads are drawn obround, so they are modelled as "oval".

**Thermal vias (Microchip):**
- Ø0.33 mm at 1.20 mm pitch. The figure shows a 5 x 5 array at x, y = -2.4, -1.2, 0, +1.2, +2.4.
- Note 2: "thermal vias, if used, should be filled or tented".

**Paste / mask:** none given.

**Fab check:**
- Adjacent gap is 0.20 mm: exactly at the mask-bridge limit.
- The corner pairs (1/64, 16/17, 32/33, 48/49) are 0.30 mm apart with obround pads. With rectangular pads they would be 0.18 mm, which is below the 0.20 mm rule.
- Pad-to-EP gap is 0.975 mm.

## 3. U402 24LC32AT-I/OT, SOT-23-5 (Microchip "OT")

**Source:** Microchip DS20001713P ((c) 2002-2023).
- Land pattern: p.31, **C04-2091-OT Rev H**.
- Outline: p.29-30, **C04-091-OT Rev H**.
- Pinout: p.1, "Package Types". Marking: p.13.
- I used the Phase 2 download (MD5 20ffe720...). Microchip's file handler returned HTTP 403 to every URL I tried today, so the exact URL is **UNVERIFIED**.

| Land pattern | Value | Package | Value |
|---|---|---|---|
| E pitch | 0.95 BSC | D x E1 (body) | 2.90 BSC x 1.60 BSC |
| C (row centre to centre) | 2.80 | E (lead span) | 2.80 BSC |
| X x Y (pad) | 0.60 max x 1.10 max | A | 0.90-1.45 |
| G / GX / Z | 1.70 min / 0.35 min / 3.90 max | b / L | 0.20-0.51 / 0.30-0.60 |

**Pad coordinates.**
- Bottom row at y = -1.40: pins 1, 2, 3 at x = -0.95, 0, +0.95.
- Top row at y = +1.40: pin 4 at x = +0.95 and pin 5 at x = -0.95.
- This matches the p.1 pinout: 5 is opposite 1, and 4 is opposite 3.
- Check: C + Y = 3.90 = Z, C - Y = 1.70 = G, 0.95 - 0.60 = 0.35 = GX.
- Pin 1 is at (-0.95, -1.40). There is no marking dot; the drawing hatches the bottom-left quadrant as the index zone.

**Fab check:** minimum gap 0.35 mm. OK.

## 4. U501 AS5047U, TSSOP14 4.4 x 5.0 mm, 0.65 pitch (land pattern DERIVED)

**Source:** ams AS5047U datasheet [v1-01] 2020-Dec-16, a legacy ams document now published by Infineon.
- URL: https://www.infineon.com/row/public/documents/24/49/infineon-as5047u-datasheet-en.pdf, which redirects to .../assets/row/public/documents/30/49/...
- Outline: printed p.45 (PDF p.47), Figure 62.
- Marking: Figure 63. Hall position: Figure 65.
- Ordering: Figure 66 (AS5047U-HTSM 7" reel, AS5047U-HTST 13" reel).
- **No land pattern** exists in this datasheet, or in the Infineon AS5147U/AS5247U datasheet V1.00, which uses the same TSSOP14 outline.

| Fig 62 | min | nom | max |
|---|---|---|---|
| D (body, x) | 4.90 | 5.00 | 5.10 |
| E1 (body, y) | 4.30 | 4.40 | 4.50 |
| E (tip span) | | 6.40 BSC | |
| e | | 0.65 BSC | |
| b | 0.19 | | 0.30 |
| L (foot) | 0.45 | 0.60 | 0.75 |
| A | | | 1.20 |
| ddd (tip profile, per row) | | 0.20 | |

**IPC-7351B nominal (density B) derivation.** Gull-wing, pitch > 0.625 mm: JT = 0.35, JH = 0.35, JS = 0.03; F = 0.05, P = 0.025.

Inputs:
- Tip span: E is BSC, so L = 6.40 ± 0.20 → Lmin 6.20, Lmax 6.60, CL = 0.40. The ±0.20 comes from the 0.20 tip profile tolerance (ddd).
- Foot: T = 0.45..0.75 (CT = 0.30).
- Lead width: W = 0.19..0.30 (CW = 0.11).

Heel span:
- Smin = 6.20 - 2 x 0.75 = 4.70 and Smax = 6.60 - 2 x 0.45 = 5.70, so CS = 1.00.
- RMS: CS_rms = sqrt(0.40² + 2 x 0.30²) = 0.583.
- Shift each limit by (1.00 - 0.583) / 2 = 0.2085: Smax' = 5.4915.

Land-pattern limits:
- Zmax = 6.20 + 0.70 + sqrt(0.40² + 0.05² + 0.025²) = 7.304, rounded up to **7.35**.
- Gmin = 5.4915 - 0.70 - sqrt(0.583² + 0.05² + 0.025²) = 4.206, rounded down to **4.20**.
- Xmax = 0.19 + 0.06 + sqrt(0.11² + 0.05² + 0.025²) = 0.373, rounded up to **0.40**.

Result:
- Pad 0.40 (x) x 1.575 (y) = (Z - G) / 2.
- Row centres at y = ±(Z + G) / 4 = ±2.8875.
- Pins 1-7 (bottom row): x = -1.95 + 0.65 x (n - 1).
- Pins 8-14 (top row): x = +1.95 - 0.65 x (n - 8).
- Pin 1 is at (-1.95, -2.8875). The package has a pin-1 dimple at its bottom-left.

The Hall array is at the package centre (Fig 65 note 2), so the magnet must be centred on the footprint origin.

**Fab check:** minimum gap 0.25 mm. OK.

## 5. Y401 SiT1602BI-71-33E-25.000000, 2.0 x 1.6 mm 4-pad oscillator

**Source:** SiTime SiT1602B datasheet Rev 1.08 (1 January 2023), https://www.sitime.com/datasheet/SiT1602
- Dimensions and land pattern: p.10, POD-PQFN-004-X01620-026 rev A02.
- Pin assignment: p.2, Figure 1. Ordering code: p.13.

**Ordering-code decode (p.13).**

| Field | Code | Meaning |
|---|---|---|
| Revision | B | |
| Temperature | I | -40 to 85 °C |
| Drive strength | - | default |
| **Package** | **7** | **2.0 x 1.6 mm** |
| Stability | 1 | ±20 ppm |
| Supply | 33 | 3.3 V |
| Feature pin | E | output enable |
| Frequency | 25.000000 | MHz |
| Packaging | (none) | bulk |

| POD (2.0 x 1.6 x 0.75) | min | nom | max |
|---|---|---|---|
| D (X in POD) | | 1.600 BSC | |
| E (Y in POD) | | 2.000 BSC | |
| A | 0.700 | 0.750 | 0.800 |
| b / b1 | 0.43 / 0.23 | 0.48 / 0.28 | 0.53 / 0.33 |
| L | 0.58 | 0.68 | 0.78 |
| e | | 0.930 BSC | |

**Land pattern (p.10, right column).** Pads 0.9 x 0.8, centre pitch 1.5 x 1.2. Figure 1 / older drawing: [1] and [2] below.

**Orientation (read carefully).** SiTime's land-pattern figure has no pin numbers and is drawn landscape, with the 2.0 mm axis along x. The current SiT1602 POD is drawn portrait. I kept the land pattern unrotated (landscape) and took the pin labels from SiTime's older 2016 drawing [1], which matches the current POD rotated 90° CCW and also matches Figure 1.

**Pad coordinates.** Pads are 0.90 (x) x 0.80 (y) at x = ±0.75, y = ±0.60:
- pin 1 at (-0.75, -0.60), bottom-left: OE
- pin 2 at (+0.75, -0.60): GND
- pin 3 at (+0.75, +0.60): OUT
- pin 4 at (-0.75, +0.60): VDD

**Checks:**
- Each pad extends 0.2 mm past the body edge on both axes and covers the terminals.
- Minimum gap 0.40 mm (y) / 0.60 mm (x). OK.

[1] SiTime SiT8008 datasheet Rev 1.11 (May 27, 2013), p.8, https://www.sitime.com/sites/default/files/mature-datasheets/SiT8008-datasheet.pdf. It shows the same land pattern with a labelled landscape top view (#4 top-left, #3 top-right, #1 bottom-left, #2 bottom-right, pin-1 circle) and the same terminals (0.93 / 0.48 / 0.68).
[2] SiT1602B Rev 1.08 Figure 1 (p.2).

## 6. Y301 NDK NX2016SA 24 MHz, 2.0 x 1.6 mm, 4 pads

**Sources:**
- NDK "NX2016SA Data Sheet", spec EXS00A-CS08664 / part CS08664-24M, Document No. NDKX03-00039-001. No revision or date is printed. This is an NDK document hosted by Digi-Key: https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8457/CS08664-24M.pdf
  - p.4/9: "Dimension drawing", "LAND PATTERN (Recommended)" and "PIN CONNECTION (TOP VIEW)".
  - p.7/9: marking.
- Cross-check: NDK catalog sheet 2008F_NX2016SA_e, https://www.ndk.com/images/products/catalog/c_NX2016SA_e.pdf, gives the identical land pattern.

| Item | Value |
|---|---|
| Body | 2.0 ±0.1 (x) x 1.6 ±0.1 (y), height 0.45 ±0.05 (max 2.1 x 1.7 x 0.50) |
| Terminals | (0.65) x (0.55) REF in each corner; #4 has a C0.2 chamfer |
| Land pad | 0.85 (x) x 0.75 (y) |
| Pad centre pitch | 1.35 (x) x 1.05 (y) |
| Top view | #4 top-left, #3 top-right, #1 bottom-left, #2 bottom-right |
| Function | #1, #3 XTAL; #2, #4 GND (connected to the cover) |

**Pad coordinates.**
- 1 at (-0.675, -0.525), 2 at (+0.675, -0.525), 3 at (+0.675, +0.525), 4 at (-0.675, +0.525).
- Pads extend 0.1 mm past the body nominal outline on both axes. The land pattern's dashed body outline is drawn in the same orientation as the top view.

**Pin 1:**
- Pin 1 is the bottom-left pad.
- There is no marking dot. The NDK logo is printed next to #1 and the frequency text reads upright.
- The chamfered terminal underneath is #4, not #1.

**Fab check:** minimum gap 0.30 mm (y) / 0.50 mm (x). OK.

---

## Flags (fab rules: copper gap ≥ 0.15, mask bridge needs ≥ 0.20, annular ring ≥ 0.254)

1. **U301 LQFP48:** pad gap 0.20 mm. This is exactly the mask-bridge minimum, with no margin.
2. **U401 VQFN64:**
   - Pad gap 0.20 mm, exactly the mask-bridge minimum.
   - Corner pads must stay obround: as rectangles the corner gap is 0.18 mm, below 0.20.
   - Thermal vias are Ø0.33. On any layer where a via is not inside a GND pour it needs a pad of at least 0.84 mm to meet the 0.254 mm ring rule.
   - Microchip says to fill or tent the thermal vias.
3. **U501:** the land pattern is DERIVED. The magnet must be centred on the footprint origin.
4. **Y301 part number:** the brief says CS08866. The schematic (`tools/schgen/sheet_03_controller.py`) and Phase 2 say **CS08664**, and I found no CS08866 at NDK or distributors. The footprint is the same for either.

## UNVERIFIED

- **U402:** the Microchip source URL (HTTP 403 today; Phase 2 copy used). Also, the C04-091 "NOTE 1" callout points at the pin-1 zone, but sheet 2 note 1 is about mold flash, so the pin-1 meaning is inferred.
- **U401:**
  - The pad end radius and EP corner radius are not dimensioned. I modelled the pads as oval (r = 0.15) and the EP as a sharp rectangle.
  - It is not stated whether the 0.33 mm thermal via is a drill or a finished hole.
  - No paste pattern is given for the EP.
- **U501:**
  - The whole land pattern.
  - The IPC-7351B constants and method (table values, F and P, RMS heel method, 0.05 round-off) were used from memory; I could not re-read the standard.
  - The 6.20-6.60 tip span is inferred from the ddd profile tolerance.
- **Y401:** pin-to-pad orientation relies on SiT8008 Rev 1.11 using the same SiTime 2016 package. The pattern, terminals and pin order all match the SiT1602 POD rotated 90°.
- **Y301:** the spec sheet has no revision or date. The spec-sheet URL is a Digi-Key-hosted NDK document; the catalog from ndk.com agrees with it.
- **All parts:** no manufacturer gives a solder-mask (SMD/NSMD) or paste recommendation.
