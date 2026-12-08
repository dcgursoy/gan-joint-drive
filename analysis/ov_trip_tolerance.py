# /// script
# requires-python = ">=3.10"
# ///
"""D-046: hardware overvoltage trip of the bus comparator, every tolerance corner.
Trip = V(+3V3A) * R215 / (R214 + R215) (+ comparator offset), divided by the bus divider ratio
R219 / (R217 + R218 + R219). Run: uv run analysis/ov_trip_tolerance.py"""
import itertools

R215, R217, R218, R219 = 7.5e3, 49.9e3, 49.9e3, 4.53e3
V33 = (3.285, 3.318, 3.351)        # TPS62821 output range used in D-017 (min, typ, max)
OFFSET = 0.005                     # comparator input offset, V (conservative)


def trip(r214, r215, r217, r218, r219, v33, off=0.0):
    return (v33 * r215 / (r214 + r215) + off) / (r219 / (r217 + r218 + r219))


for tol in (0.01, 0.001):
    for r214 in (2490, 2150, 2050):
        corners = [trip(r214 * (1 + t[0]), R215 * (1 + t[1]), R217 * (1 + t[2]), R218 * (1 + t[3]), R219 * (1 + t[4]), v, o)
                   for t in itertools.product((-tol, tol), repeat=5) for v in (V33[0], V33[2]) for o in (-OFFSET, OFFSET)]
        print(f"resistors {tol * 100:.1f} %, R214 {r214 / 1000:.2f}k: nominal {trip(r214, R215, R217, R218, R219, V33[1]):.2f} V, "
              f"worst case {min(corners):.2f} .. {max(corners):.2f} V")
