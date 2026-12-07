# Phase 4 land patterns, group B_analog_supply_ics

All six parts are Texas Instruments. Every land pattern comes from the TI package drawing set (PACKAGE OUTLINE / EXAMPLE BOARD LAYOUT / EXAMPLE STENCIL DESIGN) at the end of each datasheet, downloaded from ti.com on 2026-12-06. Status for all six: **MANUFACTURER**.

Conventions: mm, top view, origin at the body centre, +x right, +y up, TI's drawing orientation kept (pin 1 top-left in every case). Dimensions in parentheses on TI's land-pattern pages are reference values and are used as given. Corner radius: TI gives R0.05 on the pad corners. `corner_pct` is the Altium value, 0.05 / (short side / 2).

Rendered drawing pages: `C:\Users\dcgur\AppData\Local\Temp\claude\s\368678173119\scratchpad\p4\B_analog_supply_ics\img\` (`<part>_p<page>.png`). The pad tables and gaps were computed by `...\p4\B_analog_supply_ics\scripts\gen.py`.

Fab-rule check (2 oz outer copper): gaps < 0.15 mm fail; gaps < 0.20 mm cannot hold a mask bridge. These parts have no plated holes. The HV notes refer to D-021 / Q-011 in `docs/design_log.md`:
- GJD_Clr_HV: 0.25 mm.
- HV pad to another component's pad: 0.5 mm.
- Pads inside one footprint keep the part's own spacing.

| Footprint | Part | Refs | Min pad gap | HV pads |
|---|---|---|---|---|
| TI_DDF0008A_SOT23THIN8 | INA241A1IDDFR | U201-U204 | 0.20 | IN-, IN+ |
| TI_RTE0016C_WQFN16 | TLV9024RTER | U205, U206 | 0.26 | none |
| TI_DGX0019A_VSSOP19 | TPS48000QDGXRQ1 | U601 | 0.20 | whole right column |
| TI_DDA0008B_SOPowerPAD8 | LM5163DDAR | U602 | 0.45 (pad to EP); 0.67 pad to pad | VIN, SW, BST |
| TI_DLC0008B_VSONHR8 | TPS62821DLCR | U603 | 0.25 | none |
| TI_DBV0005A_SOT23_5 | UCC27517ADBVR (DNP) | U604 | 0.35 | none |

---

## 1. INA241A1IDDFR, DDF0008A (SOT-23-THIN-8)

**Source:** TI SBOSA30D, "INA241x -5V to 110V, Bidirectional, Ultra-Precise Current Sense Amplifier With Enhanced PWM Rejection", Rev. D (Mar 2022, rev. Dec 2024). URL: https://www.ti.com/lit/ds/symlink/ina241a.pdf.
- Drawing 4222047/E 07/2024: outline p.35, land pattern p.36, stencil p.37.
- Pinout: p.2 Figure 5-1 and Table 5-1, the same numbering for the D, DDF and DGK packages.
- The orderable "INA241A1IDDFR, SOT-23-THIN (DDF), 8" is in the addendum.

| Item | Value |
|---|---|
| Body (moulded) | X 1.55-1.65, Y 2.85-2.95 |
| Lead span (X) | 2.65-2.95 TYP |
| Height | 1.1 max |
| Lead width | 0.22-0.38 |
| Lead foot | 0.3-0.6 |
| Pitch | 0.65 |
| Land pad | 8X (1.05) x (0.45), R0.05 |
| Pad centre span | (2.6) |
| Paste | Apertures equal to the pads, 0.125 mm stencil |
| Mask | NSMD 0.05 max or SMD 0.05 min; TI states no preference |

**Pad coordinates:**
- x = ±2.6/2 = ±1.3.
- y = ±0.65/2 = ±0.325 and ±(0.325 + 0.65) = ±0.975.
- Pins 1-4 run down the left (y = +0.975, +0.325, -0.325, -0.975). Pins 5-8 run up the right (y = -0.975 … +0.975).

**Gaps:**
- Adjacent pads: 0.65 - 0.45 = **0.20**.
- Across the body: 2.6 - 1.05 = 1.55.

**Flags:**
- The 0.20 mm gap is exactly at the mask-bridge limit. With 0.05 mm expansion the mask sliver is 0.10 mm, which equals the sliver rule.
- **HV:** U201-U203 sit on the inline phase shunts and U204 on the bus shunt, so IN- (1) and IN+ (8) are HV-class nets.
  - Inside the footprint they are 0.20 mm from GND (2) and REF1 (7), below the 0.25 mm HV clearance.
  - The footprint needs the same-part exemption. The inputs are rated -20 to 120 V common mode [p.4 §6.1].

## 2. TLV9024RTER, RTE0016C (WQFN-16, 3 x 3, EP)

**Source:** TI SNOSDA3H, "TLV902x and TLV903x Precision Comparator Family", Rev. H (Jun 2020, rev. Nov 2025). URL: https://www.ti.com/lit/ds/symlink/tlv9024.pdf.
- Drawing 4219117/B 04/2022: outline p.79, land pattern p.80, stencil p.81.
- Pinout: p.5 Figure 4-7; Table 4-3 (p.5-6) lists the thermal pad as "PAD" and says to connect it to V-.

| Item | Value |
|---|---|
| Body | 2.9-3.1 square |
| Height | 0.8 max |
| Terminal | 0.18-0.30 x 0.3-0.5 |
| Pitch | 0.5 |
| Package EP | 1.68 ± 0.07 square |
| Land pad | 16X (0.6) x (0.24), R0.05 on all pad corners |
| Pad centre span | (2.8) |
| Land EP (pad 17) | (1.68) square |
| Vias (optional) | 5 x Ø0.2: centre and (±0.58, ±0.58) |
| Paste | Signal apertures equal to the pads; EP one 1.55 square aperture (85 %); 0.125 mm stencil |
| Mask | NSMD preferred, 0.07 max |

**Pad coordinates:**
- Left (1-4): x = -1.4, y = +0.75, +0.25, -0.25, -0.75.
- Bottom (5-8): y = -1.4, x = -0.75 … +0.75.
- Right (9-12): x = +1.4, y = -0.75 … +0.75.
- Top (13-16): y = +1.4, x = +0.75 … -0.75.
- Pads on the top and bottom rows are given as w = 0.24, h = 0.6 with rot 0.

**Gaps:**
- Pin to pin: 0.5 - 0.24 = **0.26**.
- Pin to EP: 1.4 - 0.3 - 0.84 = **0.26**.
- Corner pin to corner pin: 0.33.

No fab-rule conflict. All pins are 5 V or below.

## 3. TPS48000QDGXRQ1, DGX0019A (VSSOP-19)

**Source:** TI SLUSEZ1B, "TPS4800-Q1 100V Automotive Low IQ High Side Driver With Reverse Polarity Protection, Short-Circuit Protection and Diagnostics", Rev. B (Dec 2023, rev. Mar 2026). URL: https://www.ti.com/lit/ds/symlink/tps4800-q1.pdf.
- The `tps48000-q1.pdf` symlink returns 404; the family name works.
- Drawing 4226944/A 07/2021: outline p.35, land pattern p.36, stencil p.37.
- Pinout: p.3 Figure 4-1 "DGX Package, 19-Pin VSSOP (Top View)".

**Pin count confirmed:** 19 pins on a 20-position frame at 0.5 mm pitch. **Position 16 is depopulated**: right column, 5th from the top, opposite pin 5. No lead is drawn there (p.35), no pad (p.36, p.37), and no pin in Figure 4-1. Numbering runs counter-clockwise:
- pins 1-10 down the left;
- pins 11-15 up the right from the bottom;
- an empty slot at position 16;
- pins 17-20.

There is no exposed pad.

| Item | Value |
|---|---|
| Body | X 2.9-3.1, Y 5.0-5.2 |
| Lead span | 4.7-5.1 TYP |
| Height | 1.1 max |
| Lead width | 0.165-0.275 |
| Lead foot | 0.4-0.7 |
| Pitch | 0.5 (18X) |
| Land pad | (1.45) x (0.3), R0.05 |
| Pad centre span | (4.4) |
| Paste | Apertures equal to the pads, 0.125 mm stencil |
| Mask | NSMD preferred, 0.05 max |

**Pad coordinates:**
- x = ±2.2.
- Left pin k: y = 2.25 - 0.5(k - 1).
- Right pin n: y = -2.25 + 0.5(n - 11), with n = 16 skipped (it would sit at y = +0.25).

**Gaps:**
- Adjacent pads: 0.5 - 0.3 = **0.20**.
- 17 to 15: 1.0 - 0.3 = 0.70.
- Column to column: 4.4 - 1.45 = 2.95.

**HV pins** (circuit from `phase2/P5_power_protection.md` §3). The whole right column sits at bus potential:

| Pin | Name | Potential (60 V bus) | Gap to the pad above / below |
|---|---|---|---|
| 20 | VS | Input bus via RVS 100 Ω | - / 0.20 |
| 19 | N.C | Floating | 0.20 / 0.20 |
| 18 | CS+ | Q1 drain = input bus | 0.20 / 0.20 |
| 17 | CS- | Q1 source (SRC) | 0.20 / **0.70** (16 empty) |
| 15 | PU | BST when on | 0.70 / 0.20 |
| 14 | PD | Gate, SRC + up to 13.9 V | 0.20 / 0.20 |
| 13 | SRC | Common source, about VIN when on | 0.20 / 0.20 |
| 12 | BST | SRC + 8.2-13.9 V, up to 73.9 V | 0.20 / 0.20 |
| 11 | N.C | Floating | 0.20 / - |

- **The largest voltage across a 0.20 mm gap is CS+ to CS- (18-17).** It is Q1's full VDS, up to the bus voltage when the FETs are off. The rating is CS+ to CS- -1 to 100 V [p.5 §5.1].
- The other right-column pairs differ by about 14 V or less.
- Every 0.20 mm right-column gap is below the 0.25 mm HV clearance, so the footprint needs the same-part exemption.
- N.C 11 and 19 should be tied to a neighbouring HV net or covered by that exemption. Otherwise they appear as separate nets 0.20 mm from HV pads.
- The left column is low voltage:
  - EN/UVLO and INP are divider taps: at most 10.8 V and 24.3 V at the 97 V TVS clamp.
  - OV is about 1 V.
  - The others are logic or analog.
- The HV-to-LV spacing inside the footprint is the 2.95 mm gap between the columns.
- TI note 9 (p.36) says the metal pad size "may vary due to creepage requirement". The pattern is used as drawn.

## 4. LM5163DDAR, DDA0008B (SO PowerPAD-8)

**Source:** TI SNVSBB3A, "LM5163 100V Input, 0.5A Synchronous Buck DC/DC Converter With Ultra-low IQ", Rev. A (Oct 2019, rev. Apr 2024). URL: https://www.ti.com/lit/ds/symlink/lm5163.pdf.
- Drawing 4214849/B 09/2025, which is newer than the datasheet text: outline p.36, land pattern p.37, stencil p.38.
- Pinout: p.3 Figure 4-1 and Table 4-1.
- TI calls the thermal pad "9"; the symbol names it **EP**, and the footprint uses EP.

| Item | Value |
|---|---|
| Body | X 3.8-4.0, Y 4.8-5.0 |
| Lead span | 5.8-6.2 |
| Height | 1.7 max |
| Lead width | 0.31-0.51 |
| Pitch | 1.27 |
| Package EP | X 2.11-2.71, Y 2.8-3.4 |
| Land pad | 8X (1.55) x (0.6), R0.05 |
| Pad centre span | (5.4) |
| EP copper | (2.95) x (4.9), note 9 |
| EP mask opening | (2.71) x (3.4), solder-mask-defined |
| Vias | Ø0.2 on a (1.3) TYP grid |
| Paste | Pads equal to the land; EP 2.71 x 3.40 at 0.125 mm (100 %) |
| EP paste, other stencils | 0.1 mm: 3.03 x 3.80; 0.150 mm: 2.47 x 3.10; 0.175 mm: 2.29 x 2.87 |
| Mask, pads 1-8 | NSMD 0.07 max or SMD 0.07 min; TI states no preference |

**Pad coordinates:**
- x = ±2.7.
- y = ±0.635 and ±1.905 (1.27/2 and 1.27 × 1.5).
- Pins 1-4 run down the left; pins 5-8 run up the right.
- EP centred at (0, 0).

**Vias:**
- x = ±0.65; y = ±0.65 (inside the mask opening) and y = ±1.95 (under the mask).
- The outer rows are placed from the TYP pitch and match the scaled drawing (UNVERIFIED as a dimension).

**Building the EP in Altium:** a pad's mask expansion is the same on all sides, so the asymmetric mask opening needs either:
- an explicit 2.71 x 3.40 mask region, or
- a 2.71 x 3.40 pad plus a 2.95 x 4.9 copper region on the EP net.

**Gaps:**
- Pad to pad: 1.27 - 0.6 = 0.67.
- Pad to EP copper: 2.7 - 0.775 - 1.475 = **0.45**.
- Pad to EP mask opening: 0.57.

**HV pins:**
- VIN (2) is at the bus: 60 V, about 97 V at the TVS clamp.
- SW (8) switches 0-60 V.
- BST (7) is SW + 5.5 V max [p.4 abs max BST-SW].
- EN/UVLO (3) is a divider tap in this design: 8.5 V at 60 V.

**HV gaps:**
- VIN to GND (1): 0.67. VIN to EN/UVLO (3): 0.67.
- BST to PGOOD (6): 0.67. SW to BST: 0.67, with 5.5 V max between them.
- VIN, BST and SW to the EP (GND by layout): 0.45 each.
- All of these exceed 0.25. The 0.45 gaps are below IPC A6's 0.5 mm but fall under the same-part exemption.
- Note 9 allows a narrower EP: at 2.71 mm wide (the mask-opening width) the gaps become 0.57.
- The datasheet asks for the EP to be soldered to GND and connected to the inner ground planes through thermal vias [§7.4.1 item 10, p.25].

## 5. TPS62821DLCR, DLC0008B (VSON-HR-8, 2.0 x 1.5)

**Source:** TI SLVSDV6C, "TPS6282x 5.5-V, 1-A, 2-A, 3-A Step-Down Converter Family", Rev. C (Nov 2017, rev. Nov 2019). URL: https://www.ti.com/lit/ds/symlink/tps62821.pdf.
- Drawing 4224310/A 05/2018: outline p.29, land pattern p.30, stencil p.31.
- Pinout: p.3. No exposed pad.

| Item | Value |
|---|---|
| Body | X 1.4-1.6, Y 1.9-2.1 |
| Height | 1.0 max |
| Terminal | 0.2-0.3 x 0.3-0.5 |
| Pitch | 0.5 |
| Land pad | 8X (0.6) x (0.25), R0.05 |
| Pad centre span | (1.3) |
| Paste | Apertures equal to the pads, **0.1 mm** stencil |
| Mask | NSMD preferred, 0.05 max |

**Pad coordinates:**
- x = ±0.65.
- y = ±0.25 and ±0.75.
- Pins 1-4 run down the left; pins 5-8 run up the right.

**Gaps:**
- Adjacent pads: 0.5 - 0.25 = **0.25**.
- Across the body: 0.70.

**Pin 1 mark:** on the bottom, pin 1's terminal is square-ended; the other terminals are rounded.

No conflicts.

## 6. UCC27517ADBVR, DBV0005A (SOT-23-5), DNP

**Source:** TI SLUSBQ0C, "UCC27517A Single-Channel High-Speed Low-Side Gate Driver with Negative Input Voltage Capability (with 4-A Peak Source and Sink)", Rev. C (Aug 2013, rev. Aug 2015). URL: https://www.ti.com/lit/ds/symlink/ucc27517a.pdf.
- Drawing 4214839/K 08/2024: outline p.29, land pattern p.30, stencil p.31.
- Pinout: p.4: 1 VDD, 2 GND, 3 IN+, 4 IN-, 5 OUT.

| Item | Value |
|---|---|
| Body | X 1.45-1.75, Y 2.75-3.05 |
| Lead span | 2.6-3.0 |
| Height | 1.45 max |
| Lead width | 0.3-0.5 |
| Pitch | 0.95 |
| Land pad | 5X (1.1) x (0.6), R0.05 |
| Pad centre span | (2.6) |
| Paste | Apertures equal to the pads, 0.125 mm stencil |
| Mask | NSMD preferred, 0.07 max |

**Pad coordinates:**
- x = ±1.3.
- Left: pin 1 at y = +0.95, pin 2 at 0, pin 3 at -0.95.
- Right: pin 4 at y = -0.95, pin 5 at +0.95.

**Gaps:**
- Adjacent pads: 0.95 - 0.6 = **0.35**.

**Package note:** outline note 5 says a small "support pin" stub may appear in the middle of the right side. It needs no pad.

No conflicts.

---

## UNVERIFIED items
1. **TPS48000 DGX0019A:** TI's callouts say "20X (1.45)" and "20X (0.3)", but 19 pads are drawn. I took this as a label quirk, since the drawing and Figure 4-1 both show 19 pins.
2. **LM5163 DDA0008B:** the outer thermal-via rows (y = ±1.95) have no dimension of their own. I placed them from the "(1.3) TYP" pitch and checked them by scaling the 10X drawing.
