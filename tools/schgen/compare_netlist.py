"""Compare Altium's compiled (flattened) netlist with the generator's intent.

Run from tools/schgen after compiling in Altium and dumping the flattened nets to
C:/Users/Public/altium_mcp/flat_nets.txt ('name|REF.pin REF.pin ...' per line).
Expected nets: power nets and port nets are global across sheets, every other
net is local to its sheet. Pins on no-connect (None) are expected to be alone.
Prints differences; exit code 1 when the netlists differ.
"""

import importlib
import sys
from pathlib import Path

from build_sheets import ALL

FLAT = Path(r"C:\Users\Public\altium_mcp\flat_nets.txt")


def expected():
    groups = {}
    for name in ALL:
        if name == "sheet_00_top":
            continue
        mod = importlib.import_module(name)
        s = mod.build()
        glob = set(s.power_nets) | set(s.port_nets)
        # stacked pins (same electrical end on one part) join the keyed pin's net
        stacked = {}
        for pt in s.parts:
            ends = {}
            for pin in pt.sym.pins:
                for p, x, y, _ in pt.pin_ends(pin.number):
                    ends.setdefault((x, y), set()).add(f"{pt.ref}.{p.number}")
            for grp in ends.values():
                for q in grp:
                    stacked[q] = grp
        for net, pins in s.nets().items():
            key = net if net in glob else f"{name}:{net}"
            for q in pins:
                groups.setdefault(key, set()).update(stacked.get(q, {q}))
    return groups


def actual():
    out = []
    for line in FLAT.read_text(encoding="utf-8", errors="replace").splitlines():
        if "|" not in line:
            continue
        name, pins = line.split("|", 1)
        out.append((name, set(pins.split())))
    return out


def main():
    exp = expected()
    act = actual()
    by_pin = {}
    for name, pins in act:
        for p in pins:
            by_pin[p] = (name, frozenset(pins))
    bad = 0
    for key, pins in sorted(exp.items()):
        found = {by_pin.get(p, ("<missing>", frozenset()))[1] for p in pins}
        if len(found) != 1 or next(iter(found)) != frozenset(pins):
            bad += 1
            names = sorted({by_pin.get(p, ("<missing>",))[0] for p in pins})
            extra = set().union(*found) - pins
            print(f"MISMATCH {key}: expected {len(pins)} pins, Altium nets {names}, "
                  f"extra pins {sorted(extra)[:8]}")
    exp_pins = set().union(*exp.values())
    stray = [(n, sorted(p)) for n, p in act if p and not p & exp_pins and len(p) > 1]
    for n, p in stray:
        bad += 1
        print(f"UNEXPECTED net {n}: {p}")
    empty = [n for n, p in act if not p]
    print(f"{len(exp)} expected nets, {len(act)} Altium nets ({len(empty)} without pins: {empty[:10]}), "
          f"{bad} differences")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
