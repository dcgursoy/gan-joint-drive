# /// script
# requires-python = ">=3.10"
# ///
"""BOM and pick-and-place for JLCPCB assembly (Phase 6, D-073).

Inputs (all in the project):
  - the board's own pick-and-place, written by GaN_Joint_Drive_Assembly.OutJob
    (Project Outputs for GaN_Joint_Drive/Outputs/Assembly/Pick Place for GaN_Joint_Drive.csv): the master list
    of the 277 parts, their positions, rotations and sides;
  - tools/schgen/part_params.txt: each part's description, manufacturer, MPN and DNP flag (the schematic data);
  - tools/outputs/sourcing_passives.csv: an LCSC part per passive spec (value, rating, dielectric, size), with
    the ratings seen on JLCPCB/LCSC and the source URLs (checked 2026-12-11);
  - tools/outputs/sourcing_mpn.csv: LCSC status and stock for every part chosen by MPN (checked 2026-12-11);
  - tools/outputs/sourcing_overrides.csv: per-designator decisions (the LEDs, D-073).

Outputs (Project Outputs for GaN_Joint_Drive/Outputs/Assembly):
  - GaN_Joint_Drive_RevA_BOM_JLCPCB.csv  JLCPCB's BOM columns (Comment, Designator, Footprint, LCSC Part #)
                                         plus Manufacturer and MPN, fitted placed parts only;
  - GaN_Joint_Drive_RevA_CPL_JLCPCB.csv  JLCPCB's CPL columns (Designator, Mid X, Mid Y, Layer, Rotation);
  - GaN_Joint_Drive_RevA_BOM_full.csv    every board designator with its sourcing route, DNP and pad-only parts
                                         included;
and tools/schgen/part_sourcing.txt (sheet|designator|name|value) for apply_part_sourcing.pas, which writes the
LCSC numbers (and the passives' MPNs) onto the schematic.

Usage: uv run tools/outputs/make_bom.py
"""
from __future__ import annotations

import collections
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASM = ROOT / "Project Outputs for GaN_Joint_Drive" / "Outputs" / "Assembly"
CPL_IN = ASM / "Pick Place for GaN_Joint_Drive.csv"
HERE = Path(__file__).parent

PAD_ONLY = ("TP_SMD_", "WIRE_PAD_", "TAGCONNECT_")   # footprints with nothing to place
LOW_STOCK_FACTOR = 5                                  # LCSC stock below 5 x the board quantity: buy early


def spec_key(desc: str) -> str:
    s = re.sub(r"^DNP:\s*", "", desc)
    return re.sub(r"\s*\(.*\)\s*$", "", s).strip()


def read_params():
    params: dict[str, dict[str, str]] = collections.defaultdict(dict)
    sheet: dict[str, str] = {}
    for line in (ROOT / "tools/schgen/part_params.txt").read_text(encoding="utf-8").splitlines():
        f = line.split("|")
        if len(f) >= 4:
            params[f[1]][f[2]] = f[3]
            sheet[f[1]] = f[0]
    return params, sheet


def read_cpl():
    rows = []
    with open(CPL_IN, encoding="latin-1", newline="") as fh:
        for r in csv.reader(fh):
            if len(r) == 8 and r[4] != "Designator":
                x, y, comment, desc, des, fp, layer, rot = r
                rows.append(dict(x=float(x), y=float(y), comment=comment, desc=desc, des=des, fp=fp,
                                 layer=layer, rot=float(rot)))
    return rows


def natural(d: str):
    m = re.match(r"([A-Z]+)(\d+)", d)
    return (m.group(1), int(m.group(2))) if m else (d, 0)


def main():
    params, sheet = read_params()
    cpl = read_cpl()
    passives = {(r["spec"], r["footprint"]): r for r in csv.DictReader(open(HERE / "sourcing_passives.csv", encoding="utf-8"))}
    mpns = {r["mpn"]: r for r in csv.DictReader(open(HERE / "sourcing_mpn.csv", encoding="utf-8"))}
    overrides = {}
    ov_path = HERE / "sourcing_overrides.csv"
    if ov_path.exists():
        for r in csv.DictReader(open(ov_path, encoding="utf-8")):
            for d in r["designators"].split():
                overrides[d] = r

    qty_by_mpn = collections.Counter(params[r["des"]].get("Manufacturer Part Number", "") for r in cpl)
    parts = []
    problems = []
    for r in cpl:
        d = r["des"]
        p = params[d]
        desc = p.get("Description", r["desc"])
        dnp = p.get("Fitted", "").startswith("DNP")
        mfr, mpn = p.get("Manufacturer", ""), p.get("Manufacturer Part Number", "")
        lcsc = jclass = stock = url = ""
        note = ""
        if r["fp"].startswith(PAD_ONLY):
            route = "NO PART"
            note = "pads only: nothing to place"
        elif d in overrides:
            o = overrides[d]
            mfr, mpn, lcsc, jclass, stock, url = o["manufacturer"], o["mpn"], o["lcsc"], o["jlc_class"], o["stock"], o["source_url"]
            route, note = o["route"], o["note"]
        elif mpn:
            s = mpns.get(mpn)
            if s is None:
                problems.append(f"{d}: MPN {mpn} has no sourcing row")
                route = "UNSOURCED"
            else:
                lcsc, jclass, stock, url = s["lcsc"], s["jlc_class"], s["lcsc_stock"], s["source_url"]
                st = s["status"]
                if st == "ON_LCSC":
                    route = "LCSC"
                    try:
                        if int(stock) < LOW_STOCK_FACTOR * qty_by_mpn[mpn]:
                            route = "LCSC (low stock)"
                    except ValueError:
                        pass
                elif st in ("NOT_ON_LCSC", "ZERO_STOCK"):
                    route = "GLOBAL SOURCING"
                    note = s["distributor_stock_note"]
                else:
                    route = st
        else:
            key = (spec_key(desc), r["fp"])
            s = passives.get(key)
            if s is None:
                problems.append(f"{d}: no passive row for {key}")
                route = "UNSOURCED"
            else:
                mfr, mpn, lcsc, jclass, stock, url = s["manufacturer"], s["mpn"], s["lcsc"], s["jlc_class"], s["stock"], s["source_url"]
                route = "LCSC"
                try:
                    if int(stock) < LOW_STOCK_FACTOR * 10:
                        route = "LCSC (low stock)"
                except ValueError:
                    pass
                note = s["note"] if route != "LCSC" else ""
        if dnp:
            route = "DNP"
        parts.append(dict(des=d, sheet=sheet.get(d, ""), desc=desc, comment=r["comment"], fp=r["fp"], mfr=mfr,
                          mpn=mpn, lcsc=lcsc, jclass=jclass, stock=stock, url=url, route=route, note=note,
                          x=r["x"], y=r["y"], layer=r["layer"], rot=r["rot"]))

    # ---- full BOM: one line per (description, MPN, footprint, route) ----
    groups = collections.OrderedDict()
    for p in sorted(parts, key=lambda p: natural(p["des"])):
        k = (spec_key(p["desc"]) if not p["desc"].startswith("DNP") else spec_key(p["desc"]), p["mpn"], p["fp"], p["route"], p["lcsc"])
        groups.setdefault(k, []).append(p)
    full = ASM / "GaN_Joint_Drive_RevA_BOM_full.csv"
    with open(full, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Line", "Qty", "Designators", "Description", "Manufacturer", "MPN", "Footprint", "LCSC",
                    "JLCPCB class", "LCSC stock 2026-12-11", "Route", "Note"])
        for i, (k, ps) in enumerate(groups.items(), 1):
            p = ps[0]
            w.writerow([i, len(ps), " ".join(x["des"] for x in ps), p["desc"], p["mfr"], p["mpn"], p["fp"], p["lcsc"],
                        p["jclass"], p["stock"], p["route"], p["note"]])

    # ---- JLCPCB BOM and CPL: fitted parts with something to place ----
    placed = [p for p in parts if p["route"] not in ("DNP", "NO PART")]
    jl = collections.OrderedDict()
    for p in sorted(placed, key=lambda p: natural(p["des"])):
        comment = p["mpn"] if not p["mpn"] or p["desc"][:3] not in ("CAP", "RES") else spec_key(p["desc"]).split(" ", 1)[1]
        jl.setdefault((comment, p["fp"], p["lcsc"], p["mpn"]), []).append(p)
    bom = ASM / "GaN_Joint_Drive_RevA_BOM_JLCPCB.csv"
    with open(bom, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "Manufacturer", "MPN", "Quantity", "Sourcing"])
        for (comment, fp, lcsc, mpn), ps in jl.items():
            w.writerow([comment, ",".join(p["des"] for p in ps), fp, lcsc, ps[0]["mfr"], mpn, len(ps), ps[0]["route"]])
    cplo = ASM / "GaN_Joint_Drive_RevA_CPL_JLCPCB.csv"
    with open(cplo, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for p in sorted(placed, key=lambda p: natural(p["des"])):
            w.writerow([p["des"], f"{p['x']:.4f}mm", f"{p['y']:.4f}mm",
                        "Top" if p["layer"] == "TopLayer" else "Bottom", f"{p['rot']:g}"])

    # ---- schematic parameters: LCSC everywhere it exists; MPN and maker for the passives ----
    lines = []
    for p in sorted(parts, key=lambda p: (p["sheet"], natural(p["des"]))):
        if p["route"] == "NO PART" or not p["sheet"]:
            continue
        orig = params[p["des"]]
        if p["lcsc"]:
            lines.append(f"{p['sheet']}|{p['des']}|LCSC|{p['lcsc']}")
        if p["mpn"] and p["mpn"] != orig.get("Manufacturer Part Number", ""):
            lines.append(f"{p['sheet']}|{p['des']}|Manufacturer|{p['mfr']}")
            lines.append(f"{p['sheet']}|{p['des']}|Manufacturer Part Number|{p['mpn']}")
    (ROOT / "tools/schgen/part_sourcing.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # ---- summary ----
    c = collections.Counter(p["route"] for p in parts)
    print(f"board parts {len(parts)}; placed by the assembler {len(placed)} on "
          f"{sum(1 for p in placed if p['layer'] == 'TopLayer')} top / {sum(1 for p in placed if p['layer'] != 'TopLayer')} bottom")
    for k, v in c.most_common():
        print(f"  {k:18s} {v}")
    uniq = {(k[2] or k[3]) for k in jl}
    ext = {k[2] for k, ps in jl.items() if ps[0]["jclass"] == "Extended"}
    print(f"JLCPCB BOM lines {len(jl)}; unique LCSC parts {len({k[2] for k in jl if k[2]})}; Extended {len(ext)}")
    print("global sourcing:", sorted({f"{p['mpn']} x{sum(1 for q in placed if q['mpn'] == p['mpn'])}" for p in placed if p['route'] == 'GLOBAL SOURCING'}))
    print("low stock:", sorted({f"{p['mpn']} ({p['lcsc']}, {p['stock']})" for p in placed if p['route'] == 'LCSC (low stock)'}))
    print(f"schematic parameter lines: {len(lines)}")
    for pr in problems:
        print("PROBLEM:", pr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
