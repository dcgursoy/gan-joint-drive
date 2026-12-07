# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib"]
# ///
"""Placement as data for GaN_Joint_Drive.PcbDoc (Phase 4).

Two kinds of placement:
  * MANUAL: the parts that set the layout (FETs, drivers, ICs, magnetics, connectors, power
    passives), with explicit x, y (mm from the board centre), rotation and side, chosen from
    the datasheet layout guidance (design log D-027);
  * AUTO: every other part goes to the nearest free spot to the pad it connects to on its
    anchor part (the IC pin it serves: a decoupling cap next to its VDD pin, a pull-up next to
    its signal pin). Parts are taken in order of how close they must be (ANCHOR_ORDER).

Checks on every run: no courtyard overlaps, every courtyard inside the board (radius R_LIMIT)
and outside the keep-outs (mounting holes, the encoder pocket for top/bottom rules).

Run from the project folder:  uv run tools/pcb/placement.py
Writes tools/pcb/placement.json (designator, x/y in mils from the board origin, rotation,
layer) for place_components, and docs/figures/p4_floorplan.png.
"""

import importlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools" / "schgen"))
import footprints as F  # noqa: E402

R_BOARD = 37.0
R_LIMIT = 36.4            # courtyard corners stay inside: 0.5 mm copper rule + margin
GRID = 0.05               # mm, placement grid
MIL = 1 / 0.0254
BASELINE = HERE / "placement_baseline.json"   # placement before the current change (incremental mode)

# mounting holes (D-024 footprint, 6 mm keep-out), 120 deg apart at r = 34 (Q-013)
HOLES = [(0.0, 34.0), (-29.445, -17.0), (29.445, -17.0)]     # r = 34 mm, 120 deg apart
HOLE_KEEPOUT_R = 3.0
POCKET_R = 5.5            # MEC-5: bottom parts only inside the encoder pocket
GAP = 0.02                # mm between courtyards (touching courtyards round to 0.4999 mm pad gaps)
# EtherCAT cable-side zones (D-022): the ISO copper of each port plus the 2 mm barrier. Only
# parts whose every net is cable side (CMCs, Bob-Smith resistors) may sit inside; the parts
# that straddle the barrier (transformers, Bob-Smith caps, connectors) are placed by hand.
ISO_ZONES = [(2.6, 19.8, 17.6, 36.5), (-17.6, 19.8, -2.6, 36.5)]
# ordinary (non cable-side) auto-placed parts keep out of the whole band, middle column
# included: only the hand-placed CHASSIS parts (R460, the Bob-Smith caps' CHASSIS pads) sit there
NON_ISO_KEEPOUT = (-17.6, 19.8, 17.6, 36.5)
ISO_INSET = 1.75   # cable-side-only parts stay this far inside a zone (2 mm pad gap - 0.25 courtyard)
# the mated JST GH plugs: 6.25 mm wide, 3.1 mm in front of each mating face (JST eGH.pdf via
# D_magnetics_connectors.md); no part may sit there
PLUG_KEEPOUTS = [(6.875, 32.6, 13.125, 35.6), (-13.125, 32.6, -6.875, 35.6)]   # from the connector courtyard edge

# ------------------------------------------------------------------ data
from rules import part_pin_nets  # noqa: E402


def load_parts():
    fps = {fp["footprint"]: fp for fp in F.load()}
    fmap = {}
    for line in (HERE / "footprint_map.tsv").read_text(encoding="utf-8").splitlines():
        ref, fp, sheet, how = line.split("\t")
        fmap[ref] = (fp, sheet)
    from build_sheets import ALL
    pins = {}
    for name in ALL:
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError:
            continue
        for pt in mod.build().parts:
            pins[pt.ref] = part_pin_nets(pt)
            INFO[pt.ref] = {"desc": (pt.params or {}).get("Description", "") or "",
                            "names": {q.number: (q.name or "") for q in pt.sym.pins}}
    return fps, fmap, pins


INFO = {}          # ref -> {"desc": schematic Description, "names": pin number -> pin name}
HOME_OVERRIDE = {"C422": "Y401",          # (oscillator): the SiT1602 supply pin
                 "C424": "U402",          # (EEPROM)
                 "C620": "U604", "C621": "U604",   # (driver VDD): the brake gate driver
                 "C401": "U401",          # (3V3 feed bulk): at the LAN9252
                 "C209": "U205", "C210": "U206"}   # one 100 nF per comparator


def homes(fmap, pins):
    """Decoupling cap -> (part, pin) it belongs next to, from the cap's schematic description:
    a pin number ("pin 24", "p56"), else a pin name ("VDDA", "RST#", "VS"), else CIN (the
    converter's VIN pin) or COUT (its inductor's output pad), else bead output / centre tap /
    crystal load, else the IC on the same sheet with the nearest designator number. Each cap
    with no named pin takes a free pin of that net, so caps on a multi-pin rail spread out.
    Only two-pin caps with one pin on GND; ADC anti-alias caps are left to the generic anchor."""
    import re
    out, used, later = {}, {}, []
    for ref, nets in pins.items():
        if not ref.startswith("C") or ref in MANUAL or ref not in fmap or len(nets) != 2:
            continue
        others = [v for v in nets.values() if v != "GND"]
        if len(others) != 1 or len(nets) - len(others) != 1:
            continue
        net = others[0]
        if net.startswith("ADC_"):
            continue
        sheet = fmap[ref][1]
        desc = INFO.get(ref, {}).get("desc", "")
        tail = desc[desc.rfind("(") + 1:] if "(" in desc else ""

        def on_net(part):
            return [n for n, v in pins.get(part, {}).items() if v == net]

        num = int(re.sub(r"\D", "", ref) or 0)
        # nearest designator number first: C122 belongs to U121, not to U101 on the same sheet
        same = sorted((o for o in pins if o != ref and fmap.get(o, (None, None))[1] == sheet and on_net(o)),
                      key=lambda o: (abs(int(re.sub(r"\D", "", o) or 0) - num), o))
        ics = [o for o in same if o[0] in "UY"]
        if ref in HOME_OVERRIDE:
            ics = [HOME_OVERRIDE[ref]]
        home, pin = None, None
        m = re.search(r"\bp(?:in)?\s?(\d+)\b", tail)
        if m:
            home = next((o for o in ics if m.group(1) in on_net(o)), None)
            pin = m.group(1) if home else None
        if home is None:
            toks = [t for t in re.split(r"[^A-Za-z0-9+#]+", tail) if t]
            for o in ics:
                names = INFO.get(o, {}).get("names", {})
                hit = [n for n in on_net(o) for t in toks if names.get(n, "").upper() == t.upper()] or \
                      [n for n in on_net(o) for t in toks if len(t) > 2 and t.upper() in names.get(n, "").upper()]
                if hit:
                    home, pin = o, hit[0]
                    break
        if home is None and "CIN" in tail:
            home = next((o for o in ics if any("VIN" in INFO.get(o, {}).get("names", {}).get(n, "").upper()
                                                for n in on_net(o))), None)
            if home:
                pin = next(n for n in on_net(home) if "VIN" in INFO[home]["names"].get(n, "").upper())
        if home is None and "COUT" in tail:
            home = next((o for o in same if o.startswith("L")), None)
        if home is None and "bead" in desc:
            home = next((o for o in same if fmap.get(o, ("",))[0].startswith("FB")), None)
        if home is None and "centre tap" in desc:
            side_rx = "RX" in tail
            home = next((o for o in same if o.startswith("T") and
                         (not side_rx or any("RX" in v for v in pins.get(o, {}).values()))), None)
        if home is None and "load" in tail:
            home = next((o for o in same if o.startswith("Y")), None)
        if home is None and ics:
            home = ics[0]
        if home is None:
            continue
        if pin is None:
            later.append((ref, home, on_net(home)))
        else:
            used.setdefault(home, set()).add(pin)
            out[ref] = (home, pin)
    supply = ("VDD", "VCC", "V+", "VIN", "VS")
    for ref, home, cand in sorted(later):
        names = INFO.get(home, {}).get("names", {})
        cand = sorted(cand, key=lambda n: (not any(k in names.get(n, "").upper() for k in supply), n))
        free = [n for n in cand if n not in used.get(home, set())]
        pin = (free or cand)[0]
        if not any(k in names.get(pin, "").upper() for k in supply) and                 any(k in names.get(cand[0], "").upper() for k in supply):
            pin = cand[0]                 # share a supply pin rather than sit at a strap pin
        used.setdefault(home, set()).add(pin)
        out[ref] = (home, pin)
    return out


# Unmasked wire pads need 0.6 mm to any other pad (GJD_Clr_ExposedPads, D-021); two touching
# courtyards guarantee only 0.25 + 0.25 mm, so the placer keeps 0.1 mm more around them
# (found 2026-12-07: C616 landed 0.558 mm from J101).
EXTRA = {"WIRE_PAD_14AWG_PTH_H2.30_D4.00": 0.1}


def courtyard(fp):
    # the footprint's own courtyard (pads, body, pin-1 dot, regions), as drawn on Mechanical 15,
    # plus any extra spacing the placer must keep around that footprint
    x0, y0, x1, y1 = F.courtyard_box(fp)
    e = EXTRA.get(fp["footprint"], 0.0)
    return (x0 - e, y0 - e, x1 + e, y1 + e)


def rot_pt(x, y, rot, side="top"):
    if side == "bottom":
        # Altium's flip to the bottom mirrors about the x axis at rotation 0: measured on U501
        # (2026-12-07), its pad 1 at (-1.95, -2.89) in the footprint sits at (-1.95, +2.89) on
        # the board. Only rotation 0 is measured, so bottom parts must stay at rotation 0.
        assert rot == 0, "bottom-side rotation other than 0 is not modelled"
        y = -y
    t = math.radians(rot)
    return (x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t))


def placed_box(fp, x, y, rot, side="top"):
    x0, y0, x1, y1 = courtyard(fp)
    pts = [rot_pt(px, py, rot, side) for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    xs, ys = zip(*pts)
    return (x + min(xs), y + min(ys), x + max(xs), y + max(ys))


def pad_xy(fp, name, x, y, rot, side="top"):
    for p in fp["pads"]:
        if p["name"] == name:
            px, py = rot_pt(p["x"], p["y"], rot, side)
            return (x + px, y + py)
    return None


# ------------------------------------------------------------------ manual placement
# (x, y, rotation deg CCW, side). Coordinates in mm from the board centre, top view.
MANUAL = {}


def phase_cell(ph, X, first_cap, amp_xy):
    """One half bridge after EPC2367 Fig. 13 (design log D-027): bus caps above the
    high-side FET, high side above low side (drain stripes up, source down: the FET's native
    orientation), driver on the left so the gate loops run horizontally, the switch node
    leaving to the right into the shunt; the phase wire pad at the rim."""
    n = {"U": 0, "V": 2, "W": 4}[ph]
    q_h, q_l = f"Q1{n}1", f"Q1{n}2"
    # 1.2 mm between the FETs: EPC Fig. 13 needs a switch-node strip there (HS source bars
    # leave at their bottom ends, LS drain bars enter at their top ends; D-030)
    yh, yl = -15.75, -20.75
    MANUAL[q_h] = (X, yh, 0, "top")
    MANUAL[q_l] = (X, yl, 0, "top")
    # HF loop caps right above the high-side drain, VBUS pad down (rot 270)
    MANUAL[f"C1{n + 1}0"] = (X - 1.0, -12.25, 270, "top")
    MANUAL[f"C1{n + 1}1"] = (X + 1.0, -12.25, 270, "top")
    # driver left of the FETs, outputs (bottom row) facing the FETs (rot 90)
    MANUAL[f"U1{n}1"] = (X - 6.2, (yh + yl) / 2, 90, "top")
    # inline phase shunt right of the switch node, F1 (SW) toward the FETs
    MANUAL[f"R1{n}5"] = (X + 4.75, (yh + yl) / 2, 0, "top")
    # current-sense amplifier under the shunt's sense pads (S1/S2 are the bottom pads), offset
    # left so the phase copper can leave the right force pad (F2) straight down to the wire pad
    MANUAL[f"U20{n // 2 + 1}"] = amp_xy[ph]
    # bus caps: six per phase in the shared DC-link row
    for k in range(6):
        MANUAL[f"C1{n}{4 + k}"] = (first_cap + 3.32 * k, -8.5, 270, "top")


AMP = {"U": (-14.4, -24.67, 0, "top"), "V": (3.6, -24.68, 0, "top"), "W": (13.0, -25.65, 0, "top")}
phase_cell("U", -18.0, -28.22, AMP)    # 18 caps at 3.32 mm pitch, centred: x_k = (k - 8.5) * 3.32
phase_cell("V", 0.0, -8.30, AMP)
phase_cell("W", 18.0, 11.62, AMP)
MANUAL.update({
    # phase wire pads at the rim, under each shunt
    "J101": (-9.97, -26.6, 0, "top"),
    # phase-U test pad inside its own output channel, on the phase copper (M2): next to the
    # wire pad for probing, and no track through the crowded area below the amplifier
    "TP101": (-11.55, -23.5, 0, "top"),
    # phase-U bootstrap diode above its driver (M3): MH2's keep-out takes the driver's left side
    # and the board edge its lower left; above y = -14 the keep-out ends. HB pad faces C101.
    "D101": (-25.6, -13.2, 180, "top"),
    # its bootstrap cap centred between the driver's HB (12) and SW (13) pins, so each pin fans
    # out to its own pad (the 0402's 0.85 mm pad pitch against the 0.5 mm pin pitch)
    "C101": (-23.95, -15.2, 0, "top"),
    # V and W gate-driver support parts on one template (M3): bootstrap cap centred over the
    # driver's HB/SW pins, bootstrap diode above the driver (BST runs on L3 from pin 17)
    "C121": (-5.95, -15.2, 0, "top"), "D121": (-7.6, -13.2, 180, "top"),
    "C141": (12.05, -15.2, 0, "top"), "D141": (10.4, -13.2, 180, "top"),
    # parts already routed (M2, M3) stay where their copper is: the gate resistors beside each
    # FET's gate pad, the phase and VBUS test pads, the bus divider top resistor
    "R103": (-21.150, -14.100, 90, "top"),
    "R104": (-21.150, -19.100, 90, "top"),
    "R123": (-3.150, -14.100, 90, "top"),
    "R124": (-3.150, -19.100, 90, "top"),
    "R143": (14.850, -14.100, 90, "top"),
    "R144": (14.850, -19.100, 90, "top"),
    "TP121": (7.350, -29.800, 0, "top"),
    "TP141": (23.700, -26.500, 0, "top"),
    "TP601": (-10.900, -11.750, 0, "top"),
    "R217": (-14.800, -14.050, 90, "top"),
    "J121": (8.03, -26.6, 0, "top"),
    "J141": (20.5, -27.0, 0, "top"),
    # encoder on the shaft axis, motor side (MEC-3, MEC-5)
    "U501": (0.0, 0.0, 0, "bottom"),
    # input chain, left (D-027): 48 V pads at the left rim, TVS across them, back-to-back
    # FETs with their sources facing (rot 90 / 270), bus shunt, bulk capacitor
    "J601": (-33.0, 6.0, 0, "top"),
    "J602": (-33.5, 0.0, 0, "top"),
    "D601": (-27.0, 3.0, 90, "top"),
    "Q601": (-26.0, 12.8, 90, "top"),
    "Q602": (-18.18, 12.8, 270, "top"),
    # Q601's gate resistor (0 ohm placeholder) on its gate pin, in the 1.1 mm strip between Q601's
    # and U601's courtyards: the PD loop to Q601 drops from about 17 mm to about 5 mm (TPS4800-Q1
    # 8.4.1: FET gates close to PU/PD; M5, D-042). Q602's R612 stays below, by its own gate pin
    "R611": (-22.75, 16.15, 180, "top"),
    # LAN9252 PHY strip (M6, D-043): the 1.4 mm between U401's top pad row and the cable-side zone
    # carries all four PHY pairs (to L3 by staggered vias) and the supply escapes, so the parts
    # Phase 4 left there move. R401 (RBIAS) stands in the band between the two zones (x -2.6..2.6)
    # with its RBIAS pad right over pin 57; the CHIP_MODE straps R409/R410 (10 k, only sampled at
    # reset) take the only free 0402 spots in reach, below the chip, reached on L6.
    "R401": (0.25, 20.3, 180, "top"),
    # (spots swapped in M6 (9/n), D-043: LINK0 leaves U401's corner inside LINK1, so its strap is the western one)
    "R409": (-2.45, 6.525, 0, "top"),    # 0.025 mm to L601, C414 and C410 (row is 1.15 mm)
    "R410": (-0.1, 6.525, 0, "top"),
    # the inrush-slew RC (R610 10 ohm + C605 8.2 nF, GATE_PROT to GND) beside the FET gates, below
    # Q601: R610's GATE pad on the GATE_PROT via that feeds R612. The auto-placer had put R610 by
    # U601 and C605 25 mm away past the EtherCAT zone, with no free 0805 spot within 9 mm of
    # R610 (M5, D-042). C605's GND pad sits on the south-east flank of the VIN_RAW input pour.
    "R610": (-22.85, 8.85, 270, "top"),
    "C605": (-24.85, 8.85, 0, "top"),
    "R613": (-12.0, 12.8, 0, "top"),
    # bus amplifier west of the VBUS_FILT channel below the bus shunt (D-036): its IN+ pin sits
    # right under the shunt's P sense pad; its cap C204 between it and the channel
    "U204": (-14.95, 7.9, 0, "top"),
    "C204": (-12.2, 7.9, 90, "top"),
    # parts the bus channel and the moved bus amp displaced (D-036); the upper half has no free
    # spot within 19 mm of their anchors. The two LEDs go to the right board edge; RN402 (LAN
    # strap pull-downs) and C406 (LAN9252 VDDCR bulk) wait in the free lower-left pocket until
    # M6 re-places the LAN9252's support parts with its PHY pairs
    "D401": (33.55, -8.15, 0, "top"),
    "D402": (33.95, -6.7, 0, "top"),
    "RN402": (-24.9, -3.0, 0, "top"),
    # C406 (VDDCR 1 uF bulk) re-placed in M6 (D-043): beside U401's bottom-left corner, on the
    # L3 VDDCR plane under the chip; 0.05 mm to C410's courtyard
    "C406": (-5.2, 7.45, 0, "top"),
    # FB401 (VDD33TXRX1 bead) turned 180 deg in place in M6 (7/n, D-043): its output pad faces
    # U401 pin 51's side, so pin 51 (boxed in on L1/L3/L6) reaches the L5 mini-plane; the +3V3
    # input via moves east of the bead onto a P3V3 finger
    "FB401": (8.5, 18.45, 180, "top"),
    # 3.3 V buck feedback network beside U603's FB pin (D-036, TPS62821 layout guidelines): a
    # column R2 / R1 / Cff west of EN-FB-AGND, every FB3 pad facing the pin; R624's ground ties to
    # C209's GND pad and via. The two parts it displaces swap into the network's old spots below
    # the DC-link row: C215 (VBUS_SNS filter) onto the VBUS_SNS divider tap between R219 and
    # R218, FB601 (+3V3 -> +3V3A) among the comparator threshold dividers it feeds
    "R624": (9.35, -2.4, 0, "top"),
    "R623": (9.35, -3.55, 180, "top"),
    "C615": (9.6, -4.9, 180, "top"),
    "C215": (9.5, -11.6, 0, "top"),
    "FB601": (7.55, -12.3, 90, "top"),
    # LM5163 (M5 routing, D-038): CB turned 180 so the FB node is one straight line R619 -> C622
    # -> R618 with the ripple node on its far side; the EN divider's R616 turned 180 so its GND
    # pad faces free board for the plane via
    "C622": (24.85, 13.75, 270, "top"),
    "R616": (30.25, 12.05, 270, "top"),
    "U601": (-22.0, 19.55, 0, "top"),   # +0.05 mm (M5, D-042): room for R611 below it
    "C606": (-16.6, 0.0, 0, "top"),
    # input filter inductor in the centre: VBUS drops straight onto the DC-link row below
    "L601": (-3.38, 0.5, 0, "top"),
    # EtherCAT at the top (D-022, D-027): connectors at the rim facing out (rot 180),
    # common-mode chokes, then transformers (cable side up), LAN9252 below them
    "J401": (10.0, 30.0, 180, "top"),
    "J402": (-10.0, 30.0, 180, "top"),
    # transformers 6.8 mm apart: a PHY pin of one stays >= 2 mm from a cable pin of the other
    "L401": (6.77, 25.05, 0, "top"),
    "L402": (13.43, 25.05, 0, "top"),
    "T401": (6.5, 21.5, 0, "top"),
    "T402": (13.3, 21.5, 0, "top"),
    "L403": (-6.77, 25.05, 0, "top"),
    "L404": (-13.43, 25.05, 0, "top"),
    "T403": (-6.5, 21.5, 0, "top"),
    "T404": (-13.3, 21.5, 0, "top"),
    "U401": (0.0, 13.5, 0, "top"),
    # controller and supplies, right
    "U301": (13.5, 6.0, 0, "top"),
    # SWD pads (Tag-Connect): SWD is slow, so they take the upper right, outside zone A
    "J301": (21.0, 21.5, 90, "top"),
    # 48 V -> 5 V buck, LM5163 (D-029, laid out by hand for its three loops): rotated 180 so
    # VIN/GND face the rim, where the two 2.2 uF input caps sit (the first one's VIN pad 2.3 mm
    # from the VIN pin, the GND return under it on L2); the SW pin faces down, straight into
    # the 47 uH inductor (2.6 mm to its pad); the BST cap between the BST and SW pins; the
    # output cap at the inductor's +5V pad.
    "U602": (25.5, 10.0, 180, "top"),
    "C607": (32.12, 9.365, 180, "top"),
    "C608": (32.12, 6.0, 180, "top"),
    "L602": (22.8, 2.55, 270, "top"),
    "C609": (21.1, 8.73, 90, "top"),
    "C610": (22.8, -3.8, 0, "top"),
    # window comparators between the current-sense outputs and the MCU
    "U205": (5.0, -3.0, 0, "top"),
    "U206": (5.0, 1.5, 0, "top"),
    # 5 V -> 3.3 V buck, TPS62821, under the MCU it feeds: input cap at VIN/GND (2.1 mm), the
    # 0.47 uH inductor at SW (1.8 mm), both output caps at the inductor's +3V3 pad
    "U603": (12.0, -2.5, 0, "top"),
    "C612": (13.97, -1.3, 90, "top"),
    "L603": (14.70, -4.1, 0, "top"),
    "C613": (16.95, -4.1, 90, "top"),
    "C614": (18.5, -4.1, 90, "top"),
    # Bob-Smith caps straddle each cable-side zone edge: BS pad in the zone, CHASSIS pad in the
    # middle column with R460 (CHASSIS to GND), outside both zones (D-022)
    "C426": (2.4, 27.0, 0, "top"),      # pin 2 = BS_A toward zone A (+x), pin 1 = CHASSIS
    "C428": (-2.4, 27.0, 180, "top"),   # pin 2 = BS_B toward zone B (-x)
    "R460": (0.0, 23.2, 90, "top"),
    # Bob-Smith 75 ohm resistors (centre tap -> BS node): between each port's two chokes,
    # inside the cable-side zone, clear of the connector anchors
    "R424": (9.9, 24.25, 0, "top"),
    "R425": (9.9, 25.7, 0, "top"),
    # (port B: 0.1 mm north and 0.02 mm east in M6 (10/n), D-045, so RX-B's CP passes under R444 and the
    # RX out pair's + track between L404 and the resistors)
    "R444": (-10.28, 24.35, 0, "top"),
    "R445": (-10.28, 25.8, 0, "top"),
    # connectors at the rim facing out: motor NTC (right), brake resistor pads (bottom, DNP)
    "J603": (32.5, -2.75, 90, "top"),
    "J604": (-4.5, -32.8, 0, "top"),
    "J605": (1.5, -33.6, 0, "top"),
    "D603": (-3.095, -27.8, 0, "top"),
    # brake-chopper FET (DNP option, D-018) beside its own diode and the brake-resistor pad, rotated
    # 90 degrees; it sat under the V-phase driver, where that driver's VDD caps belong (M3).
    # x 3.375 -> 3.395 (M5, D-041): the drain link round pad 4's west end needs 0.25 + 0.5 + 0.25 mm
    # between D603's VBUS pad and the bar ends; pad 5 keeps 0.11 mm spare to J121's 0.6 mm keep-out
    "Q603": (3.395, -28.63, 90, "top"),
    # phase U amplifier's 4.7 uF bulk cap: out of the Kelvin corridor between the shunt and
    # U201 (its +3V3A pad could not be reached there on L1), under the amplifier (M4)
    "C616": (-14.6, -30.3, 0, "top"),
    # the MCU's pin-36 cap turned round so its +3V3 pad sits over VDD pin 36 and its GND pad
    # over VSS pin 35: the shortest possible loop (M4)
    "C302": (10.8, 11.75, 180, "top"),
    # R420 kept where Phase 4 put it: its baseline test fails by a hair at every run and the
    # placer then took any spot that freed up (M5)
    "R420": (18.6, 29.9, 0, "top"),
})
# the parts under each gate driver, one template for all three phases (M3, D-033), x from the
# FET column X. Fan-out order along the driver's bottom-right corner: VDD (pins 2 and 4, tied
# under GND pin 3, which joins the exposed pad), DHL (pin 5), DLH (pin 6). So the VDD caps sit
# left (100 nF 0402 over the 4.7 uF 0603, +5V pads in one column), the DHL resistor in the middle and
# the DLH resistor right, each fanned out without a crossing; GND goes down a via to L2.
# Two rows below the driver's courtyard (y = -21.1, its pin-1 dot) and above phase W's
# amplifier U203 (moved down 0.65 mm to y = -25.65 for this); copper right of x = X - 7.95
# (0.25 mm from the left neighbour's phase copper).
for _n, _X in ((0, -18.0), (2, 0.0), (4, 18.0)):
    MANUAL.update({
        f"C1{_n}3": (_X - 6.75, -21.70, 0, "top"),     # 100 nF HF, VDD
        f"C1{_n}2": (_X - 6.75, -23.05, 0, "top"),     # 4.7 uF bulk, VDD
        f"R1{_n}1": (_X - 4.80, -22.20, 90, "top"),    # DHL
        f"R1{_n}2": (_X - 3.60, -21.40, 90, "top"),    # DLH
    })


# motor-side parts (MEC-5: only inside the encoder pocket): the sensor and its decoupling.
# R501 (CSn pull-up) needs no proximity and goes on top.
BOTTOM = {"U501", "C502", "C501"}   # the encoder and both its supply caps (the top above it is under L601)

# ------------------------------------------------------------------ auto placement
ANCHOR_ORDER = []        # filled in main(): decoupling first, then the rest


FANOUT = {}


def anchor_target(ref, fps, fmap, pins, placed):
    """The pad this part should sit next to. Each placed part scores the nets it shares with
    this one, a net counting 1/sqrt(its pin count) (a specific net beats a board-wide rail;
    GND does not count); an IC or other active part on the same sheet scores a bonus. The
    target is the anchor's pad on the most specific shared net. Returns (x, y) or None."""
    best, score = None, 0.0
    my_nets = {n for n in pins.get(ref, {}).values() if n != "GND"}
    for other, (x, y, rot, side) in placed.items():
        shared = [(num, net) for num, net in pins.get(other, {}).items() if net in my_nets]
        if not shared:
            continue
        # once per shared net, not per pin: a 64-pin IC with six +3V3 pins must not outbid the
        # 14-pin IC that a decoupling cap belongs to (found 2026-12-07: C502 went to U401)
        s = sum(1 / math.sqrt(FANOUT.get(net, 2)) for net in {n for _, n in shared})
        if fmap[other][1] == fmap[ref][1]:
            s += 0.3
        if other[0] in "UQTLJY" and not fmap[other][0].startswith(("C0", "R0")):
            s += 0.3
        if s > score:
            num, net = min(shared, key=lambda t: FANOUT.get(t[1], 2))
            xy = pad_xy(fps[fmap[other][0]], num, x, y, rot, side)
            if xy:
                best, score = xy, s
    return best


def round_radius(fp):
    """Courtyard radius of a footprint that is one round pad, else None."""
    if len(fp["pads"]) == 1 and fp["pads"][0].get("shape") == "round":
        return fp["pads"][0]["w"] / 2 + F.COURTYARD
    return None


# Copper that must stay free of small parts (Phase 5, M2; D-031): each phase's output channel
# from the shunt's phase pad to its wire pad, and a GND via field under each low-side FET's
# source bars (C-011 asks about one 0.3 mm via per amp). Hand-placed parts are not held to
# these (the wire pads and amplifiers border them by design).
POWER_KEEPOUTS = [
    # gate-drive zones above each driver: bootstrap diode and the HB/BST routes (M3)
    (-27.5, -15.8, -21.7, -12.2), (-9.5, -15.8, -3.7, -12.2), (8.5, -15.8, 14.3, -12.2),
    (-12.3, -24.3, -8.2, -19.2), (-20.6, -27.6, -16.9, -22.95),     # U: output, GND field
    (5.7, -24.3, 9.8, -19.2), (-2.6, -25.8, 1.1, -22.95),           # V
    (-4.6, -25.8, -2.6, -23.9),                                     # V's field, left lobe (M3)
    (20.3, -24.65, 24.9, -19.2), (15.35, -27.6, 18.1, -22.95),      # W
    # gate-drive copper of each phase (M3): HO/LO between the driver and the gate resistors,
    # and the VDD/DHL/DLH fan-out under the driver
    *[(X - 4.25, -18.1, X - 2.15, -15.1) for X in (-18.0, 0.0, 18.0)],
    *[(X - 8.2, -23.9, X - 2.15, -20.4) for X in (-18.0, 0.0, 18.0)],
    # VBUS_FILT copper from the bus shunt R613 to C606/L601 (D-036): a neck east of R613's VBUS_FILT
    # pad (its sense pads sit under its force pads) and a channel south of it, beside the bus amp
    (-10.2, 9.7, -8.45, 15.0), (-11.6, 5.6, -8.45, 9.7), (-13.05, 9.7, -8.45, 10.45),
    # and the corridor left of each driver, where PWM and FAULT_N leave its left pins (M7)
    # (it ends at the FAULT_N test pad TP205, 0.5 mm from phase V's shunt pad)
    *[(X - 9.65, -19.2, X - 8.15, -16.1) for X in (-18.0, 0.0, 18.0)],
]


def fits(box, boxes, side, round_r=None, iso_ok=True, gap=GAP, manual=False):
    x0, y0, x1, y1 = box
    for kx0, ky0, kx1, ky1 in PLUG_KEEPOUTS + ([] if manual or side != "top" else POWER_KEEPOUTS):
        if x0 < kx1 and x1 > kx0 and y0 < ky1 and y1 > ky0:
            return False
    if iso_ok == "inside":                # cable-side-only part: well inside a zone
        if not any(x0 >= zx0 + ISO_INSET and x1 <= zx1 - ISO_INSET and y0 >= zy0 + ISO_INSET
                   for zx0, zy0, zx1, zy1 in ISO_ZONES):
            return False
    elif not iso_ok:                      # ordinary part: outside the whole band
        zx0, zy0, zx1, zy1 = NON_ISO_KEEPOUT
        if x0 < zx1 and x1 > zx0 and y0 < zy1 and y1 > zy0:
            return False
    if round_r is not None:              # single round pad: check the circle, not the box
        if math.hypot((x0 + x1) / 2, (y0 + y1) / 2) + round_r > R_LIMIT:
            return False
    else:
        for cx, cy in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            if math.hypot(cx, cy) > R_LIMIT:
                return False
            if side == "bottom" and math.hypot(cx, cy) > POCKET_R:
                return False
    for hx, hy in HOLES:
        nx, ny = min(max(hx, x0), x1), min(max(hy, y0), y1)
        if math.hypot(nx - hx, ny - hy) < HOLE_KEEPOUT_R:
            return False
    for (b, s) in boxes:
        if s != side:
            continue
        if x0 < b[2] + gap and x1 > b[0] - gap and y0 < b[3] + gap and y1 > b[1] - gap:
            return False
    return True


ISO_NETS = None


def iso_only(ref, pins):
    """True when every net of the part is on the EtherCAT cable side."""
    global ISO_NETS
    if ISO_NETS is None:
        import rules
        ISO_NETS = set(rules.NET_CLASSES["ECAT_ISO"])
    nets = set(pins.get(ref, {}).values())
    return "inside" if (nets and nets <= ISO_NETS) else False


def auto_place(ref, fp, target, boxes, side="top", rmax=24.0, iso_ok=True):
    tx, ty = target
    best = None
    step = 0.25
    for ring in range(int(rmax / step)):
        r = ring * step
        n = max(1, int(2 * math.pi * r / step))
        for k in range(n):
            a = 2 * math.pi * k / n
            x = round((tx + r * math.cos(a)) / GRID) * GRID
            y = round((ty + r * math.sin(a)) / GRID) * GRID
            for rot in ((0, 90) if side == "top" else (0,)):   # bottom: only rotation 0 is modelled
                box = placed_box(fp, x, y, rot, side)
                if fits(box, boxes, side, round_radius(fp), iso_ok):
                    return (x, y, rot, side)
        if best:
            break
    return None


def main():
    fps, fmap, pins = load_parts()
    for nets in pins.values():
        for net in nets.values():
            FANOUT[net] = FANOUT.get(net, 0) + 1
    placed, boxes, problems = {}, [], []
    HOMES = homes(fmap, pins)

    def home_target(ref):
        if ref not in HOMES or HOMES[ref][0] not in placed:
            return None
        part, pin = HOMES[ref]
        x, y, rot, side = placed[part]
        return pad_xy(fps[fmap[part][0]], pin, x, y, rot, side)
    for ref, (x, y, rot, side) in MANUAL.items():
        fp = fps[fmap[ref][0]]
        box = placed_box(fp, x, y, rot, side)
        # hand-placed parts may touch exactly (the hot loop is laid out courtyard to courtyard)
        if not fits(box, boxes, side, round_radius(fp), gap=-1e-6, manual=True):
            problems.append(f"MANUAL {ref} does not fit at ({x}, {y}) rot {rot}")
        placed[ref] = (x, y, rot, side)
        boxes.append((box, side))
    # incremental placement (Phase 5, D-033): once routing has started, every other part keeps
    # its spot from the baseline (the placement committed before this change) while that spot
    # still fits; only parts that no longer fit, and parts not in the baseline, are placed anew.
    # Without this, freeing one spot lets the placer reshuffle unrelated, already approved parts.
    left_baseline = []
    if BASELINE.exists():
        for p in json.loads(BASELINE.read_text(encoding="utf-8")):
            ref = p["designator"]
            if ref in placed or ref not in fmap:
                continue
            fp = fps[fmap[ref][0]]
            spot = (p["x"] / MIL, p["y"] / MIL, p["rotation"], p["layer"])
            box = placed_box(fp, *spot)
            if fits(box, boxes, spot[3], round_radius(fp), iso_ok=iso_only(ref, pins)):
                placed[ref] = spot
                boxes.append((box, spot[3]))
            else:
                left_baseline.append(ref)
    # parts whose distance to one pin matters most go first, in this order
    PRIORITY = ["Y301", "Y401", "C311", "C312",
                "D101", "D121", "D141", "C101", "C121", "C141",
                "R103", "R104", "R123", "R124", "R143", "R144",
                "C102", "C103", "C122", "C123", "C142", "C143",
                "U604", "R630", "R632", "C620", "C621", "C502"]
    HINT = {"U604": "Q603", "R630": "Q603", "R632": "Q603"}
    for ref in PRIORITY:
        if ref in placed or ref not in fmap:
            continue
        fp = fps[fmap[ref][0]]
        side = "bottom" if ref in BOTTOM else "top"
        if ref in HINT and HINT[ref] in placed:
            target = placed[HINT[ref]][:2]
        else:
            target = home_target(ref) or anchor_target(ref, fps, fmap, pins, placed) or (0.0, 0.0)
        spot = auto_place(ref, fp, target, boxes, side, iso_ok=iso_only(ref, pins))
        if spot:
            placed[ref] = spot
            boxes.append((placed_box(fp, *spot), spot[3]))
    # then the remaining ICs, oscillators and inductors (decoupling caps need their pins), then
    # every decoupling cap at its own pin: converter CIN/COUT first, then smallest first
    def area(ref):
        x0, y0, x1, y1 = courtyard(fps[fmap[ref][0]])
        return (x1 - x0) * (y1 - y0)
    def cap_order(r):
        return (0 if any(k in INFO.get(r, {}).get("desc", "") for k in ("CIN", "COUT")) else 1, area(r), r)

    def run_stage(refs):
        for ref in refs:
            fp = fps[fmap[ref][0]]
            side = "bottom" if ref in BOTTOM else "top"
            target = home_target(ref) or anchor_target(ref, fps, fmap, pins, placed) or (0.0, 0.0)
            spot = auto_place(ref, fp, target, boxes, side, iso_ok=iso_only(ref, pins))
            if spot:
                placed[ref] = spot
                boxes.append((placed_box(fp, *spot), spot[3]))
    # the caps of the ICs placed so far take the spots at their pins before anything else
    run_stage(sorted((r for r in HOMES if r not in placed and HOMES[r][0] in placed), key=cap_order))
    # then the remaining ICs, oscillators, inductors and beads, then their caps
    run_stage(sorted((r for r in fmap if r not in placed and (r[0] in "UYL" or r.startswith("FB"))
                      and not r.startswith("LED")), key=lambda r: (-area(r), r)))
    stage = sorted((r for r in HOMES if r not in placed), key=cap_order)
    for ref in stage:
        fp = fps[fmap[ref][0]]
        side = "bottom" if ref in BOTTOM else "top"
        target = home_target(ref) or anchor_target(ref, fps, fmap, pins, placed) or (0.0, 0.0)
        spot = auto_place(ref, fp, target, boxes, side, iso_ok=iso_only(ref, pins))
        if spot:
            placed[ref] = spot
            boxes.append((placed_box(fp, *spot), spot[3]))
    rest = [r for r in fmap if r not in placed]
    # decoupling-type parts (two pins, one of them a ground/supply) first, nearest anchors
    def prio(ref):
        # big parts first (largest courtyard first), then parts on ground (decoupling)
        x0, y0, x1, y1 = courtyard(fps[fmap[ref][0]])
        area = (x1 - x0) * (y1 - y0)
        nets = set(pins.get(ref, {}).values())
        return (0 if area > 12 else 1, -area if area > 12 else 0, 0 if "GND" in nets else 1, ref)
    unplaced = []
    for ref in sorted(rest, key=prio):
        fp = fps[fmap[ref][0]]
        side = "bottom" if ref in BOTTOM else "top"
        target = home_target(ref) or anchor_target(ref, fps, fmap, pins, placed) or \
            ((0.0, 0.0) if side == "bottom" else (0.0, 20.0))
        spot = auto_place(ref, fp, target, boxes, side, iso_ok=iso_only(ref, pins))
        if spot is None:
            unplaced.append(ref)
            continue
        placed[ref] = spot
        boxes.append((placed_box(fp, *spot), spot[3]))
    # second pass for parts with no free spot near their anchor: search wider
    retry, unplaced = unplaced, []
    for ref in retry:
        fp = fps[fmap[ref][0]]
        side = "bottom" if ref in BOTTOM else "top"
        target = home_target(ref) or anchor_target(ref, fps, fmap, pins, placed) or (0.0, 0.0)
        spot = auto_place(ref, fp, target, boxes, side, rmax=40.0, iso_ok=iso_only(ref, pins))
        if spot is None:
            unplaced.append(ref)
            continue
        placed[ref] = spot
        boxes.append((placed_box(fp, *spot), spot[3]))
    out = [{"designator": r, "x": round(x * MIL, 2), "y": round(y * MIL, 2), "rotation": rot,
            "layer": side} for r, (x, y, rot, side) in sorted(placed.items())]
    (HERE / "placement.json").write_text(json.dumps(out, indent=0), encoding="utf-8")
    for p in problems:
        print(p)
    if BASELINE.exists():
        print(f"left their baseline spot (no longer fit): {left_baseline}")
    print(f"{len(placed)} placed ({len(MANUAL)} manual), {len(unplaced)} unplaced: {unplaced[:40]}")
    figure(fps, fmap, placed)


def figure(fps, fmap, placed):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    colors = {"01_": "#d9534f", "02_": "#f0ad4e", "03_": "#5bc0de", "04_": "#5cb85c",
              "05_": "#9467bd", "06_": "#7f7f7f"}
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.add_patch(Circle((0, 0), R_BOARD, fill=False, lw=1.5, ec="#333"))
    ax.add_patch(Circle((0, 0), POCKET_R, fill=False, lw=0.8, ec="#9467bd", ls="--"))
    for hx, hy in HOLES:
        ax.add_patch(Circle((hx, hy), HOLE_KEEPOUT_R, fill=True, fc="#ddd", ec="#555"))
    for ref, (x, y, rot, side) in placed.items():
        fp = fps[fmap[ref][0]]
        x0, y0, x1, y1 = placed_box(fp, x, y, rot, side)
        col = colors.get(fmap[ref][1][:3], "#888")
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=col, ec="k" if side == "top" else "#9467bd",
                               lw=0.4, alpha=0.55 if side == "top" else 0.3))
        if (x1 - x0) * (y1 - y0) > 6:
            ax.text(x, y, ref, ha="center", va="center", fontsize=5.5)
    ax.set_xlim(-38, 38)
    ax.set_ylim(-38, 38)
    ax.set_aspect("equal")
    ax.set_title("GaN Joint Drive Rev A placement (top view; purple outline = motor side)", fontsize=10)
    out = ROOT / "docs" / "figures" / "p4_floorplan.png"
    fig.savefig(out, dpi=160, bbox_inches="tight")
    print(f"figure -> {out}")


if __name__ == "__main__":
    main()
