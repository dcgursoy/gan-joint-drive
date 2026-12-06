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
