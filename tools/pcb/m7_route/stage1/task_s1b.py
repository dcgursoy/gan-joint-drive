exec(open("task_s1r.py", encoding="utf-8").read())
import board_plan as LP
from shapely.ops import unary_union as _uu
P3 = _uu(LP.POURS[("+3V3", "L5")])
S = ["L1", "L3", "L6"]
TASKS += [
    # +3V3A east: the L3 run along y -11.62 becomes an L1 run below the threshold resistors; the resistors' TH pads take
    # the via-in-pad instead (TH_IBUS, TH_OV reach L3 straight up the freed band)
    ("delete", "+3V3A", "L3", (7.3, -11.85, 16.0, -11.4)),
    ("delvia", "+3V3A", 12.5499, -11.5499), ("delvia", "+3V3A", 14.8501, -11.5499), ("delvia", "+3V3A", 7.5499, -11.6251),
    ("trk", "+3V3A", "L1", [(7.55, -11.62), (8.25, -12.32), (15.45, -12.32)], 0.3),
    ("trk", "+3V3A", "L1", [(12.55, -11.55), (12.55, -12.32)], 0.3),
    ("trk", "+3V3A", "L1", [(14.85, -11.55), (14.85, -12.32)], 0.3),
    ("via", "+3V3A", 15.45, -12.32, 0.45),
    ("trk", "+3V3A", "L3", [(15.45, -12.32), (15.77, -12.0), (15.77, -11.62)], 0.3),
    ("via", "TH_IBUS", 11.55, -11.55, 0.45), ("via", "TH_OV", 13.85, -11.55, 0.45),
    # +3V3 from the L5 plane: U501's feed ends in a pocket via; the comparators' and C209's pins get vias in the plane
    ("via", "+3V3", 2.85, -4.15, 0.5),
    ("trk", "+3V3", "L6", [(2.85, -4.05), (2.85, -4.15)], 0.3),
    ("via", "+3V3", 3.6, -1.2, 0.45), ("trk", "+3V3", "L1", [(3.6, -1.8), (3.6, -1.2)], 0.3),
    ("via", "+3V3", 2.95, 2.75, 0.5), ("trk", "+3V3", "L1", [(3.6, 2.4), (3.2, 2.4), (2.95, 2.65), (2.95, 2.75)], 0.3),
    ("via_in", "+3V3", "C209-2", 0.45, P3),
    ("connect", "+3V3", ["C501-2", "via (3.6,-1.2)"], ["L6"], 0.3),
    # FB601-1 / R216-1: from a plane via north of the band, down the freed band on L3
    ("via", "+3V3", 8.25, -4.95, 0.5),
    ("connect", "+3V3", ["pt:8.25,-4.95,L3", "via (7.5499,-12.9799)"], ["L3"], 0.3),
    ("connect", "+3V3", ["via (7.5499,-12.9799)", "via (6.4,-14.5499)"], ["L3"], 0.3),
]
