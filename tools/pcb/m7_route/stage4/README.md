# M7 stage 4: PWM, brake, DRV_EN and FAULT_N to the gate drivers (D-049)

Offline model first, then one apply, as in stage 1.

```
cd tools/pcb/m7_route/stage4
python mk_s4_dump.py board_s1done.psv board_s4.psv     # PH_U/PH_V L1 corners lowered (D-049)
set BOARD_DUMP=board_s4.psv
set WHOLE_BOARD=1
set PYTHONPATH=..
uv run --with shapely --with matplotlib --with numpy python -u ../board_route.py task_s4f.py gen s4f.pas
```

| File | What it is |
|---|---|
| `board_s1done.psv` | board dump after stage 1 (commit 0010460) |
| `mk_s4_dump.py` | writes `board_s4.psv`: the PH_U and PH_V pour corners beside U121/U141 pin 18 lowered |
| `task_s4f.py` | the stage 4 tasks: PWM swap (`padnet`), MCU escapes, fences, AMP_W re-route, the routes in order |
| `s4f.plan.txt` | the plan as applied (D/X deletes first, then T/V) |
| `s4_pads_polys.txt` | U301-30/32 pad nets and the two pour outlines |
| `apply_pads_polys.pas` | applies `s4_pads_polys.txt` (objects collected first, edited after the iterator closes) |
| `board_s4done.psv` | board dump after stage 4 (input for stages 2 and 3) |

Applied on 2026-12-11 in this order, all with `run_altium_script`:

1. The ports PWM_U and PWM_W on `03_Controller.SchDoc` swapped (PA8 = PWM_W, PA10 = PWM_U).
2. `apply_pads_polys.pas`: two pad nets, two pour outlines.
3. `../apply_plan.pas` with `s4f.plan.txt`: 13 deleted, 159 tracks, 28 vias.
4. Repour (33 pours, one region each), `check_objects_drc` over nine boxes: 0 violations.

The order inside `task_s4f.py` matters: AMP_W and PWM_W both need U141's west side, and PWM_V and
FAULT_N share the two L5 slots under U121's +5V via. Earlier trials (s4j to s4z) are not kept.
