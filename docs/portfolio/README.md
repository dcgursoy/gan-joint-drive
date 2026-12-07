# Portfolio material: GaN Joint Drive Rev A

Figures and talking points collected at each design-review checkpoint, ready to drop into a
portfolio page. Every figure is produced by a script under `analysis/`. To regenerate one, run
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
