# M8 part 2b-1: LAN9252 east side (D-054)

Same tools as M7 (`../../m7_route`: board_plan.py, board_route.py, maze.py, apply_plan.pas). Run from here with
`set PYTHONPATH=..\..\m7_route` and `set L5_OBST=+3V3`.

| File | What it is |
|---|---|
| `lplace.py` | local placer: places small parts one at a time where the courtyard (Mechanical 15), the L1 pad clearance and a via spot on every layer (for each pad that needs one) all fit; `python lplace.py dump spec.py` |
| `spec_i.py` | the last placer spec (C413 placed; C418 and R405 fixed) |
| `court_sizes.py` | courtyard sizes by footprint from a dump (RA0804 is 2.65 x 2.55 mm, not its 1.1 x 2.1 body outline) |
| `task_m8y.py` | the routing trial with all 13 LAN9252 nets joined over the whole board (not applied: see D-054 "Next") |
| `task_m8z.py`, `m8z.plan.txt` | what was applied: part moves, the east-side escape vias, the CS_N and LINK1 rework |
| `m8z_polys.txt` | the new outlines of VDDCR_L3, VDD33TXRX1_L5 and P3V3_L5 (G|poly|x|y) |
| `board_m8c.psv` | board dump after part 2b-1 (35 nets open) |

Applied on 2026-12-11 with `run_altium_script`, in this order:

1. Sheet 4: RN401-RN404 with their stubs, rail wires, junctions, GND ports and labels removed; the 14 GPIO/A1
   pins given No-ERC markers. `preview_eco`: 4 component removals, 14 net removals, 14 pin-net changes.
2. `apply_plan.pas` with `m8z.plan.txt`: 4 parts moved, 46 objects deleted, 21 tracks, 13 vias.
3. A board script: RN401-RN404 removed, the 14 U401 pads off their nets, the 14 empty nets removed, the three
   pour outlines replaced from `m8z_polys.txt`.
4. Repour (every pour one region), pin 47's +3V3 stub widened to 0.3 mm (SUPPLY class), R211's GND link
   restored (removed by mistake with RN404's GND tracks; found by the census).
5. `check_objects_drc` over five boxes: 0 violations. ERC 0 errors (64 warnings). `preview_eco`: no differences.
