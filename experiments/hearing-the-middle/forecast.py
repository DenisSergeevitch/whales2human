"""Time the burst after two intervals. All derived rows stay in a private folder."""

import argparse
from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import clock
import inventory
import sound

REPEAT_SHA = "4ea754986f319f08d6e748799fab1903e41277276223e6f04b4565c07076db9e"


def table(path, rows):
    if not rows:
        raise ValueError(f"No rows for {path.name}")
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def repeats():
    path = inventory.checked(HERE / "repeats.tsv", REPEAT_SHA)
    with path.open(newline="") as f:
        return {(r["file"], int(r["line"])) for r in csv.DictReader(f, delimiter="\t")}


def parts(stem):
    if stem.startswith("CETI"):
        return "Remote", "20" + stem[4:6], stem[:10]
    return "May", "2018-05-" + {"140": "20", "143": "23"}[stem[2:5]], stem


def read_sound(path):
    info = sf.info(str(path))
    k = 96 if path.name.startswith("CETI") else 60
    assert (info.samplerate, info.subtype) == (k * 1000, "PCM_16")
    assert info.channels == (2 if path.stem == "CETI22-027" else 1)
    pcm, _ = sf.read(path, dtype="int16", always_2d=True)
    return pcm[:, 0], k


def records(pairs, dictionary, excluded):
    audit, events = [], []
    for sheet, wave in pairs:
        stem = sheet.stem
        panel, date, key = parts(stem)
        pcm, k = read_sound(wave)
        flags = ("primary", "prefix") if panel == "Remote" else ("primary",)
        for mask in flags:
            omit = excluded if mask == "primary" else set()
            for line, reason, pair in sound.anchors(sheet, k, omit):
                ref = dict(mask=mask, panel=panel, period=date, key=key, file=stem, line=line)
                if pair:
                    a, c = pair
                    reason = sound.coverage(a, c, k, len(pcm))
                if not reason:
                    # Physically restrict the input to data available at issue.
                    reason, p = sound.opening(pcm[: c + 4 * k], a, c, k)
                audit.append(dict(**ref, status=reason or "scored"))
                if reason:
                    continue
                guesses = dictionary.forecast(p.y - p.x, p.z - p.y, k)
                rail = sound.saturated(pcm, p, k)
                post, pre = sound.scan(pcm, p, k)
                row = dict(
                    **ref,
                    k=k,
                    first=a,
                    third=c,
                    x=p.x,
                    y=p.y,
                    z=p.z,
                    noise=p.noise,
                    weakest=p.weakest,
                    rail=rail,
                )
                for m, (d, votes) in guesses.items():
                    row[m + "d"] = d
                    row[m + "votes"] = votes
                    for t, field in (("f", post), ("b", pre)):
                        hit, left, right = sound.outcome(field, d)
                        row[m + t + "hit"] = hit
                        row[m + t + "left"] = left
                        row[m + t + "right"] = right
                        row[m + t] = hit - (left + right) / 2
                events.append(row)
    return audit, events


def subsets(events):
    def group(period, select):
        return [r for r in select if r["period"] == period]

    for mask, label in [("primary", "May"), ("primary", "Remote"), ("prefix", "Remote")]:
        rows = [r for r in events if r["mask"] == mask and r["panel"] == label]
        name = label if mask == "primary" else "Remote-prefix"
        yield name, rows
        yield name + "-clean", [r for r in rows if not r["rail"]]
        if mask == "primary":
            for date in sorted({r["period"] for r in rows}):
                yield date, group(date, rows)
            if label == "Remote":
                for key in sorted({r["key"] for r in rows}):
                    yield key, [r for r in rows if r["key"] == key]


def sums(rows):
    summaries, contrasts = [], []
    for name, subset in subsets(rows):
        if not subset:
            continue
        may = name in ("May", "May-clean")
        units = [r["period" if may else "key"] for r in subset]
        freq = Counter(units)
        unit = np.array(units)
        w = np.array([1 / freq[u] for u in units]) if may else np.ones(len(units))
        w /= w.sum()

        def col(c):
            return np.array([r[c] for r in subset])

        def avg(x):
            return f"{np.sum(x * w):.9f}"

        base = dict(sample=name, n=len(subset), rail=int(sum(col("rail"))))
        for m in clock.METHODS:
            hit = col(m + "fhit")
            summaries.append(
                dict(
                    **base,
                    model=m,
                    n_hit=hit.sum(),
                    hit=avg(hit),
                    left=avg(col(m + "fleft")),
                    right=avg(col(m + "fright")),
                    score=avg(col(m + "f")),
                    back=avg(col(m + "b")),
                    zero_votes=(col(m + "votes") == 0).sum(),
                )
            )
            if m == "O":
                continue
            delta = col("Of") - col(m + "f")
            raw = col("Ofhit") - hit
            back = col("Ob") - col(m + "b")
            disjoint = np.abs(col("Od") - col(m + "d")) > 24
            leave = [
                np.average(delta[unit != u], weights=w[unit != u])
                for u in sorted(freq)
                if len(freq) > 1
            ]
            contrasts.append(
                dict(
                    **base,
                    rival=m,
                    gain=avg(delta),
                    hit_gain=avg(raw),
                    back_gain=avg(back),
                    adjusted=avg(delta - back),
                    omit_min=f"{min(leave):.9f}" if leave else "",
                    omit_max=f"{max(leave):.9f}" if leave else "",
                    wins=(delta > 0).sum(),
                    losses=(delta < 0).sum(),
                    ties=(delta == 0).sum(),
                    apart=disjoint.sum(),
                    O_only=((raw > 0) & disjoint).sum(),
                    rival_only=((raw < 0) & disjoint).sum(),
                    both=((hit == 1) & (raw == 0) & disjoint).sum(),
                )
            )
    return summaries, contrasts


def run(s01, may, remote, dest):
    dest.mkdir(parents=True, exist_ok=True)
    pairs = inventory.sources(s01, may, remote)
    training, counts = clock.read_dictionary(s01)
    assert set(r[1] for r in training) == set(clock.TAGS)
    dictionary = clock.Dictionary(training)
    table(
        dest / "fit.tsv",
        [
            dict(item=k, value=v)
            for k, v in sorted((counts + Counter(r[1] for r in training)).items())
        ],
    )
    audit, events = records(pairs, dictionary, repeats())
    table(dest / "private-audit.tsv", audit)
    table(dest / "private-events.tsv", events)
    tally = Counter((r["mask"], r["period"], r["status"]) for r in audit)
    table(
        dest / "screen.tsv",
        [dict(mask=m, period=d, status=s, n=n) for (m, d, s), n in sorted(tally.items())],
    )
    summary, contrasts = sums(events)
    table(dest / "score.tsv", summary)
    table(dest / "contrast.tsv", contrasts)
    print(
        f"{len(training)} donors. {len(pairs)} audio files. "
        f"{sum(r['mask'] == 'primary' for r in events)} primary openings."
    )
    for rs in contrasts:
        if rs["sample"] in ("May", "Remote"):
            print(rs["sample"], rs["rival"], rs["gain"], rs["adjusted"], rs["omit_min"])


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    for key in ("s01", "may", "remote", "dest"):
        args.add_argument(key, type=Path)
    run(**vars(args.parse_args()))
