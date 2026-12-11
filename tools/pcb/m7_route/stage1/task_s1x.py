exec(open("task_s1i.py", encoding="utf-8").read())
TASKS += [
    ("connect", "+3V3A", ["pt:-14.11,-8.4,L3", "C617-2"], ["L1", "L3", "L6"], 0.3),
    ("connect", "FAULT_N", ["via (6.6,3.45)", "U301-22", "R306-1", "R305-2"], ["L1", "L6"], 0.2),
]
