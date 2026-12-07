"""Generate edit_schematic operations, a netlist and a BOM for each sheet.

Run from tools/schgen:  python build_sheets.py <out_dir> [sheet modules...]
Writes <out_dir>/<sheet>.ops.json and prints a per-net summary so the netlist
can be reviewed before anything is drawn.
"""

import csv
import importlib
import json
import sys
from pathlib import Path

LIBRARY = r"C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.SchLib"
ALL = ["sheet_01_power", "sheet_02_sensing", "sheet_03_controller", "sheet_04_ethercat",
       "sheet_05_encoder", "sheet_06_power_protection", "sheet_00_top"]


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    mods = sys.argv[2:] or ALL
    bom_rows = []
    for name in mods:
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError:
            print(f"skip {name} (not written yet)")
            continue
        sheet = mod.build()
        ops = sheet.ops(LIBRARY)
        (out / f"{name}.ops.json").write_text(json.dumps(ops, separators=(",", ":")), encoding="utf-8")
        nets = sheet.nets()
        (out / f"{name}.nets.json").write_text(json.dumps(nets, indent=1), encoding="utf-8")
        refs = [p.ref for p in sheet.parts]
        dup = {r for r in refs if refs.count(r) > 1}
        single = sorted(n for n, pins in nets.items()
                        if len(pins) == 1 and n not in sheet.power_nets and n not in sheet.port_nets)
        print(f"{name}: {len(sheet.parts)} parts, {len(ops)} ops, {len(nets)} nets"
              + (f", DUPLICATE refs {sorted(dup)}" if dup else "")
              + (f", single-pin local nets {single}" if single else ""))
        for p in sheet.parts:
            bom_rows.append([name, p.ref, p.value, p.params.get("Manufacturer", ""),
                             p.params.get("Manufacturer Part Number", ""), p.params.get("Description", "")])
    with open(out / "bom_draft.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sheet", "ref", "value", "manufacturer", "mpn", "description"])
        w.writerows(bom_rows)


if __name__ == "__main__":
    main()
