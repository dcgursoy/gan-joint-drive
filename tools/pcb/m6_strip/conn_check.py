"""Offline connectivity: run a task file through lan_route (in-process), then union-find same-net copper that touches on
a shared layer. Prints the pieces of the named nets and which pads each piece holds."""
import sys, io, contextlib, runpy
nets = sys.argv[2:]
sys.argv = ["lan_route.py", sys.argv[1]]
with contextlib.redirect_stdout(io.StringIO()):
    ns = runpy.run_path("lan_route.py", run_name="__main__")
objs = ns["objs"]
for net in nets:
    items = [o for o in objs if o[2] == net and o[0] in ("pad", "via", "track")]
    parent = list(range(len(items)))
    def f(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            if (a[1] & b[1]) and a[4].intersects(b[4]):
                parent[f(i)] = f(j)
    groups = {}
    for i, o in enumerate(items):
        groups.setdefault(f(i), []).append(o)
    print(net, len(groups), "pieces:", [sorted(o[5].rstrip("*") for o in g if o[0] == "pad") or [g[0][5][:40]] for g in groups.values()])
