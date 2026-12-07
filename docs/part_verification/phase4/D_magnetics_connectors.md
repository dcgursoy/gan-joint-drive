# Phase 4 land patterns, group D_magnetics_connectors

All documents were downloaded on 2026-12-06 from the manufacturers' own sites, except the MIL-STD-275E copy, which is hosted by MIT. The land-pattern pages were rendered to PNG and read from the image.

**Conventions:** mm, top view, origin at the body centre, +x right, +y up, each drawing kept in its own orientation.

**Files**
- Pad tables and gap checks: `C:\Users\dcgur\AppData\Local\Temp\claude\s\368678173119\scratchpad\p4\D_magnetics_connectors\scripts\gen.py` (output in `...\gen_report.txt`).
- Rendered pages: `...\p4\D_magnetics_connectors\img\`.
- PDFs: `...\p4\D_magnetics_connectors\dl\<part>\`.

**Fab-rule check (2 oz outer copper):**
- Copper gap: < 0.15 mm fails; < 0.20 mm leaves no room for a mask bridge.
- PTH annular ring: ≥ 0.254 mm.
- Isolation: the D-022 ECAT_ISO rule is 2.0 mm.

| Footprint | Part | Refs | Status | Min pad gap | Fab conflict |
|---|---|---|---|---|---|
| BOURNS_SM453229_LAN_XFMR_7PAD | SM453229-381N7Y | T401–T404 | MANUFACTURER | 0 (3–4, intended short); 0.37 otherwise | none |
| BOURNS_SRF2012A_CMC_2012_4PAD | SRF2012A-801Y | L401–L404 | MANUFACTURER | 0.45 | none |
| JST_GH_SM04B-GHS-TB_1x4_P1.25_RA_SMD | SM04B-GHS-TB(LF)(SN) | J401, J402 | MANUFACTURER | 0.65 | none |
| JST_GH_SM02B-GHS-TB_1x2_P1.25_RA_SMD | SM02B-GHS-TB(LF)(SN) | J603 | MANUFACTURER | 0.65 | none |
| TAGCONNECT_TC2030-IDC-NL_2x3_P1.27 | TC2030-IDC-NL | J301 | MANUFACTURER | 0.483 | none |
| WIRE_PAD_14AWG_PTH_H2.30_D4.00 | (14 AWG wire) | J101, J121, J141, J601, J602, J604, J605 | DERIVED (UNVERIFIED source) | n/a (1 pad) | none; ring 0.85 |

---

## 1. Bourns SM453229-381N7Y (T401–T404)

**Source:** Bourns *SM453229-381N7Y 10/100/1000 Base-T Chip LAN Transformer*, REV. 02/22. https://www.bourns.com/docs/product-datasheets/sm453229-381n7y.pdf
- Land pattern: p.2 "Recommended Pad Layout".
- Outline: p.1 "Product Dimensions" (terminal drawing marked TOP VIEW) and p.1 "Electrical Schematic" (TOP VIEW).
- Images: `sm453229_p2_landpattern_zoom.png`, `sm453229_p1_outline_zoom.png`.

**Dimensions read from p.2 (mm)**

| Item | Value |
|---|---|
| Overall | 5.00 wide (0.90 + 1.60 \| 1.53 + 0.97 about the centre line); 3.23 tall |
| Left column, top to bottom | Block 4/3: 0.90 × 0.77, split in half by a line (1.230 to the datum is measured from the split). Gap 1.54. Pad 2: 0.85 × 0.28. Gap 0.37. Pad 1: 0.96 × 0.27 |
| Left column, other dims | Pad centres: 1.230 above datum (3/4 split), 0.835 below (pad 2), then 0.645 more (pad 1) |
| Right column, top to bottom | Pad 7: 0.97 × 0.33. Gap 0.45. Pad 6: 0.85 × 0.34. Gap 1.61. Pad 5: 0.95 × 0.50 |
| Right column, other dims | Centres: 0.665 above datum (6), 0.785 more (7), 1.365 below datum (5) |
| All pads | Outer edges flush at x = ±2.50 |
| Body (p.1) | 4.70 ± 0.20 × 3.30 ± 0.20 × 2.90 max, so max 4.90 × 3.50 × 2.90 |

**Derivation**
- The datum is the vertical centre of the pattern:
  - left column: 0.385 + 1.230 = 0.835 + 0.645 + 0.135 = 1.615;
  - right column: 0.165 + 0.785 + 0.665 = 1.365 + 0.25 = 1.615.
- So the origin is the pattern centre, which I take as the body centre.
- Pad x = ±(2.50 − w/2).

| Pad | x | y | w | h |
|---|---|---|---|---|
| 4 | −2.05 | 1.4225 | 0.90 | 0.385 |
| 3 | −2.05 | 1.0375 | 0.90 | 0.385 |
| 2 | −2.075 | −0.835 | 0.85 | 0.28 |
| 1 | −2.02 | −1.48 | 0.96 | 0.27 |
| 7 | 2.015 | 1.45 | 0.97 | 0.33 |
| 6 | 2.075 | 0.665 | 0.85 | 0.34 |
| 5 | 2.025 | −1.365 | 0.95 | 0.50 |

**Pads 3 and 4:**
- They are one copper block in Bourns' layout, because 3–4 must be shorted. Every specification is given with "short 3-4".
- Here the block is split into two abutting pads so that both designators exist.
- The schematic stacks the hidden pin 4 on pin 3 (`symbols_ic.py` XFMR), so both should be on `<TX|RX><port>_CT2`. Confirm this in the PCB netlist.
- Give both pads one common mask opening.

**Isolation:**
- Cable side: pads 3, 4, 6, 7, all at y ≥ +0.495. PHY side: pads 1, 2, 5, all at y ≤ −0.695.
- The barrier runs horizontally through the part. Each centre-tap pad is on its own winding's side.
- Smallest cable-to-PHY copper gap: **1.54 mm** (pad 3 to pad 2). The right-hand pair, pad 6 to pad 5, is 1.61 mm.
- A straight band clear of all pads is only 1.19 mm wide (y −0.695 to +0.495).
- All of these are below the 2.0 mm D-022 rule. The per-part rule GJD_Clr_ISO_part_T40x already exempts them.

**Pin 1:** bottom-left. No body marking is shown, so add a silkscreen dot.

**UNVERIFIED**
- The p.2 pattern is not labelled top view. Its pad order and the large pad 5 match the p.1 TOP VIEW drawings.
- The pattern centre is assumed to be the body centre. The p.1 terminal stack sums to 3.25 on the left and 3.30 on the right.
- No paste or mask recommendation.
- The p.2/p.3 headers print "SM453229-3811N7Y" (Bourns typo).

## 2. Bourns SRF2012A-801Y (L401–L404)

**Source:** Bourns *SRF2012A Series – Common Mode Chip Inductors*, REV. 06/24. https://www.bourns.com/docs/product-datasheets/srf2012a-801y.pdf
- Land pattern: p.1 "Recommended Layout".
- Outline: p.1 "Product Dimensions".
- Images: `srf2012a_p1_layout_zoom.png`, `srf2012a_p1_outline_zoom.png`.

| Item | Value |
|---|---|
| Layout | Overall 2.60 (x) × 1.40 (y); inner gaps 1.25 (x) and 0.45 (y) |
| Pad (derived) | (2.60 − 1.25)/2 = 0.675 by (1.40 − 0.45)/2 = 0.475 |
| Pad centres | x = ±(1.25/2 + 0.675/2) = ±0.9625; y = ±(0.45/2 + 0.475/2) = ±0.4625 |
| Numbering | 1 top-left, 2 top-right, 3 bottom-right, 4 bottom-left. Line 1 = 1–2, line 2 = 4–3, dots at 1 and 4 |
| Body | 2.0 ± 0.2 × 1.2 ± 0.2 × 1.2 ± 0.2, so max 2.2 × 1.4 × 1.4. Terminals 0.50 × 0.51 |

- Smallest gap: 0.45 mm (1–4 and 2–3).
- **UNVERIFIED**
  - The pad size is derived from the given overall and gap dimensions; Bourns does not dimension it directly.
  - The view is not labelled. A mirrored layout would leave the choke electrically identical.
  - No paste or mask recommendation.

## 3. JST SM04B-GHS-TB / SM02B-GHS-TB (J401, J402 / J603)

**Source:** JST *GH Connector* catalog. https://www.jst-mfg.com/product/pdf/eng/eGH.pdf
- No document number or revision is printed. The PDF metadata gives 2026-04-10.
- Land pattern: p.2 "PC board layout", side entry ("viewed from the connector mounting surface").
- Outline: p.3 "Header", side entry, with the A/B table.
- Mated view: p.2.
- Images: `jst_gh_p2_side_entry_layout_zoom.png`, `jst_gh_p2_side_entry_layout_bottom.png`, `jst_gh_p3_side_header_zoom.png`, `jst_gh_p2_side_entry_mated_zoom.png`.

| Item | Value |
|---|---|
| Signal pads | 0.6 ± 0.05 wide, 1.25 ± 0.05 pitch, length 5.4 − 3.7 = 1.7 |
| Reinforcement pads | 1.0 ± 0.1 × 2.7 ± 0.1. Inner edge 1.35 ± 0.1 from the outer contact centre; outer edge (0.1) beyond the header outline |
| Pattern depth | 5.4 ± 0.1; 3.7 ± 0.1 from the signal-pad inner end to the reinforcement-pad front |
| Header outline front edge | (0.25) behind the reinforcement-pad front edge |
| Header | Depth 4.05; contact tails 0.8 behind the body; height 4.25 + 0.1 = 4.35 |
| Width B | 8.25 (4-pin), 5.75 (2-pin); A = 3.75 / 1.25 |
| Mated (p.2) | Length (7.15), height (4.35) |

**Derivation**
- Let y_r = 0 at the front edge of the reinforcement pads:
  - reinforcement pads: y_r 0 to 2.7;
  - signal pads: y_r 3.7 to 5.4;
  - body: y_r 0.25 to 0.25 + 4.05 = 4.30, so the body centre is at y_r 2.275.
- y = y_r − 2.275:
  - signal pads: y = +2.275;
  - MP pads: y = −0.925.
- Signal x = (i − (n−1)/2) × 1.25.
- MP x = ±(A/2 + 1.35 + 0.5) = ±3.725 (4-pin) or ±2.475 (2-pin).
- Check: MP outer edge = B/2 + 0.1 in both sizes.
- The drawing measured at scale gives a body depth of 4.03, against 4.05.

**Mating face and overhang**
- The mating face is the −y body edge, at **y = −2.025**. Face it to the board edge.
- The MP pads stick out 0.25 mm past it, to y = −2.275. The body therefore does not overhang the land pattern at the front: the face sits at least 0.45 mm inside the board edge (0.25 + 0.2 mm copper-to-edge).
- At the rear, the contact tails stick out 0.8 mm past the body (to y = +2.825) and the pads end at y = +3.125.
- The mated plug reaches 7.15 − 4.05 = 3.10 mm in front of the face and sits at board level.
  - Keep that area clear (GHR-04V-S is 6.25 wide, GHR-02V-S is 3.75), or let the plug overhang the edge.

**Gaps and pin 1**
- Smallest gap: 0.65 mm between signal pads.
- Signal pad to MP pad: 1.45 mm. On J401/J402 that is below the 2.0 mm ISO rule; the per-part rule GJD_Clr_ISO_part_J40x covers it.
- Pin 1 = "No. 1 circuit" = left-most contact.
- MP1 (−x) and MP2 (+x) are proposed names.

**UNVERIFIED**
- JST calls all dimensions "reference values" and gives no body tolerances.
- (0.25) is a reference dimension.
- No paste or mask recommendation.

## 4. Tag-Connect TC2030-IDC-NL (J301)

**Source:** Tag-Connect *Footprint for TC2030-IDC-NL Plug-of-Nails cable*, DWG TC2030-IDC-NL-FP, **Rev B, 12/05/19**.
- This is sheet 1 of the TC2030-IDC-NL datasheet, linked from tag-connect.com/product/tc2030-idc-nl. https://www.tag-connect.com/wp-content/uploads/bsk-pdf-manager/2019/12/TC2030-IDC-NL-Datasheet-Rev-B.pdf
- The 2026/07 "NL-TC2030-Footprint.pdf" URL found by search returns 404.
- Images: `tc2030_nl_p1.png`, `tc2030_nl_p1_zoom.png`, `tc2030_nl_p2.png`.

| Item | Value |
|---|---|
| Contact pads | Ø0.787 ± 0.076 (0.031 in); 3 columns at 1.270 pitch; rows ±0.635 (0.025 in) from the centre line |
| Alignment holes | Ø0.991 ± 0.076 (0.039 in), **non-plated** |
| Hole positions | One at x −2.54 (0.050 + 0.050 in from the middle column), y 0. Two at x +2.54 (0.200 in hole to hole), y ±1.016 (0.040 in) |
| Keep-out | Shaded area between the pad centres: x −1.27..+1.27, y −0.635..+0.635 |
| Plug face (sheet 2) | 9.906 × 6.096 (0.39 × 0.240 in) |

**Pads**
- Origin: centre of the pad array.
- Pads 1/3/5 at y −0.635 and 2/4/6 at y +0.635, columns x −1.27, 0, +1.27.
- Pin 1 is bottom-left. The single hole is on the 1/2 end.
- Holes NP1–NP3 are given as pads with `"plated": false`.

**Notes from the drawing**
1. No tracks or vias in the keep-out.
2. No other track or signal within 0.020 in (0.508 mm) of any contact pad.
3. No solder paste. The JSON gives `paste: []`, meaning no apertures.
4. Mark DNL in the BOM.
5. The TC2030-CLIP clips on from underneath through the holes.

**Gaps:** pad to pad 0.483 mm; pad to NPTH edge 0.437 mm.

**UNVERIFIED**
- The middle pads are not labelled on the drawing (only 1, 2, 5, 6 are). 3 = bottom-middle and 4 = top-middle follow the sheet-2 table "TAG pin n = IDC pin n" and IDC row numbering.
- No mask expansion or NPTH tolerance is given.

## 5. Wire pad for 14 AWG stranded wire (J101, J121, J141, J601, J602, J604, J605): DERIVED (UNVERIFIED source)

**Sources**
- **Conductor:** Alpha Wire Customer Specification **PART NO. 3079**, p.2 "Construction": "14 (41/30) AWG Tinned Copper 0.074" (in); insulation 0.032 in wall PVC, 0.138 ± 0.004 in; UL 1015/1230, 600 V. https://www.alphawire.com/disteAPI/SpecPDF/DownloadProductSpecPdf?productPartNumber=3079 (image `alphawire_3079_p2.png`).
- **Hole/land rule:** **MIL-STD-275E**, *Printed Wiring for Electronic Equipment*, 31 Dec 1984. It is cancelled and superseded by IPC-2221/2222, but public. Copy: https://pcb.mit.edu/media/resources/mil-std-275e.pdf (everyspec.com scan).
  - **§5.5** (printed p.14): the PTH shall be no more than 0.028 in (0.71 mm) and no less than 0.006 in (0.15 mm) larger than the nominal lead, finished size.
  - **§5.2.1.2 + Table II** (p.10–11): minimum land = a + 2b + c, where a is the maximum drilled hole, b the minimum annular ring, and c the fabrication allowance. For boards up to 12 in, c is 0.028 / 0.020 / 0.012 in (preferred / standard / reduced), plus 0.002 in per extra oz of copper.
  - Images: `milstd275e_p14.png`, `milstd275e_p15.png`, `milstd275e_p18.png`.
- **Secondary only:** IPC-2222 Level A/B/C minimum hole = maximum lead + 0.25 / 0.20 / 0.15. IPC-2221 land = minimum hole + 2 × 0.05 + 0.6 / 0.5 / 0.4 (pcb-3d.com tutorial; the IPC texts are paywalled).

**Arithmetic for hole = 2.30 mm finished, pad = 4.00 mm round, plated, all layers**

| Check | Value | Result |
|---|---|---|
| Lead | 0.074 in = 1.880 mm (nominal) | |
| Fab tolerance +0.13 / −0.08 (F1) | Finished hole 2.22–2.43 | |
| MIL §5.5 window | 1.880 + 0.15 = 2.03 to 1.880 + 0.71 = 2.59 | 2.22–2.43 inside |
| IPC Level A (secondary) | ≥ 1.880 + 0.25 = 2.13 | 2.22 OK. D-013's ~2.2 would give 2.12 at −0.08, hence 2.30 |
| Annular ring | (4.00 − 2.30)/2 = 0.85 nominal; (4.00 − 2.43)/2 = 0.785 worst | ≥ 0.254 OK |
| MIL land, a | 2.43 + 2 × 0.025 plating = 2.48 | |
| MIL land, b | 0.254 (board rule) | |
| MIL land, standard | c = 0.022 in = 0.559 → 3.55 | 4.00 OK |
| MIL land, preferred | c = 0.030 in = 0.762 → 3.75 | 4.00 OK |
| Board rule alone | 2.30 + 0.508 = 2.81 | 4.00 OK |
| IPC Level A land | 2.22 + 0.10 + 0.6 = 2.92 | 4.00 OK |

- The insulation OD (3.51 mm) is smaller than the pad.
- Mask is open on both sides. GJD_Clr_ExposedPads (0.6 mm) applies.

**UNVERIFIED**
- No source gives this pad directly.
- Alpha Wire gives no tolerance or maximum on the 0.074 in conductor. 2.30 mm keeps the Level A margin for a lead up to 1.97 mm.
- Other 14 AWG constructions were not checked.
- The IPC rules are secondary.
- MIL-STD-275E is cancelled, and its footnote 1/ is marked only on the reduced column; I applied it to every column.
- Lead rules assume a solid lead; a stranded wire's diameter depends on pre-tinning.
- Thermal relief to the 2 oz pours (MIL §5.2.5) is a layout decision.
