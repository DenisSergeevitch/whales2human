"""The recorders of this test, and the earlier programs it stands on, set to the recordings of the Pacific (200,000 samples a second).

../two-numbers (T-3821) reads whole hours and measures the two numbers, ../seabed-copy (T-2959) finds the ground's echo of a whale, ../gulf-fast-start (T-2871) the clicks, ../gulf-mended adds up the energy in 64 bits.
These programs ask a module "gulf" for the recorders. Here this file takes its place. Import it first, or run one of them through it:

    python3 islands.py ../two-numbers/PROGRAM.py ARGUMENTS
"""
import csv, os, pathlib, runpy, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
os.environ["NUMBA_CACHE_DIR"] = os.path.join(os.environ.get("NUMBA_CACHE_DIR") or tempfile.gettempdir(), "islands")     # programs that were made ready for the Gulf hold its rate
for q in ("echo-and-waves", "gulf-mended", "gulf-fast-start", "seabed-copy", "two-numbers"): sys.path.insert(1, str(HERE.parent / q))
import whale_pacific as whale

sys.modules["whale"] = whale; sys.modules["gulf"] = sys.modules[__name__]
import mended, region

whale._energy = mended.right
RECORDERS = {r["deployment"]: r for r in csv.DictReader(open(HERE / "recorders.csv"))}
region.PLACES = RECORDERS; region.pacific = lambda name: True; region.use = lambda pacific: None
region.MIC = {r["place"]: float(r["mic_m"]) for r in RECORDERS.values()}

if __name__ == "__main__": program = pathlib.Path(sys.argv[1]).resolve(); sys.argv = [str(program), *sys.argv[2:]]; sys.path.insert(1, str(program.parent)); runpy.run_path(str(program), run_name="__main__")
