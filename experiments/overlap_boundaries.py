"""T-129: sensitivity of directed starts to annotation boundaries. Python 3.11+."""
import argparse
import csv
import hashlib
import json
import sys
from collections import Counter
from decimal import Decimal as D
from fractions import Fraction
from itertools import accumulate, combinations, pairwise, permutations, product
from pathlib import Path
from typing import NamedTuple

FILES = {
    "S01": ("S01/sperm-whale-dialogues.csv",
            "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"),
    "S19A": ("S19A/dswp-2014-2016-retagged-maor-2025.csv",
             "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}
LOCAL = "sw106a002_9999"
GROUP_OMIT = "sw061b002_14375"
RECS = (LOCAL, GROUP_OMIT, "sw078a001_3209", "sw085a002_9376", "sw090a004_29065")
SHIFT = 3228
STATES = ("absent", "split", "joined")


class Series(NamedTuple):
    row: int
    times: tuple  # absolute milliseconds
    role: int


def read(root, side):
    name, digest = FILES[side]
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check release of {name} against SOURCES.md")
    rows, bad = {rec: {} for rec in RECS}, []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            rec = r["REC"]
            if rec not in rows:
                continue
            if r.get("Tag", rec[:6]) != rec[:6]:
                raise ValueError(f"Tag mismatch at {side} row {i}")
            n = int(r["nClicks"])
            t = D(r["TsTo"] or "NaN") * 1000
            g = [D(r.get(f"ICI{k}") or "NaN") * 1000 for k in range(1, n)]
            if (n < 1 or not t.is_finite() or t < 0 or
                    any(not x.is_finite() or x <= 0 for x in g)):
                bad.append(i)
                continue
            rows[rec][i] = Series(i, tuple(accumulate(g, initial=t)), int(r["Whale"] or 0))
    return rows, bad


def complete(x, y):
    if len(x) != len(y) or len(x) < 3:
        return False
    d = [b-a for a, b in zip(x, y)]
    return max(map(abs, d)) <= 2 and all(abs(b-a) <= 2 for a, b in pairwise(d[:3]))


def candidate(x, y):
    if abs(x[0]-y[0]) > 500:
        return False
    for size in range(max(3, max(len(x), len(y))-1), min(len(x), len(y))+1):
        if any(complete(p, q) for p in combinations(x, size) for q in combinations(y, size)):
            return True
    return False


def match(a, b):
    edges = [(i, j) for i, j in product(a, b) if candidate(a[i].times, b[j].times)]
    degrees = [Counter(edge[k] for edge in edges) for k in (0, 1)]
    pairs = {i: j for i, j in edges if degrees[0][i] == degrees[1][j] == 1}
    unmatched = [[m for i, m in tab.items() if i not in deg]
                 for tab, deg in zip((a, b), degrees)]
    return pairs, unmatched, [len(d)-len(pairs) for d in degrees]


def groups(unmatched):
    """Complete disjoint groups only. No role or outcome filter in matching."""
    found = []
    for side in (0, 1):
        unit = sorted(unmatched[side], key=lambda m: m.times[0])
        for n in range(2, len(unit)+1):
            for parts in combinations(unit, n):
                if any(u.times[-1] >= v.times[0] for u, v in pairwise(parts)):
                    continue
                times = tuple(t for m in parts for t in m.times)
                for single in unmatched[1-side]:
                    if complete(times, single.times):
                        found.append([(side, p.row) for p in parts] + [(1-side, single.row)])
    use = Counter(node for group in found for node in group)
    assert all(n == 1 for n in use.values()) and all(g[-1][0] == 1 for g in found)
    return {g[-1][1]: [i for _, i in g[:-1]] for g in found}


def gaps(t):
    return tuple(b-a for a, b in pairwise(t))


def check_local(a, b, pairs):
    # Independent lookup using exact rhythm alone, including the flanking series.
    x, y = [{gaps(m.times): i for i, m in tab.items()} for tab in (a, b)]
    assert len(x) == len(a) and len(y) == len(b)
    assert {x[g]: y[g] for g in x.keys() & y.keys()} == pairs
    assert all(a[i].times == b[j].times for i, j in pairs.items())
    pieces, offsets = [], []
    for lo, hi in ((0, 9), (9, 16), (16, 23)):
        block = b[SHIFT].times[lo:hi]
        i = x[gaps(block)]
        hits = [(j, k) for j, r in b.items() for k in range(len(r.times)-len(block)+1)
                if gaps(r.times[k:k+len(block)]) == gaps(block)]
        assert hits == [(SHIFT, lo)] and i not in pairs
        pieces.append(i)
        offsets.append(float(block[0]-a[i].times[0]))
    assert pieces == [3132, 3134, 3135] and SHIFT not in pairs.values()
    return pieces, offsets


def score(rows):
    """Expected count by role occupancy. Enumerate actual starts separately."""
    counts = Counter(m.role for m in rows)
    assert min(counts) > 0
    span = max(m.times[-1] for m in rows) - min(m.times[0] for m in rows)
    n = len(rows)
    weights = [n-counts[m.role] for m in rows]
    durations = [m.times[-1]-m.times[0] for m in rows]
    inside = [(a, b) for a, b in permutations(rows, 2)
              if a.times[0] < b.times[0] < a.times[-1]]
    events = sorted((a.row, b.row) for a, b in inside if a.role != b.role)
    exact_E = Fraction(sum(durations) * (n-1)) / Fraction(span)
    return dict(rows=n, opportunities=sum(weights), events=events, O=len(events),
                E=float(sum(w*d for w, d in zip(weights, durations))/span),
                all_O=len(inside), all_E=float(exact_E), exact_E=exact_E, span=span,
                all_events={(a.row, b.row) for a, b in inside})


def layouts(a, b, rec):
    pairs, unmatched, ambiguous = match(a, b)
    joins = groups(unmatched)
    audit = dict(pairs=len(pairs), no_edge=list(map(len, unmatched)), ambiguous=ambiguous,
                 confirmed=joins.copy())
    if rec == LOCAL:
        joins[SHIFT], audit["offsets_ms"] = check_local(a, b, pairs)
        assert pairs[3133] == 3229
        audit["block2_minus_neighbor_end_ms"] = [
            float(a[3134].times[0] - a[3133].times[-1]),
            float(b[SHIFT].times[9] - b[3229].times[-1])]
    if 1376 in joins:
        assert pairs[1393] == 1377
        audit["neighbor_minus_first_end_ms"] = float(a[1393].times[0]-a[1392].times[-1])
        audit["roles"] = [a[i].role for i in (1392, 1393, 1394)]
    # Key each onset by its S01 origin. A joined series keeps its first onset.
    names = pairs | {ids[0]: key for key, ids in joins.items()}
    assert all(a[i].role == b[j].role > 0 for i, j in pairs.items())
    assert all(a[i].role == b[j].role > 0 for j, ids in joins.items() for i in ids)
    result = {}
    for side in FILES:
        context = [a[i] if side == "S01" else b[j]._replace(row=i) for i, j in pairs.items()]
        masks = {}
        for states in product(STATES, repeat=len(joins)):
            rows = context.copy()
            for (j, ids), state in zip(joins.items(), states):
                if state == "absent":
                    continue
                times = (tuple(t for i in ids for t in a[i].times)
                         if side == "S01" else b[j].times)
                assert len(times) == sum(len(a[i].times) for i in ids)
                if state == "joined":
                    rows.append(Series(ids[0], times, b[j].role))
                else:
                    start = 0
                    for i in ids:
                        end = start + len(a[i].times)
                        rows.append(Series(i, times[start:end], a[i].role))
                        start = end
            masks[states] = score(rows)
        # Cross-check the observed endpoint with unmodified rows and actual locators.
        if side == "S01":
            direct = [a[i] for i in pairs] + [a[i] for ids in joins.values() for i in ids]
            native = masks[("split",) * len(joins)]
        else:
            direct = [b[j] for j in names.values()]
            native = masks[("joined",) * len(joins)]
        check = score(direct)
        mapped = native["events"] if side == "S01" else sorted(
            (names[i], names[j]) for i, j in native["events"])
        all_mapped = native["all_events"] if side == "S01" else {
            (names[i], names[j]) for i, j in native["all_events"]}
        assert check == dict(native, events=mapped, all_events=all_mapped)
        result[side] = masks[("absent",) * len(joins)], masks
    return result, names, audit


def pool(records):
    total = {k: sum(x[k] for x in records) for k in
             ("rows", "opportunities", "O", "E", "all_O", "all_E")}
    return dict(total, ratio=total["O"]/total["E"], all_ratio=total["all_O"]/total["all_E"],
                contributing=sum(x["E"] > 0 for x in records))


def directed(records):
    return {(r, i, j) for r, row in records.items() for i, j in row["events"]}


def label_rows(cases, native):
    """Relax only the label restriction within each fixed set of rows."""
    def subsets(records):
        for rec, v in records.items():
            yield "record", rec, [v]
        yield "total", "", list(records.values())
        for rec in records:
            yield "omit", rec, [v for r, v in records.items() if r != rec]

    for s, joint in native.items():
        paired = {r: cases[r][s][0] for r in RECS}
        # All four complete groups lie outside the flagged recording.
        plus4 = joint | {LOCAL: paired[LOCAL]}
        for coverage, records in (("paired", paired), ("plus4", plus4), ("joint", joint)):
            for subset, rec, selected in subsets(records):
                v = pool(selected)
                # Distinct ordered pairs within RECs, never across RECs.
                pairs = sum(x["rows"] * (x["rows"] - 1) for x in selected)
                yield dict(coverage=coverage, table=s, subset=subset, REC=rec, **v,
                           same_pairs=pairs - v["opportunities"],
                           same_O=v["all_O"] - v["O"], same_E=v["all_E"] - v["E"])


def group_records(cases, audit, side, choice):
    """The sw061b deletion, with the flagged sw106a case always absent."""
    records = []
    for r in RECS:
        if r == GROUP_OMIT:
            continue
        primary, masks = cases[r][side]
        mask = tuple(choice.get(k, "absent") for k in audit[r]["confirmed"])
        records.append(primary if r == LOCAL else masks[mask])
    return records


def group_rows(cases, audit, keys):
    for s in FILES:
        for states in product(STATES, repeat=len(keys)):
            choice = dict(zip(keys, states))
            records = group_records(cases, audit, s, choice)
            columns = {f"g{k}": state for k, state in choice.items()}
            yield dict(table=s, omitted=GROUP_OMIT, **columns, **pool(records))


def third_group(cases, audit, keys, names):
    """Add one joined row to a joined pair on the same four recordings."""
    recs = [r for r in RECS if r != GROUP_OMIT]
    for s in FILES:
        for pair in combinations(keys, 2):
            choice = dict.fromkeys(pair, "joined")
            before = group_records(cases, audit, s, choice)
            o = sum(v["all_O"] for v in before)
            e = sum(v["exact_E"] for v in before)
            for k in keys:
                if k in pair:
                    continue
                after = group_records(cases, audit, s, choice | {k: "joined"})
                # Only the REC containing k can gain a new interval or start.
                (r, old, new), = [(r, x, y) for r, x, y in zip(recs, before, after)
                                  if x != y]
                assert new["rows"] == old["rows"] + 1 and new["span"] == old["span"]
                gained = new["all_events"] - old["all_events"]
                lost = old["all_events"] - new["all_events"]
                ids = "|".join(f"{names[r][i]}->{names[r][j]}" for i, j in sorted(gained))
                do = len(gained) - len(lost)
                de = new["exact_E"] - old["exact_E"]
                start = old["exact_E"] / (old["rows"] - 1)  # D/L at fixed span
                interval = de - start  # nd/L
                gap = o + do - e  # E increment needed for equality at the observed O1
                ms_per_count = Fraction(old["span"]) / old["rows"]
                yield dict(table=s, pair="+".join(map(str, pair)), added=k,
                           REC=r, gained_S19A_ids=ids, lost=len(lost),
                           O0=o, O1=o+do, delta_O=do, E0=float(e), E1=float(e+de),
                           delta_E=float(de), delta_E_new_start=float(start),
                           delta_E_new_interval=float(interval),
                           margin0=float(o-e), margin1=float(o+do-e-de),
                           R0=float(o/e), R_O_only=float((o+do)/e),
                           R_E_only=float(o/(e+de)), R1=float((o+do)/(e+de)),
                           crosses_down=o > e and o+do < e+de,
                           gap_to_equality=float(gap),
                           start_surplus=float(start-gap),
                           interval_surplus=float(interval-gap),
                           interval_surplus_ms=float((interval-gap)*ms_per_count),
                           duration_over_mean=float(interval/start))


def edge_rows(a, b, cases, audit, names):
    """Compare outer clicks in the joined 1340 + 1347 + 1376 triple."""
    pairs, groups_end, local = {}, {}, {}
    rec, = [r for r in RECS if 1340 in audit[r]["confirmed"]]
    for r, mapping in names.items():
        for i, j in mapping.items():
            if j == SHIFT:
                continue
            parts = audit[r]["confirmed"].get(j)
            x = tuple(t for p in (parts or [i]) for t in a[r][p].times)
            y = b[r][j].times
            assert x[0] == y[0]
            if parts:
                groups_end[j] = y[-1] - x[-1]
            else:
                pairs[r, j] = abs(y[-1] - x[-1])
            if r == rec:
                local[j] = dict(S01=x, S19A=y)

    kept = [v for (r, j), v in pairs.items() if r != GROUP_OMIT]
    triple = sorted(audit[rec]["confirmed"])
    assert triple == [1340, 1347, 1376]
    original, details, ledger = [], [], []
    for s in FILES:
        joint = group_records(cases, audit, s, dict.fromkeys(triple, "joined"))
        o = sum(v["all_O"] for v in joint)
        e = sum(v["exact_E"] for v in joint)
        for k in triple:
            choice = {j: "joined" for j in triple if j != k}
            old = group_records(cases, audit, s, choice)
            e0 = sum(v["exact_E"] for v in old)
            x = local[k][s]
            others = {j: item[s] for j, item in local.items() if j != k}
            for z in local[k].values():
                assert z[0] == x[0] and not any(
                    min(z[-1], x[-1]) <= t[0] <= max(z[-1], x[-1]) for t in others.values())
            n = len(others)
            span = max(t[-1] for t in others.values()) - min(t[0] for t in others.values())
            rate = Fraction(n) / Fraction(span)
            d = Fraction(x[-1] - x[0])
            cut = d - (o-e0)/rate
            full = (e-o)/rate
            first, last = x[1]-x[0], x[-1]-x[-2]
            assert 0 < cut < full and full > first + last
            for row, trace in edge_contacts(s, k, x, others, groups_end[k], o, e, rate, cut, full):
                details.append(row)
                ledger.extend(trace)
            if k == 1340:  # Preserve the original --edges columns.
                end, left = max((t[-1], j) for j, t in others.items() if t[-1] < x[0])
                start, right = min((t[0], j) for j, t in others.items() if t[0] > x[-1])
                original.append(dict(table=s, REC=rec, pairs=len(pairs), kept=len(kept),
                    max_pair_end_ms=float(max(pairs.values())), max_kept_end_ms=float(max(kept)),
                    **{f"end_delta_{j}_ms": float(v) for j, v in sorted(groups_end.items())},
                    duration_ms=float(d), O=o, E0=float(e0), n=n, span_ms=float(span),
                    interval_cut_ms=float(cut), full_cut_ms=float(full),
                    R_full_at_interval_cut=float(o/(e-rate*cut)),
                    first_gap_ms=float(first), last_gap_ms=float(last),
                    left=left, earlier_ms=float(x[0]-end),
                    right=right, later_ms=float(start-x[-1])))
    return original, details, ledger


def edge_contacts(s, k, x, others, delta, o, e, rate, cut, full):
    """Trace both outer clicks through the original span, including strict ties."""
    def events(lo, hi):
        incoming = {(j, k) for j, t in others.items() if t[0] < lo < t[-1]}
        outgoing = {(k, j) for j, t in others.items() if lo < t[0] < hi}
        return sorted(incoming | outgoing)

    def ids(pairs):
        return "|".join(f"{i}->{j}" for i, j in pairs)

    before = events(x[0], x[-1])
    fixed = o - len(before)
    for side in ("start", "end"):
        left = side == "start"
        limit = x[1]-x[0] if left else x[-1]-x[-2]
        # Signed travel, positive outward. The start can change either direction
        # of an event. Only other starts matter when moving the end.
        points = ({x[0]-p for t in others.values() for p in (t[0], t[-1])} if left
                  else {t[0]-x[-1] for t in others.values()})
        assert not any(-limit < h <= 0 for h in points)  # O fixed until click order fails
        outward = sorted(h for h in points if h > 0)
        hit, following = outward[:2]

        def at(h):
            # A ratio can reach one between finite-decimal event boundaries.
            if left:
                return events(Fraction(x[0])-Fraction(h), x[-1])
            return events(x[0], Fraction(x[-1])+Fraction(h))

        def first_gain(target):
            # Equal starts can reverse a pair without a net gain.
            a, b = next((a, b) for a, b in pairwise(outward)
                        if fixed + len(at((a+b)/2)) == target)
            gained = set(at((a+b)/2)) - set(at(a))
            assert fixed + len(at(a)) == target-1 and len(gained) == 1
            return a, b, ids(gained)

        # The midpoint gives the event set just beyond contact, with no epsilon.
        after = at((hit+following)/2)
        post = fixed + len(after)
        h = Fraction(hit)
        # At the new count the full ratio can return to one before the next event.
        back = (post-e)/rate
        returns = h < back < following
        gain, stop, event83 = first_gain(83)
        gain84, _, event84 = first_gain(84)
        gain85, _, _ = first_gain(85)
        growth = rate * Fraction(gain)
        limit83 = (o+1-e)/rate
        assert o == 82 and limit83 < stop
        limit84 = (84-e)/rate
        room = (x[0]-min(t[0] for t in others.values()) if left
                else max(t[-1] for t in others.values())-x[-1])
        assert gain < gain84 < gain85 <= room and limit84 <= room
        expected84 = e + rate*Fraction(gain84)
        # Check the actual count at E=84 and at each tied start before 85.
        ties = [a for a in outward if gain84 < a < gain85 and fixed+len(at(a)) < 84]
        at_limit = fixed + len(at(limit84))
        row = dict(table=s, group=k, edge=side, delta_end_ms=float(delta),
                   duration_ms=float(x[-1]-x[0]), O=o, interval_cut_ms=float(cut),
                   order_limit_ms=float(limit), cut_reachable=cut < limit,
                   full_cut_ms=float(full), contact_ms=float(hit), O_contact=fixed+len(at(hit)),
                   O_beyond=post, before=ids(before), beyond=ids(after),
                   R_interval_beyond=float(post/(o+rate*(cut+h))),
                   R_full_beyond=float(post/(e+rate*h)),
                   full_return_ms=float(back) if returns else None,
                   window_ms=float(back-h) if returns else None,
                   gain_event=event83, gain_contact_ms=float(gain),
                   E_initial=float(e), delta_E_at_gain=float(growth),
                   E_at_gain=float(e+growth), margin_83=float(o+1-e-growth),
                   equality_83_ms=float(limit83), to_equality_ms=float(limit83-Fraction(gain)),
                   next_after_gain_ms=float(stop),
                   event_84=event84, contact_84_ms=float(gain84),
                   E_at_84=float(expected84), margin_84=float(84-expected84),
                   R_after_84=float(84/expected84), E84_ms=float(limit84),
                   O_at_E84=at_limit, ties_84_ms="|".join(str(float(a)) for a in ties),
                   contact_85_ms=float(gain85))

        # O is constant between consecutive contacts and E increases linearly.
        # Include the endpoint of the original span even if no start is there.
        trace, prior = [], set(before)
        duration = x[-1]-x[0] + sum(t[-1]-t[0] for t in others.values())
        stops = sorted(set(outward) | {room})
        assert stops[-1] == room
        for dist, nxt in zip(stops, stops[1:] + [None]):
            exact = set(at(dist))
            # Beyond the last contact the moving edge has passed every neighbor.
            beyond = set(at((dist+nxt)/2 if nxt is not None else dist+1))
            obs, post = fixed+len(exact), fixed+len(beyond)
            expected = e + rate*Fraction(dist)
            root = (post-e)/rate
            inside = nxt is not None and dist < root < nxt
            trace.append(dict(table=s, group=k, edge=side, shift_ms=float(dist),
                              O_before=fixed+len(prior), O_at=obs, O_after=post,
                              lost_at=ids(sorted(prior-exact)), gained_after=ids(sorted(beyond-exact)),
                              E=float(expected), R_at=float(obs/expected), R_after=float(post/expected),
                              equality_until_next_ms=float(root) if inside else None,
                              span_end=dist == room, summed_ms=float(duration+dist),
                              span_ms=float(len(others)/rate)))
            prior = beyond
        yield row, trace


def interactions(cases, audit, keys):
    """Join A, B or both on the same clicks. The two other groups stay absent."""
    rec = {k: r for r, info in audit.items() for k in info["confirmed"]}
    for s in FILES:
        for a, b in combinations(keys, 2):
            cells = [group_records(cases, audit, s, {a: x, b: y})
                     for x, y in (("split", "split"), ("joined", "split"),
                                  ("split", "joined"), ("joined", "joined"))]
            base, first, second, both = map(pool, cells)
            o = both["all_O"]
            assert all(v["all_O"] == o for v in (base, first, second))
            # Difference within each REC first, so unchanged terms cancel exactly.
            ie = sum((ab["all_E"] - u["all_E"]) - (v["all_E"] - z["all_E"])
                     for z, u, v, ab in zip(*cells))
            r_add = first["all_ratio"] + second["all_ratio"] - base["all_ratio"]
            r_from_e = o / (both["all_E"] - ie)
            result = both["all_ratio"]
            yield dict(table=s, A=a, B=b, REC_A=rec[a], REC_B=rec[b], O=o,
                       E_0=base["all_E"], E_A=first["all_E"], E_B=second["all_E"],
                       E_AB=both["all_E"], I_E=ie, R_0=base["all_ratio"],
                       R_A=first["all_ratio"], R_B=second["all_ratio"],
                       R_add=r_add, R_from_add_E=r_from_e,
                       R_AB=result, nonlinear=r_from_e-r_add, via_E=result-r_from_e,
                       I_R=result-r_add, crosses=base["all_ratio"] < 1 < result,
                       changes_side=(r_add > 1) != (result > 1))


def pair_fit(values):
    """Recover the baseline, single and pair terms at every set of joins."""
    terms, fitted = {}, {}
    for mask in sorted(values, key=len):
        # Subtract all lower orders, including the all-split baseline.
        terms[mask] = values[mask] - sum(v for m, v in terms.items() if m < mask)
        fitted[mask] = sum(v for m, v in terms.items() if m <= mask and len(m) <= 2)
    return fitted, terms


def higher_order(cases, audit, keys):
    """Check triples and the four together, holding membership fixed."""
    for s in FILES:
        for active in [*combinations(keys, 3), tuple(keys)]:
            full = frozenset(active)
            counts, expected = {}, {}
            for order in range(len(active) + 1):
                for joined in combinations(active, order):
                    mask = frozenset(joined)
                    choice = {k: "joined" if k in mask else "split" for k in active}
                    records = group_records(cases, audit, s, choice)
                    counts[mask] = sum(v["all_O"] for v in records)
                    expected[mask] = sum(v["exact_E"] for v in records)

            assert len(set(counts.values())) == 1
            o = counts[full]
            ratios = {m: o/e for m, e in expected.items()}
            e2, _ = pair_fit(expected)
            r2, terms = pair_fit(ratios)
            assert e2 == expected  # Exact fractions, including the split layouts.
            via_pairs = o/e2[full]
            yield dict(table=s, groups="+".join(map(str, active)), O=o,
                       E_pairs=float(e2[full]), E_direct=float(expected[full]),
                       R_pairs=float(r2[full]), R_from_pair_E=float(via_pairs),
                       R_direct=float(ratios[full]), nonlinear=float(via_pairs-r2[full]),
                       via_E=float(ratios[full]-via_pairs),
                       third=float(sum(v for m, v in terms.items() if len(m) == 3)),
                       fourth=float(sum(v for m, v in terms.items() if len(m) == 4)),
                       layouts=len(ratios), above_one=sum(r > 1 for r in ratios.values()),
                       changes_side=sum((r2[m] > 1) != (r > 1) for m, r in ratios.items()))


def analyze(root):
    (a, bad_a), (b, bad_b) = [read(root, s) for s in FILES]
    cases, names, audit = {}, {}, {}
    for rec in RECS:
        cases[rec], names[rec], audit[rec] = layouts(a[rec], b[rec], rec)
    keys = sorted(k for info in audit.values() for k in info["confirmed"])
    assert keys == [1340, 1347, 1376, 1753]
    primary, native, table, reference = {}, {}, [], None
    for s in FILES:
        primary[s] = pool([cases[r][s][0] for r in RECS])
        for flags in product((False, True), repeat=4):
            chosen = [k for k, use in zip(keys, flags) if use]
            for clock, joined in product(FILES, (False, True)):
                records = {}
                for r in RECS:
                    if r == LOCAL:
                        mask = ("joined" if joined else "split",)
                        records[r] = cases[r][clock][1][mask]
                    else:
                        mask = tuple("joined" if k in chosen else "split"
                                     for k in audit[r]["confirmed"])
                        records[r] = cases[r][s][1][mask]
                observed = clock == s and (joined == (s == "S19A")) and all(
                    f == joined for f in flags)
                if observed:
                    native[s] = records
                events = directed(records)
                if reference is None:
                    reference = events
                scores = {omit: pool([v for r, v in records.items() if r != omit])
                          for omit in ("none", *RECS)}
                table.append(dict(background=s, joins=chosen, time106=clock, join106=joined,
                                  native=observed, scores=scores, gained=sorted(events-reference),
                                  lost=sorted(reference-events)))
    old, new = [directed(native[s]) for s in FILES]
    ledger = []
    for r, i, j in sorted(old | new):
        left, right = (r, i, j) in old, (r, i, j) in new
        ledger.append(dict(REC=r, status="same" if left and right else "lost" if left else "gained",
                           S01_A=i if left else None, S01_B=j if left else None,
                           S19A_A=names[r][i] if right else None, S19A_B=names[r][j] if right else None))
    endpoints = {t["background"]: t["scores"] for t in table if t["native"]}
    assert len(endpoints) == 2
    supported = all(v["contributing"] >= (3 if omit == "none" else 2)
                    and v["E"] >= (5 if omit == "none" else 0) and v["ratio"] > 1
                    for scores in endpoints.values() for omit, v in scores.items())
    # Retain the original per-REC JSON schema.
    per_record = {s: {r: {k: v for k, v in row.items() if k not in ("exact_E", "span", "all_events")}
                      for r, row in records.items()} for s, records in native.items()}
    original, triple, contacts = edge_rows(a, b, cases, audit, names)
    return dict(audit=audit, invalid=[bad_a, bad_b], primary=primary, endpoints=endpoints,
                per_record=per_record, labels=list(label_rows(cases, native)),
                groups_without_061=list(group_rows(cases, audit, keys)),
                interactions=list(interactions(cases, audit, keys)),
                higher_order=list(higher_order(cases, audit, keys)),
                third_group=list(third_group(cases, audit, keys, names)),
                edges_1340=original, triple_edges=triple, edge_events=contacts,
                stable_excess=supported, events=ledger, variants=table)


def summary(data):
    for s, results in data["endpoints"].items():
        print(s, "omitted REC, rows, O, E, O/E, ignoring labels")
        for rec, v in results.items():
            print(rec, v["rows"], v["O"], round(v["E"], 6),
                  round(v["ratio"], 6), round(v["all_ratio"], 6))
    print("Stable excess:", data["stable_excess"])
    for rec, detail in data["audit"].items():
        print(rec, detail)
    for s, row in data["primary"].items():
        print("Primary", s, row["rows"], row["O"], round(row["E"], 6))
    print("Events:", dict(Counter(x["status"] for x in data["events"])))
    for x in data["events"]:
        if x["status"] != "same":
            print(x)
    for omit in ("none", *RECS):
        ratios = [v["scores"][omit]["ratio"] for v in data["variants"]]
        print("range omitting", omit, round(min(ratios), 6), round(max(ratios), 6))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--json", action="store_true")
    mode.add_argument("--labels", dest="csv_key", action="store_const", const="labels",
                      help="write CSV comparing cross-role and all starts by REC, total and omission")
    mode.add_argument("--groups", dest="csv_key", action="store_const", const="groups_without_061",
                      help="write CSV for absent, split or joined groups without sw061b")
    mode.add_argument("--interactions", dest="csv_key", action="store_const", const="interactions",
                      help="write CSV separating expectation and ratio effects for six pairs")
    mode.add_argument("--higher", dest="csv_key", action="store_const", const="higher_order",
                      help="check pairwise reconstruction for triples and all four groups")
    mode.add_argument("--third", dest="csv_key", action="store_const", const="third_group",
                      help="separate observed and expected changes on adding a third joined group")
    mode.add_argument("--edges", dest="csv_key", action="store_const", const="edges_1340",
                      help="compare measured outer clicks, equality and first event changes for 1340")
    mode.add_argument("--triple-edges", dest="csv_key", action="store_const", const="triple_edges",
                      help="compare the three joined groups at the first change in overlap")
    mode.add_argument("--edge-events", dest="csv_key", action="store_const", const="edge_events",
                      help="trace all directed contacts and full ratios through the original span")
    args = cli.parse_args()
    result = analyze(args.root)
    if args.json:
        print(json.dumps(result, indent=2, allow_nan=False))
    elif args.csv_key:
        rows = result[args.csv_key]
        writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    else:
        summary(result)
