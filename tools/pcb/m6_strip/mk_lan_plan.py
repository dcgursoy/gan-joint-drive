"""Make lan_plan.py (the M6 supply model) from stub_plan.py: reads lan_area.csv, adds L5, adds the HV bus
pours from bus_copper.json as obstacles, vias span L1/L3/L5/L6."""
t = open("stub_plan.py", encoding="utf-8").read()
t = t.replace("edge_area.csv", "lan_area.csv")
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
open("lan_plan.py", "w", encoding="utf-8").write(t)
print("ok")
