"""Post-hoc five-click challenge. Rebuild from the published inputs separately."""

from __future__ import annotations
import argparse

import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archives
import endpoint as ep
from baseline import DOMINANT
import prepare
import transfer as t


class FiveOnly(ep.Estimate):
    def __init__(self, seqs):
        super().__init__(seqs)
        group = [k for k in range(3, ep.CAP + 1) if k != 5]
        self.ends[3] = sum(self.ends[k] for k in group)
        self.gaps[3] = sorted(g for k in group for g in self.gaps[k])

    def p(self, rank, age, with_count=True):
        return super().p(rank if rank in (1, 2, 5) else 3, age, with_count)


def return_test(bench, data, train):
    cu, m, oc = t.load_forecast(bench, data)
    cohorts, own, _ = cu.cohorts(m, oc, data)
    scores = {}
    for name, omit in (("all", None), ("omit", DOMINANT)):
        scores[name] = {}
        for family, est in (("binary", FiveOnly), ("detail", ep.Estimate)):
            bank = {
                d: est(g for day, g, _ in train if day not in (d, omit))
                for d in {row[0] for row in train} | {None}
            }
            x, order, _ = t.make(cohorts["S19A"], own, oc, bank, omit)
            z, te, checks = t.make(cohorts["S04"], own, oc, bank, omit, True)
            assert checks == 24812
            b, b2 = t.fit(x["count"][:, :9], t.pack(order))
            out = t.scores(z["count"][:, :9], t.pack(te), b)
            assert max(abs(out - t.scores(z["count"][:, :9], t.pack(te), b2))) < 1e-6
            scores[name][family] = {
                day: float(np.mean([v for v, r in zip(out, te) if r[0] == day]))
                for day in t.DAYS
            }
        scores[name]["detail_over_binary"] = {
            d: scores[name]["detail"][d] - scores[name]["binary"][d] for d in t.DAYS
        }
    return scores


def analysis(bench, data):
    groups = {}
    for key, day, valid, g in prepare.records(bench, data):
        if valid == "valid":
            groups.setdefault(key, []).append((day, g, 0))
    groups.update(archives.extra(data)[0])
    train = groups.pop("S19A")
    estimator = ep.Estimate(g for day, g, z in train)
    model = ep.Integral(estimator)
    simple = ep.Integral(FiveOnly(g for d, g, z in train))
    by_domain = {}
    for d, r in groups.items():
        rows = [s for s in r if len(s[1]) >= 2 and not s[2]]
        fewer = [s for s in rows if len(s[1]) != 4]
        stats = ep.evaluate(rows, model, 3, ep.U)
        other = ep.evaluate(rows, simple, 3, ep.U)
        no5 = ep.evaluate(fewer, model, 3, ep.U)
        by_domain[d] = dict(
            n=len(rows),
            five=len(rows) - len(fewer),
            full=stats["count"],
            binary=other["count"],
            gain=other["count"] - stats["count"],
            diagnostic_nonfive=dict(
                rows=no5["rows"],
                full=no5["count"],
                floor=no5["oracle"],
                reduction=no5["reduction"],
            ),
        )
    # A negative control: k=5 shares exactly the same estimate in both models.
    for age in model.knots:
        assert np.allclose(
            model.loss(5, age, 0), simple.loss(5, age, 0), rtol=0, atol=1e-10
        )
    small_table = {
        s: [round(100 * estimator.p(k, s * ep.U // 1000), 2) for k in range(3, 10)]
        for s in range(0, 801, 25)
    }
    return dict(
        training_rows=len(train),
        training_five=estimator.ends[5],
        domains=by_domain,
        percent_done=small_table,
        returns=return_test(bench, data, train),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("bench", type=Path)
    cli.add_argument("data", type=Path)
    a = cli.parse_args()
    print(json.dumps(analysis(a.bench.resolve(), a.data), indent=2, allow_nan=False))
