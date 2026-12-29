"""../lander-moved/follow.py with the order of equal values set: `machine` as numpy has it here, `come` as they come, `behind` the other way round. See ties.py.

    python3 ties_follow.py come TRACKS.pkl CLICKS_DIR ../lander-moved/verticals.json OUT.pkl [options of follow.py]"""
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "lander-moved")]
import lander                                                                                    # noqa: E402
import ties                                                                                      # noqa: E402

if __name__ == "__main__":
    way = sys.argv.pop(1)
    if way != "machine":
        lander.np = ties.Ordered({"come": False, "behind": True}[way])
    runpy.run_path(str(HERE.parent / "lander-moved" / "follow.py"), run_name="__main__")
