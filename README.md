# GaN Joint Drive, Rev A

A three-phase GaN motor drive for a robot joint, built to sit behind the motor on the joint's
axis. Designed in Altium Designer, from requirements to a release a fab and an assembler can
order from.

| | |
|---|---|
| Bus | 48 V nominal, full function 24-58 V, survives 60 V; every bus part rated ≥ 100 V |
| Current | 20 A RMS continuous, 40 A RMS for 2 s, at standstill too |
| Power stage | 6 × EPC2367 eGaN FETs with LMG1210 drivers, 100 kHz centre-aligned PWM |
| Sensing | 1 mΩ shunts and INA241s per phase and on the bus, hardware overcurrent and overvoltage trips |
| Control | STM32G474 (HRTIM), AS5047U on-axis magnetic encoder |
| Network | EtherCAT (LAN9252, two ports, isolated magnetics, 100 Ω pairs on an inner layer) |
| Board | Round, Ø 74 mm, 6 layers, 1.6 mm, 2 oz outer copper; motor side bare except the encoder pocket |

![Copper layers from the released Gerbers](docs/figures/p6_gerber_copper.png)

## Status

The six design phases are done:
1. requirements and architecture;
2. schematics;
3. stackup and rules;
4. footprints and placement;
5. routing (DRC 0);
6. outputs.

The release set is in [`release/RevA`](release/RevA/README.md). The next step is hardware: order
it, then follow [`docs/bringup_plan.md`](docs/bringup_plan.md). The one open question, Q-004 (the
motor's parameters), affects firmware only.

## Where things are

| Path | What |
|---|---|
| `GaN_Joint_Drive.PrjPcb` and the `.SchDoc`/`.PcbDoc`/libraries | The Altium project |
| `GaN_Joint_Drive_Fab.OutJob`, `GaN_Joint_Drive_Assembly.OutJob` | Output jobs for the release |
| `docs/requirements.md` | 59 numbered requirements, each with its verification |
| `docs/design_log.md` | Every decision (D-), calculation (C-), assumption (A-) and question (Q-), in order |
| `docs/bringup_plan.md` | Staged power-up and the test for every requirement |
| `docs/fab_notes.md` | Fabrication notes (stackup, impedance, drilling, via fill) |
| `docs/part_verification/` | Datasheet and stock evidence for every part and land pattern |
| `docs/portfolio/writeup/index.md` | The project write-up, with pictures |
| `docs/portfolio/README.md` | Figures and talking points per phase |
| `analysis/` | Calculation scripts behind the C- entries |
| `tools/` | Generators and checks: schematic builder, rules, placement, routing, outputs |
| `release/RevA/` | Gerbers, drill, ODB++, BOM, placement, schematic and assembly PDFs, STEP |

Every script runs with [`uv`](https://docs.astral.sh/uv/) and pins its own dependencies, for
example `uv run analysis/dclink_ripple.py` or `uv run tools/outputs/check_gerbers.py`.
