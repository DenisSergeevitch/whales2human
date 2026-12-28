"""The table of ../two-ends with both ends of every track, and its rules"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "two-ends")]
from again import A, ROWS as ENDS, SURE

SEASONS = A.SEASONS
