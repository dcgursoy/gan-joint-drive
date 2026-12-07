# P4: EtherCAT interface, verified pin tables and reference-design parts (Rev A)

Board: Rev A GaN joint drive. Two-port EtherCAT SubDevice, LAN9252I/ML (64-QFN) on SPI to an STM32G474.
Research date: **2026-12-06**. Stock figures were read on that date.

**Deliverables in this folder**

| File | Content |
|---|---|
| `LAN9252_QFN64_pins.csv` | All 64 pins plus the exposed pad, with 2-port SPI-mode function, connection, strap and source |
| `SM453229-381N7Y_pins.csv` | Bourns chip LAN transformer, 7 pins |
| `SRF2012A-801Y_pins.csv` | Bourns common-mode choke, 4 pins |
| `SM04B-GHS-TB_pins.csv` | JST GH 4-pin side-entry header (4 contacts + 2 reinforcement tabs) |
| `24LC32AT-I_OT_pins.csv` | 32 Kbit I²C EEPROM, SOT-23-5 |
| `SiT1602BI-x1-33E-25MHz_pins.csv` | Recommended 25 MHz oscillator (extra, for the clock symbol) |

Every CSV has the columns `pin,name,type,active_low,strap,description,source`. The CSVs use ASCII ("ohm", "uF") so that any import tool reads them.

---

## 0. Method, sources and limits

**Rules followed.** Every value below comes from a manufacturer document that I opened and read on 2026-12-06. Items I could not confirm are marked **UNVERIFIED** with the reason. Items marked *(my suggestion)* or *(my inference)* are engineering choices or deductions; no datasheet states them.

**Reading method.** Text was extracted with `pdftotext -layout` and `pdfplumber` (for tables). Every schematic and drawing quoted here was rendered to PNG with `pypdfium2` and viewed. I also cross-checked all 64 LAN9252 pin names in the CSV against the checklist's pin table (SC471248 p.26) with a script: 0 mismatches.

**Primary sources**

| Short name | Document | Revision / date | Where it came from |
|---|---|---|---|
| **DS** | Microchip *LAN9252 2/3-Port EtherCAT SubDevice Controller with Integrated Ethernet PHYs*, **DS00001909C** | Rev C (revision table "04-09-24"), © 2024 | ww1.microchip.com URL linked from the LAN9252 product page (fetched by the previous agent today) |
| **SC** | *Schematic Checklist for the LAN9252, 64-pin SQFN*, **SC471248** | **Rev B**, 10-15-15 | linked from the LAN9252 product page |
| **EVB-SPI** | **EVB-LAN9252-SPI** schematic (Altium, 4 sheets; project "JUTLAND", PN UNG_8088) | **Rev A0**; revision table 2016/11/08 "Pre-release"; sheet dates 08-12-2016 / 06-12-2016 | `ww1.microchip.com/.../BoardDesignFiles/EVB-LAN9252-SPI.PDF`, linked from microchip.com/en-us/development-tool/EVB-LAN9252-SPI (read in the browser today). **This is the Microchip board closest to this design (2-port, SPI, ≥32 Kbit EEPROM).** |
| **EVB-DIGIO** | EVB-LAN9252-DIGIO schematic (9 sheets) | Rev B, sheets dated 2014-10-21 to 2015-02-24 | previous agent's download |
| AN1920 | *LAN9252 EEPROM Configuration and Programming*, DS00001920B | 03-26-19 | previous agent's download |
| SM453229 | Bourns *SM453229-381N7Y 10/100/1000 Base-T Chip LAN Transformer* | **REV. 02/22** (p.3) | previous agent's download from bourns.com |
| SRF2012A | Bourns *SRF2012A Series – Common Mode Chip Inductors* (SRF2012A-801Y sheet) | **REV. 06/24** (p.2); PDF modified 2026-05-16 | `bourns.com/docs/product-datasheets/srf2012a-801y.pdf` |
| JST GH | JST catalog *GH Connector* (eGH.pdf) | no document number, revision or date printed | previous agent's download |
| 24LC32A | Microchip *24AA32A/24LC32A*, **DS20001713P** | Rev P, © 2002–2023 | previous agent's download |
| SiT1602 | SiTime *SiT1602B Low Power, Standard Frequency Oscillator* | **Rev 1.08, 1 Jan 2023** | sitime.com/datasheet/SiT1602 |
| BLM18EG221SN1D | Murata product page | read 2026-12-06 | pim.murata.com (browser) |

**Access limits**
- **Digi-Key:** both WebFetch and the built-in browser stop at a Cloudflare "Just a moment…" challenge page (HTTP 403). I did not try to get past it. **Every Digi-Key stock figure is UNVERIFIED.**
- **LCSC:** the web pages render stock with JavaScript, but LCSC's own product-detail JSON endpoint (`wmsc.lcsc.com/ftps/wm/product/detail?productCode=Cxxxx`) returns live stock. **LCSC figures below are live values from that endpoint.** LCSC search is blocked (403), so a part with no known C-number could not be looked up.
- Other stock figures come from findchips.com (Newark, Avnet, TME, SiTime, Unikey and others).

**Corrections and additions to `docs/part_verification/D_ethercat.md`**
1. **The EVB-DIGIO strap table is on sheet 7 of 9** ("STRAP, GPIO, I2C & FXLOS", dated 2015-02-24), not sheet 6.
2. **SM453229 pin decoding: confirmed** from the rendered schematic (§2.1). Windings are 1–5–2 (internal centre tap on pin 5) and 6–4 / 3–7, and pins 3 and 4 shorted together form the second centre tap. Pin 1 is in phase with pin 6.
3. **SRF2012A-801Y is now checked (§2.2).** One discrepancy: Bourns REV. 06/24 gives 100 VDC rated / 250 VDC withstand, while distributor listings (Digi-Key title, a Farnell-hosted copy) show 50 VDC / 125 VDC. Follow the Bourns sheet.
4. **JST GH side-entry dimensions:**
   - header height **4.25 mm** (p.3 drawing) and mated height **(4.35) mm** (p.2), so these are no longer UNVERIFIED;
   - land-pattern depth **5.4 ±0.1 mm** is confirmed (p.2).
5. **Live LCSC stock** is now known for LAN9252I/ML, SM453229-381N7Y, SM04B-GHS-TB and 24LC32AT-I/OT (§7).
6. **Crystal series resistor position.** Microchip's own EVB-SPI places a **0 Ω footprint (R25, 0603) between the crystal/C20 node and OSCI (pin 1)**. The previous note assumed the OSCO side. The DS does not say which side (Note 32).
7. **Oscillator route now researched (§5).** DS §18.7 says a single-ended oscillator drives OSCI and **OSCO is left unconnected**. The ICLK input levels are in DS Table 18-6 (p.312).
8. **New finding:** Microchip's EVB-SPI drives an "ERR" LED from the host connector (R24 270 Ω, green LED, B2B pin 20; sheet 4). That confirms an ERR LED must come from an MCU GPIO.

---

## 1. LAN9252I/ML, 64-QFN

Full table: **`LAN9252_QFN64_pins.csv`** (65 rows). The names and pin numbers come from DS Fig 3-1 (p.11) and Table 3-1 (pp.12–13), and the checklist pin table (SC p.26) agrees with them.

### 1.1 Which mode-column applies
- DS Table 3-1 has five pin-name columns: HBI indexed, HBI multiplexed, Digital I/O, **SPI with GPIO**, and SPI with MII.
- DS §2.0 (p.10) defines "SPI … while also providing up to 16 inputs or outputs for general purpose usage" as microcontroller mode, and "SPI with MII" as expansion (3-port) mode.
- **This design is 2-port + SPI, so the "SPI with GPIO" column applies.**
- Chip mode comes from the CHIP_MODE straps (DS Table 14-1, p.296).
- **The PDI is not strapped.** It is selected by the PDI Control register 0x0140, which loads from the EEPROM: **0x80 = SPI** (DS Table 14-2, p.296). The EEPROM image must therefore set PDI = SPI.

### 1.2 SPI/SQI PDI pins and host-side signals
| Signal | Pin | Buffer (DS) | Active low | Notes | Source |
|---|---|---|---|---|---|
| **SCK** | **19** (D9/AD9/LATCH_IN/SCK) | VIS (PU) | – | Input sampled on SCK **rising** edge, output driven on the **falling** edge. "SCK … can be either an active high pulse or an active low pulse". *My inference: this is SPI mode 0 or 3; the DS does not name modes.* f_SCK ≤ 80 MHz; READ (03h) ≤ 30 MHz | DS Table 3-8 p.24; §10.1–10.2 p.102 |
| **SI** (MOSI) | **17** (D0/AD0/WD_STATE/SI/SIO0) | VIS (PU) | – | Shared with SIO0 | DS Table 3-8 p.24; SC p.21 |
| **SO** (MISO) | **13** (D1/AD1/EOF/SO/SIO1) | VO8 (PU), Note 9 | – | 3-stated while SCS# is high. Note 9: it has a pull-up because it is also SIO1 | DS Table 3-8 p.24 |
| **SCS#** | **50** (D5/AD5/OUTVALID/SCS#) | VIS (PU) | **Yes** | Low selects the device | DS Table 3-8 p.24; SC p.21 |
| SIO2 | 12 | VIS/VO8 (PU) | – | Dual/quad/SQI only | DS Table 3-8 p.24 |
| SIO3 | 35 | VIS/VO8 (PU) | – | Dual/quad/SQI only | DS Table 3-8 p.24 |
| **IRQ** | **44** | VO8/VOD8 | **Yes by default** | IRQ_CFG (054h) defaults: IRQ_TYPE = 0 (**open-drain**), IRQ_POL = 0 (active-low). Open-drain is always active-low. **Needs a pull-up to VDDIO** unless firmware switches it to push-pull | DS Table 3-13 p.27; §8.3.1 p.57–58; SC p.15 |
| **SYNC0/LATCH0** | **34** | VO8/VOD8/VOS8 (out); VIS (in) | configurable | Direction, driver and polarity come from EEPROM (Sync/Latch PDI Config 0x0151). **High-Z until the EEPROM loads** | DS Table 3-9 p.24; §12.2.1 p.197 |
| **SYNC1/LATCH1** | **18** | same | configurable | same | same |
| **RST#** | **11** | VIS/VOD8 (PU) | **Yes** | Optional (internal POR). It is also an open-drain **output** during POR and EtherCAT reset, so drive it from an MCU **open-drain** pin. If driven: low ≥ **200 µs**; release ≥ **25 ms** after the supplies are valid; strap setup ≥ 200 ns / hold ≥ 10 ns; the clock must be stable before release | DS Table 3-13 p.27; §6.2.1.2 p.39–40; Table 18-10 p.317 |

**SPI timing** (previous agent's reading, DS Table 10-3 p.119): t_high/t_low ≥ 5.5 ns; t_su ≥ 3 ns; t_hd ≥ 4 ns; SCS# inactive ≥ 50 ns; **t_v ≤ 11.0 ns at 30 pF**. Note 5 says the host may need to delay sampling at the top clock rates.

**Reference circuit** (EVB-SPI sheet 2): RST# has a 10 kΩ 1% pull-up to 3V3, a 0.1 µF capacitor to GND and a push-button. IRQ goes to TP4 (DNP). SYNC0/SYNC1 go to TP6/TP5 (DNP) and the host connector, with no pull resistors.

### 1.3 Configuration straps (2-port, SPI, 32 Kbit EEPROM)
Straps latch at POR, RST# or EtherCAT reset (DS §7.0 p.51). If a strap pin also drives a load (an LED), add an external resistor so the latched level is guaranteed (DS §7.0 p.51; SC p.25 item 8).

| Strap | Pin | Internal termination | Required value | How (reference) | Source |
|---|---|---|---|---|---|
| **E2PSIZE** | 45 (RUNLED) | PU | **1** (32 Kbit–4 Mbit) for the 24LC32A | 10 kΩ 1% to 3V3 (EVB-SPI R10). Side effect: **RUN LED becomes active-low**. Wire it 3V3 → LED → 270 Ω → pin 45 (EVB-SPI D1, R9) | DS Table 3-12 p.26; Table 7-1 p.51; SC p.23; EVB-SPI sheet 3 |
| **CHIP_MODE1** | 46 (LINKACTLED1) | PU | **0** | 10 kΩ 1% to GND (EVB-SPI R12; SC p.24: "can be driven low with an external 1.0 kΩ"). Side effect: LED1 **active-high**. Wire it pin → 1 kΩ → LED → GND (EVB-SPI R14 + MagJack LED) | DS Table 3-12 p.26; Table 7-1 p.51; Table 14-1 p.296 |
| **CHIP_MODE0** | 48 (LINKACTLED0) | PU | **0** (CHIP_MODE[1:0] = 00 = 2-port, port 0 = PHY A, port 1 = PHY B) | 10 kΩ to GND (EVB-SPI R11); LED via 1 kΩ (EVB-SPI R3) | same |
| TX_SHIFT1 / TX_SHIFT0 | 15 / 16 | PU | don't care (MII port only) | none | DS Table 3-6 p.21; Table 7-1 p.52 |
| MII_LINKPOL | 29 | PU | don't care (MII port only) | none | DS Table 3-12 p.26; Table 7-1 p.51 |
| FXLOSEN (3-level) | 8 | none listed (AI) | **< 1 V** (copper) | Tie to GND (EVB-SPI direct; SC p.11 suggests 10 kΩ pull-down) | DS Table 3-5 p.20; Table 7-1 p.52 |
| FXSDENA | 9 | none (AI). The FXLOSA pull-up is *disabled* when FX-LOS is not selected | **< 1 V** (copper, port A) | Tie to GND (EVB-SPI direct; SC 10 kΩ) | DS Table 3-3 p.18; SC p.11 |
| FXSDENB | 10 | as above | **< 1 V** (copper, port B) | Tie to GND | DS Table 3-4 p.19; SC p.11 |
| *(hard tie)* REG_EN | 7 | **none** | **3.3 V** (internal 1.2 V regulators on) | Direct to 3V3 | DS Table 3-13 p.27; SC p.25 |
| *(hard tie)* TESTMODE | 41 | PD | **VSS** | Direct to GND (if asserted, it switches pins 42/43/46/48 to JTAG) | DS Table 3-13 p.27; §17 p.305 |

**LED polarity rule.** DS §12.10 (p.208) only says polarity "is determined based on the corresponding LED polarity strap". The mapping (strap 0 → active-high, strap 1 → active-low) comes from the EVB-DIGIO sheet 7 "Strap Details" table, and the EVB-SPI circuits are wired that way. SC p.17 shows the same rule for pin 29.

### 1.4 EEPROM pins
- EESDA = pin 42 (VIS/VOD8); EESCL = pin 43 (VOD8). Both need an external pull-up "at all times" (DS Table 3-11 p.25).
- The I²C controller runs "in fast-mode with a rate of 148.8 kHz", with tr/tf ≤ 300 ns (DS §13.1, Table 13-1, p.295).
- Pull-up values: SC p.23 says 10 kΩ; EVB-SPI uses 2 kΩ 0603 0.1% (R19/R20).
- **An EEPROM is mandatory** ("For EtherCAT operation, an EEPROM is required", SC p.23).

### 1.5 RBIAS
**12.1 kΩ, 1 %, from pin 57 to GND.** The pin sits at about 1.2 V and the resistor dissipates about 1 mW.
Sources: DS Table 3-5 p.20; SC p.14; EVB-SPI R1 "12.1k 0603 1%".

### 1.6 Supply pins, decoupling and ferrite beads
Values below are per the checklist (SC pp.12–13, p.25), with the Microchip EVB-SPI implementation (sheet 2) alongside.

| Rail / pins | Checklist requirement | EVB-SPI implementation | Source |
|---|---|---|---|
| VDD33, pin 5 (regulator input) | +3.3 V (even with regulators off); **one 0.01 µF, 0603 or smaller** | Direct to 3V3; shares 6 × 0.1 µF on 3V3 (C7–C12) | DS Table 3-15 p.28; SC p.12 |
| **VDD33TXRX1**, pin 51 | From +3.3 V **through a ferrite bead**, **bulk capacitance on each side** of the bead, 0.01 µF at the pin | FB1 BLM18EG221SN1D; C2 0.1 µF; C1 1 µF **DNP** | SC p.12 items 3–4 |
| **VDD33TXRX2**, pin 64 | Through a **second** ferrite bead; same capacitors | FB2; C18 0.1 µF; C17 1 µF DNP | SC p.12 items 5–6 |
| **VDD33BIAS**, pin 58 | Through a **third** ferrite bead; same capacitors | FB3; C19 0.1 µF | SC p.12 items 7–8 |
| VDDIO, pins 14, 20, 32, 37, 47 | 1.62–3.6 V (use 3.3 V); **0.01 µF per pin** | Direct to 3V3 | DS §18.2 p.307; SC p.12 |
| **VDDCR**, pins 6, 24, 38 (1.2 V regulator output) | 0.01 µF per pin, close, no vias. **Pin 6: ≥ 1.0 µF bulk plus 470 pF.** ESR: DS says "1.0 µF 0.1 Ω ESR"; SC says "no more than 2.0 Ω", very low-ESR ceramic. **Do not power other circuits from it** | C13 1 µF 16 V 0603 "Low ESR"; C14 470 pF; C15/C16 0.1 µF; "C13 & C14 close to Pin6" | DS §4.1.1 p.31; Fig 4-1 p.29; Table 3-15 p.28; SC p.13 |
| **VDD12TX1 / VDD12TX2**, pins 56 / 59 | **Tie together**; feed from VDDCR **through a ferrite bead**, bulk on each side, 0.01 µF per pin | FB4 BLM18EG221SN1D from VDDCR; C4/C5 0.1 µF; C3/C6 1 µF DNP | DS Table 3-5 p.20; SC p.13 |
| OSCVDD12, pin 3 | With REG_EN high it is fed internally; "can be left as a no-connection"; no external capacitor required | Not connected | SC p.14 item 6; DS §4.1.2 p.31 |
| OSCVSS, pin 4 | Directly to digital ground | Ground (note "OSCVSS need to connect to Chip GND") | SC p.14 item 7 |
| VSS exposed pad | Solid digital ground plane, via array; one digital ground recommended | GND | DS Table 3-15 p.28; SC p.13 |
| Every plane | "enough bulk capacitors (4.7–22 µF caps) for each power plane" | – | SC p.25 item 7 |

**Ferrite bead used by Microchip: Murata BLM18EG221SN1D.** The Murata product page (read 2026-12-06) gives:
- 220 Ω ±25 % at 100 MHz;
- 2,000 mA rated at 85 °C;
- DCR 0.05 Ω max;
- 1608 (0603) size, −55…125 °C;
- status **In Production**.

**Load to size for.** About 112 mA typical 3.3 V device current plus **82 mA through the magnetics** (both PHYs, 100BASE-TX, regulator on) (DS Table 18-5 p.310). The DS gives no maximum current.

**Note on the 0.01 µF / 0.1 µF difference.** The checklist asks for 0.01 µF at each pin; both EVBs fit 0.1 µF. *(My suggestion: follow the checklist at the pins; adding a 0.1 µF next to each costs little.)*

### 1.7 PHY line components (per port, × 2)
| Item | Value | Source |
|---|---|---|
| Pull-ups on TXP, TXN, RXP, RXN | **4 × 49.9 Ω 1 %** to VDD33TXRXx (EVB: 0603, 1/10 W) | SC p.2 (port A), p.3 (port B); EVB-SPI R4–R7, R15–R18 |
| EMC capacitors | 4 × "less than 22 pF" from each line to digital ground, **DNP** (EVB: 10 pF 50 V 5 % 0603 DNP). EVB note: "required for operation in an EMI constrained environment" | SC p.2–3 item 7; EVB-SPI C23–C26, C29–C32 |
| Chip-side TX centre tap | **Directly to VDD33TXRXx** (EVB: through a 0 Ω 0603 link, R8/R21) | SC p.5–6 item 1; EVB-SPI sheet 3 |
| Chip-side RX centre tap | Tied to the TX centre tap, **plus 0.022 µF to digital ground** (EVB: 0.022 µF 50 V 10 % 0603, C27/C33) | SC p.5–6 item 2; Fig 2 p.4 |
| Cable-side centre taps (TX and RX) | **Each through 75 Ω**, both to **one shared 1000 pF 2 kV** capacitor to chassis ground | SC p.5–6 items 3–5 |
| Unused RJ45 pairs (4/5, 7/8) | Not applicable: the 4-pin GH cable has no unused pairs | SC p.7 |
| Chassis to digital ground | Large SMD footprint (**SMD_1210**): open, 0 Ω, capacitor or ferrite bead, for EMI tuning (EVB: 0 Ω 1210 5 %, R13/R23) | SC p.25 item 6; EVB-SPI sheet 3 |
| Magnetics type | Auto-MDIX-style (symmetric) magnetics required for HP Auto-MDIX. **HP Auto-MDIX is enabled by default** (AMDIXCTRL = 0) | SC p.5 item 10; DS §11.2.5 p.127; §11.2.16.18 p.167 |
| Port naming | **Port A = EtherCAT port 0 (IN, towards the master); Port B = port 1 (OUT)**. EVB-SPI labels them "Copper Port-A(IN)" and "Port-B(OUT)" | DS Table 14-1 p.296; Table 3-3/3-4 notes |

### 1.8 Unused pins, and the digital-I/O pins in SPI mode
**What the sources say**
- In 2-port SPI mode, these 16 pins are **GPI/GPO[15:0]**:

  | GPIO | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
  | Pin | 36 | 39 | 40 | 49 | 23 | 22 | 21 | 16 | 15 | 33 | 29 | 26 | 27 | 28 | 30 | 31 |

  (DS Table 3-1 pp.12–13; SC p.21.)
- **Direction and buffer type** are set per pair by the EEPROM-loaded Extended PDI Configuration register (0x0152): bits 7:0 set direction (1 = output), bits 15:8 set the buffer (1 = open-drain). **The default is 0, so all GPIOs are inputs** (DS §12.6 p.201; §12.14.30 p.249–250).
- GPO pins are high-Z until the EEPROM has loaded (DS Table 3-10 p.24).
- **The GPI buffer is VIS with no internal pull listed** (Table 3-10).
  - Pins 15, 16 and 29 have strap pull-ups (TX_SHIFT1/0, MII_LINKPOL).
  - The MII-function inputs (pins 26, 27, 28, 30, 31, 33, 36) are listed as VIS (PD), but that listing is under the MII function. **Whether those pull-downs are active in SPI-with-GPIO mode is UNVERIFIED** (the DS does not say).
- **Pin 25** (A1/ALELO/OE_EXT/MII_CLK25) has **no function** in SPI-with-GPIO mode (Table 3-1 shows "-"). Its electrical state in this mode is **UNVERIFIED**.
- SIO2 (12) and SIO3 (35) have internal pull-ups (Table 3-8).
- **No Microchip document I read gives a rule for terminating unused GPIO pins.**
  - The DS (p.6, Table 1-2) only says internal pulls "prevent unconnected inputs from floating".
  - The EVB-SPI routes every D/A pin to its host connector, unterminated, because it also supports HBI.

**Recommendation** *(my suggestion, not from a source)*:
1. **Bring some GPIOs to the STM32 or to test pads.** They are free I/O under master control.
2. **Put 10 kΩ to GND on every unused GPI/GPO pin and on pin 25.**
   - A blank EEPROM at first power-up leaves every GPIO as an input with no defined level.
   - Use a resistor, not a direct tie, because a later EEPROM image could configure the pin as a push-pull output.
   - Pulling pins 15, 16 and 29 low only changes MII straps, which are unused in 2-port mode.
3. **SIO2/SIO3:** leave them unconnected (internal pull-ups) for single-lane SPI, or route them to the STM32G474 QUADSPI IO2/IO3 to keep the option of quad mode.
4. **SYNC0/SYNC1:** add a 10 kΩ pull-down at each MCU input, because the pins are high-Z until the EEPROM loads.

---

## 2. Magnetics

### 2.1 Bourns SM453229-381N7Y (× 4: TX and RX on each port)
Source: Bourns datasheet **REV. 02/22**, p.1. The electrical schematic and the top-view pad drawing were rendered and read.

| Pin | Function (from the schematic) |
|---|---|
| 1 | Winding W1 end, **polarity dot** |
| 5 | **W1 centre tap, internal** (one pin) |
| 2 | Winding W1 other end |
| 6 | Winding W2 end, **polarity dot** (in phase with pin 1) |
| 4 | End of the upper half of W2 (6–4) |
| 3 | Start of the lower half of W2 (3–7), with dot |
| 7 | Winding W2 other end (in phase with pin 2) |

- **Pins 3 and 4 must be shorted on the PCB to form the W2 centre tap.** Every specification is stated with "short 3-4":
  - inductance 380 µH min at 0 mA and **350 µH min at 8 mA DC** (pins 1-2 and 6-7);
  - turns ratio 1-2 : 6-7 = **1 : 1 ±3 %**;
  - capacitance pins 5–3 = 35 pF typ;
  - hipot pin 1 to 6 = **1500 VAC, 60 s**; pulse 2400 V, 1.2/50 µs;
  - insertion loss −1.5 dB max (1–100 MHz); −40…+85 °C; 2000 per reel;
  - body 4.70 × 3.30 × 2.90 mm max.
- **Package layout (top view):** pads 4, 3, 2, 1 run top to bottom on the left edge; pads 7, 6, 5 run top to bottom on the right edge, and pad 5 is the large pad.
- **Verdict on the previous agent's decoding:** "Windings 1–5 (CT)–2 and 6–4 / 3–7; joining pins 3 and 4 forms the second centre tap" is **confirmed**.

**Chip side and cable side.** The datasheet does **not** say which winding faces the PHY. The part is a symmetric 1:1 transformer with a centre tap on both sides, so either orientation is electrically valid (this side is **UNVERIFIED**; Bourns gives no application circuit).
*(My suggestion)*
- **Chip side = W1 (pins 1, 5, 2).** Pin 5 is a single internal centre tap and carries the PHY driver bias current (about 41 mA per port; DS Table 18-5 lists 82 mA for both PHYs).
- **Cable side = W2 (pins 6, 7, with 3+4 shorted).** This centre tap only feeds the 75 Ω / 1000 pF termination.
- Wiring per port:
  - **TX transformer:** pin 1 = TXPx; pin 2 = TXNx; pin 5 → VDD33TXRXx. Pin 6 → CMC → TX+; pin 7 → CMC → TX−. Pins 3+4 → 75 Ω → C_magterm.
  - **RX transformer:** pin 1 = RXPx; pin 2 = RXNx; pin 5 tied to the TX pin 5, plus 0.022 µF to GND. Pin 6/7 → CMC → RX+/RX−. Pins 3+4 → 75 Ω → the same C_magterm.
- **Layout consequence.** Because of the package's pad order, each winding's centre-tap pad sits on the *opposite* edge from that winding's signal pads: pin 5 is beside pins 6/7, and pins 3/4 are beside pins 1/2. The centre-tap traces therefore cross the "halfway through the magnetics" plane boundary that the routing checklist recommends. Plan the plane cut around this.

**Stock (2026-12-06):** LCSC **C913239: 5,643** (live, $0.78 at qty 1); Newark 31,050 + 4,000; New Advantage 84,000; Vyrian 17,153; Avnet 4,000 (findchips). Digi-Key: **UNVERIFIED** (challenge page). Lifecycle: no status field on any source → **UNVERIFIED** (no EOL notice seen).

### 2.2 Bourns SRF2012A-801Y common-mode choke (× 4)
Source: Bourns datasheet **REV. 06/24**, p.1. Bourns lists it there for use "with Chip LAN transformers SM453229-231N7Y and SM453229-381N7Y". The SM453229 datasheet says "Pair with common mode choke SRF2012A-801Y for EMI reduction".

| Item | Value |
|---|---|
| Pinout | **Line 1 = pins 1→2; line 2 = pins 4→3.** Dots at pins 1 and 4. Pads: 1 top-left, 2 top-right, 3 bottom-right, 4 bottom-left |
| Impedance | **800 Ω ±25 % at 100 MHz / 1 V** |
| Rated current | **Irms 300 mA** (temperature rise 20 °C at rated Irms) |
| DCR | **0.88 Ω max** |
| Voltage | 100 VDC rated (max); 250 VDC withstand (max); insulation 10 MΩ min at 100 VDC |
| Size | **2.0 ±0.2 × 1.2 ±0.2 × 1.2 ±0.2 mm** (2012 metric / 0805). Recommended layout dimensions 1.25 / 2.60 / 1.40 / 0.45 mm on p.1 |
| Construction | Shielded, bifilar, ferrite core, Sn terminals; **AEC-Q200 compliant**; −55…+125 °C; 2000 per 7-inch reel |
| Status | Datasheet current (REV. 06/24). **No lifecycle field found → UNVERIFIED.** The Bourns product page redirects to a category page, and Octopart returns 403 |
| Stock (2026-12-06, findchips) | **Newark 57,000** (and 9,818); **TME 16,000**; Bristol 2,355 / 2,000; Avnet 0; RS 0. **Digi-Key: UNVERIFIED** (challenge page; one search snippet showed a Digi-Key TW region page with stock, not confirmed). **LCSC: no listing found** (LCSC search API 403; no C-number in web search) |
| Discrepancy | Distributor listings show "50 VDC" and a Farnell-hosted older copy shows 125 VDC withstand. Bourns REV. 06/24 shows 100 / 250 VDC. **Follow Bourns** |

**Placement.** The datasheets do not show where the choke goes. *(My inference from Microchip's own schematics:)* the integrated MagJack symbol drawn on EVB-SPI sheet 3 and EVB-DIGIO sheet 5 (Pulse J0011D01BNL) puts the common-mode choke **between the transformer's cable side and the connector**, with the 75 Ω / 1000 pF 2 kV termination taken from the transformer's cable-side centre tap. Use that order: PHY → 49.9 Ω pull-ups → transformer → CMC → connector. Orient pins 1/4 towards the transformer.

---

## 3. JST SM04B-GHS-TB (× 2) and pin assignment

Source: JST GH catalog (eGH.pdf), pp.1–3 (rendered).
- **Mechanical data:**
  - 1.25 mm pitch; side-entry (right-angle) SMT header;
  - **A = 3.75 mm** (pin 1 to pin 4), **B = 8.25 mm** overall width;
  - header height **4.25 mm**; 4.05 mm deep plus 0.8 mm overhang (p.3 drawing);
  - mated height **(4.35) mm** and mated length **(7.15) mm** (p.2).
- **Land pattern** (p.2, "viewed from the connector mounting surface"):
  - 4 signal pads, 0.6 ±0.05 wide at 1.25 ±0.05 pitch;
  - **2 reinforcement pads, 1.0 ±0.1 × 2.7 ±0.1 mm**, at 1.35 ±0.1 from the outer contact;
  - pattern depth 5.4 ±0.1 mm.
  - **"No. 1 circuit" is the left-most contact** in both the front-view and land-pattern drawings.
- **Electrical:** 1.0 A AC/DC (AWG 26), 50 V AC/DC, −40…+105 °C (p.1, previous agent). Mating housing **GHR-04V-S**; contact SSHL-002T-P0.2, AWG 30–26 (pp.2–3).
- **Mounting tabs.**
  - The header table lists "Reinforcement: Copper alloy, tin-plated" as a separate part from the "Base contact" (p.3), and the land pattern includes pads for them.
  - **The catalog does not give the tabs any electrical function and does not say to connect them to any net.**
  - **Solder them (they carry the mechanical retention). Electrically, leave them isolated or tie them to chassis/GND.** That is the designer's choice; nothing in the catalog requires a connection.
  - Never connect them to a signal. They are labelled MP1/MP2 in the CSV.
- **Stock:** LCSC **C189895 (SM04B-GHS-TB(LF)(SN)): 44,885** live; MOQ 5 at $0.31.

**4-pin Ethernet pin assignment: there is no common robotics standard.** Published 4-pin JST GH Ethernet ports disagree:

| Product (manufacturer doc) | Pin 1 | Pin 2 | Pin 3 | Pin 4 |
|---|---|---|---|---|
| Holybro Pixhawk 6X baseboard "ETH Port" (docs.holybro.com, read today) | RXN | RXP | TXN | TXP |
| EchoMAV EchoPilot carrier J9/J15, part SM04B-GHS-TB, mate GHR-04V-S (echomav.github.io, read today) | Rx+ | Rx− | Tx+ | Tx− |

The Pixhawk connector standard DS-009 v0.1.0 does not define an Ethernet port (checked: its table of contents has no Ethernet section), and DS-010 only covers the autopilot bus.

**Suggested assignment** *(my suggestion)*: **1 = TX+, 2 = TX−, 3 = RX+, 4 = RX−** on both connectors.
- Each pair sits on adjacent pins, ready for a twisted pair.
- It keeps the RJ45 MDI order the checklist uses (RJ45 pin 1 TX+, 2 TX−, 3 RX+, 6 RX−; SC p.5 items 6–9), so a master adapter cable is a straight GH 1, 2, 3, 4 → RJ45 1, 2, 3, 6.
- Joint-to-joint straight cables then connect TX to TX. That is resolved by **HP Auto-MDIX, which is enabled by default** (DS §11.2.16.18 p.167); Beckhoff also requires auto-crossover (D_ethercat.md §3.2).
- Keep + to + within each pair.

---

## 4. 24LC32AT-I/OT, SOT-23-5 (× 1)

Source: DS20001713P, p.1 "Package Types", p.5 Table 2-1 and §2, p.7 §5.0.

| Pin | Name | Connection |
|---|---|---|
| 1 | SCL | LAN9252 EESCL (pin 43) + pull-up |
| 2 | VSS | GND |
| 3 | SDA | LAN9252 EESDA (pin 42) + pull-up |
| 4 | VCC | 3.3 V (24LC32A range 2.5–5.5 V) + 0.1 µF (EVB-SPI C28; DS20001713P gives no value) |
| 5 | WP | **Must be tied to VSS or VCC** (§2.4). **Tie it to VSS** so the master can write the SII image |

- **A0–A2:** "For the SOT-23 package, Chip Address Inputs are not available and are not connected" (Table 2-1 note, p.5). "During device addressing, the A1, A2 and A0 Chip Select bits should be set to '0'" (§5.0, p.7). The SOT-23 part "does not support multiple device addressing on the same bus".
- **I²C address:**
  - control byte = **1010 000 R/W**, i.e. **0xA0 write / 0xA1 read**;
  - 7-bit address **0x50** (my arithmetic from the bit pattern);
  - 2 address bytes follow, and only A11–A0 are used (§5.0, Fig 5-2).
  - This matches the ESC requirement that the EEPROM sits at device address 0 (Beckhoff ESC Section I §11.3.1, p.I-97, per D_ethercat.md).
- **LAN9252 side:** 32 Kbit uses 2-byte addressing, so **E2PSIZE = 1** (§1.3).
- **Pull-ups:**
  - DS20001713P §2.2 gives "typical 10 kΩ for 100 kHz, 2 kΩ for 400 kHz"; SC p.23 gives 10 kΩ; EVB-SPI uses 2 kΩ; Beckhoff recommends 4.7 kΩ.
  - *(My suggestion: **4.7 kΩ**. The LAN9252 runs at 148.8 kHz with tr ≤ 300 ns.)*
- **Programming access:** AN1920 §4.4 (DS00001920B p.15) describes programming EEPROMs directly from a .bin file with a USB-I²C adapter. *(My suggestion: put SDA/SCL/3V3/GND test pads near the EEPROM.)*
- **Stock:** LCSC **C616245: 1,491** live, $0.58 at qty 1.

---

## 5. 25 MHz clock

### 5.1 What the LAN9252 requires
From DS §18.7 and Table 18-12 (p.320–321):
- 25.000 MHz, fundamental, parallel resonant.
- **EtherCAT:** tolerance ±15 ppm max at 25 °C; stability ±15 ppm max over temperature; aging ±3–5 ppm typ; **total budget ±25 ppm** (Note 31). Note 30: tolerance and stability combined should be "approximately ±15 ppm (allowing for aging)".
- C0 ≤ 7 pF; CL ≤ 18 pF; R1 ≤ 100 Ω.
- **Drive level ≥ 300 µW** (Note 32). With a **500 Ω series resistor** the requirement drops to 100 µW, provided **C0 ≤ 5 pF, CL ≤ 12 pF and R1 ≤ 80 Ω**. I checked the "≤" signs directly: they are the raw Symbol-font glyph `\uf0a3`.
- OSCI and OSCO pin capacitance: 3 pF typ each (Note 35).

### 5.2 External clock on OSCI
- "The device can accept either a 25 MHz crystal or a 25 MHz single-ended clock oscillator (±50 ppm) input. If the single-ended clock oscillator method is implemented, **OSCO should be left unconnected** and OSCI should be driven with a clock signal that adheres to the specifications outlined throughout Section 18.0" (DS §18.7 p.320; repeated in Table 3-13 p.27).
  - *The ±50 ppm there is the 802.3 figure. For EtherCAT, the ±25 ppm total of Table 18-12 Note 31 still applies.*
- "the clock input must run continuously for normal device operation" (DS §6.1.1 p.37). "The clock input must be stable prior to RST# deassertion" (Table 18-10 note p.317).
- **OSCI input levels (ICLK)**, DS Table 18-6 p.312:
  - V_ILI −0.3 to **0.35 V**;
  - V_IHI **OSCVDD12 − 0.35 V** to **3.6 V**;
  - leakage ±10 µA;
  - absolute maximum on OSCI +3.6 V (DS §18.1 p.307).
  - **A 3.3 V CMOS oscillator is allowed directly**, provided its V_OL ≤ 0.35 V and V_OH ≤ 3.6 V.
- OSCVDD12 stays internally supplied (REG_EN high). Leave pin 3 unconnected, as both EVBs do.

### 5.3 Options checked
| Option | Spec vs requirement | Stock (2026-12-06) | Verdict |
|---|---|---|---|
| **SiTime SiT1602BI-71-33E-25.000000** (2.0 × 1.6 mm) or **SiT1602BI-21-33E-25.000000** (3.2 × 2.5 mm) | **±20 ppm "inclusive of initial tolerance at 25 °C, 1st year aging at 25 °C, and variations over operating temperature, rated power supply voltage and load"** (SiT1602 Rev 1.08 p.1). Ordering code: "I" = −40…85 °C; package "7" = 2016, "2" = 3225; stability "1" = ±20 ppm; "33" = 3.3 V ±10 %; "E" = output enable (p.13). 25 MHz is in the standard list (Table 13). LVCMOS; V_OL ≤ 10 % Vdd at 4 mA; V_OH ≥ 90 % Vdd; tr/tf ≤ 2 ns; start-up ≤ 5 ms (p.2). Pins: 1 OE, 2 GND, 3 OUT, 4 VDD; **0.1 µF required**; **pull-up ≤ 10 kΩ on OE** if not driven (p.2 notes) | -71-: **SiTime 141,151**, Unikey 15,000. -21-: **SiTime 8,817**, Unikey 15,000 (findchips). Avnet 0. **Digi-Key UNVERIFIED** (challenge page). **LCSC: no ±20 ppm industrial 25 MHz SiT1602 found.** LCSC has ±25 ppm variants, e.g. C347825 SiT1602BI-12-33E-25.000000 (2520): stock **0 (pre-sale)** live | **Recommended** |
| Microchip DSC60xx MEMS | Family stability options seen: ±25 / ±50 ppm only, with aging specified separately (search snippets; datasheet not opened) | not checked | Rejected: cannot reach ≤ ±20 ppm total. **UNVERIFIED** |
| 3225 crystal, ≥ 300 µW rated | No in-stock part verified. The previous agent found most 3225 parts rated 100–200 µW (ECS-33B/33B2, Abracon ABM8G). ECS-250-12-33B-CKN-TR fits the Note 32 path (±10/±10 ppm, CL 12 pF, C0 3 pF, ESR 40 Ω, 200 µW), with ±21 ppm worst case | Not stocked per findchips (D_ethercat.md §5). Digi-Key/LCSC: **UNVERIFIED** (blocked) | Fallback only |

### 5.4 Recommendation: oscillator, SiT1602BI-71-33E-25.000000
*(SiT1602BI-21-33E-25.000000 if you prefer the 3.2 × 2.5 mm body.)*
- **Why:**
  - It removes the drive-level problem (Note 32), the load-capacitor tuning and the crystal-sourcing problem.
  - Its ±20 ppm already includes initial tolerance, temperature, supply, load *and* first-year aging, leaving 5 ppm of the EtherCAT ±25 ppm budget for later aging.
- **Circuit:**
  - VDD = 3.3 V with **0.1 µF** at the pin.
  - **OE (pin 1): 10 kΩ to VDD.** Alternatively drive it from an STM32 GPIO.
  - **OUT (pin 3) → LAN9252 OSCI (pin 1)**, short trace. *(My suggestion: a 0603 series footprint near the oscillator, fitted with 0 Ω, so a 22–33 Ω damping resistor can be tried if ringing appears.)*
  - **LAN9252 OSCO (pin 2) unconnected.** OSCVDD12 (pin 3) unconnected. OSCVSS (pin 4) to GND.
- **Caveats (please read):**
  - **V_OL margin.** SiT1602 V_OL is "≤ 10 % Vdd" at 4 mA: 0.33 V at 3.3 V, but 0.363 V at the 3.63 V top of the "33" supply range, against LAN9252 V_ILI max 0.35 V. Keep the 3.3 V rail at ≤ 3.5 V. *(My inference: OSCI draws only leakage, ±10 µA, so the real V_OL will sit far below the 4 mA figure. The datasheets do not state that number.)*
  - **Aging after the first year** is not specified in SiT1602 Rev 1.08 → long-term margin **UNVERIFIED**.
  - **Debug check:** route the clock to IRQ (IRQ_CFG IRQ_CLK_SELECT, push-pull) and measure it with an 8-digit counter at the IRQ test pad (SC p.14 item 8).
- **If you keep a crystal anyway:** footprint for a 25 MHz 3225 crystal, two load capacitors (value = 2 × (CL − C_stray) − C_pin, i.e. about 18 pF for CL = 12 pF per D_ethercat.md §5; SC p.14 suggests 27–33 pF for higher-CL crystals), plus a series-resistor footprint. **The side for that resistor is not specified by the DS**; Microchip's EVB-SPI has its 0 Ω footprint (R25) on the **OSCI** side. No 1 MΩ is needed (SC p.14 item 5).

---

## 6. Complete external component list (Rev A, two ports)

"Ref" gives the Microchip EVB-SPI designator that the value was taken from, where one exists.

| # | Function | Value / part | Qty | Ref / source | Notes |
|---|---|---|---|---|---|
| 1 | EtherCAT controller | **LAN9252I/ML** (64-QFN, −40…85 °C) | 1 | DS p.330 | LCSC C2758355: **3,049** live, $7.39 at qty 1 |
| 2 | RBIAS | **12.1 kΩ 1 %** 0603 | 1 | DS Table 3-5; SC p.14; EVB R1 | pin 57 → GND |
| 3 | REG_EN | tie to 3V3 | – | DS Table 3-13; SC p.25 | no part |
| 4 | TESTMODE | tie to GND | – | DS Table 3-13 | no part |
| 5 | FXLOSEN, FXSDENA, FXSDENB | tie to GND (or 10 kΩ pull-downs per SC p.11) | 0 (or 3 × 10 kΩ) | EVB-SPI sheet 2; SC p.11 | pins 8, 9, 10 |
| 6 | Ferrite beads | **Murata BLM18EG221SN1D** (220 Ω at 100 MHz, 2 A, 0.05 Ω, 0603) | **4** | SC pp.12–13; EVB FB1–FB4 | VDD33TXRX1, VDD33TXRX2, VDD33BIAS (each from 3V3); VDD12TX1+2 (from VDDCR) |
| 7 | VDDCR pin 6 bulk | **1.0 µF** X5R/X7R 0603, low ESR (DS: 0.1 Ω; SC: ≤ 2 Ω) | 1 | DS §4.1.1; SC p.13; EVB C13 | next to pin 6 |
| 8 | VDDCR pin 6 HF | **470 pF** 0603 | 1 | DS Table 3-15; SC p.13; EVB C14 | next to pin 6 |
| 9 | Per-pin decoupling | **0.01 µF** 0603 or smaller | **14** | SC pp.12–13 | VDD33 ×1, VDDIO ×5, VDDCR ×3, VDD12TX ×2, VDD33TXRX ×2, VDD33BIAS ×1 (EVBs use 0.1 µF instead) |
| 10 | Bulk on both sides of each bead | *(my values)* 1 µF on each pin-side node (×4) and 10 µF on the 3V3 feed (×1) | 4 + 1 | SC pp.12–13 ("bulk capacitance on each side"), p.25 (4.7–22 µF per plane) | The EVBs fit 1 µF footprints as DNP; the checklist asks for them |
| 11 | Oscillator | **SiTime SiT1602BI-71-33E-25.000000** | 1 | §5 | OUT → OSCI; OSCO open |
| 12 | Oscillator decoupling | **0.1 µF** | 1 | SiT1602 p.2 note 2 | |
| 13 | Oscillator OE pull-up | **10 kΩ** | 1 | SiT1602 p.2 note 1 | |
| 14 | OSCI series footprint | 0 Ω 0603 | 1 | *(my suggestion)* | |
| 15 | RST# network | **10 kΩ** pull-up + **0.1 µF** to GND | 1 + 1 | EVB-SPI R2, C22 | MCU drives RST# open-drain |
| 16 | IRQ pull-up | **10 kΩ** to VDDIO *(value my choice; SC p.15 only says "may require")* | 1 | DS §8.3.1 (open-drain default) | + test pad and GND pad (SC p.14) |
| 17 | E2PSIZE = 1 | **10 kΩ 1 %** to 3V3 | 1 | EVB-SPI R10 | pin 45 |
| 18 | RUN LED | green LED + **270 Ω** (3V3 → LED → R → pin 45) | 1 + 1 | EVB-SPI D1, R9 | active-low |
| 19 | CHIP_MODE0/1 = 0 | **10 kΩ 1 %** to GND (SC allows 1.0 kΩ) | 2 | EVB-SPI R11, R12 | pins 48, 46 |
| 20 | Link/activity LEDs (optional) | LED + **1 kΩ** (pin → R → LED → GND) | 2 + 2 | EVB-SPI R3, R14 | active-high |
| 21 | ERR LED (optional) | LED + **270 Ω** from an STM32 GPIO | 1 + 1 | EVB-SPI sheet 4 (R24, D2 "ERR") | the LAN9252 has no ERR pin |
| 22 | SII EEPROM | **24LC32AT-I/OT** | 1 | §4 | LCSC C616245: **1,491** live |
| 23 | EEPROM pull-ups | **4.7 kΩ** (SC: 10 kΩ; EVB: 2 kΩ) | 2 | §4 | SDA, SCL to 3V3 |
| 24 | EEPROM decoupling | **0.1 µF** | 1 | EVB-SPI C28 | |
| 25 | EEPROM WP | tie to GND | – | DS20001713P §2.4 | |
| 26 | Unused GPIO / pin 25 | **10 kΩ** to GND *(my suggestion)* | up to 17 | §1.8 | |
| 27 | SYNC0/SYNC1 pull-downs | **10 kΩ** *(my suggestion)* | 2 | §1.8 | |
| **Per port (× 2)** | | | | | |
| 28 | PHY pull-ups | **49.9 Ω 1 %** 0603 | 4 × 2 = **8** | SC p.2–3; EVB R4–R7, R15–R18 | to VDD33TXRXx |
| 29 | EMC caps | **10 pF** C0G 50 V 0603, **DNP** (SC: < 22 pF) | 4 × 2 = **8** | SC p.2–3; EVB C23–C26, C29–C32 | line to GND |
| 30 | RX centre-tap cap | **0.022 µF** 50 V 10 % 0603 | 1 × 2 = **2** | SC p.5–6; EVB C27, C33 | RX CT → GND |
| 31 | TX centre-tap link | 0 Ω 0603 (optional) | 1 × 2 = 2 | EVB R8, R21 | CT → VDD33TXRXx |
| 32 | Transformers | **Bourns SM453229-381N7Y** | 2 × 2 = **4** | §2.1 | LCSC C913239: **5,643** live |
| 33 | Common-mode chokes | **Bourns SRF2012A-801Y** | 2 × 2 = **4** | §2.2 | not on LCSC; Newark 57k, TME 16k |
| 34 | Cable-side CT terminations | **75 Ω** | 2 × 2 = **4** | SC p.5–6 | package and tolerance not specified |
| 35 | Bob-Smith capacitor | **1000 pF, 2 kV** | 1 × 2 = **2** | SC p.5–6 ("only one … shared by both TX & RX centre taps") | specific part not researched: **UNVERIFIED** |
| 36 | Connector | **JST SM04B-GHS-TB(LF)(SN)** + mating GHR-04V-S, contacts SSHL-002T-P0.2 | 1 × 2 = **2** | §3 | LCSC C189895: **44,885** live |
| **Board level** | | | | | |
| 37 | Chassis ↔ GND bridge | **SMD 1210** footprint (default 0 Ω; or capacitor, bead, or open) | 1 (EVB has one per port) | SC p.25 item 6; EVB R13, R23 (0 Ω 1210 5 %) | EMI tuning |
| 38 | Bulk per plane | 4.7–22 µF | per plane | SC p.25 item 7 | |

**Net summary per port.**
- PHY pins → 49.9 Ω to VDD33TXRXx, with 10 pF DNP to GND.
- PHY pins → SM453229 W1 (pins 1/2).
- W1 centre taps (pin 5): TX CT → VDD33TXRXx, and RX CT tied to it with 0.022 µF to GND.
- W2 (pins 6/7) → SRF2012A (1→2, 4→3) → GH pins 1/2 (TX) and 3/4 (RX).
- W2 centre taps (3+4) → 75 Ω each → one 1000 pF 2 kV → chassis.

---

## 7. Stock summary (2026-12-06)
| Part | LCSC (live JSON) | Other (findchips) | Digi-Key |
|---|---|---|---|
| LAN9252I/ML | C2758355: **3,049** | Mouser 216, Verical 2,390, microchipDIRECT 0 (D_ethercat.md, today) | UNVERIFIED |
| SM453229-381N7Y | C913239: **5,643** | Newark 31,050; New Advantage 84,000; Vyrian 17,153; Avnet 4,000 | UNVERIFIED |
| SRF2012A-801Y | not found | Newark 57,000 / 9,818; TME 16,000; Bristol 2,355 | UNVERIFIED |
| SM04B-GHS-TB(LF)(SN) | C189895: **44,885** | – | UNVERIFIED |
| 24LC32AT-I/OT | C616245: **1,491** | Mouser 52,301 (D_ethercat.md) | UNVERIFIED |
| SiT1602BI-71-33E-25.000000 | not found | **SiTime 141,151**; Unikey 15,000 | UNVERIFIED |
| SiT1602BI-21-33E-25.000000 | not found | SiTime 8,817; Unikey 15,000 | UNVERIFIED |

---

## 8. UNVERIFIED items (with reasons)
1. **Digi-Key stock for every part:** Cloudflare challenge page in both WebFetch and the browser.
2. **SRF2012A-801Y:** lifecycle status (no status field reachable) and LCSC listing (LCSC search API 403; none found by web search).
3. **SM453229-381N7Y:** which winding Bourns intends on the PHY side (no application circuit published). Lifecycle status (no field).
4. **LAN9252 SPI-with-GPIO mode:**
   - whether the MII-function pull-downs (pins 26, 27, 28, 30, 31, 33, 36) are active;
   - the electrical state of pin 25;
   - Microchip's rule for terminating unused GPIOs (none found in DS, SC, EVB-SPI or EVB-DIGIO).
5. **LED polarity mapping** for RUNLED and LINKACTLED0/1: taken from the EVB "Strap Details" table and EVB circuits. The DS text does not give the mapping.
6. **SiT1602:** long-term aging after year 1 (not in Rev 1.08). V_OL at the OSCI leakage current (only the 4 mA figure is specified). LCSC availability of the ±20 ppm industrial 25 MHz variant.
7. **Crystal route:** no in-stock 3225 crystal rated ≥ 300 µW was verified (Digi-Key and LCSC search blocked).
8. **Values the sources do not give:** the 1000 pF 2 kV capacitor (specific part), 75 Ω tolerance and package, IRQ pull-up value, and the bulk capacitor values next to the beads.
9. **EVB-SPI status:** its schematic is labelled "Pre-release" (Rev A0). Values copied from it are cross-checked against SC/DS wherever both exist.
10. **SPI mode numbering (0/3):** my inference from DS §10.2.

---

## 9. Local copies of sources
Working folder: `C:\Users\dcgur\AppData\Local\Temp\claude\s\368678173119\scratchpad\p2\eth\`

| File | Contents |
|---|---|
| `dl\lan9252_ds.pdf` | DS00001909C |
| `dl\sc471248.pdf` | SC471248 Rev B |
| `dl\evb_spi.pdf` | EVB-LAN9252-SPI Rev A0 |
| `dl\evb_digio.pdf` | EVB-LAN9252-DIGIO Rev B |
| `dl\an1920.pdf` | AN1920 |
| `dl\sm453229.pdf` | SM453229 REV. 02/22 |
| `dl\srf2012a_801y.pdf` | SRF2012A-801Y REV. 06/24 |
| `dl\srf2012a.pdf` | Older SRF2012-xxxYA series sheet (does **not** list -801Y; not used for specs) |
| `dl\jst_gh.pdf` | JST GH catalog |
| `dl\24lc32a.pdf` | DS20001713P |
| `dl\sit1602.pdf` | SiT1602 Rev 1.08 |
| `dl\ds009.pdf`, `dl\ds010.pdf`, `dl\ds012.pdf` | Pixhawk standards |

- Rendered pages are in `png\`; extraction and CSV scripts are in `scripts\`.
- The PDFs are untrusted downloads saved by WebFetch, copied from the session `tool-results` folder.
