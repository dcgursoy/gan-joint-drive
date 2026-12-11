exec(open("task_s1g.py", encoding="utf-8").read())
S3 = ["L1", "L3"]
TASKS += [
    # AMP_W is the outermost lane below the regulator: east first, between the -10.1 row's vias at 13.3 and 15
    ("connect", "AMP_W", ["pt:11.45,-6.2,L3", "pt:14.15,-9.0,L3", "pt:14.15,-15.6,L3", "U203-5", "R203-1"], ["L1", "L3", "L6"], W),
    ("connect", "TH_OV", ["pt:11.1,-6.2,L3", "via (13.85,-11.55)"], ["L3"], W),
    ("connect", "VBUS_SNS", ["pt:9.6,-6.2,L3", "C215-2"], S3, W),
    ("connect", "VBUS_SNS", ["C215-2", "R219-2"], S3, W),
    # threshold ladder: U205's bottom vias down the band to the strip resistors
    ("connect", "TH_HI", ["via (4.75,-4.625)", "R209-1"], S3, W),
    ("connect", "TH_HI", ["R209-1", "R210-2"], S3, W),
    ("connect", "TH_LO", ["via (5.35,-4.975)", "R211-2"], S3, W),
    ("connect", "TH_LO", ["R211-2", "R210-1"], S3, W),
    # amplifier outputs
    ("connect", "AMP_V", ["via (6.4,-4.625)", "R202-1", "U202-5"], ["L1", "L3", "L6"], W),
    ("connect", "AMP_U", ["via (2.85,-3.45)", "U201-5", "R201-1"], ["L1", "L3", "L6"], W),
]
