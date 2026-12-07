"""Decoupling distance check on the placement (tools/pcb/placement.json).

Each decoupling cap has a home pin (placement.homes: from the cap's schematic description,
e.g. "VDD pin 24", "VDDA", "CIN"). This measures, centre to centre, the cap's pad on that net
to the home pin, and lists every cap farther than the limit. A cap on the other side of the
board from its home adds the board thickness.

Run from the project folder:  uv run tools/pcb/check_decoupling.py [limit_mm]   (default 3)
"""

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import placement as P  # noqa: E402

BOARD_T = 1.56     # mm, D-020


def main():
    limit = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
    fps, fmap, pins = P.load_parts()
    homes = P.homes(fmap, pins)
    placed = {d["designator"]: (d["x"] * 0.0254, d["y"] * 0.0254, d["rotation"], d["layer"])
              for d in json.loads((HERE / "placement.json").read_text(encoding="utf-8"))}

    def pad(ref, num):
        x, y, rot, side = placed[ref]
        return P.pad_xy(fps[fmap[ref][0]], num, x, y, rot, side)

    rows = []
    for cap, (home, pin) in homes.items():
        net = pins[home][pin]
        num = next(n for n, v in pins[cap].items() if v == net)
        d = math.dist(pad(cap, num), pad(home, pin))
        if placed[cap][3] != placed[home][3]:
            d = math.hypot(d, BOARD_T)
        name = P.INFO.get(home, {}).get("names", {}).get(pin, "")
        rows.append((d, cap, net, f"{home}.{pin} {name}".strip()))
    rows.sort(reverse=True)
    over = [r for r in rows if r[0] > limit]
    ds = sorted(r[0] for r in rows)
    print(f"{len(rows)} decoupling caps, each against its home pin: median {ds[len(ds) // 2]:.2f} mm, "
          f"max {ds[-1]:.2f} mm; {len(over)} farther than {limit} mm")
    for d, cap, net, where in over:
        print(f"  {cap:6s} {net:12s} -> {where}: {d:.2f} mm")


if __name__ == "__main__":
    main()
