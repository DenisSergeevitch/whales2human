"""One-command synthetic benchmark. No field, network or model input."""
import argparse
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.stats import beta, binom

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sea import CASES, FS, RECEIVERS, STATIONS, scene
from methods import METHODS, detect, decode, outages
from score import evaluate, validate, self_test
from audit import audit


def ident(audio):
    return hashlib.sha256(audio.astype("<f8", copy=False).tobytes()).hexdigest()


def generate(seed):
    records = {case: scene(seed, case) for case in CASES}
    wave = {k: v[0] for k, v in records.items()}
    for k in ("decoy", "shared"):
        if ident(wave[k]) != ident(wave["reply"]):
            raise ArithmeticError("Unpaired alternative")
    if not np.array_equal(wave["quiet"][:, :86400], wave["late"][:, :86400]):
        raise ArithmeticError("Changed early audio")
    # Independent support mask from the key and distances, never sent to the picker.
    clicks = records["busy"][1]["calls"][1]["clicks"]
    start = np.array(clicks) - round(np.linalg.norm(STATIONS[1] - RECEIVERS[0]) * 32)
    for rec, positive, negative in zip(RECEIVERS, wave["busy"], wave["busy_null"]):
        mask = np.zeros(positive.size, bool)
        for z in (24, -24):
            shift = round(np.linalg.norm(rec - [36, -16, z]) * 32)
            for i in start + shift:
                mask[i-15:i+16] = True
        if not np.array_equal(positive[~mask], negative[~mask]) or np.array_equal(positive, negative):
            raise ArithmeticError("Unpaired background")
    return records


def variants(seed):
    r = generate(seed)
    positive, truth = r["reply"]
    lo, hi = r["busy"][1]["missing"][0]
    gap, missing = positive.copy(), deepcopy(truth)
    gap[:, lo:hi] = 0
    missing["missing"] = [[lo, hi]]
    natural, separated = positive.copy(), deepcopy(truth)
    natural[:, lo:hi] = r["quiet"][0][:, lo:hi]
    times = separated["calls"].pop()["clicks"]
    separated["calls"].extend(dict(source=1, clicks=ts, reply=False)
                               for ts in (times[:1], times[2:]))
    if outages(gap) != [times[1]] or outages(natural):
        raise ArithmeticError("Unexpected dropout")
    other = deepcopy(r["busy"][1])
    other["calls"][1]["reply"] = False
    return dict(reply=r["reply"], gap=(gap, missing), natural=(natural, separated),
                busy=r["busy"], busy_null=r["busy_null"],
                shared_busy=(r["busy"][0], other), quiet=r["quiet"], echo=r["echo"])


def limits(rows, n):
    pos = rows["busy"]["success"]
    neg = rows["busy_null"]["false_alerts"]
    alpha = .05 / 6
    lo = float(beta.ppf(alpha, pos, n-pos+1)) if pos else 0.
    hi = float(beta.ppf(1-alpha, neg+1, n-neg)) if neg < n else 1.
    if ((lo >= .80) != (binom.sf(pos-1, n, .80) <= alpha)
            or (hi <= .10) != (binom.cdf(neg, n, .10) <= alpha)):
        raise ArithmeticError("Limits disagree with binomial tests")
    return dict(lower_recovery=lo, upper_false=hi, passed=lo >= .80 and hi <= .10)


def unique(items):
    d = dict(items)
    if len(d) != len(items):
        raise ValueError("Duplicate JSON key")
    return d


def run(args):
    self_test()
    external = None
    methods = METHODS if args.method == "all" else (args.method,)
    if args.score:
        external = json.loads(args.score.read_text(encoding="utf-8"), object_pairs_hook=unique)
        if type(external) is not dict:
            raise ValueError("Expected predictions keyed by audio ID")
        methods = ("external",)
    if args.export:
        args.export.mkdir(parents=True, exist_ok=False)
    follow = args.suite == "outage"
    cases = ("reply", "gap", "natural", "busy", "busy_null", "shared_busy", "quiet", "echo") if follow else CASES
    generator = variants if follow else generate
    report = dict(first=args.first, n=args.n, suite=args.suite, methods={}, example={}, trials=[])
    for name in methods:
        report["methods"][name] = dict(cases={c: Counter() for c in cases}, prefix_changes=None if follow else 0)
    cache = {}
    kind = None
    for seed in range(args.first, args.first + args.n):
        early = {}
        for case, (audio, truth) in generator(seed).items():
            uid = ident(audio)
            if uid not in cache:
                cache[uid] = {}
                if args.export:
                    np.save(args.export / (uid + ".npy"), audio.astype("<f8", copy=False),
                            allow_pickle=False)
            if args.export:
                continue
            audio.flags.writeable = False
            for name in methods:
                if name not in cache[uid]:
                    if external is None:
                        pred = decode(audio, detect(name, audio), args.policy)
                    else:
                        if uid not in external:
                            raise ValueError(f"No prediction for {uid}")
                        pred = external.pop(uid)
                        fmt = "peaks" if type(pred) is list else "full"
                        if kind is not None and kind != fmt:
                            raise ValueError("Do not mix peak lists and full predictions")
                        kind = fmt
                        if fmt == "full" and args.policy != "original":
                            raise ValueError("A full submission already supplies the groups")
                        if fmt == "peaks":
                            validate(dict(peaks=pred, calls=[], links=[]), audio.shape[1])
                            pred = decode(audio, pred, args.policy)
                    validate(pred, audio.shape[1])
                    cache[uid][name] = pred
                pred = cache[uid][name]
                stats = evaluate(truth, pred)
                audit(truth, pred, stats)
                if seed == args.first:
                    report["example"].setdefault(case, {})[name] = pred
                row = report["methods"][name]
                row["cases"][case].update(stats)
                prefix = [p for p in pred["peaks"] if p < 72000]
                if case == "quiet":
                    early[name] = prefix
                if case == "late":
                    row["prefix_changes"] += int(prefix != early[name])
                if args.json:
                    report["trials"].append(dict(seed=seed, scene=case, method=name,
                                                 audio_id=uid, **stats))
    if args.export:
        print(f"Exported {len(cache)} unique unlabeled arrays. Channel first, 48000 Hz.")
        return
    if external:
        raise ValueError("Unexpected audio IDs")
    report.update(unique_inputs=len(cache), submission=kind, policy=args.policy)
    print(f"{args.n} paired seeds from {args.first}, {len(cache)} unique waveforms")
    print("case        hits/direct covered_hits/covered extra/peaks echo "
          "recovered/groups role/recovered links_ok/proposed success false_alerts")
    for name, row in report["methods"].items():
        print(name)
        for case, s in row["cases"].items():
            print(f"{case:10s} {s['hits']}/{s['direct']} {s['covered_hits']}/{s['covered']} "
                  f"{s['peaks'] - s['hits']}/{s['peaks']} {s['echo_hits']} "
                  f"{s['recovered']}/{s['groups']} {s['correct_role']}/{s['recovered']} "
                  f"{s['correct_links']}/{s['links']} {s['success']} {s['false_alerts']}")
        key = row["cases"]
        comparison = {"busy": key["gap"], "busy_null": key["natural"]} if follow else key
        g = row["gates"] = limits(comparison, args.n)
        status = "PASS" if g["passed"] else "FAIL"
        if follow or args.n != 64 or args.first != 781200 or args.score or args.policy != "original":
            status = "diagnostic only"
        print(f"prefix changes={row['prefix_changes']} lower recovery={g['lower_recovery']:.6f} "
              f"upper false={g['upper_false']:.6f} {status}")
    if args.json:
        with args.json.open("x", encoding="utf-8") as f:
            json.dump(report, f, indent=2, allow_nan=False)
            f.write("\n")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to retain validation checks")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--n", type=int, default=64, help="number of paired draws")
    p.add_argument("--first", type=int, help="first seed (primary 781200, outage 781300)")
    p.add_argument("--suite", choices=("primary", "outage"), default="primary")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--method", choices=("all", *METHODS), default="all")
    group.add_argument("--export", type=Path, help="new directory for observation arrays only")
    group.add_argument("--score", type=Path, help="external JSON keyed by audio ID")
    p.add_argument("--policy", choices=("original", "wide", "masked"), default="original")
    p.add_argument("--json", type=Path, help="new detailed report file")
    args = p.parse_args()
    if args.first is None:
        args.first = 781300 if args.suite == "outage" else 781200
    if args.n < 1 or args.first < 0 or (args.export and args.json):
        p.error("Use positive n, nonnegative first seed, and separate export from scoring")
    try:
        run(args)
    except (ValueError, OSError) as exc:
        p.error(str(exc))
