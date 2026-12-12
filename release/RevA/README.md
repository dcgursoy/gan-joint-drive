# GaN Joint Drive Rev A: release set (2026-12-11)

Generated from the Altium project in this repository (design log D-071 to D-074). `MANIFEST.sha256`
holds a checksum per file.

| File | What | Drawing no. |
|---|---|---|
| `GaN_Joint_Drive_RevA_Gerber_Drill.zip` | Fab upload: 13 Gerbers (RS-274X), 3 Excellon files, drill report, fab notes | GJD-FAB-A |
| `GaN_Joint_Drive_RevA_ODB.zip` | The same board as ODB++ | |
| `FAB_NOTES_GJD-FAB-A.md` | Stackup, impedance control, drill table, via fill and tenting, checks run | GJD-FAB-A |
| `GaN_Joint_Drive_RevA_BOM_JLCPCB.csv` | Assembly BOM in JLCPCB's columns (+ manufacturer, MPN, sourcing route) | GJD-BOM-A |
| `GaN_Joint_Drive_RevA_CPL_JLCPCB.csv` | Placement file (mm, board centre origin, Altium rotations) | |
| `GaN_Joint_Drive_RevA_BOM_full.csv` | Every designator: DNP and pad-only items included, LCSC stock on 2026-12-11 | GJD-BOM-A |
| `GaN_Joint_Drive_RevA_Schematics.pdf` | Seven schematic sheets | GJD-SCH-A |
| `GaN_Joint_Drive_RevA_Assembly.pdf` | Assembly drawing, both sides, every designator (A3) | GJD-ASY-A |
| `GaN_Joint_Drive_RevA_Board.step` | Bare board (outline and holes) for the housing design | |

## Ordering at JLCPCB (as planned; confirm each option on the order page)

1. **PCB:** upload the Gerber zip.
   - 6 layers, 1.6 mm, stackup **JLC061621-3313 with impedance control** (100 Ω differential on L3).
   - Outer copper 2 oz, inner 1 oz; ENIG.
   - Via-in-pad epoxy-filled and capped (POFV) for all vias; tented vias.
   - See the fab notes.
2. **Assembly:** upload the JLCPCB BOM and CPL. Both sides (3 parts on the bottom).
   - **Check rotations in the placement preview.** The CPL carries Altium's rotations, and the
     assembler's library may define 0° differently.
   - **LEDs D301-D303 and D602:** the cathode is on the footprint's pad 1, but the chosen LEDs
     number their cathode pin 2. Orient by the cathode mark.
3. **Parts LCSC can't supply** (`Sourcing` = GLOBAL SOURCING):
   - the six EPC2367;
   - 18 × CL32B475KCIZNWE;
   - L601, C606, C607/C608, Y301.
   - Order them through JLCPCB's global sourcing, or consign them. L602 (SPM7054VC-470M-D) had only
     3 in stock at LCSC on 2026-12-11. Re-check stock on every line before ordering (MFG-2).
4. **Not fitted (DNP):** the brake option (C620 C621 D603 J604 J605 Q603 R630 R631 R632 U604).
   **Pads only:** test pads, J301 (Tag-Connect TC2030-NL), the AWG14 wire holes.

## Regenerating

From the project folder, with the project open in Altium:

1. Run `GaN_Joint_Drive_Fab.OutJob`: the Fabrication container.
2. Run `GaN_Joint_Drive_Assembly.OutJob`: AssemblyData, then Documentation. Compile the project
   first (D-072).
3. Run the scripts:
   - `uv run tools/outputs/check_gerbers.py "Project Outputs for GaN_Joint_Drive/Outputs/Fab"`;
   - `uv run tools/outputs/make_bom.py`;
   - `uv run tools/outputs/assembly_drawing.py`, after dumping `board_assembly.psv`;
   - `uv run tools/outputs/package_release.py`.

The IPC-2581 file (8 MB) is not kept here; the Fab OutJob writes it.
