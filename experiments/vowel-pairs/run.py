"""Reproduce the three exploratory follow-ups to #1312."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import minimal_vowels as parent
from prefix import prefix
from neighbors import neighbors
from limits import sweep
from transfer import transfer


if __name__ == '__main__':
    root = Path(sys.argv[1])
    cues = {i: c for i, c in parent.read(root).items() if c.agrees}
    edges = list(parent.contrasts(cues))
    prefix(root, cues, edges)
    neighbors(cues)
    transfer(cues)
    sweep(cues, edges, Path(sys.argv[2]))
