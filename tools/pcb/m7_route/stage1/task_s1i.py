exec(open("task_s1h.py", encoding="utf-8").read())
A = ["L1", "L3", "L6"]
TASKS += [
    # TH_IBUS: the divider's lower half (R213, C213, north-west) to its upper half (R212, strip) on L6 round the
    # north of U206, down under the regulator, onto L3 below the window lanes, then down the band
    ("connect", "TH_IBUS", ["R213-2", "pt:3.6,7.0,L6", "pt:9.95,7.0,L6", "pt:9.95,-0.9,L6", "pt:10.6,-1.4,L6"], A, W),
    ("via", "TH_IBUS", 10.6, -1.4, 0.45),
    ("connect", "TH_IBUS", ["via (10.6,-1.4)", "via (11.55,-11.55)"], ["L3"], W),
    # VBUS_SNS: the ADC filter resistor south of the band
    ("join", "VBUS_SNS", A, W),
    # AMP_IBUS on to the bus-current amplifier
    ("connect", "AMP_IBUS", ["pt:-3.0,4.5,L3", "pt:-12.0,5.0,L3", "pt:-13.4,6.25,L3"], ["L3"], W),
    ("via", "AMP_IBUS", -13.4, 6.25, 0.45),
    ("connect", "AMP_IBUS", ["via (-13.4,6.25)", "U204-5"], ["L1"], W),
]
