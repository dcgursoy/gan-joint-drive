# P3: MCU and encoder reference data (Phase 2, compiled 2026-12-06)

The verification agent could not save this report itself, so its text was archived here by
the main session. The full pin data is in `STM32G474CET6_LQFP48_pins.csv`,
`P3_STM32G474_LQFP48_pin_table.md`, `P3_STM32G474_LQFP48_function_index.md` and
`AS5047U_pins.csv`.

## Sources

| Tag | Document | Revision |
|---|---|---|
| [DS] | ST DS12288, STM32G474xB/xC/xE datasheet | Rev 6, Nov 2021 |
| [AN5093] | ST AN5093, getting started with STM32G4 hardware | Rev 2, Oct 2019 |
| [AN2867] | ST AN2867, oscillator design guide | Rev 25, Oct 2026 |
| [U] | ams AS5047U datasheet (now hosted by Infineon) | v1-01, 2020-12-16 |
| [P] | ams AS5047P datasheet | v2-00, 2021-07-22 |
| [NDK] | NDK NX2016SA CS08664-24M spec | NDKX03-00039-001 |
| [TC] | Tag-Connect TC2030-CTX datasheet; TC2030-IDC-NL footprint | footprint Rev B, 12/05/19 |

## Findings used in the design

**STM32G474CET6 (LQFP48)**
- Not 5 V tolerant (TT_a): PA0, PA1, PA3–PA7, PB0–PB2, PB10–PB15, and NRST [DS Table 12].
- Dead-battery pull-downs: a high level on PA9 or PA10 enables a 5.1 kΩ pull-down on PB6 or PB4
  respectively, until firmware sets PWR_CR3.UCPD1_DBDIS [DS Table 12 note 6].
  - In this design PB4 is ENC_MISO (driven by the encoder) and PB6 is ECAT_SYNC1 (driven by
    the LAN9252). Firmware sets UCPD1_DBDIS early in boot.
- HRTIM outputs exist only on PA8–PA11 and PB12–PB15 (no channels E or F in this package).
  TIM1_CH1/2/3 are on PA8/PA9/PA10.
- Supply pins:

  | Pin | Numbers |
  |---|---|
  | VDD | 24, 36, 48 |
  | VSS | 23, 35, 47 |
  | VDDA | 21 |
  | VSSA | 19 |
  | VREF+ | 20 (a separate pin) |
  | VBAT | 1 |

  VREF+ must sit between 2 V and VDDA when VDDA ≥ 2 V [DS §3.11.2].
- Decoupling, with DS Figure 16 as the baseline:
  - 100 nF per VDD pin, plus 4.7 µF;
  - VDDA: 1 µF plus 10 nF (AN5093 asks for 100 nF; 100 nF was fitted);
  - VREF+: 1 µF plus 100 nF;
  - VBAT tied to VDD with 100 nF (AN5093 §2.1.3).
- NRST: 100 nF to GND [DS Figure 27]. BOOT0 (PB8): pulled down for Flash boot.
- Documents disagree in places:
  - AN5093 Table 11 gives VDD as pin 26; DS says 24.
  - AN5093 Figure 8 and Tables 9/10 disagree on capacitor values.
  - DS Table 12 prints "OMP5_OUT" for COMP5_OUT on PA9.
- HSE crystal: Gm_crit_max is 1.5 mA/V [DS Table 41; AN2867 Table 6].
  - CALC for the NDK CS08664-24M (ESR 80 Ω, C0 0.60 pF ±30 %, CL 8 pF): gm_crit is
    0.54–0.56 mA/V, which passes.
  - With AN5093's 390 Ω series resistor it would be 3.3 mA/V, which fails, so no series
    resistor is fitted.
  - Load caps = 2 × (8 pF − Cstray). 10 pF assumes about 3 pF of stray; tune by measuring
    the frequency error.

**AS5047U**
- Pins:

  | Pin | Function |
  |---|---|
  | 1 | CSn |
  | 2 | CLK |
  | 3 | MISO |
  | 4 | MOSI |
  | 5 | TEST (to GND) |
  | 6 | B |
  | 7 | A |
  | 8 | W/PWM |
  | 9 | V |
  | 10 | U |
  | 11 | VDD |
  | 12 | VDD3V3 (1 µF) |
  | 13 | GND |
  | 14 | I/PWM |

  [U p.3–4]. Figure 61 labels pins 6 and 7 the other way round, a drawing error.
- Pinout identical to the AS5047P [P p.3–4], so the parts are footprint-compatible. The SPI
  protocol differs (CRC on the U, parity on the P), so firmware is not interchangeable.
  Register maps were not compared (UNVERIFIED).
- 3.3 V mode: tie VDD to VDD3V3 [U p.11]. 100 nF plus 1 µF satisfies both the figure and the
  pin table. OTP programming needs VDD of 3.3–3.5 V.
- SPI: slave, up to 10 MHz, mode 1, MSB first. Frames are 16-bit (no CRC), 24-bit or 32-bit
  with CRC-8 (polynomial 0x1D, initial value 0xC4, final XOR 0xFF) [U p.16–23].

**NDK NX2016SA 24 MHz (CS08664-24M)**

| Parameter | Value |
|---|---|
| Crystal terminals | #1 and #3 |
| Ground (cover) | #2 and #4. The chamfered pad is #4, not #1 |
| Tolerance | ±10 ppm |
| Over temperature (−40…85 °C) | ±18 ppm |
| ESR | 80 Ω max |
| CL | 8 pF |
| Drive level | 200 µW max |

**Tag-Connect TC2030 (SWD)**

| Pad | Signal |
|---|---|
| 1 | VCC |
| 2 | SWDIO |
| 3 | nRESET |
| 4 | SWCLK |
| 5 | GND |
| 6 | SWO |

- Footprint (Rev B): six Ø0.787 mm pads at 1.27 mm pitch in two rows, plus three Ø0.991 mm
  non-plated alignment holes. No paste on the pads. Mark the part DNL in the BOM.
- UNVERIFIED: which middle pad is 3 and which is 4 (the drawing leaves them unlabelled).

## UNVERIFIED (summary)
1. Latest revisions:
   - ST product page timed out.
   - No document list was visible on the AS5047U/P pages.
   - A newer Tag-Connect footprint URL returned 404.
2. Meaning of `ADC12_INx`.
3. 5 V tolerance of FT_a pins while their analog switch is on.
4. Option-byte factory defaults.
5. HSE drive level and frequency error on the real board.
6. TC2030 middle-pad numbering.
7. AS5047U vs AS5047P register-map compatibility.
