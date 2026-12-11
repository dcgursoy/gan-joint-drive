"""merge_plan.py dump.psv plan.txt out.psv: apply a router plan (T/V/D/X/M lines) to a board dump copy (for plots).
M lines move a part's pads by the offset of its comp row (rotation is not re-applied: pads keep their old offsets)."""
import csv, sys, math
src, plan, out = sys.argv[1:4]
rows = list(csv.DictReader(open(src, encoding="utf-8"), delimiter="|")); keys = list(rows[0].keys())
LN = {"L1": "Top Layer", "L3": "Mid Layer 2", "L5": "Mid Layer 4", "L6": "Bottom Layer"}
def blank(**k):
    r = {c: "" for c in keys}; r.update(k); return r
for line in open(plan, encoding="utf-8"):
    f = line.strip().split("|")
    if not f[0]: continue
    if f[0] == "T":
        rows.append(blank(kind="track", layer=LN[f[2]], net=f[1], x1=f[3], y1=f[4], x2=f[5], y2=f[6], w=f[7]))
    elif f[0] == "V":
        rows.append(blank(kind="via", layer="Top Layer-Bottom Layer", net=f[1], x1=f[2], y1=f[3], w=f[4], hole=f[5]))
    elif f[0] == "D":
        net, lay = f[1], LN[f[2]]; x0, y0, x1, y1 = map(float, f[3:7])
        rows = [r for r in rows if not (r["kind"] == "track" and r["net"] == net and r["layer"] == lay and
                all(x0 <= float(a) <= x1 and y0 <= float(b) <= y1 for a, b in ((r["x1"], r["y1"]), (r["x2"], r["y2"]))))]
    elif f[0] == "X":
        rows = [r for r in rows if not (r["kind"] == "via" and r["net"] == f[1] and math.hypot(float(r["x1"]) - float(f[2]), float(r["y1"]) - float(f[3])) < 0.01)]
    elif f[0] == "M":
        ref, x, y = f[1], float(f[2]), float(f[3])
        c = [r for r in rows if r["kind"] == "comp" and r["owner"] == ref]
        if c:
            dx, dy = x - float(c[0]["x1"]), y - float(c[0]["y1"])
            rot = float(f[4]); orot = float(c[0]["rot"] or 0)
            for r in rows:
                if r["owner"] == ref and r["kind"] in ("pad", "comp"):
                    if r["kind"] == "pad" and abs(((rot - orot) % 180)) > 1:   # quarter turn about the part centre
                        px, py = float(r["x1"]) - float(c[0]["x1"]), float(r["y1"]) - float(c[0]["y1"])
                        a = math.radians(rot - orot)
                        r["x1"] = f"{float(c[0]['x1']) + px * math.cos(a) - py * math.sin(a):.4f}"
                        r["y1"] = f"{float(c[0]['y1']) + px * math.sin(a) + py * math.cos(a):.4f}"
                        r["rot"] = f"{(float(r['rot'] or 0) + rot - orot) % 360:.1f}"
                    r["x1"] = f"{float(r['x1']) + dx:.4f}"; r["y1"] = f"{float(r['y1']) + dy:.4f}"
                    if r["kind"] == "comp": r["rot"] = f"{rot:.1f}"
w = csv.DictWriter(open(out, "w", encoding="utf-8", newline=""), fieldnames=keys, delimiter="|"); w.writeheader(); w.writerows(rows)
print("rows", len(rows))
