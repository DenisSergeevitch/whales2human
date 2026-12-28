"""How near to the line is the answer of test A? The same as `updown.py score TRACKS 1`, with 1,000 draws of strangers where the plan had 100. No vote.

    python3 edge.py TRACKS"""
import sys
from pathlib import Path

import numpy as np

import updown
import which

moves, table = updown.moves, which.kinds()
files = [f for f in moves.vertical.load([str(Path(sys.argv[1]) / f"{n}.pkl") for n in next(iter(updown.SEASONS.values())).split()]) if len(f["whales"]) and which.kind(f["day"], table) != "doubtful"]
moves.usual(files)
e, lo, hi, days, pairs, _ = moves.score(moves.pairs(files), "vertical", "near")
z = np.array([moves.score(moves.pairs(files, 0, s, (72, 1e9)), "vertical", "near")[0] for s in range(1000)])
print(f"{e:+.4f} ({lo:+.4f} to {hi:+.4f}), {pairs} pairs on {days} days. Whales three days away or more: 95% of the first 100 draws below {np.percentile(z[:100], 95):+.4f}, of 1,000 below {np.percentile(z, 95):+.4f}, "
      f"as high as the score in {(z >= e).mean():.1%}. By hundreds the 95% lies between {min(np.percentile(q, 95) for q in z.reshape(10, 100)):+.4f} and {max(np.percentile(q, 95) for q in z.reshape(10, 100)):+.4f}")
