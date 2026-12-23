"""Rebuild T-1273 with a forward join, separate fits and all 120 orders."""
import hashlib
import io
import itertools
from pathlib import Path
import sys
from types import SimpleNamespace
import warnings
from zipfile import ZipFile

import numpy as np
import pandas as pd
import rdata
from scipy.special import expit


FIT = ["241a 241b", "244a 245a", "255b 255c", "259a 259b"]
TEST = ["199a 199b 199c", "182a 182b", "186a 186b"]
KEY = ["b", "br", "a"]
BETA = np.log(1.5)


def read(folder):
    files = {
        "Manuscript_mtab_etab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
        "Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
        "S101B.zip": "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
    }
    for name, digest in files.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    with ZipFile(folder / "S101B.zip") as z:
        content = z.read("IsojunnoMiller_2018_btab.csv")
        if hashlib.sha256(content).hexdigest() != (
                "23bf8dd42abd08d3535e000504d25b77a7b0f4cd8f226d878baa098356c44c57"):
            raise ValueError("btab")
        buzz = pd.read_csv(io.BytesIO(content), usecols=["ind", "sfromtot"],
                           dtype={"ind": str}, low_memory=False)

    tags = {}
    for old, filename in [(True, "Manuscript_mtab_etab.Rd"), (False, "Supplementary_data.Rdata")]:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
            obj = rdata.read_rda(folder / filename)
        table = obj["mtab"]
        table["use"] = table.Session.eq("Baseline") if old else obj["fitBool_baseline"]
        for label, v in table.groupby("Tag_ID" if old else "ind", observed=True):
            tag = label[-4:]
            if tag not in " ".join(TEST if old else FIT).split():
                continue
            z, s, n, t = (v[col].to_numpy(float, na_value=np.nan) for col in
                          ("depth_first", "fl_rate" if old else "fluken",
                           "nBUZZ" if old else "BUZZ_pres", "Start_UTC" if old else "datetime"))
            ok = v.use.fillna(False).to_numpy(bool)
            assert np.allclose(np.diff(t), 60, rtol=0, atol=1e-5)
            run = np.maximum.accumulate(np.where(ok & (z >= 20), 0, np.arange(len(v))+1))
            u = SimpleNamespace(t=t, z=z, stroke=s, bit=np.sign(n), ok=ok,
                                row=v.index.to_numpy(int), run=run)
            if old:
                u.active = v.BUZZ_prop.to_numpy(float, na_value=np.nan)
                # Compare elapsed times directly, without converting btab to UTC.
                starts = np.sort(buzz.loc[buzz.ind == label, "sfromtot"].to_numpy())
                left = v.sfromtot.to_numpy(float)
                edges = np.searchsorted(starts, np.r_[left, left[-1]+60]-1e-6)
                u.delta = np.full(len(n), np.nan)
                for i, (a, b) in enumerate(zip(edges, edges[1:])):
                    if n[i] == b-a:
                        u.delta[i] = (np.mean(starts[a:b])-left[i]-30)/60 if b>a else 0
            tags[tag] = u
    return tags


def join(tags, groups, test):
    # Start with an A row and find B's first boundary at least 90 s later.
    rows = []
    for names in groups:
        for a, b in itertools.permutations(names.split(), 2):
            A, B = tags[a], tags[b]
            span = 30 if {a, b} == {"199b", "199c"} else 15
            offsets = range(-span, span+1, 15) if test else [0]
            for offset in offsets:
                dest = np.searchsorted(B.t, A.t + offset + 90 - 1e-5)
                for j, i in enumerate(dest):
                    if not (j >= 4 and 5 <= i < len(B.t) and B.z[i] >= 20):
                        continue
                    x, y = slice(j-4, j+1), slice(i-5, i)
                    if not (all(A.ok[x]) and all(B.ok[i-5:i+1])):
                        continue
                    ac, bc, af, bf = A.bit[x], B.bit[y], A.stroke[x], B.stroke[y]
                    if not np.isfinite([*ac, *bc, *af, *bf, *A.z[x], *B.z[y], B.bit[i]]).all():
                        continue
                    if test and bc[-2:].any():
                        continue
                    lag = round(B.t[i]-A.t[j]-offset-60, 1)
                    assert 30 <= lag < 90
                    f = [sum(bc), *bc[-2:], bf[-1], sum(bf)/5, B.z[i], B.z[i]-B.z[i-1],
                         B.z[i]-B.z[i-5], lag, abs(B.z[i]-A.z[j]), A.z[j],
                         A.z[j]-A.z[j-4], A.z[j]-A.z[j-1], af[-1], sum(af)/5, sum(ac[:-1]), ac[-2]]
                    r = dict(b=b, br=B.row[i], a=a, ar=A.row[j], offset=offset, lag=lag,
                             group=a[:3], y=int(B.bit[i]), x=int(ac[-1]), f=f)
                    if test:
                        prior = np.searchsorted(B.t+60, A.t[j]+offset+1e-5)-1
                        assert i-5 <= prior < i
                        r.update(flags="".join(str(int(c)) for c in ac[::-1]),
                                 k=int(sum(ac)), run=B.row[B.run[i]], time=B.t[i],
                                 pre=int(B.bit[prior]), active=sum(B.active[i-2:i]),
                                 earlier=B.z[prior+1]-B.z[prior], now=B.z[i]-B.z[i-1],
                                 correction=sum(A.delta[x]), required=len(offsets))
                    rows.append(r)
    d = pd.DataFrame(rows)
    if not test:
        return d
    return d[d.groupby(KEY).ar.transform("size") == d.required].reset_index(drop=True)


def model(train, n, target):
    # The 2019 pairs have exactly one A per B target. Fit by augmented least squares.
    x, y = np.stack(train.f)[:, :n], train[target].to_numpy()
    center, scale = x.mean(axis=0), x.std(axis=0)
    z = np.column_stack(((x-center)/scale, np.ones(len(x))))
    reg = np.eye(n+1)[:-1] * np.sqrt(10)
    eta = np.zeros(len(x))
    for _ in range(60):
        p = expit(eta)
        s = np.sqrt(p*(1-p))
        beta = np.linalg.lstsq(np.vstack((s[:, None]*z, reg)),
                               np.r_[eta*s+(y-p)/s, np.zeros(n)], rcond=None)[0]
        if np.max(abs(eta-z @ beta)) < 1e-11:
            slopes = beta[:-1]/scale
            return slopes, beta[-1]-center @ slopes
        eta = z @ beta
    raise ArithmeticError("Recount did not converge")


def verify(folder, path):
    tags = read(folder)
    train = join(tags, FIT, False)
    assert len(train) == 2874 and not train.duplicated(KEY[:2]).any()
    d = join(tags, TEST, True)
    cols = KEY + ["offset"]
    supplied = pd.read_csv(path, dtype={"flags": str, "group": str}, float_precision="round_trip")
    assert not d.duplicated(cols).any() and not supplied.duplicated(cols).any()
    assert set(supplied.columns) == set(
        "group a ar b br offset lag flags k x pre active run y step correction "
        "h c m r reverse fine gain".split())
    supplied = supplied.set_index(cols).sort_index()
    d = d.set_index(cols).sort_index()
    assert supplied.index.equals(d.index)
    assert supplied[["flags", "group"]].equals(d[["flags", "group"]])
    x = np.stack(d.f)
    wh, bh = model(train, 8, "y")
    wc, bc = model(train, 17, "y")
    wq, bq = model(train, 17, "x")
    h = x[:, :8] @ wh + bh
    d["h"], d["c"] = expit(h), expit(x @ wc + bc)
    flags = np.array([list(s) for s in d["flags"]], int)
    m = np.zeros(len(x))
    for perm in itertools.permutations(range(5)):
        ordered = flags[:, perm]
        q = expit(x[:, :15] @ wq[:15] + bq + ordered[:, 1:].sum(axis=1)*wq[15]
                  + ordered[:, 1]*wq[16])
        m += expit(h + BETA*(ordered[:, 0]-q)) / 120
    d["m"] = m
    d["step"] = sum((2-j)*flags[:, j] for j in range(5))
    for fld, steps in [("r", d.step), ("reverse", -d.step), ("fine", d.step+d.correction)]:
        odds = m/(1-m) * 1.5**(steps/4)
        d[fld] = odds/(1+odds)
    d["gain"] = d.y*np.log(d.r/m) + (1-d.y)*np.log((1-d.r)/(1-m))
    for field in supplied.columns.drop(["flags", "group"]):
        np.testing.assert_allclose(d[field], supplied[field], atol=1e-10, rtol=0,
                                   equal_nan=True, err_msg=field)
    print("verified", len(d), "clock rows, max |gain error|", abs(d.gain-supplied.gain).max())
    d = d.reset_index()
    d["q_base"] = x[:, :15] @ wq[:15] + bq
    return d, wq


def recount(d):
    primary = d[d.offset == 0].copy()
    print("B mean depth change (m per minute, positive down) and prior starts by A timing")
    print(primary.groupby(np.sign(primary.step)).agg(
        earlier=("earlier", "mean"), now=("now", "mean"), pre=("pre", "sum"),
        starts=("y", "sum"), rows=("y", "size")))
    print("by direction", primary.assign(worse=primary.gain < 0).groupby(["a", "b"]).agg(
        rows=("y", "size"), starts=("y", "sum"), worse=("worse", "sum"), gain=("gain", "mean")))
    primary["control"] = 0.
    for _, cell in primary.groupby(["a", "b", "k", "run"]):
        shifts = []
        for i in range(len(cell)):
            inc = np.roll(cell.step.to_numpy(), i) * BETA/4
            shifts.append(cell.y*inc - np.log1p(cell.m*np.expm1(inc)))
        primary.loc[cell.index, "control"] = cell.gain - np.mean(shifts, axis=0)
    u = primary.groupby(["group", "b", "br"])[["y", "gain", "control"]].mean()
    print("starts / targets", u.y.sum(), len(u))
    print(u.groupby(level=0).mean().to_string(float_format="%.9f"))
    gains = u.groupby(level=0).gain.mean()
    np.testing.assert_allclose(gains, [-.001024969, .000766108, -.000402086], rtol=0, atol=5e-10)
    print("equal mean", gains.mean(), "groups ahead", (gains > 0).sum())
    return primary


if __name__ == "__main__":
    data, _ = verify(*map(Path, sys.argv[1:]))
    recount(data)
