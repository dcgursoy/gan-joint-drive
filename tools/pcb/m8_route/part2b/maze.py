"""Small rule-aware maze router over the strip_plan geometry model (mm).
Grid A* on L1/L3/L6 with 8-direction moves and vias. For each net the free space is computed from the
objects of other nets inflated by (rule gap + half the new copper's width), using stub_plan.gap_needed.
Inner-layer copper and vias keep 0.15 mm from the cable-side zone keep-outs (L2-L6)."""
import heapq, math, os
import numpy as np
import shapely
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union

LAYERS = ["L1", "L3", "L6"]
SQ2 = math.sqrt(2)
DIRS = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, SQ2), (1, -1, SQ2), (-1, 1, SQ2), (-1, -1, SQ2)]


class Grid:
    def __init__(self, bbox, res=0.05):
        self.x0, self.y0, self.x1, self.y1 = bbox
        self.res = res
        self.nx = int(round((self.x1 - self.x0) / res)) + 1
        self.ny = int(round((self.y1 - self.y0) / res)) + 1
        xs = self.x0 + np.arange(self.nx) * res
        ys = self.y0 + np.arange(self.ny) * res
        self.X, self.Y = np.meshgrid(xs, ys, indexing="ij")

    def pt(self, i, j):
        return (self.x0 + i * self.res, self.y0 + j * self.res)

    def idx(self, x, y):
        return (int(round((x - self.x0) / self.res)), int(round((y - self.y0) / self.res)))

    def mask(self, geom):
        if geom is None or geom.is_empty:
            return np.zeros((self.nx, self.ny), bool)
        return shapely.contains_xy(geom, self.X, self.Y) | shapely.intersects_xy(geom.boundary, self.X, self.Y)


def blocked_masks(grid, objs, zones, gap_fn, net, w, via_d, layers=LAYERS, allowed_layers=None, extra_block=None):
    """Per layer: cells where a track of width w on net may NOT run; plus cells where a via may NOT sit."""
    allowed_layers = allowed_layers or layers
    probe = ("track", set(), net, "", None, "")
    region = box(grid.x0 - 3, grid.y0 - 3, grid.x1 + 3, grid.y1 + 3)
    trk_block, via_block = {}, None
    per_layer_t = {L: [] for L in layers}
    per_layer_v = {L: [] for L in layers}
    for o in objs:
        if o[2] == net and net:
            continue
        g = o[4]
        if not g.intersects(region):
            continue
        gp = gap_fn(o, probe) + 0.01      # margin: grid rounding must not land copper exactly on the limit
        for L in o[1]:
            if L in per_layer_t:
                if o[0] != "pour_v":
                    per_layer_t[L].append(g.buffer(gp + w / 2, 8))
                if o[0] != "pour_t":
                    per_layer_v[L].append(g.buffer(gp + via_d / 2, 8))
    for L in layers:
        geoms = per_layer_t[L]
        if L != "L1":
            geoms = geoms + [z.buffer(0.15 + w / 2, 8) for z in zones]
        if extra_block and L in extra_block:
            geoms = geoms + [extra_block[L]]
        m = grid.mask(unary_union(geoms)) if geoms else np.zeros((grid.nx, grid.ny), bool)
        if L not in allowed_layers:
            m[:] = True
        trk_block[L] = m
    vg = [g for L in layers for g in per_layer_v[L]] + [z.buffer(0.15 + via_d / 2, 8) for z in zones]
    # hole to hole (0.25 mm between drill edges) against every via, same net included
    h_new = 0.3 if via_d >= 0.55 else (0.25 if via_d >= 0.5 else 0.2)
    for o in objs:
        if o[0] == "via" and o[4].intersects(region):
            d_o = 2 * math.sqrt(o[4].area / math.pi)
            h_o = 0.3 if d_o >= 0.545 else (0.25 if d_o >= 0.495 else 0.2)
            vg.append(o[4].centroid.buffer(0.26 + h_o / 2 + h_new / 2, 16))
    via_block = grid.mask(unary_union(vg))
    return trk_block, via_block


def astar(grid, trk_block, via_block, sources, target_mask, via_cost=2.5, layers=LAYERS, turn_cost=0.15):
    """sources: list of (layer, i, j). target_mask: dict layer -> bool array. Returns [(layer, i, j), ...]."""
    nl = len(layers)
    INF = 1e18
    # per-layer step-cost factor, e.g. LAYER_COST="L5:4" keeps plane-layer hops short (default 1 everywhere)
    _lc = dict((kv.split(":")[0], float(kv.split(":")[1])) for kv in os.environ.get("LAYER_COST", "").split(",") if ":" in kv)
    lcost = [_lc.get(L, 1.0) for L in layers]
    dist = np.full((nl, grid.nx, grid.ny), INF)
    prev = {}
    h = []
    tcells = [(li, *np.argwhere(target_mask[L]).mean(axis=0)) for li, L in enumerate(layers) if target_mask[L].any()]
    if not tcells:
        return None
    tx = np.mean([t[1] for t in tcells]); ty = np.mean([t[2] for t in tcells])

    def heur(i, j):
        return math.hypot(i - tx, j - ty) * grid.res * 0.9

    for s in sources:                     # (L, i, j) or (L, i, j, start_cost)
        L, i, j = s[:3]
        c0 = s[3] if len(s) > 3 else 0.0
        li = layers.index(L)
        if trk_block[L][i, j] or c0 >= dist[li, i, j]:
            continue
        dist[li, i, j] = c0
        heapq.heappush(h, (c0 + heur(i, j), c0, li, i, j, -1))
    while h:
        f, d, li, i, j, pdir = heapq.heappop(h)
        if d > dist[li, i, j]:
            continue
        L = layers[li]
        if target_mask[L][i, j]:
            path = [(L, i, j)]
            key = (li, i, j)
            while key in prev:
                key = prev[key]
                path.append((layers[key[0]], key[1], key[2]))
            return path[::-1]
        for k, (di, dj, c) in enumerate(DIRS):
            ni, nj = i + di, j + dj
            if ni < 0 or nj < 0 or ni >= grid.nx or nj >= grid.ny or trk_block[L][ni, nj]:
                continue
            nd = d + c * grid.res * lcost[li] + (turn_cost if (pdir >= 0 and pdir != k) else 0.0)
            if nd < dist[li, ni, nj]:
                dist[li, ni, nj] = nd
                prev[(li, ni, nj)] = (li, i, j)
                heapq.heappush(h, (nd + heur(ni, nj), nd, li, ni, nj, k))
        if not via_block[i, j]:
            for lj, L2 in enumerate(layers):
                if lj == li or trk_block[L2][i, j]:
                    continue
                nd = d + via_cost
                if nd < dist[lj, i, j]:
                    dist[lj, i, j] = nd
                    prev[(lj, i, j)] = (li, i, j)
                    heapq.heappush(h, (nd + heur(i, j), nd, lj, i, j, -1))
    return None


def simplify(grid, path):
    """Grid path -> list of ('trk', layer, [pts]) and ('via', x, y), collinear points merged."""
    out = []
    cur_layer, pts, last_dir = None, [], None
    for k, (L, i, j) in enumerate(path):
        p = grid.pt(i, j)
        if L != cur_layer:
            if cur_layer is not None:
                if len(pts) > 1:
                    out.append(("trk", cur_layer, pts))
                out.append(("via", p[0], p[1]))
            cur_layer, pts, last_dir = L, [p], None
            continue
        d = (round((p[0] - pts[-1][0]) / grid.res), round((p[1] - pts[-1][1]) / grid.res))
        if last_dir is not None and d == last_dir and len(pts) > 1:
            pts[-1] = p
        else:
            pts.append(p)
        last_dir = d
    if len(pts) > 1:
        out.append(("trk", cur_layer, pts))
    return [(o[0], o[1], [(round(x, 4), round(y, 4)) for x, y in o[2]]) if o[0] == "trk" else (o[0], round(o[1], 4), round(o[2], 4)) for o in out]
