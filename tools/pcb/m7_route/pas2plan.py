"""Convert a gen_pas script (Trk/Via/DelIn/DelViaAt/TurnComp calls) to a plan file for apply_plan.pas."""
import re, sys
L = {"eTopLayer": "L1", "eMidLayer2": "L3", "eMidLayer4": "L5", "eBottomLayer": "L6"}
out = []
for line in open(sys.argv[1], encoding="utf-8"):
    s = line.strip()
    m = re.match(r"Trk\('([^']*)', ([-\d.e]+), ([-\d.e]+), ([-\d.e]+), ([-\d.e]+), ([-\d.e]+), (\w+)\);", s)
    if m:
        out.append(f"T|{m[1]}|{L[m[7]]}|{m[2]}|{m[3]}|{m[4]}|{m[5]}|{m[6]}"); continue
    m = re.match(r"Via\('([^']*)', ([-\d.e]+), ([-\d.e]+), ([-\d.e]+), ([-\d.e]+)\);", s)
    if m:
        out.append(f"V|{m[1]}|{m[2]}|{m[3]}|{m[4]}|{m[5]}"); continue
    m = re.match(r"DelIn\('([^']*)', (\w+), ([-\d.e]+), ([-\d.e]+), ([-\d.e]+), ([-\d.e]+)\);", s)
    if m:
        out.append(f"D|{m[1]}|{L[m[2]]}|{m[3]}|{m[4]}|{m[5]}|{m[6]}"); continue
    m = re.match(r"DelViaAt\('([^']*)', ([-\d.e]+), ([-\d.e]+)\);", s)
    if m:
        out.append(f"X|{m[1]}|{m[2]}|{m[3]}"); continue
    m = re.match(r"TurnComp\('([^']*)', ([-\d.e]+), ([-\d.e]+), ([-\d.e]+)\);", s)
    if m:
        out.append(f"M|{m[1]}|{m[2]}|{m[3]}|{m[4]}"); continue
    if re.match(r"(Trk|Via|DelIn|DelViaAt|TurnComp|Renet)\(", s):
        raise SystemExit("unparsed: " + s)
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(out) + "\n")
print(len(out), "plan lines ->", sys.argv[2])
