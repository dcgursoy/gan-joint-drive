# Phase 4 land patterns: group A_power_stage

Prepared 2026-12-06. The data is in `A_power_stage.json`, in the same folder.

Conventions: mm, top view, origin at the package-body centre, +x right, +y up. Each footprint keeps the manufacturer land-pattern drawing's orientation. Pad names are the symbol pin designators.

Rendered drawing pages (scale 3) and zoomed crops are in the session scratchpad: `C:\Users\dcgur\AppData\Local\Temp\claude\s\368678173119\scratchpad\p4\A_power_stage\img\`. That folder also has `check_footprints.png`, a plot of the generated pads, paste and mask, for comparison against the drawings. Where a drawing is vector art (EPC, Vishay, Nexperia), I also measured it from the PDF path geometry to cross-check the printed dimensions.

| Footprint | Parts / refs | Status | Min pad gap |
|---|---|---|---|
| EPC_EPC2367_3p3x3p3_5T | EPC2367: Q101, Q102, Q121, Q122, Q141, Q142, Q603 (DNP brake) | MANUFACTURER | 0.180 (pad 1 G to pad 2 S, copper) |
| TI_RVR0019A_WQFN19_4x3 | LMG1210RVRR: U101, U121, U141 | MANUFACTURER | 0.225 (corner pairs, e.g. 1/19) |
| NXP_SOD323F_SC-90 | BAT46WJ,115: D101, D121, D141 | MANUFACTURER (mirror copy) | 1.600 |
| VISHAY_WSK1216_4T | WSK12161L000FEA: R105, R125, R145, R613 | MANUFACTURER (partly inferred) | 0.500 (F to S, same side) |
| DIODES_PowerDI-5 | PDS5100-13: D603 (DNP) | MANUFACTURER | 0.852 (A to K) |

---

## 1. EPC2367 (EPC datasheet v2.2, "Revised June 12, 2026")

**Source:** https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2367_datasheet.pdf. This is the same revision phase 2 used: the p13 status table's newest entry is 2.2, 12 June 2026.
- p9 "RECOMMENDED COPPER DRAWING": copper.
- p9 "RECOMMENDED LAND PATTERN", marked "Land pattern is solder mask defined": mask openings.
- p8 "RECOMMENDED STENCIL DRAWING": paste.
- p8 "TRANSPARENT VIEW" + "PIN Description": pad numbers. It has the same orientation as p9.
- p7: package outline.
- p12 Fig. 16/17: "Solder mask defined pads are recommended for best reliability."

**Package (p7):**

| Dim | Value |
|---|---|
| D × E | 3.30 × 3.30 nominal (3.20 to 3.40) |
| A | 0.65 max |
| b | 0.30 |
| e | 0.65 BSC |
| Terminals | N = 5 |

The top face is exposed die at source potential.

**Copper (pads), p9, corners R0.050:**

| Pad | Function | Centre (x, y) | w × h |
|---|---|---|---|
| 1 | G | (-1.429, +1.285) | 0.992 × 1.280 |
| 2 | S, Kelvin | (-1.429, -0.730) | 0.992 × 2.390 |
| 3 | D | (-0.415, 0) | 0.621 × 3.850 |
| 4 | S | (+0.415, 0) | 0.621 × 3.850 |
| 5 | D | (+1.429, 0) | 0.992 × 3.850 |

Gap checks:
- Pad 1 to pad 2: 1.285 - 0.640 = 0.645, and -0.730 + 1.195 = 0.465, so the gap is 0.180. This matches the printed "0.180".
- Between columns: 0.933 - 0.7255 = 0.2075, and 2 × 0.1045 = 0.209. This matches the printed "0.208 (3x)".

**Mask openings (p9).** Each opening is a polygon. I read the edges from the drawing and checked them against the vector geometry to within 0.001 mm:
- **Pads 3 and 4:** 0.30 × 3.70 bars at x = ±0.415.
- **Outer columns:** the body runs x = 1.095 to 1.500. For |y| from 1.500 to 1.850 it necks to x = 1.095 to 1.395.
- **Fingers:** 0.30 wide, running x = 1.500 to 1.850.
  - Pad 5 has four fingers, at y = ±0.325 and ±0.975.
  - Pad 2 has two fingers, at y = -0.325 and -0.975.
  - Pad 1 has one finger at y = 0.880.
- **Pad 1 extent:** y = 0.730 to 1.850.
- **Pad 2 extent:** y = -1.850 to +0.380. The 0.350 mask web separates it from pad 1.
- **Corners:** R0.075.

The JSON lists the openings as rectangles in an extra key, `mask_openings`. Draw them as top-mask regions; plain pad mask expansion cannot produce these shapes.

**Paste (p8):**

| Aperture | Size | Centre |
|---|---|---|
| Pad 1 | 0.55 × 1.196 | (-1.235, 1.252) |
| Pad 1 finger | 0.25 × 0.45 | (-1.815, 0.892) |
| Pad 2 | 0.55 × 2.305 | (-1.220, -0.698) |
| Pad 2 fingers (2) | 0.275 × 0.38 | (-1.803, -0.325), (-1.803, -0.975) |
| Pads 3 and 4 | 0.40 × 1.751, two per bar | x = ±0.415, y = ±0.975 |
| Pad 5 | 0.49 × 1.751, two | x = 1.240, y = ±0.975 |
| Pad 5 fingers (4) | 0.275 × 0.38 | x = 1.803 |

The pad-2 x position and its finger x positions are not labelled: see UNVERIFIED below.

**Kelvin pad:** pad 2, the source pad directly below the gate pad. p10, Fig. 13, puts the gate-return via (star) at pad 2's gate-side end. It is not dimensioned.

**Flags:**
- The 0.180 copper gap between G and S-Kelvin is at least 0.15 but below 0.20. Because the mask is solder-mask defined, the mask web over it is 0.350 wide and sits on copper.
- The column gaps are 0.208, which includes the drain-to-source spacing.
- Copper reaches x = ±1.925, past the body (±1.70 max), so the courtyard must follow the copper.
- EPC's paste apertures overhang the SMD openings onto the mask, as drawn. The finger apertures reach 0.016 mm past the copper edge.

**UNVERIFIED:**
1. **Pad-2 paste aperture.** The label reads 0.55 × 2.305, but the drawn outline measures 0.510 × 2.306. Every other aperture matches its label within 0.002 mm. The x-centre label is truncated to "220"; the drawn centre is -1.220. The JSON uses 0.55 at x = -1.220.
2. **Left finger apertures.** Their x position is unlabelled. The JSON uses -1.803 by symmetry; the drawing places them at -1.793.
3. **Aperture corner radius.** The callout reads "0.070" with no R prefix. The large apertures are drawn at about R0.14, unlabelled.
4. **Neck fillet.** The concave fillet where the mask opening necks down is unlabelled (drawn about R0.10).
5. **Kelvin via.** Size and position are not dimensioned.

Cross-check suggestion: EPC's Altium library, linked on p12 (https://epc-co.com/epc/documents/altium-files/EPC%20Altium%20Library.zip, 6.6 MB). I did not download it: it is a zip, and this task covered PDFs only.

## 2. TI LMG1210 (SNOSD12D, package RVR0019A, drawing 4222723/B 04/2016)

**Source:** https://www.ti.com/lit/ds/symlink/lmg1210.pdf, Rev D. The package addendum is dated 6-Feb-2026.
- p23: PACKAGE OUTLINE.
- p24: EXAMPLE BOARD LAYOUT.
- p25: EXAMPLE STENCIL DESIGN.
- p3: pin map. Pad 20 = Thermal Pad (VSS), pad 21 = Thermal Pad (HS).

The drawings are raster images, so I read the values from the printed dimensions.

| Item | Value |
|---|---|
| Body | 4.0 × 3.0 (4.1 × 3.1 max), 0.8 max height |
| Leads | 0.25 nominal wide (0.2 to 0.3), 0.4 nominal long (0.3 to 0.5), pitch 0.5 |
| EP 20 (VSS) | 1.2 ± 0.1 × 1.7 ± 0.1 at x = -0.75; pin-1 chamfer optional |
| EP 21 (HS) | 0.75 ± 0.1 × 1.7 ± 0.1 at x = +0.975 |
| Land pads | 19 × (0.6 × 0.25), R0.05 TYP |
| Pad-centre spans | (3.8) between columns, (2.8) between rows |
| Land EPs | (1.2) × (1.7) at (0.75) left of centre; (0.75) × (1.7) at (0.975) right of centre |

**Pad positions.** Pin 1 is top-left, as on p24.
- **Left column, x = -1.9:** pins 1 to 5 at y = +1.0, +0.5, 0, -0.5, -1.0.
- **Right column, x = +1.9:** pins 11 to 15 at y = -1.0 up to +1.0.
- **Bottom row, y = -1.4:** pins 6, 7, 8, 9, 10 at x = -1.25, -0.75, -0.25, +0.75, +1.25. These are 0.5-pitch slots counted from the 2X (1.25) end dimensions; the +0.25 slot is empty.
- **Top row, y = +1.4:** pins 19, 18, 17, 16 at x = -1.25, -0.75, -0.25, +1.25.

This matches the p3 top view rotated 90°, including the empty slots between pins 8 and 9 and between pins 16 and 17.

**Paste (p25, 0.125 mm stencil):**
- Signal pads: 1:1.
- EP 20: two apertures, 1.13 × 0.75, at y = ±0.475. That gives 83.1 % coverage.
- EP 21: two apertures, 0.71 × 0.75, at y = ±0.475. That gives 83.5 % coverage.
- TI states "83 % PRINTED SOLDER COVERAGE".

**Mask:** NSMD preferred, opening at most 0.05 larger than the metal all around.

**Vias:** optional. Ø0.2, two per EP on the EP centre line at y = ±0.6. TI recommends that vias under paste be filled, plugged or tented.

**Gaps:**
- 0.25 between adjacent pads and between pads and EPs.
- 0.225 at the corner pairs 1/19, 5/6, 10/11 and 15/16 with square corners (0.233 with R0.05 corners).
- 0.75 between the two EPs.

**Flags:**
- **TI via position vs this board's annular-ring rule.** TI's vias at |y| = 0.6 leave only 0.15 of EP copper beyond the hole edge. A 0.254 annular ring needs a Ø0.708 land, which would stick out of the EP and sit 0.146 from pins 18 and 7. Either use filled via-in-pad with no land, or move the vias to |y| ≤ 0.496.
- **Mask web.** The NSMD web is 0.15 between signal pads (about 0.13 at the corner pairs). Check this against the fab's 2 oz minimum.

**UNVERIFIED:**
- All land and stencil values are TI "reference" dimensions, given in parentheses on an "example" layout.
- I assumed R0.05 also applies to the EPs and the paste apertures.

## 3. Nexperia BAT46WJ,115 (SOD323F / SC-90)

**Source:** Nexperia BAT46WJ product data sheet, v.3, 1 October 2022 (PDF author "Nexperia BV").
- nexperia.com returned 403 to every automated fetch, including the package page and `sod323f_fr.pdf`. The copy used is the store.comet.bg distributor mirror saved in phase 2 (SHA-256 `3db497f9…ef87d`).
- p8 Fig. 13: "Reflow soldering footprint for SC-90 (SOD323F)" (`sod323f_fr`).
- p7 Fig. 12: package outline.

| Item | Value |
|---|---|
| Lands | 0.6 × 0.6, pitch 2.2 (basic dimension); land gap 1.6 |
| Paste | 0.5 × 0.5 per land |
| Occupied area | 3.05 × 0.95 (pads), 2.1 × 1.65 (body) |
| Solder resist | drawn per land, not dimensioned; measures about 0.73 × 0.74 (NSMD) |
| Body | 1.6 to 1.8 × 1.15 to 1.35, height 0.65 to 0.80 |
| Overall with leads | 2.3 to 2.7 |
| Leads | 0.25 to 0.40 wide |

I checked the vector geometry: lands 0.6006 × 0.5996, paste 0.500 × 0.500.

**Pins:** pin 1 = K (marking bar), pin 2 = A; marking "JK". K is placed at x = -1.1. Fig. 13 does not number its lands, so this is Fig. 12 turned 90° counter-clockwise.

**UNVERIFIED:**
- The PDF is a mirror copy, not a nexperia.com download, and I could not confirm that v.3 is still current.
- The solder-resist size is not dimensioned.
- The K/A side assignment is my orientation choice.

## 4. Vishay Dale WSK12161L000FEA (WSK1216, doc 30189, Revision 20-Nov-2026)

**Source:** https://www.vishay.com/docs/30189/wsk1216.pdf
- p2 "SOLDER PAD DIMENSIONS" plus the isometric pad drawing.
- p2 "DIMENSIONS".

| a | b | c | d | w |
|---|---|---|---|---|
| 2.95 | 0.61 | 0.50 | 0.70 | 3.60 |

What each letter measures, traced on the drawing and confirmed with the vector geometry:
- **a:** length of each large (force) pad, along the part's L direction.
- **b:** gap between the two small (sense) pads.
- **c:** gap from a sense pad to its own force pad, along L.
- **d:** length of a sense pad along L.
- **w:** outer span across both sense pads.

Body: W 3.1 max, L 3.81 ± 0.3, H 1.9 max. Outline dimensions S 0.5, N 0.6 and R 2.70 split each terminal along L into a 0.5 sense tab, a 0.6 slot, and a 2.70 force section, which sum to 3.80 = L.

**Derivation.** x runs across the part, so current flows F1 to F2 in x. y runs along L.
- Pad width = (w - b) / 2 = 1.495. Pad centres x = ±(0.305 + 0.7475) = ±1.0525.
- Total length in y = a + c + d = 4.15, centred.
- Sense pads: y = -2.075 to -1.375, centre -1.725.
- Force pads: y = -0.875 to +2.075, centre +0.600.

Pads: F1 = 1 at (-1.0525, 0.600) and F2 = 2 at (+1.0525, 0.600), each 1.495 × 2.95. S1 = 3 at (-1.0525, -1.725) and S2 = 4 at (+1.0525, -1.725), each 1.495 × 0.70. **S1 is in line with F1 (left terminal) and S2 with F2 (right terminal).** Paste and mask are not specified.

**UNVERIFIED:**
1. **Terminal identity.** Vishay numbers no terminals and does not name force or sense. The identity and the S1↔F1 pairing come from the drawing topology and the slotted-terminal construction.
2. **Force-pad width and gap.** The force-pad width (1.495) and the force-to-force gap (0.61) are not dimensioned. I took them equal to the sense pads because they are drawn equal and in line. The drawing is not to scale: scaled from a, it gives w ≈ 2.98 and d ≈ 0.42.
3. **Pattern-to-body offset.** Not given. I assumed the pattern is centred; the S/N/R values put any offset within about ±0.03.
4. **Body tolerances.** I read "3.1 - 0.35" and "1.9 - 0.35" as maximum minus tolerance.

## 5. Diodes Inc PDS5100-13 (PowerDI-5)

**Source:** "PowerDI-5 Package Information", Rev. 2026-02-06, https://www.diodes.com/assets/Package-Files/PowerDI-5.pdf, p1 "Suggested Pad Layout" and "Package Outline Dimensions". Cross-checked with datasheet DS30483 Rev. 13-2 (October 2015), p5.
- The datasheet's AP02001 link now returns a notice that AP02001 is obsolete and points to the online package database.
- The datasheet's p5 layout shows the same values rotated 90° (X/Y swapped) but has no X2.

| C | G | X | X1 | X2 | Y | Y1 |
|---|---|---|---|---|---|---|
| 1.840 | 0.852 | 1.400 | 4.860 | 1.310 | 1.390 | 3.360 |

Package: E1 5.37 (5.45 max), D 3.966 (4.05 max), E 6.51 (6.60 max) including leads, A 1.15 max. Leads b1 0.89 at pitch e = 1.84.

**Derivation.** X2 is the distance from the left edge of the cathode pad to the centre mark.
- Cathode pad: x = -1.310 to +3.550, centre +1.120, size 4.860 × 3.360.
- Anode pads: right edge at -1.310 - 0.852 = -2.162, centre -2.862, at y = ±0.920 (C/2), size 1.400 × 1.390.
- The pattern runs -3.562 to +3.550, so it is centred on the body.

**Pins:** p1 polarity diagram: "LEFT PIN" and "RIGHT PIN" are the anodes; the "BOTTOMSIDE HEAT SINK" is the cathode. So both small pads are named 2 (A) and the big pad is 1 (K). The datasheet says: "Pins Left & Right must be electrically connected at the printed circuit board." The two anode pads are 0.45 apart (same net).

**Thermal:** no vias specified. Note 7 rates 50 °C/W with a 9.4 × 7.2 cathode pad.

**UNVERIFIED:**
- No corner radius, mask or paste recommendation is given.
- X2 appears only in the 2026 sheet. It is consistent, because it makes the pattern symmetric.

## Sources checked but not used
- The Nexperia SOD323F package page and `sod323f_fr.pdf`: HTTP 403.
- The LCSC datasheet link for BAT46WJ: returned HTML, not a PDF.
- A web search found no separate Vishay WSK1216 land-pattern document beyond the datasheet table.
