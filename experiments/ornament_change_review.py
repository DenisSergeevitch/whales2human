#!/usr/bin/env python3
"""Review check for T-1034: is the C2 permutation calibrated for the whole rule?

Written after the frozen run, in answer to a review of pull request 1034.
The frozen step C2 chose its comparison codas with the observed ornament
labels (the published rule drops an unornamented coda that has an ornament at
positions j-4..j+3) and then permuted the labels inside that already chosen
set. Membership of the set is therefore a function of the labels being
permuted, and the frozen p value is not calibrated for the complete rule.

Two repairs are run here, each for the forward test and its mirror in time:

A  the comparison set is every unornamented coda of the stratum, so the set
   does not depend on the labels and the within-stratum permutation is exact;
B  the labels are permuted within strata over every coda, and the published
   exclusion is applied again inside every permutation before the statistic
   (observed minus expected within strata) is computed.

Nothing here changes the frozen scorer or its output.
Plan and page: theories/current/ornament-change.md. Standard library only.
"""
import argparse
import pathlib
import random
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ornament_change as oc  # noqa: E402

PERMS = 10000
SEED = 10340


def population(rows, blocks, two_roles=False, backwards=False, keep=None, extra=None):
    """Every coda of every scored block, in scan order, with its exclusion window.

    Returns parallel lists: row index, stratum key, change, and the half-open
    window [lo, hi) of population positions the published rule inspects.
    """
    idx, key, change, lo, hi = [], [], [], [], []
    for ids in blocks:
        n = len(ids)
        if rows[ids[-1]].t - rows[ids[0]].t == 0:
            continue
        if keep is not None and not keep(rows[ids[0]].book):
            continue
        flags = oc.pair_flags(rows, ids, two_roles)
        if backwards:
            ids, flags = ids[::-1], flags[::-1]
        base = len(idx)
        for j in range(n):
            idx.append(ids[j])
            stratum = (oc.pos_class(j, n), flags[j])
            key.append(stratum if extra is None else stratum + (extra(rows[ids[j]].book),))
            change.append((1 - flags[j]) in flags[j:min(n - 1, j + 5)] or j == n - 1)
            lo.append(base + max(0, j - 4))
            hi.append(base + min(n - 1, j + 4))
    return idx, key, change, lo, hi


def statistic(lab, key_id, change, lo, hi, n_keys):
    """The frozen C2 statistic with the exclusion applied to `lab`.

    Returns observed ornamented changes, their expectation within strata over
    the selected set, and the Mantel-Haenszel numerator and denominator.
    """
    prefix = [0] * (len(lab) + 1)
    for i, x in enumerate(lab):
        prefix[i + 1] = prefix[i] + x
    a = [0] * n_keys
    b = [0] * n_keys
    c = [0] * n_keys
    d = [0] * n_keys
    for i, x in enumerate(lab):
        k = key_id[i]
        if x:
            if change[i]:
                a[k] += 1
            else:
                b[k] += 1
        elif hi[i] > lo[i] and prefix[hi[i]] == prefix[lo[i]]:
            if change[i]:
                c[k] += 1
            else:
                d[k] += 1
    obs = expected = num = den = 0.0
    for k in range(n_keys):
        n = a[k] + b[k] + c[k] + d[k]
        if n == 0:
            continue
        obs += a[k]
        expected += (a[k] + b[k]) * (a[k] + c[k]) / n
        num += a[k] * d[k] / n
        den += b[k] * c[k] / n
    return obs, expected, num, den, sum(c) + sum(d)


def full_procedure(pop, labels, seed, perms=PERMS):
    idx, key, change, lo, hi = pop
    names = sorted(set(key))
    key_id = [names.index(k) for k in key]
    lab = [labels[i] for i in idx]
    obs, expected, num, den, controls = statistic(lab, key_id, change, lo, hi, len(names))
    members = [[i for i, k in enumerate(key_id) if k == s] for s in range(len(names))]
    rng = random.Random(seed)
    draws, kept = [], []
    for _ in range(perms):
        new = lab[:]
        for m in members:
            vals = [lab[i] for i in m]
            if 0 < sum(vals) < len(vals):
                rng.shuffle(vals)
                for i, v in zip(m, vals):
                    new[i] = v
        o, e, _, _, n = statistic(new, key_id, change, lo, hi, len(names))
        draws.append(o - e)
        kept.append(n)
    mean = sum(draws) / len(draws)
    excess = obs - expected
    two = (1 + sum(abs(x - mean) >= abs(excess - mean) - 1e-9 for x in draws)) / (1 + perms)
    upper = (1 + sum(x >= excess - 1e-9 for x in draws)) / (1 + perms)
    draws.sort()
    return {"obs": int(obs), "expected": expected, "excess": excess, "mh": num / den if den else float("nan"),
            "controls": controls, "null_mean": mean, "lo": draws[int(0.025 * perms)],
            "hi": draws[int(0.975 * perms) - 1], "p": two, "p_upper": upper,
            "kept_mean": sum(kept) / len(kept)}


def all_codas(pop, labels, seed, perms=PERMS):
    """Repair A: every unornamented coda is a comparison coda."""
    idx, key, change, lo, hi = pop
    recs = [oc.Rec(i, "", labels[i] == 1, ch, k[1], k[0], False)
            for i, k, ch in zip(idx, key, change)]
    return oc.stratified(recs, seed, perms)


def frozen_check(rows, labels, blocks):
    """The population statistic must equal the frozen scorer's on the real labels."""
    for back in (False, True):
        pop = population(rows, blocks, backwards=back)
        idx, key, change, lo, hi = pop
        names = sorted(set(key))
        key_id = [names.index(k) for k in key]
        obs, expected, _, _, _ = statistic([labels[i] for i in idx], key_id, change, lo, hi, len(names))
        s = oc.stratified(oc.records(rows, labels, blocks, backwards=back), 1, 1)
        assert obs == s.obs and abs(expected - s.expected) < 1e-9, (back, obs, expected, s.obs, s.expected)


def show(name, rows, labels, blocks, seed, perms, **kw):
    for back in (False, True):
        tag = "backwards" if back else "forward  "
        two = kw.get("two_roles", False)
        pop = population(rows, blocks, two_roles=two, backwards=back, keep=kw.get("keep"))
        f = full_procedure(pop, labels, seed + back, perms)
        a = all_codas(pop, labels, seed + 50 + back, perms)
        print(f"  {name} {tag}")
        print(f"    B exclusion redone in every permutation: {f['obs']} vs {f['expected']:.1f} "
              f"(excess {f['excess']:+.2f}); null mean {f['null_mean']:+.2f}, "
              f"95% {f['lo']:+.2f}..{f['hi']:+.2f}; two-sided p {f['p']:.4f}, "
              f"upper p {f['p_upper']:.4f}; comparison codas {f['controls']} "
              f"(null mean {f['kept_mean']:.0f})")
        print(f"    A every unornamented coda compared      : {a.obs} vs {a.expected:.1f} "
              f"(excess {a.obs - a.expected:+.2f}); Mantel-Haenszel {oc.fmt(a.mh)}, p {a.p:.4f}")


def within_recordings(rows, labels, blocks, perms):
    """Added after the maintainer's review of PR 1034: the frozen strata let the
    shuffle move a label between dates. Here the date, and then the deployment,
    is added to the strata, with the exclusion redone in every shuffle (B) and
    as the frozen step did it, inside the already chosen set."""
    print("\nPOST HOC, after the maintainer's review: labels kept inside one date or deployment")
    for name, extra in (("date      ", lambda book: oc.DATES[book]), ("deployment", lambda book: book)):
        for back in (False, True):
            tag = "backwards" if back else "forward  "
            pop = population(rows, blocks, backwards=back, extra=extra)
            f = full_procedure(pop, labels, SEED + 20 + back, perms)
            recs = [r._replace(pos=(r.pos, extra(r.book)))
                    for r in oc.records(rows, labels, blocks, backwards=back)]
            z = oc.stratified(recs, SEED + 30 + back, perms)
            print(f"  position x own flag x {name} {tag}: {f['obs']} vs {f['expected']:.1f}, "
                  f"Mantel-Haenszel {oc.fmt(f['mh'])}; p {f['p']:.4f} with the exclusion redone "
                  f"(null mean {f['null_mean']:+.2f}), {z.p:.4f} without; "
                  f"{len(set(pop[1]))} strata")


def calibrate(worlds):
    """Repair A readings on the frozen synthetic worlds."""
    print(f"\ncalibration of repair A: {worlds} synthetic worlds per rule, "
          f"{oc.CALIBRATION_PERMS} permutations each")
    for mode in ("edges", "gradient", "effect", "unstable"):
        rng = random.Random(oc.SEED + sum(map(ord, mode)))
        tally = Counter()
        for w in range(worlds):
            rows, labels = oc.synthetic(rng, mode)
            blocks = oc.file_blocks(rows)
            s = all_codas(population(rows, blocks), labels, oc.SEED + w, oc.CALIBRATION_PERMS)
            t = all_codas(population(rows, blocks, backwards=True), labels, oc.SEED + w + 1,
                          oc.CALIBRATION_PERMS)
            tally[oc.verdict(s, t)] += 1
        print(f"  {mode:<8} " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dialogues", help="path to sperm-whale-dialogues.csv (S01)")
    ap.add_argument("--ornaments", help="path to the authors' ornaments.p (S01)")
    ap.add_argument("--perms", type=int, default=PERMS, help="permutations per test")
    ap.add_argument("--calibrate", type=int, metavar="N",
                    help="repair A readings over N synthetic worlds per rule")
    args = ap.parse_args()
    if args.calibrate:
        calibrate(args.calibrate)
        return
    if not (args.dialogues and args.ornaments):
        ap.error("--dialogues and --ornaments are required")
    for path, want in ((args.dialogues, oc.SHA_DIALOGUES), (args.ornaments, oc.SHA_ORNAMENTS)):
        if oc.sha256(path) != want:
            sys.exit(f"checksum mismatch for {path.rsplit('/', 1)[-1]}")
    rows, labels = oc.load_dialogues(args.dialogues), oc.load_labels(args.ornaments)
    blocks = oc.file_blocks(rows)
    frozen_check(rows, labels, blocks)
    print("REVIEW CHECK. Written after the frozen run; the frozen output is unchanged.")
    print("The statistic reproduces the frozen C2 and C3 counts on the real labels.\n")
    n_all = len(population(rows, blocks)[0])
    print(f"codas in scored blocks {n_all}; ornamented {sum(labels[i] for i in population(rows, blocks)[0])}\n")
    show("published flag, all dates", rows, labels, blocks, SEED, args.perms)
    show("two roles required (C6)  ", rows, labels, blocks, SEED + 2, args.perms, two_roles=True)
    dev = lambda book: oc.DATES[book] in oc.DEVELOPMENT
    show("seven development dates  ", rows, labels, blocks, SEED + 4, args.perms, keep=dev)
    not_largest = lambda book: oc.DATES[book] != "2015-03-02"
    show("without 2015-03-02       ", rows, labels, blocks, SEED + 6, args.perms, keep=not_largest)
    within_recordings(rows, labels, blocks, args.perms)


if __name__ == "__main__":
    main()
