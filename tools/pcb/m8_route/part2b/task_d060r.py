"""D-060 r: MOSI's tail re-routed so MCU pin 46 (UART_TX) can reach a test pad west of it. The tail (L3 (6.5,2.6) ->
via (8.15,4.25) -> L6 -> via (10.05,6.25) -> pin 42's inner end) goes; UART_TX's stub and a 0.6 mm L1 test pad (a zero-
length 0.6 track as its stand-in) are placed first; then MOSI re-joins."""
A5 = ["L1", "L3", "L5", "L6"]
W = 0.15
TASKS = [
    ("tkeepout", "S_SW_U", ["L3"], (-25.3, -17.95, -20.0, -13.3)),
    ("tkeepout", "S_SW_V", ["L3"], (-7.3, -17.95, -2.0, -13.3)),
    ("tkeepout", "S_SW_W", ["L3"], (10.7, -17.95, 16.0, -13.3)),
    ("tkeepout", "S_PH_U6", ["L5"], (-12.35, -28.75, -7.75, -19.15)),
    ("tkeepout", "S_PH_V6", ["L5"], (5.65, -28.75, 10.25, -19.15)),
    ("tkeepout", "S_PH_W6", ["L5"], (18.35, -29.15, 24.95, -19.15)),
    ("delete", "ECAT_MOSI", "L3", (6.4, 2.5, 8.3, 4.35)), ("delvia", "ECAT_MOSI", 8.15, 4.25),
    ("delete", "ECAT_MOSI", "L6", (8.1, 4.2, 10.15, 6.3)), ("delvia", "ECAT_MOSI", 10.05, 6.25),
    ("delete", "ECAT_MOSI", "L1", (9.7, 6.15, 10.15, 6.35)),
    ("trk", "UART_TX", "L1", [(9.25, 4.25), (7.6, 4.25)], W),
    ("trk", "UART_TX", "L1", [(7.6, 4.25), (7.6, 4.25)], 0.6),
    ("join", "ECAT_MOSI", A5, W, 0.45),
]
