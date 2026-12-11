# M7 stage 2: the ADC lines (D-050)

Offline model first, then the apply, as in stages 1 and 4. Input dump: `../stage4/board_s4done.psv`.

```
cd tools/pcb/m7_route/stage2
set BOARD_DUMP=../stage4/board_s4done.psv
set WHOLE_BOARD=1
set PYTHONPATH=..
uv run --with shapely --with matplotlib --with numpy python -u ../board_route.py task_s2i.py gen s2i.pas
```

| File | What it is |
|---|---|
| `task_s2f_head.py` | the D-050 board changes: U602's input pads to VBUS, the VBUS_FILT L3 run removed, the L6 feed, FAULT_N's MCU link moved to L6 |
| `task_s2i.py` | the head plus R202/R220 moved beside the MCU, TP201-TP204 parked off the board (model only), the ADC routes |
| `s2i.plan.txt` | the plan as applied (TP moves taken out, FAULT_N's old corner stub added to the deletes) |
| `task_s2fix2.py`, `s2fix2.plan.txt` | ADC_IBUS and AMP_V re-routed off L5 (`L5_OBST=+3V3`): the first apply split P3V3_L5 into three pieces |
| `p3split.py` | counts P3V3_L5's pieces for a dump plus plans (pour clearance 0.2 mm) |
| `freespots.py` | free 0402 spots on the top side (courtyards from Mechanical 15, copper clearance 0.2 mm) |
| `board_s2done.psv` | board dump after stage 2 |

Applied on 2026-12-11, all with `run_altium_script`:

1. Sheet 2: TP201-TP204 removed with their stubs and rail junctions. Sheet 6: the three VBUS_FILT labels at
   the LM5163 input renamed VBUS. `preview_eco` then listed exactly 4 component removals and 4 pin-net changes.
2. A pre-script: the four pad nets, ten VBUS_FILT copper pieces by U602 renamed VBUS, the four TPs deleted.
3. `../apply_plan.pas` with `s2i.plan.txt`: 2 parts moved, 17 deleted, 134 tracks, 23 vias.
4. Repour: P3V3_L5 came out in three pieces. `s2fix2.plan.txt`: 26 deleted, 26 tracks, 5 vias. Repour: every
   pour one region.
5. `check_objects_drc` over six boxes: 0 violations. ERC 0 errors (64 warnings). `preview_eco`: no differences.
