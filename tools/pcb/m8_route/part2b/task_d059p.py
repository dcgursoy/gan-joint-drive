"""D-059 p: LED_PWR_A re-route; the f3 route ran on L5 through the VDD33TXRX2 mini-plane and split it. Run with
L5_FULL=VDD33TXRX1,VDD33TXRX2 so the LAN mini-planes are solid obstacles."""
A5 = ["L1", "L3", "L5", "L6"]
W = 0.15
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    ("delete", "LED_PWR_A", "L1", (-19.3, 28.4, -19.1, 28.55)), ("delete", "LED_PWR_A", "L1", (-15.2, 18.4, -14.8, 18.5)),
    ("delete", "LED_PWR_A", "L5", (-19.5, 18.4, -15.0, 28.5)),
    ("delvia", "LED_PWR_A", -19.2, 28.45), ("delvia", "LED_PWR_A", -15.1, 18.45),
    ("join", "LED_PWR_A", A5, W, 0.45),
]
