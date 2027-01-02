"""T-4930, later California months. See monterey-plan.md and the parent front.py."""
import calendar
import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def checked(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Different input: {path.name}")
    return csv.DictReader(data.decode().splitlines())


def number(date):
    return int(date[:4]) * 12 + int(date[5:7]) - 1


def monthly():
    days = defaultdict(list)
    excluded = Counter()
    for row in checked(HERE.parent / "monterey-2026/every-day.csv",
                       "fef70a2881d5cf0f61ce3abfd4bd528c416b1289a5a7263f5e7087aca0002791"):
        date = row["date"]
        if date >= "2026-12":
            excluded["no front"] += 1
        elif row["sound"] == "counted":
            days[number(date)].append((int(row["whales"]), row["hydrophone"], row["noise"]))
        elif date >= "2023":
            excluded[row["sound"]] += 1
    print("From 2023, days excluded:", dict(excluded))
    months = np.array(sorted(days))
    counts = np.array([len(days[m]) for m in months])
    hits = np.array([sum(hit for hit, _, _ in days[m]) for m in months])
    later = months >= 2023 * 12
    phones, noise = [], []
    for m in months[later]:
        phone, = {int(h) for _, h, _ in days[m]}
        phones.append(phone)
        noise.append(np.mean([float(db) for _, _, db in days[m]]))
    print(f"Days with detections: {hits[later].sum()}/{counts[later].sum()}")
    return months, counts, 100 * hits / counts, later, np.array(phones), np.array(noise)


def columns(labels):
    return (labels[:, None] == np.unique(labels)).astype(float)


def unit(x):
    length = np.linalg.norm(x, axis=0)
    if np.any(length < 1e-10):
        raise ValueError("Undefined correlation")
    return x / length


def score(label, months, rate, latitude, groups=None, extra=(), plant=False):
    """Residualize all eligible offsets on exactly the same design as detections."""
    shifts = np.array([y for y in range(-80, 81) if all(m + 12 * y in latitude for m in months)])
    front = np.array([[latitude[m + 12 * y] for m in months] for y in shifts]).T
    design = np.column_stack([columns(months % 12 if groups is None else groups), *extra])
    both = np.column_stack([rate, front])
    residuals = both - design @ np.linalg.lstsq(design, both, rcond=None)[0]
    w, f = residuals[:, 0], unit(residuals[:, 1:])
    rs = unit(w) @ f
    actual = rs[shifts == 0].item()
    wrong = abs(shifts) > 1
    hits = np.count_nonzero(rs[wrong] <= actual)
    print(f"{label:23} {len(months):2}  {actual:+.4f}  {hits:2}/{sum(wrong)}  {hits/wrong.sum():6.2%}")
    if plant:
        # A unit vector times the norm of the orthogonal part gives the SD scaling in front.py.
        x = f[:, wrong]
        rest = w[:, None] - x * (w @ x)
        far = abs(shifts[:, None] - shifts[wrong]) > 1
        for a in (0.3, 0.5, 0.7):
            simulated = unit(rest - x * np.linalg.norm(rest, axis=0) * a / np.sqrt(1 - a*a))
            shares = ((f.T @ simulated <= -a) & far).sum(axis=0) / far.sum(axis=0)
            print(f"  planted {-a:.1f}: {sum(shares <= 0.05)}/{len(shares)}")
    return actual, hits, wrong.sum()


def held_out(months, rate, front):
    print("Year omitted   n   RMSE: calendar / with concurrent front (points)")
    def report(label, errors):
        a, b = np.sqrt((errors**2).mean(axis=0))
        print(f"{label:<14}{len(errors):2} {a:7.3f} {b:7.3f}")

    errors = []
    data = np.column_stack([rate, front])
    month = columns(months % 12)
    for year in np.unique(months // 12):
        test = months // 12 == year
        train = month[~test]
        seen = train.any(axis=0)
        means = np.linalg.lstsq(train, data[~test], rcond=None)[0]
        w, f = (data - month @ means).T
        slope = (w[~test] @ f[~test]) / (f[~test] @ f[~test])
        e = np.column_stack([w, w - slope * f])[test & month[:, seen].any(axis=1)]
        errors.append(e)
        report(str(year), e)
    report("All", np.vstack(errors))


def main():
    latitude = {number(row["month"]): float(row["ersst"]) for row in checked(
        HERE / "front.csv", "267967c592cfe5ef0c4f3df44f5624c2cb6cadff42260a052a4893f3cacbfe21")}
    months, days, rates, later, phone, noise = monthly()
    print("Series                  n       r   shifts as negative")
    r, k, n = score("2015-22 (alike.txt)", months[~later], rates[~later], latitude)
    if (round(r, 2), k, n, sum(~later)) != (-0.30, 0, 67, 89):
        raise ValueError("Check the old calendar against alike.txt before interpreting later years")
    m, w, days = months[later], rates[later], days[later]
    f = np.array([latitude[t] for t in m])
    print(f"{days.sum()} days, raw r {np.corrcoef(w, f)[0, 1]:+.4f}")
    score("2023-26", m, w, latitude, plant=True)
    full = days >= 0.8 * np.array([calendar.monthrange(t // 12, t % 12 + 1)[1] for t in m])
    for name, mask in [("80% days", full), ("H2", phone == 2), ("H3", phone == 3)] + [
            (f"omit {y}", m // 12 != y) for y in range(2023, 2027)]:
        score(name, m[mask], w[mask], latitude)
    trend, step = m - m[0], phone == 3
    for name, extra in [("trend", [trend]), ("step", [step]), ("trend + step", [trend, step]),
                        ("trend + step + noise", [trend, step, noise])]:
        score(name, m, w, latitude, extra=extra)

    group = phone * 12 + m % 12
    print("H  month  years    days   later minus earlier: points, degrees")
    opposite = 0
    for g in np.unique(group):
        idx = np.flatnonzero(group == g)
        if len(idx) == 1:
            continue
        i, j = idx
        dw, df = w[j] - w[i], f[j] - f[i]
        opposite += int(dw * df < 0)
        print(f"{phone[i]}    {m[i]%12+1:02}  {m[i]//12}-{m[j]//12}  {days[i]:2}/{days[j]:02}   {dw:+7.2f} {df:+7.3f}")
    print("Opposite signs:", opposite)
    for name, eligible in [("within H", np.ones(len(m), bool)), ("within H, 80%", full)]:
        pairs = [g for g, count in Counter(group[eligible]).items() if count == 2]
        keep = np.isin(group, pairs)
        score(name, m[keep], w[keep], latitude, group[keep], plant=name == "within H")
        if name == "within H":
            score("within H + noise", m[keep], w[keep], latitude, group[keep], [noise[keep]])
    held_out(m, w, f)


if __name__ == "__main__":
    main()
