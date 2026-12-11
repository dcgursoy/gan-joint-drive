# M8: the remaining nets

Same tools as M7 (`../m7_route`: board_plan.py, board_route.py, maze.py, apply_plan.pas). Run from here with
`set PYTHONPATH=..\m7_route` and `set L5_OBST=+3V3` (the +3V3 plane on L5 is a track obstacle; check it with
`../m7_route/stage2/p3split.py` after any L5 routing).

| File | What it is |
|---|---|
| `task_m8e.py`, `m8e.plan.txt` | part 1 (D-052): GND pad vias, the short +3V3/+3V3A joins; applied 2026-12-11 |
| `board_m8a.psv` | board dump after part 1 (61 nets open) |
| `task_m8n.py`, `m8n.plan.txt` | part 2a (D-053): U601 GND spine split and its signal pins, LED links, LINK1_A, CHASSIS |
