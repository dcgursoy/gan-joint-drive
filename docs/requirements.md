# GaN Joint Drive Rev A: requirements and architecture

Phase 1 deliverable. Status: **draft for review** (2026-12-06).
Companion files: `docs/design_log.md` (every decision and calculation, with sources),
`analysis/` (scripts that reproduce every number), `docs/figures/` (figures).

## 1. What Rev A is for

A compact three-phase motor drive that mounts on the back of a quasi direct drive robot-joint
motor (8 to 10 cm outrunner), runs field oriented control, and talks to a host over EtherCAT.
Rev A has to prove four things on one board:

1. A GaN power stage can deliver 1 kW from a 48 V bus at 100 kHz PWM, inside a round board
   behind the motor, cooled only through the actuator housing.
2. Phase current can be measured inline, at the shunt, despite tens of V/ns common-mode edges.
3. A complete EtherCAT slave (two ports, daisy-chainable) fits alongside the power stage.
4. The protection chain (overcurrent, overvoltage, reverse polarity, inrush) acts in hardware,
   without firmware.

Not Rev A goals: EMC compliance, functional-safety certification (STO, SIL), production cost
optimization.

## 2. Measurable requirements

Each requirement has a target that can be measured. The verification column names the test
in `docs/bringup_plan.md` (written in Phase 6). Source: **U** = the original spec, **D** = derived from
that spec (derivation in the design log), **A** = my assumption, still to be confirmed.

### 2.1 Power stage (PWR)

| ID | Requirement | Target | Verification | Src |
|---|---|---|---|---|
| PWR-1 | DC bus voltage | 48 V nominal. Full function 24 to 58 V. Must survive 60 V at any time | Bench supply sweep | U, A (24 V floor) |
| PWR-2 | Voltage rating of every part on the bus or a phase node | ≥ 100 V (V_DS, capacitor WV, controller abs max, resistor working voltage) | BOM review column | U |
| PWR-3 | Continuous phase current, rotating | 20 A RMS sinusoidal, indefinitely, housing at 60 °C | Dyno or locked-rotor heat run | U, A (60 °C) |
| PWR-4 | Continuous phase current, standstill (holding torque) | 28.3 A DC in the worst phase (the amplitude of 20 A RMS), indefinitely | Locked-rotor heat run | D |
| PWR-5 | Overload | 40 A RMS (56.6 A peak) for 2 s, starting from thermal steady state at PWR-3/PWR-4, **including at standstill** (56.6 A DC in one phase) | Locked-rotor pulse test | U (D-001) |
| PWR-6 | Output power | ≥ 1.1 kVA at 48 V and 20 A RMS at full SVPWM modulation (≈ 1 kW at power factor 0.85) | Power analyzer | U, D |
| PWR-7 | PWM | 100 kHz, centre-aligned, complementary, programmable dead time | Scope on SW nodes | U |
| PWR-8 | Duty resolution | ≤ 0.12 % of period (TIM1, 850 counts at 170 MHz). HRTIM (184 ps) optional | Firmware register check | D |
| PWR-9 | Efficiency at 1 kW, 48 V, 20 A RMS | Half bridges alone ≥ 99.0 % (estimate 99.6 %, §5). Whole board, DC input to motor terminals, ≥ 98.5 % (estimate about 98.9 %, §5) | Power analyzer, DC in vs AC out | D |

### 2.2 Sensing (SNS)

| ID | Requirement | Target | Verification | Src |
|---|---|---|---|---|
| SNS-1 | Phase current measurement | Inline shunt on all three phases, sampled simultaneously at the PWM centre | Schematic, scope | U |
| SNS-2 | Phase current range | Linear over ±65 A at least (covers 56.6 A + ripple + trip margin) | DC current injection | D |
| SNS-3 | Phase current noise | ≤ 100 mA RMS per sample, amplifier noise plus quantization (see C-005) | Noise capture at zero current | D |
| SNS-4 | Phase current accuracy | ≤ ±1.5 % of reading uncalibrated; offset ≤ ±100 mA after the zero-current calibration at power-up | DC current injection vs reference meter | A |
| SNS-5 | Common-mode transient rejection | Amplifier output back within ±1 % FS within 1 µs of a 48 V switching edge at the highest dv/dt seen on the board | Scope during double-pulse test | D |
| SNS-6 | Bus voltage | 0 to 75 V range, ±1 % | Bench supply vs meter | D |
| SNS-7 | Bus current | Bidirectional (regen), ±65 A range, ±2 % | DC injection | U, D |
| SNS-8 | Power-stage temperature | NTC within 5 mm of a GaN half bridge, ±3 °C from 25 to 125 °C | Thermocouple comparison | U |
| SNS-9 | Motor winding temperature input | Accepts a 10 kΩ NTC (default) or PT1000/KTY84 (resistor change), ±5 °C | Decade box | U, A |

### 2.3 Protection (PRT)

| ID | Requirement | Target | Verification | Src |
|---|---|---|---|---|
| PRT-1 | Hardware overcurrent | Any phase above about 66 A (either polarity), or bus current above its limit, forces all six switches off through the timer break input with no firmware involvement. Threshold ±10 % | Current ramp into a locked rotor | U |
| PRT-2 | Overcurrent reaction time | ≤ 2 µs from the current crossing the threshold to both gates of every phase low | Scope: CSA output vs SW node | D |
| PRT-3 | Bus overvoltage | The supply never exceeds 58 V (Q-008). Firmware regen limit acts first (58.3 V), the brake chopper (when fitted) engages at 58.6 V and holds ≤ 59 V for regen up to about 150 W (brake resistor ≥ 20 Ω; Q-020), and the hardware comparator trips at 60.0 V nominal, 59.2-60.9 V worst case (amended 2026-12-08, D-046). When the brake is the only sink, the firmware regen limit caps regen at that. The bus stays ≤ 61 V and the TPS48000's OV (65.6 V minimum) never opens | Regen test with bench supply | D (D-004) |
| PRT-4 | Reverse polarity | −60 V on the input indefinitely, no damage, no current | Reversed current-limited supply | U |
| PRT-5 | Input surge / hot-plug | Hot-plugging a 58 V supply through 1 m of cable keeps the bus peak below 75 V | Hot-plug test, scope on bus | D |
| PRT-6 | Undervoltage | Bridge disabled below 20 V bus (firmware), plus the gate driver's own UVLO | Supply ramp | A |
| PRT-8 | Input fuse | No fuse on the board. The supply harness carries a fuse or breaker, and bring-up uses a current-limited supply, because power-up into a shorted DC link holds the input FET in linear mode for about 1.4 ms (risk R-1; added at the Phase 2 review, Q-010) | Harness drawing, bring-up procedure | A |
| PRT-7 | Overtemperature | Firmware derates from the NTC and shuts down before the GaN devices pass their maximum junction temperature (thresholds set in §5) | Heat run | U |

### 2.4 Control and timing (CTL)

| ID | Requirement | Target | Verification | Src |
|---|---|---|---|---|
| CTL-1 | Current loop rate | 20 to 50 kHz (every 5 to 2 PWM periods), CPU load ≤ 60 % at 50 kHz | GPIO timing on scope | U |
| CTL-2 | Current loop bandwidth | ≥ 2 kHz closed loop (−3 dB) at a 20 kHz loop rate; stretch ≥ 4 kHz at 50 kHz. Motor dependent (see Q-002) | Locked-rotor frequency response | A |
| CTL-3 | Debug | SWD and NRST on a footprint-only connector (TC2030), plus a UART. No SWO: PB3 is the ECAT SCK (D-055; the encoder SCK before), the only SPI3 clock pin on the LQFP48 (D-015; amended at the Phase 2 review, Q-009) | Programming test | U |
| CTL-4 | Status LEDs | Power, MCU status, fault (red), plus EtherCAT ERR. The EtherCAT RUN state is shown on the MCU status LED by firmware (amended in D-062, Q-031: the LAN9252 LEDs were removed) | Visual | U |
| CTL-5 | Clock | External crystal on the MCU | Schematic | U |

### 2.5 EtherCAT (ECAT)

| ID | Requirement | Target | Verification | Src |
|---|---|---|---|---|
| ECAT-1 | Ports | Two 100BASE-TX ports (IN, OUT) via LAN9252, so joints daisy-chain | Two boards in a chain under a master | U |
| ECAT-2 | Connectors | Small locking wire-to-board connectors, no RJ45 | Mechanical | U |
| ECAT-3 | Isolation | Magnetics on both ports, isolation per IEEE 802.3 | Part datasheet | D |
| ECAT-4 | Differential impedance | 100 Ω ±10 % differential, fab controlled, on an inner layer pair (2 oz outer copper rules out controlled impedance on the outer layers at JLCPCB) | Fab impedance coupon report | U |
| ECAT-5 | Pair skew | ≤ 0.5 mm intra-pair length mismatch | Altium length report | D |
| ECAT-6 | Process data cycle | 1 kHz baseline; stretch 4 kHz (250 µs) with distributed-clock sync | Master cycle statistics | A |
| ECAT-7 | Synchronization | Control loop locked to the distributed-clock sync: SYNC1 (HRTIM EEV4), which the ESI sets to fire with every SYNC0 pulse (amended in D-058, Q-028). SYNC1 edges of two chained joints within 1 µs (stretch 100 ns) | Two-channel scope on SYNC1 (its test point, D-060) | U, A |
| ECAT-8 | Slave configuration | ESI EEPROM on board, writable over EtherCAT | Master EEPROM write/read | U |

### 2.6 Position sensing (ENC)

| ID | Requirement | Target | Verification | Src |
|---|---|---|---|---|
| ENC-1 | Encoder | On-axis magnetic absolute encoder on SPI at the board centre, on the motor-facing side | Mechanical | U |
| ENC-2 | Update rate | New angle available every current-loop cycle (up to 50 kHz), on the SPI3 bus shared with the LAN9252 (amended in D-063, Q-032): the encoder read is scheduled first in each loop | Logic analyzer on SPI | D |
| ENC-3 | Magnetic immunity to the board's own currents | Angle reading shifts by ≤ 0.1° when 56.6 A DC flows through the phases with the rotor locked | Locked-rotor test | D |

### 2.7 Supplies (SUP)

| ID | Requirement | Target | Verification | Src |
|---|---|---|---|---|
| SUP-1 | Gate-drive rail | 5 V ±5 % for the half-bridge VCC, from the 48 V bus | Meter + scope | U |
| SUP-2 | Logic rail | 3.3 V ±3 %, ≥ 600 mA capability | Meter, load step | D |
| SUP-3 | Input range of the logic supplies | Regulate from 12 V to 60 V, so bring-up can start at a low, current-limited voltage | Supply sweep | D |
| SUP-4 | Idle input power | ≤ 3 W with EtherCAT linked and the bridge disabled | Supply readout | A |

### 2.8 Thermal and mechanical (THM, MEC)

| ID | Requirement | Target | Verification | Src |
|---|---|---|---|---|
| THM-1 | Cooling path | Board's motor-side face to the aluminum housing through an insulating gap pad | Mechanical | U (D-002) |
| THM-2 | Junction temperature, worst continuous case | ≤ 115 °C at PWR-4 (stall) with the housing at 60 °C | Calculation (§5), NTC + thermal camera | D, A |
| THM-3 | Bottom-side keep-out | Under the power stage the bottom is flat, solder-masked copper with no parts, for the gap pad | Layout check | D |
| MEC-1 | Outline | Round, **74 mm** (Rev A). I started from about 60 mm; the Phase 1 size study (§7) set 68 mm. At Phase 4 the real footprints' courtyards filled 80 % of 68 mm before routing, so the board grew to 74 mm (67 %), approved 2026-12-06 (D-026) | Layout | U, D |
| MEC-2 | Build | 6 layers, 1.6 mm, 2 oz outer copper | Fab order | U |
| MEC-3 | Encoder position | Sensor centred on the board (and shaft) axis, within the magnet displacement tolerance of the sensor datasheet | Layout, mechanical | U |
| MEC-4 | Motor phase and power connections | Plated holes for soldering AWG 14 wire directly (about 2.2 mm hole, 4.0 mm pad) for the 48 V input and the three phases. XT60 is rated only 80 V (D-013, Q-005) | Layout | A |
| MEC-5 | Height limits | Top side ≤ 12 mm, bottom side ≤ 1.5 mm, bottom parts only in the centre pocket around the encoder | Mechanical review | A |

### 2.9 Manufacturing and test (MFG, TST)

| ID | Requirement | Target | Verification | Src |
|---|---|---|---|---|
| MFG-1 | Fab and assembly | Buildable and assemblable at JLCPCB or PCBWay | Quote | U |
| MFG-2 | Part availability | Every part active and in stock at Digi-Key or Mouser when the BOM is frozen; JLCPCB/LCSC parts preferred | BOM status column | U |
| MFG-3 | Package limits | No BGA, nothing smaller than 0402, so the board can be reworked by hand | BOM review | A |
| TST-1 | Test points | Every rail, the three phase voltages, the four current-amp outputs (probed at their filter caps C205-C208; amended in D-050, Q-026), the SPI3 bus shared by the LAN9252 and the encoder (D-063) with both chip selects, the EtherCAT IRQ/SYNC1 signals and the UART (these as free unmasked pads on L1 on the nets' own routes, no parts; amended in D-060, Q-029) and the break input | Layout check | U |
| TST-2 | Double-pulse test | One phase can be fired alone, with pads for an external inductor | Bring-up | U |

## 3. Architecture

![System block diagram](figures/p1_block_diagram.png)

*Figure 1. System block diagram (`analysis/block_diagram.py`). Part numbers are the Phase 1
proposals; the power stage choice is D-005.*

How power, sensing and control connect:

- **Power path.** 48 V enters on solder pads and passes through:
  1. a bidirectional 3 kW TVS;
  2. a TPS48000-Q1 driving two back-to-back FETs, which give reverse-polarity protection and
     inrush control while still letting regen current flow back to a battery;
  3. the bus-current shunt;
  4. a 22 µF hybrid bulk capacitor;
  5. a 0.47 µH filter inductor;
  6. the ceramic DC link at each half bridge.
- **Each phase** is two EPC2367 GaN FETs driven by one LMG1210 (proposed; D-005). Then comes a
  1 mΩ Kelvin shunt in series with the motor lead.
- **Sensing.** Four INA241A1 amplifiers measure the three phase currents and the bus current.
  Their outputs go both to the MCU's ADCs and to two quad open-drain comparators. The
  comparators' wired-OR output pulls the TIM1 break input low, which drives every gate low with
  no firmware in the loop.
- **Control.** An STM32G474 runs FOC with centre-aligned 100 kHz PWM (TIM1 or HRTIM), reads the
  on-axis AS5047U encoder over SPI, and talks to the LAN9252 EtherCAT slave controller over a
  second SPI. The LAN9252's SYNC1 output, set to follow SYNC0, paces the control loop (D-058).
- **Supplies.** An LM5163 makes 5 V from the bus; that rail is also the GaN gate-drive supply.
  A TPS62821 makes 3.3 V for all logic and analog.

## 4. Power stage choice (summary of D-005)

I started from the TI LMG2100R044 and held myself to making the full case before switching.
**The case favours two EPC2367 FETs and one LMG1210 driver per phase, and Rev A uses them
(D-005, adopted at the Phase 1 review).** In short:

| | LMG2100R044 (starting choice) | 2 × EPC2367 + LMG1210 (proposed) |
|---|---|---|
| Bus-facing voltage rating | **93 V continuous**; 100 V only as 100 ms pulses. Below the clamp voltage of any 60 V-standoff TVS (96.8 V) | 100 V continuous, 120 V transient; driver 200 V |
| Continuous current rating | 35 A, stated at **TJ = 25 °C** only | 101 A at TJ < 125 °C |
| 56.6 A for 2 s (the overload spec) | Not covered (pulse ratings stop at 1 ms) | Covered |
| Hottest junction at standstill, 28.3 A DC | **122 to 152 °C** (cooled through the board) | **73 °C** |
| Hottest junction, 2 s overload at standstill | far beyond rating | **102 °C** (128 °C with pessimistic thermal path) |
| Power-stage efficiency at 1 kW | 99.1 % | 99.6 % |
| Parts per phase / layout risk | 1 package, power loop inside | 3 ICs + passives; power and gate loops are mine to get right |
| Cost at quantity 1 | about $27 | about $60 |

Full argument, sources and alternatives rejected: design log D-005 and C-003.

## 5. Power loss and thermal estimate

`analysis/power_stage_losses.py`, design log C-003. Operating point: 48 V, 100 kHz, 15 ns dead
time, housing 60 °C. The model is first order:
- switching uses TI's conservative 25 V/ns transition estimate, plus the Q_oss term;
- conduction uses R_DS(on) at the solved junction temperature;
- dead-time loss uses the datasheet reverse-conduction curve.

**Standstill is the design case.** A robot joint holds torque at zero speed. Then one half
bridge carries the full amplitude as DC (28.3 A at 20 A RMS, 56.6 A at the overload), and its
conduction loss doubles compared with rotation.

![Losses and junction temperatures](figures/p1_power_stage_losses.png)

*Figure 2. Left: loss per half bridge at 20 A RMS. Right: hottest junction for each case, with
maximum R_DS(on).*

| Proposed stage (EPC2367 + LMG1210), per half bridge, max R_DS(on) | Loss | Hottest junction |
|---|---|---|
| Rotating, 20 A RMS | 1.5 W | 67 °C |
| Standstill, 28.3 A DC | 2.6 W | 73 °C |
| Rotating, 40 A RMS (2 s) | 4.4 W | 80 °C |
| Standstill, 56.6 A DC (2 s) | 9.0 W | 102 °C |

**Whole-board loss at 1 kW (estimate):**

| Contributor | Loss |
|---|---|
| Three half bridges | 4.1 W |
| Phase shunts | 1.2 W |
| Bus shunt | 0.4 W |
| Protection FETs | about 2 W |
| Filter inductor | about 1.3 W |
| Logic and EtherCAT | about 1.4 W |
| **Total** | **about 10.5 W, about 98.9 % efficiency** |

All of it leaves through the gap pad into the housing.

## 6. DC-link capacitance and ripple current

`analysis/dclink_ripple.py`, design log C-001 and C-002.

- **Ripple current.** The capacitor RMS current peaks at 0.65 × the phase current, at
  M ≈ 0.62 and unity power factor: **13.0 A RMS at 20 A RMS**, 26 A during the overload. The
  simulation matches Kolar's closed form to 6 × 10⁻⁸.
- **Ceramics lose most of their capacitance at 48 V.** A 4.7 µF 1210 MLCC keeps only 1.77 µF.
  A low-ESR bulk capacitor placed beside them would therefore take 3.5 to 7 A, several times
  its 1.5 A rating.
- **The fix is a 0.47 µH inductor between the bulk capacitor and the ceramic DC link.** With
  6 × 4.7 µF 1210 per phase:
  - each MLCC carries 0.78 A (rating 2.26 A for a 10 °C rise);
  - the 22 µF bulk capacitor carries 0.58 A (rating 1.5 A);
  - bus ripple is 1.25 V peak-to-peak (2.6 %).
- The filter passes Middlebrook's stability check with about 5× margin.

![Capacitor ripple vs modulation index](figures/p1_dclink_ripple_vs_M.png)
![Ripple split by bulk placement](figures/p1_dclink_ripple_split.png)

*Figures 3 and 4. Ripple vs modulation index; per-part ripple current for three bulk-capacitor
placements.*

## 7. Board size: is 60 mm realistic?

`analysis/board_size_study.py`, design log C-004 and D-007. Method:
- every part's courtyard is taken from its datasheet land pattern;
- each block gets a routing factor;
- a disc packs rectangles at 85 %.

![Board size study](figures/p1_board_size_study.png)

*Figure 5. Left: area needed per face. Right: area a disc offers against diameter.*

| Concept | Smallest diameter | What it needs from the housing |
|---|---|---|
| **S: single-sided** (motor-side face flat for the gap pad, only the encoder there) | **68 mm** (63 to 73 for routing factors ±15 %) | an 11 mm pocket for the encoder |
| **T: two-sided** (MCU, LAN9252, encoder on the motor-side face) | **61 mm** (57 to 65) | a **32 to 34 mm pocket** in the end cap |

**Answer: 60 mm is not realistic single-sided, and borderline even two-sided.** Three blocks
take 77 % of a 60 mm face before the MCU, EtherCAT controller or supplies are placed:
- the power stage, whose 18 derated MLCCs are 40 % of its area;
- input protection;
- the EtherCAT magnetics and connectors.

**I propose 68 mm, single-sided, for Rev A:**
- flat housing face;
- one-sided assembly apart from the encoder;
- every test point reachable from the outer face during bring-up;
- it still fits behind an 80 to 100 mm motor.

Concept T at about 61 to 64 mm is the natural Rev B shrink once the power stage is proven. The
outline is frozen at the start of Phase 4 from the real netlist.

## 8. Key parts and alternates

Every rating below was read from the manufacturer's datasheet. Citations, document revisions
and the local copies are in the design log and the verification reports. Stock was checked on
**2026-12-06**. Mouser blocked automated access, so where Mouser figures appear they come via
findchips.com. **"Proposed" means not committed:** parts with weak stock stay open until the
BOM freeze.

| Function | Proposed part | Key verified data | Stock 2026-12-06 | Alternate |
|---|---|---|---|---|
| GaN FET (×6) | EPC2367 *(pending Q-001)* | 100 V; 101 A at TJ < 125 °C; 1.2 / 1.5 mΩ; 3.3 × 3.3 mm QFN | Digi-Key 45,006; not on LCSC | EPC2302 (133 A, 3 × 5 mm; EPC suggests 2367 for new designs) |
| Half-bridge driver (×3) | TI LMG1210 | 200 V; 1.5 / 3 A; 10 ns; dead time 0.8 to 20 ns or MCU-set | **Digi-Key 0 (Feb 2027)**; LCSC 2,267 | None verified yet (uP1966E fails at 85 V); Phase 2 |
| Phase + bus shunt (×4) | Vishay WSK12161L000FEA | 1 mΩ ±1 %, 4-terminal, 3 W at 70 °C terminal, 3.8 × 3.1 mm | Digi-Key 10,973; LCSC 1,504 | Bourns CSS2H-2512R-1L00F (5 W, sense-pad layout) |
| Current amplifier (×4) | TI INA241A1 (10 V/V) | −5 to 110 V CM; 1.1 MHz; enhanced PWM rejection to 125 kHz | LCSC 3,882 | INA241A2 (20 V/V, same footprint; 0 stock until Mar 2027) |
| Overcurrent comparator (×2) | TI TLV9024RTER | quad open-drain; about 100 ns typ; WQFN-16 3 × 3 | Digi-Key 30,111; LCSC 755 | TLV9022 (dual), TLV7022 |
| MCU | ST STM32G474CET6 | 170 MHz; HRTIM 184 ps; 5 ADC; LQFP48, 38 I/O (37 used) | **Digi-Key 0 (52 wk)**; LCSC 1,949 | STM32G431CBU6 (no HRTIM; LCSC 6,000) |
| MCU crystal | NDK NX2016SA 24 MHz | 2.0 × 1.6 mm; 8 pF; 80 Ω | Digi-Key 11,373 | — |
| EtherCAT controller | Microchip LAN9252I/ML | 2 PHYs; SPI to 80 MHz; 9 × 9 QFN; about 0.64 W | Mouser 216; Verical 2,390; mchp 0 | LAN9252/ML (0 to 70 °C only) |
| Ethernet magnetics (×4) | Bourns SM453229-381N7Y + 4 CM chokes | 1:1 centre-tapped; 350 µH at 8 mA; 1500 VAC | Newark 31,050; LCSC listed | TDK ALT3232M-151-T001 |
| EtherCAT connector (×2) | JST SM04B-GHS-TB | 1.25 mm; positive latch; 1 A / 50 V | LCSC 44,975 | JST BM04B-GHS-TBT (top entry); Harwin Gecko |
| ESI EEPROM | Microchip 24LC32AT-I/OT | 32 Kbit I²C; size strap high | Mouser 52k | 24LC16B (strap low) |
| 25 MHz clock | ECS-250-12-33B-CKN-TR | ±10 / ±10 ppm, 12 pF | **UNVERIFIED** | 25 MHz CMOS oscillator (Phase 2) |
| Encoder | ams/Infineon AS5047U | 14-bit; SPI with CRC; DAEC; TSSOP-14 | Digi-Key 256; LCSC 483 | AS5047P (LCSC 6,770; pin match UNVERIFIED) |
| 48 V → 5 V buck | TI LM5163 | 6 to 100 V; 0.5 A; SO PowerPAD-8 | **Digi-Key 0**; LCSC 3,831 | LM5164 / LM5169, same footprint |
| 5 V → 3.3 V buck | TI TPS62821DLCR | 1 A; 2 × 1.5 mm | Digi-Key 35,232; LCSC 8,546 | TPS62822, TPS62A01 |
| Input TVS | Littelfuse SMDJ60CA | 3 kW; VBR ≥ 66.7 V; V_C 96.8 V | LCSC 0 (SMDJ60A) | SMCJ60CA (1.5 kW, same footprint) |
| Protection controller | TI TPS48000-Q1 | 3.5 to 95 V; −65 V reverse | Digi-Key 7,410; LCSC 352 | Single low-side N-FET (no inrush control) |
| Protection FETs (×2) | Infineon ISC022N10NM6 | 100 V; 2.24 mΩ; 5 × 6 mm | Digi-Key 4,064; LCSC 1,383 | — (the DNP brake switch is an EPC2367 with a UCC27517A, D-018) |
| DC-link MLCC (×18) | Samsung CL32B475KCIZNWE | 1210, 4.7 µF, 100 V; **1.77 µF at 48 V**; 2.26 A at 10 °C rise | Digi-Key 45,017; Mouser 32,938 | Murata GCM32DC72A475KE02L (1.51 µF at 48 V) |
| Bulk capacitor | Würth 875575957003 | 22 µF 100 V hybrid; 1.5 A; 10 × 10.5 mm | Digi-Key 91 | Würth 875575961005 (33 µF, 12.4 mm tall) |
| Input filter inductor | 0.47 µH, ≥ 25 A RMS, ≥ 50 A saturation | — | — | **Selected in Phase 2** |
| Board NTC | Murata NCU15XH103F60RC | 10 kΩ ±1 %, B 3380 K | LCSC 63,350 | TDK NTCG103JF103FT1 |
| Power and phase connections | Plated holes, wires soldered directly | — | — | XT60 rejected (80 V) |
| Motor temperature input | JST SM02B-GHS-TB | — | — | — |

**Supply risks to resolve before the BOM freeze.** These are zero at Digi-Key today but stocked
at LCSC (so JLCPCB can assemble them):
- STM32G474,
- LMG1210,
- LM5163/LM5164,
- the INA241 20 V/V option.

The LAN9252I is thin everywhere. Buying the critical parts now removes most of this risk (Q-003).

## 9. Open questions and assumptions

Open questions Q-001 to Q-007 and assumptions A-001 to A-010 are listed at the end of the
Phase 1 section of `docs/design_log.md`. The ones that change the design:
- **Q-001:** power stage switch;
- **Q-002:** board size;
- **Q-003:** MCU stock;
- **Q-004:** motor parameters.
