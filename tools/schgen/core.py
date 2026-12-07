"""Schematic-as-code core: symbols, parts and drawing operations for Altium.

How the pieces fit:
  * A Symbol knows, for each pin, where the pin's electrical end sits relative
    to the symbol origin and which way the pin points (L, R, U, D). Symbols are
    written to a spec file for the Altium MCP tool create_symbols_batch.
  * A Part is a placed symbol: designator, position, rotation, value,
    parameters, and the net on each pin.
  * Sheet.ops() turns parts into edit_schematic operations. Every connected
    pin gets a short stub in the direction the pin points. At the stub end
    there is either a power port (rails and ground, global across sheets), a
    port (signals that leave the sheet, matched to the sheet entries on the
    top sheet), or a net label (signals local to the sheet).

Altium facts this relies on (checked on this machine, 2026-12-06):
  * A pin's electrical end is its body-side location plus its length in the
    pin's direction (create_schematic_symbol takes the body-side location).
  * Rotation is counter-clockwise in 90 degree steps about the part origin
    (verified with get_schematic_pins: CAP at rotation 90 puts pin 1 below).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field

GRID = 100  # mil
TP_SYMBOL = []  # set by symbols_generic (the test-pad symbol used by Sheet.tp_on)

DIRS = {"R": (1, 0), "U": (0, 1), "L": (-1, 0), "D": (0, -1)}
ROT_CCW = {"R": "U", "U": "L", "L": "D", "D": "R"}
ALTIUM_PIN_ORIENT = {"R": "eRotate0", "U": "eRotate90", "L": "eRotate180", "D": "eRotate270"}
PORT_ORIENT = {"R": 0, "U": 1, "L": 2, "D": 3}

# pin electrical type names accepted by create_symbols_batch
ETYPE = {
    "Input": "eElectricInput",
    "Output": "eElectricOutput",
    "IO": "eElectricIO",
    "Passive": "eElectricPassive",
    "Power": "eElectricPower",
    "OpenCollector": "eElectricOpenCollector",
    "HiZ": "eElectricHiZ",
}


@dataclass
class Pin:
    number: str
    name: str
    etype: str  # key of ETYPE
    body_x: int  # where the pin meets the body
    body_y: int
    direction: str  # L, R, U, D: the way the pin points away from the body
    length: int = 200
    show_name: bool = True
    show_number: bool = True
    part: int = 1

    @property
    def end(self):
        dx, dy = DIRS[self.direction]
        return self.body_x + dx * self.length, self.body_y + dy * self.length


@dataclass
class Symbol:
    name: str
    description: str
    designator: str  # e.g. "U?"
    pins: list[Pin]
    graphics: list[str] = field(default_factory=list)
    part_count: int = 1
    comment: str = "=Value"

    def spec_lines(self):
        out = [f"SYMBOL|{self.name}|{self.description}|{self.part_count}"]
        for p in self.pins:
            out.append(
                "PIN|{}|{}|{}|{}|{}|{}|{}|{}|{}|{}".format(
                    p.number, p.name, ETYPE[p.etype], ALTIUM_PIN_ORIENT[p.direction],
                    p.body_x, p.body_y, p.part, p.length, int(p.show_name), int(p.show_number)))
        out += [f"GRAPHIC|{g}" for g in self.graphics]
        out.append(f"DESIGNATOR|{self.designator}")
        out.append(f"COMMENT|{self.comment}|1")
        out.append("SYMPARAM|Value|?|0")
        return out

    def pin(self, key: str) -> list[Pin]:
        """Pins by number, or by name when no number matches (may be several)."""
        hits = [p for p in self.pins if p.number == key]
        return hits or [p for p in self.pins if p.name == key]


def ic_symbol(name, description, designator, left, right, top=(), bottom=(), width=1600,
              pin_len=200, part_count=1, extra_graphics=()):
    """Rectangle IC symbol. Each side is a list of (number, name, etype) or None
    for a gap. Origin at the body's top-left corner; pins 100 mil apart, the
    first one 100 mil inside the corner."""
    pins = []
    n_rows = max(len(left), len(right))
    height = (n_rows + 1) * GRID
    for i, item in enumerate(left):
        if item:
            pins.append(Pin(item[0], item[1], item[2], 0, -(i + 1) * GRID, "L", pin_len))
    for i, item in enumerate(right):
        if item:
            pins.append(Pin(item[0], item[1], item[2], width, -(i + 1) * GRID, "R", pin_len))
    for i, item in enumerate(top):
        if item:
            pins.append(Pin(item[0], item[1], item[2], (i + 1) * GRID, 0, "U", pin_len))
    for i, item in enumerate(bottom):
        if item:
            pins.append(Pin(item[0], item[1], item[2], (i + 1) * GRID, -height, "D", pin_len))
    graphics = [f"rectangle|1|1|0|0|0|{width}|{-height}"] + list(extra_graphics)
    return Symbol(name, description, designator, pins, graphics, part_count)


def rotate(x, y, rot):
    for _ in range((rot // 90) % 4):
        x, y = -y, x
    return x, y


def rotate_dir(d, rot):
    for _ in range((rot // 90) % 4):
        d = ROT_CCW[d]
    return d


@dataclass
class Part:
    ref: str
    sym: Symbol
    x: int
    y: int
    rot: int = 0
    value: str = ""
    params: dict = field(default_factory=dict)
    nets: dict = field(default_factory=dict)  # pin number or name -> net
    stub: int = 200  # stub length for this part's pins

    def pin_ends(self, key):
        """Absolute electrical end and outward direction of each pin matching key."""
        out = []
        for p in self.sym.pin(key):
            ex, ey = p.end
            rx, ry = rotate(ex, ey, self.rot)
            out.append((p, self.x + rx, self.y + ry, rotate_dir(p.direction, self.rot)))
        if not out:
            raise KeyError(f"{self.ref}: no pin {key!r} in symbol {self.sym.name}")
        return out


class Sheet:
    def __init__(self, path, power_nets, port_nets=(), port_io=None):
        self.path = path
        self.parts: list[Part] = []
        self.power_nets = power_nets  # net -> (style, show_name)
        self.port_nets = set(port_nets)
        self.port_io = port_io or {}
        self.extra_ops = []
        self.notes = []
        self.port_rows = []  # (net, x, y, d): a port in free space, joined to a label by a wire
        self.labels = []  # (net, x, y, d): label, port or power port at the end of a drawn wire
        self.texts = []  # (x, y, text): sheet notes

    # ---- explicit wiring: pins whose net starts with '~' get no stub; draw them here ----
    def part(self, ref):
        return next(p for p in self.parts if p.ref == ref)

    def end(self, ref, key):
        """Electrical end (x, y) of a pin of a placed part."""
        _, x, y, _ = self.part(ref).pin_ends(key)[0]
        return x, y

    def wire(self, *pts):
        """Orthogonal polyline through the points (pin ends or (x, y) tuples)."""
        for a, b in zip(pts, pts[1:]):
            if a[0] != b[0] and a[1] != b[1]:
                raise ValueError(f"diagonal wire {a} -> {b}")
            self.extra_ops.append({"op": "add_wire", "points": [list(a), list(b)]})

    def junction(self, x, y):
        self.extra_ops.append({"op": "add_junction", "x": x, "y": y})

    def label(self, net, x, y, d):
        """Net label (or the sheet's port, or a power port) at a wire end; d is the
        direction the wire leaves in, as for a pin stub."""
        self.labels.append((net, x, y, d))

    def tap(self, net, x, y, d, length=200):
        """Junction on a drawn wire at (x, y), a short wire in direction d and a label."""
        dx, dy = DIRS[d]
        ex, ey = x + dx * length, y + dy * length
        self.wire((x, y), (ex, ey))
        self.junction(x, y)
        self.label(net, ex, ey, d)

    def text(self, x, y, s):
        self.texts.append((x, y, s))

    def vchain(self, x, y_top, specs, nets, pitch=600, tap="R", tap_len=300):
        """Two-pin parts stacked at x (rotation 90: pin 2 on top), the first centred at
        y_top, then every `pitch` mil down. nets: top net, the net of each node between
        two parts, bottom net. The top and bottom nets get ordinary stubs. Each node is
        drawn as wire; with tap set it also gets a junction, a short wire and its label.
        Returns [(net, x, y)] of the nodes for further wiring."""
        ys = [y_top - pitch * i for i in range(len(specs))]
        for i, (sp, y) in enumerate(zip(specs, ys)):
            top = nets[i] if i == 0 else "~" + nets[i]
            bottom = nets[i + 1] if i == len(specs) - 1 else "~" + nets[i + 1]
            self.add(Part(sp["ref"], sp["sym"], x, y, 90, sp["value"], sp["params"],
                          {"2": top, "1": bottom}, stub=100))
        nodes = []
        for i in range(len(specs) - 1):
            node = (ys[i] + ys[i + 1]) // 2
            self.wire((x, ys[i] - 200), (x, node))
            self.wire((x, node), (x, ys[i + 1] + 200))
            if tap:
                self.tap(nets[i + 1], x, node, tap, tap_len)
            nodes.append((nets[i + 1], x, node))
        return nodes

    def tp_on(self, ref, x, y_rail, net, desc="Test pad 1.0 mm"):
        """Test pad standing above a horizontal wire at (x, y_rail), with a junction."""
        self.add(Part(ref, TP_SYMBOL[0], x, y_rail + 300, 0, "TP", {"Description": desc}, {"1": "~" + net}))
        self.wire((x, y_rail + 200), (x, y_rail))
        self.junction(x, y_rail)

    def port_row(self, nets, x, y, d="L", pitch=200):
        """A column of ports at x, starting at y and stepping down by pitch. Each is a
        200 mil wire with the net label on the inner end and the port on the outer end
        (d is the side the port points to)."""
        for i, net in enumerate(nets):
            self.port_rows.append((net, x, y - i * pitch, d))

    def add(self, part: Part):
        self.parts.append(part)
        return part

    def ops(self, library):
        self._ported = set()
        self._port_w = 100 * (max((len(n) for n in self.port_nets), default=4) // 2 + 3)
        # Altium does not join a port to a net label of the same name on its sheet, so a
        # port net terminated more than once gets its port on a wire that also carries
        # the net label (see terminate). Port rows already pair a port with a label.
        uses = {}
        for pt in self.parts:
            for key, net in pt.nets.items():
                if net and not net.startswith(("=", "~")) and net in self.port_nets:
                    uses[net] = uses.get(net, 0) + len(pt.pin_ends(key))
        for net, *_ in self.labels:
            if net in self.port_nets:
                uses[net] = uses.get(net, 0) + 1
        in_rows = {n for n, *_ in self.port_rows}
        self._multi = {n for n, k in uses.items() if k > 1 and n not in in_rows}
        ops = []
        for net, x, y, d in self.port_rows:
            dx, dy = DIRS[d]
            ex, ey = x + dx * 200, y + dy * 200
            ops.append({"op": "add_wire", "points": [[x, y], [ex, ey]]})
            back = {"L": "R", "R": "L", "U": "D", "D": "U"}[d]
            ops += self.terminate(net, ex, ey, d)          # the port (first occurrence)
            ops += self.terminate(net, x, y, back)         # the label on the inner end
        for pt in self.parts:
            ops.append({"op": "place_component", "library": library, "symbol": pt.sym.name,
                        "designator": pt.ref, "x": pt.x, "y": pt.y, "rotation": pt.rot,
                        "comment": pt.value})
            if pt.value:
                ops.append({"op": "set_parameter", "designator": pt.ref, "name": "Value",
                            "value": pt.value, "visible": False})
            for k, v in pt.params.items():
                ops.append({"op": "set_parameter", "designator": pt.ref, "name": k,
                            "value": v, "visible": False})
        seen = set()
        for pt in self.parts:
            groups = {}  # (net, dir, line coordinate) -> stub ends, for power pins side by side
            for key, net in pt.nets.items():
                for pin, x, y, d in pt.pin_ends(key):
                    if (x, y) in seen:
                        continue  # stacked pins share one stub
                    seen.add((x, y))
                    if net is None:
                        ops.append({"op": "add_no_erc", "x": x, "y": y})
                        continue
                    if net.startswith(("=", "~")):
                        continue  # '=': joined by placement; '~': joined by a drawn wire
                    dx, dy = DIRS[d]
                    sx, sy = x + dx * pt.stub, y + dy * pt.stub
                    ops.append({"op": "add_wire", "points": [[x, y], [sx, sy]]})
                    if net in self.power_nets:
                        line = sx if d in ("L", "R") else sy
                        groups.setdefault((net, d, line), []).append((sx, sy))
                    else:
                        ops += self.terminate(net, sx, sy, d)
            for (net, d, _), ends in groups.items():
                ops += self.power_group(net, d, ends)
        for net, x, y, d in self.labels:
            ops += self.terminate(net, x, y, d)
        ops += [{"op": "add_text", "x": x, "y": y, "text": t} for x, y, t in self.texts]
        ops += self.extra_ops
        return ops + self.name_wired_nets(ops)

    def name_wired_nets(self, ops):
        """Net labels for nets joined only by drawn wires ('~NET' on every pin, no label,
        port or power port on the sheet). Without one Altium auto-names the net
        (NetQ101_1) and the board's net classes miss it (found at the Phase 4 netlist
        import: GH_x, GL_x, SW5, BRAKE_SW, ...). The label sits on the longest drawn wire
        that touches one of the net's pins, at its middle snapped to the 100 mil grid."""
        named = {n for n, *_ in self.labels}
        wired = {}
        for pt in self.parts:
            for key, net in pt.nets.items():
                if not net:
                    continue
                if net.startswith("~"):
                    for _, x, y, _ in pt.pin_ends(key):
                        wired.setdefault(net[1:], set()).add((x, y))
                else:
                    named.add(net.lstrip("="))
        wires = [tuple(map(tuple, o["points"])) for o in ops if o["op"] == "add_wire"]
        out = []
        for net, ends in sorted(wired.items()):
            if net in named:
                continue
            segs = [(a, b) for a, b in wires if a in ends or b in ends]
            if not segs:
                continue
            a, b = max(segs, key=lambda s: abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]))
            horiz = a[1] == b[1]
            if horiz:
                lo, hi = sorted((a[0], b[0]))
                x, y = min(max(round((lo + hi) / 2 / GRID) * GRID, lo), hi), a[1]
            else:
                lo, hi = sorted((a[1], b[1]))
                x, y = a[0], min(max(round((lo + hi) / 2 / GRID) * GRID, lo), hi)
            out.append({"op": "add_net_label", "x": x, "y": y, "text": net,
                        "orientation": 0 if horiz else 1, "justification": 0})
        return out

    def power_group(self, net, d, ends):
        """One power port for pins of the same net side by side on one part.

        Stub ends 100 mil apart are joined by a wire along the stub-end line;
        runs separated by a gap get their own port."""
        ops = []
        horiz = d in ("L", "R")  # stubs horizontal -> ends stacked vertically
        ends = sorted(set(ends), key=lambda p: p[1] if horiz else p[0])
        runs, cur = [], [ends[0]]
        for p in ends[1:]:
            prev = cur[-1]
            gap = abs(p[1] - prev[1]) if horiz else abs(p[0] - prev[0])
            if gap <= GRID:
                cur.append(p)
            else:
                runs.append(cur)
                cur = [p]
        runs.append(cur)
        for run in runs:
            if len(run) == 1:
                ops += self.terminate(net, run[0][0], run[0][1], d)
                continue
            a, b = run[0], run[-1]
            ops.append({"op": "add_wire", "points": [list(a), list(b)]})
            for p in run[1:-1]:
                ops.append({"op": "add_junction", "x": p[0], "y": p[1]})
            ground = self.power_nets[net] == "power_ground"
            if horiz:  # bus runs vertically: ground hangs below, rails stand above
                end = a if ground else b
                tip = (end[0], end[1] - GRID) if ground else (end[0], end[1] + GRID)
                ops.append({"op": "add_wire", "points": [list(end), list(tip)]})
                ops.append({"op": "add_junction", "x": end[0], "y": end[1]})
                ops += self.terminate(net, tip[0], tip[1], "D" if ground else "U")
            else:  # bus runs horizontally: port at the end in the stub direction
                ops += self.terminate(net, b[0], b[1], d)
        return ops

    def terminate(self, net, x, y, d):
        if net in self.power_nets:
            style = self.power_nets[net]
            return [{"op": "add_power_port", "x": x, "y": y, "text": net, "style": style,
                     "orientation": PORT_ORIENT[d], "show_net_name": style != "power_ground"}]
        if net in self.port_nets and net not in self._ported:
            self._ported.add(net)  # one port per net; other pins of the net get net labels
            width = self._port_w  # same width for every port on the sheet
            io = self.port_io.get(net, "unspecified")
            if net in getattr(self, "_multi", ()):
                # label on the stub end, then a wire long enough for its text, then the port
                ext = 100 * (len(net) // 2 + 2)
                dx, dy = DIRS[d]
                ex, ey = x + dx * ext, y + dy * ext
                just = {"R": 0, "L": 2, "U": 0, "D": 2}[d]
                ops = [{"op": "add_net_label", "x": x, "y": y, "text": net,
                        "orientation": 0 if d in ("L", "R") else 1, "justification": just},
                       {"op": "add_wire", "points": [[x, y], [ex, ey]]}]
                self._multi = self._multi - {net}
                self._ported.discard(net)
                ops += self.terminate(net, ex, ey, d)  # now a plain port at the far end
                self._ported.add(net)
                return ops
            if d == "R":
                return [{"op": "add_port", "x": x, "y": y, "name": net, "io_type": io,
                         "style": "right", "width": width}]
            if d == "L":
                return [{"op": "add_port", "x": x - width, "y": y, "name": net, "io_type": io,
                         "style": "left", "width": width}]
            if d == "U":
                return [{"op": "add_port", "x": x, "y": y, "name": net, "io_type": io,
                         "style": "top", "width": width}]
            return [{"op": "add_port", "x": x, "y": y - width, "name": net, "io_type": io,
                     "style": "bottom", "width": width}]
        # net label at the stub end, text reading outward like a port
        if d in ("L", "R"):
            return [{"op": "add_net_label", "x": x, "y": y, "text": net, "orientation": 0,
                     "justification": 5 if d == "L" else 3}]
        return [{"op": "add_net_label", "x": x, "y": y, "text": net, "orientation": 1,
                 "justification": 3 if d == "U" else 5}]

    def nets(self):
        """Net -> list of 'REF.pin' for the netlist review."""
        out = {}
        for pt in self.parts:
            for key, net in pt.nets.items():
                if net is None:
                    continue
                for p, *_ in pt.pin_ends(key):
                    out.setdefault(net.lstrip("=~"), []).append(f"{pt.ref}.{p.number}")
        return out

    def check_direct(self):
        """Pins joined by placement ('=NET') must really share their electrical end."""
        ends = {}
        for pt in self.parts:
            for key, net in pt.nets.items():
                if net and net.startswith("="):
                    for p, x, y, d in pt.pin_ends(key):
                        ends.setdefault(net, set()).add((x, y))
        return {n: e for n, e in ends.items() if len(e) != 1}


def write_spec(symbols, library_path, path):
    lines = [f"LIBRARY|{library_path}"]
    for s in symbols:
        lines += s.spec_lines()
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def write_ops(ops, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(ops, f, separators=(",", ":"))


def check_wiring(sheet, library="LIB"):
    """Connectivity check of the drawn sheet, independent of Altium.

    Points joined by wires (an end touching another wire anywhere along it joins it,
    as Altium does) form groups. Each group may carry one net only: pins, labels,
    ports and power ports in it must agree. Every connected pin must reach a wire,
    a label or a port. Returns a list of problems (empty when clean)."""
    ops = sheet.ops(library)
    segs, named = [], []  # named: (x, y, net)
    kind = {}  # (x, y, net) -> 'label' | 'port' | 'power'
    for o in ops:
        k = o["op"]
        if k == "add_wire":
            (x1, y1), (x2, y2) = o["points"]
            segs.append((x1, y1, x2, y2))
        elif k == "add_net_label":
            named.append((o["x"], o["y"], o["text"]))
            kind[named[-1]] = "label"
        elif k == "add_power_port":
            named.append((o["x"], o["y"], o["text"]))
            kind[named[-1]] = "power"
        elif k == "add_port":
            w = o["width"]
            if o["style"] in ("left", "right"):
                ends = [(o["x"], o["y"], o["name"]), (o["x"] + w, o["y"], o["name"])]
            else:
                ends = [(o["x"], o["y"], o["name"]), (o["x"], o["y"] + w, o["name"])]
            named += ends
            for e in ends:
                kind[e] = "port"
    pins = []  # (x, y, net, 'REF.pin')
    for pt in sheet.parts:
        for key, net in pt.nets.items():
            for p, x, y, d in pt.pin_ends(key):
                pins.append((x, y, None if net is None else net.lstrip("=~"), f"{pt.ref}.{p.number}"))
    parent = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        parent[find(a)] = find(b)

    def on(seg, x, y):
        x1, y1, x2, y2 = seg
        return (min(x1, x2) <= x <= max(x1, x2)) and (min(y1, y2) <= y <= max(y1, y2)) and \
            ((x1 == x2 == x) or (y1 == y2 == y))

    points = {(x, y) for x, y, *_ in pins} | {(x, y) for x, y, _ in named}
    for x1, y1, x2, y2 in segs:
        points |= {(x1, y1), (x2, y2)}
    for i, sg in enumerate(segs):
        union(("s", i), (sg[0], sg[1]))
        union(("s", i), (sg[2], sg[3]))
        for pnt in points:
            if on(sg, *pnt):
                union(("s", i), pnt)
    groups = {}
    for x, y, net, who in pins:
        if net is None:
            continue
        groups.setdefault(find((x, y)), set()).add((net, who))
    for x, y, net in named:
        groups.setdefault(find((x, y)), set()).add((net, "label"))
    problems = []
    # Altium joins labels to labels and ports to ports by name, but not a port to a
    # label: a net with both needs at least one wire group holding a label and a port.
    by_net = {}
    for (x, y, net), kd in kind.items():
        if kd in ("label", "port"):
            by_net.setdefault(net, {}).setdefault(find((x, y)), set()).add(kd)
    for net, gs in by_net.items():
        has_label = any("label" in v for v in gs.values())
        has_port = any("port" in v for v in gs.values())
        if has_label and has_port and not any(v == {"label", "port"} for v in gs.values()):
            problems.append(f"split: net {net} has ports and labels in different wire groups")
    for g, items in groups.items():
        nets = {n for n, _ in items}
        if len(nets) > 1:
            problems.append(f"short: {sorted(items)}")
    touched = {find(p) for sg in segs for p in [(sg[0], sg[1])]} | {find((x, y)) for x, y, _ in named}
    for x, y, net, who in pins:
        if net is not None and find((x, y)) not in touched:
            # a pin with no wire, label or port: only fine when another pin sits on it ('=')
            mates = [w for (px, py, n, w) in pins if (px, py) == (x, y) and w != who]
            if not mates:
                problems.append(f"open: {who} ({net}) reaches nothing")
    return problems


def textfix_ops(module_name):
    """Positions for part texts (designator, comment, parameters) from
    textfix/<module>.json: a list of {ref, param, x, y, orient, just}, usually
    taken from check_schematic's suggestions. Applied after every part is placed."""
    from pathlib import Path
    f = Path(__file__).with_name("textfix") / f"{module_name}.json"
    if not f.exists():
        return []
    return [{"op": "text_pos", **e} for e in json.loads(f.read_text(encoding="utf-8"))]
