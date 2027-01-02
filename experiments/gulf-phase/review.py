"""Post hoc decomposition of the frozen fit, requested in review 6529742761."""
from contextlib import redirect_stdout
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
import runpy

import numpy as np

with redirect_stdout(StringIO()):
    fit = runpy.run_path(str(Path(__file__).with_name("score.py")))

train, test = fit["train"], fit["test"]
dates, days, real = fit["dates"], fit["days"], fit["real"]
loss = fit["loss"]


def daily(values):
    return np.array([values[days == d].mean() for d in dates])


def interval(delta):
    samples = np.random.default_rng(4386).choice(delta,(10000,len(delta))).mean(axis=1)
    return np.quantile(samples,[.025,.975])


assert all(sum(days==d)==6*sum((days==d)&real) for d in dates)
gains = []
for name, mask in [("selected",real),("controls",~real)]:
    mse = np.array([loss[(days==d)&mask,:2].mean(axis=0) for d in dates])
    diff = mse[:,0]-mse[:,1]
    gains.append(diff.mean())
    print(name,"history flag relative_percent positive_dates absolute_interval",
          "%.8f %.8f %.4f %d %.8f %.8f"%(*mse.mean(axis=0),
          100*diff.mean()/mse[:,0].mean(),sum(diff>0),*interval(diff)))
assert np.isclose(np.mean(gains),fit["base"]-fit["cue"])
print("control share %.6f"%(gains[1]/sum(gains)))

known = {row[1] for row in train}
held = {row[1] for row in test}
print("test deployments, also training",len(held),len(held & known))
keys = {r[2] for r in test}
touch = {d:set() for d in dates}
spans = []
for row in fit["rows"]("new","encounters"):
    if row["encounter"] in keys:
        stamp = float(row["clock"])
        anchor = datetime.fromtimestamp(stamp,timezone.utc).date()
        covered = {datetime.fromtimestamp(stamp+s,timezone.utc).date()
                   for s in (-4080,4320)}
        spans.append(covered)
        touch[anchor].update(covered)
assert len(spans)==sum(real)
print("cross-midnight encounters",sum(len(s)>1 for s in spans))
groups = []
for d in dates:
    shared = [g for g in groups if g & touch[d]]
    groups = [g for g in groups if not (g & touch[d])]
    groups.append(touch[d].union(*shared))
print("shared recording-date groups",len(groups))
print("consecutive anchor-date runs",1+sum((b-a).days>1 for a,b in zip(dates,dates[1:])))

for minute in (-30,-27,-24,-21,-18,0):
    def design(records,features):
        return np.column_stack((features,[r[3]==minute*60 for r in records]))
    pred = fit["predict"](design(train,fit["x"]),design(test,fit["z"]))
    sq = (pred-fit["target"])**2
    mse = daily(sq*fit["weights"]*6).mean()
    if minute==0:
        assert np.isclose(mse,fit["cue"])
    print("refit minute %d MSE %.8f reduction_percent %.5f"%
          (minute,mse,100*(1-mse/fit["base"])))
