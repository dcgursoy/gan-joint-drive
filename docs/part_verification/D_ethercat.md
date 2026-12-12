# D — EtherCAT interface parts: LAN9252, magnetics, connectors, EEPROM, crystal

Board: Rev A GaN joint drive, round, about 60 mm diameter. Host MCU is an STM32G474 on SPI; two LAN9252 ports run as a daisy chain.
Research date: **2026-12-06**. All lifecycle and stock figures were checked on that date.

**Method and limits**
- **Reading PDFs.** Every PDF was fetched by script, and the raw file was saved locally (paths in §7). The Read tool's PDF page mode failed on this machine (`pdftoppm is not installed`). Tables were therefore read with `pdftotext -layout` and `pdfplumber`, page by page, from the saved files.
- **Symbol fonts.** Some Microchip PDFs draw Ω, µ, ≤ and p with a Symbol font, and these glyphs drop out of plain text extraction. Where that mattered, I checked the raw glyph code (for example `\uf0a3` is "≤", `\uf057` is "Ω", `\uf06d` is "µ", and `\uf072` is a ρ glyph used for "p").
- **Microchip pages.** microchip.com product and app-note pages return HTTP 403 to scripted fetches. I read them in a browser. The ww1.microchip.com PDF downloads fetch normally.
- **Digi-Key and Mouser.** Both block automated access (Cloudflare or bot challenge, and Digi-Key search returned only category navigation). Stock therefore comes from **findchips.com**, which reproduces the Mouser, Newark, Verical, Arrow and microchipDIRECT rows, and from **LCSC/JLCPCB** listing pages.
- **LCSC.** The LCSC site could not be opened in a browser. LCSC and JLCPCB pages fetched by script show the listing (C-number, package, Basic/Extended) but **not live stock**. Wherever an LCSC stock number appears, its source is named.
- **Sections 2 and 3.** Magnetics (§2) and connector (§3) research ran as parallel forks under the same rules. I spot-checked their key numbers against the saved datasheets: Bourns SM453229 (350 µH @ 8 mA, 1500 VAC/60 s, 4.70 × 3.30 mm) and JST GH (1.0 A, 50 V, −40…+105 °C). Both matched.

---

## 0. Red flags and key decisions

1. **No ERR LED pin.** The LAN9252 has one RUN LED (RUNLED) and one link/activity LED per port (LINKACTLED[0:2]) (DS00001909C §12.10, p.208; §2.0, p.8). If you want an ERR LED, the STM32 must drive it from a GPIO. Whether ETG.1300 requires an ERR indicator is **UNVERIFIED**: the ETG indicator specification was not accessed.
2. **An I²C EEPROM is mandatory; there is no emulation.**
   - The EEPROM Emulation bit is read-only, defaults to 0, and the datasheet says "Must be written as 0" (DS00001909C §12.14.49, p.262).
   - The schematic checklist states "For EtherCAT operation, an EEPROM is required" (SC471248 Rev B, p.23).
   - SYNC, LATCH, DIGIO, GPO and the watchdog pins stay high-Z until the EEPROM has loaded (DS Tables 3-9 and 3-10, p.24–25).
3. **The PHY centre taps must be powered.**
   - The TX centre tap must go directly to VDD33TXRXx (3.3 V), or to a separate 2.5 V magnetics rail.
   - The drivers sink a typical **82.0 mA** (both PHYs together) through the magnetics.
   - You need centre-tapped 1:1 magnetics, and each TX/RX pin needs a 49.9 Ω 1 % pull-up (§1.9, §1.10).
4. **Crystal drive level.** The datasheet requires a crystal rated for at least **300 µW** (Table 18-12).
   - Most 3.2 × 2.5 mm crystals are rated 200 µW maximum (ECS-33B/33B2) or 100 µW (Abracon ABM8G).
   - Note 32 is the way around this: with a **500 Ω series resistor**, the requirement drops to 100 µW, provided C0 ≤ 5 pF, CL ≤ 12 pF and R1 ≤ 80 Ω.
   - **Design the crystal circuit for CL = 12 pF plus the 500 Ω series resistor.**
5. **EtherCAT frequency budget is ±25 ppm total** (Table 18-12, Notes 30 and 31).
   - Note 30 says tolerance plus stability should be "approximately ±15 ppm" combined, to leave room for aging.
   - No 3225 crystal I could find **in stock** meets that strictly over −40…+85 °C (§5).
6. **Using capacitor coupling instead of transformers between joints is possible but restrictive (AN2189).** You must:
   - force 100 Mb/s full duplex with auto-negotiation off;
   - disable HP Auto-MDIX (recommended);
   - disable MI link detection and enhanced link detection through the EEPROM;
   - have the host write PHY registers over the PDI on every boot.
   
   The app note also says:
   - Its worked example is a copper trace under 10 cm on the same PCB.
   - Long cable runs without transformers are "not encouraged".
   - AC-coupling capacitors are *required* between boards on different power domains.
   
   The link to the master must keep magnetics. Details in §3.2.
7. **The 105 °C grade carries conditions.** "V" parts are QFN-only and need the internal regulator disabled (an external 1.2 V supply) plus 2.5 V magnetics (DS p.1 footnote; §18.2, p.307; ordering information, p.330).
8. **SPI at 80 MHz needs delayed sampling.**
   - Output-valid time is t_v = 11.0 ns max at 30 pF and 9.0 ns at 10 pF, which is longer than a half-period at 80 MHz (6.25 ns).
   - Note 5 says the host may need to delay sampling or sample on the falling edge (Table 10-3, p.119).
   - The plain READ instruction (03h) is limited to **30 MHz**.
9. **One strap pin sets both EEPROM size and RUN LED polarity.**
   - E2PSIZE shares pin 45 with RUNLED.
   - A 32 Kbit EEPROM needs the strap high, which makes the RUN LED active-low. A 16 Kbit EEPROM needs it low, which makes the LED active-high (EVB-LAN9252-DIGIO schematic Rev B, sheet 6).
   - CHIP_MODE[1:0] = 00 (2-port) is strapped on the LINKACTLED0/1 pins, so both link LEDs become active-high.
10. **The Microchip support documents disagree with each other or are out of date:**
    - The checklist's TX_SHIFT table (SC471248 p.16) is the pre-revision-C mapping that DS00001909C corrected (revision history, p.328). It does not matter in 2-port mode.
    - VDDCR bulk capacitor: the datasheet says "1.0 µF 0.1 Ω ESR" (§4.1.1, p.31), while the checklist says "≥1.0 µF, ESR ≤ 2.0 Ω" (p.13). **Follow the datasheet.**
    - EEPROM pull-ups: the checklist gives 10 kΩ (p.23), Beckhoff recommends 4.7 kΩ (ESC Section I, p.I-97), and the Microchip EVB fits 2 kΩ.
11. **Stock of industrial (−40…+85 °C) QFN parts is thin.** microchipDIRECT shows 0 for LAN9252I/ML, with 80 pcs expected 5/9/2027. Mouser had 216 (via findchips). LCSC lists the part (C2758355, JLCPCB "Extended"). Microchip shows a projected EOL of 2041-04-10.
12. **Possible clone on LCSC.** LCSC's "ALT4532M-201-T001" (C2845101) appears on findchips as a Shenzhen CND-TEK item, not TDK (magnetics research, §2).
13. **Two PDF links did not open.** They offered a file download instead of displaying: a TDK catalog PDF and `bourns.com/docs/product-datasheets/sm453229-381n7y.pdf`. Neither was retried, and nothing was saved through them.

---

## 1. Microchip LAN9252

**Primary source:** *LAN9252 2/3-Port EtherCAT SubDevice Controller with Integrated Ethernet PHYs*, **DS00001909C**, revision C (revision history date "04-09-24"), © 2024, 332 PDF pages. Downloaded from the URL linked on the Microchip product page:
`https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/LAN9252-Data-Sheet-DS00001909.pdf`.
Revision history: Table 20-1, p.328 (C = 04-09-24, B = 04-06-23, A = 04-06-15).

**Supporting Microchip sources, all linked from the LAN9252 product page:**
- *Schematic Checklist for the LAN9252, 64-pin SQFN*, doc **SC471248 Rev B** (10-15-15).
- *Routing Checklist*, **RC614955 Rev A** (6-5-15).
- **AN2189** DS00002189A (06-14-16), *Transformerless Applications of Microchip's LAN9252 EtherCAT Controller*.
- **AN1920** DS00001920B (03-26-19), *LAN9252 EEPROM Configuration and Programming*.
- **AN 8.13** DS00003016A (03-22-19), *Suggested Magnetics*.
- EVB-LAN9252-DIGIO schematic Rev B (sheets dated 2014-10-21 and 2015-02-24).

### 1.1 Lifecycle
| Item | Value | Source |
|---|---|---|
| Status on the Microchip product page | **"Status: In Production"** | microchip.com/en-us/product/lan9252, checked 2026-12-06 (browser) |
| Projected EOL | **2041-04-10** (all LAN9252 variants) | microchipDIRECT rows shown on findchips.com, 2026-12-06 |

### 1.2 Ports
| Item | Value | Source |
|---|---|---|
| Internal PHYs | 2 ("dual integrated Ethernet PHYs which each contain a full-duplex 100BASE-TX transceiver") | DS §2.0, p.8 |
| Speed | 100 Mb/s only (100BASE-TX); 100BASE-FX through an external fibre transceiver | DS §2.0, p.8 |
| HP Auto-MDIX | Supported | DS §2.0, p.8 |
| Third port | Optional MII port (3-port up- or downstream mode). **In 3-port mode only SPI is usable** | DS §2.0, p.8; §14.0 note, p.296 |
| Port mapping | Port A → EtherCAT port 0 (or 2); Port B → port 1 | DS Tables 3-3 and 3-4 notes, p.18–19 |
| Chip mode strap | CHIP_MODE[1:0]: 00 = 2-port (port 0 = PHY A, port 1 = PHY B), 01 = reserved, 10 = 3-port downstream, 11 = 3-port upstream | DS Table 14-1, p.296; Table 7-1, p.51 |
| ESC resources | 3 FMMUs, 4 SyncManagers, 4 KB DPRAM, 64-bit distributed clocks | DS §2.0, p.8 |

### 1.3 Process data interface (PDI) options
| PDI | Details | Source |
|---|---|---|
| PDI select codes (register 0x0140, loaded from EEPROM) | 0x04 = DIG I/O, 0x80 = SPI, 0x88 to 0x8D = HBI (mux 1-phase 8/16-bit, mux 2-phase 8/16-bit, indexed 8/16-bit), others reserved | DS Table 14-2, p.296 |
| SPI/SQI | Single, dual and quad lanes in SPI mode, plus SQI (always 4 lanes). **f_SCK max 80 MHz**, except the **READ (03h) instruction, limited to 30 MHz**. FASTREAD (0Bh) runs at up to 80 MHz with 1 dummy byte | DS §10.1, p.102; Table 10-1, p.103; Table 10-3 Note 3, p.119 |
| SPI clocking | Input is sampled on the **rising** SCK edge and output is driven on the **falling** edge. "The SCK input clock can be either an active high pulse or an active low pulse". *My inference: this matches SPI mode 0 and mode 3. The datasheet does not use the mode numbers.* | DS §10.2, p.102 |
| SPI addressing | 8-bit instruction, then 2 address bytes. 14 address bits; bits 15:14 select auto-increment (01b) or auto-decrement (10b) | DS §10.2, p.102 |
| SPI timing | t_high/t_low ≥ 5.5 ns; t_su ≥ 3 ns; t_hd ≥ 4 ns; t_scss/t_scsh ≥ 5 ns; SCS# inactive ≥ 50 ns; **t_v ≤ 11.0 ns at 30 pF / 9.0 ns at 10 pF**; t_dis ≤ 20 ns. Note 5: the host may need to delay sampling | DS Table 10-3, p.119 |
| SPI pins (QFN) | SCS# 50, SCK 19, SI/SIO0 17, SO/SIO1 13, SIO2 12, SIO3 35. All have internal pull-ups | DS Fig 3-1, p.11; Table 3-8, p.24; SC471248, p.21 |
| SPI + GPIO mode | Up to 16 GPI/GPO alongside SPI. The GPOs have no watchdog protection | DS §2.0, p.10; Table 3-10, p.24 |
| HBI (parallel) | 8/16-bit, indexed or multiplexed (single- or dual-phase address) | DS §2.0, p.8 |
| Digital I/O mode | 16 DIGIO lines controlled by the master with no MCU, plus "six control signals" (SOF, EOF, WD_STATE, WD_TRIG, LATCH_IN, OE_EXT, OUTVALID across the modes) | DS §2.0, p.10; Table 3-10, p.24–25 |

### 1.4 Supply rails and current
| Item | Value | Source |
|---|---|---|
| VDD33, VDD33TXRX1/2, VDD33BIAS | 3.0–3.6 V operating. **VDD33 must have 3.3 V even if the regulators are disabled** | DS §18.2, p.307; Table 3-15, p.28 |
| VDDIO | **1.62–3.6 V** operating (marketed as "+1.8 V to +3.3 V"); 5 pins (14, 20, 32, 37, 47) | DS §18.2, p.307; Table 3-15, p.28; SC471248, p.12 |
| Core and PHY 1.2 V (VDDCR, VDD12TX1/2, OSCVDD12) | 1.14–1.26 V | DS §18.2, p.307 |
| Internal 1.2 V regulators | Two (core and crystal oscillator), enabled by **REG_EN tied to 3.3 V**. REG_EN has no internal termination | DS §4.1, p.31; SC471248, p.25 |
| VDDCR pin 6 decoupling | **1.0 µF with 0.1 Ω ESR, plus 470 pF** (datasheet). The checklist says ≥1.0 µF, ESR ≤ 2.0 Ω, plus 470 pF, and 0.01 µF on each of pins 6, 24 and 38 | DS §4.1.1, p.31; Fig 4-1, p.29; Table 3-15, p.28; SC471248, p.13 |
| VDD12TX1/VDD12TX2 | Must be tied together. Feed from VDDCR through a ferrite bead. "Do Not power other external circuits" from the 1.2 V rail | DS Table 3-5, p.20; SC471248, p.13 |
| Ethernet magnetics supply | **2.25–3.6 V** (3.3 V, or a separate 2.5 V rail) | DS §18.2, p.307; Fig 4-1, p.29 |
| Rail tolerance after power-up | VDDIO and the magnetics supply must stay within ±10 % | DS §18.2, p.307 |
| 5 V tolerance | "device signals are NOT 5 volt tolerant" | DS §18.1, p.307 |
| Power sequencing | All rails reach operating level within t_pon ≤ 50 ms; off within t_poff ≤ 500 ms | DS Table 18-9, p.316 |

**Typical current, both PHYs in 100BASE-TX, internal regulator enabled** (DS Table 18-5, p.310; "Typ." only):

| Mode | 3.3 V device current (A) | TX magnetics current (C) | Device power with 2.5 V magnetics | Device power with 3.3 V magnetics |
|---|---|---|---|---|
| D0, 100BASE-TX with traffic | 112.0 mA | 82.0 mA | 576 mW | 642 mW |
| D0, 100BASE-TX idle | 113.5 mA | 82.0 mA | 580 mW | 646 mW |
| Reset | 51.2 mA | 0 | 169 mW | 169 mW |

- The magnetics current is "independent of the supply rail voltage". The 82 mA figure assumes two copper PHYs (Note 15).
- The current figures exclude magnetics and LED power (Note 14). The power figures include the transmitter current through the transformer (Note 16).
- Regulator disabled, for reference (Table 18-4, p.309): D0 with traffic draws 58.7 mA from 3.3 V and 51.0 mA from 1.2 V, plus 82.0 mA magnetics, giving 461 mW (2.5 V magnetics) or 526 mW (3.3 V magnetics).
- **Maximum power dissipation** (Table 18-3, p.308): 568 mW (regulator off, 2.5 V magnetics), 640 mW (off, 3.3 V), 749 mW (on, 2.5 V), **821 mW (on, 3.3 V)**.
- **The datasheet gives no maximum supply current.** Max current is **UNVERIFIED** (not specified).
- *Derived by me, not datasheet values:*
  - The 3.3 V rail load with the regulator on and magnetics on 3.3 V is about 112 + 82 ≈ **194 mA typical**.
  - Dividing maximum power by voltage gives about 821 mW / 3.3 V ≈ 249 mA, as a rough upper bound only.

### 1.5 Crystal requirement (DS §18.7, Table 18-12, p.320–321)
| Parameter | Value |
|---|---|
| Frequency | 25.000 MHz, AT cut, fundamental, parallel resonant |
| 802.3 limits | Tolerance ±40 ppm; stability ±40 ppm; total budget ±50 ppm |
| **EtherCAT limits** | **Tolerance at 25 °C ±15 ppm max; stability over temperature ±15 ppm max; aging ±3–5 ppm typ; total budget ±25 ppm.** Note 30: the "combination of these two values must be approximately ±15 ppm (allowing for aging)" |
| C0 / CL | ≤ 7 pF / **≤ 18 pF** |
| **Drive level** | **300 µW minimum** (the crystal must tolerate it). Note 32: this drops to **100 µW with a 500 Ω series resistor if C0 ≤ 5 pF, CL ≤ 12 pF and R1 ≤ 80 Ω** |
| ESR (R1) | ≤ 100 Ω |
| OSCI/OSCO pin capacitance | 3 pF typ each, PCB excluded (Note 35) |
| External clock instead | A 25 MHz single-ended oscillator on OSCI, with OSCO left open (§18.7, p.320) |
| Accuracy context | RX FIFO size 000b is possible at 25 ppm accuracy; 111b suffices for 100 ppm (§12.14 Note 6, p.237) |
| Checklist notes | Load caps 27–33 pF (for a typical crystal); no external 1 MΩ needed; the crystal clock can be routed to the IRQ pin for frequency measurement (IRQ_CFG). Put a test pad on IRQ (pin 44) (SC471248, p.14) |

### 1.6 EEPROM interface
| Item | Value | Source |
|---|---|---|
| Bus | I²C controller on EESDA (pin 42) and EESCL (pin 43). Both need an external pull-up "at all times" | DS §13.0, p.295; Table 3-11, p.25 |
| SCL rate | 148.8 kHz (fast-mode timing with margin); t_r and t_f ≤ 300 ns | DS Table 13-1, p.295 |
| Addressing | **1-byte (1–16 Kbit) and 2-byte (32 Kbit–4 Mbit)** addressed EEPROMs | DS §13.0, p.295; §12.14.49 bit 7, p.262 |
| Size strap | **E2PSIZE (pin 45, shared with RUNLED).** Low selects 1 Kbit (128 × 8) to 16 Kbit (2K × 8); high selects 32 Kbit (4K × 8) to 4 Mbit (512K × 8). Internal pull-up; the checklist suggests 1.0 kΩ to pull it low | DS Table 7-1, p.51; Table 3-12, p.26; SC471248, p.23 |
| I²C device address | Not stated in DS00001909C. The Beckhoff ESC spec says the device address must be 0 (control byte 1010 + A[10:8] for ≤16 Kbit, or 1010 + A[18:16] for ≥32 Kbit) | Beckhoff ESC Datasheet Section I v2.5 (2025-07-28) §11.3.1, p.I-97; Table 49, p.I-98 |
| Address register bits used | [9:0] for ≤16 Kbit, [17:0] for 32 Kbit–4 Mbit (word addresses) | DS §12.14.50, p.263 |
| Emulation | **Not supported** ("Must be written as 0") | DS §12.14.49, p.262 |
| Minimum size | "absolute minimum SII EEPROM size is 2Kbit, complex devices with many categories should be equipped with 32 Kbit EEPROMs or larger" | Beckhoff ESC Section I v2.5, §11, p.I-86 |
| Pull-up value | DS: "external resistor" (no value). Checklist: 10 kΩ. Beckhoff: 4.7 kΩ recommended. EVB: 2 kΩ | DS p.25; SC471248, p.23; Beckhoff p.I-97; EVB-DIGIO schematic sheet 6 |
| Power-down caution | Do not power down or reset the slave within 10 s of an EEPROM write | Beckhoff Section I, p.I-86 |

### 1.7 SYNC, LATCH, IRQ and LED pins (64-QFN)
| Pin | Function | Notes | Source |
|---|---|---|---|
| 34 | SYNC0/LATCH0 | Direction per bit (register 0x0151, from EEPROM). Output push-pull, open-drain or open-source with selectable polarity. High-Z until the EEPROM loads. SYNC jitter ≤ 15 ns; LATCH events ≥ 15 ns apart | DS §12.2, Table 12-1, p.197; Table 3-9, p.24 |
| 18 | SYNC1/LATCH1 | As above | same |
| 44 | IRQ | VO8/VOD8. Polarity, source and buffer type set in IRQ_CFG. Needs an external pull-up if open-drain | DS Table 3-13, p.27; SC471248, p.15 |
| 45 | RUNLED / E2PSIZE strap | Run LED controlled by the AL Status Register; open-drain or open-source | DS Table 3-12, p.26; §12.10, p.208 |
| 48 | LINKACTLED0 / TDO / CHIP_MODE0 | Link/activity for port 0 (off = no link, on = link, blinking = activity) | DS Table 3-12, p.27 |
| 46 | LINKACTLED1 / TDI / CHIP_MODE1 | Port 1 | DS Table 3-12, p.26 |
| 29 | LINKACTLED2 / MII_LINKPOL (also A2/ALEHI/DIGIO10) | Port 2 (3-port mode only) | DS Table 3-12, p.26 |
| — | **ERR LED** | **None on the chip** | DS §12.10, p.208 |

- **LED polarity** follows the strap value latched at reset (DS §12.10, p.208).
- The Microchip EVB table gives the mapping: **strap 0 → LED active-high; strap 1 → LED active-low** (EVB-LAN9252-DIGIO schematic Rev B, sheet 6 "Strap Details"). The checklist shows the same for LINKACTLED2/MII_LINKPOL, with 332 Ω LED resistors (SC471248, p.17).
- The checklist states the mapping only for pin 29. That RUNLED and LINKACTLED0/1 follow the same rule comes from the EVB table.

Other pins:
- TESTMODE (pin 41) must be tied to VSS.
- RST# (pin 11) has an internal POR and may be left open. It is also an output during POR and EtherCAT reset (DS Table 3-13, p.27).
- RBIAS (pin 57): 12.1 kΩ 1 % to ground (DS Table 3-5, p.20).

### 1.8 Packages, thermal and temperature
| Package | Body | Exposed pad | Pitch | θJA (2S2P, still air) | Source |
|---|---|---|---|---|---|
| **64-QFN "ML"** (drawing: 64-lead VQFN, R4X) | **9.00 × 9.00 mm**, 0.80/0.90/1.00 mm thick | **6.00 × 6.00 mm** (5.90–6.10). Land pattern centre pad 6.10 mm max; thermal vias 0.33 mm diameter at 1.20 mm pitch; "connect to ground with a via field" | 0.50 mm | **23.6 °C/W**; θJC (top) 1.8 °C/W | DS Fig 19-1 to 19-3 (C04-17444 Rev A; C04-19444 A), p.322–324; Table 18-1, p.308; Fig 3-1, p.11 |
| 64-TQFP-EP "PT" (VKX) | 10 × 10 mm body, 12 × 12 mm over leads, 1.00 mm body thickness (1.20 mm max overall) | 5.70 × 5.70 mm | 0.50 mm | 29.0 °C/W | DS Fig 19-4 to 19-6, p.325–327; Table 18-2, p.308 |

- **Temperature grades:** commercial 0…+70 °C; industrial (I) −40…+85 °C; extended (V) −40…+105 °C. The V grade is QFN-only, needs an external regulator and 2.5 V magnetics (DS §18.2 Note 4, p.307; p.330).
- **Maximum operating junction temperature:** 125 °C (DS §18.2, p.307).
- *My estimate: at 85 °C ambient and 0.821 W, T_J ≈ 85 + 0.821 × 23.6 ≈ 104 °C. Board-dependent; θJA is the JEDEC 2S2P figure.*

### 1.9 PHY termination (reference schematic and checklist)
Sources: SC471248 Rev B, p.2–7 and Fig 1–2; DS Table 3-5, p.20.

- **Pull-ups.** Each of TXPx, TXNx, RXPx and RXNx gets a **49.9 Ω 1 % pull-up to VDD33TXRXx**. That is 8 resistors for 2 ports (p.2–3).
- **EMC footprints.** Add **DNP footprints for capacitors under 22 pF** from each TX/RX line to digital ground (p.2–3).
- **Magnetics, chip side.** The TX centre tap goes **directly to VDD33TXRXx**. The RX centre tap is tied to the TX centre tap, with **0.022 µF to ground** (p.5, Fig 2 p.4).
- **Magnetics, cable side.** Each centre tap goes through **75 Ω**, and both share **one 1000 pF / 2 kV capacitor to chassis**. RJ45 unused pairs: 75 Ω equivalent to the same kind of 1000 pF / 2 kV capacitor (p.5, p.7).
- **Supply filtering.** VDD33TXRX1, VDD33TXRX2 and VDD33BIAS are each fed through their own ferrite bead, with bulk capacitance on both sides and 0.01 µF (0603 or smaller) at each pin (p.12).
- **Routing.**
  - 100 Ω differential pairs.
  - Route the chip-to-magnetics pairs on the component side over a solid ground plane.
  - Clear all planes, including chassis, under the magnetics-to-connector pairs. The usual boundary is halfway through the magnetics.
  - Use 4 or more layers (RC614955 Rev A, p.2–3, p.9).
- **Grounding.** One digital ground; the exposed pad goes to a solid plane (SC471248, p.13). Bridge chassis to digital ground with an SMD_1210 footprint (open, 0 Ω, capacitor or bead) for EMI tuning (p.25).
- **Beckhoff alternative** (ESC Section I v2.5 §5.10.2, Fig 16, p.I-36): unused connector pins through 75 Ω to a virtual ground. Virtual ground and shield each go to PE through 10 nF/500 V in parallel with 1 MΩ, with >1 mm and >2 mm clearance gaps.

### 1.10 Magnetics requirements and centre-tap biasing
| Requirement | Value | Source |
|---|---|---|
| Turns ratio | **1:1** ("across a 1:1 ratio isolation transformer"; RX "via a 1:1 ratio transformer") | DS §11.2.2.5, p.123; §11.2.3.1, p.124 |
| Topology | **Auto-MDIX-style (symmetric TX/RX) magnetics required** when HP Auto-MDIX is used | DS §11.2.15, p.142; SC471248, p.5 |
| **Centre taps** | **Yes, they must be tied to a supply.** The TX centre tap goes to VDD33TXRXx (3.3 V) "directly". The magnetics supply may instead be a separate 2.25–3.6 V rail (2.5 V typical). The TX driver sinks the 82 mA (both ports) through the windings. Consequence: **centre-tapped (1CT:1CT) magnetics with an accessible chip-side centre tap are required**, plus the 49.9 Ω pull-ups | SC471248, p.4–5; DS Fig 4-1, p.29; §18.2, p.307; Tables 18-4/18-5; AN2189, p.8 ("The transmitter output is designed to sink current into a transformer") |
| OCL | **UNVERIFIED.** Neither DS00001909C nor AN 8.13 (DS00003016A) states an OCL minimum. The common vendor rating of 350 µH min at 8 mA DC bias (Würth 749013011A, Bourns SM453229) matches the IEEE 802.3 TP-PMD figure as I recall it, but the IEEE standard was not accessed | — |
| Qualified parts | **AN 8.13 has no LAN9252 table.** For Microchip's industrial 10/100 parts (LAN8710i, LAN9303i and others), **Pulse HX1188** (16-pin SOIC, 4 cores, −40…+85 °C, HP Auto-MDIX) is listed as *Qualified*. The LAN9252 DIGIO EVB uses a Pulse J0011D01BNL MagJack | AN 8.13 DS00003016A, p.1–2; EVB-DIGIO schematic sheet 4 |
| Line-side output check | V_PPH 950–1050 mVpk, measured on the line side of the transformer into 100 Ω | DS Table 18-8, p.314 |

### 1.11 ESD and EMC guidance
- **Device ratings.** HBM: **JEDEC Class 3A**. Latch-up: **>150 mA per EIA/JESD78 Class II** (DS p.1 features; §18.1, p.307).
- **No system-level guidance.** Microchip gives no IEC 61000-4-2 rating and no TVS recommendation in DS00001909C, SC471248, RC614955 or AN2189.
  - The only related provisions are the checklist's DNP line capacitors (<22 pF), the 2 kV Bob-Smith capacitor, the chassis/digital bridge, and the plane clear-outs (§1.9).
  - **Any IEC ESD/surge protection on the line side is UNVERIFIED and is the designer's choice.**
  - AN2157 (*Transient Protection in PoE*) is linked on the product page but was not read.
- **Beckhoff.** ESC Section I v2.5's change log says the PHY requirements now include "ESD tolerance … recommendations" (p.4). Those details are in the Beckhoff *PHY Selection Guide*, whose v3.1 URL returned 404 → **UNVERIFIED**.

### 1.12 Part numbers, status and stock (2026-12-06)
Ordering code per DS p.330: `LAN9252[T][temp]/[pkg]`. T = tape and reel; temperature blank = 0…70 °C, I = −40…85 °C, V = −40…105 °C (QFN only); ML = 64-QFN, PT = 64-TQFP-EP. **Note: it is "LAN9252V/ML", not "LAN9252-V/…".**

| Part | Temp | Pkg / pack | Microchip page (5K price, availability text) | microchipDIRECT stock | Mouser stock (via findchips) | Other | LCSC / JLCPCB |
|---|---|---|---|---|---|---|---|
| LAN9252/ML | 0…70 | QFN, tray | $6.37, "In Stock Now" | 8,290 (+520 expected 12/4/2026) | 4,760 | Newark 798; Verical 635 | C1521569, JLCPCB **Extended** (stock not shown) |
| LAN9252T/ML | 0…70 | QFN, T/R | $6.42, "Available To Order Now" | 0 | 0 (MOQ 3,000) | — | not checked |
| **LAN9252I/ML** | −40…85 | QFN, tray | $7.00, "Order Incoming Factory Stock Now" | **0 (+80 expected 5/9/2027)** | **216** | Verical 2,390; Quest 9; Bristol 12 | **C2758355**, JLCPCB **Extended**, assembly supported. A search snippet showed 4,933, but **live LCSC stock is UNVERIFIED** |
| LAN9252TI/ML | −40…85 | QFN, T/R | $7.08, "Available To Order Now" | 0 | 0 | — | not checked |
| LAN9252V/ML | −40…105 | QFN, tray | $7.95, "Available To Order Now" | 0 | 13 | Verical 265; Bristol 200 | C633499 (stock not shown) |
| LAN9252TV/ML | −40…105 | QFN, T/R | $8.02 | 0 | 0 | — | — |
| LAN9252/PT | 0…70 | TQFP, tray | $7.00, "In Stock Now" | 25,440 | 492 | Newark 184 | C80935 (search snippet said out of stock; UNVERIFIED) |
| LAN9252I/PT | −40…85 | TQFP, tray | $7.71, "Order Incoming Factory Stock Now" | 0 (+117 expected 4/8/2027) | 0 | Newark 69; Verical 160 | JLCPCB C80933 |

- Microchip page status for the whole family: **In Production**.
- **Digi-Key:** blocked (Cloudflare) and not present on findchips → **UNVERIFIED**.

---

## 2. Magnetics (smallest real 10/100BASE-TX options for 2 ports)

This section comes from a separate research pass on the magnetics. I spot-checked the Bourns SM453229 values against its PDF. Digi-Key and Mouser blocked access, and TDK, Coilcraft and Abracon PDFs could not be fetched, so those values come from the manufacturers' official product pages read in the browser.

### 2.1 Comparison
| Part | L × W × H (mm) | Channels per part | Turns | OCL min (conditions) | Isolation | CMC inside | Temp (°C) | Source |
|---|---|---|---|---|---|---|---|---|
| **TDK ALT3232M-151-T001** | 3.20 × 3.20 × 2.90 max | 1 | 1CT:1CT | **150 µH** @100 kHz, 8 mA | "Compliant with IEEE 802.3"; impulse 2400 V 1.2/50 µs. **Vrms hipot not stated (UNVERIFIED)** | No | −40…85 | TDK product page (Production); PDF not obtained (403) |
| TDK ALT4532M-201-T001 | 4.50 × 3.20 × 2.90 max | 1 | 1CT:1CT | 200 µH @100 kHz, 8 mA | As above; insertion loss 1.5 dB max; Cww 35 pF | No | −40…85 | TDK product page (Production) |
| TDK ALT4532M-171-T001 | 4.50 × 3.20 × 2.20 max | 1 | 1CT:1CT | 170 µH @100 kHz, 8 mA | As above | No | −40…85 | TDK product page |
| **Bourns SM453229-381N7Y** | **4.70 × 3.30 × 2.90 max** | 1 | 1:1 ±3 %. Windings 1–**5 (CT)**–2 and 6–4 / 3–7; **joining pins 3 and 4 forms the second centre tap**. I decoded this from the vector schematic on p.1 (pin labels and coil geometry), because the page could not be viewed as an image | **350 µH** @100 kHz, 0.1 V, **8 mA** (380 µH at 0 mA) | **1500 VAC, 60 s**; pulse 2400 V 1.2/50 µs | **No.** Bourns: "Pair with common mode choke SRF2012A-801Y" | −40…85 | Datasheet REV. 02/22, p.1 "Electrical Specifications" (verified) |
| Coilcraft 1812TRX-S254RC | 4.7 × 3.31 × 3.1 | 1 | 1:1 | 250 µH @100 kHz, 0 A DC | 1500 Vrms, 1 min | Not stated | −40…125, AEC-Q200 | Coilcraft 1812TRX series page |
| Würth 749013011A | 9.52 × 12.2 (over leads) × 5.4 | 2 (one port, 16-pin) | 1:1 ±3 % | 350 µH @100 kHz/100 mV, 8 mA | 1500 Vrms min, 1 min | No | −40…105 | Datasheet rev 006.000 (2024-04-11), p.1–2 |
| Würth 7490100111A | 9.4 × 12.7 × 5.65 | 2 | 1:1 | 350 µH, 8 mA | 1500 Vrms | No | −40…105 | Datasheet rev 007.000 (2024-04-12), p.1–2 |
| Bourns SM41126EL | 12.7 × 8.67 × 4.0 | 2 (one port) | 1CT:1CT | 350 µH @100 kHz, 8 mA | 1500 Vac, 60 s | **Yes** | −40…85 | Datasheet "04/20", p.1 |
| Abracon ALANL100X1-EF10DT | 12.7 × 9.52 × 2.15 (parametric page; the datasheet title says 12.7 × 7.1 × 2.1) | 2 (one port) | 1CT:1CT | 350 µH @100 kHz, 0.2 V, 8 mA | 1500 Vrms | **Yes** | −40…85 | Datasheet "REVISED 03-02-22", p.1–2 |
| Pulse HX1188FNL | **UNVERIFIED** (Pulse datasheet not reachable). Note: AN 8.13 lists "HX1188" as a 16-pin SOIC, 4-core, HP Auto-MDIX, −40…85 °C *Qualified* part for other Microchip PHYs | 2 | — | — | — | — | −40…85 (AN 8.13) | AN 8.13 DS00003016A, p.2 |
| Halo TG110-E050N5LF | **UNVERIFIED** (dimensions drawn as graphics only) | 2 | 1CT:1CT | UNVERIFIED | 1500 Vrms | Yes (graphic) | −40…85 | Halo "Ultra" sheet, rev 07/2024, p.2 |
| Bel S558-5999-T7-F | UNVERIFIED (image-only drawing) | 2 | — | — | — | "CM Filter: 2 Wire" | −40…85 | Bel product page (Active) |
| Murata; Coilcraft ETH1 | **UNVERIFIED.** No current Murata 10/100 transformer found. ETH1 is not on Coilcraft's current Ethernet transformer page | | | | | | | |

Notes on suitability:
- **Centre taps.** Every part above is centre-tapped on the chip side, so the LAN9252 rule (TX centre tap to VDD33TXRXx; RX centre tap tied to it plus 0.022 µF) can be followed.
- **Centre-tap current.** Würth and Coilcraft state 350 mA per centre tap. For the others it is UNVERIFIED. The LAN9252 needs 82 mA total across both PHYs.
- **Auto-MDIX symmetry.** Discrete single-channel chip transformers are inherently symmetric (one identical part on TX and one on RX).

### 2.2 Lifecycle and stock (2026-12-06; Digi-Key and Mouser pages blocked, sources named)
| Part | Manufacturer status | Stock (source) | LCSC |
|---|---|---|---|
| ALT3232M-151-T001 | Production (TDK) | Newark 4,935; Win Source 15,744; Chip Stock 31,138 (findchips) | **C5159359**, JLCPCB "Extended" (stock not readable) |
| ALT4532M-201-T001 | Production (TDK) | Newark 0; Chip Stock 27,500 (findchips) | C2845101, but **findchips shows the LCSC item as a CND-TEK part: possible clone** |
| SM453229-381N7Y | Listed (no status field) | Newark 31,050; Vyrian 17,153 (findchips) | **C913239** |
| 1812TRX-S254RC | Listed | Coilcraft store 82 | not found |
| 749013011A | Active (Würth catalog) | none on findchips | not found |
| SM41126EL | Listed | Newark 353; Vyrian 17,262 (findchips) | not found |
| ALANL100X1-EF10DT | Active | Abracon store 0 (backorder, MOQ 2,000) | variant -DE62DT = C7213215 |
| HX1188FNL | **UNVERIFIED** (only a non-manufacturer source says NRND) | Avnet 8,966; Win Source 7,571 (findchips) | HX1188FNLT = C355095 |

### 2.3 Recommendation (best 2)
1. **Bourns SM453229-381N7Y × 4** (TX + RX per port), plus 4 common-mode chokes (Bourns names SRF2012A-801Y; its specs were not checked here).
   - It is the smallest part with a fully documented datasheet: 350 µH @ 8 mA, 1500 VAC / 60 s, 2400 V impulse.
   - It is 4.7 × 3.3 × 2.9 mm, Newark has 31k, and LCSC lists it.
   - The transformer bodies total about 62 mm², against roughly 220–240 mm² for two 16-pin modules (research estimate).
2. **TDK ALT3232M-151-T001 × 4.** It is the smallest real part (3.2 × 3.2 × 2.9 mm), in Production, with a JLCPCB listing.
   - **Caveats:** OCL is only 150 µH (against the 350 µH of every module), and TDK's page gives no Vrms hipot figure.
   - Whether the LAN9252's baseline-wander correction tolerates 150 µH is **UNVERIFIED**. Bench-test it, or ask Microchip.
- **If you prefer one part per port with built-in chokes:** Abracon ALANL100X1 (2.15 mm tall, no distributor stock) or Bourns SM41126EL. Either costs roughly 4× the area.

---

## 3. Joint-to-joint link: connectors and capacitor coupling

### 3.1 Locking wire-to-board connectors (separate research pass; JST GH values verified against the PDF)
| Series / part | Pitch | Locking | Current / voltage | Wire | Temp | Mating cycles | Source |
|---|---|---|---|---|---|---|---|
| **JST GH**: SM04B-GHS-TB (side entry), BM04B-GHS-TBT (top entry) | 1.25 mm | "Secure lock mechanism… Large outer latch for positive lock" | **1.0 A AC/DC (AWG 26); 50 V AC/DC**; withstanding 500 V AC for 1 min | AWG 30–26; insulation OD 0.76–1.0 mm | −40…+105 °C | UNVERIFIED | JST eGH.pdf, p.1 "Specifications" (no doc number, revision or date printed) |
| **Molex Pico-Lock 1.0** (503763-0491) | 1.00 mm | Positive lock | 1.5 A; 150 V | AWG 28–30 | −40…+105 °C | 30 | Molex part pages 5037630491, 5037650098 |
| Molex Pico-Lock 1.5 (504050-0491) | 1.50 mm | Positive lock | 3.0 A; 150 V | AWG 24–28 | −40…+105 °C | 30 | Molex part pages 5040500491, 5040520098 |
| Hirose DF13 (DF13A-4P-1.25H(21) right angle, DF13C-4P-1.25V(51) vertical) | 1.25 mm | Tactile click (detent), **no release latch** | 1 A; 150 V | 26–30 or 30–32 AWG | −35…+85 °C | 30 (tin) / 50 (gold) | DF13 catalog (current as of 01/2025), p.2, p.12 |
| Hirose DF19 | 1.0 mm | UNVERIFIED | 1 A (28 AWG); 100 V | 28–32 AWG | −35…+85 °C | 30 | DF19 catalog (7/2025), p.3–4. Smallest is 8 positions, right angle only |
| Hirose DF52 (DF52-4S-0.8H(21)) | 0.8 mm | UNVERIFIED | 2 A (28 AWG); 100 V | 28–32 AWG | −40…+85 °C | 20 | DF52 catalog (4/2025), p.4–5 |
| **Harwin Gecko Latch** (G125-MS10605L3R vertical SMT; G125-MH10605L3R right angle, through-hole) | 1.25 mm | Latch (≥20 N added retention); screw-lock version also exists | 2.8 A (one contact) / 2.0 A (all contacts); 450 V DC or AC peak | 26–32 AWG | −65…+150 °C | 1,000 contacts, 100 latches | Harwin C125XX Issue 15 (dated 12/03/2026), p.2–4. Vibration 10–2,000 Hz at 20 G; shock 100 G |

**Footprint and height (4-pin, or the smallest available)**
| Part | Orientation | Size | Height |
|---|---|---|---|
| JST SM04B-GHS-TB | Side entry, SMT | Width B = 8.25 mm (p.3 table). Land-pattern depth about 5.4 mm, read from rotated drawing text (provisional) | UNVERIFIED |
| JST BM04B-GHS-TBT | Top entry, SMT | B = 8.25 mm; depth about 5.6 mm (provisional) | UNVERIFIED |
| Molex 503763-0491 / 504050-0491 | Right angle, SMT | **UNVERIFIED** (drawings could not be fetched). **No vertical Pico-Lock header** exists for these housings | Mated 1.50 / 2.00 mm |
| Hirose DF13A-4P-1.25H(21) / DF13C-4P-1.25V(51) | Right angle / vertical | Catalog letters B = 6.65, C = 9.65, D = 8.15 mm; which one is overall width is UNVERIFIED | 3.6 / 5.8 mm |
| Hirose DF52-4S-0.8H(21) | Right angle, SMT only | A = 5.4 mm; depth 4.1 mm | 1.75 mm |
| Harwin G125-MS10605L3R | Vertical, SMT, 3+3 pins (no 4-pin part) | 7.70 × 5.80 mm | 6.88 mm |
| Harwin G125-MH10605L3R | Right angle, through-hole pins | 7.70 × 8.00 mm | 5.50 mm |

**Status and stock (2026-12-06)**
| Part | Manufacturer status | Stock (source) | LCSC |
|---|---|---|---|
| SM04B-GHS-TB(LF)(SN) | Listed on JST page; no NRND note | 44,975 (LCSC) | **C189895**, "SMT Extended" |
| BM04B-GHS-TBT(LF)(SN) | Listed; no note | 46,590 (LCSC) | **C161692** |
| 503763-0491 | **Active** (Molex) | Mouser 36,384; Digi-Key 34,501 (Molex page widget) | C565323 (6,644) |
| 504050-0491 | **Active** | Mouser 120,888; Digi-Key 29,373 (Molex widget) | C177235 (15,385) |
| DF13A-4P-1.25H(21) | No EOL flag (Hirose) | 3,525 (LCSC) | C2833086 |
| DF52-4S-0.8H(21) | No EOL flag | 10,960 (LCSC) | C720032 |
| G125-MS10605L3R | "In Stock" (Harwin page) | 0 (LCSC, $12.04 at qty 1) | C17259153 |

- **Signal-integrity data:** none published for GH, Pico-Lock, DF13, DF52 or Gecko. Only DF19 is marketed for LVDS differential pairs.
- **Twisted-pair cable assemblies:** **UNVERIFIED** for every vendor. Off-the-shelf assemblies exist (Molex 15131/15132, Harwin Gecko, Hirose DF13), but none is stated to be twisted-pair.

**Connector recommendation**
1. **JST GH, 4- or 5-position** (SM04B-GHS-TB side entry, or BM04B-GHS-TBT top entry).
   - Positive latch, −40…+105 °C, the same 8.25 mm width in both orientations.
   - Large LCSC/JLCPCB stock.
   - Use a 5th position for a drain or shield wire if the cable has one. *Using the extra pin for drain is my suggestion.*
2. **Harwin Gecko Latch** if vibration rating matters most. It is the only series with published 20 G vibration and 100 G shock ratings, but it is larger (7.7 × 5.8 mm, 6.9 mm tall), has no SMT right-angle part, and has no LCSC stock.

**Not recommended:**
- DF13: no release latch, rated only to 85 °C.
- DF52: lock type unverified, 20 mating cycles.
- Pico-Lock: no vertical header.

### 3.2 Capacitor-coupled (transformerless) EtherCAT between joints: what the sources say

**Microchip AN2189**, DS00002189A (initial release 06-14-16), *Transformerless Applications of Microchip's LAN9252 EtherCAT Controller*:
- **Scope** (p.1). Intended for "short distance PCB connections" or harsh environments, "when two known fixed Ethernet devices need to communicate over a known distance". It covers connecting **two Microchip devices**.
- **Isolation and configuration** (p.2–4).
  - Non-polarised capacitors replace the transformer's isolation.
  - **Auto-negotiation must be disabled**, and both ends are set to a fixed speed and duplex.
  - **HP Auto-MDIX disabling is recommended.**
  - Trace impedance targets are 100 Ω differential (long runs) or 50 Ω (short runs).
- **Procedure** (p.5–6, Fig 3–4).
  - The PDI writes 2100h to the PHY Basic Control register (100 Mb/s full duplex, auto-negotiation off) through the MII management registers at 0x0510–0x0517.
  - **"MI Link Detection" and "Enhanced Link Detection" are disabled in EEPROM on both devices.**
  - The worked example is LAN9252 OUT (PHY1) to LAN9252 IN (PHY0) over "**Copper Trace <10cm**" on the **same PCB**. The master-facing ports keep transformers.
- **Physical connection** (p.8–9, Fig 6–7).
  - "The transmitter output is designed to sink current into a transformer. When the transformer is not used, load resistors must be connected at each device".
  - Example: 4 × 50 Ω to 3.3 V at **each** end, with 0.01–0.1 µF series coupling capacitors per line and 0.1 µF decoupling at each bias point.
  - "AC coupling capacitors are **required** for any board to board communications using different power domains."
  - 50 Ω termination with no AC coupling is allowed only within one PCB and one power domain.
  - "Cable connections over very long distances without transformers are **not encouraged** due to the risk for potential high voltage build-up and noise effects."
  - Choose capacitors with "a minimum DC isolation rating which suits the individual application".

**Beckhoff** *EtherCAT Slave Controller Hardware Data Sheet Section I – Technology*, **v2.5, 2025-07-28**:
- It describes **no** capacitive-coupled PHY link.
- Ethernet ports use RJ45 or M12 D-code, and "PHYs have to support MDI/MDI-X auto-crossover" (§5.10.1, p.I-35).
- Its low-cost alternative, EBUS/LVDS, "is intended to be used as a backplane bus, it is **not qualified for wire connections**" (§6, p.I-40). EBUS is not available on the LAN9252 anyway.
- MII back-to-back connection (§5.9) applies only to 3-port mode.

**ETG:** no public ETG document on transformerless links was found. ETG specifications require ETG membership, so this is **UNVERIFIED**.

*My assessment (not from a source).* For cable runs between joints of a GaN motor drive (separate boards, possibly different ground potentials, high dv/dt common-mode noise), AN2189 makes capacitor coupling *possible* but at the edge of its stated scope. The costs are:
- auto-negotiation and auto-crossover are lost, so cables must be wired straight;
- link detection is weakened;
- the link needs firmware before it comes up;
- the common-mode rejection that transformers provide is lost.

Keep magnetics on Rev A, or at least add footprints for both options.

---

## 4. I²C EEPROM

The LAN9252 constraints are in §1.6. Microchip's own EVB fits a 24FC04 (≤16 Kbit range) or a 24FC512 (≥32 Kbit) (EVB-DIGIO schematic sheet 6).

| Part | Density / org | Addressing vs LAN9252 | Package | Supply / speed | Temp | Status | Stock (2026-12-06) | Source |
|---|---|---|---|---|---|---|---|---|
| **24LC32AT-I/OT** (recommended) | 32 Kbit, 4K × 8, 32-byte page | 2-byte address → **E2PSIZE high** (default internal pull-up). SOT-23 "address pins are not available… Chip Select bits should be set to '0'", which matches the ESC's A[18:16] = 0 | **SOT-23-5 (OT)**: 2.90 × 2.80 mm over leads (1.60 mm body), 0.95 mm pitch, ≤1.45 mm tall. Pins: 1 SCL, 2 VSS, 3 SDA, 4 VCC, 5 WP | 2.5–5.5 V, 400 kHz | I: −40…+85 (E to +125) | **In Production** (microchip.com); projected EOL 2036-03-05 (microchipDIRECT) | Mouser 52,301; microchipDIRECT 1,362 (+63,000 expected 1/9/2027) (both via findchips); LCSC **C616245** (search snippet showed 843; live stock UNVERIFIED) | **DS20001713P** (Rev P, 11/2023): p.1 device table and packages; Table 2-1, p.5; §5.0, p.7; OT drawing, p.30–31; revision history, p.38 |
| 24LC16BT-I/OT (alternative) | 16 Kbit, 8 blocks × 256 × 8 | 1-byte address, block bits in the control byte → **E2PSIZE low** (1 kΩ to GND per checklist). This makes the RUN LED active-high. A0–A2 are not connected inside the part | SOT-23-5 | 2.5–5.5 V, 400 kHz | I / E | **In Production**; projected EOL 2036-05-16 | Mouser 4,785; microchipDIRECT 57,579 (findchips); LCSC **C2061286** (snippet showed 742) | **DS20001703R** (Rev R, 10/2025): p.1; §5.0, p.9; revision history, p.44 |

**Choice.** Beckhoff says complex devices "should be equipped with 32 Kbit EEPROMs or larger" (Section I, p.I-86). A CoE servo with many ESI categories qualifies, so take the **24LC32AT-I/OT**.

**Wiring.**
- WP to VSS, so the master can write the EEPROM.
- EESDA/EESCL pull-ups: 4.7 kΩ (Beckhoff p.I-97). The Microchip checklist says 10 kΩ. Either meets t_r ≤ 300 ns at this small bus capacitance. *This is my judgement; the bus capacitance was not computed from a layout.*
- E2PSIZE high makes the RUN LED active-low: drive the LED from 3.3 V through a resistor into pin 45 (EVB table).

---

## 5. 25 MHz crystal

**Requirement** (DS Table 18-12, §1.5):
- 25.000 MHz fundamental.
- EtherCAT: tolerance and stability **±15 ppm each (max)**, total **±25 ppm**; Note 30 says tolerance plus stability should be "approximately ±15 ppm" combined.
- CL ≤ 18 pF, C0 ≤ 7 pF, ESR ≤ 100 Ω.
- **Drive level ≥ 300 µW**, or the Note 32 alternative: **500 Ω series resistor with C0 ≤ 5 pF, CL ≤ 12 pF, R1 ≤ 80 Ω, and drive rating ≥ 100 µW**.

| Candidate | Pkg (mm) | Tol @25 °C | Stability (range) | Aging (yr 1) | CL | ESR max @25 MHz | C0 max | Drive max | Fits DS? | Worst case tol + stab + aging | Stock / status | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **ECS-250-12-33B-CKN-TR** (code built from the P/N guide: C = ±10, K = ±10, N = −40…+85) | 3.2 × 2.5 × 0.8 | ±10 ppm | ±10 ppm (−40…+85) | ±1 ppm | 12 pF | 40 Ω | 3 pF | 200 µW | **Only with the Note 32 500 Ω series resistor** (200 µW < 300 µW; C0, CL and ESR all within Note 32 limits) | **±21 ppm ≤ ±25** (but above Note 30's "≈ ±15" for tol + stab alone) | **Not listed on findchips** (ECS-250-12-33B search, 2026-12-06). Availability **UNVERIFIED**: "Contact ECS for availability" | ECS-33B datasheet "Rev.2023", p.1 spec table and part-numbering guide |
| ECS-250-12-33B2-CKN-TR (ECS-33B2, same option codes) | 3.2 × 2.5 × 0.8 | ±10 | ±10 (−40…+85) | ±2 | 12 pF | 40 Ω (21–39.999 MHz) | 2 pF | 200 µW | Note 32 path only | ±22 ppm | Not on findchips → UNVERIFIED | ECS-33B2 datasheet "Rev.2024", p.1 |
| ECS-250-12-33B2-CWN-TR (in-stock fallback) | 3.2 × 2.5 × 0.8 | ±10 | **±15** (−40…+85) | ±2 | 12 pF | 40 Ω | 2 pF | 200 µW | Note 32 path only | **±27 ppm. Exceeds ±25 worst case** | Mouser 1,950 (via findchips) | ECS-33B2 "Rev.2024", p.1; findchips row "25 MHz crystal, 12pF 10ppm 15ppm, -40C - 85C" |
| Abracon ABM8G (rejected) | 3.2 × 2.5 × 1.0 | ±10 option | Best at −40…+85 is **±20** (±10/±15 only for −10…+60 °C) | ±3 | ≥10 pF | 60 Ω (20–28 MHz) | 5 pF | **100 µW** | Drive meets Note 32 only at the limit | ≥ ±33 ppm → **fails the EtherCAT budget** | — | ABM8G datasheet "Revised: 08.13.15", p.1 table and options |

**Recommendation.**
- Specify an **ECS-33B 25 MHz, 12 pF, ±10/±10 ppm, −40…+85 °C** part (ECS-250-12-33B-CKN-TR) with a **500 Ω series resistor** on the OSCO side. *Placing the resistor on OSCO is standard practice; Note 32 does not say which side.* Ask ECS to confirm lead time.
- For bring-up, ECS-250-12-33B2-CWN-TR (stocked) works electrically, but its worst-case drift (±27 ppm) exceeds the EtherCAT ±25 ppm budget.
- Alternative: a 25 MHz oscillator into OSCI (allowed by DS §18.7). Candidates were not researched → **UNVERIFIED**.

**Load capacitors.** *My calculation, assuming about 2 pF PCB stray per pin:* C1 = C2 ≈ 2 × CL − (C_pin 3 pF + C_stray 2 pF) ≈ 2 × 12 − 5 = 19 pF → **18 pF**. Then trim on the bench with the crystal clock routed to IRQ (checklist p.14). The checklist's 27–33 pF applies to higher-CL crystals.

---

## 6. UNVERIFIED items (with reason)

**LAN9252**
- Maximum supply current: not specified. Only typical currents and maximum power are given.
- ERR LED requirement under ETG.1300: ETG document not accessed.
- Magnetics OCL minimum: not in the LAN9252 datasheet or AN 8.13. IEEE 802.3 was not accessed.
- IEC 61000-4-2 / TVS guidance: none in the Microchip documents read. The Beckhoff PHY selection guide v3.1 URL returned 404.
- Digi-Key stock: Cloudflare-blocked, and Digi-Key is not on findchips.
- LCSC live stock for LAN9252, the EEPROMs and the magnetics: LCSC pages render stock with JavaScript, and LCSC could not be opened in the browser.
- LED polarity mapping for RUNLED and LINKACTLED0/1: taken from the EVB schematic table, not stated in the datasheet text.

**Magnetics**
- Pulse HX1188FNL and Halo TG110 dimensions and OCL: datasheets unreachable or graphics only.
- TDK hipot Vrms: not on the product page; PDF not obtained.
- Whether 150 µH (TDK ALT3232) is adequate for the LAN9252: no OCL spec exists to check against.
- Coilcraft ETH1 and Murata: no current parts found.

**Connectors**
- JST GH height and mating cycles: not in the datasheet.
- Molex Pico-Lock footprint drawings: fetch failed.
- Hirose DF13 dimension letters: drawing letters ambiguous in the text extraction.
- DF19/DF52 lock type.
- Whether any vendor's cable assemblies are twisted-pair.

**Crystal**
- ECS-33B ±10/±10/−40…+85 availability: not stocked on findchips.
- Oscillator alternative: not researched.

**SPI mode numbers (0 and 3)**
- These are my inference from the edge description; the datasheet does not name SPI modes.

---

## 7. Source files

**Microchip and Beckhoff**
| Document | Source |
|---|---|
| LAN9252 datasheet DS00001909C | <https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/LAN9252-Data-Sheet-DS00001909.pdf> |
| AN2189 DS00002189A | <https://ww1.microchip.com/downloads/en/AppNotes/00002189A.pdf> (fetched from ww1.microchip.com/downloads/en/AppNotes/00002189A.pdf; the product page links …/aemDocuments/…/00002189A.pdf) |
| Beckhoff ESC Datasheet Section I v2.5 | <https://download.beckhoff.com/download/document/io/ethercat-development-products/ethercat_esc_datasheet_sec1_technology_v2.5.pdf> |
| LAN9252 Schematic Checklist SC471248 Rev B | <https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/SupportingCollateral/SchematicChecklistLAN9252SQFNRevB.pdf> |
| AN1920 DS00001920B | <https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ApplicationNotes/ApplicationNotes/AN1910-Application-Note-DS00001920B.pdf> |
| LAN9252 Routing Checklist RC614955 Rev A | <https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/SupportingCollateral/RoutingChecklistforLAN9252SQFN.pdf> |
| EVB-LAN9252-DIGIO schematic Rev B | <https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/BoardDesignFiles/LAN9252-DIG-IO-EVB-REV-B.pdf> |
| AN 8.13 Suggested Magnetics DS00003016A | <https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ApplicationNotes/ApplicationNotes/AN8.13-Application-Note-DS00003016A.pdf> |

**EEPROM and crystal**
| Document | Source |
|---|---|
| 24AA32A/24LC32A DS20001713P | <https://ww1.microchip.com/downloads/aemDocuments/documents/MPD/ProductDocuments/DataSheets/24AA32A-24LC32A-32-Kbit-I2C-Serial-EEPROM-DS20001713.pdf> |
| 24AA16/24LC16B/24FC16 DS20001703R | <https://ww1.microchip.com/downloads/aemDocuments/documents/MPD/ProductDocuments/DataSheets/24AA16-24LC16B-24FC16-16Kbit-I2C-Serial-EEPROM-DS20001703.pdf> |
| Abracon ABM8G (08.13.15) | <https://abracon.com/Resonators/ABM8G.pdf> |
| ECS-33B (Rev.2023) | <https://ecsxtal.com/store/pdf/ECS-33B.pdf> |
| ECS-33B2 (Rev.2024) | <https://ecsxtal.com/store/pdf/ECS-33B2.pdf> |

**Magnetics**
| Document | Source |
|---|---|
| Würth 749013011A | <https://www.we-online.com/components/products/datasheet/749013011A.pdf> |
| Würth 7490100111A | <https://www.we-online.com/components/products/datasheet/7490100111A.pdf> |
| Bourns SM41126EL | <https://www.bourns.com/docs/product-datasheets/sm41126el.pdf> |
| Bourns SM453229-381N7Y | <https://www.bourns.com/docs/product-datasheets/sm453229-381n7y.pdf> |
| Abracon ALANL100X1 | <https://abracon.com/datasheets/ALANL100X1.pdf> |
| Halo low-profile | <https://www.haloelectronics.com/pdf/discrete-lowprofile-100baset.pdf> |
| Halo Ultra | <https://www.haloelectronics.com/pdf/discrete-ultra-100baset.pdf> |
| Bel S558-5999-T7-F drawing (image only) | <https://www.belfuse.com/media/drawings/products/discrete-magnetics/dr-mag-s558-5999-t7-f.pdf> |

**Connectors**
| Document | Source |
|---|---|
| JST GH (eGH.pdf) | <https://www.jst-mfg.com/product/pdf/eng/eGH.pdf> |
| Harwin C125XX Issue 15 | <https://content.harwin.com/asset/f495c3c3-37f8-41f7-a210-c64d261a5876/C125-C125XX-Component-Specification-Gecko-G125-Series-1-25mm-pitch-High-Reliability.pdf> |

**No local copy:**
- The Hirose DF13, DF19 and DF52 catalogs were streamed from hirose.com without being saved.
- The TDK, Coilcraft and Molex values come from their live product pages.

**Web pages consulted (2026-12-06):**
- microchip.com/en-us/product/lan9252, /24LC32A, /24LC16B and /application-notes/an813-1 (browser).
- findchips.com searches: LAN9252, 24LC32AT-I/OT, 24LC16BT-I/OT, ECS-250-12-33B (browser).
- lcsc.com/product-detail/C2758355, C633499, C1521569, and jlcpcb.com/partdetail C2758355, C1521569 (scripted fetches).
