"""Check that the board's GJD_ rules are exactly what rules.py generates.

1. In Altium, run tools/pcb/dump_rules.pas (run_altium_script, snapshot=[]).
   It writes tools/pcb/board_rules.tsv.
2. Run from the project folder:  uv run tools/pcb/check_rules.py

For every rule in rules.RULES it checks:
  * the rule exists on the board and is enabled;
  * scope 1 and scope 2 match the generator's text;
  * its priority equals its rank within its kind. The generator adds rules
    from least to most specific, and a rule added by script becomes priority 1
    of its kind, so the last rule of a kind must be priority 1.
It also reports GJD_ rules on the board that the generator does not know.
Exit code 0 means no differences.
"""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_rules():
    spec = importlib.util.spec_from_file_location("rules", HERE / "rules.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.RULES


def expected():
    by_kind = {}
    for r in load_rules():
        by_kind.setdefault(r[1], []).append(r)
    out = {}
    for rules in by_kind.values():
        for i, r in enumerate(rules):
            out[r[0]] = {"s1": r[2], "s2": r[3], "prio": len(rules) - i}
    return out


def board(path):
    out = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        name, prio, s1, s2, en = line.split("\t")
        out[name] = {"prio": int(prio), "s1": s1, "s2": s2, "en": en}
    return out


def main():
    exp, got = expected(), board(HERE / "board_rules.tsv")
    diffs = []
    for name, e in exp.items():
        b = got.get(name)
        if b is None:
            diffs.append(f"missing on the board: {name}")
            continue
        if b["en"] != "1":
            diffs.append(f"{name}: disabled")
        if b["s1"] != e["s1"]:
            diffs.append(f"{name}: scope 1 {b['s1']!r}, expected {e['s1']!r}")
        if e["s2"] and b["s2"] != e["s2"]:
            diffs.append(f"{name}: scope 2 {b['s2']!r}, expected {e['s2']!r}")
        if b["prio"] != e["prio"]:
            diffs.append(f"{name}: priority {b['prio']}, expected {e['prio']}")
    diffs += [f"on the board but not generated: {n}" for n in got if n not in exp]
    for d in diffs:
        print(d)
    print(f"{len(exp)} rules generated, {len(got)} on the board, {len(diffs)} differences")
    return 1 if diffs else 0


if __name__ == "__main__":
    sys.exit(main())
