"""D-068 b: VDDCR - C415-2's via (6.475, 13.45) and U401-38 were cut off from VDDCR_L3 by C415-1's GND via
(5.625, 13.45) filling the outline's 0.7 mm tab; an L3 strap south of that via joins them to the pour body."""
TASKS = [
    ("trk", "VDDCR", "L3", [(6.475, 13.45), (6.475, 12.85), (4.5, 12.85)], 0.3),
]
