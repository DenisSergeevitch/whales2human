#!/usr/bin/env python3
"""Questions asked after the score of "climb after a stop". None was in the plan and none has a vote.

    python3 -I experiments/climb-after-stop/after_score.py     writes after-score.txt

1. Does a neighbour that was not sinking (A) differ from a sinking one (B)? The difference of the two coefficients.
2. Two readings whose interval lay above 0 (season 2018-2019, recordings of 9 or 18 minutes), the short recordings beside
   them, and the reading with the most cue cases (every stop as one cue): how often do stops dealt at random inside the
   recordings give as much?
3. Added on the day of publication: the open correction #2968 says that the lander AMAR384 at Blake Escarpment leaned
   another way from autumn 2019 on, so that its depths of those weeks are off. The estimate without every recording of
   AMAR384 from 1 October 2019 on, for all seasons and for the season 2018-2019 that holds them.
Uses the functions of climb_after_stop.py unchanged. Seeds 20261255 to 20261261.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from climb_after_stop import A, B, BOOT, DEALS, FULL, K, M, P, D, SEED, Y, Lcg, add, by_group, cases, centre, deal, encounters, load, moments, report, solve, total, with_flags  # noqa: E402


def main():
    lines = []

    def say(text=""):
        print(text)
        lines.append(text)

    cs = cases(load())
    enc = encounters(c["day"] for c in cs)
    rows, recs, groups = [c["row"] for c in cs], [c["recording"] for c in cs], [enc[c["day"]] for c in cs]
    say("After the score, without a vote")
    say()

    per = by_group(centre(rows, recs), groups)
    b = solve(total(per))
    rng, names, got = Lcg(SEED + 30), list(per), []
    for _ in range(BOOT):
        s = [[0.0] * 7 for _ in range(7)]
        for _ in names:
            s = add(s, per[names[rng.below(len(names))]])
        z = solve(s)
        if z is not None:
            got.append(z[-1] - z[FULL.index(B)])
    got.sort()
    say(f"A less B (not sinking against sinking): {b[-1] - b[FULL.index(B)]:+.3f} m "
        f"(95% {got[int(0.025 * len(got))]:+.3f} to {got[-(-975 * len(got) // 1000) - 1]:+.3f}), {len(got)} resamples of {len(names)} encounters, seed {SEED + 30}")
    say()

    say(f"Stops dealt again inside each recording, {DEALS} deals each")
    one_cue = [z[:A] + (z[A] + z[B], 0.0, z[Y]) for z in rows]
    for n, (label, keep, use, cols) in enumerate((
            ("season 2018-2019", lambda c: c["season"] == "2018-2019", rows, FULL),
            ("recordings of 9 or 18 minutes", lambda c: c["length"] > 5, rows, FULL),
            ("recordings of 4 or 5 minutes", lambda c: c["length"] <= 5, rows, FULL),
            ("every stop as one cue, sinking or not", lambda c: True, one_cue, (P, D, K, M, A)))):
        k = [i for i, c in enumerate(cs) if keep(c)]
        r, rc = [use[i] for i in k], [recs[i] for i in k]
        real = solve(moments(centre(r, rc)), cols)[-1]
        rng, dealt = Lcg(SEED + 31 + n), []
        for _ in range(DEALS):
            dealt.append(solve(moments(centre(with_flags(r, deal(r, rc, rng)), rc)), cols)[-1])
        mean = sum(dealt) / len(dealt)
        sd = (sum((v - mean) ** 2 for v in dealt) / (len(dealt) - 1)) ** 0.5
        above = sum(v >= real for v in dealt)
        say(f"  {label}: {real:+.3f} m, {int(sum(z[A] for z in r))} cue cases in {len(r)}; dealt mean {mean:+.3f}, sd {sd:.3f}; "
            f"{above} at or above, p = {(1 + above) / (1 + DEALS):.4f} (one-sided, seed {SEED + 31 + n})")
    say()
    say("Without the recordings of the lander AMAR384 from 1 October 2019 on (open correction #2968)")
    tilted = [c["recording"].startswith("AMAR384.") and c["day"][3:] >= "20191001" for c in cs]
    say(f"  left out: {sum(tilted)} cases, {int(sum(z[A] for z, t in zip(rows, tilted) if t))} of them A, on {len({c['day'] for c, t in zip(cs, tilted) if t})} station-days")
    for n, (label, keep) in enumerate((("all seasons", lambda c: True), ("season 2018-2019", lambda c: c["season"] == "2018-2019"))):
        k = [i for i, c in enumerate(cs) if keep(c) and not tilted[i]]
        q = report([rows[i] for i in k], [recs[i] for i in k], [groups[i] for i in k], SEED + 35 + n)
        say(f"  {label}: {q['estimate']:+.3f} m (95% {q['low']:+.3f} to {q['high']:+.3f}), {q['a']} A in {q['cases']} cases, {q['groups']} encounters, "
            f"{q['valid_resamples']} resamples, seed {SEED + 35 + n}")
    (Path(__file__).resolve().parent / "after-score.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
