# Portfolio material: GaN Joint Drive Rev A

Figures and talking points collected at each design-review checkpoint, ready to drop into a
portfolio page. **The finished write-up is `writeup/index.md`** (with `writeup/index.html`, built by
`writeup/build.py`, and its images in `writeup/images/`). Every figure is produced by a script under `analysis/`. To regenerate one, run
`uv run analysis/<script>.py` from the project folder; the script named below is the source.

## Phase 1: requirements and architecture (2026-12-06)

| Figure | What it shows | Talking point | Script |
|---|---|---|---|
| `../figures/p1_block_diagram.png` (+ `.svg`) | System architecture: power path, sensing, protection, control, EtherCAT | Hardware overcurrent trips the timer break input with no firmware in the loop; the regen path survives reverse-polarity protection | `block_diagram.py` |
| `../figures/p1_power_stage_losses.png` | Loss per half bridge and hottest junction, for three power-stage options | A robot joint's design point is **standstill**: one half bridge carries the full current amplitude as DC. That ruled out the integrated half bridge I started with | `power_stage_losses.py` |
| `../figures/p1_dclink_ripple_vs_M.png` | DC-link capacitor RMS current vs modulation index | Simulation validated against Kolar's closed form to 6e-8; worst case is 0.65 × the phase current at M ≈ 0.62 | `dclink_ripple.py` |
| `../figures/p1_dclink_ripple_split.png` | Ripple current per capacitor for three bulk-capacitor placements | 100 V MLCCs keep only ~38 % of their capacitance at 48 V, so the bulk capacitor steals the ripple. Moving it upstream made things worse (series resonance at 2 × f_sw); a 0.47 µH inductor fixed it | `dclink_ripple.py` |
| `../figures/p1_board_size_study.png` | Area budget per face, and the smallest diameter for each build concept | 60 mm only works two-sided with a housing pocket; 68 mm single-sided for Rev A | `board_size_study.py` |

No Altium screenshots exist for Phase 1: schematics start in Phase 2.

Supporting evidence: `../requirements.md`, `../design_log.md` (decisions D-001 to D-013 and
calculations C-001 to C-005), and the part verification reports in `../part_verification/`
(datasheet page and table citations, stock checks dated 2026-12-06).

## Phase 2: schematics (2026-12-06)

Rendered from the saved Altium sheets (`render_sheet`). The sheets themselves are generated
from `tools/schgen/` (one Python file per sheet) and drawn in Altium through the MCP.

| Figure | What it shows | Talking point |
|---|---|---|
| `../figures/p2_00_top_hierarchy.png` | Top sheet: six blocks joined by sheet entries | ERC caught a hierarchy that only *looked* connected: the compiler saw no sheet entries and fell back to joining ports by name. Fixed and proven by comparing Altium's compiled netlist with the design netlist pin by pin (0 differences) |
| `../figures/p2_01_power_stage.png` | Three GaN half bridges: LMG1210 in PWM mode, EPC2367 pairs, DC-link banks, 1 mΩ shunts | Hardware dead time (34.8 kΩ = 15 ns) and a hardware enable on a wired-OR fault line: shoot-through is impossible by construction |
| `../figures/p2_detail_half_bridge_U.png` | One phase up close | 0 Ω gate resistors on purpose: with the EPC2367's Miller ratio, 2.2 Ω would let a 50 V/ns edge lift the gate past threshold |
| `../figures/p2_02_current_sensing.png` | Four INA241 shunt amplifiers, window comparators, bus voltage divider | Ratiometric ±66 A trip thresholds, open-drain comparators wired into the drivers' enable and the MCU break input: two independent shut-off paths with no firmware |
| `../figures/p2_03_controller.png` | STM32G474 with its 37-of-38 I/O pin plan | EtherCAT SYNC0/1 land on HRTIM external events, so the PWM can lock to the distributed clock in hardware |
| `../figures/p2_04_ethercat.png` | LAN9252 two-port EtherCAT slave, magnetics, JST GH connectors, ESI EEPROM | Every LAN9252 pin and strap traced to the datasheet and Microchip's schematic checklist |
| `../figures/p2_05_position_sensing.png` | AS5047U on-axis encoder | 3.3 V mode, SPI at 5.3 MHz, the only part on the motor-side face |
| `../figures/p2_06_power_protection.png` | Input protection, bus shunt, LM5163 and TPS62821 supplies, temperature inputs, brake-chopper option | Back-to-back FETs give reverse polarity, inrush and short-circuit protection, yet still pass regen current into the battery |
| `../figures/p2_detail_input_protection.png` | The 48 V entry up close | UVLO 11 V and OV 65.6 V set from one ladder; short-circuit sensing on the FET's own VDS (75–237 A) |

Verification evidence: `../erc/phase2_erc_final.json` (0 errors), `../design_log.md` D-014 to
D-019 and C-006 to C-008, and pin tables P1 to P5 in `../part_verification/phase2/`.

## Phase 3: stackup and design rules (2026-12-06)

No parts are placed yet, so this phase's evidence is the board setup and proof that the rules
catch what they are for. The rules are data (`tools/pcb/rules.py`), generated into Altium, and
checked against the board after every change: `tools/pcb/check_rules.py` reported 40 rules
generated, 40 on the board, 0 differences.

| Figure | What it shows | Talking point |
|---|---|---|
| `../figures/p3_stackup.png` | JLCPCB JLC061621-3313: 6 layers, 1.56 mm, 2 oz outer, with each layer's job | The 0.092 mm prepreg puts the GaN power-loop return right under the FETs. L3 sits between two GND layers, a stripline for 100 Ω EtherCAT. JLCPCB's solver gives 0.145/0.203 mm; my closed-form check gives 105.9 Ω, inside its ±10 % |
| `../figures/p3_altium_board.png` | The 68 mm round board in Altium, with the six named layers | The DRC's edge rule measures the hidden layer-stack region, not the drawn outline. The first test flagged the whole upper half of the board because that region was still the template's rectangle |
| `../figures/p3_drc_coupon.png` | Test copper the rules must catch or allow, with Altium's verdict on each case | Every rule was tested before any part exists: 17 cases, each flagged or passed as designed. The figure is drawn from Altium's own DRC reports, and its script stops if a report disagrees with the expected result |

What the design review of the rules found (all fixed in this phase):
- **The isolation barrier was only two-dimensional.** Altium's clearance rules measure in one
  plane. A GND plane 0.092 mm under a cable-side trace breaks a 1500 VAC barrier, and no
  clearance rule sees it.
  - The fix voids every layer under the EtherCAT cable side and keeps those nets on L1.
  - A chassis plane can't help either, because CHASSIS is tied to GND on this board.
- **The barrier missed pads.** A cable-side pin next to another part's GND pad got only
  0.15 mm. It is now 2.0 mm, with exemptions for pad pairs inside the parts that straddle the
  barrier: the transformers, the Bob-Smith capacitors and the connectors.
- **The via ring rule would have passed a thin-ringed wire pad.** JLCPCB asks for 0.254 mm on
  2 oz plated holes, so a separate rule now covers pads with holes.
- **A wrong diagnosis, corrected.** I first blamed Altium's parsing of `Not` for a false
  violation. A reload disproved it: objects created by script are judged on stale scope data
  until the board is reloaded. The log records both the mistake and the fix.

Evidence: `../design_log.md` D-020 to D-023 and C-009 to C-011; fab data in
`../part_verification/phase3/F1_jlcpcb_fab.md`; DRC reports and the stackup readback in
`../drc/`; calculations in `../../analysis/stackup_rules.py`.

## Phase 4: footprints and placement (2026-12-07)

45 footprints were generated from the manufacturers' own land patterns (six research passes,
each tied to a document, revision and figure). 313 parts are placed on a 74 mm round board:
91 by hand from the datasheets' layout guidance, the rest by a script that places each part
next to the pin it belongs to. Every placement check passes on the final board:
- Altium's own component-clearance test: 835 close pairs, 0 violations.
- Copper clearance on all 985 pads: 0 violations.
- Rules on the board against the generator: 70 of 70, 0 differences.
- Schematic against board: no differences.

| Figure | What it shows | Talking point |
|---|---|---|
| `../figures/p4_floorplan.png` | Every courtyard, coloured by schematic sheet | The board's floorplan in one view: three half bridges across the bottom, the input chain on the left, EtherCAT at the top behind its isolation zones, MCU and supplies on the right, the encoder alone on the motor side |
| `../figures/p4_board_top_altium.png` | The placed board in Altium (top copper, keep-outs, courtyards) | The two blue zones are the EtherCAT cable sides: keep-outs on all five inner layers, so no plane runs under the cable-side copper |
| `../figures/p4_phase_u_cell.png` | One GaN half bridge | EPC's "inner vertical" layout: bus caps over the high-side FET, high side over low side, the power loop closing on L2 0.092 mm below, the gate driver beside the FETs so the gate loop crosses the power loop at right angles |
| `../figures/p4_supply_cluster.png` | The 48 V to 5 V and 5 V to 3.3 V bucks | Laid out as loops, not positions: input cap at VIN/GND (2.3 and 2.1 mm), switch node straight into the inductor (2.6 and 1.8 mm), down from 6-11 mm in the first pass |
| `../figures/p4_ethercat_barrier.png` | Both EtherCAT ports | Connector, chokes and transformers inside each zone; Bob-Smith caps straddle the zone edge with a slot under the body; nothing ordinary inside the zones |

What the final review found and fixed (each in `../design_log.md`, D-028 and D-029):
- **My placement check and Altium's disagreed: 594 violations.**
  - Courtyard lines were centred on the boundary, so touching courtyards overlapped by the
    line width.
  - The pin-1 dots sat outside the courtyards, where a neighbour could cover them.
  - Courtyards now hold every primitive, and the rule is IPC-7351's: courtyards may touch,
    never overlap.
- **Altium mirrors bottom-side parts about the x axis, not the y axis.** My model had it the
  other way, so the encoder's supply cap went to the wrong side of the chip. This was found
  by reading back a placed pad, not by assuming.
- **Clean clearance checks hid a bad layout.** A new decoupling check measured each cap's pad
  to the pin it serves:
  - the median cap was 9.3 mm away, and a buck converter's input cap 39 mm;
  - fixing the anchor scoring, the placement order and both converters' loops brought the
    median to 2.8 mm;
  - 28 caps at 3-8 mm are left for the fan-out (Q-015), and the log lists them.
- **A query that broke every rule lookup.** `HoleSize > 2.6mm` is not valid Altium query
  syntax, and one bad rule scope made every rule lookup fail. Altium's form is
  `AsMM(HoleSize) > 2.6`.

Evidence: `../design_log.md` D-024 to D-029, the placement checks table, and the Phase 4
open questions; land patterns in `../part_verification/phase4/`; tools in
`../../tools/pcb/` (`footprints.py`, `placement.py`, `check_decoupling.py`,
`board_features.pas`).

## Phase 5: routing (2026-12-07 to 2026-12-11)

Six layers, 163 nets, 3.03 m of track and 897 vias. The full Altium DRC finished with **0
violations on every rule**, and there are no unrouted connections.

| Figure | What it shows | Talking point |
|---|---|---|
| `../figures/p5_routed_layers.png` | L1, L3, L5, L6 coloured by net type | The phase and bus current runs in parallel copper on L1, L5 and L6, stitched by 394 vias sized for current (C-011) |
| `../figures/p5_m2_power_stage_L1.png` | One half bridge on L1 | EPC's layout: the power loop closes through L2, 0.092 mm below, under the FETs |
| `../figures/p5_m3_gate_drive_and_sense.png` | Gate loops and shunt Kelvin pairs | Gate loops cross the power loop at right angles; Kelvin pairs run from the shunt pads to the INA241s |
| `../figures/p5_m6_cable_side.png` | EtherCAT cable side | Bob-Smith links on L6 through keep-out openings, inside 1500 V isolation zones |
| `../figures/p5_m9_gnd_stitching.png` | Distance to the nearest GND tie | 46 stitching vias brought the 95th percentile from 6.3 to 4.1 mm |

What Phase 5 found (`../design_log.md`, D-066 to D-070):
- A real open on VDDCR: a GND via filled the 0.7 mm tab that joined two pins, and only Altium's
  own unrouted check (which uses the real poured copper) saw it.
- Every via was untented, against the decision to fill and cap them.
- My courtyard check was 0.025 mm optimistic, because it measured line centres, not outer edges.

## Phase 6: outputs and release (2026-12-11)

`../../release/RevA/` holds everything a fab and an assembler need, with a SHA-256 manifest:
Gerbers and drill files, ODB++, the BOM and placement file in JLCPCB's format, the schematic PDF
and an assembly drawing.

| Figure | What it shows | Talking point |
|---|---|---|
| `../figures/p6_gerber_copper.png` | The six copper layers rendered from the released Gerbers, with every drill hit | The check reads what the fab receives, not Altium's view: no mask opening on any via, every pad opened, 897 vias counted in the drill file |
| `../figures/p6_assembly_top.png` | Assembly drawing, top side | All 277 designators, each fitted inside its part's body; only 52 fit on the silkscreen |

What Phase 6 found (`../design_log.md`, D-071 to D-074):
- **Picking an LED by colour would have been wrong.** A "green" from the assembler's catalogue is
  a 3 V InGaN part, and the status LED's 3.3 V / 1 kΩ drive would run it at half the design
  current. The fix was an AlGaInP yellow-green part, with its V_F read off the datasheet curve.
- **Pin numbers lie across vendors.** The footprint (from Würth) has the LED cathode on pad 1;
  the cheaper LEDs number their cathode pin 2. The pads match, so it is flagged for orientation.
- **Not everything is on LCSC.** The six GaN FETs and the 18 DC-link capacitors, which were chosen
  for their DC-bias curves, are kept and sourced globally rather than swapped for parts nobody
  analysed.
- **The default schematic print was not fit to hand out:** an "Altium Limited property" notice in
  every title block, revision hashes printed on top of each other, and cross-references over the
  parts.
- **Fab check, first run:** 89 apparent via openings in the solder mask. They were in-pad vias
  under 0402 pads, so the check now asks whether a pad sits at the same spot.

Evidence: `../design_log.md` D-071 to D-074 and the Phase 6 summary; `../fab_notes.md`;
`../bringup_plan.md`; tools in `../../tools/outputs/`.
