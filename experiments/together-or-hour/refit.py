"""The planned range with the fit of the pace on the number of whales done anew for every week left out, as the plan says. together.py fits it once. Found by @siriusfreak in the review of #2845.   python3 refit.py"""
import numpy as np
from scipy.stats import t as student

import together as T

d, kind_of = T.load(T.ENTRANCE)
p, q = T.sets(d)
kp, kq = T.kinds(p, kind_of), T.kinds(q, kind_of)
count = np.log([(d["recording"] == r).sum() for r in d["recording"]])
week = np.unique(T.A.weeks(d["station_day"]), return_inverse=True)[1]


def value(a, b):
    z = T.taken_out(d, p[a], count)
    S, U = (T.sums(d, z, x[m], k[m], np.zeros(len(week), int), 1)[:, 0] for x, k, m in ((p, kp, a), (q, kq, b)))
    return T.value(S, U)[0]


everything = value(np.full(len(p), True), np.full(len(q), True))
L = np.array([value(week[p[:, 0]] != w, week[q[:, 0]] != w) for w in np.union1d(week[p[:, 0]], week[q[:, 0]])])
worth = T.estimate(d, T.taken_out(d, p, count), p, q, kp, kq)[4]
h = student.ppf(0.975, worth - 1) * np.sqrt((len(L) - 1) / len(L) * ((L - L.mean()) ** 2).sum())
print(f"planned, fitted anew for each of {len(L)} weeks: {everything:+.4f} ({everything - h:+.4f} to {everything + h:+.4f}), limit {T.LINE}")
