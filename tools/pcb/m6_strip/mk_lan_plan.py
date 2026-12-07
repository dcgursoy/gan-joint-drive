"""Make lan_plan.py (the M6 planner model) from stub_plan.py:  python mk_lan_plan.py [dump.csv]
reads the board dump (default lan_area.csv), adds L5, adds the HV bus
pours from bus_copper.json as obstacles, vias span L1/L3/L5/L6."""
t = open("stub_plan.py", encoding="utf-8").read()
import re as _re, sys as _sys
DUMP = _sys.argv[1] if len(_sys.argv) > 1 else "lan_area.csv"   # board dump next to stub_plan.py
t = _re.sub(r"board_dump_edges_2026-12-07\.csv|edge_area\.csv", DUMP, t)
assert DUMP in t
t = t.replace('''    elif r["kind"] == "track" and r["layer"] in ("Top Layer", "Mid Layer 2", "Bottom Layer"):
        L = {"Top Layer": "L1", "Mid Layer 2": "L3", "Bottom Layer": "L6"}[r["layer"]]''',
'''    elif r["kind"] == "track" and r["layer"] in ("Top Layer", "Mid Layer 2", "Bottom Layer", "Mid Layer 4"):
        L = {"Top Layer": "L1", "Mid Layer 2": "L3", "Bottom Layer": "L6", "Mid Layer 4": "L5"}[r["layer"]]''')
t = t.replace('''Point(x, y).buffer(d / 2, 32), f"via {r['net']} ({x},{y})"))''',
              '''Point(x, y).buffer(d / 2, 32), f"via {r['net']} ({x},{y})"))
        objs[-1] = (objs[-1][0], {"L1", "L3", "L5", "L6"}) + objs[-1][2:]''')
t = t.replace('''        lay = {"L1"} if r["layer"] == "Top Layer" else {"L1", "L3", "L6"}''',
              '''        lay = {"L1"} if r["layer"] == "Top Layer" else {"L1", "L3", "L5", "L6"}''')
pours = '''# HV bus pours (bus_copper.json outlines) that must stay whole: obstacles for other nets
import json as _json
for _p in _json.load(open(r"C:\\Users\\Public\\Documents\\Altium\\GaN_Joint_Drive\\tools\\pcb\\bus_copper.json"))["pours"]:
    if _p["net"] in ("VBUS_FILT", "VBUS"):
        _L = {"L1_TOP": "L1", "L5_PWR": "L5", "L6_BOT": "L6"}[_p["layer"]]
        objs.append(("pour", {_L}, _p["net"], "", Polygon([(v[0] / 39.37007874, v[1] / 39.37007874) for v in _p["outline"]]), _p["name"]))
N_FIXED = len(objs)'''
t = t.replace("N_FIXED = len(objs)", pours, 1)
t = t.replace('''    objs.append(("via", {"L1", "L3", "L6"}, net, "", Point(x, y).buffer(d / 2, 32), f"VIA* {net} ({x},{y})"))''',
              '''    objs.append(("via", {"L1", "L3", "L5", "L6"}, net, "", Point(x, y).buffer(d / 2, 32), f"VIA* {net} ({x},{y})"))''')
t = t.replace('''        if a[0] == "via" or "L3" in a[1]:''', '''        if a[0] == "via" or (a[1] - {"L1"}):          # every inner-layer / L6 object keeps off the voided zones''')
assert t.count('"L5"') >= 4, t.count('"L5"')

# Q-025 (a), D-045: openings in the zones' keep-outs for the Bob-Smith nets. OPEN_VIA: squares around the BS vias
# (L2-L6 open); OPEN_L6: channels for the BS links on L6 (L6 open). The tasks fill both lists.
t = t.replace("ZONES = [box(-17.6, 19.8, -2.6, 40), box(2.6, 19.8, 17.6, 40)]",
              "ZONES = [box(-17.6, 19.8, -2.6, 40), box(2.6, 19.8, 17.6, 40)]" + chr(10) + "OPEN_VIA, OPEN_L6 = [], []" + chr(10) + "from shapely.ops import unary_union as _uu", 1)
t = t.replace("""            for z in ZONES:
                d = a[4].distance(z)""", """            for z in ZONES:
                if a[0] == "via" and OPEN_VIA:
                    z = z.difference(_uu(OPEN_VIA))
                elif a[1] == {"L6"} and (OPEN_VIA or OPEN_L6):
                    z = z.difference(_uu(OPEN_VIA + OPEN_L6))
                d = a[4].distance(z)""", 1)
# GJD_Clr_ISO_slots: the Bob-Smith caps' slot pads (no net) keep 0.25 mm from ISO copper, not the 2 mm barrier
t = t.replace("""        iso, oth = (a, b) if ia else (b, a)
""", """        iso, oth = (a, b) if ia else (b, a)
        if oth[0] == "pad" and oth[3] in ("C426", "C428") and not oth[2]:
            return 0.25
        # GJD_Clr_ISO_xfmr_<T>_b: a transformer's cable-side nets (any copper) vs its own chip-side pads
        if oth[0] == "pad" and oth[3] in XFMR_NETS and oth[2] in XFMR_NETS[oth[3]] and iso[2].startswith(XFMR_CABLE[oth[3]]):
            return 1.5
""", 1)
t = t.replace("ZONES = [box(", 'XFMR_CABLE = {"T401": "TXA_", "T402": "RXA_", "T403": "TXB_", "T404": "RXB_"}' + chr(10) + "ZONES = [box(", 1)
assert "OPEN_VIA, OPEN_L6" in t and "_uu(OPEN_VIA + OPEN_L6)" in t and '("C426", "C428")' in t
open("lan_plan.py", "w", encoding="utf-8").write(t)
print("ok")
