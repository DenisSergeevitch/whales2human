"""Added after the review of T-2758: is the link there both where his last turn is known and where it is not?

  python3 -I check_turns.py data_lapwing.RData

Question 1 of plan.md, with the program of the score (relief.py), on the two parts of the table.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relief as R

a = R.arrays(R.table(R.rows_from(sys.argv[1])))
Z = R.past(a)
for name, k in (("known", a["nopartner"] == 0), ("unknown", a["nopartner"] == 1)):
    v = R.band(*R.effect(a["call"][k], a["exch"][k], Z[k], a["nest"][k]))
    print("his last turn %-7s n=%d of %d: %+.1f points (%+.1f to %+.1f)" % (name, k.sum(), len(k), *[100 * x for x in v]))
