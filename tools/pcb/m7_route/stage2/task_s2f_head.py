"""M7 stage 2, trial e (D-050): the LM5163 input moves from VBUS_FILT to VBUS (fed from the band's east end on L6),
which removes the 41 mm VBUS_FILT run on L3 under the MCU's south row; FAULT_N's MCU link moves off the MCU's pin
ring to L6; then the ADC lines."""
A5 = ["L1", "L3", "L5", "L6"]
W = 0.15
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    # D-050: U602's input side becomes VBUS; the L3 VBUS_FILT run goes, an L6 feed comes up the east end
    ("padnet", "U602-2", "VBUS"), ("padnet", "C607-2", "VBUS"), ("padnet", "C608-2", "VBUS"), ("padnet", "R615-2", "VBUS"),
    ("renet", "VBUS_FILT", "VBUS", (27.0, 3.5, 34.0, 15.0)),
    ("delete", "VBUS_FILT", "L3", (-8, -1, 31, 6)),
    ("delvia", "VBUS_FILT", -7.3, 3.0),
    ("delete", "VBUS", "L3", (30.5, 3.8, 30.6, 5.1)),
    ("trk", "VBUS", "L6", [(29.6, -6.0), (30.545, -5.05), (30.545, 5.0)], 0.5),
    # FAULT_N's comparator-to-MCU link moves off the MCU's pin ring to L6, north of the PWM escape vias
    ("delete", "FAULT_N", "L1", (9.4, 2.6, 18.7, 7.55)),
    ("delete", "FAULT_N", "L6", (6.55, 2.65, 9.5, 3.6)),
    ("delvia", "FAULT_N", 9.45, 2.7),
    ("connect", "FAULT_N", ["via (6.6,3.45)", "pt:10.5,9.9,L6", "via (18.6,7.7)"], ["L6", "L3"], 0.2),
]
