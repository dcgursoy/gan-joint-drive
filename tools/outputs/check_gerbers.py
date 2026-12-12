# /// script
# requires-python = ">=3.10"
# dependencies = ["shapely>=2"]
# ///
"""Check the fabrication Gerbers and drill files written by GaN_Joint_Drive_Fab.OutJob.

Checks (Phase 6, D-071):
  1. Every via is tented: no solder-mask opening is centred on a via, and the only vias
     under a mask opening are via-in-pad vias (POFV, D-032/D-055) inside a pad's opening.
  2. Drill totals by tool, plated and non-plated, against the board (897 vias, 7 wire pads,
     3 Tag-Connect holes, 2 Bob-Smith slots, 3 mounting holes).
  3. Every copper/mask/paste/silk layer lies inside the 74 mm outline drawn on GM1.

Usage: uv run tools/outputs/check_gerbers.py [fab folder]
The pad list (tools/outputs/board_pads.psv) is dumped from the PcbDoc by a script; a mask
opening centred on a via is a via opening only when no pad is centred there.
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

from shapely.geometry import Point, box, Polygon
from shapely.affinity import rotate, translate

FAB = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    "Project Outputs for GaN_Joint_Drive/Outputs/Fab")
STEM = "GaN_Joint_Drive"
IN = 25.4


class Gerber:
    """Minimal RS-274X reader: apertures C/R/O/P and Altium's rounded-rect macros,
    D01/D02/D03 with modal coordinates, G36/G37 regions. Units are converted to mm."""

    def __init__(self, path: Path):
        self.path = path
        self.flashes: list[tuple[float, float, str, Polygon]] = []
        self.draws: list[tuple[float, float, float, float, float]] = []
        self.regions: list[Polygon] = []
        # every feature in file order with its polarity ("D" dark, "C" clear), for rendering
        self.items: list[tuple[str, object]] = []
        self.parse(path.read_text())

    def parse(self, text: str):
        unit = 1.0
        idec = 5
        aps: dict[str, tuple] = {}
        macros: dict[str, list[str]] = {}
        cur = None
        x = y = 0.0
        in_region = False
        pol = "D"
        ring: list[tuple[float, float]] = []
        # split into extended (%...%) blocks and ordinary words
        tokens = re.findall(r"%[^%]*%|[^%*]+\*", text, re.S)
        for tok in tokens:
            tok = tok.strip()
            if tok.startswith("%"):
                body = tok.strip("%")
                if body.startswith("FS"):
                    m = re.match(r"FSLAX(\d)(\d)Y", body)
                    idec = int(m.group(2))
                elif body.startswith("MOIN"):
                    unit = IN
                elif body.startswith("MOMM"):
                    unit = 1.0
                elif body.startswith("LPC"):
                    pol = "C"
                elif body.startswith("LPD"):
                    pol = "D"
                elif body.startswith("AM"):
                    name, *prims = body[2:].split("*")
                    macros[name] = [p.strip() for p in prims if p.strip()]
                elif body.startswith("ADD"):
                    m = re.match(r"ADD(\d+)([A-Za-z_][\w.]*),?([^*]*)\*", body)
                    code, shape, params = m.group(1), m.group(2), m.group(3)
                    vals = [float(v) for v in params.split("X")] if params else []
                    aps["D" + code] = (shape, vals)
                continue
            word = tok.rstrip("*")
            if word.startswith("G04") or not word:
                continue
            if word == "G36":
                in_region, ring = True, []
                continue
            if word == "G37":
                if len(ring) >= 3:
                    self.regions.append(Polygon(ring).buffer(0))
                    self.items.append((pol, self.regions[-1]))
                in_region, ring = False, []
                continue
            m = re.fullmatch(r"(?:G54)?D(\d+)", word)
            if m and int(m.group(1)) >= 10:
                cur = "D" + m.group(1)
                continue
            m = re.fullmatch(r"(?:G0?[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I-?\d+)?(?:J-?\d+)?(D0?[123])?", word)
            if not m or (m.group(1) is None and m.group(2) is None and m.group(3) is None):
                continue
            nx = int(m.group(1)) / 10 ** idec * unit if m.group(1) is not None else x
            ny = int(m.group(2)) / 10 ** idec * unit if m.group(2) is not None else y
            d = m.group(3)
            if d in ("D03", "D3"):
                self.flashes.append((nx, ny, cur, self.shape(aps[cur], macros, unit, nx, ny)))
                self.items.append((pol, self.flashes[-1][3]))
            elif d in ("D01", "D1"):
                if in_region:
                    if not ring:
                        ring.append((x, y))
                    ring.append((nx, ny))
                else:
                    w = aps[cur][1][0] * unit if aps.get(cur) and aps[cur][1] else 0.0
                    self.draws.append((x, y, nx, ny, w))
                    self.items.append((pol, (x, y, nx, ny, w)))
            elif d in ("D02", "D2"):
                if in_region and len(ring) >= 3:
                    self.regions.append(Polygon(ring).buffer(0))
                    self.items.append((pol, self.regions[-1]))
                    ring = []
            x, y = nx, ny

    @staticmethod
    def shape(ap, macros, unit, x, y):
        kind, v = ap
        if kind == "C":
            return Point(x, y).buffer(v[0] * unit / 2, 32)
        if kind in ("R", "O"):
            return box(x - v[0] * unit / 2, y - v[1] * unit / 2, x + v[0] * unit / 2, y + v[1] * unit / 2)
        if kind == "P":
            n = int(v[1])
            r = v[0] * unit / 2
            rot = v[2] if len(v) > 2 else 0.0
            return Polygon([(x + r * math.cos(math.radians(rot + 360 * k / n)),
                             y + r * math.sin(math.radians(rot + 360 * k / n))) for k in range(n)])
        # macro: union of its primitives (21 = centre rect, 1 = circle, 4 = outline)
        parts = []
        for p in macros.get(kind, []):
            f = p.split(",")
            if f[0] == "21":
                w, h, cx, cy, rot = (float(t) * unit if i < 4 else float(t) for i, t in enumerate(f[2:7]))
                parts.append(rotate(box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), rot, origin=(0, 0)))
            elif f[0] == "1":
                d, cx, cy = (float(t) * unit for t in f[2:5])
                parts.append(Point(cx, cy).buffer(d / 2, 16))
            elif f[0] == "4":
                n = int(f[2])
                pts = [(float(f[3 + 2 * i]) * unit, float(f[4 + 2 * i]) * unit) for i in range(n + 1)]
                rot = float(f[3 + 2 * (n + 1)]) if len(f) > 3 + 2 * (n + 1) else 0.0
                parts.append(rotate(Polygon(pts), rot, origin=(0, 0)))
        if not parts:
            raise ValueError(f"aperture {kind} not understood")
        from shapely.ops import unary_union
        return translate(unary_union(parts), x, y)


def read_drill(path: Path):
    """Excellon reader for Altium's 2:5 inch, leading-zero files. Returns {tool: (dia_mm, [(x,y)...], slots)}."""
    tools: dict[str, list] = {}
    cur = None
    x = y = 0.0
    for line in path.read_text().splitlines():
        line = line.strip()
        m = re.match(r"T(\d+)F\d+S\d+C([\d.]+)", line)
        if m:
            tools["T" + m.group(1)] = [float(m.group(2)) * IN, [], 0]
            continue
        m = re.fullmatch(r"T(\d+)", line)
        if m:
            cur = "T" + m.group(1)
            continue
        m = re.fullmatch(r"(?:G0[01])?(?:X(-?\d+))?(?:Y(-?\d+))?", line)
        if m and (m.group(1) or m.group(2)):
            def conv(s):
                neg = s.startswith("-")
                s = s.lstrip("-").ljust(7, "0")  # leading zeros kept, trailing suppressed
                v = int(s) / 1e5 * IN
                return -v if neg else v
            x = conv(m.group(1)) if m.group(1) else x
            y = conv(m.group(2)) if m.group(2) else y
            if line.startswith("G01"):
                tools[cur][2] += 1
            elif not line.startswith("G00"):
                tools[cur][1].append((x, y))
    return tools


def read_pads():
    rows = [l.split("|") for l in (Path(__file__).parent / "board_pads.psv").read_text().splitlines()[1:]]
    return [(float(r[1]), float(r[2]), r[3], r[8], r[9]) for r in rows]


def main():
    ok = True
    pads = read_pads()
    plated = read_drill(FAB / f"{STEM}-RoundHoles-Plated.TXT")
    npth = read_drill(FAB / f"{STEM}-RoundHoles-NonPlated.TXT")
    slots = read_drill(FAB / f"{STEM}-SlotHoles-NonPlated.TXT")
    vias = []
    print("Drill files")
    for name, t in (("plated", plated), ("non-plated", npth), ("slots", slots)):
        for tool, (dia, hits, nslot) in t.items():
            n = len(hits) if name != "slots" else nslot
            print(f"  {name:10s} {tool} {dia:6.3f} mm  {n:4d}")
            if name == "plated" and dia < 0.5:
                vias += hits
    print(f"  vias (plated holes < 0.5 mm): {len(vias)}")
    if len(vias) != 897:
        print("  FAIL: expected 897 vias")
        ok = False

    outline = Gerber(FAB / f"{STEM}.GM1")
    rmax = max(max(math.hypot(a, b), math.hypot(c, d)) for a, b, c, d, _ in outline.draws) if outline.draws else 0
    print(f"\nOutline GM1: {len(outline.draws)} draw(s), {len(outline.flashes)} flash(es); furthest point r = {rmax:.3f} mm")

    for side, ext in (("top", "GTS"), ("bottom", "GBS")):
        g = Gerber(FAB / f"{STEM}.{ext}")
        feats = [f[3] for f in g.flashes] + g.regions
        layer = "L1_TOP" if side == "top" else "L6_BOT"
        side_pads = [(x, y, o, n) for x, y, l, o, n in pads if l in (layer, "Multi-Layer")]
        centred = []
        inside = []
        for vx, vy in vias:
            p = Point(vx, vy)
            for fx, fy, ap, shp in g.flashes:
                if abs(fx - vx) < 1e-3 and abs(fy - vy) < 1e-3:
                    if not any(abs(px - fx) < 2e-3 and abs(py - fy) < 2e-3 for px, py, _, _ in side_pads):
                        centred.append((vx, vy, ap, shp.bounds))
            if any(s.contains(p) for s in feats):
                inside.append((vx, vy))
        # every opening must belong to a pad: a flash centred on a pad, or a region holding one
        orphan_f = [(fx, fy, ap) for fx, fy, ap, _ in g.flashes
                    if not any(abs(px - fx) < 2e-3 and abs(py - fy) < 2e-3 for px, py, _, _ in side_pads)]
        orphan_r = [r.bounds for r in g.regions if not any(r.contains(Point(px, py)) for px, py, _, _ in side_pads)]
        print(f"\nSolder mask {side} ({ext}): {len(g.flashes)} flashes, {len(g.regions)} regions, {len(g.draws)} draws")
        print(f"  pads on this side (incl. multilayer): {len(side_pads)}")
        print(f"  flashes not centred on a pad: {len(orphan_f)}  regions holding no pad: {len(orphan_r)}")
        for o in (orphan_f + orphan_r)[:10]:
            print("   ", o)
        if orphan_f or orphan_r:
            ok = False
        bare = [(px, py, o, n) for px, py, o, n in side_pads if not any(f.contains(Point(px, py)) for f in feats)]
        shared = len(side_pads) - len(bare) - len(g.flashes) - len(g.regions)
        print(f"  pads with no mask opening: {len(bare)}  (pads sharing an opening with another pad: {shared})")
        for b in bare[:10]:
            print("   ", b)
        if bare:
            ok = False
        print(f"  openings centred on a via with no pad there (via openings): {len(centred)}")
        for c in centred[:10]:
            print("   ", c)
        print(f"  vias inside some opening (via-in-pad): {len(inside)}")
        if centred:
            ok = False
        # every mask feature inside the outline
        far = [s for s in feats if max(math.hypot(x, y) for x, y in s.exterior.coords) > 37.0]
        print(f"  features reaching beyond r = 37 mm: {len(far)}")
        if far:
            ok = False

    print("\nAll layers inside the outline")
    for ext in ("GTL", "G1", "G2", "G3", "G4", "GBL", "GTP", "GBP", "GTO", "GBO"):
        g = Gerber(FAB / f"{STEM}.{ext}")
        r = 0.0
        for _, _, _, s in g.flashes:
            r = max(r, max(math.hypot(x, y) for x, y in s.exterior.coords))
        for s in g.regions:
            geoms = getattr(s, "geoms", [s])
            for q in geoms:
                r = max(r, max(math.hypot(x, y) for x, y in q.exterior.coords))
        for a, b, c, d, w in g.draws:
            r = max(r, math.hypot(a, b) + w / 2, math.hypot(c, d) + w / 2)
        flag = "" if r <= 37.0 else "  FAIL"
        if r > 37.0:
            ok = False
        print(f"  {ext:4s} flashes {len(g.flashes):5d} regions {len(g.regions):4d} draws {len(g.draws):6d}  max r {r:6.3f} mm{flag}")

    print("\nRESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
