"""Replay the registered phase study from local, hash-pinned source files."""
import os
from pathlib import Path
import runpy

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

study = runpy.run_path(str(Path(__file__).with_name("phase.py")))
study["run"](study["fit_projected"], study["check_links"])
