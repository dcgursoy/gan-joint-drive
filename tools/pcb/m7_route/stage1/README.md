# M7 stage 1: the comparator corner and the analog lanes (D-047, D-048)

Offline model first, then one apply. The model is `../board_plan.py` (obstacles from a board dump),
`../board_route.py` (task runner) and `../maze.py` (A* on L1/L3/L6).

```
cd tools/pcb/m7_route/stage1
python mk_s1_dump.py ../board_full_2026-12-07.psv board_s1.psv      # D-047's pour outlines in the dump
set BOARD_DUMP=board_s1.psv
set PYTHONPATH=..
uv run --with shapely --with matplotlib --with numpy python -u ../board_route.py task_s1x.py gen s1z.pas
```

The task files build on each other:

| File | Adds |
|---|---|
| `s1_common.py` | the channel swap (pin nets), the part shifts, the deletes (REWORK) |
| `task_s1r.py` | exposed-pad vias, GND and FAULT_N ties, U205's AMP corners |
| `task_s1b.py` | +3V3A east run on L1, in-pad vias at R212-1/R214-1, +3V3 feeds from the L5 plane |
| `task_s1c.py`, `task_s1d.py` | earlier trials, kept because `task_s1g.py` filters their output |
| `task_s1g.py` | the comparator escapes, window vias, local joins, the three east lanes |
| `task_s1h.py`, `task_s1i.py` | the band crossings, TH_IBUS round the north on L6, VBUS_SNS, AMP_IBUS |
| `task_s1x.py` | the +3V3A west drop and FAULT_N to the MCU, R305 and R306 |

Applied on 2026-12-11 in this order, all with `run_altium_script`:

1. 16 net labels on `02_Current_Sensing.SchDoc` (D-048).
2. `apply_pads_polys.pas` with `s1_pads_polys.txt`: 16 pad nets, three pour outlines.
3. `../apply_plan.pas` with the s1x plan (the plan before the 0.3 mm supply stubs).
4. Five +3V3 stubs widened from 0.25 to 0.3 mm (the supply class minimum).
5. `apply_patch.pas` with `s1fix.plan.txt`: the s1y -> s1z difference (hole-to-hole and L2 switch-node fixes).
6. Repour, then `check_objects_drc` over the changed area: 0 violations.

`s1z.plan.txt` is the copper as it now stands on the board. `vbus_width.py board_s1.psv s1z.plan.txt` repeats
the C-009 check (7.08 mm narrowest, at x 9.7).
