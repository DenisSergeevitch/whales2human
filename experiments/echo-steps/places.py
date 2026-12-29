"""The recorders of this test: those of ../rocky-islands/recorders.csv and two more seamounts from recorders.csv in this folder. Import it before any of the earlier programs."""
import csv, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
for q in ("distil-echoes", "rocky-islands"): sys.path.insert(1, str(HERE.parent / q))
import islands
import region

OLD = dict(islands.RECORDERS)                                                     # those of T-3987
if (HERE / "recorders.csv").exists():
    NEW = {r["deployment"]: r for r in csv.DictReader(open(HERE / "recorders.csv"))}; islands.RECORDERS.update(NEW); region.MIC.update({r["place"]: float(r["mic_m"]) for r in NEW.values()})

if __name__ == "__main__": import runpy; program = pathlib.Path(sys.argv[1]).resolve(); sys.argv = [str(program), *sys.argv[2:]]; sys.path.insert(1, str(program.parent)); runpy.run_path(str(program), run_name="__main__")      # an earlier program with these recorders
