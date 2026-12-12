# GaN Joint Drive: a 1 kW GaN motor drive for a robot joint

A three-phase motor drive built to sit on the back of a robot-joint motor. It runs from a 48 V
bus, delivers 20 A RMS continuously and 40 A RMS for two seconds, and talks EtherCAT, all on a
74 mm round, six-layer board. I took it from a requirements list to a release package
that a fab and an assembler can build from: Gerbers, a sourced BOM, a placement file, schematics
and an assembly drawing. The boards are not ordered yet; the bring-up plan is written and waiting.

![Both faces of the board, rendered from the released Gerber files](images/01_board_render.png)
*Both faces, rendered straight from the released Gerber and drill files. Left: the component
side. Right: the motor side, a flat masked copper face that presses against a thermal gap pad,
with only the encoder and its two capacitors in the centre pocket. The mask colour is
illustrative.*

## At a glance

| | |
|---|---|
| Bus | 48 V nominal, 24 to 58 V operating, survives 60 V. Every part on the bus is rated for at least 100 V |
| Current | 20 A RMS continuous; 40 A RMS for 2 s, including at standstill (56.6 A DC through one phase) |
| Power stage | Six EPC2367 100 V eGaN FETs and three LMG1210 half-bridge drivers, 100 kHz centre-aligned PWM |
| Calculated performance | 99.6 % half-bridge efficiency at 1 kW. Hottest junction 73 °C at continuous standstill and 102 °C at the 2 s overload, with the housing at 60 °C |
| Current sensing | 1 mΩ four-terminal shunts with INA241 amplifiers (10 mV/A) on each phase and on the bus |
| Protection | Hardware overcurrent (about 66 A) and overvoltage (60 V) trips that turn every gate off with no firmware involved; reverse-polarity, inrush and short-circuit protection at the input |
| Control | STM32G474 (170 MHz Cortex-M4F with a high-resolution timer), AS5047U 14-bit on-axis magnetic encoder |
| Network | EtherCAT through a LAN9252, two isolated ports, 100 Ω pairs on an inner layer |
| Board | Ø 74 mm, 6 layers, 1.6 mm, 2 oz outer copper; 277 parts, 897 vias, 3.0 m of track |

## The problem

A robot joint puts the drive in an awkward place. The board mounts directly behind the motor,
on its axis, inside a round housing. Its heat has to leave through the board itself, across a
gap pad into the aluminium housing, so the motor-facing side has to stay flat. The only parts
allowed there are the encoder, which reads a magnet on the end of the shaft, and its two
capacitors, all inside a pocket in the middle.

The other constraint changed the whole power-stage decision. **A robot joint spends much of its
life holding torque at zero speed.** When the rotor stops, the current vector stops too, and one
phase carries the full current amplitude as DC: 28.3 A continuously for a 20 A RMS rating, and
56.6 A for the two-second overload. That doubles the conduction loss in one half bridge compared
with a spinning motor, so this drive had to be sized for standstill.

![System block diagram](images/02_block_diagram.png)
*The architecture as built. The red path is the hardware overcurrent trip: comparators pull a
shared fault line that disables the gate drivers and the MCU's PWM at the same time, with no
firmware in the loop.*

## Choosing the power stage

I started with TI's LMG2100, an integrated GaN half bridge that would have saved board area. A
loss and thermal model (conduction, switching and dead-time loss, iterated with junction
temperature, through the board's thermal path) ruled it out. Cooled through the board, all of its
heat crosses a single 6.2 K/W path. It reached 152 °C at continuous standstill before any
overload, its switch pins are rated 93 V continuous against my 100 V rule, and its current rating
covers neither the 56.6 A overload nor two seconds of it.

Two discrete EPC2367 FETs per phase (1.2 mΩ typical, 100 V, rated 101 A) split the heat into two
sources with their own thermal paths. The same model gives 73 °C at standstill and 102 °C through
the overload. A sensitivity run with worse via and gap-pad resistance still stays under 130 °C.

![Loss and junction temperature for three power-stage options](images/03_power_stage_losses.png)
*Loss per half bridge (left) and hottest junction (right) for the integrated part and two
discrete options, at rotation and at standstill. The standstill overload case decides it.*

## The DC link: where the ripple actually goes

The DC-link capacitors carry the inverter's switching ripple, 13 A RMS at full load (0.65 × the
phase current at the worst modulation index). I checked my simulation against Kolar's closed-form
result before trusting it. Splitting that ripple between the capacitors showed two surprises.

First, 100 V ceramic capacitors lose about 62 % of their capacitance at 48 V. With the bulk
capacitor sitting next to them, the bulk capacitor took 5.5 A of ripple against its 1.5 A rating.
Second, moving it upstream made things worse (6.8 A): the extra trace inductance put its series
resonance near 215 kHz, right on the second harmonic of the 100 kHz switching frequency.

The fix was a 0.47 µH inductor between the bulk capacitor and the ceramic bank. The ceramics then
carry the switching ripple (0.78 A each, rated 2.26 A) and the bulk capacitor sees 0.58 A. The
inductor doubles as the input EMI filter. I checked the filter against the inverter's negative
input resistance (Middlebrook's criterion) and found about 5× margin.

![Ripple current split between the ceramic and bulk capacitors](images/04_dclink_ripple.png)
*Ripple current in the bulk capacitor and in each ceramic, for three placements of the bulk
capacitor. Only the inductor-isolated arrangement keeps both inside their ratings.*

## Schematics

Each of the seven sheets is generated from a Python description and drawn in Altium through
scripts. After every change I compare Altium's compiled netlist with the intended one, pin by
pin. That comparison caught a hierarchy that only looked connected: the sheet symbols had no
entries, so the compiler had silently fallen back to joining ports by name.

![One GaN half bridge: driver, FETs, DC link and shunt](images/05_schematic_half_bridge.png)
*Phase U. The LMG1210 runs in PWM mode, so dead time is set in hardware (34.8 kΩ for 15 ns) and
the driver's enable sits on the shared fault line. The gate resistors are 0 Ω on purpose: with
the EPC2367's Miller ratio, even 2.2 Ω would let a fast switching edge pull the off-state gate
past its threshold.*

**Protection without firmware.** Each phase current feeds a window comparator with symmetric trip
points. The open-drain outputs are wired together onto one fault line that drives the three gate
drivers' enable pins and the MCU's timer break input, two independent ways of shutting off all six
switches. A separate comparator trips at 60.0 V on the bus (59.2 to 60.9 V across tolerances),
below the input protection's own 65.6 V cutoff.

![48 V input protection](images/06_schematic_input_protection.png)
*The input: a TVS, then two back-to-back FETs driven by a TPS48000. Together they block reverse
polarity, limit inrush and detect short circuits from the FET's own voltage drop, and when on they
still pass regenerated current back into the battery. Then the bus shunt, the bulk capacitor and
the 0.47 µH filter inductor.*

## Stackup and layout

I picked a standard JLCPCB six-layer build so the stackup is a known quantity rather than a custom
order. Its 0.092 mm first prepreg puts the GaN power loop's return path directly under the FETs on
layer 2, the layout EPC recommends for low loop inductance. Layer 3 sits between two ground
planes, which makes it a stripline for the 100 Ω EtherCAT pairs. The fab's impedance solver gave
0.145 mm traces at 0.203 mm spacing, and my closed-form check landed at 105.9 Ω, inside the ±10 %
tolerance.

![Six-layer stackup with each layer's job](images/07_stackup.png)

The board started at 68 mm, from an area study I did in the first phase. When the real footprints
went in, their courtyards alone filled 80 % of a 68 mm disc before any routing space, so it grew
to 74 mm. All 45 footprints were built from the manufacturers' own land patterns, each traced to
a document, revision and figure.

![Placement, coloured by schematic sheet](images/08_floorplan.png)
*Placement by function: the three half bridges across the lower half, the input chain on the left,
EtherCAT behind its isolation zones at the top, the MCU and supplies on the right. The encoder is
alone on the motor side.*

![One half bridge laid out on the top layer](images/09_power_stage_layout.png)
*A half bridge on the top layer, in EPC's arrangement: bus capacitors over the high-side FET,
high side over low side, the loop closing on layer 2 underneath, and the gate driver beside the
FETs so the gate loop crosses the power loop at right angles.*

## EtherCAT isolation is three-dimensional

The EtherCAT magnetics are rated for 1500 VAC, but a board can easily throw that barrier away.
Altium's clearance rules measure within a layer, so a ground plane 0.092 mm *under* a cable-side
trace passes every check while breaking the isolation. I voided every inner layer under the
cable-side zones and kept those nets on the outer layers. The Bob-Smith termination capacitors
are 2 kV parts that straddle the zone edge with a routed slot under each one for creepage.

![EtherCAT cable side: transformer, choke and connector pairs](images/10_ethercat_isolation.png)
*Both EtherCAT ports. The termination network crosses on the bottom layer through narrow openings
in the keep-out zones.*

## Routing and verification

Six layers, 163 nets, 3.0 m of track and 897 vias, with phase and bus current running in parallel
copper on three layers and vias sized for the current. The full Altium design-rule check finishes
with zero violations on every rule. I routed the dense digital nets around the EtherCAT chip and
the MCU with a maze router written in Python, which plans against a model of the whole board
offline and applies its routes to Altium as scripts.

Three findings from the checks:

- **A real open circuit that only one check could see.** A ground via, placed in a narrow strip of
  the LAN9252's 1.2 V core-supply pour, cut one of its supply pins and a decoupling capacitor off
  from the rest of the pour. My own connectivity
  script treated pour outlines as solid copper and passed it. Altium's check, which uses the
  actual poured shapes, flagged it.
- **Every via was untented**, against the decision to fill and cap them. A mask rule now tents
  all of them, and I confirmed it in the Gerbers.
- **My courtyard checker was 0.025 mm optimistic.** It measured line centres instead of their
  outer edges, so parts I had nudged apart still overlapped.

![The six copper layers, rendered from the released Gerbers](images/11_copper_layers.png)
*The copper as the fab will receive it, read from the Gerbers with every drill hit. Ground planes
on layers 2 and 4 (voided under the EtherCAT cable side), signals on layer 3, the bus and supply
planes on layer 5.*

## Release

The release folder holds Gerbers and drill files, ODB++, the BOM and placement file in JLCPCB's
format, the schematic PDF, an assembly drawing and a STEP model of the bare board, with a SHA-256
manifest. Before calling it done I checked the released files themselves:

- **Gerbers.** I wrote a small Gerber and Excellon reader. It confirms 897 vias in the drill file,
  no solder-mask opening on any via, every pad opened, and nothing beyond the board edge. Its first
  run reported 89 "via openings"; they were vias placed in the middle of 0402 pads, so the check
  now asks whether a pad sits at the same spot.
- **Sourcing.** Each passive got a specific LCSC part that meets its value, voltage and dielectric.
  The six GaN FETs and the 18 DC-link capacitors can't be had from the assembler's distributor. I
  kept them, because the thermal and ripple numbers above depend on those exact parts, and marked
  them for global sourcing rather than substituting parts nobody had analysed.
- **LEDs.** The obvious "green" 0603 in the assembler's catalogue is an InGaN part with a 2.6 to 3.1 V forward
  voltage. On the MCU's 3.3 V supply through 1 kΩ it would run at about 0.9 mA instead of the
  design's 1.2 mA, and near 0.5 mA in a high-voltage bin. The status LED is now a yellow-green
  AlGaInP part, chosen from its datasheet curve. The footprint and the new LEDs also
  number the cathode differently (pad 1 versus pin 2), which is now flagged for the assembler.
- **Drawings.** Only 52 of the 277 designators fit on the silkscreen at the fab's minimum text
  size, so I generated the assembly drawing from the board data with every designator placed
  inside its part.

![Assembly drawing, top side](images/12_assembly_drawing.png)
*The assembly drawing: every part outlined and labelled, the not-fitted brake option hatched.*

## How I worked

I ran the project as six phases (requirements, schematics, stackup and rules, footprints and
placement, routing, outputs), each closed with a written summary and open questions. Every
decision, calculation and assumption is in a design log: 74 decisions, 11 calculations and 34
review questions, each tied to a source. Every part was checked against its datasheet, and its
availability against distributors, before it went in. Anything I couldn't confirm is marked
UNVERIFIED with the test that will settle it. All 59 requirements map to a test in the bring-up
plan.

Most of the Altium work was scripted. I used Claude Code, an AI coding agent, with an Altium MCP
server to drive Altium: generate the schematics from Python, build rules from data, place and
route, run the checks and keep the log. I set the requirements, made the architecture and part
decisions at the phase reviews, and answered the design questions raised during layout.

## What's next

The next step is hardware. The bring-up plan starts with unpowered checks and logic supplies at
12 V. It proves the gate drive and dead time at low voltage, then runs a double-pulse test up to
48 V before any motor is connected. After that come the protection trips, current-sense
calibration, heat runs on a locked-rotor fixture, and a hipot characterization of the EtherCAT
isolation. The motor itself is not chosen yet, which affects only the firmware tuning.

I already have a short list for Rev B. The 5 V converter's inductor sits closer to the MCU's
analog supply than I'd like, so the bring-up measures the ADC noise floor with the converter
loaded. The optional brake chopper should move next to the DC link.

---

*Files: schematics, layout, design log, bring-up plan and release package are in the project
repository (`docs/design_log.md`, `docs/bringup_plan.md`, `release/RevA/`).*
