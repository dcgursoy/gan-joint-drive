"""board_s1.psv = board_full.psv with D-047's pour edits: the VBUS planes on L5/L6 lose the dead-end east lobe
(x 1.4..9.4, y -5.45..-1.6: no VBUS pad or via in it) and the +3V3 plane on L5 takes the freed area (r 5.9 arc
around the encoder pocket, 0.25 mm from the band edge as along x 9.65..24.5)."""
import math, sys
src, dst = (sys.argv[1:3] + ["board_full.psv", "board_s1.psv"][len(sys.argv) - 1:])[:2]
VB = [(-9.40, -1.60), (-5.26, -1.60), (-5.26, -1.91), (-4.77, -2.94), (-4.07, -3.84), (-3.21, -4.59), (-2.22, -5.14),
      (-1.13, -5.48), (0.00, -5.60), (1.13, -5.48), (1.40, -5.45), (30.00, -5.45), (30.00, -15.00), (-30.00, -15.00),
      (-30.00, -5.45), (-9.40, -5.45)]
# +3V3 on L5 also fills the encoder pocket: r 5.3 inside the VBUS arc (r 5.6, 0.25 mm + 0.05), from (1.02, -5.2) round
# the bottom to x -5.01 (0.25 mm from the west lobe's x -5.26 edge), then up to the plane's y -1.25 edge
R = 5.3
a0 = math.atan2(-5.2, math.sqrt(R * R - 5.2 ** 2))
a1 = -math.pi + math.atan2(math.sqrt(R * R - 5.01 ** 2), 5.01)
ARC = [(round(R * math.cos(a0 + (a1 - a0) * i / 16), 3), round(R * math.sin(a0 + (a1 - a0) * i / 16), 3)) for i in range(17)]
ARC += [(-5.01, -1.25)]
fmt = lambda pts: ";".join(f"{x},{y}" for x, y in pts)
out = []
for line in open(src, encoding="utf-8"):
    r = line.rstrip("\n").split("|")
    if r[0] == "poly" and r[4] in ("VBUS_L5", "VBUS_L6"):
        r[-1] = fmt(VB)
    elif r[0] == "poly" and r[4] == "P3V3_L5":
        pts = [tuple(map(float, p.split(","))) for p in r[-1].split(";") if p]
        i = next(k for k, (x, y) in enumerate(pts) if abs(x - 9.65) < 0.01 and abs(y + 5.2) < 0.01)
        assert abs(pts[i + 1][0] - 9.65) < 0.01 and abs(pts[i + 1][1] + 1.25) < 0.01
        pts[i:i + 2] = [(9.65, -5.2)] + ARC
        r[-1] = fmt(pts)
        print("P3V3_L5 arc", ARC[0], "..", ARC[-1])
    out.append("|".join(r) + "\n")
open(dst, "w", encoding="utf-8").writelines(out)
print(dst)
