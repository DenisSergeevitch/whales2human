"""Recount the main gain from raw depth samples on the same panel."""
import contextlib
import io
from pathlib import Path
import runpy
from statistics import mean

with contextlib.redirect_stdout(io.StringIO()):
    module = runpy.run_path(str(Path(__file__).with_name("score.py")))
data = module["data"]
for names, expected in [(("sw19_241a", "sw19_241b"), -3.768870),
                        (("sw19_244a", "sw19_245a"), -1.345046)]:
    by_pass = {}
    for session, receiver, t, mark, _ in module["panel"](data, names)[1]:
        a = data[next(x for x in names if x != receiver)]
        b = data[receiver]
        issue = t - 600
        cut = max(x for x in a if x <= issue)
        own = 2*b[issue][0] - b[issue-600][0]
        other = b[issue][0] + a[cut][0] - a[cut-600][0]
        assert a[cut-1200][1] == mark
        predicted = (own+other)/2 if mark else own
        difference = abs(b[t][0]-own) - abs(b[t][0]-predicted)
        by_pass.setdefault(session, []).append(difference)
    gain = mean(map(mean, by_pass.values()))
    assert round(gain, 6) == expected
    print(names[0], f"{gain:.6f}")
