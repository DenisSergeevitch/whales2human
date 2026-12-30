"""The recorders of this test in the form that the earlier programs ask for. Import it before any of them."""
import csv, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent; UP = HERE.parent
for q in ("mended-finder", "echo-version-4", "echo-steps"): sys.path.insert(1, str(UP / q))
import places

NEW = {r["deployment"]: r for r in csv.DictReader(open(HERE / "recorders.csv"))}
places.islands.RECORDERS.update(NEW); places.region.MIC.update({r["place"]: float(r["mic_m"]) for r in NEW.values()})
import whale as w

ISLANDS = w.PREFIX, w.BUCKET
w.PREFIX, w.BUCKET = HERE_ = "", "https://storage.googleapis.com/noaa-passive-bioacoustic/"                          # names from the root of the archive
