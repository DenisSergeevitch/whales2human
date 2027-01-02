"""Finds the programs of T-2871 on which this folder builds: ../gulf-fast-start, with the click finder mended (T-3248). For the Pacific set PROGRAMS to the folder that ../deep-callers/work.py fills."""
import os, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [os.environ["PROGRAMS"]] if "PROGRAMS" in os.environ else [str(HERE.parent / "gulf-mended"), str(HERE.parent / "gulf-fast-start")]
import mended, whale

whale._energy = mended.right                     # the running sum of 64 bits
