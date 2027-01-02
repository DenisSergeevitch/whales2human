"""Write the minimal fixed list of gate lookups. Outputs derived keys only."""
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagnostics import decisive
from release import release
from search import partition


def write_lookup(files, target):
    output = csv.writer(target, lineterminator="\n")
    output.writerow(("file_utc", "optional_index", "second", "tied_field",
                     "needed_for_N_D", "witness_off", "witness_on"))
    for f in files:
        leaves = list(partition(f))
        full = decisive(f, leaves, True)
        totals = decisive(f, leaves, False)
        assert totals.keys() <= full.keys()
        for bit, time, flag in zip(f.bits(), f.times, f.flags):
            if bit in full:
                pair = totals.get(bit, full[bit])
                output.writerow((f.stamp, bit.bit_length() - 1, float(time),
                                 ("", "loud", "alike", "both")[flag],
                                 int(bit in totals), *pair))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    write_lookup(release(Path(sys.argv[1])), sys.stdout)
