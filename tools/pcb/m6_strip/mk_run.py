"""Append the save step to a generated script: python mk_run.py in.pas out.pas"""
import sys
PCB = r"C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc"
s = open(sys.argv[1], encoding="utf-8").read()
s += f"\nSaveDoc('{PCB}');\nResultText := ResultText + ', saved';\n"
open(sys.argv[2], "w", encoding="utf-8").write(s)
print("ok")
