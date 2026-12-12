# /// script
# requires-python = ">=3.10"
# ///
"""Collect the Rev A release set into release/RevA (Phase 6, D-074).

Run after the two OutJobs (Fabrication, AssemblyData, Documentation), make_bom.py and
assembly_drawing.py. Copies from the git-ignored "Project Outputs for GaN_Joint_Drive" folder into the
tracked release/RevA folder, builds the fab upload zip (Gerbers, drill files, fab notes) and writes
MANIFEST.sha256. IPC-2581 (8 MB) is not copied: GaN_Joint_Drive_Fab.OutJob regenerates it.

Usage: uv run tools/outputs/package_release.py
"""
from __future__ import annotations

import hashlib
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PO = ROOT / "Project Outputs for GaN_Joint_Drive"
FAB = PO / "Outputs" / "Fab"
ASM = PO / "Outputs" / "Assembly"
DOCS = PO / "Outputs" / "Docs"
REL = ROOT / "release" / "RevA"
STEM = "GaN_Joint_Drive"
GERBER_EXT = ["GTO", "GTP", "GTS", "GTL", "G1", "G2", "G3", "G4", "GBL", "GBS", "GBP", "GBO", "GM1"]
DRILL = [f"{STEM}-RoundHoles-Plated.TXT", f"{STEM}-RoundHoles-NonPlated.TXT", f"{STEM}-SlotHoles-NonPlated.TXT",
         f"{STEM}.DRR"]


def main():
    REL.mkdir(parents=True, exist_ok=True)
    missing = []
    zpath = REL / f"{STEM}_RevA_Gerber_Drill.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for ext in GERBER_EXT:
            f = FAB / f"{STEM}.{ext}"
            (z.write(f, f.name) if f.exists() else missing.append(f.name))
        for name in DRILL:
            f = FAB / name
            (z.write(f, f.name) if f.exists() else missing.append(f.name))
        z.write(ROOT / "docs" / "fab_notes.md", "FAB_NOTES_GJD-FAB-A.md")
    copies = [
        (FAB / f"{STEM}.zip", f"{STEM}_RevA_ODB.zip"),
        (ASM / f"{STEM}_RevA_BOM_JLCPCB.csv", None),
        (ASM / f"{STEM}_RevA_BOM_full.csv", None),
        (ASM / f"{STEM}_RevA_CPL_JLCPCB.csv", None),
        (ASM / f"{STEM}.step", f"{STEM}_RevA_Board.step"),
        (PO / "Schematic Prints.PDF", f"{STEM}_RevA_Schematics.pdf"),
        (DOCS / f"{STEM}_RevA_Assembly.pdf", None),
        (ROOT / "docs" / "fab_notes.md", "FAB_NOTES_GJD-FAB-A.md"),
    ]
    for src, name in copies:
        if not src.exists():
            missing.append(str(src))
            continue
        shutil.copy2(src, REL / (name or src.name))
    lines = []
    for f in sorted(REL.iterdir()):
        if f.name == "MANIFEST.sha256":
            continue
        lines.append(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}")
    # LF line ends, so `sha256sum -c MANIFEST.sha256` works on any system (release/RevA/.gitattributes
    # keeps every file byte for byte in git)
    (REL / "MANIFEST.sha256").write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    for l in lines:
        h, n = l.split("  ")
        print(f"{(REL / n).stat().st_size:>10,d}  {n}")
    for m in missing:
        print("MISSING:", m)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
