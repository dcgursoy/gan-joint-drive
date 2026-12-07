"""M6 (9/n): U401's top-right corner pins 48/49/50 (LINK0, LAN_GP3, ECAT_CS_N) and LINK1 (pin 46).
The corner pocket is sealed: on L1 by pin 47's +3V3 trace, C416 and VDD12TX's L1 run at x 6.65 (C416 -> FB404); on L6
by the VDD12TX/VDD33BIAS lanes and the TXNA pull-up stub; on L3 by the PHY lanes. LAN_GP3/ECAT_CS_N's (2/n) escape vias
sat in a region L3 and L6 close off. Fix: VDD12TX's C416 -> FB404 link moves off the corridor between C413 and C420;
LAN_GP3 and ECAT_CS_N leave the top row as a pair through the pocket and that corridor; LINK0 drops into a filled via
in the ring between the pin tips and the exposed pad (the only via spot the corner has)."""
TASKS = [
    ("delete", "VDD12TX", "L1", (6.49, 15.9, 6.81, 18.36)),
    ("delete", "VDD12TX", "L1", (6.49, 9.3, 8.51, 16.26)),
    ("delete", "LAN_GP3", "L1", (3.6, 17.8, 5.3, 18.9)),
    ("delvia", "LAN_GP3", 5.1, 18.75),
    ("delete", "ECAT_CS_N", "L1", (3.1, 17.8, 5.2, 19.4)),
    ("delvia", "ECAT_CS_N", 5.0, 19.4),
    ("keepout", "CORRIDOR", ["L1"], (4.8, 14.6, 7.0, 18.3)),
    ("connect", "VDD12TX", ["via (8.075,17.48)", "FB404-2"], ["L1", "L6"], 0.3),
    ("drop_keepout", "CORRIDOR"),
    # R409/R410 (both 10 k straps, nothing routed on them yet) swap spots: LINK0 leaves the corner inside LINK1, so its
    # strap has to be the western one, or the two straps' runs cross on L6
    ("move", "R409", -2.45, 6.525, 0, [("1", "GND", -0.5, 0.0, 0.5, 0.6), ("2", "LINK0", 0.5, 0.0, 0.5, 0.6)]),
    ("move", "R410", -0.1, 6.525, 0, [("1", "GND", -0.5, 0.0, 0.5, 0.6), ("2", "LINK1", 0.5, 0.0, 0.5, 0.6)]),
    # keep the exposed pad's 6 x 6 GND via field clear on L6
    ("keepout", "EP_FIELD", ["L6"], (-2.85, 10.65, 2.85, 16.35)),
    # LINK0: into the ring under the package edge (U401 body keep-out lifted at that corner only), filled via, L6 to R409
    ("drop_keepout", "U401"),
    ("keepout", "U401a", ["L1"], (-4.0, 9.5, 3.0, 17.5)),
    ("keepout", "U401c", ["L1"], (3.0, 9.5, 4.0, 16.25)),
    ("trk", "LINK0", "L1", [(4.45, 17.25), (3.85, 17.25), (3.54, 16.94), (3.54, 16.65)], 0.15),
    ("via", "LINK0", 3.54, 16.65, 0.45),
    ("connect", "LINK0", ["via (3.54,16.65)", "R409-2"], ["L1", "L6"], 0.15),
    # ECAT_CS_N (outer) and LAN_GP3 (inner) as a pair through the pocket (y 17.4-18.2 between C413 and C416) and the
    # C413/C420 corridor, gaps 0.165-0.2 mm; the router takes over at the corridor's exit (y 16.0)
    # LINK1: pin 46 -> its strap R410 below the chip, on L6
    ("connect", "LINK1", ["U401-46", "R410-2"], ["L1", "L6"], 0.15),
    # the corridor's east side: VDD33BIAS's lane now lands on C420's other via (7.625, 16.88); the one at (7.175, 17.15)
    # narrowed the corridor to 0.725 mm
    ("delvia", "VDD33BIAS", 7.175, 17.15),
    ("delete", "VDD33BIAS", "L6", (6.77, 17.0, 7.33, 17.3)),
    ("trk", "VDD33BIAS", "L6", [(6.825, 17.23), (7.175, 16.88), (7.625, 16.88)], 0.3),
    ("trk", "ECAT_CS_N", "L1", [(3.25, 17.95), (3.25, 18.9), (5.1, 18.9), (5.1, 17.942), (6.52, 17.942), (6.8, 17.662), (6.8, 16.0)], 0.15),
    ("trk", "LAN_GP3", "L1", [(3.75, 17.95), (3.75, 18.55), (4.75, 18.55), (4.75, 17.633), (6.32, 17.633), (6.47, 17.483), (6.47, 16.0)], 0.15),
    # escape vias at the corridor's exit, south of the L6 supply lanes; M7 routes on from them
    ("trk", "ECAT_CS_N", "L1", [(6.8, 16.0), (7.15, 15.65)], 0.15),
    ("via", "ECAT_CS_N", 7.15, 15.65, 0.45),
    ("trk", "LAN_GP3", "L1", [(6.47, 16.0), (6.47, 15.65)], 0.15),
    ("via", "LAN_GP3", 6.47, 15.65, 0.45),
    # LED branches (R411/R412) are left to M7: as placed they would be 29-33 mm L6 diagonals across the MCU side
    ("connect", "LAN_GP3", ["via (6.47,15.65)", "RN401-4"], ["L1", "L6"], 0.15),
    ("connect", "ECAT_CS_N", ["via (7.15,15.65)", "pt:8.5,4.0,L6"], ["L1", "L6"], 0.15),
    ("connect", "LINK0", ["R409-2", "R411-1"], ["L1", "L6"], 0.15),
    ("connect", "LINK1", ["R410-2", "R412-1"], ["L1", "L6"], 0.15),
]
