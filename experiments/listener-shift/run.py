"""One conditional movement forecast and three separate inventory checks."""

import argparse
import csv
import sys
import warnings
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, pairwise
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE / "compass-repair"))
import expected_turn as parent
from repair import repair

TAGS = parent.DEV + parent.LATER


def inventory(root, norway):
    import rdata

    with parent.verified(
        BASE / "adult-contact-r04/episode-evidence.tsv",
        "f2c54e6c44258f45865280b1938bc3eaf6637900100327709d594d8f5bd50223",
    ).open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    times = Counter(r["coda_end_to_motion_seconds"] for r in rows)
    print("H2 contexts", len(rows), "dates", len({r["date"] for r in rows}), "timing", dict(times))

    voices = defaultdict(list)
    seen, unknown = set(), Counter()
    with parent.table(root, "retag.csv") as f:
        reader = csv.DictReader(f)
        for i, r in enumerate(reader, 2):
            tag = r["REC"][2:6]
            seen.add(tag)
            if not r["Focal"]:
                unknown[tag] += 1
                continue
            if int(r["Whale"]) > 1 and float(r["Focal"]) == 0 and int(r["IDN"]) == 0:
                long = r["guy_coda_type"].strip() == "1+1+3" and Decimal(r["Duration"]) >= Decimal(
                    "1.075"
                )
                voices[tag, r["REC"], r["Whale"]].append((Decimal(r["TsTo"]), i, long))
    counts = {tag: Counter() for tag in TAGS}
    print("H3 unknown focal excluded", dict(unknown))
    for tag in sorted(seen):
        counts.setdefault(tag, Counter())
    disjoint = Counter()
    for (tag, _, _), calls in voices.items():
        calls.sort()
        free = 0
        for j in range(len(calls) - 7):
            block = calls[j : j + 8]
            if all(0 < b[0] - a[0] <= 12 for a, b in pairwise(block)):
                delta = sum(r[2] for r in block[4:]) - sum(r[2] for r in block[:4])
                counts[tag][np.sign(delta)] += 1
                if delta and j >= free and tag in TAGS:
                    disjoint[tag] += 1
                    free = j + 8
    print("H3 post hoc disjoint non-ties", sum(disjoint.values()), dict(disjoint))
    print("H3 tag decrease tie increase")
    for tag, c in counts.items():
        print(tag, c[-1], c[0], c[1])
    for label, tags in (("primary", TAGS), ("all views", counts)):
        print(
            "H3",
            label,
            sum(sum(counts[t].values()) for t in tags),
            "both dates",
            sorted({t[:3] for t in tags if counts[t][-1] and counts[t][1]}),
        )
    for file, digest, who, when in [
        (
            "Manuscript_mtab_etab.Rd",
            "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
            "Tag_ID",
            "Start_UTC",
        ),
        (
            "Supplementary_data.Rdata",
            "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
            "ind",
            "datetime",
        ),
    ]:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
            m = rdata.read_rda(parent.verified(norway / file, digest))["mtab"]
        steps = Counter()
        for _, g in m.groupby(who, observed=True):
            steps[tuple(map(float, np.unique(np.diff(np.sort(g[when].to_numpy(float))))))] += 1
        print("H4", file, "rows", len(m), "step(s): tags", dict(steps))
        print("fields", ",".join(m.columns))


@dataclass
class Case:
    tag: str
    chain: int
    line: int
    sign: int
    strict: bool
    far: bool
    x: np.ndarray
    y: np.ndarray | None


def movement(w, group, t, gap, delta, score):
    angles = Rotation.from_euler("ZYX", w[:, 1:] * [1, -1, 1])
    # Inventory computes past paths only, including the decision tick.
    r = angles if score else angles[:207]
    path = np.degrees((r[:-1].inv() * r[1:]).magnitude())
    rates = np.log1p(np.convolve(path, np.ones(20), "valid") / 2)
    x = []
    for shift in (0, 12, 60):
        end = 206 - shift
        basic = parent.features(w, rates, group, t, gap, shift, motion_only=shift == 12)
        fine = np.log1p(path[end - 40 : end].reshape(8, 5).sum(axis=1) * 2)
        p = w[end - 100 : end, 2]
        wave = np.arange(100) * (2 * np.pi / 50)
        proxy = [(p - p.mean()) @ f(wave) for f in (np.sin, np.cos)]
        x.append([*basic, *fine, w[end, 3], *proxy, abs(float(delta))])
    y = None
    if score:
        y = np.array([path[k : k + 10].sum() - path[k + 10 : k + 20].sum() for k in (220, 160)])
    return np.array(x), y


def cases(root, score):
    calls = parent.read_calls(root, TAGS)
    chain = 0
    for tag in TAGS:
        data = parent.sensors(root, tag)
        if tag == "114b":
            mat = loadmat(root / "S06/sw14_114bprh10.mat", squeeze_me=True)
            repair(mat)
            data[:, 1:] = np.column_stack([mat[k] for k in ("head", "pitch", "roll")])[: len(data)]
        group = calls[tag]
        other = [c for k, rows in calls.items() if k != tag and k[:3] == tag[:3] for c in rows]
        pulse, copies = parent.source_flags(group, other)
        marks = sorted((s, c.line) for c in group for s in accumulate(c.gaps, initial=c.start))
        counts = Counter()
        last, chains = -100, {}
        for t, u, v, cue in sorted(
            parent.scheduled(group, counts), key=lambda r: (r[0], r[2].line)
        ):
            decision = t + parent.BAND
            used = (u, v, cue) if cue else (u, v)
            if any(parent.competes(c, marks, decision, parent.CLOSE) for c in used):
                counts["competing"] += 1
                continue
            i = int(10 * t)
            w = data[i - 200 : i + 41]
            if i < 200 or len(w) < 241 or not np.isfinite(w).all():
                counts[
                    "missing history"
                    if i < 200 or len(w) < 207 or not np.isfinite(w[:207]).all()
                    else "missing followup"
                ] += 1
                continue
            if t - last < 2:
                counts["spacing"] += 1
                continue
            last = t
            if not cue or cue.start == t:
                counts["zero" if cue else "unmarked"] += 1
                continue
            delta = cue.start - t
            sign = 1 if delta > 0 else -1
            if v.rec not in chains or t - chains[v.rec][0] > 12:
                chain += 1
                counts["chains"] += 1
                chains[v.rec] = (t, chain)
            key = chains[v.rec][1]
            chains[v.rec] = (t, key)
            strict = (
                len(cue.gaps) >= 2
                and min(cue.gaps[:2]) > 0
                and cue.start + sum(cue.gaps[:2]) <= decision
                and abs(delta) > Decimal(".10")
                and not any(parent.competes(c, marks, decision, Decimal(".020")) for c in used)
            )
            counts["late" if sign > 0 else "early return"] += 1
            counts["strict"] += int(strict)
            counts[pulse.get(cue.line, "unknown")] += 1
            counts["copy"] += int(any(c.line in copies for c in used))
            x, y = movement(w, group, t, v.start - u.start, delta, score)
            yield Case(tag, key, cue.line, sign, strict, pulse.get(cue.line) == "far", x, y)
        print("H1", tag, len(group), dict(counts))


def weights(tag, chain):
    _, inverse, count = np.unique(chain, return_inverse=True, return_counts=True)
    w = 1.0 / count[inverse]
    for day in np.unique(tag):
        w[tag == day] /= w[tag == day].sum()
    return w / w.sum()


def arrays(rows):
    return (
        np.array([r.tag for r in rows]),
        np.array([r.chain for r in rows]),
        np.array([r.sign for r in rows]),
        np.array([r.x for r in rows]),
    )


def fit(x, y, day, chain, train, test):
    w = weights(day[train], chain[train])
    mean = w @ x[train]
    sd = np.sqrt(w @ (x[train] - mean) ** 2)
    sd[sd < 1e-12] = 1
    z = (x - mean) / sd
    left = z[train].T * w
    beta = np.linalg.solve(left @ z[train] + 0.05 * np.eye(len(mean)), left @ y[train])
    return w @ y[train] + z[test] @ beta, beta[-1] / sd[-1]


def predict(rows, y, mode=0, decoy=False):
    day, chain, sign, x = arrays(rows)
    group = np.where(day == "085a", "078a", day)
    dev = np.isin(day, parent.DEV)
    if decoy:
        source = sign.copy()
        for d in np.unique(day):
            keys = np.unique(chain[day == d])
            for a, b in zip(keys, np.roll(keys, -1)):
                target = np.flatnonzero(chain == a)
                donor = source[chain == b]
                sign[target] = donor[np.arange(len(target)) * len(donor) // len(target)]
    rival = x[:, mode]
    full = np.column_stack((rival, sign))
    base, added = np.empty_like(y), np.empty_like(y)
    for g in np.unique(group[dev]):
        test = group == g
        train = dev & ~test
        base[test], _ = fit(rival, y, day, chain, train, test)
        added[test], _ = fit(full, y, day, chain, train, test)
    base[~dev], _ = fit(rival, y, day, chain, dev, ~dev)
    added[~dev], slope = fit(full, y, day, chain, dev, ~dev)
    return base, added, slope


def simulate(rows):
    rows = [r for r in rows if r.tag in parent.DEV]
    day, chain, sign, _ = arrays(rows)
    ids, index = np.unique(chain, return_inverse=True)
    rng = np.random.default_rng(64203)
    w = weights(day, chain)
    for k in (0, 0.25, 0.5, 1):
        y = (
            rng.normal(size=(len(ids), 1000))[index]
            + rng.normal(size=(len(day), 1000))
            + k * sign[:, None]
        )
        a, b, slope = predict(rows, y)
        hit = np.mean(((w @ (y - b) ** 2) <= 0.95 * (w @ (y - a) ** 2)) & (slope > 0))
        z = 1.96
        width = z * np.sqrt(hit * (1 - hit) / 1000 + z * z / 4e6)
        center = hit + z * z / 2000
        print(
            f"planted {k}: {hit:.3f} Wilson {(center - width) / (1 + z * z / 1000):.4f} {(center + width) / (1 + z * z / 1000):.4f}"
        )


def summarize(rows, label, mode=0, decoy=False, detailed=False):
    day, chain, _, _ = arrays(rows)
    y = np.array([r.y[int(mode == 2)] for r in rows])
    a, b, slope = predict(rows, y, mode, decoy)
    gain = []
    for panel, mask in (("dev", np.isin(day, parent.DEV)), ("later", np.isin(day, parent.LATER))):

        def losses(select):
            w = weights(day[select], chain[select])
            return (
                w @ np.column_stack((y[select], y[select] - a[select], y[select] - b[select])) ** 2
            )

        zero, history, added = losses(mask)
        gain.append(1 - added / history)
        print(
            f"{label} {panel} n={mask.sum()} chains={len(set(chain[mask]))} "
            f"zero={zero:.8f} history={history:.8f} signed={added:.8f} gain={gain[-1]:+.6%} slope={slope:+.6f}"
        )
        if detailed:
            for tag in dict.fromkeys(day[mask]):
                ix = day == tag
                z, h, f = losses(ix)
                print(f"{tag} {ix.sum()} {z:.6f} {h:.6f} {f:.6f} {1 - f / h:+.3%}")
            delta = (y - a) ** 2 - (y - b) ** 2
            for pick in (np.argmin, np.argmax):
                i = np.flatnonzero(mask)[pick(delta[mask])]
                print(
                    f"{day[i]} return line {rows[i].line} sign {rows[i].sign:+d} "
                    f"Y={y[i]:+.4f} history={a[i]:+.4f} signed={b[i]:+.4f}"
                )
    return gain


def evaluate(rows):
    summarize(rows, "primary", detailed=True)
    summarize(rows, "preband", 1)
    summarize(rows, "placebo", 2)
    summarize(rows, "decoy", decoy=True)
    summarize([r for r in rows if r.strict], "strict")
    jack = []
    for d in TAGS:
        if d == "085a":
            continue
        drop = {"078a", "085a"} if d == "078a" else {d}
        g = summarize([r for r in rows if r.tag not in drop], "omit-" + "+".join(sorted(drop)))
        if d in parent.DEV:
            jack.append(g[0])
    print(f"development gain jackknife SE={np.std(jack) * np.sqrt(len(jack) - 1):.6%}")


def shared_state(rows):
    rows = [r for r in rows if r.tag in parent.DEV]
    day, chain, state, _ = arrays(rows)
    ids, index = np.unique(chain, return_inverse=True)
    w = weights(day, chain)
    rng = np.random.default_rng(64204)
    hits = []
    for mode in (0, 2):
        y = (
            rng.normal(size=(len(ids), 1000))[index]
            + rng.normal(size=(len(day), 1000))
            + state[:, None]
        )
        a, b, slope = predict(rows, y, mode)
        hits.append(((w @ (y - b) ** 2) <= 0.95 * (w @ (y - a) ** 2)) & (slope > 0))
    print(
        "shared state /1000: after, before, both",
        hits[0].sum(),
        hits[1].sum(),
        (hits[0] & hits[1]).sum(),
    )


def concentration(rows):
    first = {}
    for r in rows:
        first.setdefault(r.chain, r)
    for name, subset in [
        ("first", list(first.values())),
        ("far-strict", [r for r in rows if r.strict and r.far]),
    ]:
        print(
            "post hoc",
            name,
            "early/late",
            {
                t: [sum(r.tag == t and r.sign == sign for r in subset) for sign in (-1, 1)]
                for t in TAGS
            },
        )
        summarize(subset, name)

    subset = list(first.values())
    summarize(subset, "first-preband", 1)
    summarize(subset, "first-placebo", 2)
    summarize(subset, "first-decoy", decoy=True)
    sign_only(subset, "first sign only")
    sign_only(subset, "sign placebo", mode=1)
    sign_only(subset, "sign decoy", decoy=True)
    for tag in TAGS:
        if tag != "085a":
            drop = {"078a", "085a"} if tag == "078a" else {tag}
            sign_only(
                [r for r in subset if r.tag not in drop], "sign omit-" + "+".join(sorted(drop))
            )


def sign_only(subset, label, mode=0, decoy=False):
    day, chain, sign, _ = arrays(subset)
    if decoy:
        for t in np.unique(day):
            sign[day == t] = np.roll(sign[day == t], 1)
    dev = np.isin(day, parent.DEV)
    group = np.where(day == "085a", "078a", day)
    y = np.array([r.y[mode] for r in subset])
    pred = np.zeros_like(y)
    for test in [group == g for g in np.unique(group[dev])] + [~dev]:
        train = dev & ~test
        w = weights(day[train], chain[train])
        pred[test] = sign[test] * (w @ (sign[train] * y[train]))
    if label == "first sign only":
        for tag in TAGS:
            mask = day == tag
            print(
                "  date",
                tag,
                "mean sign*Y",
                np.mean(sign[mask] * y[mask]),
                "MSE saved",
                np.mean((y**2 - (pred - y) ** 2)[mask]),
            )
    for panel, mask in (("dev", dev), ("later", ~dev)):
        w = weights(day[mask], chain[mask])
        mse = w @ (pred[mask] - y[mask]) ** 2
        zero = w @ y[mask] ** 2
        print(f"{label} {panel} MSE={mse:.6f} zero={zero:.6f} gain={1 - mse / zero:+.4%}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("norway", type=Path)
    parser.add_argument("action", choices=["inventory", "score"])
    args = parser.parse_args()
    if args.action == "inventory":
        inventory(args.root, args.norway)
        rows = list(cases(args.root, False))
        simulate(rows)
        shared_state(rows)
    else:
        rows = list(cases(args.root, True))
        evaluate(rows)
        concentration(rows)


if __name__ == "__main__":
    main()
