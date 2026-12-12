# GaN Joint Drive Rev A: bring-up and verification plan

Phase 6 deliverable: drafted 2026-12-07, issued 2026-12-11 with the Rev A outputs (`release/RevA`). Every requirement in `docs/requirements.md` points its
verification column here. The plan runs in stages. Each stage starts only when the previous one
has passed, so a fault is found at the lowest energy that can show it.

Companion files: `docs/requirements.md` (targets), `docs/design_log.md` (why each number is what
it is; risks R-1 to R-20), the schematics and the PCB in this folder, and the release set:
schematic PDF (GJD-SCH-A), assembly drawing (GJD-ASY-A, every designator), BOM (GJD-BOM-A) and
fab notes (GJD-FAB-A, `docs/fab_notes.md`).

## 1. Equipment

| Item | Used for |
|---|---|
| Bench supply 0-60 V, ≥ 10 A, adjustable current limit, with output disable | Every powered stage (PRT-8: the board has no fuse) |
| Fuse or breaker in the supply harness (rated for the 42 A overload draw) | Every stage above 24 V (Q-010) |
| 4-channel scope, ≥ 500 MHz, with a low-inductance probe tip or a tip-and-barrel socket for the switch nodes | SW nodes, gate drive, comparator timing |
| Differential probe or isolated channel, ≥ 100 V | Phase nodes against the bus |
| DC current source or electronic load, 0-65 A, and a reference shunt or clamp meter | Current-sense calibration (SNS-2, SNS-4, SNS-7) |
| Air-core inductor 10-50 µH, ≥ 60 A saturation | Double-pulse test (TST-2) |
| Tag-Connect TC2030-IDC-NL cable and an SWD probe (ST-LINK V3 or J-Link) | Programming (CTL-3) |
| 3.3 V USB-UART adapter | Debug console (CTL-3) |
| EtherCAT master (PC with TwinCAT or IgH/SOEM) and JST GH 4-pin cables, straight 1:1 | ECAT-1 to ECAT-8; cable pinout per D-044 (OUT 1-4 = TX+, TX-, RX+, RX-; IN mirrored) |
| Thermal camera, two thermocouples | Heat runs (PWR-3 to PWR-5, THM-2, SNS-8) |
| Power analyzer (3-phase) | Efficiency (PWR-6, PWR-9) |
| Test motor on a locked-rotor fixture with a gap pad and housing | Heat runs, current loop, ENC-3 |
| Decade resistance box | Motor NTC input (SNS-9) |

## 2. Safety rules for every powered stage

- The supply's current limit is set before the output is enabled, and is raised only in the
  steps this plan gives. A DC-link short at power-up holds Q601 in linear mode for about 1.4 ms
  with only the supply's limit to stop it (risk R-1).
- Never above 60 V on the input (PWR-1). The TPS48000 opens at 65.6 V at the earliest, which
  is protection, not an operating limit.
- The GaN switch nodes swing at tens of V/ns. Probe them only with a short ground spring, and
  keep hands off the board while the bridge runs.
- The EtherCAT cable side (zones above the transformers) is isolated from board GND. Do not
  clip scope grounds there.

## 3. Stage 0: unpowered checks

| # | Check | Pass |
|---|---|---|
| 0.1 | Visual and microscope: every part present and oriented (pin-1 dots, LED cathodes, D101/D121/D141, D601, D603 if fitted), no bridges on the 0.5 mm parts (U301, U401), the WQFN drivers (U101/U121/U141) and the comparators (U205/U206) | No defect |
| 0.2 | X-ray, if available, of the exposed pads and the EPC2367 bars (via-in-pad voids) | Voids below the assembler's limit |
| 0.3 | Resistance to GND (TP608/TP609): VBUS (TP601), VIN_RAW (TP602), +5V (TP605), +3V3 (TP606), +3V3A (TP607), each phase pad (J101, J121, J141) | None below 100 Ω; rails read the expected charging curve, not a short |
| 0.4 | VBUS to each phase pad, both polarities | No short (the GaN body diodes read as diodes one way only) |
| 0.5 | EtherCAT barrier: resistance from any cable-side net (J401/J402 pins, C426/C428 BS pads) to GND | Open (> 20 MΩ); CHASSIS reads R460's value to GND |
| 0.6 | Board against the assembly drawing and the full BOM: the 10 DNP parts absent (brake option: C620 C621 D603 J604 J605 Q603 R630 R631 R632 U604); U501, C501, C502 on the bottom, inside the pocket; the globally sourced lines (D-073) carry the BOM's MPN | As drawn |

## 4. Stage 1: first power, logic supplies (SUP-1 to SUP-4)

Bridge not driven: the MCU is blank, so every PWM pin floats and the LMG1210s stay disabled.

| # | Step | Pass | Req |
|---|---|---|---|
| 1.1 | 12 V, 100 mA limit, ramp from 0 V | Current stays under 100 mA; no part warm | SUP-3 |
| 1.2 | TP602 (VIN_RAW) and TP601 (VBUS) | TP601 follows TP602 once U601 enables (UVLO on 10.5-11.6 V) | PRT-6 |
| 1.3 | TP604 PWR_FLT_GD and TP603 PWR_FLT_N | Both at their no-fault level | |
| 1.4 | TP605 +5V | 4.92-5.08 V (5.05 V typical with the ripple offset, D-017) | SUP-1 |
| 1.5 | TP606 +3V3, TP607 +3V3A | 3.20-3.40 V (3.3 V ±3 %) | SUP-2 |
| 1.6 | Ripple on +5V and +3V3, 20 MHz bandwidth | < 50 mV pp | SUP-1, SUP-2 |
| 1.7 | Sweep the input 12 → 24 → 48 → 58 V (limit 0.5 A) | Rails stay in tolerance; input power at 48 V recorded | SUP-3, PWR-1 |
| 1.8 | Power LED D602 | On | CTL-4 |

## 5. Stage 2: MCU, clock, debug (CTL-3 to CTL-5)

| # | Step | Pass | Req |
|---|---|---|---|
| 2.1 | Connect SWD through J301 (TC2030), read the device ID | STM32G474 found; NRST works | CTL-3 |
| 2.2 | Flash a bring-up image: HSE on, clock out (MCO) on PA8 with the gate drivers disabled (DRV_EN low); probe at U301 pin 30 (the spare test pads went in D-060) | HSE starts; frequency within the crystal's tolerance | CTL-5 |
| 2.3 | UART console on the UART_TX / UART_RX test points (D-060) | Prints at the set baud rate | CTL-3 |
| 2.4 | Drive LED_STATUS_N, LED_FAULT_N, LED_ECAT_ERR_N | D301-D303 light | CTL-4 |
| 2.5 | BOOT0 (TP301) pulled high at reset | System bootloader answers on UART | CTL-3 |

## 6. Stage 3: sensors and EtherCAT, bridge still off

| # | Step | Pass | Req |
|---|---|---|---|
| 3.1 | Encoder: read the AS5047U over the shared SPI3 bus (D-063: mode 1, ≤ 10 MHz, chip select PB7 driven high before SPI3 starts; scope the ECAT SCK/MISO/MOSI test points and the ENC_CS_N test via), with and without a magnet. Check that MISO is released (high-Z) when CSn rises, then interleave encoder reads with LAN9252 reads | Correct frame; angle follows a hand-turned magnet; read time fits a 50 kHz loop | ENC-1, ENC-2 |
| 3.2 | ADC offsets: sample ADC_IU/IV/IW/IBUS (at C205-C208) with zero current, 10 000 samples each | Mid-scale offset recorded; RMS noise ≤ 100 mA equivalent (10 mV/A gain, C-005) | SNS-3 |
| 3.3 | Bus voltage ADC against a meter at 12, 24, 48, 58 V | Within ±1 % | SNS-6 |
| 3.4 | Board NTC (RT601) at room temperature against a thermocouple | Within ±3 °C | SNS-8 |
| 3.5 | Motor NTC input: decade box on J603 at 10 kΩ (25 °C) and at the fitted NTC's table values for 85 °C and 125 °C | Within ±5 °C of the table temperature | SNS-9 |
| 3.6 | LAN9252 over SPI (the ECAT test points, D-060): read the chip ID and byte-test registers. RST# is left on the internal POR (D-057): after power-up, poll the ready flag, then issue the software reset and poll again (register UNVERIFIED, see D-057) | Correct ID; test pattern reads back; the chip comes ready on its own and after a software reset | ECAT-1 |
| 3.7 | Write the ESI EEPROM (U402) from the master, power-cycle, read back. The image sets every LAN9252 GPIO as a push-pull output, low (D-054: the unused GPIOs have no pull-downs) | Contents persist; GPIO pins read low; VDDIO current unchanged before and after the load | ECAT-8 |
| 3.8 | Link: master to IN (J401), then a second board from OUT (J402) | Both links up (read the ESC DL Status register over SPI, address 0x0110 UNVERIFIED for the LAN9252; the link LEDs were removed in D-062), slaves reach OP | ECAT-1, ECAT-2 |
| 3.9 | Cycle time: 1 kHz, then 4 kHz with distributed clocks | No lost frames over 10 min; jitter recorded | ECAT-6 |
| 3.10 | SYNC1 (its test point, D-060) of two chained boards on two scope channels, with the ESI setting SYNC1 to fire with every SYNC0 pulse (D-058) | Edges within 1 µs (stretch 100 ns) | ECAT-7 |
| 3.11 | Impedance: the fab's coupon report for the L3 pairs (ordered with impedance control on JLC061621-3313, fab notes §2) | 100 Ω ±10 % | ECAT-4 |
| 3.12 | Pair skew: Altium length report (done at layout: worst 0.33 mm) | ≤ 0.5 mm | ECAT-5 |

## 7. Stage 4: power stage at low voltage

The gate drive and dead time are proven at 12 V before the bus voltage rises.

| # | Step | Pass | Req |
|---|---|---|---|
| 4.1 | 12 V, 0.5 A limit, no load. Enable one phase at 50 % duty, 100 kHz | SW node square wave; no shoot-through current step | PWR-7 |
| 4.2 | Dead time: measure both edges on each SW node, adjust the LMG1210's dead-time resistors if needed (C-003, A-006) | Each edge's dead time 10-20 ns, no third-quadrant plateau longer than needed | PWR-7 |
| 4.3 | All three phases, centre-aligned, complementary | Correct phase relationship | PWR-7, PWR-8 |
| 4.4 | Double-pulse test (TST-2): inductor from one phase pad (J101/J121/J141) to J604 (VBUS) or J602 (GND). 12 V, then 24 V, then 48 V; peak current up to 56.6 A | V_DS overshoot < 80 V at 48 V; ringing damps in a few cycles; turn-off dv/dt recorded | TST-2 |
| 4.5 | During 4.4, the matching current-amp output (at C205-C207) on a second channel | Back within ±1 % FS within 1 µs of the switching edge | SNS-5 |
| 4.6 | Brake option only (if fitted): V_GS at Q603 against its rating before any brake resistor is connected (R-5, Q-021: R630 may need a few ohms) | Overshoot below the EPC2367 V_GS maximum | PRT-3 |

## 8. Stage 5: protection

| # | Step | Pass | Req |
|---|---|---|---|
| 5.1 | Reverse polarity: −60 V from a current-limited supply, 1 min | No input current beyond leakage; board works afterwards | PRT-4 |
| 5.2 | Overvoltage comparator: raise the bus slowly with the bridge enabled | FAULT_N (TP205) falls between 59.2 and 60.9 V (60.0 V nominal, D-046); bridge off | PRT-3 |
| 5.3 | Overcurrent: ramp the current into a locked rotor (or the double-pulse inductor) | FAULT_N falls at about 66 A ±10 %, both polarities, each phase and the bus channel | PRT-1 |
| 5.4 | Reaction time: current crossing to every gate low (scope C205 and a SW node) | ≤ 2 µs | PRT-2 |
| 5.5 | Hot-plug 58 V through 1 m of cable, bridge disabled | Bus peak < 75 V (TP601) | PRT-5 |
| 5.6 | Undervoltage: lower the input below 20 V with the bridge running | Firmware disables the bridge; the driver UVLO holds below its threshold | PRT-6 |
| 5.7 | Overtemperature: heat the board NTC (hot air) | Firmware derates, then shuts down at the set thresholds | PRT-7 |
| 5.8 | Harness and supply: fuse or breaker present, supply current-limited at bring-up | As PRT-8 states | PRT-8 |

## 9. Stage 6: current-sense calibration

| # | Step | Pass | Req |
|---|---|---|---|
| 6.1 | DC current injection through each phase shunt, −65 to +65 A in 10 A steps, against a reference | Linear over ±65 A | SNS-2 |
| 6.2 | Gain error before calibration; offset after the power-up zero calibration | ≤ ±1.5 % of reading; offset ≤ ±100 mA | SNS-4 |
| 6.3 | Bus current channel, both directions (regen) | ±65 A range, ±2 % | SNS-7 |
| 6.4 | Simultaneous sampling at the PWM centre (scope: ADC trigger GPIO against the SW nodes) | All three phases sampled in the same window | SNS-1 |

## 10. Stage 7: motor and thermal

Motor on the locked-rotor fixture, the board on its gap pad against the housing, housing held at
60 °C for the heat runs. The motor is not chosen yet (Q-004): this stage waits for it, and the
dead-time and loop tuning use its R, L and pole count.

| # | Step | Pass | Req |
|---|---|---|---|
| 7.1 | Current loop: rate and CPU load (GPIO toggle per loop, scope) | 20-50 kHz; ≤ 60 % load at 50 kHz | CTL-1 |
| 7.2 | Current-loop frequency response, locked rotor (pending: the motor is not chosen yet, Q-004) | ≥ 2 kHz (−3 dB) at 20 kHz loop rate; stretch ≥ 4 kHz at 50 kHz | CTL-2 |
| 7.3 | Rotating heat run: 20 A RMS until steady state, housing 60 °C | Steady state reached; hottest junction ≤ 115 °C (NTC model + thermal camera) | PWR-3, THM-2 |
| 7.4 | Standstill heat run: 28.3 A DC in the worst phase until steady state | Same limits; thermal camera on the DC-link and phase via fields | PWR-4, THM-2 |
| 7.5 | Overload from steady state: 56.6 A DC for 2 s at standstill, and 40 A RMS rotating. Thermal camera on the bus and phase via fields: at 42 A each via carries 1.1-1.5 A for the 2 s, against C-011's 1.0 A steady-state figure (D-035) | No trip, no damage; temperatures logged; no via field hotter than the copper around it by more than the camera's noise | PWR-5 |
| 7.6 | Output and efficiency at 48 V, 20 A RMS, full modulation (power analyzer) | ≥ 1.1 kVA; half bridges ≥ 99.0 %, whole board ≥ 98.5 % | PWR-6, PWR-9 |
| 7.7 | NTC against a thermocouple on the hottest half bridge, 25 to 125 °C | ±3 °C | SNS-8 |
| 7.8 | Encoder immunity: rotor locked, 56.6 A DC through the phases, angle reading logged | Shift ≤ 0.1° | ENC-3 |
| 7.9 | Regen into the supply with the firmware limit at 58.3 V (and the brake at 58.6 V if fitted) | Bus never above 59 V with the brake; never above 61 V | PRT-3 |
| 7.10 | Idle input power: EtherCAT in OP, bridge disabled, 48 V | ≤ 3 W | SUP-4 |

## 11. Stage 8: EtherCAT isolation (Q-012, ECAT-3)

Q-012 was closed as "build the barrier as designed, decide the hipot here". **Decision for Rev A
(mine, made under the reviewer's instruction of 2026-12-07 to proceed on my recommendations):
hipot one board, after every other test has passed, as a characterization, not a product claim.**

- Test: all cable-side pins of J401 and J402 shorted together, against board GND (all GND
  pads shorted), 1500 V rms 50/60 Hz for 60 s, or 2250 V DC for 60 s. These are the IEEE 802.3
  isolation test levels as I recall them; **UNVERIFIED**, check against the standard's
  clause before the test.
- Pass: no breakdown; leakage within the tester's limit. The board is then retired from the
  motor tests (a hipot can weaken the transformers' insulation without visible damage).
- The magnetics are rated 1500 VAC for 60 s (SM453229 datasheet), and the board keeps 2 mm
  in-plane and voids L2-L6 under the cable side (D-022, D-045). The test checks the board
  around the parts, not the parts.

## 12. Mechanical and manufacturing checks

| Req | Check | Pass |
|---|---|---|
| ECAT-3 | Magnetics on both ports: SM453229 transformers rated 1500 VAC for 60 s (datasheet, part verification D); the board-level check is Stage 8 | As the datasheet; Stage 8 passes |
| MEC-1 | Board outline | 74 mm round |
| MEC-2 | Fab order and stack-up report | 6 layers, 1.6 mm, 2 oz outer |
| MEC-3 | Encoder centred on the axis (layout measurement; then on the fixture) | Within the AS5047U magnet displacement tolerance |
| MEC-4 | AWG 14 wires soldered to J601/J602 and J101/J121/J141 | Holes take the wire; joints inspected |
| MEC-5 | Heights: top ≤ 12 mm, bottom ≤ 1.5 mm, bottom parts only in the centre pocket | Measured |
| THM-1 | Board on its gap pad against the housing | Even contact (pressure film or witness) |
| THM-3 | Bottom under the power stage | Flat, masked copper, no parts |
| MFG-1 | Fab and assembly quote at JLCPCB or PCBWay from `release/RevA` (Gerber/drill zip, BOM_JLCPCB, CPL_JLCPCB); check the part rotations in the assembler's placement preview, since the CPL carries Altium's rotations | Accepted without DFM errors |
| MFG-2 | BOM `Route` column at freeze (D-073): LCSC stock re-checked for every line; the global-sourcing lines bought or consigned | Every line active and available |
| MFG-3 | BOM review | No BGA, nothing below 0402 |
| PWR-2 | BOM voltage column | Every bus or phase-node part ≥ 100 V |
| TST-1 | Test pads and the D-060 test points (design log) | All present and reachable; C205-C208 reachable for the current-amp outputs (D-050) |

## 13. Risks to watch at bring-up

| Risk | What to look at |
|---|---|
| R-1 | Power-up into a short: the supply's current limit is the only protection for 1.4 ms |
| R-5 | UCC27517A UVLO margin at 5 V (brake option): check before fitting the option |
| R-18 | LM5163 inductor L602 next to the MCU's VREF+/VDDA: measure the ADC noise floor with the buck at full load (Stage 3.2 repeated with the bridge running) |
| R-19 | LM5163 Type-3 ripple network spread over the board (D-038): check its loop with a load step on +5V |
| R-20 | Brake option's VBUS feed corridor (D-041): thermal camera if the brake is fitted |
| Q-016 | Kelvin sense pairs exceed the 3 mm uncoupled limit: compare the noise of the three phase channels in Stage 3.2 and 4.5 |
| Q-021 | R630 (brake gate resistor) starts at 0 Ω; fit a few ohms if 4.6 shows overshoot |
| D-073 | Parts outside LCSC stock (the EPC2367s, the 18 DC-link caps, L601, C606, C607/C608, Y301) arrive by global sourcing or consignment: check each reel's MPN against the BOM before assembly |

## 14. Records

Each test gets a dated entry with the board serial, the measured values against the pass
column, scope captures and the firmware revision, collected in `docs/bringup_results.md`
(created at bring-up). A failed test stops the stage; the fix and the re-test are logged with
it.
