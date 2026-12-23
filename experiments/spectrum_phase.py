"""Reproduce the phase test. See spectrum-phase-plan.md."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from caller_state_score import run

run(["depth"], ["down", "up"])
