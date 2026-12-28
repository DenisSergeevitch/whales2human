"""The recorders of this test, and the earlier programs it stands on.

../seabed-copy (T-2959) finds the ground's echo of a whale, ../gulf-fast-start (T-2871) opens the recordings and finds clicks, ../gulf-mended adds up the energy in 64 bits.
Here every recording is a whole hourly file and carries its own levels, as the files of the Pacific did there. The reader is the one for the Gulf.
"""
import csv, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
for q in ("echo-and-waves", "gulf-mended", "gulf-fast-start", "seabed-copy"): sys.path.insert(1, str(HERE.parent / q))
import region

RECORDERS = {r["deployment"]: r for r in csv.DictReader(open(HERE / "recorders.csv"))}
region.PLACES = RECORDERS; region.pacific = lambda name: True; region.use = lambda pacific: None
import mended, whale

whale._energy = mended.right
