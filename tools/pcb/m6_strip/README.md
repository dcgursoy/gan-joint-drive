# M6 EtherCAT routing tools (Phase 5, D-043 to D-045)

Offline planner used to route the LAN9252 strip, its supplies and the cable side. Each step is a
task file checked against a dump of the board, then turned into one Altium script, so Altium is
called a few times per step instead of once per track.

Run from this folder (the system Python has no shapely; use uv):

1. Dump the area from Altium (the dump script is in `dump_lan_area.pas`) to `lan_area.csv` here,
   or use one of the dated `board_dump_*.csv` copies.
2. `python mk_lan_plan.py <dump.csv>` builds `lan_plan.py`, the rule model: pads, tracks and vias
   of the dump, the 2 mm ECAT barrier with its transformer (1.5 mm) and slot (0.25 mm)
   exemptions, HV clearances, the cable-side zones and their Bob-Smith openings.
3. `uv run --with shapely --with matplotlib --with numpy python lan_route.py task_N.py gen out.pas plot4 x0 y0 x1 y1 out.png`
   applies the task (move, delete, delvia, renet, trk, via, via_in, via_pad, connect with the
   maze router in `maze.py`, region, keepout, open_via, open_l6), prints every rule violation of
   the new copper, writes the Altium script and a plot of L1/L3/L5/L6.
4. `python mk_run.py out.pas out_run.pas` appends the save; run that in Altium, repour, then
   `check_objects_drc` over the area.
5. `conn_check.py task_empty.py <nets...>` on a fresh dump lists the copper pieces of each net
   (it does not see pours, so plane-fed nets show several pieces).

Task files: `task_5.py` to `task_10.py` (`task_10.py` is the cable side, D-045). Figures:
`cable_fig.py` (`docs/figures/p5_m6_cable_side.png`), `plot4.py`, `cable_plot.py`.
The keep-out pieces for the cable-side zones come from `../zone_keepouts.py`, not from here.
