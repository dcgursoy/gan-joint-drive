# M7 stage 3: the MCU's south row, the crystal, NRST, SWD and BOOT0 (D-051)

```
cd tools/pcb/m7_route/stage3
set BOARD_DUMP=../stage2/board_s2done.psv
set L5_OBST=+3V3
set WHOLE_BOARD=1
set PYTHONPATH=..
uv run --with shapely --with matplotlib --with numpy python -u ../board_route.py task_s3g.py gen s3g.pas
```

`s3g.plan.txt` was applied with `../apply_plan.pas` on 2026-12-11: 9 deleted, 80 tracks, 14 vias. Repour (every pour
one region), `check_objects_drc` over two boxes: 0 violations. `board_s3done.psv` is the dump afterwards (62 nets open).
The encoder SPI and ECAT_RST_N were tried here but go to M8.
