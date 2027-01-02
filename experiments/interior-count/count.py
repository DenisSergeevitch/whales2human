"""T-3274 short count contrast, exact integration in hundredths of a second."""
import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def rows(path):
    with (ROOT / path).open() as stream:
        return list(csv.DictReader(stream))


def time100(text):
    value = Decimal(text) * 100
    assert value == int(value)
    return int(value)


def day(file):
    return datetime.strptime(file.split(".")[1], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)


@dataclass
class Case:
    recorder: str
    file: str
    end: int
    t: int
    gap: int
    clicks: tuple
    angle: float = 0
    steady: bool = False
    beat: bool = False

    @property
    def week(self):
        return int(day(self.file).timestamp()) // 604800

    def measure(self, offset=0, restriction="all"):
        last = self.end - 6000
        shift = self.gap + 270 + offset

        def counts(t):
            b, a = t // 500, (t + shift + 499) // 500
            assert b >= 8 and a + 4 <= len(self.clicks)
            return (sum(self.clicks[a:a+4]), sum(self.clicks[b-4:b]),
                    sum(self.clicks[b-8:b-4]))

        real = counts(self.t)
        if restriction == "active" and self.clicks[self.t // 500 - 1] < 2:
            return None
        # Split the continuous control interval at every possible count change.
        # t below includes half hundredths, so use floor and ceil explicitly.
        cuts = {6000, last, self.t - 7500, self.t + 7500}
        for edge in range(0, self.end, 500):
            cuts.update((edge, edge - shift))
        cuts = sorted(x for x in cuts if 6000 <= x <= last)
        mass = 0
        total = [0, 0, 0]
        for x, y in zip(cuts, cuts[1:]):
            b = (x + y) // 1000
            a = (x + y + 2 * shift + 999) // 1000
            assert b >= 8 and a + 4 <= len(self.clicks)
            p = sum(self.clicks[a:a+4])
            f = sum(self.clicks[b-4:b])
            o = sum(self.clicks[b-8:b-4])
            if restriction == "active" and self.clicks[b-1] < 2:
                continue
            if restriction == "history" and (abs(x + y - 2*self.t) < 15000 or
                                              max(abs(real[1]-f), abs(real[2]-o)) > 2):
                continue
            mass += y - x
            for j, v in enumerate((p, f, o)):
                total[j] += (y - x) * v
        if restriction == "all":
            assert mass == self.end - 12000
        if mass:
            return [*real, *(v / mass for v in total), mass / 100]


def decoded(row):
    return tuple(int(c, 36) for c in row["clicks_in_5s"])


def inside():
    lookup = defaultdict(list)
    for r in rows("near-quiet/rows.csv"):
        lookup[r["recorder"], r["recording"]].append(r)
    for r in rows("slow-listeners-gulf/cases.csv"):
        if r["who"] != "listener":
            continue
        key = r["recorder"], r["recording"]
        t, end = time100(r["begin"]), time100(r["seconds"])
        if 6000 <= t <= end - 6000:
            cue, = [a for a in lookup[key] if time100(a["begin"]) == t]
            assert r["scatter"] == cue["scatter"] and r["snr"] == cue["snr"]
            arc = min(abs((float(c["bearing"]) - float(r["bearing"]) + 180) % 360 - 180)
                      for c in lookup[key])
            yield Case(*key, end, t, time100(cue["gap"]), decoded(r), arc,
                       float(r["scatter"]) < .06, float(r["beat"] or 0) >= .10)


def entrance():
    out, dates = [], set()
    for season in ("2022", "2023", "2024"):
        path = "slow-listeners/" + season + "-"
        bouts = defaultdict(list)
        for r in rows(path + "bouts.csv"):
            dates.add(day(r["recording"]).date())
            bouts[r["recording"]].append((time100(r["begin"]), time100(r["gap"])))
        if season == "2023":
            continue
        end = {r["recording"]: time100(r["seconds"]) for r in rows(path + "recordings.csv")}
        for r in rows(path + "listeners.csv"):
            if r["who"] != "listener":
                continue
            file = r["recording"]
            previous = -99999
            for t, gap in sorted(bouts[file]):
                if t - previous > 9000 and 6000 <= t <= end[file] - 6000:
                    out.append(Case(season, file, end[file], t, gap, decoded(r)))
                previous = t
    return out, dates


def score(s):
    x, y = [0, 0, 1], [2, 1, 2]
    a, b, ca, cb = (s[..., k] for k in (x, y, [3, 3, 4], [5, 4, 5]))
    with np.errstate(divide="ignore", invalid="ignore"):
        return a * cb / (b * ca) - 1


def show(label, sample, **options):
    valid = [(c, data) for c in sample if (data := c.measure(**options)) is not None]
    cases = [c for c, _ in valid]
    data = np.array([d for _, d in valid])
    weeks, idx = np.unique([c.week for c in cases], return_inverse=True)
    sums = np.zeros((len(weeks), 6))
    np.add.at(sums, idx, data[:, :6])
    rng = np.random.default_rng(0)
    boot = np.vstack([score(sums[rng.integers(len(weeks), size=(1000, len(weeks)))].sum(1))
                      for _ in range(50)])
    low, high = np.percentile(boot, [2.5, 97.5], axis=0)
    p = score(sums.sum(0))
    print(f"{label:20} {len(cases):4} {len(weeks):2}", end="")
    for e, l, h in zip(p, low, high):
        print(f"  {100*e:+6.2f} [{100*l:+6.2f}, {100*h:+6.2f}]", end="")
    print()
    if options.get("restriction"):
        print("  eligible control seconds min, median, max", np.percentile(data[:, 6], [0, 50, 100]))
    if label in ("inside", "entrance"):
        print("  sums P F O cP cF cO", np.round(sums.sum(0), 6))
        residual = (data[:, :3] - data[:, 3:6]).mean(0)
        print("  residual clicks/s vs O then F", np.round((residual[0]-residual[[2, 1]])/20, 7))
        fields = {key: len({fn(c) for c in cases}) for key, fn in
                  [("dates", lambda c: day(c.file).date()), ("files", lambda c: c.file),
                   ("cues", lambda c: (c.file, c.t)), ("deployments", lambda c: c.recorder)]}
        print(" ", fields)
        print("  UTC recording start dates", *sorted({day(c.file).date() for c in cases}))
    return cases, data, weeks, idx, sums


def main():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        assert sha256((ROOT / name).read_bytes()).hexdigest() == digest
    cases = list(inside())
    ref, dates = entrance()
    assert len(cases) == 386 and len(ref) == 1047
    assert {c.file for c in ref}.isdisjoint(c.file for c in cases)
    print("                            % P/O [95%]             % P/F [95%]             % F/O [95%]")
    show("entrance", ref)
    _, data, weeks, idx, sums = show("inside", cases)
    show("unshared dates", [c for c in cases if day(c.file).date() not in dates])
    show("centres >15 deg", [c for c in cases if c.angle > 15])
    show("steady", [c for c in cases if c.steady])
    show("clear beat", [c for c in cases if c.beat])
    show("one second earlier", cases, offset=-100)
    show("one second later", cases, offset=100)
    show("active", cases, restriction="active")
    kept, *_ = show("history", cases, restriction="history")
    show("same, unrestricted", kept)
    print("Week and deployment deletions, % P/O, P/F, F/O")
    for key in sorted({c.recorder for c in cases}):
        mask = np.array([c.recorder == key for c in cases])
        print(f"without {key:16} n={mask.sum():3}", np.round(100 * score(data[~mask, :6].sum(0)), 3))
    print("Week   n  P F O cP cF cO   %, leaving it out")
    for k, week in enumerate(weeks):
        print(week, (idx == k).sum(), *np.round(sums[k], 3), np.round(100 * score(sums.sum(0)-sums[k]), 3))
    print("Illustrative directions, largest opposing changes against earlier counts")
    changes = data[:, 0] - data[:, 2]
    for i in (np.argmin(changes), np.argmax(changes)):
        c = cases[i]
        print(c.file, c.t / 100, "P F O", *data[i, :3], "centre separation", round(c.angle, 1))


if __name__ == "__main__":
    main()
