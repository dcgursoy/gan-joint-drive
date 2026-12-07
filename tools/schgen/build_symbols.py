"""Write the create_symbols_batch spec for the project library.

Run from tools/schgen:  python build_symbols.py <out_spec.txt> [names...]
With names, only those symbols are written (for adding symbols in steps).
"""

import sys

from core import write_spec
from symbols_generic import GENERIC

LIBRARY = r"C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.SchLib"

try:
    from symbols_ic import IC
except ImportError:  # IC symbols are added once their pin tables are verified
    IC = []

ALL = GENERIC + IC

if __name__ == "__main__":
    out = sys.argv[1]
    names = set(sys.argv[2:])
    chosen = [s for s in ALL if not names or s.name in names]
    write_spec(chosen, LIBRARY, out)
    print(f"wrote {len(chosen)} symbols to {out}: {', '.join(s.name for s in chosen)}")
