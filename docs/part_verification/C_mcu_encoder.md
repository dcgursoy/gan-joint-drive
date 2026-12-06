# C: MCU (STM32G474) and on-axis encoder (AS5047P) for the Rev A GaN drive

Checked on 2026-12-06. Every number below comes from the document or page named next to it. Lines marked **derived** are my own arithmetic on cited numbers. Lines marked **UNVERIFIED** could not be confirmed from a manufacturer source, and the reason is given.

## 0. How this was done, and the sources

**Reading method.** WebFetch saved each PDF locally. The Read tool's `pages` rendering failed on this machine ("pdftoppm is not installed"). Instead I extracted the text and tables of the saved PDFs with `pdftotext -layout` (xpdf 4.00) and `pdfplumber`, and read the table rows myself. Where the column alignment was ambiguous I checked the word x-coordinates (AS5047P Figure 8). RM0440 is 39 MB, which is over WebFetch's 10 MB limit. I streamed it with curl into memory, parsed it with pypdf, and did not save it.

**Page numbers.** ST documents use the printed page number, which matches the PDF page. In the ams-legacy AS5047P/AS5047U PDFs I cite the printed "ams Datasheet Page N". The PDF page index is N + 2 because Infineon added a cover page. For other documents, "PDF p." is the PDF page index.

| Document | Rev / date | Source URL | Local saved file |
|---|---|---|---|
| ST DS12288, STM32G474xB/xC/xE datasheet | Rev 6, 16-Nov-2021 (Table 125, p.235). This is the copy st.com serves today; two fetches returned identical files (same MD5). | https://www.st.com/resource/en/datasheet/stm32g474cb.pdf (also .../stm32g474re.pdf) | `C:\Users\dcgur\.claude\projects\C--Users-dcgur-OneDrive-Desktop-Portfolio-Projects\0c64e805-033b-45ae-9ca8-7cba1948e7c3\tool-results\webfetch-1796582264120-si8ge0.pdf` (identical copy: `...\webfetch-1796582362763-guiutn.pdf`) |
| ST RM0440, STM32G4 reference manual | Rev 9, March 2025 (p.1) | https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf | Not saved (streamed, 2140 pages) |
| ST DS12589, STM32G431x6/x8/xB | Rev 6, October 2021 (p.1) | https://www.st.com/resource/en/datasheet/stm32g431cb.pdf | `...\tool-results\webfetch-1796583242050-s8fvj2.pdf` |
| ST DS13122, STM32G491xC/xE | Rev 4, April 2024 (p.1) | https://www.st.com/resource/en/datasheet/stm32g491ce.pdf | `...\tool-results\webfetch-1796583241240-cnqtwt.pdf` |
| AS5047P datasheet (ams legacy document, Infineon cover page) | ams [v2-00] 2021-Jul-22. The Infineon product page lists it as "02_00, Jun 25, 2026". Two Infineon URLs return the same file (same MD5). | https://www.infineon.com/row/public/documents/24/49/infineon-as5047p-datasheet-en.pdf | `...\tool-results\webfetch-1796582842340-8opbnb.pdf` (identical: `...\webfetch-1796583418979-3fr5gs.pdf`) |
| AS5047U datasheet (ams legacy) | ams [v1-01] 2020-Dec-16 | https://www.infineon.com/row/public/documents/24/49/infineon-as5047u-datasheet-en.pdf | `...\tool-results\webfetch-1796583400295-d4xsiu.pdf` |
| AS5147P datasheet (Infineon rebrand) | V1.00, 2026-10-23 | https://www.infineon.com/assets/row/public/documents/24/49/infineon-as5147p-datasheet-en.pdf | `...\tool-results\webfetch-1796583401187-g1he8i.pdf` |
| AS5147U/AS5247U datasheet (Infineon rebrand) | V1.00, 2026-09-10 | https://www.infineon.com/assets/row/public/documents/30/49/infineon-as5147u-as5247u-datasheet-en.pdf | `...\tool-results\webfetch-1796583456296-qhkk9h.pdf` |
| Infineon TLE5012B (E1000 etc.) datasheet | Rev. 2.1, 2018-06-20 | https://www.infineon.com/assets/row/public/documents/24/49/infineon-tle5012b-exxxx-datasheet-en.pdf | `...\tool-results\webfetch-1796583554888-kf5cg6.pdf` |
| Infineon TLE5014SP16 E0001 datasheet | Rev. 1.1, 2019-04-04 | https://www.infineon.com/assets/row/public/documents/24/49/infineon-tle5014sp16-e0001-datasheet-en.pdf | `...\tool-results\webfetch-1796583555483-ig6zxv.pdf` |
| MPS MA600 datasheet, **copy hosted on LCSC's CDN** (MPS site blocked) | Rev. 1.0, 6/28/2023 | https://atta.szlcsc.com/upload/public/pdf/source/20250306/86DAD15CBC233476E6C868647F94541D.pdf | `...\tool-results\webfetch-1796583662051-s5cfxp.pdf` |
| MPS MA732 datasheet, **copy hosted by RS** | Rev. 1.1, 8/8/2022 | https://docs.rs-online.com/8828/A700000013716090.pdf | `...\tool-results\webfetch-1796583703585-n3xfc0.pdf` |
| MPS MA780 datasheet, **copy hosted by RS** | Rev. 1.2, 8/30/2021 | https://docs.rs-online.com/e446/A700000013716114.pdf | `...\tool-results\webfetch-1796583705477-rxs910.pdf` |
| NDK NX2016SA catalog sheet | sheet code "2008F_NX2016SA_e" | https://www.ndk.com/images/products/catalog/c_NX2016SA_e.pdf | `...\tool-results\webfetch-1796583739446-ldo9zm.pdf` |

Here `...\tool-results\` = `C:\Users\dcgur\.claude\projects\C--Users-dcgur-OneDrive-Desktop-Portfolio-Projects\0c64e805-033b-45ae-9ca8-7cba1948e7c3\tool-results\`.

**Access problems (all on 2026-12-06):**
- **st.com product pages:** unreachable. WebFetch timed out after 30 s, curl timed out, and the built-in browser hung. ST's own lifecycle status for the STM32 parts is therefore **UNVERIFIED** (see 1.9).
- **Mouser:** every page timed out ("No data for 30 s"), so I treat Mouser as blocking automated access. I used LCSC (curl of the product page JSON), the ST eStore (ST's own store) and findchips.com instead.
- **monolithicpower.com:** returns a JS/bot challenge to WebFetch and curl, and the built-in browser reported "This site is not approved for tool access". MPS values below therefore come from datasheet copies hosted by distributors, and MPS's own lifecycle status is **UNVERIFIED**.
- **ams-osram.com:** the AS5047P product URL now redirects to the ams OSRAM press release of 3 Feb 2026, which announces the sale of its non-optical analog/mixed-signal sensor business to Infineon (expected to close in Q2/2026).

---

## 1. STM32G474 (DS12288 Rev 6)

### 1.1 Core, clocks, memory

| Item | Value | Citation |
|---|---|---|
| Core | Arm Cortex-M4 with FPU, MPU, DSP instructions, ART accelerator (0-wait-state from flash) | DS12288 p.1 Features; §2 p.14 |
| Max CPU clock | 170 MHz / 213 DMIPS | p.1; Table 2 p.16 "Max. CPU frequency 170 MHz" |
| AHB/APB1/APB2 max | 170 MHz each | Table 17 p.84 (fHCLK, fPCLK1, fPCLK2) |
| HSE | 4–48 MHz crystal/ceramic resonator | p.1; §3.13 p.29; Table 41 p.117 |
| HSI16 | 16 MHz RC (±1 %) with PLL | p.1 |
| Flash | up to 512 KB, ECC, two banks read-while-write | p.1 |
| SRAM | 128 KB = 80 + 16 + 32 KB. Page 1 lists 96 KB SRAM plus a 32 KB CCM "routine booster" | Table 2 p.15; p.1 |
| Math accelerators | CORDIC, FMAC | p.1; Table 2 p.15 |

### 1.2 HRTIM

| Item | Value | Citation |
|---|---|---|
| Structure | 1 master + 6 slave timers, 12 high-resolution outputs (pairable for dead time), 6 fault inputs, 10 external-event inputs | §3.24.1 p.36 |
| Resolution | **184 ps** (typ) at fHRTIM = 170 MHz, TA −40 to 105 °C. Delay lines with closed-loop (DLL) control | Table 59 p.134; §3.24.1 p.36 |
| Counter | 16-bit | Table 59 p.134; Table 7 p.35 |
| Dead-time generator clock | 0.735–94.1 ns at 170 MHz; dead-time range up to 511 tDTG (48.09 µs) | Table 59 p.134 |
| Fault-to-output latency | Digital (HRTIM1_FLTx pin → HRTIM_CHxy pin): 9 ns typ / 20 ns max. Analog (COMPx_INP pin → HRTIM_CHxy pin): 16 ns typ / 31 ns max. Minimum fault pulse width 7 ns | Table 60 p.135 |
| HRTIM pins present in 48-pin packages | CHA1/CHA2 = PA8/PA9, CHB1/CHB2 = PA10/PA11, CHC1/CHC2 = PB12/PB13, CHD1/CHD2 = PB14/PB15, CHF1 = PC6 (UFQFPN48 only). CHE is not available in 48-pin. FLT1 PA12, FLT2 PA15, FLT3 PB10, FLT4 PB11, FLT5 PB0, FLT6 PC10 (UFQFPN48 only) | Table 12 pp.57–72 |

**Derived:** a 100 kHz period is 10 µs, which is 10 µs / 184 ps ≈ 54 300 steps (≈ 15.7 bit). With TIM1 at 170 MHz in centre-aligned mode, ARR = 170 MHz / (2 × 100 kHz) = 850 counts (≈ 9.7 bit).

### 1.3 Advanced timers TIM1/TIM8/TIM20 and break

| Item | Value | Citation |
|---|---|---|
| Count | 3 advanced motor-control timers: TIM1, TIM8, TIM20 | Table 2 p.15; §3.24.2 p.36 |
| Features | 16-bit up/down/up-down counter, prescaler 1–65536, 4 capture/compare channels, 4 complementary outputs, "up to 8 × PWM channels, dead time generation and emergency stop" | Table 7 p.35; p.2 Features |
| Break inputs (two channels) | **BRK**: system faults (clock failure, ECC/parity, …) plus application faults (pins, comparators). It can force outputs to a programmed level after the dead time. **BRK2**: application faults only, and forces outputs to the inactive state. Enabled by BKE/BK2E with polarity BKP/BK2P in TIMx_BDTR. Sources are ORed. | RM0440 Rev 9 §29.3.18 pp.1192–1193 |
| Sources for BRK | TIMx_BKIN pin; comp1_out…comp7_out (tim_brk_cmp1..7); system breaks: Cortex-M4 LOCKUP, PVD, SRAM parity, flash double-ECC, CSS (always on) | RM0440 Table 269 p.1149; Table 271 p.1150 |
| Sources for BRK2 | TIMx_BKIN2 pin; comp1_out…comp7_out (tim_brk2_cmp1..7) | RM0440 Table 270 p.1150 |
| Enable/polarity bits | TIMx_AF1: BKINE, BKCMP1E…BKCMP8E (cmp8 is reserved), BKINP, BKCMP1P–BKCMP4P. TIMx_AF2 is the BRK2 equivalent. These bits are frozen once LOCK level 1 is programmed. | RM0440 §29.6.27 pp.1277–1278; §29.6.28 p.1280 (title only) |
| Datasheet-level statement | "COMPx → TIM1, 8, 20: Timer input channel, trigger, break from analog signals comparison"; "All comparators can … generate … breaks for the timers" | DS12288 Table 3 p.27; §3.21 p.35 |
| BKIN/BKIN2 pins in 48-pin packages | TIM1_BKIN: PC13, PA6, PB10, PB12, PA14 (SWCLK), PA15, PB8. TIM1_BKIN2: **PA11 only**. TIM8_BKIN: PA0, PA6, PA10, PB7. TIM8_BKIN2: PB6 | DS12288 Table 12 pp.57–71 |
| Comparator → TIM1 output shutdown latency | **UNVERIFIED.** DS12288 gives the comparator delay (1.4) and the HRTIM analog-fault latency (Table 60) but no ns figure for the comparator-to-TIMx break path. RM0440 describes the break path (§29.3.18) but gives no ns figure. | — |

### 1.4 Analog

| Item | Value | Citation |
|---|---|---|
| ADC | 5 × 12-bit, 0.25 µs (4 Msps), up to 42 channels, up to 16-bit with hardware oversampling, 0–3.6 V range | p.1; §2 p.14 |
| ADC clock / conversion | fADC ≤ 60 MHz (single ADC, Range 1); ≤ 52 MHz with all ADCs single-ended at VDDA ≥ 2.7 V; ≤ 42 MHz at VDDA ≥ 1.62 V. tCONV = 0.25 µs at fADC 60 MHz, 12-bit (15 cycles). tS min 2.5 cycles (41.6 ns) | Table 66 pp.138–139 |
| **Derived** | With all 5 ADCs running at 52 MHz: 52 MHz / 15 cycles ≈ 3.47 Msps per ADC | — |
| Comparators | 7 rail-to-rail. Propagation delay (200 mV step, 100 mV overdrive, 50 pF): **16.7 ns typ / 31 ns max at VDDA ≥ 2.7 V**, 35 ns max at VDDA < 2.7 V. Hysteresis 8 steps (0 to 63 mV typ). Offset −9 to +3 mV | Table 79 p.163; §3.21 p.35 |
| DAC | 7 channels: 3 buffered external at 1 MSPS, 4 unbuffered internal at 15 MSPS | p.1; Table 2 p.16 |
| Op-amps | 6, with PGA (non-inverting ×2–×64, inverting −1 to −63). GBW 7 min / 13 typ MHz. Offset ±1.5 mV max at 25 °C, ±3 mV over V/T. VDDA 2.0–3.6 V when op-amps are used | §3.22 p.35; Table 80 p.164; Table 17 p.84 |

### 1.5 SPI

| Item | Value | Citation |
|---|---|---|
| Count | 4 SPIs (2 shared with I2S), 4–16-bit frames. **3 SPIs (2 I2S) in the C (48-pin) and R (64-pin) packages**; 4 from M (80-pin) up | p.2; Table 2 p.15 (merged cell spans Cx and Rx) |
| Max SCK | Master: **75 MHz** at 2.7–3.6 V (Range V1); 50 MHz at 1.71–3.6 V. Slave transmitter/full duplex: 41 MHz (2.7–3.6 V) | Table 89 p.172 |
| Prescaler | BR[2:0] gives fPCLK/2, /4, /8 … /256 | RM0440 §42.9.1 p.1875 |
| **Derived** | At PCLK = 170 MHz: /2 = 85 MHz (above 75, not allowed), /4 = 42.5 MHz, /16 = 10.625 MHz, /32 = 5.3125 MHz | — |

### 1.6 Packages (body size, I/O count, ADC input channels)

| Package (suffix letter) | Body / outline | Height, pitch | GPIOs | ADC input channels | θJA | Citations |
|---|---|---|---|---|---|---|
| UFQFPN48 (C…U) | 7.00 × 7.00 mm, exposed pad 5.6 × 5.6 mm (**VSS is only on the pad**) | A = 0.55 mm typ (0.60 max), e = 0.50 mm | **42** | **21** | 26.8 °C/W | Table 113 p.204; Fig. 5 notes p.49; Table 2 p.16; Table 123 p.228 |
| LQFP48 (C…T) | 7 × 7 mm body, 9 × 9 mm over leads | A ≤ 1.60 mm, e = 0.50 mm | **38** | **20** | 55.2 °C/W | Table 114 p.207; Table 2 p.16; Table 123 |
| LQFP64 (R…T) | 10 × 10 mm body, 12 × 12 mm over leads | A ≤ 1.60 mm, e = 0.50 mm | 52 | 26 | 47.9 °C/W | Table 115 pp.210–211; Table 2; Table 123 |
| LQFP80 (M…T) | 12 × 12 mm body, 14 × 14 mm over leads | A ≤ 1.60 mm, e = 0.50 mm | 66 | 41 | 46.8 °C/W | Table 116 pp.213–214; Table 2; Table 123 |
| LQFP100 (V…T) | 14 × 14 mm body, 16 × 16 mm over leads | A ≤ 1.60 mm, e = 0.50 mm | 86 | 42 | 46.2 °C/W | Table 119 p.219; Table 2; Table 123 |
| Others | WLCSP81 (4.02 × 4.27 mm, 67 I/O), TFBGA100 (8 × 8), UFBGA121 (6 × 6, 102 I/O), LQFP128 (14 × 14, 107 I/O) | — | — | — | — | p.1; Table 2 p.16 |

The GPIO counts include the shared pins PG10-NRST, PF0-OSC_IN, PF1-OSC_OUT, PC14/PC15 (OSC32) and PB8-BOOT0. Check: UFQFPN48 has 48 − 6 supply pins = 42, and LQFP48 has 48 − 10 supply pins = 38 (Table 12).

### 1.7 Operating conditions and run current

| Item | Value | Citation |
|---|---|---|
| VDD | 1.71–3.6 V | Table 17 p.84 |
| VDDA | 1.62–3.6 V (ADC/COMP); 1.71 V min for DAC; 2.0 V min for OPAMP; 2.4 V min for VREFBUF | Table 17 p.84 |
| Suffix 6 | TA −40 to 85 °C at max dissipation (105 °C at low dissipation); TJ −40 to 105 °C | Table 17 p.84; Table 124 p.232 |
| Suffix 3 | TA −40 to 125 °C (130 °C at low dissipation); TJ −40 to 130 °C | same |
| HRTIM ambient range at 170 MHz | −40 to 125 °C (the 184 ps figure is specified for −40 to 105 °C) | Table 59 p.134 |
| IDD(Run) at 170 MHz | **29.5 mA typ at 25 °C** (31.0 mA max at 25 °C; 56.0 mA max at 125 °C). Range 1 boost mode, code running from flash single bank, ART on (cache on, prefetch off), PLL on, **all peripherals disabled** | Table 21 p.89 |

Peripheral currents come on top of that figure (Table 35 p.109, not extracted).

### 1.8 HSE oscillator limits (for task 4)

Table 41 p.117: fOSC_IN 4–48 MHz (8 MHz typ); **Gm_crit max (maximum critical crystal transconductance) = 1.5 mA/V** at startup; tSU(HSE) 2 ms typ. Text on p.117: use CL1 and CL2 in the 5–20 pF range; "10 pF can be used as a rough estimate of the combined pin and board capacitance". It points to AN2867, which I did not fetch.

### 1.9 Order codes: lifecycle and stock (2026-12-06)

ST product-page status: **UNVERIFIED** (st.com unreachable, see §0). The ST eStore pages load but show no marketing status.

| Part | Package | Digi-Key | LCSC (JLCPCB proxy) | ST eStore |
|---|---|---|---|---|
| STM32G474CEU6 | UFQFPN48 | **0**, "Estimated in-stock date unavailable due to product's market conditions", 52-week lead, $10.03, Part Status **Active** | C1235412: **0**, $22.25 | **Out of Stock** (list $9.90) |
| STM32G474CET6 | LQFP48 | 0, backorder, 52 wk, $10.22, Active | C730125: **1,949**, $20.72 | Out of Stock |
| STM32G474RET6 | LQFP64 | 0, "Estimated in-stock date unavailable…", 52 wk, $10.70, Active | C521608: **1**, $12.66 | Out of Stock |
| STM32G474CEU3 / CET3 | 48-pin, 125 °C | 0 / 0, Active (search list) | not checked | Out of Stock / Out of Stock |
| STM32G474RET3 | LQFP64, 125 °C | not checked | not checked | Out of Stock |
| STM32G431CBU6 | UFQFPN48 | 0, 52 wk, $6.50, Active | C529356: **6,000**, $5.60 | Out of Stock |
| STM32G431CBT6 | LQFP48 | 0, backorder, 52 wk, $7.10, Active | not checked | Out of Stock |
| STM32G491CEU6 | UFQFPN48 | 0, $8.87, Active | no LCSC page found | Out of Stock |
| STM32G491CET6 | LQFP48 | **4**, $9.05, Active | no LCSC page found | Out of Stock |
| STM32G491RET6 | LQFP64 | not checked | C3231005: **81**, $13.64 | Out of Stock |

- findchips.com for STM32G474CEU6: the authorised channels (Avnet Americas, Newark, TME, STMicroelectronics) all show 0. Only brokers show stock (Chip Stock 9,300; Win Source 8,521; Shengyu 5,618, listed under manufacturer "Hongxing Electrical Ltd"). Treat broker stock as counterfeit-risk.
- LCSC prices are the 1+ ladder price in the page JSON (`usdPrice`).
- Digi-Key "Part Status Active" is the distributor's field, not ST's page.

### 1.10 Cheaper alternates

| Item | STM32G474 (DS12288) | STM32G491 (DS13122 Rev 4) | STM32G431 (DS12589 Rev 6) |
|---|---|---|---|
| Advanced timers | 3: TIM1, TIM8, TIM20 | **3: TIM1, TIM8, TIM20** (§3.24.1 p.33) | **2: TIM1, TIM8** (§3.24.1 p.33) |
| HRTIM | Yes (184 ps) | **No** (string "HRTIM" absent from DS) | **No** (absent from DS) |
| ADCs | 5 | 3 | 2 |
| Comparators / op-amps / DAC channels | 7 / 6 / 7 | 4 / 4 / 4 (2 ext + 2 int) | 4 / 3 / 4 (2 ext + 2 int) |
| Flash / SRAM | ≤512 KB / 128 KB | 256–512 KB / 112 KB (80 + 16 + 16 CCM) | ≤128 KB / 32 KB |
| 48-pin GPIO (LQFP48 / UFQFPN48) | 38 / 42 | 38 / 42 | 38 / 42 |
| 48-pin ADC channels (LQFP48 / UFQFPN48) | 20 / 21 | 18 / 19 | 17 / 18 |
| SPI (48-pin) | 3 | 3 | 3 |
| Comparator delay, SPI max | as G474 | same Table rows (35 ns max at VDDA < 2.7 V; SPI 50 MHz at 1.71–3.6 V seen) | same |
| Citation | Table 2 pp.15–16 | Table 2 pp.14–15 | Table 2 pp.14–15 |

- **G491** keeps all three advanced timers and both break channels but loses HRTIM. It is enough for TIM1-based 6-PWM FOC.
- **G431** has only 2 ADCs, so only 2 phase currents can be sampled simultaneously (the third must be computed, ia + ib + ic = 0). It has no HRTIM and only 32 KB SRAM. **UNVERIFIED:** I did not re-check the G431/G491 48-pin pin tables against the pin plan in §2. Their ADC channel counts are lower, and the pin functions may differ.

---

## 2. Pin budget

### 2.1 What is needed

| Function | Pins |
|---|---|
| PWM: TIM1 CH1–3 + CH1N–3N (or HRTIM A/B/C) | 6 |
| Break inputs | 1–2 |
| Analog: 3 phase currents, Vbus, Ibus, 3 phase voltages, board NTC, motor NTC | 10 |
| LAN9252: SCK, MISO, MOSI, CS + IRQ, SYNC0, SYNC1 + RESET out | 8 |
| Encoder SPI: SCK, MISO, MOSI, CS | 4 |
| SWD: SWDIO, SWCLK, SWO + NRST (NRST is the shared PG10-NRST pin and counts as one of the GPIOs) | 4 |
| HSE crystal (PF0/PF1) | 2 |
| Debug UART | 2 |
| Status LEDs | 3 |
| **Total** | **40 (1 break pin) / 41 (2 break pins)** |

### 2.2 Fit per package (G474)

| Package | GPIOs available | ADC channels | Margin vs 40–41 | Verdict |
|---|---|---|---|---|
| LQFP48 | 38 | 20 | **−2 to −3** | **Does not fit** |
| UFQFPN48 | 42 | 21 | **+1 to +2** | **Fits, with almost no spare** |
| LQFP64 | 52 | 26 | +11 to +12 | Fits comfortably |
| LQFP80 | 66 | 41 | +25 | Fits |
| LQFP100 | 86 | 42 | +45 | Fits |

### 2.3 Proof that UFQFPN48 works (one conflict-free mapping, from DS12288 Table 12)

- **Fixed pins:** PF0/PF1 = HSE, PG10 = NRST, PA13 = SWDIO, PA14 = SWCLK, PB3 = SWO (JTDO-TRACESWO).
- **TIM1:** CH1 PA8, CH2 PA9, CH3 PA10, CH1N PB13, CH2N PA12, CH3N PB9. BKIN = PB10, BKIN2 = PA11 (the only BKIN2 pin in 48-pin).
- **LAN9252 on SPI3:** SCK PC10, MISO PC11, MOSI PB5, CS PA15. (PC10/PC11 exist in UFQFPN48 but **not in LQFP48**.)
- **Encoder on SPI1:** SCK PA5, MISO PB4, MOSI PA7, CS PA4.
- **USART1:** TX PB6, RX PB7.
- **LEDs:** PC13/PC14/PC15, wired as current **sinks**.
- **LAN9252 IRQ/SYNC0/SYNC1/RST:** PC6, PB8-BOOT0 and two spare ADC-capable pins.
- **10 analog inputs:** chosen from PA0, PA1, PA2, PA3, PA6, PC4, PB0, PB1, PB2, PB11, PB12, PB14, PB15 (13 candidates). Example for simultaneous sampling: Ia on ADC1 (PA2 ADC1_IN3), Ib on ADC2 (PA6 ADC2_IN3), Ic on ADC3 (PB1 ADC3_IN1).
- **Result:** 41 pins used and 1 spare. With a single external break pin there are 2 spares. This holds only if PB8-BOOT0 is used as a GPIO.

Catches found in the DS12288 Table 12 footnotes (p.72):
1. **PC13/PC14/PC15** can sink only 3 mA, are limited to 2 MHz and 30 pF, and "must not be used as current sources (e.g. to drive an LED)" (note 2). Wire the LEDs active-low and keep them at 3 mA or less, or move them.
2. **UCPD dead-battery pull-downs (note 6).** A high level on PA9 or PA10 switches on a 5.1 kΩ pull-down on PB6 or PB4 until firmware sets UCPD1_DBDIS = 1 in PWR_CR3. In the mapping above, **PA9/PA10 are PWM outputs and PB4/PB6 are the encoder MISO and the UART TX**, so set DBDIS early in boot.
3. **JTAG pins (note 5).** PA13/PA14/PA15/PB3/PB4 come out of reset as JTAG/SWD with pull-ups and pull-downs active, and must be remapped before PA15 and PB4 are used.
4. **PB8-BOOT0:** DS12288 only says to set it to a non-analog mode after start-up (note 7). How BOOT0 is sampled and the nBOOT0/nSWBOOT0 option bits are in RM0440, which I did not read for this (**UNVERIFIED**). Avoid driving PB8 from an external output such as LAN9252 SYNC during reset.
5. **5 V tolerance.** PA5/PA7 (SPI1 SCK/MOSI) are TT_a pins, with VIN max VDD + 0.3 V. PB4 is FT_c, with 5 V max (Table 17 p.84; Table 12). This is a reason to run the AS5047P in 3.3 V mode (§3).

**Recommendation:** UFQFPN48 fits with 1–2 spare pins, which leaves no room for a Rev A respin (no spare test points, no CAN, no second UART). LQFP64 (STM32G474RET6, 10 × 10 mm body) gives about 11 spare pins and 26 ADC channels, and it fits a 60 mm round board. **However, LQFP64 stock is effectively zero (see 1.9).**

---

## 3. ams OSRAM (now Infineon) AS5047P

### 3.1 Lifecycle: be careful

- **ams OSRAM page:** the AS5047P product URL redirects to the 3 Feb 2026 press release about the sale of the "non-optical analog/mixed-signal automotive, industrial & medical sensor business to Infineon for EUR 570 m", expected to close in Q2/2026.
- **Infineon's datasheet cover:** Infineon is "owner and provider … effective from 1 July 2026, the date of closing". It says products "retain their original qualifications" (datasheet PDF p.1).
- **Infineon product page** (https://www.infineon.com/part/AS5047P, checked 2026-12-06): parametrics only (14-bit, 28 000 rpm, 35–70 mT, −40 to 125 °C, 5 V / 3.3 V). The **ordering table is empty and no Product Status is shown**. The datasheet listed is 02_00, Jun 25, 2026. The same is true for the AS5047U and AS5147U pages. **Manufacturer lifecycle: UNVERIFIED.** It is not shown as Active, NRND or discontinued anywhere on the manufacturer's pages, and I found no PCN or EOL notice.
- **Digi-Key:** the Infineon order code **AS5047P-ATSM-TSSOP14** is "Active", **In-Stock 0**, "500 expected in stock on 23-Feb-2027", 26-week lead time, $9.95 (cut tape, qty 1). The ams code "AS5047P-ATSM TSSOP14 LF T&RDP" is "**Discontinued at DigiKey**". That reflects the order-code change, not an announced product discontinuation, but treat it as a warning.
- **LCSC:** C962063 AS5047P-ATSM, **6,770 in stock**, $4.92. This is the old ams code.

### 3.2 Specifications (ams Datasheet AS5047P v2-00, 2021-Jul-22)

| Item | Value | Citation |
|---|---|---|
| Supply modes | **5 V mode:** VDD 4.5–5.0–5.5 V, and the on-chip LDO makes ~3.4 V on VDD3V3 (VREG 3.2–3.6 V), which **needs 1 µF to GND**. The LDO "is not intended to power any other loads". **3.3 V mode:** VDD3V3 3.0–3.3–3.6 V, and "VDD and VREG must be tied together" (VDD pin shorted to VDD3V3), with 100 nF decoupling | Fig. 6 p.6; Power Management p.9; Fig. 10 p.10 |
| IDD | 15 mA max | Fig. 6 p.6 |
| I/O levels | VIH ≥ 0.7·VDD, VIL ≤ 0.3·VDD, VOH ≥ VDD − 0.5 V, VOL ≤ VSS + 0.4 V; ABI/UVW 1 mA max; MISO 4 mA max; CL 50 pF max | Fig. 6 p.6 |
| Abs max | VDD −0.3 to 7.0 V; VDD3V3 −0.3 to 5.0 V; ESD ±2 kV (AEC-Q100-002); TA −40 to 125 °C (both modes); MSL 3 | Fig. 5 p.5 |
| SPI | Slave only, **up to 10 MHz** (tclk ≥ 100 ns, tclkL/H ≥ 50 ns), **mode 1 (CPOL = 0, CPHA = 1)**, MSB first, MOSI sampled on the falling CLK edge, command executed on the rising CSn edge. tL ≥ 350 ns (CSn↓ to CLK↑); tCSn ≥ 350 ns (CSn high between frames); tMOSI ≥ 20 ns; tMISO ≤ 51 ns; tOZ ≤ 10 ns | SPI Interface p.11; Fig. 12 p.12 |
| Frame | 16-bit command frame: bit 15 PARC (even parity over bits 14:0), bit 14 R/W (1 = read), bits 13:0 address. 16-bit read data frame: bit 15 PARD (even), bit 14 EF (error in previous frame), bits 13:0 data. **Pipelined: the data for a read appears on MISO during the next frame.** Write data frame: bit 15 parity, bit 14 = 0, bits 13:0 data | Figs. 13–16 pp.12–13 |
| Angle registers | 0x3FFE ANGLEUNC (without DAEC), 0x3FFF ANGLECOM (with DAEC). Other registers: ERRFL 0x0001 (PARERR, FRERR), DIAAGC 0x3FFC, MAG 0x3FFD | Fig. 18 p.15; Figs. 19–24 pp.15–17 |
| Resolution | 14-bit core | Fig. 8 p.7 |
| Accuracy (INL) | ±0.8° at 25 °C (optimum magnet placement); ±1° over temperature; ±1.2° with 500 µm x/y displacement, −40 to 150 °C, N35H Ø8 × 3 mm magnet, z-distance 2000 µm | Fig. 8 p.7 |
| Noise | 0.068° rms (1σ), SPI and PWM. Disabling DAEC improves it by 0.016° rms | Fig. 8 p.7; DAEC p.10 |
| **Latency** | **tdelay (core, angle read via SPI): 90 min / 110 max µs.** **tdelay_DAEC (residual after DAEC, at ABI and UVW): 1.5 min / 1.9 max µs.** Refresh (tsampl) at SPI: 202 / 222 / 247 ns | Fig. 8 p.7; p.8 |
| DAEC | Linear prediction of speed × tdelay. DAE: 0.02° at 1700 rpm, 0.18° at 14 500 rpm, 0.175° at 25 krad/s². PWM output is **not** compensated. DAECDIS bit in SETTINGS1 | p.8; DAEC p.10; Fig. 28 p.18 |
| Maximum speed | 28 000 rpm | p.8 |
| ABI | Decimal (ABIBIN = 0): 4000 / 2000 / 1600 / 1200 / 800 / 400 / 200 / 100 steps per revolution (1000 … 25 ppr). Binary (ABIBIN = 1): 4096 / 2048 / 1024 steps (1024 / 512 / 256 ppr), and more rows. Default 4000 steps / 1000 ppr. All high during start-up. Interpolator fills in missing pulses at speed | Fig. 30 p.19; ABI p.19–20; p.9 |
| UVW | 1–7 pole pairs (UVWPP), 14-bit internal resolution, low during start-up | Fig. 29 p.19; p.21 |
| PWM | On W or I (UVW_ABI, PWMon). Frame = 4119 PWM clocks (12 init + 4 error + 4095 data + 8 low), 12-bit angle, 0.088° per clock, 444 ns typ per clock | p.22 |
| **Derived** | PWM frame ≈ 4119 × 444 ns ≈ 1.83 ms (about 547 Hz). At 28 000 rpm and 4000 steps, the A/B edge rate is ≈ 1.87 M steps/s | — |
| Power-on time | tpon ≤ 10 ms | Fig. 9 p.8 |
| Magnet | Bz **35–70 mT** (orthogonal component at the die surface on a 1.1 mm radius circle). It works below 35 mT with more noise. Reference magnet: N35H, Ø8 mm × 3 mm. The magnet axis must be aligned over the package centre. Hall array radius 1.1 mm, die thickness 203 µm | Fig. 7 p.7; p.8; p.31; Fig. 44 p.34 |
| Air gap | **UNVERIFIED as a range.** The datasheet specifies field strength, not air gap. The only distance given is the INL test condition (z = 2000 µm with the reference magnet). Choose the air gap from your magnet's Bz-vs-distance curve so that Bz is 35–70 mT. | Fig. 8 p.7 |
| Package | TSSOP-14: D 4.90/5.00/5.10 mm, E 6.40 BSC, E1 4.30/4.40/4.50, A ≤ 1.20, e 0.65 BSC, L 0.45–0.75 | Fig. 40 p.31 |
| Order codes | AS5047P-ATST (13" reel, 4500 pcs), AS5047P-ATSM (7" reel, 500 pcs). Infineon/Digi-Key code: AS5047P-ATSM-TSSOP14 | Fig. 45 p.35 |

**Pinout** (Fig. 3/4, pp.3–4):

| Pin | Name | Type | Function |
|---|---|---|---|
| 1 | CSn | DI | SPI chip select, active low |
| 2 | CLK | DI | SPI clock |
| 3 | MISO | DO | SPI data out |
| 4 | MOSI | DI | SPI data in |
| 5 | TEST | — | Connect to ground |
| 6 | B | DO | Incremental B |
| 7 | A | DO | Incremental A |
| 8 | W/PWM | DO | Commutation W or PWM |
| 9 | V | DO | Commutation V |
| 10 | U | DO | Commutation U |
| 11 | VDD | Supply | 5 V supply for on-chip LDO |
| 12 | VDD3V3 | Supply | 3.3 V LDO output (1 µF), or the 3.3 V supply input in 3.3 V mode |
| 13 | GND | Supply | Ground |
| 14 | I/PWM | DO | Index or PWM |

Notes (p.4): floating digital inputs are not allowed. If SPI is unused, pull CSn up and pull CLK/MOSI down.

**Integration notes (derived):**
- **SPI clock.** At PCLK = 170 MHz, the STM32 prescaler /16 gives 10.625 MHz, which is **above the 10 MHz limit**. Use /32 (5.3125 MHz), or run that APB at 160 MHz to get exactly 10 MHz (no margin).
- **Read time.** One 16-bit frame at 5.31 MHz is ≈ 3.0 µs. Add tL 350 ns + tH + tCSn 350 ns for about 3.7 µs per read. That fits in a 20–50 µs FOC period.
- **Which angle to read.** Use ANGLECOM for control. The uncompensated angle lags by 90–110 µs, which is 0.54–0.66 mechanical degrees at 1000 rpm, and grows with speed.
- **Supply mode.** I/O levels follow VDD, so in 5 V mode the MISO high level (≥ VDD − 0.5 V) would exceed the STM32 TT_a pins' VDD + 0.3 V limit. **Run the AS5047P in 3.3 V mode** (VDD tied to VDD3V3 at 3.0–3.6 V).

### 3.3 Alternatives

| Part | Interface | Resolution | Latency | Package | Temp | Manufacturer status (2026-12-06) | Stock (Digi-Key / LCSC) | Citations |
|---|---|---|---|---|---|---|---|---|
| **AS5047P** | SPI 10 MHz, 16-bit + parity; ABI; UVW; PWM | 14-bit; ABI ≤ 4096 steps | 90–110 µs core (SPI); 1.5–1.9 µs residual after DAEC (ABI/UVW) | TSSOP-14 | −40 to 125 °C | UNVERIFIED (Infineon page shows no status) | DK: 0 (500 due 23-Feb-2027) / LCSC: 6,770 | above |
| **AS5047U** | SPI 10 MHz mode 1, **16-bit (no CRC), 24-bit or 32-bit frames with 8-bit CRC**; ABI; UVW; PWM | 14-bit; ABI up to 16384 steps / 4096 ppr | 90–110 µs core; DAEC residual −1.9 to +1.9 µs **at ABI, UVW and SPI** | TSSOP14 | −40 to 150 °C | UNVERIFIED (Infineon page shows no status) | DK: AS5047U-HTSM-TSSOP14 **256**, Active, $5.67 / LCSC C2153630: **483**, $7.83 | v1-01 Fig. 8 p.7–8; SPI pp.16, 18; ordering p.48. Page 1 says "16989 steps", but p.31 (Fig. 50 caption) says N = 16384, so p.1 is a typo |
| **AS5147P** | Same SPI as AS5047P (16-bit, 10 MHz, mode 1); ABI 10–12 bit | 14-bit | 90–110 µs core; 1.5–1.9 µs at ABI, UVW and SPI | TSSOP-14 | 5 V: −40 to 150 °C; 3.3 V: −40 to 125 °C; **AEC-Q100 grade 0** | UNVERIFIED | DK: AS5147P-HTSM-TSSOP14 **488**, Active, 26 wk, $6.97 / LCSC C481876: 0 | V1.00 PDF pp.1, 7, 10, 13, 33 |
| **AS5147U** | AS5x47U SPI (16/24/32-bit, CRC), 10 MHz | 14-bit; ABI up to 16384 steps | 90–110 µs core; 1.5–1.9 µs residual | TSSOP14 | −40 to 150 °C, AEC-Q100 grade 0, ASIL-D capable | UNVERIFIED (Infineon page shows no status; parametrics say "ASIL C qualified") | DK: AS5147U-HTSM-TSSOP14 **1,933**, Active, $6.63 / LCSC: "Part not found" | V1.00 PDF pp.1, 8, 10, 15, 17, 44 |
| **MPS MA600** | SPI (tSCLK ≥ 40 ns, so 25 MHz), SSI, ABZ (1–4096 ppt), PWM | Configurable 12–15 bit | "No latency" claim; latency beyond refresh −0.5 to +0.5 µs (FW 5–12) | QFN-16 3 × 3 mm | −40 to 125 °C, 3.3 V | MPS page blocked, **UNVERIFIED**. Digi-Key: **"Not For New Designs"** | DK 0 / LCSC C18221548: 0 | Rev 1.0 copy pp.1, 7, 15 |
| MPS MA600A (suggested successor, per search snippets of the MPS page; not seen directly) | — | — | — | QFN-16 | — | Digi-Key: Active | DK 0 | specs not fetched (**UNVERIFIED**) |
| **MPS MA732** | SPI 25 MHz; ABZ 12-bit; PWM 14-bit | 9–14 bit | 8–10 µs constant-speed propagation delay (column alignment not checked); refresh 850 / 980 / 1100 kHz | QFN-16 3 × 3 mm | −40 to 125 °C, VDD 3.0–3.6 V | MPS **UNVERIFIED**; Digi-Key: Active | DK 0 / LCSC "Part not found" | Rev 1.1 copy pp.1, 4–5, 10 |
| **MPS MA780** | SPI 25 MHz | 8–12 bit (low-power, wake-up) | 4–4000 µs (equals the filter-window time) | QFN-16 3 × 3 mm | −40 to 125 °C | MPS **UNVERIFIED**; Digi-Key: Active | DK 0 / LCSC "Part not found" | Rev 1.2 copy pp.1, 3–4, 9. **Not suitable for FOC** |
| **Infineon TLE5012B E1000** | SSC (SPI-compatible, bidirectional 3-wire) up to 8 Mbit/s; IIF incremental | 15-bit angle (0.01°) | tadel (SSC) **85 typ / 95 max µs** without prediction, **45 / 50 µs** with prediction; tupd 42.7 µs | PG-DSO-8 | TJ −40 to 150 °C, VDD 3.0–5.5 V, AEC-Q100 | **"Active and preferred"**, OPN TLE5012BE1000XUMA1, est. longevity 2035 | DK 0 (2,500 due 21-Dec-2027, 39 wk), $3.76 / LCSC C83591: 11, $4.69; C123083 "TLE5012BE1000": 16,147, $3.26 | Rev 2.1: Table 4 p.16, Table 11 p.21, Table 12 p.24, SSC p.26, ordering p.2. Max error 1.0° with autocal; 1.3° (temp) and 1.9° (lifetime + temp) without |
| **Infineon TLE5014SP16 E0001** | SSC up to 8 MHz | 15-bit | tadel **60.8 / 64 / 67.2 µs**; update 25.6 µs | PG-TDSO-16 | −40 to 125 °C (Grade 1); VDD 3.0–5.5 V; max 30 000 rpm | **"Active and preferred"**, OPN TLE5014SP16E0001XUMA1, est. longevity 2038 | DK: not stocked, 39 wk / LCSC C1852233: 0 | Rev 1.1 pp.1, 9, 13. Max 1° error over lifetime |

- The MPS rows use datasheet copies hosted by LCSC or RS. Whether they are MPS's latest revisions is **UNVERIFIED**.
- The TLE5012B Rev 2.1 and TLE5014SP16 Rev 1.1 are the latest English revisions I found. The Infineon document list I saw did not show an English datasheet version, so "latest" is **UNVERIFIED** for these two.

---

## 4. HSE crystal candidate (2016 package)

**NDK NX2016SA, 24 MHz** (catalog sheet 2008F_NX2016SA_e):

| Item | Value |
|---|---|
| Size | 2.0 × 1.6 × 0.45 mm |
| Frequency range | 16–80 MHz fundamental (**no 8 MHz in this series**) |
| Load capacitance | 8 pF standard; 6–18 pF optional |
| ESR max | 200 Ω (16–18 MHz), 150 Ω (18–20), 100 Ω (20–24), **80 Ω (24–26 MHz)** |
| Tolerance | ±10 ppm at 25 ± 3 °C |
| Stability | ±25 ppm over −40 to +85 °C (standard) |
| Drive level | 10 µW (100 µW max) |
| Shunt capacitance C0 | **not in the sheet, UNVERIFIED** |

- **Stock:** Digi-Key carries NDK NX2016SA 24 MHz codes, all "Active". CS08664-24M is 8 pF, 80 Ω, −40 to 125 °C, 11,373 in stock. CS07859-24M is 8 pF, 200 Ω, ±20 ppm, −40 to 85 °C, 10,634 in stock. Those per-code specs are Digi-Key's data. I did not check NDK's own lifecycle status (**UNVERIFIED**).
- **Derived check against Gm_crit max 1.5 mA/V (DS12288 Table 41):** gm_crit = 4·ESR·(2πf)²·(C0 + CL)². With ESR 80 Ω, f 24 MHz, CL 8 pF and C0 = 0, gm_crit = 0.47 mA/V. The limit is reached only when C0 + CL = 14.4 pF, so the crystal passes unless C0 > 6.4 pF.
- **Not checked:** AN2867's margin rule and the PLL settings for 24 MHz → 170 MHz.

---

## 5. UNVERIFIED items

1. ST product-page lifecycle for every STM32G4 code (st.com unreachable).
2. Manufacturer lifecycle for the AS5047P, AS5047U, AS5147P and AS5147U: Infineon pages show no status, and the ams page is gone.
3. MPS lifecycle, MPS datasheet revisions, MA600A specs.
4. Comparator → TIM1 break latency in ns.
5. AS5047P air-gap range.
6. G431/G491 48-pin pin mapping vs §2.
7. BOOT0 sampling and option bits.
8. NX2016SA C0, plus NDK's lifecycle status for it.
9. Mouser stock (Mouser blocked).

## 6. Red flags

1. **Supply.** Every STM32G474 code shows **0 at Digi-Key (52-week lead, "in-stock date unavailable due to market conditions") and Out of Stock at the ST eStore**. LCSC has 0 of the CEU6 and 1 of the RET6. The only stocked G474 (LCSC, 1,949 CET6) is the **LQFP48, which does not fit the pin budget**. findchips shows stock only at brokers.
2. **The 48-pin pin budget is tight.** LQFP48 fails by 2–3 pins. UFQFPN48 leaves 1–2 spares and needs PB8-BOOT0, the PC13–15 sink-only pins and the only BKIN2 pin (PA11).
3. **AS5047P ownership change (ams → Infineon, 1 July 2026).** The ams order code is "Discontinued at DigiKey", the Infineon code has 0 stock until Feb 2027, and no manufacturer lifecycle status is published. LCSC still has 6,770 of the old code.
4. **MA600 is "Not For New Designs" (Digi-Key).**
5. **AS5047P SPI limit vs STM32 prescaler.** 170 MHz / 16 = 10.625 MHz exceeds 10 MHz.
6. **AS5047P in 5 V mode drives 5 V logic** (VOH ≥ VDD − 0.5 V) into TT_a pins.
7. **UCPD dead-battery pull-downs** on PB4/PB6 are switched by PA9/PA10 until DBDIS is set.
8. **G431 lacks TIM20 and HRTIM and has only 2 ADCs. G491 lacks HRTIM.**
