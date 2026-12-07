"""Build sheets and stage them for apply_jobs.pas.

Run from tools/schgen:  python regen.py [sheet modules...]   (default: all written sheets)
Then run apply_jobs.pas in Altium (run_altium_script). It redraws every sheet
listed in C:/Users/Public/altium_mcp/jobs.txt.
"""

import importlib
import json
import sys
from pathlib import Path

from build_sheets import ALL, LIBRARY
from core import textfix_ops
from ops_to_lines import convert

STAGE = Path(r"C:\Users\Public\altium_mcp")


def main():
    mods = sys.argv[1:] or ALL
    jobs = []
    for name in mods:
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError:
            print(f"skip {name}")
            continue
        sheet = mod.build()
        lines = convert(sheet.ops(LIBRARY) + textfix_ops(name))
        path = STAGE / f"{name}.lines.txt"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        jobs.append(f"{sheet.path}|{path}")
        (STAGE / f"{name}.nets.json").write_text(json.dumps(sheet.nets(), indent=1), encoding="utf-8")
        print(f"{name}: {len(sheet.parts)} parts, {len(lines)} records")
    (STAGE / "jobs.txt").write_text("\n".join(jobs) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
