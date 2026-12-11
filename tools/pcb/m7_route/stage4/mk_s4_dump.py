"""board_s4.psv = board_s1done.psv with the PH_V and PH_U top-layer pour corners beside U141's and U121's west pins
lowered from y -19.2 to -19.45 (FAULT_N gets an L1 exit between the bootstrap pin and the pour, HV gap 0.25 mm)."""
import sys
src, dst = (sys.argv[1:3] + ["board_s1done.psv", "board_s4.psv"][len(sys.argv) - 1:])[:2]
NEW = {"PH_V": [(5, -16.1), (6.7, -16.1), (6.7, -19.2001), (7.6, -19.2001), (7.6, -19.45), (9.8001, -19.45), (9.8001, -24.2999),
                (10.1999, -24.2999), (10.1999, -28.7), (5.8999, -28.7), (5.8999, -24.2999), (5.7, -24.2999), (5.7, -19.2001), (5, -19.2001)],
       "PH_U": [(-13, -16.1), (-11.3, -16.1), (-11.3, -19.2001), (-9.1, -19.2001), (-9.1, -19.45), (-8.1999, -19.45), (-8.1999, -24.2999),
                (-7.8001, -24.2999), (-7.8001, -28.7), (-12.1001, -28.7), (-12.1001, -24.2999), (-12.3, -24.2999), (-12.3, -19.2001), (-13, -19.2001)]}
out = []
for line in open(src, encoding="utf-8"):
    r = line.rstrip("\n").split("|")
    if r[0] == "poly" and r[1] == "Top Layer" and r[4] in NEW:
        r[-1] = ";".join(f"{x},{y}" for x, y in NEW[r[4]]) + ";"
    out.append("|".join(r) + "\n")
open(dst, "w", encoding="utf-8").writelines(out)
print(dst)
