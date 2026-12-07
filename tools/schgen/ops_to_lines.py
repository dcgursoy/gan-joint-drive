"""Convert edit_schematic operations (JSON) into the pipe-delimited records that
apply_jobs.pas reads inside Altium. Coordinates stay in mils.

  P|ref|library|symbol|x|y|rot90|comment     place a component
  A|name|value                               hidden parameter on the last placed part
  W|x1|y1|x2|y2                              wire
  L|x|y|orient|just|text                     net label
  G|x|y|orient|style|show|text               power port (style: 2 bar, 4 power ground)
  O|x|y|style|io|width|name                  port (x, y = left or bottom end)
  J|x|y                                      junction
  N|x|y                                      no-ERC marker
  T|x|y|text                                 sheet note (text label)
  D|ref|param|x|y|orient|just                position of a part's designator/comment/parameter

Run:  python ops_to_lines.py <ops.json> <out.txt>
"""

import json
import sys

POWER_STYLE = {"bar": 2, "power_ground": 4}
PORT_STYLE = {"none": 0, "left": 1, "right": 2, "left_right": 3, "top": 4, "bottom": 5}
IO_TYPE = {"unspecified": 0, "output": 1, "input": 2, "bidirectional": 3}


def convert(ops):
    out = []
    for o in ops:
        k = o["op"]
        if k == "place_component":
            out.append(f"P|{o['designator']}|{o['library']}|{o['symbol']}|{o['x']}|{o['y']}|"
                       f"{o.get('rotation', 0) // 90}|{o.get('comment', '')}")
        elif k == "set_parameter":
            out.append(f"A|{o['name']}|{o['value']}")
        elif k == "add_wire":
            (x1, y1), (x2, y2) = o["points"]
            out.append(f"W|{x1}|{y1}|{x2}|{y2}")
        elif k == "add_net_label":
            out.append(f"L|{o['x']}|{o['y']}|{o.get('orientation', 0)}|{o.get('justification', 0)}|{o['text']}")
        elif k == "add_power_port":
            out.append(f"G|{o['x']}|{o['y']}|{o['orientation']}|{POWER_STYLE[o['style']]}|"
                       f"{int(o.get('show_net_name', True))}|{o['text']}")
        elif k == "add_port":
            out.append(f"O|{o['x']}|{o['y']}|{PORT_STYLE[o['style']]}|{IO_TYPE[o['io_type']]}|"
                       f"{o['width']}|{o['name']}")
        elif k == "add_junction":
            out.append(f"J|{o['x']}|{o['y']}")
        elif k == "add_no_erc":
            out.append(f"N|{o['x']}|{o['y']}")
        elif k == "add_text":  # T|x|y|text  sheet note
            out.append(f"T|{o['x']}|{o['y']}|{o['text']}")
        elif k == "text_pos":  # D|ref|param|x|y|orient|just  move a designator/comment/parameter
            out.append(f"D|{o['ref']}|{o['param']}|{round(o['x'])}|{round(o['y'])}|{o['orient']}|{o['just']}")
        elif k == "sheet_symbol":  # S|name|file|x_topleft|y_topleft|width|height
            out.append(f"S|{o['name']}|{o['file']}|{o['x']}|{o['y']}|{o['w']}|{o['h']}")
        elif k == "sheet_entry":  # E|name|side(0 L,1 R)|distance from top|io
            out.append(f"E|{o['name']}|{o['side']}|{o['dist']}|{IO_TYPE[o['io_type']]}")
        else:
            raise ValueError(f"unsupported op {k}")
    return out


if __name__ == "__main__":
    ops = json.load(open(sys.argv[1], encoding="utf-8"))
    lines = convert(ops)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{len(lines)} records -> {sys.argv[2]}")
