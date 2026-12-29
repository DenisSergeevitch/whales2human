"""Extract speed profiles only. Anonymous file counts or summaries in the report."""

from pathlib import Path
import hashlib, sys, json
import numpy as np
import h5py

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nav import names, ReadRange


def read(repo):
    records = []
    for i, name in enumerate(names(repo)):
        with ReadRange("Recordings/" + name) as stream, h5py.File(stream, "r") as f:
            profiles = list(f["depth_profiles"].values()) if "depth_profiles" in f else []
            r = []
            for profile in profiles:
                speed = np.asarray(profile["sound_velocity"][:], dtype="<f8")
                depth = np.asarray(profile["depth"][:], dtype="<f8")
                assert speed.shape == depth.shape
                digest = hashlib.sha256(depth.tobytes() + speed.tobytes()).hexdigest()
                ok = np.isfinite(depth) & np.isfinite(speed)
                sample = dict(
                    index=i + 1,
                    n=int(ok.sum()),
                    invalid=int((~ok).sum()),
                    z=[float(depth[ok].min()), float(depth[ok].max())],
                    c=[float(speed[ok].min()), float(speed[ok].max())],
                    sha256=digest,
                )
                assert (
                    profile["sound_velocity"].attrs["unit"] == "m/s"
                    and profile["depth"].attrs["unit"] == "m"
                )
                r.append(sample)
            print(i + 1, "profiles", len(r), r, flush=True)
            records += r
    return records


if __name__ == "__main__":
    if len(sys.argv) != 3 or not __debug__:
        raise SystemExit("ctd.py REPO EXTERNAL")
    folder = Path(sys.argv[2]).resolve()
    if folder.is_relative_to(Path(__file__).resolve().parents[2]):
        raise SystemExit("Choose an output outside the checkout")
    folder.mkdir(exist_ok=True, parents=True)
    records = read(Path(sys.argv[1]))
    out = folder / "ctd.json"
    if out.exists():
        assert json.loads(out.read_text()) == records
    else:
        with out.open("x") as dest:
            dest.write(json.dumps(records, indent=2) + "\n")
