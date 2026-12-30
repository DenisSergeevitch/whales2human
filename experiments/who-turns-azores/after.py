"""python3 -I after.py REPO page68.svg : written after the score, no vote.

How often do the 400 made-up studies of `rehearse` in which a coda means nothing come out as high as the real codas did (+.092 and +.130)?
Runs turns.rehearse as it is and keeps the differences it computes."""
import sys, pathlib, io, contextlib
E = pathlib.Path(sys.argv[1]).resolve() / "experiments"; page = sys.argv[2]
sys.argv = ["figure", str(E / "coda-then-stays")]; sys.path.insert(0, sys.argv[1]); import figure
sys.path.insert(0, str(E / "who-turns")); sys.argv = ["azores.py", "x", "y"]
import numpy as np, azores, turns
kept, plain = [], turns.answer
class Enough(Exception): pass
def answer(s, f, D):
    out = plain(s, f, D); kept.append(out[:2])
    if len(kept) == 1200: raise Enough
    return out
with contextlib.redirect_stdout(io.StringIO()):
    T = azores.azores(page); turns.answer = answer
    try: turns.rehearse(T, 400)
    except Enough: pass
K = np.array(kept).reshape(400, 3, 2); one, two = K[:, 1, 0], K[:, 2, 0]
print(f"400 studies without any effect: one moment from every cycle {one.mean():+.3f} (spread {one.std():.3f}), every minute alike {two.mean():+.3f} (spread {two.std():.3f})")
print(f"as high as seen: {np.mean(one >= .092):.1%} and {np.mean(two >= .130):.1%}, both together {np.mean((one >= .092) & (two >= .130)):.1%}")
print(f"middle 95% of them: {np.quantile(one, .025):+.3f} to {np.quantile(one, .975):+.3f} and {np.quantile(two, .025):+.3f} to {np.quantile(two, .975):+.3f}")
s = .092 - one.mean(); print(f"rough 95% limits for the first way, seen less the mean of these studies and their spread: {s:+.3f} ({s - np.quantile(one - one.mean(), .975):+.3f} to {s - np.quantile(one - one.mean(), .025):+.3f})")
