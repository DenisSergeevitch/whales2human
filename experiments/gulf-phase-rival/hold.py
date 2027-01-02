#!/usr/bin/env python3
"""Score leftover Gulf encounters against moments that came up and were as quiet or quieter.

    python3 experiments/gulf-phase-rival/hold.py FOLDER

FOLDER holds the tables that turn.py writes. Reads no sound.
"""
import csv, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "group-turns"))
import turn as T

UP, QUIET = 900., 360.
SEED, DRAWS = 20270101, 20000
FLOOR_N, FLOOR_DATES, BAR = 40, 20, .040


def phase(r, m):
    P = r["pieces"]; t = P[:, 0]
    return T.net(P[(t > m - UP) & (t <= m), 2]), int(((t > m - QUIET) & (t <= m)).sum())


def interval(d):
    d = np.asarray(d, float)
    g = np.random.default_rng(SEED)
    b = g.choice(d, (DRAWS, len(d))).mean(1)
    return float(d.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def day(clock):
    import datetime
    return datetime.datetime.fromtimestamp(float(clock), datetime.timezone.utc).date().isoformat()


def load(folder):
    E = {r["encounter"]: r for r in T.read(folder)}
    moments = {}
    for r in csv.DictReader(open(pathlib.Path(folder) / "moments.csv")):
        moments.setdefault(r["encounter"], {})[int(float(r["moment"]))] = r
    return E, moments


def scores(folder):
    E, moments = load(folder)
    rows = []
    phases = []
    for c, r in E.items():
        M = moments[c]
        if M.get(0, {}).get("whole") != "1":
            continue
        others = [int(m) for m in T.OTHERS if M.get(int(m), {}).get("whole") == "1"]
        if len(others) < T.LEAST:
            continue
        call_phase = phase(r, 0.)
        other_phase = [phase(r, m) for m in others]
        phases.append(call_phase); phases.extend(other_phase)
        rows.append((c, r, others, call_phase, other_phase, float(M[0]["net"]), [float(M[m]["net"]) for m in others],
                     [float(M[m]["steep"]) for m in others], float(M[0]["steep"]),
                     [float(M[m]["others"]) for m in others], float(M[0]["others"]),
                     [float(M[m]["turned"]) for m in others], float(M[0]["turned"])))
    return rows, np.array(phases, float)


def pick_rest(call_phase, other_phase):
    up = np.array([p[0] <= 0 for p in other_phase])
    quiet = np.array([p[1] <= call_phase[1] for p in other_phase])
    return up & quiet


def pick_alike(call_phase, other_phase, sd):
    d = (((np.array(other_phase) - call_phase) / sd) ** 2).sum(1)
    k = np.zeros(len(other_phase), bool)
    k[np.argsort(d, kind="stable")[:3]] = True
    return k


def pick_strict(call_phase, other_phase):
    up = np.array([p[0] <= call_phase[0] + 1e-9 for p in other_phase])
    quiet = np.array([p[1] <= call_phase[1] for p in other_phase])
    return up & quiet


def report(name, pairs):
    if not pairs:
        print(f"{name}: none")
        return None
    d = [a - b for a, b in pairs]
    mean, lo, hi = interval(d)
    print(f"{name}: {len(pairs)} encounters, mean {mean:+.3f} ({lo:+.3f} to {hi:+.3f}), positive {sum(x > 0 for x in d)} of {len(d)}")
    return mean, lo, hi, d


def main(folder):
    rows, phases = scores(folder)
    sd = phases.std(0)
    print(f"eligible after coverage {len(rows)}, phase spread {sd[0]:.3f} and {sd[1]:.3f}")
    primary, unmatched, alike, strict, steep, without, turned = [], [], [], [], [], [], []
    abstain = 0
    detail = []
    E = {r["encounter"]: r for r in csv.DictReader(open(pathlib.Path(folder) / "encounters.csv"))}
    for c, r, others, cp, op, call_net, other_net, other_steep, call_steep, other_wo, call_wo, other_tu, call_tu in rows:
        unmatched.append((call_net, float(np.mean(other_net))))
        k = pick_alike(cp, op, sd)
        alike.append((call_net, float(np.mean(np.array(other_net)[k]))))
        s = pick_strict(cp, op)
        if s.any():
            strict.append((call_net, float(np.mean(np.array(other_net)[s]))))
        rest = pick_rest(cp, op)
        steep.append((call_steep, float(np.mean(other_steep))))
        without.append((call_wo, float(np.mean(other_wo))))
        turned.append((call_tu, float(np.mean(other_tu))))
        if not rest.any():
            abstain += 1
            detail.append([c, E[c]["deployment"], E[c]["clock"], E[c]["kind"], day(E[c]["clock"]), f"{call_net:.6f}", "", "", 0, "abstain"])
            continue
        matched = float(np.mean(np.array(other_net)[rest]))
        primary.append((call_net, matched, c, E[c]["deployment"], day(E[c]["clock"]), call_net - matched))
        detail.append([c, E[c]["deployment"], E[c]["clock"], E[c]["kind"], day(E[c]["clock"]), f"{call_net:.6f}", f"{matched:.6f}", f"{call_net - matched:.6f}", int(rest.sum()), "score"])

    print(f"abstained, no rest-and-quiet moment {abstain}")
    got = report("PRIMARY rest and quiet", [(a, b) for a, b, *_ in primary])
    report("side unmatched", unmatched)
    report("side three nearest", alike)
    report("side strict", strict)
    report("side steep", steep)
    report("side without longest sinking line", without)
    report("side time turned round", turned)

    dates = sorted({d for *_, d, _ in primary})
    print(f"primary dates {len(dates)}")
    if primary:
        for dep in sorted({x[3] for x in primary}):
            report(f"  without {dep}", [(a, b) for a, b, c, d, day_, diff in primary if d != dep])
        for day_ in dates:
            pass
        worst = None
        for day_ in dates:
            sub = [(a, b) for a, b, c, d, dd, diff in primary if dd != day_]
            if sub:
                m = float(np.mean([a - b for a, b in sub]))
                if worst is None or m < worst[0]:
                    worst = (m, day_, len(sub))
        if worst:
            print(f"lowest leave-one-date mean {worst[0]:+.3f} without {worst[1]} ({worst[2]} encounters)")
        strongest = max(primary, key=lambda x: abs(x[5]))
        report("without strongest absolute difference", [(a, b) for a, b, c, d, dd, diff in primary if c != strongest[2]])
        print(f"strongest encounter {strongest[2]} {strongest[3]} {strongest[4]} difference {strongest[5]:+.3f}")

    n = len(primary)
    nd = len(dates)
    if got is None or n < FLOOR_N or nd < FLOOR_DATES:
        verdict = "inconclusive"
    else:
        mean, lo, hi, _ = got
        if hi < 0:
            verdict = "opposite"
        elif mean >= BAR and lo > 0:
            verdict = "call adds"
        else:
            verdict = "rival holds"
    print("VERDICT", verdict)

    with open(HERE / "scores.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["encounter", "deployment", "clock", "kind", "date", "call_net", "matched_net", "difference", "moments", "status"])
        w.writerows(detail)


if __name__ == "__main__":
    main(sys.argv[1])
