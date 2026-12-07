"""Simulate a pour on L5 after task_7: outline minus other-net copper/holes at clearance; report the pieces."""
import sys, json, runpy
sys.argv = ["lan_route.py", "task_7.py"]
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    ns = runpy.run_path("lan_route.py", run_name="__main__")
objs = ns["objs"]; ZONES = ns["ZONES"]
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
t7 = runpy.run_path("task_7.py")
for name, plane, net in (("A", t7["PLANE_A"], "VDD33TXRX1"), ("B", t7["PLANE_B"], "VDD33TXRX2")):
    cut = []
    for o in objs:
        if "L5" in o[1] and o[2] != net and o[4].intersects(plane.buffer(1)):
            cut.append(o[4].buffer(0.15 + (0.0), 16))
    cut.append(t7["P3V3_NEW"].buffer(0.15))
    for z in ZONES:
        cut.append(z.buffer(0.15))
    cu = plane.difference(unary_union(cut))
    parts = list(cu.geoms) if cu.geom_type == "MultiPolygon" else [cu]
    parts = [p for p in parts if p.area > 0.01]
    print(name, len(parts), "pieces:", [(round(p.area, 2), [round(v, 2) for v in p.bounds]) for p in sorted(parts, key=lambda p: -p.area)])
