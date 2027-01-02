"""Post hoc diagnostics. Keep the two planned decisions unchanged."""
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forecast as model
from reference import average, load

RULES = ("trend", "plain", "late")


def direct(p, excluded):
    # Rebuild using only the allowed days, without subtracting from totals.
    rows = [r for d, r in p.days.items() if d not in excluded]
    if len(rows) >= 3 and sum(n for n, _ in rows) >= 10:
        return p.obs-average(y for _, y in rows)


def replay(tables, rules, drop=None):
    """The same complete training cases, test cases and weights for all rules."""
    held = sorted({p.date for p in tables[rules[0]].values()} - {drop})
    by_rule = {k: [] for k in rules}
    for day in held:
        training, test = defaultdict(list), []
        for e, item in tables[rules[0]].items():
            if item.date == drop:
                continue
            r = [direct(tables[k][e], {day, drop}) for k in rules]
            if None in r:
                continue
            if item.date == day:
                test.append(r)
            else:
                training[item.date].append(r)
        if not test or len(training) < 8:
            continue
        for j, k in enumerate(rules):
            correction = average(average(x[j] for x in group) for group in training.values())
            initial = average(x[j]**2 for x in test)
            final = average((x[j]-correction)**2 for x in test)
            by_rule[k].append((len(test), initial, final))
    result = {}
    for k, values in by_rule.items():
        if values:
            n, raw, new = zip(*values)
            result[k] = (sum(n), len(n), average(raw), average(new), average(raw)-average(new))
    return result


def same_tag(tracks, controls, tests):
    out = {}
    cache = {}
    for event in tests:
        out[event] = []
        for _, group in model.cycles(tracks, controls, event, "trend", same=True):
            for m in group:
                if m not in cache:
                    cache[m] = model.profile(tracks, controls, m, "trend", model.FUTURE)
            out[event].append(tuple(cache[m] for m in group))
    return out


def paired_score(folds, controls, drop):
    days, n = [], 0
    for events, shift, _ in folds:
        pairs = []
        for event, r, _ in events:
            means = []
            for group in controls[event]:
                valid = [direct(q, {drop}) for q in group]
                keep = [x for x in valid if x is not None]
                if keep:
                    means.append(average(keep))
            if means:
                pairs.append((r, average(means)))
        if pairs:
            n += len(pairs)
            days.append(tuple(2*shift*average(v)-shift**2 for v in zip(*pairs)))
    if not days:
        return None
    gain, quiet = map(average, zip(*days))
    return n, len(days), sum(a > b for a, b in days), gain, quiet, gain-quiet


def display(z):
    return " ".join(model.fmt(x) for x in z)


def run(tracks):
    events, controls = model.roster(tracks)
    tables = {r: {e: model.profile(tracks, controls, e, r, model.FUTURE) for e in events}
              for r in RULES}
    alternatives = same_tag(tracks, controls, events)
    common, paired = [], []
    days = sorted({track.day for track in tracks})
    for drop in [None]+days:
        rows = replay(tables, RULES, drop)
        folds = model.daily(tables["trend"], drop)
        for k in (RULES if drop is None else ("trend",)):
            recheck = replay(tables, [k], drop)[k]
            original = model.score(model.daily(tables[k], drop))
            assert recheck == (*original[:2], *original[4:7])
        result = paired_score(folds, alternatives, drop)
        if drop is None:
            print("common rule codas days baseline adjusted gain")
            for k, row in rows.items():
                print(k, *row[:2], display(row[2:]))
            if result:
                print("same-tag codas days favoring-onset onset control difference")
                print(*result[:3], display(result[3:]))
        else:
            if len(rows) == len(RULES):
                common.append(rows)
            if result:
                paired.append(result)
    print("day omissions, common and paired checks", len(days), len(common), len(paired))
    for k in RULES:
        values = [r[k][-1] for r in common]
        if values:
            print(k, "gain range", display([min(values), max(values)]))
    for j, label in ((3, "onset"), (4, "control"), (5, "difference")):
        values = [r[j] for r in paired]
        if values:
            print("same-tag", label, "range", display([min(values), max(values)]))


if __name__ == "__main__":
    run(list(load(sys.argv[1])))
