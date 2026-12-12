"""Phase 3 board rules as data: net classes, differential-pair classes and
design rules for GaN_Joint_Drive.PcbDoc. Values and reasons: design log D-020
to D-023, C-009 to C-011; fab limits: docs/part_verification/phase3/F1_jlcpcb_fab.md.

Run from tools/pcb:  python rules.py
It writes apply_rules.pas, a script body for the Altium MCP run_altium_script
sandbox. The script is idempotent:
  * net classes and differential-pair classes named here are removed and
    re-created, with members added by name. Nets arrive with the Phase 4 netlist
    import; Altium binds class members by name, so the classes are ready now;
  * Altium's default rules are edited in place (they keep their names);
  * every project rule is prefixed GJD_ and removed before being re-added. A
    rule added by script becomes priority 1 of its kind, so rules are added from
    the least to the most specific, and the last one added wins.
Distances are in mm.
"""

from pathlib import Path

OUT = Path(__file__).with_name("apply_rules.pas")
LAYERS = {"L1": "eTopLayer", "L2": "eMidLayer1", "L3": "eMidLayer2", "L4": "eMidLayer3",
          "L5": "eMidLayer4", "L6": "eBottomLayer"}
OUTER, INNER = ("L1", "L6"), ("L2", "L3", "L4", "L5")

# --------------------------------------------------------------- net classes
PH = ["U", "V", "W"]
NET_CLASSES = {
    # can sit above 30 V to GND (bus, phase, high-side gate drive, bus-referenced sense)
    "HV": ["VIN_RAW", "SRC_PROT", "VBUS_IN", "VBUS_FILT", "VBUS", "VS_TPS", "G_Q601", "G_Q602",
           "GATE_PROT", "PU_TPS", "BST_TPS", "RC_G", "SW5", "BST5", "BRAKE_SW", "VBUS_MID",
           "ISNS_BUS_P", "ISNS_BUS_N"]
          + [f"{n}_{p}" for p in PH for n in ("SW", "PH", "HB", "HO", "GH", "BST")]
          + [f"ISNS_{p}_{s}" for p in PH for s in ("P", "N")],
    # phase and bus current paths (C-009: >= 6 mm on L1 and L6, plus L5)
    "POWER_HC": ["VIN_RAW", "SRC_PROT", "VBUS_IN", "VBUS_FILT", "VBUS", "BRAKE_SW"]
                + [f"{n}_{p}" for p in PH for n in ("SW", "PH")],
    # gate-drive loops: short, wide, no vias where avoidable
    "GATE": ["G_Q601", "G_Q602", "GATE_PROT", "BRK_DRV", "BRK_GATE"]
            + [f"{n}_{p}" for p in PH for n in ("GH", "GL", "HO", "LO", "HB", "BST")],
    "SUPPLY": ["+5V", "+3V3", "+3V3A", "SW3", "VDD33TXRX1", "VDD33TXRX2", "VDD33BIAS",
               "VDD12TX", "VDDCR", "OSCVDD12"],
    # EtherCAT cable side of the magnetics: the IEEE 802.3 isolation barrier
    "ECAT_ISO": [f"ECAT_{d}_{x}{s}" for d in ("IN", "OUT") for x in ("TX", "RX") for s in "+-"]
                + [f"{x}{p}_{s}" for p in "AB" for x in ("TX", "RX") for s in ("CP", "CN", "CT2")]
                + ["BS_A", "BS_B"],
    # PHY side of the magnetics (100 ohm pairs, board-referenced)
    "ECAT_PHY": [f"{x}{s}{p}" for p in "AB" for x in ("TX", "RX") for s in "PN"],
}
# differential pairs: name -> (positive net, negative net); objects are created in Phase 4
DIFF_PAIRS = {
    "ECAT_100R": {
        "PA_TX": ("TXPA", "TXNA"), "PA_RX": ("RXPA", "RXNA"),
        "PB_TX": ("TXPB", "TXNB"), "PB_RX": ("RXPB", "RXNB"),
        "PA_TX_CM": ("TXA_CP", "TXA_CN"), "PA_RX_CM": ("RXA_CP", "RXA_CN"),
        "PB_TX_CM": ("TXB_CP", "TXB_CN"), "PB_RX_CM": ("RXB_CP", "RXB_CN"),
        "IN_TX": ("ECAT_IN_TX+", "ECAT_IN_TX-"), "IN_RX": ("ECAT_IN_RX+", "ECAT_IN_RX-"),
        "OUT_TX": ("ECAT_OUT_TX+", "ECAT_OUT_TX-"), "OUT_RX": ("ECAT_OUT_RX+", "ECAT_OUT_RX-"),
    },
    "KELVIN": {f"KS_{p}": (f"ISNS_{p}_P", f"ISNS_{p}_N") for p in PH + ["BUS"]},
}

# --------------------------------------------------------------- rules
NONPAD = "(IsTrack Or IsArc Or IsVia Or IsFill Or IsRegion Or InPolygon)"
EXPOSED = ["J601", "J602", "J101", "J121", "J141", "J604", "J605"]
EXPOSED_Q = "(" + " Or ".join(f"InComponent('{j}')" for j in EXPOSED) + ")"
# parts whose pads sit on both sides of the EtherCAT barrier (sheet 04)
BARRIER_PARTS = ["T401", "T402", "T403", "T404", "C426", "C428", "J401", "J402"]
# each transformer's chip-side nets (pads 1, 2, 5) and cable-side nets (pads 3/4, 6, 7)
XFMR_SIDES = {t: ([f"{x}P{p}", f"{x}N{p}", f"VDD33TXRX{1 if p == 'A' else 2}"],
                  [f"{x}{p}_CP", f"{x}{p}_CN", f"{x}{p}_CT2"])
              for t, x, p in (("T401", "TX", "A"), ("T402", "RX", "A"), ("T403", "TX", "B"), ("T404", "RX", "B"))}

# default rules edited in place: (name, kind, {property: value})
DEFAULT_EDITS = [
    ("Clearance", "clearance", {"gap": 0.15}),
    ("Width", "width", {"layers": {**{l: (0.15, 0.25, 15.0) for l in OUTER},
                                   **{l: (0.14, 0.20, 10.0) for l in INNER}}}),
    ("RoutingVias", "via", {"hole": (0.20, 0.25, 0.40), "dia": (0.45, 0.50, 0.80)}),
    ("HoleSize", "hole", {"min": 0.15, "max": 6.30}),
    ("SolderMaskExpansion", "mask", {"expansion": 0.05}),
    # 0.10 mm nominal (1:1 LDI mask); Altium measured the 0.10 mm webs between same-row pads as 0.09998 mm and
    # flagged them, so the limit sits 5 um below nominal, as for the annular ring (M9 DRC, D-068)
    ("MinimumSolderMaskSliver", "sliver", {"gap": 0.095}),
    ("SilkToSolderMaskClearance", "silkmask", {"gap": 0.15}),
    ("PolygonConnect", "polyconnect", {"style": "relief", "conductor": 0.25, "gap": 0.25, "entries": 4}),
    ("DiffPairsRouting", "diffpair", {"layers": {l: (0.15, 0.20, 0.30, 0.15, 0.20, 0.40) for l in LAYERS},
                                      "uncoupled": 6.0}),
    ("RoutingLayers", "layers", {"off": ["L2", "L4"]}),
    ("Height", "height", {"min": 0.0, "pref": 6.0, "max": 12.0}),
    # The footprints have no 3D bodies, so Altium checks the box of all of a part's primitives.
    # The courtyard (IPC-7351B nominal, 0.25 mm excess) encloses all of them, so the spacing is
    # already in it: courtyards may touch, not overlap (D-028).
    ("ComponentClearance", "component", {"gap": 0.0, "vgap": 0.254}),
]

# --------------------------------------------------------------- HV voltage domains (D-025)
# Nets that stay within ~15 V of each other: a pad of one next to a pad of another needs only
# the board default. Every other pair of HV nets can see the full 60 V (VBUS vs a switch node
# with its low side on; the protection source swinging below ground on reverse polarity...).
# Not in any domain: BRAKE_SW (0..60 V), VBUS_MID (half bus), BST_x (5 V node beside a 60 V diode).
HV_DOMAINS = {
    "IN": ["VIN_RAW", "VS_TPS"],
    "PROT": ["SRC_PROT", "G_Q601", "G_Q602", "GATE_PROT", "PU_TPS", "BST_TPS", "RC_G"],
    "BUS": ["VBUS_IN", "VBUS_FILT", "VBUS", "ISNS_BUS_P", "ISNS_BUS_N"],
    **{p: [f"{n}_{p}" for n in ("SW", "PH", "HB", "HO", "GH")] + [f"ISNS_{p}_P", f"ISNS_{p}_N"]
       for p in PH},
    "BUCK": ["SW5", "BST5"],
}
NET_CLASSES.update({f"HVD_{d}": nets for d, nets in HV_DOMAINS.items()})
# hot loop per phase: the two EPC2367 and the phase's bus caps (6 x 1210 + 2 x 0603)
HOTLOOP = {p: [f"Q1{n}1", f"Q1{n}2"] + [f"C1{n}{k}" for k in range(4, 10)] + [f"C1{n + 1}0", f"C1{n + 1}1"]
           for p, n in (("U", 0), ("V", 2), ("W", 4))}
HOTLOOP_Q = {p: "(" + " Or ".join(f"InComponent('{d}')" for d in refs) + ")" for p, refs in HOTLOOP.items()}


def part_pin_nets(pt):
    """Pin number -> net for every pin of a generator part, stacked pins included: the
    generator names one pin of a stack, and the others share its electrical end."""
    at = {}
    for key, net in pt.nets.items():
        if not net:
            continue
        for _, x, y, _ in pt.pin_ends(key):
            at[(x, y)] = net.lstrip("=~")
    out = {}
    for p in pt.sym.pins:
        for _, x, y, _ in pt.pin_ends(p.number):
            if (x, y) in at:
                out[p.number] = at[(x, y)]
    return out


def hv_pad_rules():
    """HV parts whose own pads of different domains sit closer than 0.5 mm: they get a
    same-part exemption. Pads come from the footprint records, nets from the schematic
    generator; gaps are edge to edge between pad boxes (rotation does not change them)."""
    import importlib
    import math
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "schgen"))
    import footprints as F
    from build_sheets import ALL
    fps = {fp["footprint"]: fp for fp in F.load()}
    fmap = {}
    for line in Path(__file__).with_name("footprint_map.tsv").read_text(encoding="utf-8").splitlines():
        ref, fp, *_ = line.split("\t")
        fmap[ref] = fp
    pins = {}
    for name in ALL:
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError:
            continue
        for pt in mod.build().parts:
            pins[pt.ref] = part_pin_nets(pt)
    hv = set(NET_CLASSES["HV"])
    dom = {n: d for d, nets in HV_DOMAINS.items() for n in nets}
    out = []
    for ref, fpname in sorted(fmap.items()):
        nets = pins.get(ref, {})
        if not any(n in hv for n in nets.values()):
            continue
        pads = [(p, nets.get(p["name"])) for p in fps[fpname]["pads"] if p["name"]]
        best = None
        for i in range(len(pads)):
            for j in range(i + 1, len(pads)):
                (pa, na), (pb, nb) = pads[i], pads[j]
                if na == nb or not (na in hv or nb in hv):
                    continue
                if na in dom and dom.get(na) == dom.get(nb):
                    continue
                a, b = F.pad_box(pa), F.pad_box(pb)
                dx = max(a[0] - b[2], b[0] - a[2], 0)
                dy = max(a[1] - b[3], b[1] - a[3], 0)
                g = math.hypot(dx, dy)
                best = g if best is None else min(best, g)
        if best is not None and best < 0.5 - 1e-9:
            out.append((ref, best))
    return out


HV_PARTS = hv_pad_rules()

# project rules, added in this order (last added = highest priority of its kind)
RULES = [
    # clearance: HV copper (non-pad objects) 0.25 mm = 2x IPC-2221B B4 (masked external)
    # and 2.5x B1 (internal); pads of a footprint keep the part's own spacing
    ("GJD_Clr_HV_a", "clearance", "InNetClass('HV')", NONPAD, {"gap": 0.25},
     "HV copper to other nets: 0.25 mm (D-021)"),
    ("GJD_Clr_HV_b", "clearance", f"InNetClass('HV') And {NONPAD}", "All", {"gap": 0.25},
     "HV copper to other nets: 0.25 mm (D-021)"),
    # HV pads (Q-011 option (a), D-025): 0.5 mm (IPC-2221B A6, 51-100 V uncoated leads)
    # between an HV pad and any pad of another net, then, at higher priority:
    #   * same voltage domain (nets within ~15 V of each other): the board default;
    #   * each phase's hot loop (its two EPC2367 and their bus caps): 0.25 mm, so the GaN
    #     power loop stays as small as the EPC layout asks (the approved exception);
    #   * pads inside one HV part whose own different-domain gaps are under 0.5 mm: the
    #     part's own spacing (computed from the land patterns, see hv_pad_rules()).
    ("GJD_Clr_HV_pads", "clearance", "InNetClass('HV') And IsPad", "IsPad", {"gap": 0.50},
     "HV pad to another net's pad: 0.5 mm, IPC-2221B A6 (D-025)"),
    *[(f"GJD_Clr_HVD_{d}", "clearance", f"InNetClass('HVD_{d}')", f"InNetClass('HVD_{d}')",
       {"gap": 0.15}, f"Same voltage domain {d}: board default (D-025)") for d in HV_DOMAINS],
    *[(f"GJD_Clr_HV_hotloop_{ph}", "clearance", f"{q} And IsPad", f"{q} And IsPad", {"gap": 0.25},
       f"Phase {ph} GaN power loop: 0.25 mm (D-025, Q-011 exception)")
      for ph, q in HOTLOOP_Q.items()],
    *[(f"GJD_Clr_HV_part_{d}", "clearance", f"InComponent('{d}') And IsPad", f"InComponent('{d}') And IsPad",
       {"gap": 0.15}, f"{d}: HV pads at the part's own spacing ({g:.2f} mm) (D-025)")
      for d, g in HV_PARTS],
    ("GJD_Clr_ExposedPads", "clearance", f"{EXPOSED_Q} And IsPad", "All", {"gap": 0.60},
     "Unmasked plated holes for wires: IPC-2221B B2 0.6 mm (D-021)"),
    # EtherCAT barrier, written with priority instead of a negated scope: the 2 mm
    # rules cover class to anything, and GJD_Clr_ISO_within, added after them
    # (higher priority), returns pairs wholly inside the class to the board
    # default. Same intent as "ISO to Not ISO", nothing to negate.
    # Process rule learned on the coupon (2026-12-06): objects and nets created
    # by script are judged on stale scope data until the board is reloaded (a
    # negated class test matched ECAT tracks, and the batch DRC flagged
    # ECAT_IN_TX+ to ECAT_IN_TX- at 2 mm). Save and reload before any DRC that
    # counts.
    ("GJD_Clr_ISO_a", "clearance", "InNetClass('ECAT_ISO')", NONPAD,
     {"gap": 2.0}, "EtherCAT isolation barrier: 2.0 mm on all layers (D-022)"),
    ("GJD_Clr_ISO_b", "clearance", f"InNetClass('ECAT_ISO') And {NONPAD}", "All",
     {"gap": 2.0}, "EtherCAT isolation barrier: 2.0 mm on all layers (D-022)"),
    # pads: an ISO pad is 2.0 mm from a pad of any other net, except pad pairs
    # inside one of the parts that straddle the barrier (transformer cable vs PHY
    # pins, Bob-Smith cap BS vs CHASSIS, connector pins vs its no-net anchors).
    # Altium's "ignore pad to pad within a footprint" flag
    # (IGNOREPADTOPADCLEARANCEINFOOTPRINT in the saved rule) is not reachable from
    # scripts, so each barrier part gets its own same-part exemption.
    ("GJD_Clr_ISO_pads", "clearance", "InNetClass('ECAT_ISO') And IsPad", "IsPad",
     {"gap": 2.0}, "EtherCAT isolation barrier, pad to pad (D-022)"),
    *[(f"GJD_Clr_ISO_part_{d}", "clearance", f"InComponent('{d}') And IsPad", f"InComponent('{d}') And IsPad",
       {"gap": 0.15}, f"{d} straddles the barrier: its own pad spacing (D-022)") for d in BARRIER_PARTS],
    ("GJD_Clr_ISO_within", "clearance", "InNetClass('ECAT_ISO')", "InNetClass('ECAT_ISO')",
     {"gap": 0.15}, "Cable side to cable side: board default (D-022)"),
    # Copper that lands on a transformer's pads, near that transformer's other-side pads (M6,
    # D-043). The SM453229 holds the barrier with its own pad spacing: 1.535 mm from pad 2 (chip
    # side) to pad 3 (cable side CT), 1.61 mm from pad 5 (chip CT) to pad 6. Any track on pad 2 or
    # pad 5 is therefore closer than 2 mm to the part's own cable-side pads, and any track on
    # pads 3/4/6/7 closer than 2 mm to its chip-side pads. Between one transformer's two sides
    # (and only the nets on that transformer) the copper keeps 1.5 mm, under the part's own
    # spacing; everything else keeps the 2 mm barrier.
    *[(f"GJD_Clr_ISO_xfmr_{t}_{k}", "clearance", a, b, {"gap": 1.5},
       f"{t}: copper on its pads vs its other-side pads, under the part's own 1.535 mm (D-043)")
      for t, (chip, cable) in XFMR_SIDES.items()
      for k, (a, b) in {
          "a": (f"InComponent('{t}') And IsPad And ({' Or '.join(f'InNet({n!r})' for n in cable)})",
                f"({' Or '.join(f'InNet({n!r})' for n in chip)}) And {NONPAD}"),
          "b": (f"({' Or '.join(f'InNet({n!r})' for n in cable)}) And {NONPAD}",
                f"InComponent('{t}') And IsPad And ({' Or '.join(f'InNet({n!r})' for n in chip)})"),
      }.items()],
    # Keep-outs that overlap each other forbid nothing more (the top mounting hole's all-layer
    # ring reaches 0.4 mm into both EtherCAT inner-layer voids); Altium's online DRC reports
    # them as clearance hits, so keep-out to keep-out has no gap (D-028, found 2026-12-07).
    ("GJD_Clr_KeepoutOverlap", "clearance", "IsKeepOut", "IsKeepOut", {"gap": 0.0},
     "Keep-out to keep-out: overlap allowed (D-028)"),
    # Tag-Connect: the footprint's no-track rectangle between the contacts touches its own
    # contacts by design; it still keeps every other object out (D-024, D-028).
    ("GJD_Clr_J301_self", "clearance", "InComponent('J301') And IsKeepOut", "InComponent('J301') And IsPad",
     {"gap": 0.0}, "Tag-Connect keep-out to its own pads (D-024)"),
    # Mounting holes: each 2.7 mm non-plated hole sits inside its own 6 mm all-layer keep-out
    # ring (board_features.pas). Only these pads have holes over 2.6 mm (the wire pads are 2.3).
    ("GJD_Clr_MH_self", "clearance", "IsKeepOut", "IsPad And (AsMM(HoleSize) > 2.6)",
     {"gap": 0.0}, "Mounting hole inside its own keep-out (D-027, Q-013)"),
    # gate-drive tracks leaving the LMG1210's 0.25 mm pins at 0.5 mm pitch: a 0.3 mm gate-class
    # track keeps 0.225 mm to the neighbouring pin (HB beside the unconnected pin 11, BST beside
    # FAULT_N), under the 0.25 mm HV-copper rule meant for long runs. Gate-class copper to the
    # driver's own pads: 0.2 mm (still above the 0.15 mm the driver's pads keep from each other;
    # Phase 5, M3).
    ("GJD_Clr_drive_pins", "clearance", "InNetClass('GATE')",
     "IsPad And (InComponent('U101') Or InComponent('U121') Or InComponent('U141'))", {"gap": 0.2},
     "Gate-class copper to the LMG1210's own pads: 0.2 mm (M3)"),
    # the Bob-Smith caps' non-plated slots are unnamed pads, so the 2 mm barrier rule above would
    # hold every BS track 2 mm from them and no track could reach the caps' BS pads, 0.5 mm away
    # (found in M6, D-045). A slot is a hole, not a conductor: the hole clearance applies.
    ("GJD_Clr_ISO_slots", "clearance", f"InNetClass('ECAT_ISO') And {NONPAD}",
     "(InComponent('C426') Or InComponent('C428')) And IsPad And (HoleSize > 0)", {"gap": 0.25},
     "Bob-Smith caps' slots: hole clearance, not the barrier (D-045)"),
    ("GJD_Clr_ISO_keepouts", "clearance", "InNetClass('ECAT_ISO')", "IsKeepOut", {"gap": 0.15},
     "keep-out regions are not copper: the Bob-Smith vias and L6 links sit in openings of the zone keep-outs (D-045)"),
    # width
    ("GJD_W_Supply", "width", "InNetClass('SUPPLY')", "", {"all": (0.30, 0.50, 5.0)}, "Supply rails"),
    ("GJD_W_Gate", "width", "InNetClass('GATE')", "", {"all": (0.30, 0.40, 2.0)}, "Gate-drive loops"),
    ("GJD_W_Power", "width", "InNetClass('POWER_HC')", "", {"all": (0.50, 6.0, 30.0)},
     "Phase and bus paths: 6 mm preferred (C-009); pours preferred"),
    # the switch nodes' power path is all pour (M2, D-032), and pours are not held to track
    # widths; the only SW tracks are the gate-drive returns (driver HS pins, Kelvin via), which
    # carry the gate-charge pulses and must land on 0.35 mm pins at 0.5 mm pitch (Phase 5, M3)
    ("GJD_W_SWDrive", "width", "InNet('SW_U') Or InNet('SW_V') Or InNet('SW_W')", "",
     {"all": (0.25, 0.40, 30.0)}, "Switch-node tracks are gate-drive returns only (M3)"),
    # the input chain's power path (J601 -> Q601 -> Q602) is all pour (M5: VIN_RAW/SRC_PROT L1 and
    # L6 pours, no tracks); its only tracks are U601's taps: CS+/CS- Kelvin lines, SRC (pin 13),
    # the VS filter and divider feeds, carrying uA to mA and the PD gate-discharge pulses. They
    # land on the TPS48000's 0.3 mm pins at 0.5 mm pitch beside pins of another HV domain, which
    # leaves 0.2 mm for the 0.25 mm HV gap (Phase 5, M5, D-042)
    ("GJD_W_ProtSense", "width", "InNet('VIN_RAW') Or InNet('SRC_PROT')", "",
     {"all": (0.20, 0.25, 30.0)}, "Input-chain tracks are U601's sense and bias taps only (M5)"),
    # the LAN9252's own supply nets leave its 0.3 mm top-row pins at 0.5 mm pitch between the PHY
    # pairs' staggered vias, which leaves 0.2 mm; each escape is under 1.5 mm into a via and a
    # mini-plane (Microchip RC614955). Load: the TX drivers' 82 mA for both ports is the largest
    # (M6, D-043)
    ("GJD_W_LANSupply", "width",
     "InNet('VDD33TXRX1') Or InNet('VDD33TXRX2') Or InNet('VDD33BIAS') Or InNet('VDD12TX') Or InNet('VDDCR') "
     "Or InNet('OSCVDD12')", "", {"all": (0.20, 0.30, 5.0)}, "LAN9252 supply escapes between its PHY pins (M6)"),
    # vias
    ("GJD_Via_Power", "via", "InNetClass('POWER_HC') Or InNet('GND')", "",
     {"hole": (0.30, 0.30, 0.40), "dia": (0.55, 0.60, 0.80)},
     "Power vias 0.3/0.6 mm: about 1 A each at 20 C rise (C-011)"),
    # the smallest via the via rule allows (0.2 / 0.45) leaves exactly 0.125 mm; Altium measures it as 0.12499 after
    # unit rounding and flagged every such via (140), so the limit sits 5 um below nominal (Phase 5 audit, 2026-12-08)
    ("GJD_AnnularRing", "annular", "All", "", {"min": 0.120}, "Via 0.2/0.45 leaves 0.125 mm nominal; 0.120 absorbs unit rounding"),
    # plated through-hole pads on 2 oz outer copper: JLCPCB asks >= 0.254 mm (F1 sec. 3);
    # HoleSize > 0 keeps SMD pads out (checked on test pads, 2026-12-06)
    ("GJD_AnnularRing_PTH", "annular", "IsPad And (HoleSize > 0)", "", {"min": 0.254},
     "PTH pads, 2 oz outer: 0.254 mm min (JLCPCB)"),
    # vias are filled and capped (POFV, D-032) and tented (D-055); -0.508 mm closes the opening of any via up to
    # 1.0 mm. Test points are free pads with their own openings (D-060). Added in M9 (D-068)
    ("GJD_Mask_ViaTent", "mask", "IsVia", "", {"expansion": -0.508}, "Tent every via (POFV, D-032/D-055)"),
    # polygon connect
    ("GJD_Poly_Power", "polyconnect", "InNetClass('POWER_HC')", "All", {"style": "direct"},
     "Direct connect on the current paths"),
    # GND vias and plated GND holes (the 14 AWG ground wire pad) join the pours solidly: the
    # power-loop and return-current paths must not pass through four 0.25 mm relief spokes
    # (Phase 5, M1)
    ("GJD_Poly_GNDThru", "polyconnect", "(IsVia Or (IsPad And (HoleSize > 0))) And InNet('GND')", "All",
     {"style": "direct"}, "GND vias and plated GND holes: direct connect"),
    # the 1210 caps' GND pads (DC-link row, converter in/out caps) join the GND pours solidly:
    # low loop inductance, and the 0.25 mm relief gaps left no room for the band over the row
    # (Phase 5, M2). 1210 is large enough not to tombstone on a solid joint.
    ("GJD_Poly_CapGND", "polyconnect", "InNet('GND') And HasFootprint('C1210')", "All",
     {"style": "direct"}, "1210 cap GND pads: direct connect"),
    # the LAN9252 PHY supply mini-planes on L5 (M6 7/n, D-043) take their vias solidly: the
    # plane's narrow sections (the bridge north of FB401's +3V3 via) carry vias, and four
    # 0.25 mm relief gaps round each one cut the copper into pieces joined only by spokes
    # VDDCR added in M9 (D-068): the via at (6.475, 13.45) sits in a 0.7 mm tab of VDDCR_L3, too narrow for a
    # relief ring, so it (and U401's VDDCR pin behind it) stayed off the pour
    ("GJD_Poly_LANPlanes", "polyconnect", "IsVia And (InNet('VDD33TXRX1') Or InNet('VDD33TXRX2') Or InNet('VDDCR'))", "All",
     {"style": "direct"}, "LAN supply plane vias (VDD33TXRX1/2, VDDCR): direct connect"),
    # differential pairs
    ("GJD_DP_Kelvin", "diffpair", "InDifferentialPairClass('KELVIN')", "",
     {"layers": {l: (0.15, 0.20, 0.30, 0.15, 0.20, 0.30) for l in LAYERS}, "uncoupled": 15.0},
     "Shunt Kelvin sense pairs: tightly coupled, not impedance controlled; 15 mm uncoupled (Q-016 (a))"),
    ("GJD_DP_ECAT", "diffpair", "InDifferentialPairClass('ECAT_100R')", "",
     {"layers": {"L3": (0.13, 0.1445, 0.16, 0.19, 0.2032, 0.22),
                 **{l: (0.15, 0.15, 0.20, 0.20, 0.20, 0.30) for l in ("L1", "L2", "L4", "L5", "L6")}},
      "uncoupled": 3.0},
     "100 ohm on L3 (JLCPCB solver, JLC061621-3313); L1/L6 breakout only"),
    # routing layers: PHY-side pairs on L1 (breakout) and L3 (100 ohm stripline);
    # cable-side nets on L1 only, because every other layer is voided under the
    # cable-side zone (D-022: the clearance rule is in-plane only)
    # L6 joined in M6 (D-043, Q-023 (a)): the 49.9 ohm pull-up stubs, placed far from the pairs, cross
    # the pairs' own L3 transitions on L6; the pairs themselves run on L3 with L1 breakouts as built
    ("GJD_Layers_ECAT", "layers", "InNetClass('ECAT_PHY')", "",
     {"off": ["L2", "L4", "L5"]}, "Pairs on L3 (ECAT-4), L1 breakouts, L6 for the pull-up stubs (D-043)"),
    ("GJD_Layers_ECAT_ISO", "layers", "InNetClass('ECAT_ISO')", "",
     {"off": ["L2", "L3", "L4", "L5", "L6"]}, "Cable side on L1 only, inner layers voided (D-022)"),
    # the Bob-Smith nets (centre taps and the BS node) may also use L6 inside the zones (Q-025 (a),
    # D-045): every transmit or receive path is an unbroken wall on L1, and each port's Bob-Smith
    # parts sit on both sides of one. L6 is opened for them through narrow channels in the zone's
    # keep-out; L2-L5 only around their vias. The differential pairs stay on L1.
    ("GJD_Layers_BobSmith", "layers",
     "InNet('TXA_CT2') Or InNet('RXA_CT2') Or InNet('BS_A') Or InNet('TXB_CT2') Or InNet('RXB_CT2') Or InNet('BS_B')", "",
     {"off": ["L2", "L3", "L4", "L5"]}, "Bob-Smith nets: L1, and L6 through the zone channels (Q-025, D-045)"),
    # board edge
    ("GJD_Outline", "outline", "All", "", {"gap": 0.5}, "Copper to board edge 0.5 mm (fab 0.2 mm)"),
    # bottom-side height (MEC-5)
    ("GJD_Height_Bottom", "height", "IsComponent And OnLayer('L6_BOT')", "", {"min": 0.0, "pref": 1.0, "max": 1.5},
     "Motor-side face: 1.5 mm max (MEC-5)"),
]
# intra-pair length matching, one rule per EtherCAT pair (ECAT-5: <= 0.5 mm)
for name, (p, n) in DIFF_PAIRS["ECAT_100R"].items():
    RULES.append((f"GJD_Match_{name}", "matched", f"InNet('{p}') Or InNet('{n}')", "",
                  {"tol": 0.5}, f"ECAT-5 intra-pair skew <= 0.5 mm ({name})"))


# --------------------------------------------------------------- emitter
def q(s):
    return "'" + s.replace("'", "''") + "'"


def factory(kind):
    return {"clearance": "eRule_Clearance", "width": "eRule_MaxMinWidth", "via": "eRule_RoutingViaStyle",
            "hole": "eRule_MaxMinHoleSize", "mask": "eRule_SolderMaskExpansion",
            "sliver": "eRule_MinimumSolderMaskSliver", "silkmask": "eRule_SilkToSolderMaskClearance",
            "polyconnect": "eRule_PolygonConnectStyle", "diffpair": "eRule_DifferentialPairsRouting",
            "layers": "eRule_RoutingLayers", "outline": "eRule_BoardOutlineClearance",
            "annular": "eRule_MinimumAnnularRing", "matched": "eRule_MatchedLengths",
            "height": "eRule_MaxMinHeight", "component": "eRule_ComponentClearance"}[kind]


def setters(kind, v):
    out = []
    if kind == "clearance":
        out.append(f"R.Gap := MM({v['gap']});")
    elif kind == "width":
        per = v.get("layers") or {l: v["all"] for l in LAYERS}
        for l, (mn, pf, mx) in per.items():
            L = LAYERS[l]
            out += [f"R.MinWidth({L}) := MM({mn});", f"R.MaxWidth({L}) := MM({mx});",
                    f"R.FavoredWidth({L}) := MM({pf});"]
    elif kind == "via":
        (hmn, hpf, hmx), (dmn, dpf, dmx) = v["hole"], v["dia"]
        out += [f"R.MinHoleWidth := MM({hmn});", f"R.MaxHoleWidth := MM({hmx});",
                f"R.PreferedHoleWidth := MM({hpf});", f"R.MinWidth := MM({dmn});",
                f"R.MaxWidth := MM({dmx});", f"R.PreferedWidth := MM({dpf});"]
    elif kind == "hole":
        out += [f"R.MinLimit := MM({v['min']});", f"R.MaxLimit := MM({v['max']});"]
    elif kind == "mask":
        out.append(f"R.Expansion := MM({v['expansion']});")
    elif kind == "sliver":
        out.append(f"R.MinSolderMaskSliver := MM({v['gap']});")
    elif kind == "silkmask":
        out.append(f"R.SilkToMaskGap := MM({v['gap']});")
    elif kind == "polyconnect":
        if v["style"] == "direct":
            out.append("R.ConnectStyle := eDirectConnectToPlane;")
        else:
            out += ["R.ConnectStyle := eReliefConnectToPlane;",
                    f"R.ReliefConductorWidth := MM({v['conductor']});",
                    f"R.ReliefAirGap := MM({v['gap']});", f"R.ReliefEntries := {v['entries']};"]
    elif kind == "diffpair":
        for l, (wmn, wpf, wmx, gmn, gpf, gmx) in v["layers"].items():
            L = LAYERS[l]
            out += [f"R.MinWidth({L}) := MM({wmn});", f"R.MaxWidth({L}) := MM({wmx});",
                    f"R.PreferedWidth({L}) := MM({wpf});", f"R.MinGap({L}) := MM({gmn});",
                    f"R.MaxGap({L}) := MM({gmx});", f"R.PreferedGap({L}) := MM({gpf});"]
        out.append(f"R.MaxUncoupledLength := MM({v['uncoupled']});")
    elif kind == "layers":
        for l, L in LAYERS.items():
            out.append(f"R.RoutingLayers({L}) := {'False' if l in v['off'] else 'True'};")
    elif kind == "outline":
        # this rule keeps a per-object table; the generic Gap alone is not used
        for obj in ("Track", "Arc", "Via", "Fill", "Region", "SMDPad", "THPad"):
            out.append(f"R.SetClearance(eObjectClearanceID_{obj}, eObjectClearanceID_OutlineEdge, MM({v['gap']}));")
        out.append(f"R.Gap := MM({v['gap']});")
    elif kind == "annular":
        out.append(f"R.Minimum := MM({v['min']});")
    elif kind == "matched":
        out.append(f"R.Tolerance := MM({v['tol']});")
    elif kind == "height":
        out += [f"R.MinHeight := MM({v['min']});", f"R.MaxHeight := MM({v['max']});",
                f"R.PreferedHeight := MM({v['pref']});"]
    elif kind == "component":
        out += [f"R.Gap := MM({v['gap']});", f"R.VerticalGap := MM({v['vgap']});"]
    return out


def emit(only=None):
    """only=None: everything (apply_rules.pas). only="clearance": the classes and the GJD
    clearance rules only (apply_rules_clearance.pas), removed and re-added in order, so their
    priorities come out as with the full script; the other rules are left alone."""
    rules = [r for r in RULES if only is None or r[1] == only]
    L = ["// Generated by tools/pcb/rules.py: do not edit by hand.",
         "var", "    Board, It, O, R, C : IDispatch;", "    Victims : TInterfaceList;", "    i, nR, nC : Integer;",
         "    Ours : TStringList;", "",
         "function FindRule(Name : String) : IDispatch;", "var", "    It2, O2 : IDispatch;", "begin",
         "    Result := nil;", "    It2 := Board.BoardIterator_Create;",
         "    It2.AddFilter_ObjectSet(MkSet(eRuleObject));", "    It2.AddFilter_LayerSet(AllLayers);",
         "    It2.AddFilter_Method(eProcessAll);", "    O2 := It2.FirstPCBObject;",
         "    while O2 <> nil do", "    begin", "        if O2.Name = Name then Result := O2;",
         "        O2 := It2.NextPCBObject;", "    end;", "    Board.BoardIterator_Destroy(It2);", "end;", "",
         "procedure AddR(Rr : IDispatch);", "begin", "    Board.AddPCBObject(Rr);",
         "    PCBServer.SendMessageToRobots(Board.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, Rr.I_ObjectAddress);",
         "    nR := nR + 1;", "end;", "",
         "Board := PCBServer.GetPCBBoardByPath('C:\\Users\\Public\\Documents\\Altium\\GaN_Joint_Drive\\GaN_Joint_Drive.PcbDoc');",
         "nR := 0;", "nC := 0;", "Ours := TStringList.Create;"]
    for c in list(NET_CLASSES) + list(DIFF_PAIRS):
        L.append(f"Ours.Add({q(c)});")
    L += ["PCBServer.PreProcess;",
          "// remove our previous rules and classes",
          "Victims := TInterfaceList.Create;", "It := Board.BoardIterator_Create;",
          "It.AddFilter_ObjectSet(MkSet(eRuleObject, eClassObject));", "It.AddFilter_LayerSet(AllLayers);",
          "It.AddFilter_Method(eProcessAll);", "O := It.FirstPCBObject;", "while O <> nil do", "begin",
          ("    if (O.ObjectId = eRuleObject) and (Copy(O.Name, 1, 8) = 'GJD_Clr_') then Victims.Add(O);"
           if only == "clearance" else
           "    if (O.ObjectId = eRuleObject) and (Copy(O.Name, 1, 4) = 'GJD_') then Victims.Add(O);"),
          "    if (O.ObjectId = eClassObject) and (Ours.IndexOf(O.Name) >= 0) then Victims.Add(O);",
          "    O := It.NextPCBObject;", "end;", "Board.BoardIterator_Destroy(It);",
          "for i := 0 to Victims.Count - 1 do", "begin", "    O := Victims.Items[i];",
          "    Board.RemovePCBObject(O);",
          "    PCBServer.SendMessageToRobots(Board.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, O.I_ObjectAddress);",
          "end;", "Victims.Free;", "SandboxLog('removed old');"]
    # classes
    for name, members in NET_CLASSES.items():
        L += ["C := PCBServer.PCBClassFactoryByClassMember(eClassMemberKind_Net);", "C.SuperClass := False;",
              f"C.Name := {q(name)};"]
        L += [f"C.AddMemberByName({q(m)});" for m in dict.fromkeys(members)]
        L += ["Board.AddPCBObject(C);", "nC := nC + 1;"]
    for name, pairs in DIFF_PAIRS.items():
        L += ["C := PCBServer.PCBClassFactoryByClassMember(eClassMemberKind_DifferentialPair);",
              "C.SuperClass := False;", f"C.Name := {q(name)};"]
        L += [f"C.AddMemberByName({q(p)});" for p in pairs]
        L += ["Board.AddPCBObject(C);", "nC := nC + 1;"]
    L.append("SandboxLog('classes');")
    # default edits
    for name, kind, v in (DEFAULT_EDITS if only is None else []):
        L += [f"R := FindRule({q(name)});", "if R <> nil then", "begin",
              "    PCBServer.SendMessageToRobots(R.I_ObjectAddress, c_Broadcast, PCBM_BeginModify, c_NoEventData);"]
        L += ["    " + s for s in setters(kind, v)]
        L += ["    PCBServer.SendMessageToRobots(R.I_ObjectAddress, c_Broadcast, PCBM_EndModify, c_NoEventData);",
              "end", f"else SandboxLog('missing default {name}');", f"SandboxLog('edited {name}');"]
    # project rules
    for name, kind, s1, s2, v, comment in rules:
        L += [f"R := PCBServer.PCBRuleFactory({factory(kind)});", f"R.Name := {q(name)};",
              f"R.Scope1Expression := {q(s1)};"]
        if s2:
            L.append(f"R.Scope2Expression := {q(s2)};")
        L.append(f"R.Comment := {q(comment)};")
        L += setters(kind, v)
        L += ["AddR(R);", f"SandboxLog('added {name}');"]
    L += ["PCBServer.PostProcess;", "Ours.Free;",
          "SaveDoc('C:\\Users\\Public\\Documents\\Altium\\GaN_Joint_Drive\\GaN_Joint_Drive.PcbDoc');",
          "ResultText := 'classes=' + IntToStr(nC) + ' rules added=' + IntToStr(nR);"]
    out = OUT if only is None else OUT.with_name(f"apply_rules_{only}.pas")
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{out.name}: {len(NET_CLASSES)} net classes, {len(DIFF_PAIRS)} diff-pair classes, "
          f"{len(DEFAULT_EDITS) if only is None else 0} default edits, {len(rules)} project rules, {len(L)} lines")


if __name__ == "__main__":
    emit()
    emit("clearance")
