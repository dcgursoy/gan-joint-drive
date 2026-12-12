# F. DC-link capacitors and power / phase connections: GaN joint drive, Rev A

- **Checked:** 2026-12-06 (all web pages, tools, lifecycle and stock).
- **Design context (from the brief):**
  - 48 V nominal bus, 60 V absolute maximum. Every bus part must be rated ≥100 V.
  - Three LMG2100R044 half-bridges switching at 100 kHz.
  - Phase current 20 A RMS, with 40 A for 2 s.
  - DC-link ripple of about 13 A RMS, mostly at 100 kHz. This is my own estimate and has not been verified.

**Rules followed:**
- Every number comes from a manufacturer document, product page or simulation tool, and is cited.
- Anything that could not be confirmed is marked **UNVERIFIED** with the reason.
- Numbers I calculated are labelled **derived**.

**How the tools behaved:**
- The Read tool's `pages` option fails on this machine (`pdftoppm` is not installed). Saved PDFs were therefore read in two ways:
  - text layer via `pdftotext -layout`;
  - page images rendered with Python `pypdfium2` and then viewed.
- Pages that need JavaScript were read in a browser: Murata PIM, TDK Product Center, Samsung Component Center, KEMET/YAGEO Y-SIM, LCSC and Mouser.
- TDK's own PDFs returned HTTP 403 to scripted download, so the TDK numbers come from the TDK Product Center pages.

Sections 2 and 3 were researched in two separate passes under the same rules, and I spot-checked them:
- Würth 875575961005: 33 µF / 100 V / 1600 mA at 100 kHz and 105 °C / 40 mΩ / 10 × 12.4 mm / 10,000 h. Re-read in its datasheet PDF.
- Amass XT60PW-M: 35 A (ΔT ≤ 85 K), 80 V DC, ≤1.2 mΩ. Re-read in its "Product Specification 2025V0" page image.

---

## 0. Key numbers at a glance

| Item | Result |
|---|---|
| Capacitance left at 48 V DC, 100 V X7R/X7S MLCCs | **27 % to 50 % of nominal**, depending on part (tables 1.2 and 1.3; 2.2–4.7 µF parts: 27 % to 47 %). Best 1210 part: Samsung CL32B475KCIZNWE, 4.7 µF → **1.77 µF** (−62.4 %). Worst: Murata GRM31CC72A475KE11 (1206), 4.7 µF → **1.28 µF** (−72.7 %) |
| MLCC ripple at 100 kHz for ΔT = 20 °C (vendor curves) | 1210 4.7 µF: **2.6 to 3.2 A** per part. 1206 2.2 µF: **1.9 to 2.2 A**. 0805 1 µF: **1.3 to 1.9 A** |
| 0402, 100 V, 0.1 µF, X7R/X7S | **None found** at Murata, TDK or Samsung. KEMET 0402 was not searched |
| 100 V hybrid / polymer bulk capacitors | Only **Würth WCAP-HSG5 / HSAH** (hybrid, 22 and 33 µF) and **Panasonic OS-CON SXV** (polymer, up to 39 µF ≤13 mm) reach 100 V. Panasonic, Chemi-Con, Nichicon, Rubycon and TDK hybrids all stop at **80 V** |
| Bulk ripple per part (100 kHz) | Würth 33 µF: 1.60 A at 105 °C. OS-CON 39 µF: 3.00 A at ≤105 °C. Panasonic FK 33 µF electrolytic: 0.20 A |
| XT60PW-M | 35 A at ΔT ≤ 85 K, **80 V DC** (below the 100 V rule), 100 mating cycles |
| XT30PW | 15 A (UL1977) / 20 A max. **Too small** for 21 A |
| Würth REDCUBE M3 SMT (746600330R / 7466003R) | I_R = 50 A at 20 °C, no ΔT given. Ø8.5 mm pad. No voltage rating given. **No M2 versions** |

---

## 1. 100 V MLCCs for the DC link at each half-bridge

### 1.1 How each vendor's numbers were obtained

| Vendor | Source of the C-vs-DC-bias value | Source of the ripple value | Conditions stated by the vendor | Accuracy of my extraction |
|---|---|---|---|---|
| Murata | "Electrical Characteristics Data" PDF for each part (1 page, "Product specifications in this PDF are as of Dec. 2026"), chart **4. Capacitance-DC Bias Characteristics**. I digitized the curve from the page rendered at 4× | Same PDF, chart **7. Temperature Rise-Ripple Current**, digitized. Log y axis, 1 to 100 °C | DC bias: "1kHz / 1Vrms, LCR meter". Ripple curves: "100kHz / 500kHz / 1MHz 0.5 Rated Voltage" (50 V DC bias). The 0603 and 0805 parts only have 400/500 kHz curves and higher | I checked the digitizer against Murata's own numeric SimSurfing dataset for GRM31CC72A475KE11 (25.0 °C, AC 1 Vrms). It matched within 0.3 percentage points: −14.58 % vs −14.63 % at 10 V, −36.89 % vs −36.80 % at 20 V, −40.88 % vs −40.57 % at 22 V |
| TDK | TDK Product Center part page, "Characteristic Graph" → **DC Bias Characteristic** dataset, read from the page's chart objects | Same page → **Ripple Temperature Rising** (100 kHz / 500 kHz / 1 MHz) | Not stated on the page ("for reference only") | The dataset has points at 40 V and 50 V, so the 48 V value is a linear interpolation (**derived**) |
| Samsung | Samsung Component Center part page → **DC Bias Characteristics** chart data (about 0.55 V steps) | Same page → **Temperature Rise by Ripple Current** (10 k / 100 k / 500 k / 1000 kHz; the 0603 part has 80 / 400 / 800 kHz) | DC bias: "LCR meter, 1kHz, 1Vrms". Ripple test bias not stated | Interpolated between adjacent points (step < 1 V) |
| KEMET (YAGEO) | **Y-SIM / K-SIM3** (https://ksim3.kemet.com/capacitor-simulation), chart "Capacitance vs. Vbias (DC)". Default settings, bias and ambient fields left blank. Cross-checked against specsheet p.2 "Capacitance Change vs. DC Voltage Bias" | Y-SIM "Temp. Rise vs. Ripple Current". This is a **model**: the specsheet says ripple capability "will be factored by thermal resistance (Rth) created by circuit traces" | Specsheet: "These are simulations. This is not a specification!" | Data points every 1 V, so 48 V is read directly |

**Basis for "retained C" (derived).** Vendors give ΔC relative to the part's capacitance at 0 V. I computed retained C = nominal × (1 + ΔC). The real 0 V value can be anywhere inside the ±10 % tolerance. For example, Murata's typical 0 V value for GRM31CC72A475KE11 is 4.83 µF, which would give 1.32 µF at 48 V instead of 1.28 µF. TDK's dataset is already scaled to nominal ("Capacitance(Nom.)").

### 1.2 Candidates, 2.2 to 4.7 µF in 1206 / 1210

| Part number | Size (L × W × T, mm) | C nom | Dielectric | ΔC at 48 V | Retained C at 48 V (derived) | Ripple at 100 kHz for ΔT = 10 °C / 20 °C | ESR at 100 kHz, 0 V |
|---|---|---|---|---|---|---|---|
| **Murata GCM32DC72A475KE02L** (automotive GCM) | 1210: 3.2±0.3 × 2.5±0.2 × 2.0±0.2 | 4.7 µF ±10 % | X7S (EIA) | **−67.8 %** | **1.51 µF** | 2.26 A / **3.21 A** (at 50 V DC) | Chart only, not extracted |
| Murata GRM31CC72A475KE11L | 1206: 3.2±0.3 × 1.6±0.3 × 1.6±0.3 | 4.7 µF ±10 % | X7S (EIA) | −72.7 % | 1.28 µF (1.32 µF on the 4.83 µF typ. basis) | 1.97 A / **2.91 A** (at 50 V DC) | not extracted |
| Murata GRM31CZ72A475KE11L | 1206: same as above | 4.7 µF ±10 % | **X7R per "MURATA" standard, not EIA** (Murata PIM: "Temperature characteristics (complied standard) MURATA") | −72.7 % (same curve as GRM31CC) | 1.28 µF | 1.97 A / 2.91 A | not extracted |
| Murata GCM31CC72A225KE02L | 1206: 3.2±0.2 × 1.6±0.2 × 1.6±0.2 | 2.2 µF ±10 % | X7S | −65.4 % | 0.76 µF | 1.43 A / **2.05 A** (at 50 V DC) | not extracted |
| **TDK C3225X7S2A475K200AB** | 1210: 3.20±0.40 × 2.50±0.30 × 2.00±0.20 | 4.7 µF ±10 % | X7S (±22 %) | −66.0 % | **1.60 µF** (TDK points: 1.953 µF at 40 V, 1.507 µF at 50 V) | 1.82 A / **2.57 A** | 8.2 mΩ |
| TDK C3216X7S2A225K160AB | 1206 (size from LCSC listing; TDK page gives T = 1.60±0.20) | 2.2 µF ±10 % | X7S (±22 %) | −63.5 % | 0.80 µF (0.982 µF at 40 V, 0.759 µF at 50 V) | 1.35 A / **1.91 A** | 14.4 mΩ |
| **Samsung CL32B475KCIZNWE** | 1210: 3.20±0.30 × 2.50±0.20 × 2.00±0.20 | 4.7 µF ±10 % | X7R | **−62.4 %** | **1.77 µF** | 2.26 A / **3.13 A** | 9.9 mΩ |
| Samsung CL31B225KCHSNNE | 1206: 3.20±0.20 × 1.60±0.20 × 1.60±0.20 | 2.2 µF ±10 % | X7R | −62.6 % | 0.82 µF | 1.60 A / **2.23 A** | 15.2 mΩ |
| KEMET C1210C225K1RACTU | 1210: 3.2±0.3 × 2.5±0.2 × 2.0±0.2 | 2.2 µF ±10 % | X7R | **−53.2 %** | 1.03 µF | Y-SIM model: 5.49 A / 7.77 A. **Not comparable** (see red flag 6) | 10.4 mΩ (Y-SIM) |

**Not available, or not recommended:**
- Murata GRM32DC72A475KE01 (1210, 4.7 µF, 100 V, X7S) is **NRND**. Murata names GRM31CC72A475KE11 as the alternative.
- No GRM-series 1210 4.7 µF / 100 V part is "In Production". Murata's in-production 1210 option is the automotive **GCM32DC72A475KE02**.
- At 2.2 µF / 100 V, the only Murata 1206/1210 X7R/X7S parts in production are GCM/GCJ. GRM31CR72A225KA73 is "To be discontinued". GRM32ER72A225KA35 and GRM32DR72A225KA12 are NRND (Murata PIM search "72A225", 2026-12-06).
- TDK C3225X7S2A475**M**200AB is **"Production (NRND)"**. TDK's recommended alternate is the K-tolerance part listed above.
- KEMET Y-SIM returned **"No match found"** for C1210C475K1RAC (1210, 4.7 µF, 100 V, X7R) and C1206C225K1RAC (1206, 2.2 µF, 100 V). In the General Purpose X7R / 100 V / C1210 list, the largest value is 2.2 µF (C1210C225K1RAC).

### 1.3 Candidates, 0.1 to 1 µF in 0402 / 0603 / 0805

| Part number | Size (mm) | C nom | Dielectric | ΔC at 48 V | Retained C at 48 V (derived) | Ripple (frequency): ΔT 10 °C / 20 °C | ESR at 100 kHz |
|---|---|---|---|---|---|---|---|
| Murata GRM21BC72A105KE01L | 0805: 2.0±0.2 × 1.25±0.2 × 1.25±0.2 | 1 µF ±10 % | X7S | −72.3 % | 0.28 µF | **No 100 kHz curve.** 500 kHz: 1.94 A / 2.79 A | not extracted |
| Murata GRM188R72A104KA35D | 0603: 1.6±0.1 × 0.8±0.1 × 0.8±0.1 | 0.1 µF ±10 % | X7R | **−49.6 %** | 0.050 µF | **No 100 kHz curve.** 400 kHz: 0.68 A / 0.97 A | not extracted |
| TDK C2012X7S2A105K125AB | 0805: 2.00±0.20 × 1.25±0.20 × 1.25±0.20 | 1 µF ±10 % | X7S | −68.1 % | 0.32 µF | 100 kHz: 0.89 A / 1.26 A | 27.0 mΩ |
| TDK C1608X7S2A104K080AB | 0603: 1.60±0.10 × 0.80±0.10 × 0.80±0.10 | 0.1 µF ±10 % | X7S | −66.1 % | 0.034 µF | 100 kHz: 0.23 A / 0.32 A | 258 mΩ |
| Samsung CL21B105KCYVPNE (automotive; same chip data as CL21B105KCYZ4NE) | 0805: 2.00±0.20 × 1.25±0.20 × 1.25±0.20 | 1 µF ±10 % | X7R | −66.5 % | 0.34 µF | 100 kHz: 1.32 A / 1.87 A | 24.1 mΩ |
| Samsung CL10B104KC8NNNC | 0603: 1.60±0.10 × 0.80±0.10 × 0.80±0.10 | 0.1 µF ±10 % | X7R | −59.2 % | 0.041 µF | 80 kHz: 0.62 A / about 0.86 A (the curve ends at 19.9 °C) | 232 mΩ |
| KEMET C0603C104K1RACTU | 0603 (KEMET case code) | 0.1 µF ±10 % | X7R | −65.0 % | 0.035 µF | UNVERIFIED (see 1.6) | 261 mΩ (Y-SIM) |
| KEMET C1206C105K1RACTU (1206, outside the requested 0402–0805 range) | 1206 (case code) | 1 µF ±10 % | X7R | −62.8 % | 0.37 µF | UNVERIFIED | 28.4 mΩ (Y-SIM) |

**0402 at 100 V and 0.1 µF: none found.**
- Murata: search "72A104" gave no GRM15/GCM15 X7R/X7S part.
- TDK: C1005X7S2A104K050BC returned 404.
- Samsung: search "CL05B104KC" gave "No data to display".
- KEMET: 0402 was not searched (UNVERIFIED).

**KEMET 0805 at 100 V:** Y-SIM returned "No match found" for C0805C105K1RAC and C0805C474K1RAC.

### 1.4 Lifecycle and stock (all checked 2026-12-06)

The manufacturer's status comes from:
- Murata PIM (search list, and the detail page for GCM32DC);
- TDK Product Center "Product Status";
- Samsung part page "Status";
- YAGEO/KEMET part page, which shows **no lifecycle field**, so KEMET status is UNVERIFIED.

**Sources and access:**
- Digi-Key was read with scripted fetches.
- Mouser blocked scripted requests ("No data for 30s") but worked in a browser.
- LCSC was read in a browser. "SMT Extended" is LCSC's tag for a JLCPCB extended part.

| Part | Mfr status | Digi-Key: stock (status) | Mouser: stock | LCSC (# / stock) |
|---|---|---|---|---|
| GCM32DC72A475KE02L | In Production | **21,762** (Active) | 23,040. **Mouser labels it "End of Life"**, which conflicts with Murata | C913445 / 9,190 |
| GRM31CC72A475KE11L | In Production | 0, 2,000 due 28-Dec-2026 (Active) | 0, 281,244 on order (due 12/24/2026), 53 wk lead | C237304 / **258,770** |
| GRM31CZ72A475KE11L | In Production | 0, 2,000 due 28-Dec-2026 (Active) | 0, 53 wk lead | C2997285 / 8,789 |
| GCM31CC72A225KE02L | In Production | 0, 2,000 due 25-Jan-2027 (Active) | 932 (the K-reel version: 23,185) | C363965 / 5,015 |
| GRM21BC72A105KE01L | In Production | 0, 3,000 due 28-Dec-2026 (Active) | 0, 688,649 on order | C385039 / 5,795 |
| GRM188R72A104KA35D | In Production | **3,412,398** (Active) | 1,331,700 | C77058 / 38,226 |
| C3225X7S2A475K200AB | Production | 0, 1,000 due 23-Dec-2026 (Active) | 0, 44,883 on order | C2167998 / 0 |
| C3216X7S2A225K160AB | Production | 0, 2,000 due 22-Mar-2027 (Active) | **101,713** | C2168259 / 0 |
| C2012X7S2A105K125AB | Production | 0, 2,000 due 29-Jan-2027 (Active) | 1,657 | C2182292 / 0 |
| C1608X7S2A104K080AB | Production | **932,813** (Active) | 329,681 | C2167247 / "Not available now". **LCSC tags it "Not recommended for new"**, which conflicts with TDK |
| CL32B475KCIZNWE | Mass Production | **45,017** (Active) | 32,938 | C7229285 / 0 |
| CL31B225KCHSNNE | Mass Production | 82,725 (Active) | 112,496 | C170101 / no LCSC stock shown; "Other Suppliers 120,000, 6–8 business days" |
| CL21B105KCYVPNE | Mass Production | "not kept in stock" (Active) | Stock not determined | **Not listed** (LCSC showed CL21Y105KCYVPNE, C3887708, instead). CL21B105KCYZ4NE is not at Digi-Key |
| CL10B104KC8NNNC | Mass Production | 0 (Active) | 13,514 | C15725 / "Other Suppliers 1,200,000" |
| C1210C225K1RACTU | **UNVERIFIED** (no field on the YAGEO page; YAGEO store shows "0 IN STOCK") | **270,224** (Active) | 84,803 | C2168116 / 0 |
| C1206C105K1RACTU | UNVERIFIED | 22,154 (Active) | 28,002 | C2178709 / 545 |
| C0603C104K1RACTU | UNVERIFIED | 30,488 (Active) | 2,780 | C19862760 / 0 |

### 1.5 Citations and local files (MLCC)

| Ref | Document / tool | Revision / date | Page and figure | URL / local file |
|---|---|---|---|---|
| M-EC | Murata "Chip Multilayer Ceramic Capacitor – Electrical Characteristics Data", one file per part | "as of Dec. 2026" (footer), retrieved 2026-12-06 | p.1: fig. 4 "Capacitance-DC Bias Characteristics", fig. 7 "Temperature Rise-Ripple Current", header table (size, TC, C, V) | `https://pimapi.murata.com/public/api/pim/v1/characteristics/search/technical?partNum=<PN>%23&productCategoryId=ceramicCapacitorSMD&displayLanguage=en&languageRegion=en-us`, one file for each of GRM31CC72A475KE11, GRM31CZ72A475KE11, GCM32DC72A475KE02, GCM31CC72A225KE02, GRM21BC72A105KE01 and GRM188R72A104KA35 |
| M-SIM | Murata PIM "Characteristic Data (Simsurfing)": C-DC bias dataset for GRM31CC72A475KE11#, "capchange, 25.0degC, AC1Vrms" (used only to validate the digitizer) | retrieved 2026-12-06 | 0 V: 4.827564 µF; 10 V: −14.58 %; 20 V: −36.89 %; 22 V: −40.88 % | Murata PIM characteristics service, the same backend as https://pim.murata.com/en-us/pim/details/?partNum=GRM31CC72A475KE11%23 |
| M-PIM | Murata PIM product search and detail pages (status, dimensions, TC standard) | checked 2026-12-06 | search results "72A475", "72A225", "72A105", "72A104", "72A224"; detail pages GRM32DC72A475KE01# (NRND, alternative GRM31CC72A475KE11#) and GCM32DC72A475KE02# (In Production) | https://pim.murata.com/en-us/pim/search/?productCategoryId=ceramicCapacitorSMD&partNum=72A475&pageSize=100 |
| T-PC | TDK Product Center detailed-information pages: Product Status, Size, Electrical Characteristics, "Characteristic Graph" (DC Bias Characteristic, Ripple Temperature Rising, ESR) | checked 2026-12-06 | web page | https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C3225X7S2A475K200AB (and the same URL with C3216X7S2A225K160AB, C2012X7S2A105K125AB, C1608X7S2A104K080AB). The series catalog `mlcc_commercial_midvoltage_en.pdf` returned **HTTP 403** to download, so it was not read |
| S-PC | Samsung Electro-Mechanics Component Center part pages: Status, Size table, Graph "DC Bias Characteristics (LCR meter, 1kHz, 1Vrms)", "Temperature Rise by Ripple Current", \|Z\|/ESR | page stamp "Created: 2026/12/07 04:16–04:18 KST" (= 2026-12-06 UTC) | web page | https://product.samsungsem.com/mlcc/CL32B475KCIZNW.do (and CL31B225KCHSNN.do, CL21B105KCYVPN.do, CL21B105KCYZ4N.do, CL10B104KC8NNN.do) |
| K-SIM | YAGEO/KEMET Y-SIM (K-SIM3) Capacitor Simulation: "Capacitance vs. Vbias (DC)", "Temp. Rise vs. Ripple Current", "Impedance & ESR" | retrieved 2026-12-06 | tool | https://ksim3.kemet.com/capacitor-simulation |
| K-SS | KEMET specsheet C1210C225K1RACTU | "Generated 12/06/2026" | p.1 dimensions and specifications. p.2 "Capacitance Change vs. DC Voltage Bias" (consistent with Y-SIM: about −55 % at 50 V). p.4 simulation notes | <https://yageogroup.com/component-documentation/download/specsheet/C1210C225K1RACTU?lang=en> |
| K-DS | KEMET datasheet "SMD MLCC, X7R Dielectric, 6.3–250 VDC (Commercial Grade)" | **C1002_X7R (2026-09-01)**, 22 pages | p.1 overview (series range) | <https://yageogroup.com/component-documentation/download/datasheet/C1210C225K1RACTU?lang=en> |
| K-PP | YAGEO part page for C1210C225K1RACTU (alias C1210C225K1RAC7800): specs, "0 IN STOCK", no lifecycle field | checked 2026-12-06 | web page | https://yageogroup.com/products/Capacitors/part/C1210C225K1RACTU |

**Scripts and images.** The scripts I wrote to render and digitize the charts (`render.py`, `digitize.py`, `montage.py`) and the rendered chart images were working files and are not kept in the repo.

### 1.6 MLCC: UNVERIFIED items and red flags

**UNVERIFIED**
- **KEMET ripple capability.** Y-SIM shows the ripple chart for only one part at a time. Its thermal model (trace Rth) is not stated, so only the C1210 value is quoted, and it is not comparable (red flag 6).
- **KEMET lifecycle.** The YAGEO part page has no status field. Digi-Key says Active.
- **Measurement temperature for TDK, Samsung and KEMET DC-bias data.** It is not stated on their pages. Murata's numeric dataset says 25 °C.
- **Murata ESR at 100 kHz.** It is only available as a log-log chart (fig. 3), and I did not extract it.
- **Murata 100 kHz ripple for the 0603 and 0805 parts.** Murata publishes those curves only at 400/500 kHz and above.
- **KEMET 0402 at 100 V.** Not searched.

**Red flags**
1. **DC-bias loss is severe.** At 48 V every candidate keeps only 27 % to 50 % of its nominal capacitance (27 % to 47 % for the 2.2–4.7 µF parts). A "4.7 µF" 1210 behaves like 1.5 to 1.8 µF, and a 1206 like 1.3 µF. Size the ceramic capacitance from the 48 V figures, not the nominal values.
2. **X7R / X7S says nothing about DC bias.** These codes describe temperature behaviour only. The X7S parts (TDK, Murata) and the X7R parts (Samsung) here lose similar amounts. At 0603 / 0.1 µF, Murata X7R keeps 50 % while TDK X7S keeps 34 %.
3. **GRM31CZ72A475KE11 is "X7R" to Murata's own standard, not the EIA one** (Murata PIM, "complied standard: MURATA"). Its DC-bias and ripple curves are identical to the X7S GRM31CC72A475KE11. Do not quote it as an EIA X7R part.
4. **Lifecycle labels conflict.**
   - Mouser marks GCM32DC72A475KE02L "End of Life", but Murata's detail page says "In Production" (2026-12-06).
   - LCSC tags C1608X7S2A104K080AB "Not recommended for new", but TDK says "Production".
   - Ask the distributors or manufacturers to confirm before committing.
5. **Stock is thin for the TDK and Murata 1206/1210 parts.** Digi-Key has 0 of most of them, with restock dates from Dec-2026 to Mar-2027. The best-stocked 1210 options are Samsung CL32B475KCIZNWE (45k at Digi-Key, 33k at Mouser) and Murata GCM32DC72A475KE02L (21.8k / 23.0k).
   - On LCSC, Murata GRM31CC72A475KE11L (258,770) is the most available, as a JLCPCB extended part.
6. **The ripple figures cannot be compared across vendors.**
   - Murata, TDK and Samsung publish typical measured self-heating curves. On those, a 1210 4.7 µF part reaches ΔT = 20 °C at about 2.6 to 3.2 A at 100 kHz.
   - KEMET Y-SIM gives 7.8 A for a 1210 2.2 µF part with similar ESR (10 mΩ), because it uses a model that depends on trace Rth. Treat that number as optimistic until it is measured on the real board.
7. **At 100 kHz most of the ripple will not flow in the MLCCs** (derived, first-order, ESL ignored):
   - One GCM32DC72A475KE02 at 48 V (1.51 µF) has |Z| ≈ X_C = 1/(2π·100 kHz·1.51 µF) ≈ **1.05 Ω**.
   - One Würth 33 µF hybrid (875575961005) has X_C ≈ 48 mΩ and ESR ≤ 40 mΩ, so |Z| ≈ **63 mΩ**.
   - The 100 kHz fundamental of the 13 A estimate will therefore go mostly into the bulk capacitors. The MLCCs mainly carry the switching-edge harmonics and provide the hot-loop decoupling.
   - The real split needs a simulation that includes layout inductance.

---

## 2. Bulk capacitors (100 V)

Researched in a separate pass under the same rules. Its figures and citations are reproduced below. I re-read the Würth 875575961005 datasheet myself and it matches.

### 2.1 Which families reach 100 V

| Family | Highest rated voltage found | Source |
|---|---|---|
| Panasonic hybrid: ZA, ZC, ZK, ZKU, ZS, ZSU, ZU, ZUU, ZE, ZF, ZT, ZTU, ZV, ZVU, ZL, plus the radial -A versions | **80 V** (ZA, ZC, ZS, ZSU, ZA-A, ZC-A). ZT, ZU and ZV stop at 63 V. ZK stops at 35 V | Panasonic hybrid line-up page [P-HYB] |
| Chemi-Con hybrid: HXF, HXE, HXK, HXJ, HXC, HXD, HSE, HSC, HSD | **80 V** (HXF, HXC, HXD, HSC, HSD). HXE stops at 63 V. No "HXB" appears in the 2026 table | [CC] |
| Chemi-Con conductive polymer (PX\*, PS\*) | 35 V | [CC] |
| Nichicon hybrid: GYA, GYB, GYC, GYD, GYE, GYF | **80 V** (GYA, GYB and GYC cover 16–80 V) | [N-HYB] |
| Nichicon PCV polymer chip | 16–125 V. At **100 V the largest value is 18 µF** (6.8, 10, 12 and 18 µF; surge 115 V), so nothing in 22–100 µF | [N-PCV] p.3 |
| Rubycon hybrid: CJV, CHV, PFV, PEV, PJV, PKV and others | **80 V** | [RUB] |
| TDK hybrid: B409xx, B40x50 | **80 V** | [TDK] |
| Würth hybrid SMD: WCAP-HSG5 (105 °C) and WCAP-HSAH (125 °C) | **100 V** (series range 16–100 V). At 100 V only 22 µF and 33 µF are listed | [W-INFO], [W-HSG5], [W-HSAH] |
| Panasonic OS-CON SXV (SMD polymer) | **100 V** (series 63–100 V) | [P-OSL], [P-OS] |
| Panasonic FK (standard low-impedance SMD) | 100 V | [P-AL] |

### 2.2 Candidates (all rated 100 V)

| # | Part number | Series / type | C | D × H (mm) | ESR max, 100 kHz, 20 °C | Rated ripple at 100 kHz | Endurance | Leakage max | Height class |
|---|---|---|---|---|---|---|---|---|---|
| A | Würth **875575957003** | WCAP-HSG5 hybrid, surge 125 V | 22 µF | 10.0 × 10.5 (±0.3) | 45 mΩ | 1.50 A at 105 °C | 10,000 h at 105 °C | 22 µA | ≈10 mm (10.5) |
| B | Würth **875575961005** | WCAP-HSG5 hybrid, surge 125 V | 33 µF | 10.0 × 12.4 (±0.3) | 40 mΩ | 1.60 A at 105 °C | 10,000 h at 105 °C | 33 µA | ≤13 mm |
| C | Würth **875585961005** | WCAP-HSAH hybrid, surge 125 V | 33 µF | 10.0 × 12.4 (±0.3) | 40 mΩ | 1.36 A at 125 °C | 4,000 h at 125 °C | 33 µA | ≤13 mm |
| D | Panasonic **100SXV27MX** | OS-CON SXV polymer | 27 µF | 8.0 × 11.9 | 40 mΩ (100–300 kHz) | 2.35 A at ≤105 °C; 0.73 A at 105–125 °C | 1,000 h at 125 °C | 135 µA | ≤13 mm |
| E | Panasonic **100SXV39M** | OS-CON SXV polymer | 39 µF | 10.0 × 12.6 | 30 mΩ (100–300 kHz) | 3.00 A at ≤105 °C; 0.94 A at 105–125 °C | 1,000 h at 125 °C | 195 µA | ≤13 mm |
| F | Panasonic **EEE-FK2A330P** | FK standard low-Z electrolytic | 33 µF | 10.0 × 10.2 | **Not specified**. Impedance ≤0.70 Ω (catalog); see red flag 6 | 0.20 A at 105 °C | 2,000 h at 105 °C | 0.01CV = 33 µA (derived) | ≈10 mm (10.2) |

**Frequency multipliers:**
- Würth: 1.0 from 100 to 500 kHz; 1.05 from 500 kHz to 1 MHz.
- OS-CON: 1.0 from 100 to 500 kHz.
- FK: 1.00 at 100 kHz and above.

**Other variants:**
- Würth 875585957003 (HSAH): 22 µF, 10 × 10.5 mm, 45 mΩ, 1.20 A at 125 °C, 4,000 h at 125 °C (rev 001.001, 2023-03-24).
- Over 13 mm tall:
  - Panasonic FK EEV-FK2A470Q: 47 µF, 12.5 × 13.5 mm.
  - EEV-FK2A101M: 100 µF, 16 × 16.5 mm, 0.793 A.

### 2.3 Citations (bulk)

| Tag | Document | Rev / date | Page | Table / section |
|---|---|---|---|---|
| [P-OS] | Panasonic "Products Catalog, Conductive Polymer Aluminum Solid Capacitors", AAB8000COL87.pdf | 2026.10 (page footer 30-Oct-26) | printed p.28–29 (PDF 30–31) | SXV "Specifications"; "Characteristics list" notes \*1 and \*2; "Frequency correction factor" |
| [P-OS] | same | same | printed p.2–3 (PDF 4–5) | "Matters to Be Observed When Using This Product" (transient voltage, rush current) |
| [P-OSL] | Panasonic OS-CON line-up, https://industrial.panasonic.com/ww/products/pt/os-con/lineup | checked 2026-12-06 | – | SXV is the only SMD series that reaches 100 V |
| – | Panasonic part pages …/os-con/models/100SXV39M, /100SXV27MX, /100SXV22M | checked 2026-12-06 | – | Ratings; the NRFND label on 100SXV22M |
| [P-AL] | Panasonic "Products Catalog, Aluminum Electrolytic Capacitors, Surface Mount Type", RDE0000COL99.pdf | 2026.4 (footer 10-Feb-26) | printed p.54 (PDF 56); p.57 (PDF 59) | FK "Specifications" and "Frequency correction factor"; FK "Characteristics list", 100 V rows |
| [P-HYB] | Panasonic hybrid line-up, https://industrial.panasonic.com/sa/products/pt/hybrid-aluminum/lineup | checked 2026-12-06 | – | Series list |
| [W-DS] | Würth datasheets 875575957003 (rev 001.002), 875575961005, 875585961005 and 875585957003 (rev 001.001), all dated 2023-03-24, at https://www.we-online.com/components/products/datasheet/&lt;code&gt;.pdf | as listed | p.1/9; p.2/9 | "Electrical Properties", "General Information"; "Multiplier for Ripple Current vs. Frequency", "Lifetime Performance" |
| [W-HSG5] / [W-HSAH] / [W-INFO] | we-online.com product pages for WCAP-HSG5, WCAP-HSAH and the hybrid info page | checked 2026-12-06 | – | Part lists, status |
| [CC] | Chemi-Con "Aluminum Electrolytic Capacitors", CAT. No. E1001A Ver.2 2026 (al-all-e.pdf) | PDF metadata 2026-10-14 | PDF p.6 | "Capacitor Series Table, Contents" |
| [N-HYB] | Nichicon hybrid catalog CAT.8100N (e-hybrid_aluminum.pdf) | PDF metadata 2024-11-07 | PDF p.1, 3, 5, 7, 9, 11, 13 | "Specifications" tables |
| [N-PCV] | Nichicon PCV, CAT.8100M (nichicon.co.jp …/catalog_pdf/e-pcv.pdf) | PDF metadata 2023-08-23 | p.1, p.3 | Specifications; ratings table |
| [RUB] | https://www.rubycon.co.jp/en/products/hybrid/ | checked 2026-12-06 | – | Series table |
| [TDK] | tdk-electronics.tdk.com product-catalog page for hybrid polymer capacitors | checked 2026-12-06 | – | Series table |

**Datasheets.**

| Source | Document |
|---|---|
| <https://industrial.panasonic.com/cdbs/www-data/pdf/AAB8000/AAB8000COL87.pdf> | OS-CON catalog |
| <https://industrial.panasonic.com/cdbs/www-data/pdf/RDE0000/RDE0000COL99.pdf> | Panasonic SMD aluminum catalog |
| <https://www.chemi-con.co.jp/products/relatedfiles/capacitor/catalog/al-all-e.pdf> | Chemi-Con E1001A |
| <https://www.nichicon.com/getmedia/bf6a4a11-1a12-49ef-a02a-dfd185bc6e42/e-hybrid_aluminum.pdf> | Nichicon hybrid |
| <https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-pcv.pdf> | Nichicon PCV |
| <https://www.we-online.com/components/products/datasheet/875585961005.pdf> | Würth 875585961005 |
| <https://www.we-online.com/components/products/datasheet/875585957003.pdf> | Würth 875585957003 |
| <https://www.we-online.com/components/products/datasheet/875575961005.pdf> | Würth 875575961005 |
| <https://www.we-online.com/components/products/datasheet/875575957003.pdf> | Würth 875575957003 |

### 2.4 Lifecycle and stock (bulk, checked 2026-12-06)

| Part | Manufacturer status | Digi-Key | LCSC |
|---|---|---|---|
| 875575957003 | Active (we-online) | 91 in stock; Active; 31-week lead time | Not found (UNVERIFIED) |
| 875575961005 | Active | 489; Active; 31 wk | Not found (UNVERIFIED) |
| 875585961005 | Active, "Expected lifetime: >10 years" | 96; Active; 31 wk | Not found (UNVERIFIED) |
| 100SXV27MX | No NRFND label on the Panasonic page or catalog p.29 | **0**, 399 due 2027-05-03; 55 wk | Not found. LCSC lists only the NRFND siblings 100SXV27M (C3274999) and 100SXV22M (C347571) |
| 100SXV39M | No NRFND label | **0**, 400 due 2027-05-03; 55 wk | Not found (UNVERIFIED) |
| EEE-FK2A330P | No label (Panasonic page) | about 25,792 (the page also showed 26,792); 37 wk | **Listed, C178571** (stock not shown on the product page) |

Notes:
- Mouser did not respond to scripted requests, so Mouser stock for the bulk parts is UNVERIFIED. It was not retried in a browser.
- LCSC's search could not be reached by script (JavaScript only, API 403). LCSC listings were found through web search, so "not found" means unconfirmed.

### 2.5 How many parts 13 A needs (derived; ripple rating only)

N = ceil(13 A ÷ rated ripple per part). This assumes the bulk capacitors carry the whole 13 A, shared equally. The 13 A is my own unverified estimate. Section 1.6, red flag 7, explains why the bulk capacitors carry most of the 100 kHz ripple.

| Part | Ripple used | N (total C) |
|---|---|---|
| A: 875575957003 | 1.50 A at 105 °C | 9 (198 µF) |
| B: 875575961005 | 1.60 A at 105 °C | 9 (297 µF) |
| C: 875585961005 | 1.36 A at 125 °C | 10 (330 µF) |
| D: 100SXV27MX | 2.35 A at ≤105 °C / 0.73 A above 105 °C | 6 / 18 |
| E: 100SXV39M | 3.00 A at ≤105 °C / 0.94 A above 105 °C | 5 / 14 |
| F: EEE-FK2A330P | 0.20 A | 65 |

Area check (derived): nine 10 mm cans need about 9 × 10.3² ≈ 950 mm². That is about a third of one side of a 60 mm disc (2,827 mm²).

### 2.6 Bulk: UNVERIFIED items and red flags

**UNVERIFIED**
- Lifetime at the actual operating temperature. This needs Würth REDEXPERT (registration required) or Panasonic's tool. The OS-CON catalog gives no lifetime formula.
- FK ESR at 100 kHz. Panasonic gives only impedance.
- Mouser stock, and LCSC listing for the Würth and OS-CON parts.
- How the ripple current splits between the MLCCs and the bulk capacitors.

**Red flags**
1. **Of the families checked, only Würth (WCAP-HSG5 / HSAH) offers a 100 V hybrid SMD part.** Panasonic, Chemi-Con, Nichicon, Rubycon and TDK hybrids all stop at 80 V.
2. **No 100 V part in 22–100 µF is ≤10.0 mm tall.** The closest are FK at 10.2 mm and Würth at 10.5 mm. The only ≤10 mm 100 V polymer part found was 100SXV15MX (15 µF, 10 × 7.9 mm), and it is NRFND.
3. **Nothing at 47 µF or more is ≤13 mm tall.** The largest are 39 µF (OS-CON) and 33 µF (Würth). Reaching 100 µF needs FK at 16 × 16.5 mm.
4. **OS-CON SXV has several drawbacks:**
   - Digi-Key stock is 0, with a 55-week lead time.
   - Above 105 °C the ripple rating drops to about 31 %.
   - Endurance is only 1,000 h at 125 °C.
   - The catalog gives no surge allowance: transient and pulse voltage must stay ≤ rated voltage.
   - A protection circuit is required if rush current exceeds 10 × the allowable ripple current, i.e. 30 A for 100SXV39M [P-OS p.2–3]. A hot-plugged 48 V supply therefore needs inrush limiting.
5. **The Würth ripple ratings are at different temperatures** (HSG5 at 105 °C, HSAH at 125 °C), so they cannot be compared directly. The surge rating is 125 V for 1,000 cycles of 30 s on, 330 s off.
6. **The FK impedance figures disagree.** The catalog gives 0.70, with the unit lost in text extraction but consistent with Ω. The Panasonic part page says "70.00 mΩ". Check this visually before relying on either.
7. **LCSC's parametric data for EEEFK2A330P is wrong on life.** LCSC says "5000hrs@105℃"; the catalog gives 2,000 h for Φ10 × 10.2 parts without the "G" suffix.
8. **80 V parts break the ≥100 V rule.** Examples: Würth HSAH 875586161006 (68 µF, 10 × 12.4 mm, 1.54 A) and Panasonic ZA/ZC/ZS. A 60 V absolute maximum is 75 % of an 80 V rating. Using any of them needs an explicit written waiver of the rule, so none is recommended.

---

## 3. Power and phase connections

Researched in a separate pass under the same rules. I re-checked the XT60PW-M specification page image myself (Amass "Product Specification XT60PW-M30.G.Y.T, Version 2025V0", p.2 §3 table). It confirms 35 A (ΔT ≤ 85 K), 80 V DC, ≤1.2 mΩ, operating range −20 to 120 °C, and **durability 100 cycles**. The first pass did not report the durability figure.

### 3.1 Ratings, with their stated conditions

| Part | Rated current (conditions) | Pulse rating | Rated voltage | Contact R | Source |
|---|---|---|---|---|---|
| **Amass XT60PW-M** (LCSC-hosted sheet: XT60PW-M30.G.Y.T) | 35 A, ΔT ≤ 85 K. No wire size or ambient given | **UNVERIFIED** (none given) | **80 V DC** | ≤1.2 mΩ | [A3], p.2 §3 table |
| XT60PW (catalog) | 35 A MAX (Δ < 85 °C) | – | "耐电压 Max Voltage 500 V DC" (withstand voltage) | – | [A1] p.17 |
| XT60PW-F/M (product page) | 35 A MAX (△≤85K) | – | 额定电压 ≤80 V DC (rated voltage) | "≤1.2MΩ" (typo for mΩ) | [A2b] |
| **Amass XT30PW-M** (LCSC-hosted sheet) | 15 A (UL1977). Temperature rise "15A 4h <60℃" | Row is garbled ("&A 1min <80℃ … 30A") | DC 500 V (UL1977) | 1.20 mΩ | [A4] p.2 §5 |
| XT30PW (catalog / product page) | 20 A MAX (Δ < 85 °C) | – | Catalog: 500 V DC "Max Voltage". Page: 耐电压 600 V DC (withstand); no rated voltage given | Page: "≤1.5MΩ" (typo) | [A1] p.10; [A2a] |
| XT30PW wire table | 16#: 20 A at 60 °C ambient, 25 A at 85 °C. 18#: 15 / 20 A. 20#: 10 / 15 A | – | – | – | [A4] p.2 §6 |
| **Amass XT30U-M** (cable side) | 20 A MAX (16AWG / △<85K) | – | **80 V DC** (page). Catalog: "Max Voltage 500 V DC" | ≤1.2 mΩ | [A2c]; [A1] p.9 |
| **Würth 746600330R** (WP-SMBU SMT, M3, 3 mm tall) | I_R 50 A. "Operating current depends on PCB, cable lug and cross section of the cable." No ΔT or ambient given | – | Not specified | – | [W1] p.1 |
| **Würth 7466003R** (WP-SMBU SMT, M3, 5 mm tall) | I_R 50 A max at 20 °C, same note | – | Not specified | – | [W2] p.1 |
| **Würth 74650073R** (WP-THRBU THR, M3) | I_R 50 A max at 20 °C, same note | – | Not specified | – | [W3] p.1 |
| **Würth 7461057** (WP-BUTR press-fit, M3) | I_R 100 A at 20 °C, same note | – | Not specified | – | [W4] p.1 |
| **Keystone 8199 / 8197 / 7786** (6-32 screw) | "Rated: 30 Amps", no conditions | – | Not given | – | [K1] p.74 |
| **Keystone 8196 / 7787** (10-32 screw) | "Rated: 30 Amps", no conditions | – | Not given | – | [K1] p.74 |

Würth REDCUBE has **no M2 or M2.5** part. The smallest internal thread in the SMT, THR and press-fit tables is M3 (we-online category pages). All the Würth parts are rated −55 to +150 °C, with 0.5 N·m tightening torque for M3.

### 3.2 Footprint and size

| Part | Body (mm) | PCB pattern | Plan area | Source |
|---|---|---|---|---|
| XT60PW-M | 18.20 × 15.50 × 8.40 (±0.30) | 2× Ø2.90 (+0.10/0) power holes at 7.20 pitch. 2× 1.90 × 0.80 slots, 13.50 apart, 6.00 from the pin row | ≈282 mm² | [A3] p.2; [A2b] drawing |
| XT30PW-M | 13.95 × 13.30 × 5.15 | Product page: 2× Ø1.80 (+0.20/0) at 5.00, 2× Ø1.10 (+0.20/0) at 11.00, offset 10.00. The LCSC sheet says **Ø1.90 / Ø1.00** (conflict) | ≈186 mm² | [A2a]; [A4] p.3 |
| 746600330R | Ø7.0, 3.0 tall (4.0 including spigot) | Ø8.5 solder pad with Ø4.2 NPTH | ≈57 mm² | [W1] |
| 7466003R | Ø7.0, 5.0 tall | Ø8.5 pad with Ø4.2 NPTH | ≈57 mm² | [W2] |
| 74650073R | 7.0 × 7.0 × 3.0 | 4× Ø1.85 vias on a 5.87 × 5.87 grid, Ø3.2 pads, centre NPTH. PCB 1.6–2.0 mm | 49 mm² | [W3] |
| 7461057 | 7.0 × 7.0 × 6.0 (9.5 overall) | 6 press-fit pins, 2.54 pitch × 5.08 row spacing. Drill Ø1.60 −0.03; finished Ø1.475 ±0.05 (chemical finish) or Ø1.45 (HASL). PCB 1.6–3.2 mm | 49 mm² | [W4] |
| Keystone 8199 | 12.9 × 7.9, 6.3 tall | 6× Ø1.93 holes on a 10.0 × 7.0 grid, 5.0 pitch | ≈102 mm² | [K1] |
| Keystone 8196 | 11.9 × 11.9, 11.5 tall | 6× Ø2.6 holes on a 10.4 × 10.8 grid | ≈142 mm² | [K1] |

**Fit on a 60 mm disc (derived).** The disc has about 2,827 mm².
- Five REDCUBE SMT terminals (DC+, DC−, U, V, W) use ≈285 mm², about 10 % of one side.
- One XT60PW-M plus three REDCUBEs use ≈455 mm², about 16 %.

### 3.3 Soldering wire directly into plated through-holes

| Wire (Alpha Wire) | Conductor Ø | Insulation OD | DCR at 20 °C | Source |
|---|---|---|---|---|
| 14 AWG 41/30 tinned, PN 3079 | 0.074 in (1.88 mm) | 0.138 in | 2.8 Ω/kft | [AW1] p.2, p.5 |
| 14 AWG 19/.0147 bare, PN 461419 | 0.074 in (1.88 mm) | 0.138 in | 2.6 Ω/kft | [AW2] |
| 14 AWG solid, PN 541401 | 0.064 in (1.63 mm) | 0.106 in | 2.5 Ω/kft | [AW3] |
| 16 AWG 26/30 tinned, PN 3077 | 0.060 in (1.52 mm) | 0.124 in | 4.4 Ω/kft | [AW4] |
| 16 AWG solid, PN 3057/1 | 0.051 in (1.30 mm) | 0.083 in | 4.2 Ω/kft | [AW5] |

**Hole size.**
- The rule usually quoted from IPC-2222 is: minimum hole = maximum lead diameter + 0.25 mm (Level A), + 0.20 mm (Level B) or + 0.15 mm (Level C).
- That wording comes from a secondary tutorial (pcb-3d.com). IPC-2222 Table 9-6 itself is paywalled, so this rule is **UNVERIFIED** against the standard.
- Level A applied to the diameters above gives these minimum finished holes (derived): 14 AWG stranded ≈2.13 mm; 14 AWG solid ≈1.88 mm; 16 AWG stranded ≈1.77 mm; 16 AWG solid ≈1.55 mm.
- The Würth CBT design-rules poster (v2.2, 12.2022) gives no lead-to-hole rule.
- The ampacity of 14 and 16 AWG wire is **UNVERIFIED**. The Alpha Wire spec sheets give none, and the catalog ampacity table could not be retrieved.

### 3.4 Lifecycle and stock (checked 2026-12-06)

| Part | Manufacturer status | Digi-Key | Mouser | LCSC (JLCPCB proxy) |
|---|---|---|---|---|
| XT60PW-M | No status shown on the Amass page | Not carried | Timed out (scripted fetches) | C98732, 88,798, lifecycle "normal" |
| XT60PW-F | – | – | – | C428722, 84,577 |
| XT30PW-M30.G.Y | – | – | – | C431092, 99,394 |
| XT30U-M / XT30UPB-M | – | – | – | C99101, 83,840 / C428721, 91,285 |
| 746600330R / 7466003R / 74650073R / 7461057 | Würth: "Active, expected lifetime >10 years" | Active: 15,399 / 4,737 / 11,646 / 19,105 | Not checked (Mouser timed out) | **Not found**, so assume not available at JLCPCB |
| Keystone 8199 / 8196 | keyelco.com returns 403, so **UNVERIFIED** | Active: 92,237 / 22,986 | Not checked (Mouser timed out) | 8196 C238176: 35. 8199-3 C238179: 0. 8197 C238177 listed |

### 3.5 Citations and local files (connectors)

| Ref | Document | Rev / date | Source |
|---|---|---|---|
| A1 | Amass XT系列产品样册 (XT series catalog), china-amass.com `/public/upload/20260207/7fa24f5a…pdf`, pp. 9, 10, 17 spec tables | No revision printed. PDF dated 2026-02-07 | <https://www.china-amass.com/public/upload/20260207/7fa24f5a6f35ec66c7a115c07a34ab06.pdf> |
| A2a/b/c | Amass product pages `/biao/273.html` (XT30PW), `/biao/289.html` (XT60PW), `/biao/268.html` (XT30U): "产品参数" (product parameters) sections and drawings | Drawings uploaded 2024-11-12 / 2024-11-14 | Drawing PNGs in the same folder (`…-lhy2ut`, `…-cn7ig7`, `…-cwwp44`, `…-75fbza`, `…-pxoawo`, `…-rx1oe2`, `…-kniq16`, `…-j9dj2c`) |
| A3 | Amass Product Specification XT60PW-M30.G.Y.T (LCSC-hosted), p.2 | **Version 2025V0** | <https://datasheet.lcsc.com/datasheet/pdf/e258adf1ce44622bb05a5787d35fc0fa.pdf?productCode=C98732> |
| A4 | Amass Product Specification XT30PW20/30-M (LCSC-hosted), pp. 2–3 | No version printed | <https://datasheet.lcsc.com/datasheet/pdf/f40c503d729038bd14858056d73ccb74.pdf?productCode=C431092> |
| W1 | Würth 746600330R datasheet, p.1 | 001.004, 2022-02-09 | <https://www.we-online.com/components/products/datasheet/746600330R.pdf> |
| W2 | Würth 7466003R datasheet, p.1 | 001.004, 2023-07-03 | <https://www.we-online.com/components/products/datasheet/7466003R.pdf> |
| W3 | Würth 74650073R datasheet, p.1 | 002.002, 2022-08-01 | <https://www.we-online.com/components/products/datasheet/74650073R.pdf> |
| W4 | Würth 7461057 datasheet, p.1 | 001.003, 2025-09-16 | <https://www.we-online.com/components/products/datasheet/7461057.pdf> |
| K1 | Keystone catalog p.74 "PC Screw Terminals" (keyelco.com/userAssets/file/K75p74.pdf) | No revision printed | <https://www.keyelco.com/userAssets/file/K75p74.pdf> |
| AW1–5 | Alpha Wire Customer Specifications 3079, 461419, 541401, 3077, 3057/1: p.2 Construction, p.5 Properties | Generated 2026-12-06, no revision | 3079: <https://www.alphawire.com/disteAPI/SpecPDF/DownloadProductSpecPdf?productPartNumber=3079>. 3077: <https://www.alphawire.com/disteAPI/SpecPDF/DownloadProductSpecPdf?productPartNumber=3077>. 461419, 541401 and 3057/1: the same URL with productPartNumber=461419, 541401 or 3057/1 |

### 3.6 Connectors: red flags and UNVERIFIED items

1. **XT60PW is rated 80 V DC, below the 100 V rule.** Both the Amass product page and the 2025V0 specification say so; the catalog's "500 V DC" is a withstand (耐电压) figure. 80 V still covers the 60 V maximum, but it needs a written exception. The same applies to XT30U (80 V DC).
2. **XT30PW cannot carry the load.** It is rated 15 A (UL1977), or 20 A MAX at ΔT < 85 K, which is below both the 21 A input and the 20 A RMS phase current.
3. **XT60PW's 35 A means an 85 K temperature rise.** With a 120 °C maximum operating temperature, that only works at about 35 °C ambient. The temperature rise at 21 A and any 40 A / 2 s pulse rating are **UNVERIFIED**. XT60PW-M is also rated for only **100 mating cycles**.
4. **Amass documents disagree with each other.**
   - XT30PW hole sizes: product page Ø1.80/1.10 vs LCSC sheet Ø1.90/1.00.
   - Contact resistance is printed "MΩ" (a typo for mΩ).
   - In the XT30PW wire table the higher ambient gets the higher current. Do not use that table.
5. **REDCUBE datasheets state no test conditions** beyond "@ 20 °C" and the note that current depends on PCB, lug and cable. Temperature rise is UNVERIFIED and no voltage rating is given. There are no M2 versions, and none of the four Würth terminals was found on LCSC.
6. **Keystone "30 Amps" has no conditions** (UNVERIFIED). The threads are US sizes (6-32 and 10-32), not M2/M3, and keyelco.com blocks automated access.
7. **14/16 AWG ampacity and the IPC hole rule are UNVERIFIED** against primary sources.

---

## 4. Consolidated UNVERIFIED list

**MLCC**
- KEMET ripple, except the C1210 Y-SIM model value, which is not comparable anyway.
- KEMET lifecycle.
- Measurement temperature for the TDK, Samsung and KEMET DC-bias data.
- Murata ESR at 100 kHz.
- Murata 100 kHz ripple for the 0603/0805 parts.
- KEMET 0402 options.

**Bulk**
- Lifetime at the real operating temperature.
- FK ESR at 100 kHz.
- Mouser stock, and LCSC listing for the Würth and OS-CON parts.

**Connectors**
- XT60PW temperature rise at 21 A and its pulse rating.
- REDCUBE temperature rise and voltage rating.
- Keystone rating conditions and lifecycle.
- The IPC-2222 hole rule (secondary source only).
- 14/16 AWG ampacity.

**System**
- The 13 A ripple estimate.
- The MLCC/bulk ripple split, which needs a simulation including layout ESL.
